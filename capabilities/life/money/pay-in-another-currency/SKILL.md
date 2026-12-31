---
name: pay-in-another-currency
description: "Keeps the cost of paying, withdrawing, sending or receiving money in another currency in view: whether to accept the offer to charge in euros at a terminal or a cash machine, what a transfer abroad will really cost and deliver, and how much a card statement paid over the ECB reference rate, with the rights that Regulation (EU) 2021/1230 gives. Use it before a trip, at the till, before a transfer, or after a statement (pagar en otra divisa, conversión dinámica de divisa, cobrar en euros, transferencia internacional, comisión de cambio)."
---

# Pay in another currency

The cost of a conversion hides in the rate more than in the fees. A payment that shows no fee can still cost 5 % more than another. Measure every conversion the same way: as a mark-up over the euro reference rate of the European Central Bank. That is the yardstick the European rules use, and `price-a-currency-conversion` works it out from the ECB's own figures.

## 1. A card abroad or online in another currency

- **When a terminal or a cash machine offers to charge you in euros**, that is dynamic currency conversion, done by the shop or the machine's owner instead of your bank. For payments in a currency of the Union, it must show before you pay the amount the payee receives in its currency, what you pay in euros, and the mark-up over the ECB rate. It must also tell you that you can pay in the local currency and leave the conversion to your bank (Regulation (EU) 2021/1230, art. 4.1, 4.3 and 4.4).
- **Compare it with your bank**, which publishes its own mark-up (art. 4.2) and lists it in its fees. With both, `price-a-currency-conversion RATES --foreign <amount> <code> --offer <euros offered> --bank-fee <bank's %>` says which costs less. Without the figures, paying in the local currency is the usual choice, because the offers at the till tend to carry the larger mark-up.
- **After a payment in another currency of the Union**, your bank sends you a message with its mark-up. Repeated payments in the same currency get one message a month, and you can opt out (art. 4.5 and 4.6).
- **Outside the Union** (dollars, pounds, Swiss francs) these duties do not apply. Ask for the rate before you accept, or work it out afterwards.
- **At a cash machine** two fees can stack on top of the conversion: the owner of the machine may charge its own fee, and your bank may charge for withdrawing abroad. Your bank's price list says which applies to your card.

## 2. A transfer abroad

- **In euros within the Union**, a cross-border transfer costs the same as a national one in euros (art. 3.1).
- **Without a conversion**, each side pays the charges of its own bank: the payer those of its bank, the payee those of its bank. That is the rule in Spain under Real Decreto-ley 19/2018 (art. 35), as the Banco de España explains it.
- **With a conversion ordered online**, before you send it the bank must give you, in clear and neutral terms, its estimated conversion charges, the estimated total in the currency of your account and what the payee will receive in its currency (art. 5).
- **Outside the Union**, choose who pays the charges (shared, all by you, or all by the payee) and ask how much will arrive. Intermediary banks can deduct fees on the way, so the payee may receive less than the amount that left.
- Afterwards, measure it: `--foreign <what arrived> <code> --euros <what left your account>`.

## 3. Money received in another currency

When a payment or a refund arrives in another currency and becomes euros in your account, use `--receive`. The mark-up is what your euros fall short of the ECB rate.

## 4. Checking a statement

Put the card lines in a file (`date, amount, code, euros`) and run `--statement` against the ECB rates of those days, from the ECB's page of reference rates. The rate that counts for each payment is the latest the ECB published on or before its date; on a weekend or a TARGET holiday, that is the previous working day.

## 5. Signs that it is going wrong

- Paying in euros at a terminal because it looks familiar, without comparing.
- Comparing the fees and not the rate.
- Using the rate of the wrong day, or a rate taken from a search engine instead of the ECB.
- Treating the ECB rate as the price you are owed. It is the measure in which conversion charges are disclosed, and no rule caps the mark-up.
- Sending a transfer outside the Union without asking how much will arrive.

## 6. Handing it over

The person decides how to pay. Tell them in one line the mark-up of each option in euros and in percent, and the cheaper one. If a charge on a statement does not match what the bank disclosed, the claim goes first to the bank's customer service and then to the Banco de España's complaints service.
