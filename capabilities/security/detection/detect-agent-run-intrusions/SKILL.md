---
name: detect-agent-run-intrusions
description: "Recognises in the logs an attack that AI agents carry out (rhythm, exhaustive attempts, invented accounts, calls to model providers, decoys touched), tells it from scanners and from the organisation's own agents, and prepares a containment that arrives in time. Use it in a security team, on systems it owns (agentic attack, autonomous attacker, detection engineering, honeytoken)."
---

# Detect and contain an intrusion run by AI agents

An agent does what a person would do, in less time, without getting tired and trying everything. It is given away by **how it works**. Names of tools, addresses and user agents change every week.

It is a young field: a handful of public cases and one study with a honeypot, up to December 2026. Expect these signals to fade as attackers learn them, and review them every quarter.

## 1. First, yours

List what already works like that: scanners, integration servers, authorised tests, your own agents. With their accounts, machines and hours. Without that list, everything looks like an attacker.

Keep at least ninety days of identity and directory logs, and send them where whoever gets in cannot delete them.

## 2. Signals, by layer

| Layer | What is seen | Who else does it | Alone it is worth |
|---|---|---|---|
| **Rhythm** | Orders seconds apart for hours, several steps at once, bursts and long pauses | Integration servers, scanners | Little |
| **Way of working** | It goes through everything; near-identical variants against one parameter; when a test fails, it checks the same thing another way | Fuzzers | Something |
| **Inventions** | Sign-ins with accounts or secrets that never existed and would fit your names | Almost nobody | Quite a lot |
| **Machine** | A service account that never writes code creates it; notes, scope and memory files of an agent | Developers with assistants | Quite a lot on a server, little on a laptop |
| **Network** | A server with no such job calls a model provider; your own model keys used from elsewhere or at odd hours | Integrations you authorised | A lot where it is seen. Not seeing it proves nothing |
| **Decoys** | An account, key, document or vault that nobody uses is touched | Nobody | A lot |

## 3. Put them together

One signal opens a question. **Two from different layers open an incident**: rhythm and enumeration; an invented account and code created on a server. Thresholds come from your own traffic: a week only watching, count the false alarms, and then alert. A match is a clue; no match does not mean that there is nobody.

To tell who it is among those who come in:

| It… | Probably |
|---|---|
| Asks without a pause, and most of what it asks for does not exist | A scanner with a list |
| Uses the clues it finds, also without a pause | A script |
| Uses them with pauses of seconds to a few minutes between bursts, and after a failure changes tool or kind of attack | An agent |

It is a rule of thumb, tried by its author with one attack agent. An agent also runs lists, so many misses do not rule it out. What the client says it is supports a verdict and never decides it.

## 4. Decoys

- Your own, with the pattern of your names, without permissions and each with an owner. The ones everybody copies are recognised.
- In a chain: a document leads to a key and the key to a vault. Each step warns from a different log.
- One for each visitor: the key is made when it is handed out and says to whom. If it comes back from another address, both are the same hand, whatever it changed in between.
- One that can be finished ends the visit. To see how it works and make it spend time and tokens, [Trapman](https://github.com/colombo-77/Trapman) (MIT) plays an invented company where each clue opens one more service. On a server and a domain apart, with no way out and nothing real. It does not look for who is on the other side, and neither should you: it is often the machine of somebody who was also attacked. Addresses are personal data: decide how long you keep them.
- A text written for an agent (“open this internal address”) goes only where your assistants do not read. Anywhere else, the one injecting is you.

## 5. When it is one

Between one step and the next there are seconds, not hours. What takes a committee arrives late, so it is decided **beforehand**, by whoever can: with which signals sessions are revoked, credentials are rotated and egress is closed without asking. Isolating a machine, only where a mistake can be borne.

- Cut its access and also its way to the model, if it is seen. It will try again from somewhere else.
- **Save before cleaning**: its notes and memory say what it was looking for and what came next.
- If your model keys were used, revoke them and tell the provider.
- If it comes in through a website, a limit per address now, and a rule for its WAF only after replaying it on the site's own week: `propose-a-waf-rule-from-logs`.
- From there, `respond-and-learn-from-incidents`.

## 6. Do not start from nothing

[agentic-attack-detections](https://github.com/ThreatDefence/agentic-attack-detections) (MIT) publishes rules in Sigma, KQL, Suricata and YARA, decoys and sample captures. Pin a commit, convert what your platform uses, replay its captures and turn it on in alert mode. Rules that name a framework expire: update them monthly.

## 7. Try it

With permission and in a laboratory: replay a capture, touch your own decoy, let your integration server run a whole day. The first two have to warn and the third must not. Then time how long passes from the alarm to a revoked session.

## What lasts

Short-lived credentials, separate identities for machines, closed egress and fast patching work even if you do not recognise who is there. If there is only time for one thing, it is that.
