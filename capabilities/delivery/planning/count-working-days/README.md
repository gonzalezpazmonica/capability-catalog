# Count working days

Counts the working days between two dates, or finds the date a number of working days away, leaving out weekends and the holidays you give. Use it for deadlines, sprint capacity or delivery dates (business days, calendar, due date).

```bash
python3 tool.py FROM TO_OR_DAYS [--off YYYY-MM-DD…] [--off-file FILE]
```

For example, `python3 tool.py 2026-12-21 2027-01-08 --off 2026-12-25 2027-01-01 2027-01-06` prints:

```text
12 working days in 19 days: 4 at weekends, 3 holidays
```

- **Gives:** the count with both ends included, or the date reached.
- **Not for:** knowing the holidays of a place, or legal deadlines in Spain, which [`count-a-legal-deadline-in-spain`](../../../law/general/count-a-legal-deadline-in-spain/) counts by the rules of their law.
- **Keep in mind:** holidays must be given: it knows none.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
