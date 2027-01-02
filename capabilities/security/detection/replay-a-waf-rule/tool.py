#!/usr/bin/env python3
"""Replays a WAF rule against the site's own past requests: how much of that traffic it would have reached, with an
upper bound, on the whole history and on its last day kept apart, the clients and the network it reaches most, and how
much of an attack window it covers."""
import argparse
import csv
import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone

Z = 1.96
SAY = {"=": "is", "^": "starts with", "~": "contains"}
SAY_NOT = {"=": "is not", "^": "does not start with", "~": "does not contain"}
CONDITION = re.compile(r"^([A-Za-z_][\w.-]*)\s*(!?)(=|\^|~)(.*)$", re.S)
STAMP = re.compile(r"(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d):(\d\d)(?::(\d\d)(?:[.,]\d+)?)?)?\s*(Z|[+-]\d\d:?\d\d)?$", re.I)
# Networks whose addresses unrelated people share: WARP and iCloud Private Relay leave through them.
SHARED = {"13335": "Cloudflare, WARP and iCloud Private Relay", "36183": "Akamai, iCloud Private Relay",
          "54113": "Fastly, iCloud Private Relay"}


def wilson(k, n):
    """Upper end of the Wilson score interval at 95% for k of n."""
    if n <= 0:
        return 1.0
    p = k / n
    margin = Z * math.sqrt(max(0.0, p * (1 - p) / n + Z * Z / (4 * n * n)))
    return min(1.0, (p + Z * Z / (2 * n) + margin) / (1 + Z * Z / n))


def pct(x, up=False):
    """A share with three significant digits; rounded up where it is a bound, so that "at most" stays true."""
    v = x * 100
    if v == 0:
        return "0%"
    if v < 0.001:
        return "0.001%" if up else "under 0.001%"
    places = 2 - math.floor(math.log10(v))
    scale = 10 ** places
    v = (math.ceil(v * scale - 1e-9) if up else round(v * scale)) / scale
    if v >= 100 > x * 100 and not up:
        return "over 99.9%"
    text = f"{v:.{max(0, places)}f}"
    return (text.rstrip("0").rstrip(".") if "." in text else text) + "%"


def num(x):
    return f"{x:,.0f}" if abs(x - round(x)) < 1e-9 else f"{x:,.1f}"


def requests(x):
    return f"{num(x)} request" + ("" if x == 1 else "s")


def lines(x):
    return f"{x:,} line" + ("" if x == 1 else "s")


def condition(text):
    m = CONDITION.match(text)
    if not m or not m.group(4):
        raise argparse.ArgumentTypeError(f"{text!r}: write FIELD=VALUE, FIELD^PREFIX or FIELD~TEXT, with ! before the "
                                         "sign to negate it and | between alternatives")
    name, negated, op, values = m.groups()
    return name, bool(negated), op, tuple(v for v in values.split("|") if v)


def describe(c):
    name, negated, op, values = c
    shown = " or ".join(v if op == "=" else f'"{v}"' for v in values)
    return f"{name} {(SAY_NOT if negated else SAY)[op]} {shown}"


def field(r, name):
    v = r.get(name) if name in r else None
    if name not in r:
        v = r
        for part in name.split("."):
            if not isinstance(v, dict) or part not in v:
                return None
            v = v[part]
    if v is None or isinstance(v, (dict, list)):
        return None
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip()


def holds(c, r):
    name, negated, op, values = c
    v = field(r, name)
    if v is None or v == "":
        hit = False
    elif op == "=":
        hit = v in values
    elif op == "^":
        hit = any(v.startswith(x) for x in values)
    else:
        hit = any(x.lower() in v.lower() for x in values)
    return hit != negated


def day_of(v):
    if v is None:
        return None
    s = str(v).strip()
    if re.fullmatch(r"\d+(?:\.\d+)?", s):
        t = float(s)
        for size, scale in ((1e17, 1e9), (1e14, 1e6), (1e11, 1e3)):
            if t > size:
                t /= scale
                break
        try:
            return datetime.fromtimestamp(t, timezone.utc).date().isoformat()
        except (OverflowError, OSError, ValueError):
            return None
    m = STAMP.match(s)
    if not m:
        return None
    y, mo, d, h, mi, se, off = m.groups()
    try:
        t = datetime(int(y), int(mo), int(d), int(h or 0), int(mi or 0), int(se or 0), tzinfo=timezone.utc)
    except ValueError:
        return None
    if off and off.upper() != "Z":
        t -= (1 if off[0] == "+" else -1) * timedelta(hours=int(off[1:3]), minutes=int(off[-2:]))
    return t.date().isoformat()


def read(path, a, rule, each):
    """Calls each(day, weight, record, matched) for every request it can read and does not skip; returns the lines it
    could not read, those without a time, and the requests skipped."""
    unreadable = undated = skipped = 0
    try:
        f = open(path, encoding="utf-8", errors="replace", newline="")
    except OSError as e:
        sys.exit(f"error: {path}: {e.strerror}")
    with f:
        rows = csv.DictReader(f) if path.lower().endswith(".csv") else None
        for line in rows if rows is not None else f:
            r = line
            if rows is None:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    unreadable += 1
                    continue
            if not isinstance(r, dict):
                unreadable += 1
                continue
            weight = 1.0
            if a.count:
                try:
                    weight = float(field(r, a.count))
                except (TypeError, ValueError):
                    weight = -1.0
                if not (weight >= 0 and math.isfinite(weight)):
                    unreadable += 1
                    continue
            day = day_of(field(r, a.time))
            if day is None:
                undated += 1
                continue
            if any(holds(c, r) for c in a.skip):
                skipped += weight
                continue
            each(day, weight, r, all(holds(c, r) for c in rule))
    return unreadable, undated, skipped


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("history", help="past requests of the site, as JSON lines or CSV (.csv), without the attack")
    p.add_argument("--when", action="append", type=condition, required=True, metavar="CONDITION",
                   help="FIELD=VALUE, FIELD^PREFIX or FIELD~TEXT (ignores case); ! before the sign negates it, | "
                        "separates alternatives; several --when must all hold")
    p.add_argument("--skip", action="append", type=condition, default=[], metavar="CONDITION",
                   help="requests left out before counting, as known actors or what the WAF already stopped; any "
                        "--skip leaves a request out")
    p.add_argument("--window", help="the requests of the attack window, to see how much of it the rule covers")
    p.add_argument("--max", type=float, default=0.1, help="share of the history the rule may reach, in percent "
                                                           "(default 0.1)")
    p.add_argument("--holdout", type=int, default=1, help="last days kept apart and checked alone (default 1, 0 off)")
    p.add_argument("--count", help="field with how many requests each line stands for, when the log is grouped")
    p.add_argument("--time", default="time", help="field of the time: ISO 8601 or epoch (default time)")
    p.add_argument("--client", default="ip", help="field that tells clients apart (default ip)")
    p.add_argument("--network", default="asn", help="field of the network (default asn)")
    p.add_argument("--status", default="status", help="field of the status code (default status)")
    a = p.parse_args()
    if not 0 < a.max < 100 or a.holdout < 0:
        p.error("--max is a percent between 0 and 100 and --holdout a number of days, 0 or more")
    limit = a.max / 100
    days, clients, hit_clients, networks = {}, set(), set(), {}

    def past(day, w, r, hit):
        d = days.setdefault(day, [0.0, 0.0])
        d[0] += w
        who, net = field(r, a.client), field(r, a.network)
        if who:
            clients.add(who)
        if net:
            n = networks.setdefault(net, [0.0, 0.0])
            n[0] += w
        if hit:
            d[1] += w
            if who:
                hit_clients.add(who)
            if net:
                networks[net][1] += w

    rule = a.when
    unreadable, undated, skipped = read(a.history, a, rule, past)
    n = sum(d[0] for d in days.values())
    if not n:
        sys.exit(f"error: {a.history}: no request with a readable time in field {a.time!r}")
    k = sum(d[1] for d in days.values())
    order = sorted(days)
    top = wilson(k, n)
    out = [f"Rule: {' and '.join(describe(c) for c in rule)}",
           f"History: {num(n)} requests on {len(order)} days ({order[0]} to {order[-1]}, UTC)"
           + (f", {len(clients):,} clients" if clients else "")]
    left = [f"{lines(unreadable)} that could not be read"] * bool(unreadable) + \
        [f"{lines(undated)} without a readable time"] * bool(undated)
    left += [f"{requests(skipped)} by --skip"] * bool(skipped)
    if left:
        out.append(f"Left out: {' and '.join(left)}")
    out.append(f"Matched: {requests(k)}, {pct(k / n)}; at most {pct(top, True)} (Wilson, 95%)")
    kept = order[-a.holdout:] if a.holdout and len(order) > a.holdout else []
    held = None
    if kept:
        hn, hk = sum(days[d][0] for d in kept), sum(days[d][1] for d in kept)
        held = wilson(hk, hn)
        span = kept[0] if len(kept) == 1 else f"{kept[0]} to {kept[-1]}"
        out.append(f"Held out, {span}: {num(hk)} of {num(hn)}; at most {pct(held, True)}")
    if k:
        worst = max(order, key=lambda d: (days[d][1] / days[d][0] if days[d][0] else 0, d))
        out.append(f"Worst day: {worst}, {num(days[worst][1])} of {num(days[worst][0])}, "
                   f"{pct(days[worst][1] / days[worst][0])}")
    if clients:
        out.append(f"Clients reached: {len(hit_clients):,} of {len(clients):,}, {pct(len(hit_clients) / len(clients))};"
                   " a client matches with all its requests or none")
    if k and networks:
        net, (total, hits) = max(((x, v) for x, v in networks.items() if v[1]), key=lambda i: (i[1][1] / i[1][0], i[0]))
        out.append(f"Most reached network: {a.network} {net}, {num(hits)} of its {requests(total)}, "
                   f"{pct(hits / total)}")
    seen_shared = set()
    if a.window:
        w = {"all": 0.0, "hit": 0.0, "4xx": 0.0, "hit4xx": 0.0, "who": set(), "hitwho": set()}

        def now(day, weight, r, hit):
            failed = (field(r, a.status) or "").startswith("4")
            w["all"] += weight
            w["4xx"] += weight * failed
            who = field(r, a.client)
            if who:
                w["who"].add(who)
            if hit:
                w["hit"] += weight
                w["hit4xx"] += weight * failed
                if who:
                    w["hitwho"].add(who)
                net = (field(r, a.network) or "").upper().replace("AS", "")
                if net in SHARED:
                    seen_shared.add(net)

        bad, undated, skipped = read(a.window, a, rule, now)
        bad += undated
        if w["all"]:
            line = f"Window: {num(w['hit'])} of {requests(w['all'])}, {pct(w['hit'] / w['all'])}"
            if w["4xx"]:
                line += f"; {num(w['hit4xx'])} of {num(w['4xx'])} answered 4xx, {pct(w['hit4xx'] / w['4xx'])}"
            if w["who"]:
                line += f"; {len(w['hitwho']):,} of {len(w['who']):,} clients"
            gone = [lines(bad)] * bool(bad) + [f"{requests(skipped)} by --skip"] * bool(skipped)
            out.append(line + (f" ({' and '.join(gone)} left out)" if gone else ""))
    seen_shared |= {x.upper().replace("AS", "") for x, v in networks.items() if v[1]} & set(SHARED)
    for net in sorted(seen_shared):
        out.append(f"Shared exit: {a.network} {net} ({SHARED[net]}) carries unrelated people from the same addresses;"
                   " limit per address first")
    shown = f"{a.max:g}%"
    if top > limit:
        out.append(f"Does not pass: up to {pct(top, True)} of the history, above {shown}.")
        need = math.ceil(Z * Z * (1 - limit) / limit)
        if n < need:
            out.append(f"With {requests(n)} no rule can show less than {shown}: it needs {need:,} or more.")
    elif held is not None and held > limit:
        out.append(f"Does not pass: at most {shown} of the whole history, but up to {pct(held, True)} of the days "
                   "held out.")
    else:
        out.append(f"Passes: at most {shown} of the whole history" + (" and of the days held out." if held is not None
                                                                      else "; no day could be held out."))
    print("\n".join(out))
    return 0 if out[-1].startswith("Passes") else 1


sys.exit(main())
