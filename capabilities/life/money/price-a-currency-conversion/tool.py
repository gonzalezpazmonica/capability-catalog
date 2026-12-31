#!/usr/bin/env python3
"""Prices a currency conversion against the euro reference rate of the European Central Bank, without a model: what a
card payment, a cash withdrawal or a transfer in another currency cost over that rate, in euros and as the percentage
mark-up that Regulation (EU) 2021/1230 uses, and which way out is cheaper when a terminal offers to charge in euros.
It reads its arguments and prints; it writes nothing and uses no network.

Usage: price-a-currency-conversion RATES --foreign AMOUNT CODE --euros AMOUNT [--on DATE] [--receive]
                                         [--offer EUROS --bank-fee PERCENT]
       price-a-currency-conversion RATES --statement FILE [--receive]

RATES is a file of ECB reference rates: the daily or historical CSV, the XML, or lines "CODE rate" under an optional
"date: YYYY-MM-DD" line. Rates are units of the currency per euro. For each conversion the rate used is the latest one
on or before its date, as the Regulation asks.

--foreign and --euros are the two sides of one conversion: 120 USD paid and 115.80 euros taken from the account.
--receive is for money that comes into euros, such as a transfer received or currency sold back; the mark-up is then
what the euros fall short of the reference. --offer is what a terminal or a cash machine offers to charge in euros,
and --bank-fee what your own bank adds when it converts; with both, it says which costs less. --statement is a file of
lines "date, amount, CODE, euros", such as a card statement."""
import re
import sys
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

CENT = Decimal("0.01")


def fail(message):
    print("price-a-currency-conversion: " + message, file=sys.stderr)
    sys.exit(1)


def show(value):
    return f"{Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP):,.2f}"


def pct(value):
    return f"{(Decimal(value) * 100).quantize(CENT, rounding=ROUND_HALF_UP)} %"


def num(text, name):
    raw = str(text).strip().replace(" ", "")
    if "," in raw and "." not in raw:
        raw = raw.replace(",", ".")
    raw = raw.replace(",", "")
    try:
        value = Decimal(raw)
    except InvalidOperation:
        fail(f"{name}: not a number: {text}")
    if not value.is_finite() or value <= 0:
        fail(f"{name}: must be more than zero")
    return value


def day(text, where):
    text = text.strip()
    for form in ("%Y-%m-%d", "%d %B %Y"):
        try:
            return datetime.strptime(text, form).date()
        except ValueError:
            pass
    fail(f"{where}: not a date: {text}")


def read_rates(path):
    """{date: {CODE: rate}} from the ECB's CSV or XML, or from 'CODE rate' lines."""
    try:
        with open(path, encoding="utf-8-sig") as handle:
            text = handle.read()
    except OSError as error:
        fail(f"cannot read {path}: {error.strerror}")
    rates = {}
    if "<Cube" in text:
        for when, body in re.findall(r"<Cube\s+time=['\"](\d{4}-\d{2}-\d{2})['\"]\s*>(.*?)</Cube>", text, re.S):
            rates[day(when, path)] = {c: Decimal(r) for c, r in re.findall(r"currency=['\"]([A-Z]{3})['\"]\s+rate=['\"]([0-9.]+)['\"]", body)}
        return rates
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if lines and lines[0].lower().startswith("date,"):
        head = [h.strip() for h in lines[0].split(",")]
        for n, line in enumerate(lines[1:], 2):
            cells = [c.strip() for c in line.split(",")]
            when = day(cells[0], f"{path}:{n}")
            rates[when] = {code: Decimal(v) for code, v in zip(head[1:], cells[1:]) if code and re.fullmatch(r"[0-9.]+", v or "")}
        return rates
    when, table = None, {}
    for n, line in enumerate(lines, 1):
        key, _, value = line.replace(":", " ", 1).partition(" ") if line.lower().startswith("date") else (None, None, None)
        if key is not None and key.lower() == "date":
            when = day(value, f"{path}:{n}")
            continue
        parts = re.split(r"[\s,;:]+", line)
        if len(parts) < 2 or not re.fullmatch(r"[A-Za-z]{3}", parts[0]):
            fail(f"{path}:{n}: expected a currency code and its rate per euro")
        table[parts[0].upper()] = num(parts[1], f"{path}:{n}")
    if not table:
        fail(f"{path}: no rates")
    if when is None:
        fail(f"{path}: say the date of the rates with a line 'date: YYYY-MM-DD'")
    rates[when] = table
    return rates


def reference(rates, code, on):
    days = sorted(d for d, t in rates.items() if code in t and (on is None or d <= on))
    if not days:
        fail(f"no ECB rate for {code}" + (f" on or before {on}" if on else ""))
    return days[-1], rates[days[-1]][code]


def price(foreign, code, euros, rate, receive):
    at_reference = foreign / rate
    mark = (at_reference / euros - 1) if receive else (euros / at_reference - 1)
    return at_reference, mark


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 1
    rates = read_rates(argv[0])
    args, opts = argv[1:], {}
    while args:
        arg = args.pop(0)
        if arg == "--receive":
            opts["receive"] = True
        elif arg == "--foreign":
            if len(args) < 2:
                fail("--foreign needs an amount and a currency code")
            opts["foreign"] = (num(args.pop(0), "--foreign"), args.pop(0).upper())
        elif arg in ("--euros", "--on", "--offer", "--bank-fee", "--statement"):
            if not args:
                fail(f"{arg} needs a value")
            opts[arg[2:]] = args.pop(0)
        else:
            fail(f"unknown argument {arg}")
    receive = opts.get("receive", False)
    if "statement" in opts:
        return statement(rates, opts["statement"], receive)
    if "foreign" not in opts:
        fail("give --foreign AMOUNT CODE with --euros, or with --offer and --bank-fee; or --statement FILE")
    if "euros" not in opts and "offer" not in opts:
        fail("give --euros (what was charged or received) or --offer with --bank-fee (to choose)")
    foreign, code = opts["foreign"]
    on = day(opts["on"], "--on") if "on" in opts else None
    when, rate = reference(rates, code, on)
    at_reference = foreign / rate
    lag = f", the latest on or before {on}" if on and when != on else ""
    print(f"ECB reference rate for {code} on {when}: {rate:f} per euro{lag}. "
          f"{show(foreign)} {code} at that rate is {show(at_reference)} euros.")
    if "euros" in opts:
        euros = num(opts["euros"], "--euros")
        mark = price(foreign, code, euros, rate, receive)[1]
        if receive:
            print(f"You got {show(euros)}: {show(at_reference - euros)} less, a mark-up of {pct(mark)} over the ECB rate.")
        else:
            print(f"Charged {show(euros)}: {show(euros - at_reference)} more, a mark-up of {pct(mark)} over the ECB rate.")
    if "offer" in opts or "bank-fee" in opts:
        if "offer" not in opts or "bank-fee" not in opts or receive:
            fail("to choose, give both --offer and --bank-fee, for a payment")
        offer = num(opts["offer"], "--offer")
        fee = Decimal(str(opts["bank-fee"]).replace(",", ".")) / 100
        own = at_reference * (1 + fee)
        if own < offer:
            cheaper = f"Paying in {code} costs {show(offer - own)} less."
        elif offer < own:
            cheaper = f"The offer in euros costs {show(own - offer)} less."
        else:
            cheaper = "Both cost the same."
        print(f"Offer to charge in euros: {show(offer)}, a mark-up of {pct(offer / at_reference - 1)}. "
              f"Paying in {code}, with your bank adding {pct(fee)}: {show(own)}. {cheaper}")
    print("Regulation (EU) 2021/1230 makes this rate the measure of conversion charges for card payments in currencies "
          "of the Union; for other currencies it serves to compare.")
    return 0


def statement(rates, path, receive):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            lines = handle.read().splitlines()
    except OSError as error:
        fail(f"cannot read {path}: {error.strerror}")
    total_ref = total_paid = Decimal(0)
    count = 0
    for n, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#") or not any(c.isdigit() for c in line):
            continue
        cells = [c.strip() for c in re.split(r"[;,\t]", line) if c.strip()]
        if len(cells) != 4:
            fail(f"{path}:{n}: expected date, amount, currency code and euros")
        when = day(cells[0], f"{path}:{n}")
        foreign, code, euros = num(cells[1], f"{path}:{n}"), cells[2].upper(), num(cells[3], f"{path}:{n}")
        used, rate = reference(rates, code, when)
        at_reference, mark = price(foreign, code, euros, rate, receive)
        note = "" if used == when else f" (rate of {used})"
        print(f"{when} {show(foreign)} {code}: {show(euros)} euros against {show(at_reference)} at {rate:f}{note}, mark-up {pct(mark)}")
        total_ref += at_reference
        total_paid += euros
        count += 1
    if not count:
        fail(f"{path}: no conversions")
    gap = (total_ref - total_paid) if receive else (total_paid - total_ref)
    print(f"{count} conversions: {show(total_paid)} euros against {show(total_ref)} at the ECB rate, "
          f"{show(gap)} {'less' if receive else 'more'} ({pct(gap / total_ref)}).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
