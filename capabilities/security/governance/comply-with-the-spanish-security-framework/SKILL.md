---
name: comply-with-the-spanish-security-framework
description: "Brings an information system into line with Spain's National Security Framework (Esquema Nacional de Seguridad, ENS, Real Decreto 311/2022) and keeps it there: whether it applies, who decides what, the valuation and the category, the Declaración de Aplicabilidad, the evidence, the declaration or certification of conformity, the audits and the incidents. Use it for a public body or for a company that provides services or solutions to one (ENS, adecuación al ENS, categoría del sistema, certificación de conformidad, proveedor del sector público)."
---

# Comply with Spain's National Security Framework

The ENS is the security regime of the Spanish public sector, set by [Real Decreto 311/2022](https://www.boe.es/buscar/act.php?id=BOE-A-2022-7191). Most failures come from the order of the work. A list of measures adopted before anyone has valued the information, or a certificate that covers another system, looks finished and protects little. Follow the steps in order and keep each decision with the person who owns it.

## 1. Whether it applies

- **The whole public sector**, as Ley 40/2015 defines it in its article 2 (art. 2.1). Systems that handle classified information too, with whatever further measures Spain's international commitments require (art. 2.2).
- **A private company** that provides services or solutions to a public entity under a contract, for the entity's own powers (art. 2.3). Its systems follow the ENS, with a security policy of its own approved by its top executive body. The tender documents must ask for its declaration or certification of conformity, and the duty reaches its own suppliers as far as the risk analysis requires.
- **Personal data in public services**: the first additional provision of Ley Orgánica 3/2018 applies the ENS measures to public entities and to the private ones that work with them in such services.
- Public 5G networks also follow Real Decreto-ley 7/2022 (art. 2.4).

When a contract does not say whether it falls under article 2.3, ask the contracting entity before valuing anything: its tender documents must state the ENS requirements.

## 2. Roles before measures

- A security policy approved as article 12 provides and known to everyone in the organisation. It names who is responsible for each part (art. 13.2): the information, which sets its requirements; the service, which sets its own; security, which decides how both are met and supervises it; and the system, which implements and runs it.
- The security officer and the system officer must be different people, with no hierarchy between them. Where that is impossible, compensating measures keep the separation in practice (art. 13.3).
- An outsourced service needs a point of contact for security on the provider's side, as a rule its own security officer. Final responsibility stays with the public entity (art. 13.5).

## 3. Value, then categorise

1. List the information and the services the system handles.
2. For each one, the person responsible for it values the harm that an incident would cause in each dimension: confidentiality C, integrity I, traceability T, authenticity A, availability D. Limited harm is BAJO, serious harm MEDIO and very serious harm ALTO; a dimension that an incident would not affect gets no level. Annex I spells out what each degree of harm means for the organisation's functions, its assets, its legal duties and the people affected (art. 41.1).
3. The level of the system in each dimension is the highest among its information and services. The security officer sets the category from those levels: ALTA if one reaches ALTO, MEDIA if one reaches MEDIO and none is higher, BÁSICA otherwise (art. 41.2, annex I).
4. Run `select-ens-measures` on that list. It gives the category and the measures, and shows which item sets each level, so a valuation that inflates the whole system stands out. A subsystem with different needs can be separated from the main one if its information and services can be delimited (annex II, 2.2).
5. Look for a specific compliance profile of the CCN for this kind of entity or system before going on. Where one applies, it sets which measures and reinforcements apply (art. 30, annex II 2.3).

Review the category every year, and whenever the criteria behind it change (annex I, 1).

## 4. The Declaración de Aplicabilidad

- It lists the measures of annex II that apply, with their reinforcements, and the security officer signs it (art. 28.2). They are a minimum: the security officer may add measures for the state of technology, the information or the risks.
- A measure may be replaced by a compensating one if a document shows that it protects as well or better. The declaration then states which compensating measure covers which measure of annex II, and the security officer approves the whole (art. 28.3).
- Measures marked with dimensions follow the level of those dimensions, while the rest follow the category. The continuity plan (op.cont.2) is owed only when availability reaches ALTO, whatever the category.

## 5. Implement and keep the evidence

The audit relies on evidence (annex III, 1.2): documented procedures, the register of incidents, staff who know and apply the measures that concern them, and certified products, which satisfy article 19. The risk analysis is reviewed and approved every year (annex III, 1.1). Collect the evidence while implementing; rebuilding it before an audit costs more.

## 6. Conformity, audits and reporting

- **BÁSICA**: a self-assessment by the staff who run the system, or whoever they delegate, gives the declaration of conformity. It is documented measure by measure, with whether each one is in place and under regular review, and its evidence (art. 38.1, annex III 2.1).
- **MEDIA or ALTA**: a certification audit gives the certification of conformity, under the technical instruction on conformity. The ordinary audit of article 31 can serve for it (art. 38.1, annex III 2.2).
- **Ordinary audit** at least every two years, and an extraordinary one after any substantial change that bears on the measures. The extraordinary audit restarts the two years, and force majeure can extend them by three months (art. 31.1). The report goes to the system officer and the security officer, who analyses it and proposes the corrections. In an ALTA system, serious deficiencies allow the system officer to suspend its operation until they are fixed (art. 31.5–6).
- Publish the declarations and certifications on the entity's website or electronic office (art. 38.2).
- The Comisión Sectorial de Administración Electrónica gathers the state of security of the entities, with procedures that the CCN sets, for the Informe del Estado de la Seguridad (art. 32). Answer its data collection.
- **Incidents** of high, very high or critical impact go to the CCN-CERT as soon as they occur. A private provider notifies the INCIBE-CERT, which passes them on to the CCN-CERT. Follow `notify-a-cyber-incident-in-spain`.

## 7. Signs that it is going wrong

- The category was set before the owners of the information and services valued them, or nobody can say who valued what.
- A measure that depends on a dimension was raised to the category, or one that depends on the category was lowered to a dimension.
- The declaration lists measures without their reinforcements, or replaces one without the correspondence.
- The provider's certificate covers another system, another scope or another category than the contracted service.
- The last audit is more than two years old, or came before a substantial change.

## 8. Handing it over

The person signs and answers for every decision; this method only puts them in order. Tell them in one line what to check: the scope against the contract, who valued each item, and whether a profile of the CCN applies. The entity's security officer should review the result, and so should a lawyer when a contract or a tender is at stake. For MEDIA or ALTA, only an accredited certification body issues the certificate.
