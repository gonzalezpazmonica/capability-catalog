#!/usr/bin/env python3
"""Works out the rate of return of dated cash flows (XIRR: effective annual, days counted over 365) and their net
present value at a given rate, without a model. It says what an investment with contributions and withdrawals really
earned, what a financing costs, or whether a project pays the rate it must. It reads its arguments and prints; it
writes nothing and uses no network.

Usage: value-cash-flows FILE [--rate PERCENT] [--on DATE]

FILE has one flow per line: a date (YYYY-MM-DD) and an amount, separated by a comma, a semicolon, a tab or spaces.
Money paid out is negative and money received is positive; the value of what is still held, on its date, goes in as
money received. Lines that start with # and a header without digits are ignored. --rate gives the net present value
at that annual rate, to the first date or to --on DATE. When the flows change sign more than once, more than one rate
can solve them, and every one found between -99 % and 1,000 % is listed.

It follows the convention of the XIRR and XNPV functions of spreadsheets. The APR of a loan in Spain counts its
time otherwise: use work-out-a-loan for that."""
import sys
from datetime import date
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

CENT = Decimal("0.01")


def fail(message):
    print("value-cash-flows: " + message, file=sys.stderr)
    sys.exit(1)


def show(value):
    return f"{Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP):,.2f}"


def rate_text(r):
    return f"{Decimal(repr(r * 100)).quantize(CENT, rounding=ROUND_HALF_UP)} %"


def parse_amount(text, where):
    raw = text.strip().replace(" ", "")
    if "," in raw and "." not in raw:
        raw = raw.replace(",", ".")
    raw = raw.replace(",", "")
    try:
        return Decimal(raw)
    except InvalidOperation:
        fail(f"{where}: not an amount: {text}")


def read(path):
    flows = []
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError as error:
        fail(f"cannot read {path}: {error.strerror}")
    for n, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for sep in (";", "\t", ","):
            if sep in line:
                parts = [p for p in (x.strip() for x in line.split(sep, 1)) if p]
                break
        else:
            parts = line.split(None, 1)
        if len(parts) != 2:
            fail(f"{path}:{n}: expected a date and an amount")
        if not any(c.isdigit() for c in line):
            continue  # a header
        try:
            when = date.fromisoformat(parts[0])
        except ValueError:
            if not flows and not any(c.isdigit() for c in parts[0]):
                continue
            fail(f"{path}:{n}: not a date as YYYY-MM-DD: {parts[0]}")
        flows.append((when, parse_amount(parts[1], f"{path}:{n}")))
    return flows


def npv(flows, r, origin):
    return sum(float(a) / (1 + r) ** ((d - origin).days / 365) for d, a in flows)


def rates(flows, origin):
    """Every rate between -99 % and 1,000 % where the net present value crosses zero."""
    grid = [-0.99 + i * 0.001 for i in range(990)] + [i * 0.001 for i in range(1, 1001)] + [1 + i * 0.01 for i in range(1, 901)]
    found = []
    prev_r, prev_v = grid[0], npv(flows, grid[0], origin)
    for r in grid[1:]:
        v = npv(flows, r, origin)
        if v == 0:
            found.append(r)
        elif prev_v * v < 0:
            low, high, vlow = prev_r, r, prev_v
            for _ in range(100):
                mid = (low + high) / 2
                vm = npv(flows, mid, origin)
                if vlow * vm <= 0:
                    high = mid
                else:
                    low, vlow = mid, vm
            found.append((low + high) / 2)
        prev_r, prev_v = r, v
    return found


def main(argv):
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__.strip())
        return 0
    path, annual, on = None, None, None
    args = list(argv)
    while args:
        arg = args.pop(0)
        if arg in ("--rate", "--on"):
            if not args:
                fail(f"{arg} needs a value")
            value = args.pop(0)
            if arg == "--rate":
                annual = parse_amount(value, "--rate")
            else:
                try:
                    on = date.fromisoformat(value)
                except ValueError:
                    fail(f"--on: not a date as YYYY-MM-DD: {value}")
        elif arg.startswith("--"):
            fail(f"unknown option {arg}")
        elif path is None:
            path = arg
        else:
            fail("give one file of flows")
    if path is None:
        fail("give a file with one date and one amount per line")
    flows = sorted(read(path))
    if len(flows) < 2:
        fail("it needs at least two flows")
    first, last = flows[0][0], flows[-1][0]
    out_money = -sum(a for d, a in flows if a < 0)
    in_money = sum(a for d, a in flows if a > 0)
    years = (last - first).days / 365
    print(f"{len(flows)} flows from {first} to {last} ({years:.2f} years): paid out {show(out_money)}, "
          f"received {show(in_money)}, net {'+' if in_money >= out_money else ''}{show(in_money - out_money)}")
    signs = [a > 0 for d, a in flows if a != 0]
    changes = sum(1 for x, y in zip(signs, signs[1:]) if x != y)
    if changes == 0:
        print("No rate of return: every flow goes the same way.")
    else:
        found = rates(flows, first)
        if not found:
            print("No rate between -99 % and 1,000 % makes the flows balance.")
        elif len(found) == 1:
            print(f"Rate of return (XIRR, effective annual, days over 365): {rate_text(found[0])}")
        else:
            print("Rates that make the flows balance: " + ", ".join(rate_text(r) for r in found)
                  + f". The flows change sign {changes} times, so no single rate describes them; use the net present value.")
    if annual is not None:
        origin = on or first
        value = npv(flows, float(annual) / 100, origin)
        print(f"Net present value at {annual.normalize():f} %, to {origin}: {show(Decimal(repr(value)))}"
              + ("; at that rate, what comes in is worth more than what goes out" if value > 0
                 else "; at that rate, what goes out is worth more than what comes in" if value < 0 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
