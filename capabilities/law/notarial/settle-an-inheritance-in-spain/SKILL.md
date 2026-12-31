---
name: settle-an-inheritance-in-spain
description: "Helps the family of a person who died in Spain through the inheritance: the certificates of wills and of life insurance, the declaration of heirs when there is no will, accepting with or without the benefit of inventory or renouncing, the forced shares of the Civil Code, and the two taxes with their six months, as in force on 31 December 2026. Use it after a death in the family, or to plan one's own (herencia, testamento, últimas voluntades, declaración de herederos, aceptar a beneficio de inventario, renunciar, legítima, impuesto de sucesiones, plusvalía)."
---

# Settle an inheritance in Spain

Most of the money lost in an inheritance is lost through two things: accepting without knowing the debts, and letting the six months of the taxes pass. Find out first what there is, debts included; decide how to accept; and diary the tax deadlines from the day of the death. The rules below are those of the consolidated texts of the BOE read on 31 December 2026: the Civil Code, the Ley del Notariado, the regulation of the inheritance tax and the law of local taxes.

## 1. Which law governs it

Spain has several civil laws of inheritance. Within Spain, the one that applies follows the *vecindad civil* of the person who died (Civil Code arts. 9.8 and 16.1): Galicia, Cataluña, Aragón, Navarra, the País Vasco and the Balearic Islands have rules of their own, with forced shares unlike those below. When the person was foreign, lived abroad or had property in another country, the European regulation on successions decides the law: as a rule, that of the last habitual residence, unless the person chose the law of their nationality (Regulation (EU) No 650/2012, arts. 21 and 22). Settle that before anything else: the rest of this method follows the Civil Code.

## 2. What there is: the certificates

- **Certificate of last wills** (certificado de actos de última voluntad): it says whether the person made a will and before which notary; the last one is the one that counts. **Certificate of life insurance** (contratos de seguros de cobertura de fallecimiento): it lists the policies with death cover in force.
- **Both can be requested only after fifteen working days, counted from the day after the death**, leaving out Saturdays, Sundays and the national holidays and those of the Comunidad de Madrid, where the registry is (Ministry of Justice). `count-a-legal-deadline-in-spain --law 39/2015 --from <day of death> --days 15 --region madrid` gives the fifteenth working day; the request goes in the next working day. Both are asked for at the Ministry's electronic site, in person or by post, with the death certificate.
- **The insurance data stay in the registry for five years after the death** (administracion.gob.es). A beneficiary who does not claim in time can lose track of a policy.
- With a will, ask the notary for an authorised copy. Then list the property and **the debts**: loans, cards, guarantees given, taxes owed. The debts decide how to accept.

## 3. No will: the declaration of heirs

When there is no will, the descendants, ascendants, spouse or partner in an analogous relationship, or relatives in the collateral line ask a **notary** to declare the heirs. The notary can be the one of the last domicile or habitual residence of the person, of the place where most of the property is, or of the place of death if in Spain, at the applicant's choice, or one of a neighbouring district (Ley del Notariado, art. 55.1). The application carries the death certificate, the information of the civil registry and of the registry of last wills, and two witnesses who say that the person left no will and that those named are the only heirs (art. 56).

## 4. Accept, accept with inventory, or renounce

| Choice | Effect | How |
|---|---|---|
| Accept outright (pura y simple) | The heir answers for all the debts of the inheritance with its property **and with their own** (art. 1003) | In writing, or by acting as heir |
| Accept with the benefit of inventory | The heir pays the debts only up to what the inheritance is worth, and their own property is kept apart (art. 1023) | Declared before a notary (art. 1011). With the property in their hands, they must tell the notary and ask for the inventory within **thirty days** of knowing they are heir (art. 1014); otherwise the thirty days run from the end of the term to accept, or from accepting or acting as heir (art. 1015). The inventory starts within thirty days of citing the creditors and ends within sixty more (art. 1017) |
| Renounce | Nothing is received and nothing is owed | Before a notary, in a public deed (art. 1008) |

- **The heir can be pressed to decide.** Anyone with an interest, a creditor for instance, can ask a notary to tell the heir that they have **thirty calendar days** to accept, accept with inventory or renounce; **saying nothing in that time counts as accepting outright** (art. 1005). When the debts are not known, answering in time with the benefit of inventory protects one's own property.
- Doing something only an heir can do, such as selling property of the estate, can count as accepting. Ask before touching the property.

## 5. The forced shares of the Civil Code

- **Descendants, and failing them ascendants, and the surviving spouse are forced heirs** (art. 807).
- **Two thirds of the estate are for the children and descendants**; the parent can use one of those two thirds to favour some of them (mejora); **the last third is free** (art. 808).
- **The spouse who was not separated, legally or in fact, has the usufruct of the third of mejora** when there are children or descendants (art. 834).
- A forced heir who received less than their share can claim what is missing. Where a regional law governs (section 1), the shares are different.

## 6. The taxes and their six months

| Tax | Who declares | Time | Extension |
|---|---|---|---|
| Inheritance tax (Impuesto sobre Sucesiones), including the life insurance received | Each heir and beneficiary, in the region that manages it | **Six months from the death** (Reglamento del Impuesto sobre Sucesiones, art. 67.1.a) | Another six months, if asked **within the first five** months, with the death certificate, the heirs, the property and its approximate value, and the reasons (art. 68) |
| Municipal capital gains tax on urban land (plusvalía municipal), for each urban property | The heirs, at the town hall of each property | **Six months from the death** (texto refundido de la Ley Reguladora de las Haciendas Locales, art. 110.2.b) | Up to one year, if the heirs ask for it |

The regions manage the inheritance tax and set reductions that change its amount a great deal, and the Basque Country and Navarra have tax systems of their own. Count the six months with `count-a-legal-deadline-in-spain --law cc --from <day of death> --months 6` as a calendar date, and ask the region's tax office how it treats a last day that is not a working day.

## What to hand over

The law that governs the inheritance, the certificates to request and from which day, whether to accept with inventory and before when, the shares that cannot be touched, and the two tax deadlines with the day to ask for an extension. In one line, in the family's language: a notary or a lawyer should see an inheritance with debts, a regional law, property abroad or a will someone wants to challenge, and a tax adviser of the region should compute the tax.
