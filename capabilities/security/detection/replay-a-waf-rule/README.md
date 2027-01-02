# Replay a WAF rule

Replays a WAF rule against the site's own past requests and says how much of that traffic it would have reached: the share and its upper bound on the whole history and on the last day kept apart, the clients and the network it reaches most, and how much of an attack window it covers. Use it before applying any rule, whoever wrote it: an analyst, a vendor, a model or Open Autonomous WAF (WAF rule, false positives, collateral damage, replay, logs).

```bash
python3 tool.py HISTORY --when CONDITION [--when ...] [--skip CONDITION ...] [--window FILE] [--max PERCENT] [--holdout DAYS] [--count FIELD] [--time FIELD] [--client FIELD] [--network FIELD] [--status FIELD]
```

The [sample](sample/) is a week of a small shop, grouped by client and path, and ten minutes in which twenty addresses of one hosting network probe `/.env`, `/wp-login.php` and `/login`. `python3 ../tool.py history.jsonl --when asn=64500 --when "ua~python-requests" --window window.jsonl --count count` prints:

```text
Rule: asn is 64500 and ua contains "python-requests"
History: 30,450 requests on 7 days (2026-12-25 to 2026-12-31, UTC), 78 clients
Matched: 3 requests, 0.00985%; at most 0.029% (Wilson, 95%)
Held out, 2026-12-31: 0 of 4,333; at most 0.0886%
Worst day: 2026-12-27, 3 of 4,464, 0.0672%
Clients reached: 1 of 78, 1.28%; a client matches with all its requests or none
Most reached network: asn 64500, 3 of its 1,011 requests, 0.297%
Window: 937 of 1,213 requests, 77.2%; 925 of 931 answered 4xx, 99.4%; 20 of 30 clients
Passes: at most 0.1% of the whole history and of the days held out.
```

- **Conditions:** `FIELD=VALUE` is equal, `FIELD^PREFIX` starts with, and `FIELD~TEXT` contains, ignoring case. `!` before the sign negates it (`path!^/api/`), `|` separates alternatives (`asn=64500|64501`), and every `--when` must hold. A field can be nested, as `http.path`. Values are compared as the log writes them: `AS64500` is not `64500`.
- **The bound** is the upper end of the Wilson interval at 95%. With little history it stays high, and that is the answer: below 3,838 requests no rule can show less than 0.1%.
- **The days held out** (`--holdout`, the last one by default) are checked alone: a rule can look clean over the week and still reach the day that resembles tomorrow most.
- **Gives:** the share of the history it reaches and its bound, the days held out, the worst day, the clients, the network it reaches most, a warning for networks whose addresses unrelated people share, and how much of the window it covers, with its 4xx.
- **Not for:** detecting the attack, writing the rule in the language of the WAF, or applying it.
- **Keep in mind:** the history has to be normal traffic. Leave out the attack, what the WAF already stopped and the known actors with `--skip` (`--skip action=block --skip ua~UptimeMonitor`), never a customer the rule would reach. A client matches with all its requests or with none, so the requests are not independent: read the clients too. In a sampled log each line is a request really observed, and small groups may be missing.
- It only reads and uses no network. It exits with 1 when the rule does not pass and with 2 when it cannot read what it was given. `python3 tool.py --help` lists its options.
