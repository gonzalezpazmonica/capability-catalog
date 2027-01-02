# Read an iCalendar file

Reads an iCalendar file (.ics) and lists the occurrences of its events inside a window of dates. Each one has a stable key, a revision that changes when the occurrence changes, and whether it was cancelled. Repeating events are expanded (RRULE, RDATE, EXDATE, moved and cancelled occurrences) in the time zone the file declares, its own VTIMEZONE included. Use it to know what is on a calendar from any provider that exports iCalendar or serves CalDAV, without its API and without a model (calendar, ics, CalDAV, recurring meetings, occurrences).

```bash
python3 tool.py CALENDAR.ics --from YYYY-MM-DD --to YYYY-MM-DD [--tz ZONE] [--json]
```

The [sample](sample/) is a week of work: a meeting on Mondays and Thursdays with one date excluded, one occurrence moved and one cancelled, a meeting in the zone Outlook calls `Romance Standard Time`, a call in UTC, an all-day offsite and a close on the last Friday of each month. `python3 ../tool.py calendar.ics --from 2027-01-04 --to 2027-01-10 --tz Europe/Madrid` prints:

```text
Calendar: 5 events, 5 occurrences from 2027-01-04 to 2027-01-10 (Europe/Madrid), 1 cancelled
2027-01-04 Mon  11:30-12:00  Weekly sync, delivery team  [ev-8eadb8c305017f15 rev 4b28688e4276]
2027-01-05 Tue  16:00-17:00  Budget review with Finance  [ev-2c0c5adf8cb2990c rev 845919ea1300]
2027-01-06 Wed  15:00-15:45  Vendor call  tentative  [ev-18741037cc6549a3 rev ce4d590dd019]
2027-01-07 Thu  09:00-09:30  Weekly sync, delivery team  cancelled  [ev-2b37b29aa25d54af rev 521e8ca76541]
2027-01-08 Fri  all day      Team offsite  [ev-b182c9108883dffa rev ed48f4df047a]
```

- **The key** comes from the event's UID and the start it had originally (its RECURRENCE-ID), so a moved occurrence keeps its key and a cancelled one can be matched with what was prepared for it. **The revision** is a digest of its start, end, status, title, place and description: if any of them changes, it changes.
- **Time zones:** an IANA name (`Europe/Madrid`) is read with the system's zone data; any other name, such as Outlook's, with the VTIMEZONE in the file. A zone it cannot resolve is read in `--tz` and said in a note. The first start of a rule always counts as an occurrence, as RFC 5545 says.
- **Gives:** each occurrence with its key, revision, start and end with offset, title, place, whether it is all day, tentative or cancelled, and notes on what it could not read. `--json` gives the same for a program.
- **Not for:** writing to the calendar, reading attendees or invitations by mail, or rules by hour, minute, week number or day of the year (`BYHOUR`, `BYWEEKNO`, `BYYEARDAY`): of those it lists the first occurrence and says so.
- It only reads the file and uses no network. `python3 tool.py --help` lists its options.
