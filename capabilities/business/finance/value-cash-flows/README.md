# Value dated cash flows

Works out the rate of return of dated cash flows (XIRR, effective annual with days over 365) and their net present value at a given rate, without a model, and lists every rate when the flows change sign more than once. Use it for what an investment with contributions and withdrawals really earned, the cost of a financing with irregular payments, or whether a project pays its required rate (TIR, VAN, rentabilidad de un fondo con aportaciones).

```bash
python3 tool.py FILE [--rate PERCENT] [--on DATE]
```

Each line of the file is a date and an amount: paid out negative, received positive. The value of what is still held goes in as money received on its date. The [sample](sample/) is an invented fund:

```text
# An invented investment fund: what was put in is negative, what came out and the value today positive
date,amount
2021-03-15,-5000
2022-01-10,-2000
2023-06-30,-3000
2024-09-02,1500
2025-02-14,-2000
2026-12-31,13250.30
```

`python3 ../tool.py fund.csv --rate 4` prints:

```text
6 flows from 2021-03-15 to 2026-12-31 (5.80 years): paid out 12,000.00, received 14,750.30, net +2,750.30
Rate of return (XIRR, effective annual, days over 365): 4.99 %
Net present value at 4 %, to 2021-03-15: 470.38; at that rate, what comes in is worth more than what goes out
```

## How it counts

- As the XIRR and XNPV functions of spreadsheets do: every flow is discounted by the days since the first, over a year of 365 days. The tests reproduce the examples of their documentation.
- The rate is the money-weighted return: it weighs each euro by the time it was invested. A fund's published return is time-weighted and leaves out when you put money in, so the two differ when contributions are large or badly timed.
- When the flows change sign more than once, several rates can balance them. The tool lists each one between -99 % and 1,000 %, and the net present value at a chosen rate is then the figure to use.

## What it does not do

- The APR of a loan in Spain counts time in normalised months and includes the costs the lender requires: use `work-out-a-loan`.
- It does not choose the rate a project must pay, nor tell taxes or inflation apart from the return.

Source: Microsoft, [XIRR](https://support.microsoft.com/en-us/office/xirr-function-de1242ec-6477-445b-b11b-a303ad9adc9d) and [XNPV](https://support.microsoft.com/en-us/office/xnpv-function-1b42bbf6-370f-4532-a0eb-d67c16b664b7).
