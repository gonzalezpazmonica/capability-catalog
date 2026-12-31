# Count a legal deadline in Spain

Counts when a legal deadline in Spain runs out, by the rules of the law that sets it, without a model: Ley 39/2015 for administrative procedure, the LEC for civil courts, the LRJS for labour courts, the LJCA for administrative courts and the Civil Code for private law. It starts the day after the notification, leaves out Saturdays, Sundays and the holidays of the region in 2026 and 2027, and August and 24 December to 6 January where the law closes them. It moves a last day that is not a working day and says until when a filing in court is still on time. Use it to know when a deadline ends or to check a count (plazo, días hábiles, vencimiento, agosto inhábil, recurso, alegaciones).

```bash
python3 tool.py [CASE] --law LAW --from DATE (--days N | --months N | --years N) [options]
```

The case goes as options or in a text file of `key: value` lines; an option on the command line wins over the file. The [sample](sample/) is an appeal notified in Cantabria in July 2027:

```text
# An appeal against a judgment of a civil court in Cantabria (recurso de apelación: twenty days
# from the notification, LEC art. 458.1), notified on Thursday 15 July 2027.
law: lec
from: 2027-07-15
days: 20
region: cantabria
```

`python3 ../tool.py appeal-cantabria-2027-07.txt` prints:

```text
LEC (civil courts): 20 working days from Thu 15 Jul 2027, Cantabria
  counting starts on Fri 16 Jul 2027, the day after (LEC 133.1)
  left out: Wed 28 Jul 2027, Día de las Instituciones de Cantabria; 1 Aug to 31 Aug 2027, August (LEC 130.2); 9 Saturdays and Sundays (LEC 130.2)
  last day: Tue 14 Sep 2027
  a filing in court is still on time until 15:00 on Thu 16 Sep 2027 (LEC 135.5); skipping Wed 15 Sep 2027, La Bien Aparecida
  holidays: national and of Cantabria for 2027 (BOE-A-2026-21254, BOE-A-2026-23826)
  local holidays: two a year in each town; they count only if given with --off
```

Two holidays of Cantabria change the result: 28 July does not count, and 15 September moves the last moment to file to the 16th.

## Options

| Option or key | What it is |
|---|---|
| `--law` | `39/2015` (administrative procedure), `lec` (civil courts), `lrjs` (labour courts), `ljca` (administrative courts) or `cc` (Civil Code) |
| `--from` | The day of the notification or publication, as YYYY-MM-DD. The count starts the next day |
| `--days`, `--months` or `--years` | The deadline |
| `--region` | The regions or places whose holidays count, by name or code: `galicia`, `MD`, `tenerife`, `aran`. Two, separated by a comma, for the residence of the person and the seat of the body: a holiday in either is left out (art. 30.6 of Ley 39/2015) |
| `--off` | Other days that are not working days there: the two local holidays of the town, or the holidays of a year the tool does not know |
| `--natural` | A deadline of Ley 39/2015 that a law sets in calendar days |
| `--urgent` | An urgent matter: the actions of LEC 131.2, the labour proceedings that LRJS 43.4 lists (dismissal, substantial changes, holidays, collective disputes, fundamental rights and others), or the procedure for fundamental rights of the LJCA |
| `--show-days` | Every day that counts, numbered |

## How it counts

| Law | Days | Months and years | A last day that is not a working day | Filing in court |
|---|---|---|---|---|
| Ley 39/2015 | Working days: no Saturdays, Sundays or holidays (art. 30.2). Calendar days only when a law says so | From the day after, ending on the same day of the month as the notification, or the last day of the month (art. 30.4) | Moves to the next working day (art. 30.5) | No extra time |
| LEC | No Saturdays, Sundays, holidays, August, or 24 December to 6 January (art. 130.2). In urgent matters only Saturdays, Sundays and holidays are left out (art. 133.2) | From date to date (art. 133.3) | Moves (art. 133.4) | Until 15:00 of the next working day (art. 135.5) |
| LRJS | No Saturdays, Sundays or holidays (LOPJ 182.1), nor August or 24 December to 6 January, except in the proceedings that art. 43.4 lists | From date to date (LOPJ 185.1) | Moves (LOPJ 185.2) | Until 15:00 of the next working day (art. 45.1) |
| LJCA | No Saturdays, Sundays or holidays (LOPJ 182.1), or 24 December to 6 January (LOPJ 183). August does not run, except in the procedure for fundamental rights (art. 128.2) | From date to date, one month more for each August inside; a notification in August starts the count on 1 September | Moves (LOPJ 185.2) | The tool does not count on extra time |
| Civil Code | Calendar days (art. 5.1) | From date to date (art. 5.1) | Does not move: non-working days are not left out (art. 5.2) | No extra time |

- **Holidays.** The national and regional ones of 2026 and 2027, and those of the islands of Canarias and of Arán, as the BOE published them: for 2027, the labour holidays ([BOE-A-2026-21254](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-21254)) and the State's calendar of non-working days built on them ([BOE-A-2026-23826](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-23826)); for 2026, the State's calendar ([BOE-A-2025-23702](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2025-23702)). Without a region only the national ones are left out, and for a year the tool does not know, none: it says so, because the count may then end too early.
- **Months in the LEC and the LRJS** run from date to date: the August inside them does not lengthen them, and the tool says so whenever August falls inside. It is the reading of art. 133.3 LEC; if a court holds that August lengthens your deadline, its date is later than the tool's, never earlier.
- **The procedure for fundamental rights of the LJCA.** Art. 128.2 makes August a working day there and says nothing of 24 December to 6 January, which art. 183 LOPJ closes for every judicial action except those a procedural law declares urgent. The tool leaves those days out and also gives the date if they counted, which is the earlier one.

## What it does not do

- It does not choose the law, the deadline or whether the matter is urgent: they come from the act that was notified and the law that governs it.
- It does not know when a notification counts as made, by LexNET, through an electronic office, by post or by publication. Give that day; when it is not a working day there, the tool warns.
- It leaves out criminal procedure, deadlines in hours, and what suspends or interrupts a deadline, such as the request for conciliation in a dismissal or a force majeure.
- It does not know local holidays, two a year in each town and published by each region, nor the holidays of a year after 2027.

Before acting on a date that matters, check it with a lawyer, a procurador or the office that will receive the filing.

Sources: [Ley 39/2015, art. 30](https://www.boe.es/buscar/act.php?id=BOE-A-2015-10565#a30); [LEC, arts. 130 to 135](https://www.boe.es/buscar/act.php?id=BOE-A-2000-323#a130); [LRJS, arts. 43 and 45](https://www.boe.es/buscar/act.php?id=BOE-A-2011-15936#a43); [LJCA, art. 128](https://www.boe.es/buscar/act.php?id=BOE-A-1998-16718#a128); [LOPJ, arts. 182 to 185](https://www.boe.es/buscar/act.php?id=BOE-A-1985-12666#acientoochentaydos); [Civil Code, art. 5](https://www.boe.es/buscar/act.php?id=BOE-A-1889-4763#a5).
