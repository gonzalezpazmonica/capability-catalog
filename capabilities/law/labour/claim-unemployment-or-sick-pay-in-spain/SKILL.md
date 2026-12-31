---
name: claim-unemployment-or-sick-pay-in-spain
description: "Helps an employee in Spain claim the contributory unemployment benefit and understand sick pay: who qualifies, the fifteen working days to apply, how long the benefit lasts and what it pays, who pays each day of a sick leave, and how to challenge a refusal, as in force on 31 December 2026. Use it after losing a job or when off work ill or after an accident (paro, prestación por desempleo, SEPE, baja médica, incapacidad temporal, reclamación previa)."
---

# Claim unemployment or sick pay in Spain

Two rules decide most cases. The application must go in within fifteen working days, or the days of delay are lost. A refusal must first be challenged before the same office within thirty days, or the court will not hear it. The rules below are those of the consolidated Ley General de la Seguridad Social (LGSS, last updated in the BOE on 25 November 2026) and of the Ley reguladora de la jurisdicción social (LRJS), read on 31 December 2026. They cover employees; the self-employed have a benefit of their own for cessation of activity, which this method does not cover.

## 1. The unemployment benefit: who qualifies

The person must (LGSS art. 266):

- be affiliated to Social Security and registered (in alta, or a situation treated as such);
- have **360 days of contributions within the six years** before becoming unemployed;
- be in legal unemployment, and sign the activity agreement, which commits them to look for work and accept a suitable job;
- not have reached the ordinary retirement age, with exceptions;
- be registered as a job seeker.

**Legal unemployment** (art. 267.1.a) follows a dismissal of any kind, the end of a fixed-term or training contract that the worker did not end, or the death, retirement or incapacity of an individual employer. Resigning counts only in the cases of arts. 40, 41.3, 49.1.m and 50 of the Workers' Statute: a move to another place, a substantial change of conditions, a worker who has to leave the job because she is a victim of gender or sexual violence, or a serious breach by the employer. A dismissal counts on its own, and challenging it in court does not stop the benefit (art. 268.4).

## 2. Apply within fifteen working days

- Apply within the **fifteen days** after becoming unemployed, register as a job seeker and sign the activity agreement on the day of the application (art. 268.1). The days are working days, without Saturdays, Sundays or holidays (Ley 39/2015, art. 30.2). Count them with `count-a-legal-deadline-in-spain --law 39/2015 --from <last day of work> --days 15 --region <region>`.
- **Unused paid holidays** come first: the unemployment begins when they end, and the fifteen days run from then. The company certificate must show them (art. 268.3).
- **Late:** the benefit starts on the day of the application, and as many days as were late are lost from its length (art. 268.2).
- Keep the registration as a job seeker for as long as the benefit lasts, or payment is suspended (art. 268.1).

## 3. How long and how much

- **Length** (art. 269.1): 120 days of benefit for 360 to 539 days of contributions in the last six years, 60 days more for each further 180 days of contributions, up to 720 days from 2,160 days. Contributions already used for an earlier benefit do not count again (art. 269.2).
- **Amount** (art. 270): the base is the average of the contribution base for unemployment over the last 180 days, without overtime. The benefit is **70% of that base for the first 180 days and 60% from day 181**.
- **Limits** (art. 270.3): at most 175% of the IPREM, 200% with one child and 225% with two or more; at least 80% of the IPREM without children and 107% with children. The IPREM used is the monthly one in force when the right begins, increased by one sixth.

## 4. A sick leave (incapacidad temporal)

The sick note and the discharge are issued by the doctor of the public health service or of the mutual society, not by the person or the employer (Seguridad Social).

| | Illness, or an accident outside work | An accident at work, or an occupational disease |
|---|---|---|
| Contributions needed | 180 days within the five years before (art. 172.a) | None (art. 172.b) |
| Before the benefit starts | Nothing for days 1 to 3, unless the collective agreement pays | The employer pays the full salary of the day of the leave (art. 173.1) |
| The benefit | 60% of the base from day 4 to day 20, 75% from day 21 (Seguridad Social) | 75% of the base from the day after the leave (Seguridad Social) |
| Who pays | The employer from day 4 to day 15; then Social Security or the mutual society (art. 173.1) | Social Security or the mutual society |

- **The base** of a leave that begins from 1 December 2026 is the contribution base of the month before the previous one, divided by its days, or by thirty with a monthly salary and a whole month worked: a leave that begins in January uses November (art. 171.2, as amended by Real Decreto-ley 31/2026).
- **Length:** up to 365 days, extendable by 180 when recovery is expected within them (art. 169.1.a). A new leave for the same or a similar illness within 180 calendar days of a discharge is a relapse of the same process, and counts towards that maximum (art. 169.2).
- The special situations listed in art. 169.1.a are paid from the day after the leave (art. 173.1).

## 5. If the benefit is refused or cut

- Before suing, file a **reclamación previa** with the office that decided (the SEPE for unemployment, the INSS or the mutual society for a sick leave), within **thirty days** of the notice (LRJS art. 71.1 and 71.2). Keep the receipt or the stamped copy: the lawsuit must carry it (art. 71.7).
- The office has **45 days** to answer; silence means a refusal. From the refusal, there are **thirty days** to sue in the labour court (art. 71.5 and 71.6).
- **A medical discharge** has shorter deadlines: eleven days for the reclamación previa where it is required, seven days for the answer and twenty days to sue. A discharge given by the INSS on reaching the 365 days goes straight to court, without a reclamación previa (art. 71.1, 71.2, 71.5 and 71.6).
- Count these deadlines with `count-a-legal-deadline-in-spain --law 39/2015`, which gives the earlier date when August falls inside, and file before it.

## What to hand over

The last day to apply, whether the person qualifies and, if not, which requirement is missing, the expected length and the band of the amount, who pays each day of a sick leave, and the deadline to challenge a refusal. In one line, in the person's language: a labour lawyer, a graduado social or a union adviser should see a refusal, a dismissal being challenged or a discharge the person disagrees with, and anything about the illness itself belongs to the doctor.
