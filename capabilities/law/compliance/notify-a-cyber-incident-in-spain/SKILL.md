---
name: notify-a-cyber-incident-in-spain
description: "Works out who must be told about a cybersecurity incident in Spain, through which channel and by when: the CCN-CERT for the public sector under the ENS, the INCIBE-CERT for its private providers, the reference CSIRT for essential operators and digital service providers, the AEPD for personal data, the financial supervisor under DORA and ENISA's platform under the Cyber Resilience Act, with NIS2 still untransposed. Use it in the first hours of an incident and to prepare the procedure before one (notificar un ciberincidente, CCN-CERT, INCIBE-CERT, brecha de datos, AEPD 72 horas)."
---

# Notify a cybersecurity incident in Spain

One incident can open several duties at once, and each runs its own clock towards a different recipient. Write down the moment the entity became aware of the incident before anything else: almost every deadline counts from it. Then go through every regime below, because meeting one does not discharge another.

## 1. Which duties apply

| Who | To whom | What | By when |
|---|---|---|---|
| Public sector entity under the ENS | CCN, through the CCN-CERT and its LUCIA tool | Incidents of high, very high or critical impact, by the table of guide CCN-STIC 817; a yearly statistic of all incidents | When they occur |
| Private company that provides services to a public entity | INCIBE-CERT, which tells the CCN-CERT (RD 311/2022, art. 33.7) | The incidents that affect those services | Article 33.7 sets no deadline: notify at once and follow the contract |
| Operator of essential services or digital service provider (RDL 12/2018) | The competent authority, through its reference CSIRT on the national platform | Incidents of critical, very high or high danger or impact, by the annex of RD 43/2021 | Initial: immediately. Intermediate: 24/48 hours (critical) or 72 hours (very high) after the initial. Final: 20 days (critical) or 40 days (very high) after the initial. For high, the initial alone |
| Controller of personal data | The AEPD, or the regional authority where one is competent; the people affected when the risk to them is high | Any personal data breach, unless it is unlikely to bring a risk, whatever its level under the ENS | 72 hours from awareness (GDPR art. 33); to the people, without undue delay (art. 34) |
| Financial entity under DORA | Its supervisor: Banco de España, CNMV or DGSFP | Major ICT-related incidents | Initial: 4 hours after classifying it as major and no later than 24 hours from awareness. Intermediate: 72 hours after the initial. Final: one month after the last intermediate (Delegated Regulation 2025/301, art. 5) |
| Manufacturer of a product with digital elements (Cyber Resilience Act, since 11 September 2026) | ENISA's single reporting platform, to the coordinating CSIRT | Actively exploited vulnerabilities and severe incidents in the product | Early warning 24 hours and notification 72 hours from awareness. Final: 14 days after a fix is available (vulnerability) or one month after the notification (incident) |

The reference CSIRT is the CCN-CERT for entities of the public sector, the INCIBE-CERT for the rest, and the ESPDEF-CERT works with them where defence is concerned (RDL 12/2018, art. 11). For a critical operator, the CSIRT coordinates with the Ministry of the Interior through its cybersecurity coordination office, and the entity's security officer with its Responsable de Seguridad y Enlace (RD 311/2022 art. 33.3; RD 43/2021 art. 10.2).

For a personal data breach, `spanish-law-proteccion-datos-brecha` leads the notification to the AEPD and to the people affected step by step; this method only places it among the other duties.

**NIS2 is not law in Spain yet.** As of December 2026 the bill to transpose it has not passed, and the European Commission took Spain to the Court of Justice in July 2026 for that delay. Until a law is published, RDL 12/2018 and RD 43/2021 govern. Once it is in force, its windows will be an early warning within 24 hours, a notification within 72 hours and a final report within a month. Check the BOE before relying on either.

## 2. Classify before the first notification

- Under RD 43/2021, an incident has a level of danger, given by its type, and a level of impact, given by its effects. The danger decides the first notification, and the impact can make one advisable later. When a fact fits several types, take the most dangerous one (annex, 1).
- Under the ENS, the potential impact in the table of guide CCN-STIC 817 decides (instrucción técnica de notificación, III and IV).
- Under DORA, classification as major follows the criteria of its delegated rules on classification. The 4 hours run from that decision, and the 24 hours from awareness.
- A personal data breach is notified on its own merits, even when the ENS level is low (instrucción técnica de notificación, X.2).

When in doubt between two levels, notify: an unnecessary notification costs a message, while a late one is a breach of the duty.

## 3. What to send

- The initial notification carries every field known at that moment; the final one completes them all (RD 43/2021, annex). It may also have to say whether the incident can cross borders (art. 10.4).
- Intermediate notifications update the facts while the incident lasts. The final one adds how it evolved, how likely a repetition is and the corrective measures planned (RD 43/2021, art. 10.3).
- The national platform can also carry the notifications that sector rules require (RD 43/2021, art. 11.3). It does not replace the AEPD or the financial supervisor unless their rules say so.

## 4. Evidence and what comes after

- Gather evidence at once, document it and keep its chain of custody (instrucción técnica de notificación, V.1). The CCN can ask for it, and for the storage media.
- After an incident in the public sector, the CCN-CERT assesses the risk of reconnecting the systems and says which safeguards to apply first (RD 311/2022, art. 33.6).
- Notifying does not discharge the legal duty to report facts that may be a crime (RDL 12/2018, art. 19.6, and articles 259 and following of the Ley de Enjuiciamiento Criminal). Decide how with the entity's lawyers.

## 5. Prepare it before the incident

Keep a sheet with, for each regime that applies: who decides that the threshold is met, who sends, through which channel, and who replaces them out of hours. Rehearse it once a year. Most missed deadlines come from not knowing who is allowed to press send.

## 6. Signs that it is going wrong

- The clock was started at the moment of the first notification rather than the moment of awareness.
- Only the CSIRT was told, and the incident also involved personal data.
- Someone waited for the impact to be certain before the first notification.
- A financial entity treated the 24 hours from awareness as if it ran from the classification.
- The NIS2 windows were applied as Spanish law in force.

## 7. Handing it over

The entity notifies and answers for it; this method only orders the duties. Tell the person in one line which regimes apply and the first deadline of each, with the time it falls in their time zone. The security officer and the data protection officer should see it at once, and the legal department or a lawyer whenever a regulator, a contract or a possible crime is involved.
