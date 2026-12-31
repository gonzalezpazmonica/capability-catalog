#!/usr/bin/env python3
"""Works out a loan or a mortgage with fixed instalments (French amortisation) from its terms: the instalment, what
is paid in interest and in total, the APR (TAE) and what an early repayment saves, and checks the figures that a
lender publishes. It reads its arguments and prints; it writes nothing and uses no network.

Usage: work-out-a-loan [TERMS] [--amount A --rate TIN (--years Y | --months M)] [options]

TERMS is an optional text file with one "key: value" per line, the same keys as the options without their dashes
(amount, rate, years, months, every, opening-fee, upfront, each, yearly, repay, after, keep, repay-fee), and the
figures that the lender publishes, to check them: published-apr, published-instalment, published-total-cost,
published-total-due. Text after # is a comment. An option given on the command line wins over the file.

The APR is the rate X that makes what is received equal, discounted, to everything paid, with the times in years of
twelve equal months, as annex V of Orden EHA/2899/2011 and the directives on credit set out. Money is rounded to the
cent, half up, instalment by instalment, as a schedule of the lender does; the last instalment takes what is left.
A variable rate is worked out as if today's rate stayed the same, which is also how its APR is computed."""
import argparse
import sys
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

CENT = Decimal("0.01")
EVERY = {"month": 12, "quarter": 4, "half-year": 2, "year": 1}
KEYS = ["amount", "rate", "years", "months", "every", "opening-fee", "upfront", "each", "yearly", "repay", "after",
        "keep", "repay-fee"]
PUBLISHED = ["published-apr", "published-instalment", "published-total-cost", "published-total-due"]


def fail(message):
    print("work-out-a-loan: " + message, file=sys.stderr)
    sys.exit(1)


def money(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def show(value):
    return f"{money(value):,.2f}"


def number(text, name, allow_zero=True):
    raw = str(text).strip().replace(" ", "")
    if "," in raw and "." not in raw:  # 2,5 written the Spanish way
        raw = raw.replace(",", ".")
    raw = raw.replace(",", "")
    try:
        value = Decimal(raw)
    except InvalidOperation:
        fail(f"{name}: not a number: {text}")
    if not value.is_finite() or value < 0 or (value == 0 and not allow_zero):
        fail(f"{name}: must be {'zero or ' if allow_zero else ''}more than zero")
    return value


def read_terms(path):
    terms = {}
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError as error:
        fail(f"cannot read {path}: {error.strerror}")
    for n, line in enumerate(lines, 1):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        key, sep, value = line.partition(":")
        key = key.strip().lower().replace("_", "-").replace(" ", "-")
        if not sep or key not in KEYS + PUBLISHED:
            fail(f"{path}:{n}: expected one of {', '.join(KEYS + PUBLISHED)} followed by ':'")
        terms[key] = value.strip()
    return terms


def instalment(balance, rate, periods):
    if periods <= 0:
        return Decimal(0)
    if rate == 0:
        return money(balance / periods)
    factor = (1 + rate) ** periods
    return money(balance * rate * factor / (factor - 1))


def periods_left(balance, rate, pay):
    """How many instalments of the same amount pay off a balance; the last one may be smaller."""
    n, b = 0, balance
    while b > 0:
        n += 1
        b = b + money(b * rate) - pay
        if n > 10000:
            fail("the instalment does not cover the interest")
    return n


def schedule(principal, rate, periods, repay=None):
    """Rows (number, instalment, interest, capital, balance). `repay` is (after, extra, keep): after that instalment
    the extra payment lowers the balance, and the loan keeps its instalment and ends sooner (keep 'instalment') or
    keeps its end and lowers the instalment (keep 'term')."""
    rows, balance, pay = [], money(principal), instalment(principal, rate, periods)
    k, remaining, extra_paid = 0, periods, Decimal(0)
    while balance > 0 and remaining > 0:
        k += 1
        interest = money(balance * rate)
        capital = balance if remaining == 1 else min(balance, pay - interest)
        if capital < 0:
            fail("the instalment does not cover the interest")
        balance -= capital
        remaining -= 1
        rows.append((k, interest + capital, interest, capital, balance))
        if repay and k == repay[0] and balance > 0:
            extra_paid = min(repay[1], balance)
            balance -= extra_paid
            if repay[2] == "term":
                pay = instalment(balance, rate, remaining)
            else:
                remaining = periods_left(balance, rate, pay)
    return rows, extra_paid


def apr(flows):
    """flows: (years, amount) seen from the borrower, positive what is received and negative what is paid."""
    def value(x):
        return sum(float(a) * (1 + x) ** (-t) for t, a in flows)
    low, high = -0.99, 10.0
    if value(low) * value(high) > 0:
        return None
    for _ in range(200):
        mid = (low + high) / 2
        if value(low) * value(mid) <= 0:
            high = mid
        else:
            low = mid
    return Decimal(repr((low + high) / 2 * 100)).quantize(CENT, rounding=ROUND_HALF_UP)


def main(argv):
    p = argparse.ArgumentParser(prog="work-out-a-loan", description=__doc__.split("\n\n")[0],
                                epilog="Example: work-out-a-loan --amount 150000 --rate 2.5 --years 25 --upfront 300 --yearly 250")
    p.add_argument("terms", nargs="?", help="a text file of 'key: value' lines with the terms and the published figures")
    p.add_argument("--amount", help="what is lent")
    p.add_argument("--rate", help="nominal annual interest rate (TIN), in percent")
    p.add_argument("--years", help="term in years")
    p.add_argument("--months", help="term in months")
    p.add_argument("--every", choices=list(EVERY), help="how often an instalment is paid (default month)")
    p.add_argument("--opening-fee", metavar="PERCENT", help="opening fee, in percent of the amount, paid at signing")
    p.add_argument("--upfront", help="other costs paid at signing that the lender requires (appraisal, registry), in money")
    p.add_argument("--each", help="cost paid with each instalment (postage, a required card)")
    p.add_argument("--yearly", help="cost paid at the start of each year (required insurance, account fee), in money")
    p.add_argument("--repay", metavar="AMOUNT", help="an early repayment of this amount")
    p.add_argument("--after", metavar="N", help="made just after instalment N (with --repay)")
    p.add_argument("--keep", choices=["instalment", "term"],
                   help="after the repayment, keep the instalment and end sooner (default), or keep the end and lower the instalment")
    p.add_argument("--repay-fee", metavar="PERCENT", help="compensation charged on the amount repaid early, in percent")
    p.add_argument("--schedule", action="store_true", help="also print every instalment as CSV")
    a = p.parse_args(argv)

    terms = read_terms(a.terms) if a.terms else {}
    for key in KEYS:
        given = getattr(a, key.replace("-", "_"))
        if given is not None:
            terms[key] = given
    if "amount" not in terms or "rate" not in terms or ("years" in terms) == ("months" in terms):
        fail("give the amount, the rate (TIN) and the term in years or in months, as options or in a terms file")
    every = terms.get("every", "month")
    if every not in EVERY:
        fail(f"every: one of {', '.join(EVERY)}")
    keep = terms.get("keep", "instalment")
    if keep not in ("instalment", "term"):
        fail("keep: instalment or term")

    principal = number(terms["amount"], "amount", allow_zero=False)
    tin = number(terms["rate"], "rate")
    per_year = EVERY[every]
    months = number(terms["months"], "months", False) if "months" in terms else number(terms["years"], "years", False) * 12
    if months != months.to_integral_value() or months % (12 // per_year):
        fail(f"the term has to be a whole number of instalments every {every}")
    periods = int(months) // (12 // per_year)
    rate = tin / 100 / per_year
    opening = money(principal * number(terms.get("opening-fee", "0"), "opening-fee") / 100)
    upfront = number(terms.get("upfront", "0"), "upfront")
    each = number(terms.get("each", "0"), "each")
    yearly = number(terms.get("yearly", "0"), "yearly")

    rows, _ = schedule(principal, rate, periods)
    interest = sum(r[2] for r in rows)
    paid = sum(r[1] for r in rows)
    years = Decimal(periods) / per_year
    yearly_times = [t for t in range(int(years) + 1) if t < years]
    costs = opening + upfront + each * periods + yearly * len(yearly_times)
    flows = [(0.0, principal - opening - upfront)]
    flows += [(r[0] / per_year, -(r[1] + each)) for r in rows]
    flows += [(float(t), -yearly) for t in yearly_times if yearly]
    x = apr(flows)

    if years == years.to_integral_value():
        term = f"{years.normalize():f} year{'' if years == 1 else 's'}"
    else:
        term = f"{int(months)} months"
    first, last = rows[0][1], rows[-1][1]
    out = [f"{show(principal)} over {term}, {periods} instalments every {every} at {tin.normalize():f} % nominal (TIN)",
           f"  instalment {show(first)}" + (f", the last {show(last)}" if last != first else "")
           + f"; interest {show(interest)}; paid in instalments {show(paid)}"]
    if costs:
        parts = []
        if opening:
            parts.append(f"opening fee {show(opening)}")
        if upfront:
            parts.append(f"{show(upfront)} at signing")
        if each:
            parts.append(f"{show(each)} with each instalment")
        if yearly:
            parts.append(f"{show(yearly)} a year, {len(yearly_times)} times")
        out.append("  costs counted in the APR: " + ", ".join(parts) + f"; in all {show(costs)}")
    total_cost, total_due = interest + costs, principal + interest + costs
    out.append(f"  total cost of the credit {show(total_cost)}; total amount payable {show(total_due)}")
    out.append(f"  APR (TAE) {x} %" if x is not None else "  APR (TAE): no rate solves the equation with these figures")

    checks = []
    names = {"published-instalment": ("instalment", first), "published-total-cost": ("total cost", total_cost),
             "published-total-due": ("total due", total_due), "published-apr": ("APR", x)}
    for key, (name, worked) in names.items():
        if key not in terms or worked is None:
            continue
        told = number(terms[key], key)
        is_rate = key == "published-apr"
        gap = abs(told - worked)
        said = f"{name} {told:f} %" if is_rate else f"{name} {show(told)}"
        if gap == 0:
            checks.append(said + " matches")
        elif gap <= (Decimal("0.01") if is_rate else Decimal("1.00")):
            checks.append(said + f" matches within rounding ({gap:f}{' points' if is_rate else ''})")
        else:
            checks.append(said + (f" differs by {gap:f} points" if is_rate else f" differs by {show(gap)}"))
    if checks:
        out.append("Published: " + "; ".join(checks) + ".")
        if any("differs" in c for c in checks):
            out.append("  A difference usually means a cost or a date counted otherwise: ask the lender for its calculation.")

    if "repay" in terms:
        extra = number(terms["repay"], "repay", False)
        after = number(terms.get("after", "0"), "after")
        if after != after.to_integral_value() or not 0 < after < periods:
            fail("repay needs after N, a whole number between 1 and the last instalment but one")
        after = int(after)
        new_rows, extra_paid = schedule(principal, rate, periods, repay=(after, extra, keep))
        fee = money(extra_paid * number(terms.get("repay-fee", "0"), "repay-fee") / 100)
        saved = interest - sum(r[2] for r in new_rows)
        if len(new_rows) == after:
            change = "the loan is paid off"
        elif keep == "term":
            change = f"the instalment becomes {show(new_rows[after][1])}"
        else:
            change = f"the loan ends {len(rows) - len(new_rows)} instalments sooner"
        out.append(f"Repaying {show(extra_paid)} after instalment {after}, keeping the {keep}: {change}")
        out.append(f"  interest saved {show(saved)}; compensation {show(fee)}; net saving {show(saved - fee)}")
    if a.schedule:
        out.append("number,instalment,interest,capital,balance")
        out += [f"{k},{money(c)},{money(i)},{money(cap)},{money(b)}" for k, c, i, cap, b in rows]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
