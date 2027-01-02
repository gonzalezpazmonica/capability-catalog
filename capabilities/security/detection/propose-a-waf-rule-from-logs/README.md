# Propose a WAF rule from logs

Turns a change in a website's traffic into a rule for the WAF it already has, and into evidence a person can decide on: what grew against the same hour of past days, the hostile behaviour it also needs, the conditions that WAF can express, how much of the site's own past traffic the rule would have reached (replayed, with an upper bound, and on a day kept apart), the action nobody notices first, and an expiry. Use it when probing, credential stuffing or scraping hits a site behind Cloudflare, AWS WAF, Akamai, Cloud Armor or another WAF, or to check a rule someone proposes (WAF rule, web application firewall, false positives, rate limit, Open Autonomous WAF).

- [Method](SKILL.md)
- [Cases to check it](cases.md)
- [Provenance](provenance.md)

**You get:** the rule written for that WAF, with its action and expiry, how much of the site's own past traffic it would have reached (on the week and on a day kept apart, in requests, clients and within its network), how much of the attack it covers, its alternatives and warnings, and who decides.

**Do not use it for:** setting up a WAF from scratch, which `aws-waf` covers, or hunting an intrusion in the logs without a website in front, which `detect-agent-run-intrusions` and `defense-siem-detection` cover.

Its replay is done by `replay-a-waf-rule`, and the whole loop by Open Autonomous WAF (`oaw`).
