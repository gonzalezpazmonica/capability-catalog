#!/usr/bin/env python3
"""Counts a legal deadline in Spain to its last day, by the rules of the law that governs it: Ley 39/2015 for
administrative procedure, the LEC for civil courts, the LRJS for labour courts, the LJCA for administrative courts
and the Civil Code for time limits of private law. It reads its arguments and prints; it writes nothing and uses
no network.

Usage: count-a-legal-deadline-in-spain [CASE] --law LAW --from DATE (--days N | --months N | --years N)
           [--region R[,R]] [--off DATE ...] [--natural] [--urgent] [--show-days]

DATE is the day of the notification or publication: the count starts on the next day. CASE is an optional text
file with one "key: value" per line and the same keys as the options without their dashes (law, from, days,
months, years, region, off, natural, urgent). Text after # is a comment. An option on the command line wins over
the file.

It knows the national and regional holidays of 2026 and 2027 as the BOE published them, and the islands of
Canarias and Arán that have one of their own. Each town also has two local holidays: give them with --off, as
any day that is not a working day there and the tool does not know. With two regions, as the residence of the
person and the seat of the body under art. 30.6 of Ley 39/2015, a holiday in either is left out."""
import argparse
import calendar
import datetime as dt
import sys
import unicodedata

ONE = dt.timedelta(days=1)
DAY_NAMES = "Mon Tue Wed Thu Fri Sat Sun".split()
MONTH_NAMES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
KEYS = ["law", "from", "days", "months", "years", "region", "off", "natural", "urgent"]

REGIONS = {
    "AN": ("Andalucía", "andalucia"),
    "AR": ("Aragón", "aragon"),
    "AS": ("Asturias", "asturias principado-de-asturias"),
    "IB": ("Illes Balears", "illes-balears islas-baleares baleares balears"),
    "CN": ("Canarias", "canarias islas-canarias"),
    "CB": ("Cantabria", "cantabria"),
    "CM": ("Castilla-La Mancha", "castilla-la-mancha"),
    "CL": ("Castilla y León", "castilla-y-leon castilla-leon"),
    "CT": ("Cataluña", "cataluna catalunya catalonia"),
    "EX": ("Extremadura", "extremadura"),
    "GA": ("Galicia", "galicia"),
    "MD": ("Comunidad de Madrid", "madrid comunidad-de-madrid"),
    "MC": ("Región de Murcia", "murcia region-de-murcia"),
    "NC": ("Navarra", "navarra comunidad-foral-de-navarra nafarroa"),
    "PV": ("País Vasco", "pais-vasco euskadi"),
    "RI": ("La Rioja", "la-rioja rioja"),
    "VC": ("Comunitat Valenciana", "comunitat-valenciana comunidad-valenciana valencia"),
    "CE": ("Ceuta", "ceuta"),
    "ML": ("Melilla", "melilla"),
}
PLACES = {  # parts of a region with a holiday of their own, and their region
    "el-hierro": ("El Hierro", "CN", ""),
    "fuerteventura": ("Fuerteventura", "CN", ""),
    "gran-canaria": ("Gran Canaria", "CN", ""),
    "la-gomera": ("La Gomera", "CN", ""),
    "la-palma": ("La Palma", "CN", ""),
    "lanzarote": ("Lanzarote and La Graciosa", "CN", "la-graciosa"),
    "tenerife": ("Tenerife", "CN", ""),
    "aran": ("Arán", "CT", "val-d-aran"),
}

# Days off besides Saturdays and Sundays, as "MM-DD WHO NAME": WHO is * for the whole country or the regions and
# places where the day is a holiday; -place takes a place out. Holidays on a Saturday or a Sunday are not listed:
# those days never count where holidays are left out.
HOLIDAYS = {
    2026: ("BOE-A-2025-23702", """
01-01 * Año Nuevo
01-06 * Epifanía del Señor
02-02 tenerife Virgen de la Candelaria
03-02 IB lunes siguiente al Día de les Illes Balears
03-19 GA,MC,PV,VC,NC San José
03-20 ML Eid Fitr
04-02 AN,AR,AS,IB,CN,CB,CM,EX,GA,MC,PV,RI,CL,MD,NC,CE,ML Jueves Santo
04-03 * Viernes Santo
04-06 IB,CM,CT,PV,RI,NC,VC Lunes de Pascua
04-23 AR San Jorge, Día de Aragón
04-23 CL Fiesta de Castilla y León
05-01 * Fiesta del Trabajo
05-27 CE,ML Eid al-Adha, Fiesta del Sacrificio
06-04 CM Corpus Christi
06-09 RI Día de La Rioja
06-09 MC Día de la Región de Murcia
06-17 aran Fiesta de Arán
06-24 CT,GA,VC San Juan
07-28 CB Día de las Instituciones de Cantabria
08-05 CE Nuestra Señora de África
08-05 la-palma Nuestra Señora de las Nieves
09-02 CE Día de Ceuta
09-08 AS Día de Asturias
09-08 EX Día de Extremadura
09-08 gran-canaria Nuestra Señora del Pino
09-11 CT Fiesta Nacional de Cataluña
09-15 CB La Bien Aparecida
09-15 lanzarote Nuestra Señora de los Volcanes
09-18 fuerteventura Nuestra Señora de la Peña
09-24 el-hierro Nuestra Señora de los Reyes
10-05 la-gomera Nuestra Señora de Guadalupe
10-09 VC Día de la Comunitat Valenciana
10-12 * Fiesta Nacional de España
11-02 AN,AR,AS,CN,CM,EX,CL,MD,NC lunes siguiente a Todos los Santos
12-07 AN,AR,AS,CB,EX,MC,RI,CL,MD,ML lunes siguiente al Día de la Constitución
12-08 * Inmaculada Concepción
12-25 * Natividad del Señor
"""),
    2027: ("BOE-A-2026-21254, BOE-A-2026-23826", """
01-01 * Año Nuevo
01-06 * Epifanía del Señor
02-02 tenerife Virgen de la Candelaria
03-01 AN Día de Andalucía
03-01 IB Día de les Illes Balears
03-10 ML Eid Fitr
03-19 GA,MD,MC,NC,VC San José
03-25 AN,AR,AS,IB,CN,CB,CM,CL,EX,GA,MD,MC,NC,PV,RI,CE,ML Jueves Santo
03-26 * Viernes Santo
03-29 IB,CT,NC,PV,RI,VC,-aran Lunes de Pascua
04-23 AR San Jorge, Día de Aragón
04-23 CL Fiesta de Castilla y León
05-17 GA Día de las Letras Gallegas
05-17 CE,ML Eid al-Adha, Fiesta del Sacrificio
05-27 CM Corpus Christi
05-31 CM Día de Castilla-La Mancha
06-09 MC Día de la Región de Murcia
06-09 RI Día de La Rioja
06-17 aran Fiesta de Arán
06-24 CT Día de San Juan
07-28 CB Día de las Instituciones de Cantabria
08-05 CE Nuestra Señora de África
08-05 la-palma Nuestra Señora de las Nieves
08-16 AN,AR,AS,CN,CL,MD lunes siguiente a la Asunción
09-08 AS Día de Asturias
09-08 EX Día de Extremadura
09-08 gran-canaria Nuestra Señora del Pino
09-15 CB La Bien Aparecida
09-15 lanzarote Nuestra Señora de los Volcanes
09-17 fuerteventura Nuestra Señora de la Peña
09-24 el-hierro Nuestra Señora de los Reyes
10-04 la-gomera Nuestra Señora de Guadalupe
10-07 PV Aniversario del primer Gobierno Vasco
10-11 EX en lugar del 15 de agosto
10-12 * Fiesta Nacional de España
11-01 * Todos los Santos
12-06 * Día de la Constitución Española
12-08 * Inmaculada Concepción
"""),
}

# What each law says. "closed" are the stretches of the year that do not count; "urgent" what changes in urgent
# matters; "moves" whether a last day that is not a working day moves to the next one; "grace" the rule that lets
# a filing in court arrive until 15:00 of the next working day.
LAWS = {
    "39/2015": dict(title="Ley 39/2015 (administrative procedure)", start="art. 30.3", skip="art. 30.2",
                    months="art. 30.4", moves="art. 30.5", closed={}, urgent=None, grace=None),
    "lec": dict(title="LEC (civil courts)", start="LEC 133.1", skip="LEC 130.2", months="LEC 133.3",
                moves="LEC 133.4", closed={"aug": "LEC 130.2", "xmas": "LEC 130.2"},
                urgent=("LEC 133.2", ()), grace="LEC 135.5"),
    "lrjs": dict(title="LRJS (labour courts)", start="LOPJ 185.1", skip="LOPJ 182.1", months="LOPJ 185.1",
                 moves="LOPJ 185.2", closed={"aug": "LRJS 43.4", "xmas": "LRJS 43.4"},
                 urgent=("LRJS 43.4", ()), grace="LRJS 45.1"),
    "ljca": dict(title="LJCA (administrative courts)", start="LOPJ 185.1", skip="LOPJ 182.1", months="LOPJ 185.1",
                 moves="LOPJ 185.2", closed={"aug": "LJCA 128.2", "xmas": "LOPJ 183"},
                 urgent=("LJCA 128.2", ("xmas",)), grace=None),
    "cc": dict(title="Civil Code (private law)", start="Civil Code art. 5.1", skip=None, months="Civil Code art. 5.1",
               moves=None, closed={}, urgent=None, grace=None),
}
ALIASES = {"39-2015": "39/2015", "ley-39/2015": "39/2015", "lpac": "39/2015", "administrative": "39/2015",
           "administrativo": "39/2015", "civil-procedure": "lec", "labour": "lrjs", "labor": "lrjs", "laboral": "lrjs",
           "social": "lrjs", "contentious": "ljca", "contencioso": "ljca", "civil-code": "cc", "codigo-civil": "cc"}
CLOSED = {"aug": "August", "xmas": "24 December to 6 January"}


def fail(message):
    print("count-a-legal-deadline-in-spain: " + message, file=sys.stderr)
    sys.exit(1)


def key(text):
    plain = unicodedata.normalize("NFKD", text.strip().lower())
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return "-".join(plain.replace("'", " ").replace("_", " ").split())


def show(day):
    return f"{DAY_NAMES[day.weekday()]} {day.day} {MONTH_NAMES[day.month - 1]} {day.year}"


def date(text, what):
    try:
        return dt.date.fromisoformat(text.strip())
    except ValueError:
        fail(f"{what}: not a date as YYYY-MM-DD: {text.strip()}")


def whole(text, what):
    try:
        n = int(str(text).strip())
    except ValueError:
        fail(f"{what}: not a whole number: {str(text).strip()}")
    if not 0 < n <= 1000:
        fail(f"{what}: give a number from 1 to 1000")
    return n


def yes(text, what):
    word = key(str(text))
    if word in ("yes", "true", "1", "si"):
        return True
    if word in ("no", "false", "0", ""):
        return False
    fail(f"{what}: say yes or no, not {text}")


def regions(text):
    """The regions and places a list names, and how to call them."""
    chosen, names = set(), []
    for part in [p for p in text.replace(";", ",").split(",") if p.strip()]:
        word, found = key(part), None
        for code, (name, asked) in REGIONS.items():
            if word in (code.lower(), "es-" + code.lower()) or word in asked.split():
                found = ({code}, name)
        for place, (name, code, other) in PLACES.items():
            if word == place or word in other.split():
                found = ({place, code}, name)
        if not found:
            fail(f"region: unknown region or place: {part.strip()}; regions are "
                 + ", ".join(sorted(k.split()[0] for _, k in REGIONS.values()))
                 + "; places are " + ", ".join(PLACES))
        chosen |= found[0]
        names.append(found[1])
    return chosen, names


def holidays_of(year, chosen):
    if year not in HOLIDAYS:
        return None
    days = {}
    for line in HOLIDAYS[year][1].strip().splitlines():
        when, who, name = line.split(" ", 2)
        who = who.split(",")
        inside = "*" in who or any(w in chosen for w in who if not w.startswith("-"))
        if inside and not any(w[1:] in chosen for w in who if w.startswith("-")):
            day = dt.date(year, int(when[:2]), int(when[3:]))
            days[day] = days[day] + " / " + name if day in days else name
    return days


def add_months(day, months):
    y, m = divmod(day.month - 1 + months, 12)
    last = calendar.monthrange(day.year + y, m + 1)[1]
    return dt.date(day.year + y, m + 1, min(day.day, last))


class Calendar:
    """Which days count for one law, one place and one kind of matter."""

    def __init__(self, law, chosen, off, urgent):
        self.law, self.rules, self.chosen, self.off = law, LAWS[law], chosen, off
        closed = dict(self.rules["closed"])
        if urgent:
            closed = {k: v for k, v in closed.items() if k in self.rules["urgent"][1]}
        self.closed, self.years, self.unknown = closed, {}, set()

    def holiday(self, day):
        if day.year not in self.years:
            self.years[day.year] = holidays_of(day.year, self.chosen)
        known = self.years[day.year]
        if known is None:
            self.unknown.add(day.year)
            return None
        return known.get(day)

    def why_not(self, day):
        """None if the day counts, else what keeps it out: a closed stretch, a weekend, a holiday or a day given."""
        if self.rules["skip"] is None:
            return None
        stretch = "aug" if day.month == 8 else "xmas" if (day.month, day.day) >= (12, 24) or (
            day.month == 1 and day.day <= 6) else None
        if stretch in self.closed:
            return ("closed", stretch)
        if day.weekday() >= 5:
            return ("weekend", None)
        if day in self.off:
            return ("off", None)
        name = self.holiday(day)
        return ("holiday", name) if name else None

    def next_working(self, day):
        day += ONE
        while self.why_not(day):
            day += ONE
        return day

    def passed(self, first, last):
        """What is not a weekend among the days skipped from first to last: holidays, days given, stretches."""
        seen, day = [], first
        while day <= last:
            why = self.why_not(day)
            if why and why[0] == "holiday":
                seen.append(f"{show(day)}, {why[1]}")
            elif why and why[0] == "off":
                seen.append(f"{show(day)}, given as not a working day")
            elif why and why[0] == "closed" and CLOSED[why[1]] not in seen:
                seen.append(CLOSED[why[1]])
            day += ONE
        return "; skipping " + "; ".join(seen) if seen else ""


def summary(left, rules, cal):
    """The days left out, grouped: the closed stretches, the holidays by name, the days given and the weekends."""
    parts, weekends, run = [], 0, None
    for day, (kind, what) in left + [(None, (None, None))]:
        if run and (kind != "closed" or what != run[2] or day != run[1] + ONE):
            first, last, stretch = run
            since = show(first)[4:] if first.year != last.year else f"{first.day} {MONTH_NAMES[first.month - 1]}"
            parts.append(f"{since} to {show(last)[4:]}, {CLOSED[stretch]} ({cal.closed[stretch]})")
            run = None
        if kind == "closed":
            run = (run[0], day, what) if run else (day, day, what)
        elif kind == "weekend":
            weekends += 1
        elif kind == "holiday":
            parts.append(f"{show(day)}, {what}")
        elif kind == "off":
            parts.append(f"{show(day)}, given as not a working day")
    if weekends:
        parts.append(f"{weekends} {'Saturdays and Sundays' if weekends > 1 else 'Saturday or Sunday'} ({rules['skip']})")
    return parts


def count(cal, start, unit, n, natural):
    """The deadline on this calendar: its last day, the lines that explain it and the days that counted."""
    rules, lines, left, counted = cal.rules, [], [], []
    if unit == "days":
        day = start
        lines.append(f"  counting starts on {show(start + ONE)}, the day after ({rules['start']})")
        while len(counted) < n:
            day += ONE
            why = None if natural else cal.why_not(day)
            (left.append((day, why)) if why else counted.append(day))
        end = day
        if left:
            lines.append("  left out: " + "; ".join(summary(left, rules, cal)))
    else:
        months = n * 12 if unit == "years" else n
        anchor, extra = start, 0
        if "aug" in cal.closed and cal.law == "ljca":
            if anchor.month == 8:
                anchor = dt.date(anchor.year, 8, 31)
                lines.append(f"  notified in August: the count begins on {show(anchor + ONE)} ({cal.closed['aug']})")
            while True:
                end = add_months(anchor, months + extra)
                augusts = sum(1 for y in range(anchor.year, end.year + 1)
                              if dt.date(y, 8, 31) > anchor and dt.date(y, 8, 1) <= end)
                if augusts == extra:
                    break
                extra = augusts
        end = add_months(anchor, months + extra)
        lines.append(f"  from date to date ({rules['months']}): {show(add_months(anchor, months))}")
        if extra:
            lines.append(f"  August does not run ({cal.closed['aug']}): {extra} month{'s' * (extra > 1)} more, "
                         f"{show(end)}")
        elif "aug" in cal.closed and cal.law != "ljca" and any(dt.date(y, 8, 1) <= end and dt.date(y, 8, 31) > start
                                         for y in range(start.year, end.year + 1)):
            lines.append("  a deadline in months runs from date to date: the August inside it is not added")
    last = end
    if rules["moves"] and cal.why_not(end):
        last = cal.next_working(end)
        lines.append(f"  {show(end)} is not a working day: the deadline moves to the next one ({rules['moves']})"
                     + cal.passed(end, last - ONE))
    return last, lines, left, counted


def main(argv):
    p = argparse.ArgumentParser(prog="count-a-legal-deadline-in-spain", description=__doc__.split("\n\n")[0])
    p.add_argument("case", nargs="?", help="text file with the case as key: value lines")
    p.add_argument("--law", help="39/2015, lec, lrjs, ljca or cc")
    p.add_argument("--from", dest="start", metavar="DATE", help="day of the notification or publication, YYYY-MM-DD")
    p.add_argument("--days", help="the deadline in days")
    p.add_argument("--months", help="the deadline in months")
    p.add_argument("--years", help="the deadline in years")
    p.add_argument("--region", help="regions or places whose holidays count, by name or code: galicia, MD, tenerife")
    p.add_argument("--off", nargs="+", metavar="DATE", help="other days that are not working days there")
    p.add_argument("--natural", action="store_true", help="the law sets the deadline in calendar days")
    p.add_argument("--urgent", action="store_true", help="an urgent matter that August does not stop")
    p.add_argument("--show-days", action="store_true", help="list every day that counts")
    a = p.parse_args(argv)

    terms = {}
    if a.case:
        try:
            with open(a.case, encoding="utf-8") as f:
                lines = f.read().splitlines()
        except OSError as e:
            fail(f"cannot read {a.case}: {e.strerror}")
        for n, line in enumerate(lines, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            k, sep, v = line.partition(":")
            if not sep or key(k) not in KEYS:
                fail(f"{a.case} line {n}: expected one of {', '.join(KEYS)} as key: value")
            terms[key(k)] = v.strip()
    for k, v in (("law", a.law), ("from", a.start), ("days", a.days), ("months", a.months), ("years", a.years),
                 ("region", a.region), ("off", " ".join(a.off) if a.off else None)):
        if v is not None:
            terms[k] = v
    natural = a.natural or yes(terms.get("natural", ""), "natural")
    urgent = a.urgent or yes(terms.get("urgent", ""), "urgent")

    word = key(terms.get("law", ""))
    law = ALIASES.get(word, word.replace("ley-", "").replace("-", "/"))
    if law not in LAWS:
        fail("law: give 39/2015 (administrative), lec (civil courts), lrjs (labour courts), "
             "ljca (administrative courts) or cc (Civil Code)")
    rules = LAWS[law]
    if "from" not in terms:
        fail("from: give the day of the notification or publication as YYYY-MM-DD")
    start = date(terms["from"], "from")
    units = [u for u in ("days", "months", "years") if terms.get(u)]
    if len(units) != 1:
        fail("give the deadline in one of --days, --months or --years")
    unit, n = units[0], whole(terms[units[0]], units[0])
    if natural and (law != "39/2015" or unit != "days"):
        fail("natural: only for a deadline of Ley 39/2015 in days that a law sets in calendar days")
    if urgent and rules["urgent"] is None:
        fail(f"urgent: {rules['title']} has no urgent matters that change the count")
    chosen, names = regions(terms["region"]) if terms.get("region") else (set(), [])
    off = {date(item, "off") for item in terms.get("off", "").replace(",", " ").split()}
    cal = Calendar(law, chosen, off, urgent)

    size = f"{n} {unit if n > 1 else unit[:-1]}"
    if unit == "days":
        size = f"{n} {'calendar' if natural or law == 'cc' else 'working'} day{'s' * (n > 1)}"
    where = " and ".join(names) if names else "no region given"
    out = [f"{rules['title']}: {size} from {show(start)}" + (f", {where}" if rules["skip"] else "")]
    if urgent:
        opened = [CLOSED[k] for k in rules["closed"] if k not in cal.closed]
        out.append(f"  urgent matter: {' and '.join(opened)} count{'s' * (len(opened) == 1)} ({rules['urgent'][0]})")
    if rules["skip"] and cal.why_not(start):
        out.append(f"  {show(start)} is not a working day here: check the day the notification counts as made")
    last, lines, left, counted = count(cal, start, unit, n, natural)
    out += lines
    out.append(f"  last day: {show(last)}")
    if rules["grace"]:
        grace = cal.next_working(last)
        out.append(f"  a filing in court is still on time until 15:00 on {show(grace)} ({rules['grace']})"
                   + cal.passed(last + ONE, grace - ONE))
    if law == "ljca" and urgent:
        other = Calendar(law, chosen, off, urgent)
        other.closed = {}
        if count(other, start, unit, n, natural)[0] != last:
            out.append(f"  if 24 December to 6 January counted in this procedure, the last day would be "
                       f"{show(count(other, start, unit, n, natural)[0])}")
    if a.show_days and counted:
        out.append("  days that count: " + ", ".join(f"{i} {show(d)[:-5]}" for i, d in enumerate(counted, 1)))
    if rules["skip"]:
        years = sorted(set(cal.years) - cal.unknown)
        if years:
            out.append(f"  holidays: national{' and of ' + where if names else ' only'} for "
                       + "; ".join(f"{y} ({HOLIDAYS[y][0]})" for y in years))
        for y in sorted(cal.unknown):
            out.append(f"  no holiday list for {y}: give its holidays with --off, or the count may end too early")
        out.append("  local holidays: two a year in each town; they count only if given with --off")
        if law == "39/2015" and len(names) < 2:
            out.append("  art. 30.6: a holiday where the person lives or where the body sits, either, is left out")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
