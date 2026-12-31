# Work out a loan or a mortgage

Works out a loan or a mortgage with fixed instalments (French amortisation) from its terms: the instalment, the interest and the total payable, the APR (TAE) with the costs that count in it, and what an early repayment saves after its compensation, without a model. Given the figures that a lender publishes, it says whether they match. Use it to compare offers, to check a representative example or a FEIN, or to decide whether to shorten the term or lower the instalment (hipoteca, préstamo personal, cuota, TAE, amortización anticipada).

```bash
python3 tool.py [TERMS] [--amount A --rate TIN (--years Y | --months M)] [options]
```

The terms go as options or in a text file of `key: value` lines; an option on the command line wins over the file. The [sample](sample/) is the representative example of a fixed-rate mortgage in the information sheet that BBVA dated 2 December 2026, without optional products:

```text
# Representative example of a fixed-rate mortgage in the FIPRE of BBVA dated 2 December 2026,
# without optional products. Figures as the bank publishes them.
amount: 150000
rate: 3.95
years: 25
upfront: 391.92     # land registry note 16.82 and appraisal 375.10
each: 0.96          # postage with each instalment
yearly: 540         # account maintenance 240 and home insurance 300, every year
published-total-cost: 100465.82
published-total-due: 250465.82
published-apr: 4.63
```

`python3 ../tool.py bbva-fixed-2026-12.txt --repay 20000 --after 60 --repay-fee 2` prints:

```text
150,000.00 over 25 years, 300 instalments every month at 3.95 % nominal (TIN)
  instalment 787.62, the last 787.52; interest 86,285.90; paid in instalments 236,285.90
  costs counted in the APR: 391.92 at signing, 0.96 with each instalment, 540.00 a year, 25 times; in all 14,179.92
  total cost of the credit 100,465.82; total amount payable 250,465.82
  APR (TAE) 4.63 %
Published: total cost 100,465.82 matches; total due 250,465.82 matches; APR 4.63 % matches.
Repaying 20,000.00 after instalment 60, keeping the instalment: the loan ends 51 instalments sooner
  interest saved 20,465.91; compensation 400.00; net saving 20,065.91
```

The three figures that the bank publishes match to the cent.

## Options

| Option or key | What it is |
|---|---|
| `--amount`, `--rate`, `--years` or `--months` | What is lent, the nominal annual rate (TIN) in percent, and the term |
| `--every month\|quarter\|half-year\|year` | How often an instalment is paid; a month by default |
| `--opening-fee` | Opening fee, in percent of the amount, paid at signing |
| `--upfront` | Other costs paid at signing that the lender requires, such as the appraisal or the registry note |
| `--each` | A cost paid with each instalment, such as postage |
| `--yearly` | A cost paid at the start of each year, such as a required insurance or the fee of the account |
| `--repay`, `--after`, `--keep`, `--repay-fee` | An early repayment after instalment N, keeping the instalment (the loan ends sooner) or the term (the instalment falls), and its compensation in percent |
| `published-apr`, `published-instalment`, `published-total-cost`, `published-total-due` | In the file only: the figures the lender publishes, to check them |
| `--schedule` | Every instalment as CSV |

## How it counts

- Each instalment is rounded to the cent, half up, as a lender's schedule does, and the last one takes what is left.
- The APR is the rate that makes what is received, the amount less the opening fee and the costs at signing, equal to everything paid, discounted. Time runs in years of twelve equal months, as annex V of Orden EHA/2899/2011 sets out. The APR is given with two decimals, rounded half up.
- A variable rate is worked out as if today's rate stayed the same, which is also how its APR is published.
- A difference with a published figure usually means a cost or a date counted otherwise. Ask the lender for the assumptions behind its figure.

## What it does not do

- It does not decide which costs count in the APR. Those the lender requires to grant the loan count, and the information sheet lists them. Optional products count only in the figures that include them.
- It does not check the limits on compensation for early repayment, which depend on the kind of loan and on the year. Give the one in the contract.
- It does not handle steps, grace periods or a final balloon.

Source: [Orden EHA/2899/2011, annex V](https://www.boe.es/eli/es/o/2011/10/28/eha2899); the sample, [BBVA's information sheet](https://www.bbva.es/gl/content/dam/public-web/bbvaes/documents/productos/hipotecas/FIPRE.pdf).
