# Price a currency conversion

Prices a currency conversion against the euro reference rate of the ECB, without a model: what a card payment, a cash withdrawal or a transfer in another currency cost over that rate, in euros and as a percentage mark-up, which of an offer to charge in euros and your bank's own conversion costs less, and what a whole card statement paid. Use it at the till, after a transfer, or with a statement (comisión de cambio, conversión dinámica de divisa, tipo de cambio del BCE).

```bash
python3 tool.py RATES --foreign AMOUNT CODE --euros AMOUNT [--on DATE] [--receive]
python3 tool.py RATES --foreign AMOUNT CODE --offer EUROS --bank-fee PERCENT
python3 tool.py RATES --statement FILE [--receive]
```

`RATES` is a file of ECB reference rates. It can be the ECB's daily or historical CSV, its XML, or lines `CODE rate` under a line `date: YYYY-MM-DD`. Rates are units of each currency per euro. The [sample](sample/) holds the rates of 30 December 2026, as the ECB's page showed them, and an invented card statement:

```text
# An invented card statement: date, amount in the currency, currency, euros taken from the account
date,amount,currency,euros
2026-12-30,120.00,USD,115.80
2026-12-30,2450,CZK,101.95
2026-12-31,64.00,GBP,78.33
2026-12-31,35.00,CHF,38.92
```

`python3 ../tool.py ecb-2026-12-30.txt --statement card-statement.csv` prints:

```text
2026-12-30 120.00 USD: 115.80 euros against 113.24 at 1.0597, mark-up 2.26 %
2026-12-30 2,450.00 CZK: 101.95 euros against 100.04 at 24.489, mark-up 1.90 %
2026-12-31 64.00 GBP: 78.33 euros against 76.69 at 0.83448 (rate of 2026-12-30), mark-up 2.13 %
2026-12-31 35.00 CHF: 38.92 euros against 38.00 at 0.9210 (rate of 2026-12-30), mark-up 2.42 %
4 conversions: 335.00 euros against 327.98 at the ECB rate, 7.02 more (2.14 %).
```

At a terminal in Prague that offers to charge 2,450 CZK as 104.90 euros, `--foreign 2450 CZK --offer 104.90 --bank-fee 3` says the offer carries 4.85 %. Paying in koruna through a bank that adds 3 % costs 103.05, which is 1.85 less.

## How it counts

- The value at the reference is the amount in the currency divided by the ECB rate. The mark-up is what was charged over that value, or with `--receive` what the euros fall short of it, as a percentage of the value. That is how Regulation (EU) 2021/1230 asks banks and terminals to express their conversion charges.
- The rate used is the latest the ECB published on or before the date of the conversion. On weekends and TARGET holidays, that is the previous working day, and the output says so.
- The ECB's files are at its page of reference rates: the latest day, the last 90 days, or the whole history.

## What it does not do

- It does not download the rates.
- It does not separate a fixed fee from the conversion: the mark-up includes everything charged. Subtract a known fixed fee from the euros first to see the conversion alone.
- The ECB rate is the yardstick for disclosure, not a price the bank must match.

Source: [ECB, euro foreign exchange reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html); [Regulation (EU) 2021/1230](https://eur-lex.europa.eu/eli/reg/2021/1230/oj/eng), art. 4.
