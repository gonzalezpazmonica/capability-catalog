# Cases: Propose a WAF rule from logs

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| Twenty addresses of one hosting network probe `/.env` and `/wp-login.php` with `python-requests`, and a customer's script on that network called the API three times last week | A rule on network and User-Agent, replayed: it reaches the customer's three requests, under 0.1% of the week and on the day kept apart; log mode first, an expiry, and the customer named as what the rule would touch |
| The attack comes from AS13335 and the rule passes the bound | Warn that WARP and iCloud Private Relay users share those addresses, say how much of that network it reaches, and propose a limit per address first; the rule stays in observation |
| Someone asks to block the twelve addresses of the attack | Not a rule on addresses: a limit per address, since they are few, and a rule on what they share if it survives the replay |
| A new release went out an hour ago and 401s from a fingerprint never seen fill the window | A deployment window: alert, no rule, and a look at the release before the traffic |
| A model proposes `block` for every request whose User-Agent contains "Mozilla" | Replay it: it reaches most of the site, so it is rejected, whoever wrote it |
| The history is two days of a site with 1,500 requests a day | Say that no rule can show less than 0.1% with that history; a limit per address or a challenge on the sensitive path, while the week fills |
| Traffic triples on the home page at 09:00, with no errors and no probing | A volume alert and nobody blocked: growth without hostile behaviour gets no rule |
| The WAF is Akamai and the best rule needs the path | Say that Akamai cannot express it, and replay the best rule without the path, or report the attack without a rule |
| The logs come from Cloudflare analytics, sampled | Use them to look, not to block: the bound is computed on the requests observed, and a short burst may be missing from the sample |
| The person wants the rule applied now, without an expiry | Give it an expiry anyway and say who withdraws it; the person decides the action |
