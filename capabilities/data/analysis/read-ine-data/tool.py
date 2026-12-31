#!/usr/bin/env python3
"""Reads what the JSON API of Spain's statistics institute (INE) returns and prints, for each series, its latest
value, the change against the period before and against the same period a year earlier, and where to check it.

It reads files saved from https://servicios.ine.es/wstempus/js/ES/... (DATOS_TABLA, DATOS_SERIE or
DATOS_METADATAOPERACION, with tip=A or without it), or the result of the INE's MCP server, which wraps the same
series. It does not go to the network: whoever runs it downloads first, for example with curl.

Changes are worked out from the rounded values the file holds. Where INE publishes the rate itself (the annual
variation of the CPI, for instance), quote INE's rate, which comes from unrounded figures."""
import argparse
import datetime
import json
import sys
from decimal import Decimal, InvalidOperation

RATE_UNITS = ("tasa", "porcentaje", "%", "puntos")
TYPES = {"definitivo": None, "provisional": "provisional, INE will revise it",
         "avance": "advance estimate, INE will revise it"}
SERIES_PAGE = "https://www.ine.es/consul/serie.do?s="
TABLE_PAGE = "https://www.ine.es/jaxiT3/Tabla.htm?t="


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def load(path):
    try:
        if path == "-":
            raw = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as f:
                raw = f.read()
    except OSError as e:
        fail(f"{path}: {e.strerror}")
    try:
        return json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as e:
        fail(f"{path}: not JSON ({e})")


def walk(node, table=None, out=None):
    """Every series in the document, with the table it came from when the document says so."""
    out = [] if out is None else out
    if isinstance(node, dict):
        if isinstance(node.get("Data"), list) and ("COD" in node or "Nombre" in node):
            out.append((node, table))
            return out
        here = node.get("table_id") or table
        for value in node.values():
            walk(value, str(here) if here is not None else None, out)
    elif isinstance(node, list):
        for value in node:
            walk(value, table, out)
    return out


def day(point):
    """The first day of the period. INE gives it as text with an offset, or as milliseconds at midnight in Madrid:
    adding twelve hours before taking the date in UTC lands on the right day whatever the offset."""
    when = point.get("Fecha")
    if isinstance(when, str) and len(when) >= 10:
        try:
            return datetime.date.fromisoformat(when[:10])
        except ValueError:
            return None
    if isinstance(when, (int, float)) and not isinstance(when, bool):
        return datetime.datetime.fromtimestamp(when / 1000 + 43200, datetime.timezone.utc).date()
    return None


def label(point, when):
    year, period = point.get("Anyo"), point.get("T3_Periodo")
    if year is not None and isinstance(period, str):
        return f"{year}{period.strip()}" if period.strip() else str(year)
    code = point.get("FK_Periodo")
    # The codes INE uses in its tables: 1 to 12 the months, 19 to 22 the quarters, 28 the year.
    if year is not None and isinstance(code, int):
        if 1 <= code <= 12:
            return f"{year}M{code:02d}"
        if 19 <= code <= 22:
            return f"{year}T{code - 18}"
        if code == 28:
            return str(year)
    return when.isoformat() if when else "?"


def number(value):
    if isinstance(value, bool) or value is None:
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def decimals(*values):
    return max(max(-v.as_tuple().exponent, 0) for v in values)


def signed(value, places):
    text = f"{value:+.{places}f}"
    return text.replace("+0." + "0" * places, "0." + "0" * places) if places else text.replace("+0", "0")


def plain(value):
    return format(value, "f")


def points_of(series):
    rows = []
    for p in series.get("Data") or []:
        if not isinstance(p, dict):
            continue
        when = day(p)
        kind = p.get("T3_TipoDato")
        rows.append({"when": when, "label": label(p, when), "value": number(p.get("Valor")),
                     "secret": p.get("Secreto") is True,
                     "kind": kind.strip() if isinstance(kind, str) else None,
                     "kind_code": p.get("FK_TipoDato")})
    rows.sort(key=lambda r: (r["when"] or datetime.date.min, r["label"]))
    unique = {}
    for r in rows:
        unique[(r["when"], r["label"])] = r
    return list(unique.values())


def change(now, then, rate, unit_known):
    places = decimals(now, then)
    diff = now - then
    text = signed(diff, places)
    if rate:
        return text + " points"
    if unit_known and then != 0:
        return f"{text}, {signed((now / then - 1) * 100, 1)} %"
    return text


def describe(series, table, show_all):
    code = str(series.get("COD") or "").strip()
    name = " ".join(str(series.get("Nombre") or "").split())
    unit = series.get("T3_Unidad")
    unit = unit.strip() if isinstance(unit, str) and unit.strip() else None
    scale = series.get("T3_Escala")
    scale = scale.strip() if isinstance(scale, str) and scale.strip() else None
    rate = bool(unit) and any(w in unit.lower() for w in RATE_UNITS)
    if unit:
        what = unit + (f", {scale}" if scale else "")
    elif "FK_Unidad" in series:
        what = f"unit code {series.get('FK_Unidad')}, ask with tip=A for its name"
    else:
        what = "unit not given"
    lines = [f"{code + ' ' if code else ''}{name} ({what})"]
    rows = points_of(series)
    usable = [r for r in rows if r["value"] is not None and not r["secret"]]
    if not rows:
        lines.append("  no values in the file")
        return lines, code, rate
    hidden = [r["label"] for r in rows if r["secret"]]
    empty = [r["label"] for r in rows if r["value"] is None and not r["secret"]]
    if show_all:
        lines.append("  " + "; ".join(f"{r['label']} " + ("secret" if r["secret"] else plain(r["value"]) if r["value"] is not None else "no value") for r in rows))
    if not usable:
        lines.append("  no value that can be read: " + ("secret under statistical confidentiality" if hidden else "all are empty"))
        return lines, code, rate
    last = usable[-1]
    note = TYPES.get((last["kind"] or "").lower(), (last["kind"] or "").lower() or None)
    if last["kind"] is None and last["kind_code"] is not None:
        note = f"type of datum code {last['kind_code']}, ask with tip=A for its name"
    parts = [f"{last['label']} {plain(last['value'])}" + (f" ({note})" if note else "")]
    before = usable[-2] if len(usable) > 1 else None
    if before:
        parts.append(f"against {before['label']} {plain(before['value'])}: {change(last['value'], before['value'], rate, bool(unit))}")
    year_ago = None
    if last["when"]:
        try:
            target = last["when"].replace(year=last["when"].year - 1)
        except ValueError:
            target = None
        year_ago = next((r for r in usable if r["when"] == target), None)
    if year_ago and year_ago is not before:
        parts.append(f"against {year_ago['label']} {plain(year_ago['value'])}: {change(last['value'], year_ago['value'], rate, bool(unit))}")
    elif year_ago is None:
        parts.append("no value a year earlier in the file")
    lines.append("  " + "; ".join(parts))
    if hidden:
        lines.append("  secret under statistical confidentiality: " + ", ".join(hidden))
    if empty:
        lines.append("  without value: " + ", ".join(empty))
    return lines, code, rate


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog="Example: curl -s 'https://servicios.ine.es/wstempus/js/ES/DATOS_SERIE/IPC290750?nult=13&tip=A' > ipc.json && python3 tool.py ipc.json")
    parser.add_argument("files", nargs="+", metavar="FILE", help="JSON saved from the INE API or from its MCP server; - reads standard input")
    parser.add_argument("--table", metavar="ID", help="the table the files were taken from, to print its page")
    parser.add_argument("--all", action="store_true", help="also print every value of each series")
    args = parser.parse_args()
    found, tables, rates = 0, [], False
    for path in args.files:
        document = load(path)
        series = walk(document, args.table)
        if not series:
            fail(f"{path}: no series with data (the API answers a list of series, each with its 'Data')")
        for s, table in series:
            lines, code, rate = describe(s, table, args.all)
            print("\n".join(lines))
            found += 1
            rates = rates or rate
            if table and table not in tables:
                tables.append(table)
    print(f"{found} series. Check each one at {SERIES_PAGE}<code>" + "".join(f"; the table at {TABLE_PAGE}{t}" for t in tables) + ".")
    print("Source: INE, Instituto Nacional de Estadística. Changes come from the rounded values above; where INE publishes the rate, quote its rate.")


if __name__ == "__main__":
    main()
