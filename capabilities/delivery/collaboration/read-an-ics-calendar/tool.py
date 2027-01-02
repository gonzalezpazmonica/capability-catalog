#!/usr/bin/env python3
"""Reads an iCalendar file (.ics) and lists the occurrences of its events inside a window of dates. Each one gets a
stable key, a revision that changes when the occurrence changes, and whether it was cancelled. Repeating events are
expanded (RRULE, RDATE, EXDATE, moved and cancelled occurrences) in the time zone the file declares."""
import argparse
import hashlib
import json
import re
import sys
from itertools import chain
from datetime import date, datetime, time, timedelta, timezone, tzinfo

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover - Python without zoneinfo
    ZoneInfo = None

MAX_BYTES = 20 * 1024 * 1024
MAX_PER_EVENT = 500000
DAYS = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")
DURATION = re.compile(r"([+-])?P(?:(\d+)W)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$")
STAMP = re.compile(r"(\d{4})(\d\d)(\d\d)(?:T(\d\d)(\d\d)(\d\d)(Z)?)?$")
warnings = []


def warn(text):
    if text not in warnings:
        warnings.append(text)


# --- Reading the file -------------------------------------------------------------------------------------------

def unfold(raw):
    lines = []
    for line in raw.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if line[:1] in (" ", "\t") and lines:
            lines[-1] += line[1:]
        elif line.strip():
            lines.append(line)
    return lines


def split_property(line):
    """NAME;P=V;P="quoted":VALUE -> (NAME, {P: V}, VALUE), or None when the line is not a property."""
    quoted, cut = False, -1
    for i, ch in enumerate(line):
        if ch == '"':
            quoted = not quoted
        elif ch == ":" and not quoted:
            cut = i
            break
    if cut <= 0:
        return None
    head, value = line[:cut], line[cut + 1:]
    parts, buf, quoted = [], "", False
    for ch in head:
        if ch == '"':
            quoted = not quoted
        if ch == ";" and not quoted:
            parts.append(buf)
            buf = ""
        else:
            buf += ch
    parts.append(buf)
    params = {}
    for p in parts[1:]:
        if "=" in p:
            k, v = p.split("=", 1)
            params[k.strip().upper()] = v.strip().strip('"')
    return parts[0].strip().upper(), params, value


class Component:
    def __init__(self, name):
        self.name, self.props, self.children = name, [], []

    def get(self, name):
        for n, params, value in self.props:
            if n == name:
                return params, value
        return None

    def all(self, name):
        return [(p, v) for n, p, v in self.props if n == name]


def parse(raw):
    root, stack, bad = Component("ROOT"), [], 0
    stack.append(root)
    for line in unfold(raw):
        prop = split_property(line)
        if prop is None:
            bad += 1
            continue
        name, params, value = prop
        if name == "BEGIN":
            comp = Component(value.strip().upper())
            stack[-1].children.append(comp)
            stack.append(comp)
        elif name == "END":
            if len(stack) > 1 and stack[-1].name == value.strip().upper():
                stack.pop()
            else:
                bad += 1
        else:
            stack[-1].props.append((name, params, value))
    if bad:
        warn(f"{bad} lines could not be read")
    return root


def text(value):
    out, i = [], 0
    while i < len(value):
        ch = value[i]
        if ch == "\\" and i + 1 < len(value):
            nxt = value[i + 1]
            out.append("\n" if nxt in "nN" else nxt)
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out).strip()


# --- Time zones ----------------------------------------------------------------------------------------------------

def offset(value):
    m = re.fullmatch(r"([+-])(\d\d)(\d\d)(\d\d)?", value.strip())
    if not m:
        raise ValueError(value)
    delta = timedelta(hours=int(m.group(2)), minutes=int(m.group(3)), seconds=int(m.group(4) or 0))
    return delta if m.group(1) == "+" else -delta


class FileZone(tzinfo):
    """A zone defined by a VTIMEZONE of the file: its STANDARD and DAYLIGHT onsets, repeated by their RRULE."""

    def __init__(self, tzid, comp):
        self.tzid, self.rules, self.cache = tzid, [], {}
        for sub in comp.children:
            if sub.name not in ("STANDARD", "DAYLIGHT"):
                continue
            try:
                start = naive(sub.get("DTSTART")[1])
                to = offset(sub.get("TZOFFSETTO")[1])
                frm = offset(sub.get("TZOFFSETFROM")[1]) if sub.get("TZOFFSETFROM") else to
            except (TypeError, ValueError):
                continue
            rule = parse_rule(sub.get("RRULE")[1]) if sub.get("RRULE") else None
            extra = [naive(v) for p, vs in sub.all("RDATE") for v in vs.split(",") if v.strip()]
            self.rules.append((start, frm, to, rule, extra, sub.name == "DAYLIGHT"))
        if not self.rules:
            raise ValueError(tzid)

    def onsets(self, year):
        if year not in self.cache:
            found = []
            for start, frm, to, rule, extra, dst in self.rules:
                starts = [start] + extra
                if rule:
                    until = datetime(year + 1, 12, 31, 23, 59, 59)
                    starts += [s for s in expand(rule, start, datetime(year - 1, 1, 1), until, local=True)]
                for s in starts:
                    if year - 1 <= s.year <= year:
                        found.append((s, frm, to, dst))
            self.cache[year] = sorted(set(found))
        return self.cache[year]

    def pick(self, dt):
        local = dt.replace(tzinfo=None)
        best = None
        for onset, frm, to, dst in self.onsets(local.year):
            if onset <= local:
                best = (to, dst)
        if best is None:
            first = min(self.rules, key=lambda r: r[0])
            best = (first[1], False)
        return best

    def utcoffset(self, dt):
        return self.pick(dt)[0]

    def dst(self, dt):
        return timedelta(hours=1) if self.pick(dt)[1] else timedelta(0)

    def tzname(self, dt):
        return self.tzid


def naive(value):
    m = STAMP.match(value.strip())
    if not m:
        raise ValueError(value)
    y, mo, d, h, mi, s, _ = m.groups()
    if h is None:
        return datetime(int(y), int(mo), int(d))
    return datetime(int(y), int(mo), int(d), int(h), int(mi), min(int(s), 59))


class Zones:
    def __init__(self, root, default):
        self.default, self.known, self.file = default, {}, {}
        for comp in root.children:
            for sub in [comp] + comp.children:
                if sub.name == "VTIMEZONE" and sub.get("TZID"):
                    self.file[sub.get("TZID")[1].strip()] = sub

    def get(self, tzid):
        tzid = (tzid or "").strip().strip('"')
        if tzid in self.known:
            return self.known[tzid]
        zone = None
        if ZoneInfo is not None:
            parts = tzid.strip("/").split("/")
            for name in ["/".join(parts[i:]) for i in range(len(parts))]:
                try:
                    zone = ZoneInfo(name)
                    break
                except Exception:
                    zone = None
        if zone is None and tzid in self.file:
            try:
                zone = FileZone(tzid, self.file[tzid])
            except ValueError:
                zone = None
        if zone is None:
            warn(f"time zone {tzid!r} is unknown: its times were read in {self.default.key if hasattr(self.default, 'key') else self.default}")
            zone = self.default
        self.known[tzid] = zone
        return zone


def moment(params, value, zones):
    """A DATE (date) or an aware DATE-TIME (datetime)."""
    value = value.strip()
    m = STAMP.match(value)
    if not m:
        raise ValueError(value)
    y, mo, d, h, mi, s, z = m.groups()
    if h is None or params.get("VALUE", "").upper() == "DATE":
        return date(int(y), int(mo), int(d))
    dt = datetime(int(y), int(mo), int(d), int(h), int(mi), min(int(s), 59))
    if z:
        return dt.replace(tzinfo=timezone.utc)
    if "TZID" in params:
        return dt.replace(tzinfo=zones.get(params["TZID"]))
    return dt.replace(tzinfo=zones.default)


def duration(value):
    m = DURATION.match(value.strip())
    if not m or value.strip() in ("P", "PT"):
        raise ValueError(value)
    sign, w, d, h, mi, s = m.groups()
    delta = timedelta(weeks=int(w or 0), days=int(d or 0), hours=int(h or 0), minutes=int(mi or 0), seconds=int(s or 0))
    return -delta if sign == "-" else delta


# --- Repeating rules ---------------------------------------------------------------------------------------------

def parse_rule(value):
    rule = {}
    for part in value.strip().split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            rule[k.strip().upper()] = v.strip()
    freq = rule.get("FREQ", "").upper()
    if freq not in ("DAILY", "WEEKLY", "MONTHLY", "YEARLY"):
        raise ValueError(f"FREQ={freq or '?'}")
    out = {"freq": freq, "interval": max(1, int(rule.get("INTERVAL", "1"))), "count": None, "until": None,
           "byday": [], "bymonthday": [], "bymonth": [], "bysetpos": [], "wkst": DAYS.index(rule.get("WKST", "MO")[:2].upper())
           if rule.get("WKST", "MO")[:2].upper() in DAYS else 0}
    if "COUNT" in rule:
        out["count"] = int(rule["COUNT"])
    if "UNTIL" in rule:
        out["until"] = rule["UNTIL"]
    for item in filter(None, rule.get("BYDAY", "").split(",")):
        m = re.fullmatch(r"([+-]?\d{1,2})?(MO|TU|WE|TH|FR|SA|SU)", item.strip().upper())
        if not m:
            raise ValueError(f"BYDAY={item}")
        out["byday"].append((int(m.group(1)) if m.group(1) else None, DAYS.index(m.group(2))))
    out["bymonthday"] = [int(x) for x in filter(None, rule.get("BYMONTHDAY", "").split(","))]
    out["bymonth"] = [int(x) for x in filter(None, rule.get("BYMONTH", "").split(","))]
    out["bysetpos"] = [int(x) for x in filter(None, rule.get("BYSETPOS", "").split(","))]
    unsupported = sorted(set(rule) & {"BYHOUR", "BYMINUTE", "BYSECOND", "BYWEEKNO", "BYYEARDAY"})
    if unsupported:
        raise ValueError(", ".join(unsupported))
    return out


def month_days(y, m):
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    return (nxt - date(y, m, 1)).days


def nth_weekdays(days, byday):
    """Days of a month or year that match BYDAY, with ordinals counted inside that list of days."""
    found = set()
    for ordinal, wd in byday:
        same = [d for d in days if d.weekday() == wd]
        if ordinal is None:
            found.update(same)
        elif 0 < abs(ordinal) <= len(same):
            found.add(same[ordinal - 1] if ordinal > 0 else same[ordinal])
    return found


def candidates(rule, start, period):
    """The dates a rule gives inside one period (the day, week, month or year that begins at `period`)."""
    freq = rule["freq"]
    if freq == "DAILY":
        days = [period]
        if rule["byday"]:
            days = [d for d in days if d.weekday() in {wd for _, wd in rule["byday"]}]
        if rule["bymonthday"]:
            days = [d for d in days if d.day in rule["bymonthday"] or d.day - month_days(d.year, d.month) - 1 in rule["bymonthday"]]
    elif freq == "WEEKLY":
        week = [period + timedelta(days=i) for i in range(7)]
        wanted = {wd for _, wd in rule["byday"]} or {start.weekday()}
        days = [d for d in week if d.weekday() in wanted]
    elif freq == "MONTHLY":
        n = month_days(period.year, period.month)
        month = [date(period.year, period.month, i) for i in range(1, n + 1)]
        days = month
        if rule["bymonthday"]:
            wanted = {md if md > 0 else n + md + 1 for md in rule["bymonthday"]}
            days = [d for d in days if d.day in wanted]
        if rule["byday"]:
            chosen = nth_weekdays(month, rule["byday"])
            days = [d for d in days if d in chosen]
        if not rule["bymonthday"] and not rule["byday"]:
            days = [d for d in month if d.day == start.day]
    else:
        months = rule["bymonth"] or [start.month]
        days = []
        for m in months:
            n = month_days(period.year, m)
            month = [date(period.year, m, i) for i in range(1, n + 1)]
            chosen = month
            if rule["bymonthday"]:
                wanted = {md if md > 0 else n + md + 1 for md in rule["bymonthday"]}
                chosen = [d for d in chosen if d.day in wanted]
            if rule["byday"]:
                if rule["bymonth"]:
                    pick = nth_weekdays(month, rule["byday"])
                else:
                    year = [date(period.year, 1, 1) + timedelta(days=i) for i in range((date(period.year + 1, 1, 1) - date(period.year, 1, 1)).days)]
                    pick = {d for d in nth_weekdays(year, rule["byday"]) if d.month == m}
                chosen = [d for d in chosen if d in pick]
            if not rule["bymonthday"] and not rule["byday"]:
                chosen = [d for d in month if d.day == start.day]
            days += chosen
        if rule["byday"] and not rule["bymonth"]:
            year = [date(period.year, 1, 1) + timedelta(days=i) for i in range((date(period.year + 1, 1, 1) - date(period.year, 1, 1)).days)]
            days = sorted(nth_weekdays(year, rule["byday"]))
            if rule["bymonthday"]:
                days = [d for d in days if d.day in rule["bymonthday"]]
    if rule["bymonth"] and freq != "YEARLY":
        days = [d for d in days if d.month in rule["bymonth"]]
    days = sorted(set(days))
    if rule["bysetpos"]:
        chosen = []
        for pos in rule["bysetpos"]:
            if 0 < abs(pos) <= len(days):
                chosen.append(days[pos - 1] if pos > 0 else days[pos])
        days = sorted(set(chosen))
    return days


def periods(rule, start):
    d = start.date() if isinstance(start, datetime) else start
    step = rule["interval"]
    if rule["freq"] == "DAILY":
        while True:
            yield d
            d += timedelta(days=step)
    elif rule["freq"] == "WEEKLY":
        d -= timedelta(days=(d.weekday() - rule["wkst"]) % 7)
        while True:
            yield d
            d += timedelta(weeks=step)
    elif rule["freq"] == "MONTHLY":
        y, m = d.year, d.month
        while True:
            yield date(y, m, 1)
            m += step
            y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    else:
        y = d.year
        while True:
            yield date(y, 1, 1)
            y += step


def expand(rule, start, window_start, window_end, local=False):
    """Starts of a repeating event, from its first one, until the window ends, COUNT runs out or UNTIL passes."""
    until = None
    if rule["until"]:
        m = STAMP.match(rule["until"])
        if m:
            u = naive(rule["until"])
            if isinstance(start, datetime):
                if m.group(7) and start.tzinfo is not None:
                    until = u.replace(tzinfo=timezone.utc)
                else:
                    until = u.replace(tzinfo=start.tzinfo) if start.tzinfo is not None else u
                    if m.group(4) is None:
                        until = until.replace(hour=23, minute=59, second=59)
            else:
                until = u.date()
    produced = 1
    if compare(start, window_end) >= 0:
        return
    yield start
    for period in periods(rule, start):
        if (period.year if isinstance(period, date) else period) > (window_end.year if hasattr(window_end, "year") else 9999) + 1:
            return
        for day in candidates(rule, start, period):
            if isinstance(start, datetime):
                occ = datetime.combine(day, start.time()).replace(tzinfo=start.tzinfo)
            else:
                occ = day
            if compare(occ, start) <= 0:
                continue
            if until is not None and occ > until:
                return
            produced += 1
            if rule["count"] is not None and produced > rule["count"]:
                return
            if compare(occ, window_end) >= 0:
                return
            if produced > MAX_PER_EVENT:
                warn("a repeating event was cut at 500,000 occurrences")
                return
            yield occ


def compare(a, b):
    """Orders dates and date-times, aware or naive, on one line."""
    def key(x):
        if isinstance(x, datetime):
            if x.tzinfo is None:
                return x
            return x.astimezone(timezone.utc).replace(tzinfo=None)
        return datetime.combine(x, time())
    ka, kb = key(a), key(b)
    return (ka > kb) - (ka < kb)


# --- Events into occurrences -------------------------------------------------------------------------------------

def instant(value, display):
    if isinstance(value, datetime):
        return value.astimezone(display)
    return datetime.combine(value, time()).replace(tzinfo=display)


def original_key(value):
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return value.strftime("%Y%m%d")


def occurrences(root, zones, window_start, window_end, display):
    calendars = [c for c in root.children if c.name == "VCALENDAR"]
    events = [e for cal in calendars for e in cal.children if e.name == "VEVENT"]
    cancel_all = any(cal.get("METHOD") and cal.get("METHOD")[1].strip().upper() == "CANCEL" for cal in calendars)
    masters, overrides = {}, {}
    for ev in events:
        uid = ev.get("UID")
        if not uid or not ev.get("DTSTART"):
            warn("an event without UID or DTSTART was left out")
            continue
        uid = uid[1].strip()
        rid = ev.get("RECURRENCE-ID")
        if rid:
            try:
                rid_value = moment(rid[0], rid[1], zones)
            except ValueError:
                warn(f"event {uid}: RECURRENCE-ID could not be read")
                continue
            if rid[0].get("RANGE", "").upper() == "THISANDFUTURE":
                warn(f"event {uid}: RANGE=THISANDFUTURE was read as a change of that occurrence only")
            overrides[(uid, original_key(rid_value))] = (ev, rid_value)
        else:
            masters.setdefault(uid, []).append(ev)
    result = []
    seen = set()
    for uid, group in masters.items():
        ev = max(group, key=lambda e: int((e.get("SEQUENCE") or ({}, "0"))[1] or 0))
        for occ in event_occurrences(uid, ev, zones, window_start, window_end, overrides, cancel_all, display):
            seen.add((uid, occ["recurrence_id"]))
            result.append(occ)
    for (uid, rid_key), (ev, rid_value) in overrides.items():
        if (uid, rid_key) in seen:
            continue
        single = one(uid, ev, zones, rid_value, cancel_all, display)
        if single and overlaps(single, window_start, window_end):
            result.append(single)
    for occ in result:
        occ["start"] = occ.pop("_start").isoformat()
        occ["end"] = occ.pop("_end").isoformat()
    result.sort(key=lambda o: (o["start"], o["title"], o["id"]))
    return result, len(masters)


def span(ev, start, zones):
    if ev.get("DTEND"):
        try:
            end = moment(ev.get("DTEND")[0], ev.get("DTEND")[1], zones)
            if type(end) is type(start):
                return end - start
        except ValueError:
            pass
    if ev.get("DURATION"):
        try:
            return duration(ev.get("DURATION")[1])
        except ValueError:
            warn("a DURATION could not be read")
    return timedelta(days=1) if not isinstance(start, datetime) else timedelta(0)


def one(uid, ev, zones, original, cancel_all, display, start=None):
    try:
        own = moment(ev.get("DTSTART")[0], ev.get("DTSTART")[1], zones)
    except ValueError:
        warn(f"event {uid}: DTSTART could not be read")
        return None
    start = own if start is None else start
    length = span(ev, own, zones)
    status = ((ev.get("STATUS") or ({}, ""))[1]).strip().upper()
    fields = {
        "title": text((ev.get("SUMMARY") or ({}, ""))[1]) or "(no title)",
        "location": text((ev.get("LOCATION") or ({}, ""))[1]) or None,
        "status": "cancelled" if status == "CANCELLED" or cancel_all else "scheduled",
        "tentative": status == "TENTATIVE",
        "all_day": not isinstance(start, datetime),
    }
    rid = original_key(original)
    revision = hashlib.sha256(json.dumps([original_key(start), str(length), fields["status"], fields["title"],
                                          fields["location"], text((ev.get("DESCRIPTION") or ({}, ""))[1])],
                                         ensure_ascii=False).encode("utf-8")).hexdigest()[:12]
    begin = instant(start, display)
    finish = instant(start + length, display) if isinstance(start, datetime) else instant(start + max(length, timedelta(days=1)), display)
    occ = {"id": "ev-" + hashlib.sha256(f"{uid}|{rid}".encode("utf-8")).hexdigest()[:16], "uid": uid, "recurrence_id": rid,
           "revision": revision, **fields, "_start": begin, "_end": finish}
    return occ


def overlaps(occ, window_start, window_end):
    if occ["_start"] == occ["_end"]:
        return window_start <= occ["_start"] < window_end
    return occ["_end"] > window_start and occ["_start"] < window_end


def event_occurrences(uid, ev, zones, window_start, window_end, overrides, cancel_all, display):
    try:
        start = moment(ev.get("DTSTART")[0], ev.get("DTSTART")[1], zones)
    except ValueError:
        warn(f"event {uid}: DTSTART could not be read")
        return []
    rule = None
    if ev.get("RRULE"):
        try:
            rule = parse_rule(ev.get("RRULE")[1])
        except ValueError as e:
            warn(f"event {uid}: its rule uses {e}, which this tool does not expand; only its first occurrence is listed")
    if rule:
        limit = window_end if isinstance(start, datetime) else (window_end.date() + timedelta(days=1))
        generated = expand(rule, start, window_start, limit)
    else:
        generated = iter([start])
    extra = []
    for params, values in ev.all("RDATE"):
        for v in values.split(","):
            v = v.split("/")[0].strip()
            if v:
                try:
                    extra.append(moment(params, v, zones))
                except ValueError:
                    warn(f"event {uid}: an RDATE could not be read")
    excluded = set()
    for params, values in ev.all("EXDATE"):
        for v in values.split(","):
            if v.strip():
                try:
                    excluded.add(original_key(moment(params, v.strip(), zones)))
                except ValueError:
                    warn(f"event {uid}: an EXDATE could not be read")
    out, keys = [], set()
    for s in chain(generated, extra):
        k = original_key(s)
        if k in excluded or k in keys:
            continue
        keys.add(k)
        if (uid, k) in overrides:
            changed, _ = overrides[(uid, k)]
            occ = one(uid, changed, zones, s, cancel_all, display)
        else:
            occ = one(uid, ev, zones, s, cancel_all, display, start=s)
        if occ and overlaps(occ, window_start, window_end):
            out.append(occ)
    return out


# --- Command line ------------------------------------------------------------------------------------------------

def day(value):
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value!r}: write the date as YYYY-MM-DD")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("calendar", help="an iCalendar file (.ics), as exported by a calendar or a CalDAV server")
    p.add_argument("--from", dest="start", type=day, required=True, help="first day of the window, YYYY-MM-DD")
    p.add_argument("--to", dest="end", type=day, required=True, help="last day of the window, YYYY-MM-DD, included")
    p.add_argument("--tz", default="UTC", help="time zone for showing times and for times without zone (default UTC)")
    p.add_argument("--json", action="store_true", help="print the occurrences as JSON, for a program")
    a = p.parse_args()
    if a.end < a.start:
        p.error("--to is earlier than --from")
    if ZoneInfo is None:
        sys.exit("error: this Python has no zoneinfo; use Python 3.9 or later")
    try:
        display = timezone.utc if a.tz.upper() == "UTC" else ZoneInfo(a.tz)
    except Exception:
        sys.exit(f"error: {a.tz!r} is not a time zone this system knows (for example Europe/Madrid)")
    try:
        with open(a.calendar, "rb") as f:
            raw = f.read(MAX_BYTES + 1)
    except OSError as e:
        sys.exit(f"error: {a.calendar}: {e.strerror}")
    if len(raw) > MAX_BYTES:
        sys.exit("error: the file is larger than 20 MB")
    root = parse(raw.decode("utf-8", errors="replace"))
    if not any(c.name == "VCALENDAR" for c in root.children):
        sys.exit("error: this is not an iCalendar file (no BEGIN:VCALENDAR)")
    zones = Zones(root, display)
    window_start = datetime.combine(a.start, time()).replace(tzinfo=display)
    window_end = datetime.combine(a.end + timedelta(days=1), time()).replace(tzinfo=display)
    found, events = occurrences(root, zones, window_start, window_end, display)
    if a.json:
        print(json.dumps({"schema": 1, "window": {"from": a.start.isoformat(), "to": a.end.isoformat(), "tz": a.tz},
                          "events": events, "occurrences": found, "warnings": warnings}, ensure_ascii=False, indent=1))
        return 0
    cancelled = sum(o["status"] == "cancelled" for o in found)
    print(f"Calendar: {events} event{'s' * (events != 1)}, {len(found)} occurrence{'s' * (len(found) != 1)} from "
          f"{a.start} to {a.end} ({a.tz})" + (f", {cancelled} cancelled" if cancelled else ""))
    for o in found:
        s, e = datetime.fromisoformat(o["start"]), datetime.fromisoformat(o["end"])
        when = f"{s:%Y-%m-%d %a}  all day    " if o["all_day"] else f"{s:%Y-%m-%d %a}  {s:%H:%M}-{e:%H:%M}"
        flags = "  cancelled" if o["status"] == "cancelled" else ("  tentative" if o["tentative"] else "")
        print(f"{when}  {o['title']}{flags}  [{o['id']} rev {o['revision']}]")
    for w in warnings:
        print(f"Note: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
