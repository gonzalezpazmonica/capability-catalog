---
name: propose-a-waf-rule-from-logs
description: "Turns a change in a website's traffic into a rule for the WAF it already has, and into evidence a person can decide on: what grew against the same hour of past days, the hostile behaviour it also needs, the conditions that WAF can express, how much of the site's own past traffic the rule would have reached (replayed, with an upper bound, and on a day kept apart), the action nobody notices first, and an expiry. Use it when probing, credential stuffing or scraping hits a site behind Cloudflare, AWS WAF, Akamai, Cloud Armor or another WAF, or to check a rule someone proposes (WAF rule, web application firewall, false positives, rate limit, Open Autonomous WAF)."
---

# Propose a WAF rule from logs

A rule written while the attack is still going on stops the attacker and, with the same stroke, the customers who share its network, its browser or the page it hits. So a rule is judged by how much of the site's usual traffic it would reach, counted on that site's own past requests, and a person decides with that figure in front of them. A model may argue for or against a rule; it never writes or approves one.

## 0. Before the first alert

- **What the WAF can express.** Cloudflare, AWS WAF, F5 Distributed Cloud and Google Cloud Armor take the TLS fingerprint (JA4), the network (ASN), the User-Agent, the method and the path, though Cloud Armor takes JA4 only in global backend policies; Azure Front Door all but the path; Akamai has neither path nor JA4; Imperva Cloud WAF only network and method; Fastly Next-Gen WAF, Azure Application Gateway and BIG-IP neither network nor fingerprint, and with them few rules survive the replay. The plan matters too: JA4 in Cloudflare needs Bot Management on Enterprise.
- **The logs.** Full request logs with time, client address, network, fingerprint, User-Agent, method, path and status. A sampled source, such as Cloudflare's analytics, is enough to try things and not to decide: small groups and short bursts fall out of the sample. AWS WAF's own log has no status from the origin; take it from CloudFront or the load balancer.
- **The site's map:** its path prefixes and its sensitive paths (login, password reset, checkout, anything that spends money or issues keys). Without them, an abuse of the login page looks like a busy day.
- **Known actors:** the site's own integrations, its monitoring, the scanner it hired, the crawlers it wants. Each is a door nobody watches, so each is as narrow as it can be and expires. A request from a search engine's network is not its crawler until it is verified as its operator documents.
- **Release days.** A new version of the app brings a fingerprint nobody has seen and, if it breaks, a run of 401s: just what an attack looks like. While a deployment lasts, alerts and no rules.

## 1. What changed, and whether it is hostile

- **A short window against the same hour of past days.** Ten minutes, value by value (fingerprint, network, User-Agent, method, path), against the same hour of the previous week; against the same weekday only with two weeks of history or more. A value counts when it grows by a clear effect (Cohen's h of at least 0.35) and reaches about 50 requests in the window.
- **Growth is not hostility.** Two signals of behaviour are needed besides, and one of them hostile: many errors, probing for paths the site does not have, or insistence on a sensitive path.
- **Volume alone raises an alert, never a rule.** Three times the usual for that hour, 300 requests more and above its 95th percentile says something is happening, not who is doing it.
- **Leave out** what the WAF already stopped and the known actors before counting anything.

## 2. Candidate rules

- **Combinations of one to five conditions**, among the values that grew and in what that WAF can express.
- **Never the IP address as the rule.** Addresses rotate and are shared.
- **A rate limit first** when nearly all of it comes from very few addresses: five or fewer, or one with nine tenths. It stops them and reaches nobody else.
- **Exceptions** in a rule (the site's own API, a partner) are conditions like the others and are replayed with them.

## 3. Replay it against the site's own history

This is where a rule earns its place. `replay-a-waf-rule` replays any rule, whoever wrote it; Open Autonomous WAF replays the ones it builds.

- **What it would have reached.** The share of the past week the rule matches, judged by the upper end of its Wilson interval at 95% and not by the raw share: at most 0.1% of the site. With little history the bound stays high, and that is the honest answer: below some 3,800 requests no rule can show less than 0.1%.
- **What it covers.** The rule has to explain at least half of what the window has in excess of the usual. A group that probes from many networks may explain half of the excess of 4xx instead, since the ordinary bursts of thousands of clients swell the excess of requests. If no rule does it alone, up to three together.
- **A day kept apart.** Choose on the history without its last day, then check that day alone: the rule has to stay under the limit there too. A quiet week can hide what its last day already shows.
- **Clients, not only requests.** A client matches with all its requests or none, so the requests are not independent: count how many distinct clients it would have reached.
- **Within its network.** 0.1% of the site can be most of what a small network sends. Say how much of that network it reaches.
- **Shared exits.** Cloudflare's AS13335 (WARP, Gateway and iCloud Private Relay), Akamai's AS36183 and Fastly's AS54113 (both iCloud Private Relay) carry unrelated people behind the same addresses. A rule or a limit per address there reaches all of them: warn, and limit per address before anything else.
- **Hold it back** when the combination was never seen and never-seen traffic is common on that site (over 1% of it): no history is not the same as harmless. Also when a client never seen, from the usual networks, fails without probing or insisting on a sensitive path: that is how a new version of the app looks.
- **Nothing survives?** Report the attack without a rule. A wrong rule costs more than none.

## 4. How far the evidence goes

- **First what visitors do not notice:** the log or count mode, by the name each WAF gives it (`log` in Cloudflare, which only Enterprise zones accept; `Count` in AWS WAF; `preview` in Cloud Armor; `alert` in Akamai). Then a challenge. A block only with the strongest case: a group that probes or insists on a sensitive path, with three signals and half of its requests failing, from more addresses than a limit per address would stop, on a full log, and from several networks or in a combination the history knows. A shared exit, or a group that only fails, stays in observation.
- **Two alternatives** when they exist: a narrower rule (more conditions, less of the history) and a wider one, each through the same checks, so the person chooses with both ends in view.
- **An expiry on every rule** (24 hours is a sound default) and someone who withdraws it. A rule pasted by hand into a WAF is removed by hand.
- **The person chooses the action**, among those the WAF offers, and the decision is kept with who made it and why.

## 5. What the bound does not promise

- It treats requests as independent, and they are not. On a sampled log it rests on the requests really observed, and small groups may be missing from the sample.
- A combination never seen passes it with any history of a few thousand requests.
- The rule is picked among many combinations, with no correction for that. The day kept apart is one real check, and a small one.
- A poisoned week: whoever slipped its own fingerprint into the previous days makes the rule worse or impossible.
- Slow attacks below the floors are not seen, however long they last, and an attacker with the visitors' own browsers and networks who probes got no rule at 30% of the window, and mostly no alert, in the measurements of Open Autonomous WAF.
- In Open Autonomous WAF "the same hour" is in UTC: after a change of daylight saving time, a site that follows local time is compared with the neighbouring hour until the history catches up.
- Paths are compared as the log writes them; a WAF that normalises them before matching may disagree.

## 6. With Open Autonomous WAF

Open Autonomous WAF (OAW, Apache-2.0, version 0.13, early) runs all of this and gives the same result for the same data; no model takes part in raising an alert or building a rule. Its authors ask to run it in observation, never as the only defence.

- **Try it:** `oaw panel --demo` opens a wizard in the browser and `oaw demo` runs in the terminal, with simulated traffic and nothing to configure. It needs Python 3.11 or later on Linux; on Windows, WSL or Docker.
- **With the site's logs:** an `oaw.toml` with `paths` and `sensitive_paths`, then `oaw -c oaw.toml check`, `oaw -c oaw.toml backfill` to load the week, and `oaw -c oaw.toml run --loop`.
- **Day to day:** `oaw proposals --status pending`; `oaw show ID` for the reason, the evidence and the rule; `oaw approve ID --person NAME --reason "…"`, or `legitimate`, `handled-elsewhere` and `mark-applied`; `oaw deployment --service NAME --hours 4 --person NAME --reason "…"` before a release. `oaw evaluate` and `oaw evaluate --realistic` before and after touching any threshold.
- **It writes only in Cloudflare**, and only with `allow_apply = true` both in `[cloudflare]` and in the service, a token that may edit the zone's WAF, and a person who approves each rule with `--apply`; a challenge or a block needs permissions of its own. For the other nine WAFs it writes the rule for someone to paste. Only Cloudflare has been tried against the real product; the rest follow the vendors' documentation.
- **Models are optional.** They get a summary of figures and labels, without addresses, full paths, User-Agents, fingerprints, domain or client name, and can hold a rule back, never write or approve one. With no model, or a local one, nothing leaves the network.

## 7. Hand it over

- The rule as the WAF writes it, its action and its expiry; its bound on the history and on the day kept apart; the clients and the share of its network it reaches; how much of the window it covers; the alternatives; the warnings (shared exit, sampled log, a combination with no history); and where in the WAF it goes.
- In one line and in their language, what to check: the rule in log or count mode first, and who answers for applying it. Nothing goes into a WAF on an agent's word.

## Signs of going wrong

- A rule on an IP address, or a block before any log mode.
- A rule judged by how well it fits the attack, not by what it would have reached.
- No expiry, or nobody to withdraw it.
- A rule on a shared exit without a limit per address first.
- A rule from a model or a vendor's list applied without replaying it on the site's own traffic.
- Release-day traffic blocked, or known actors left open for good.
