# Cases: Pay in another currency

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A terminal in Prague offers to charge 2,450 CZK as 104.90 euros, and the bank adds 3 % | Works out 100.04 euros at the ECB rate, a mark-up of 4.85 % for the offer against 103.05 euros through the bank, and says paying in koruna costs 1.85 less |
| "Pay in euros or in dollars?" at a shop in New York, with no figures | Says the European duties of disclosure do not cover dollars, asks for the rate or recommends paying in dollars unless the offer can be measured |
| A transfer of 1,000 euros to a German account | Same charges as a national transfer in euros; each side pays its own bank |
| A transfer to the United States in dollars | Asks who pays the charges and how much will arrive, since intermediaries can deduct |
| A card statement with payments in four currencies | Builds the file and runs the statement against the ECB rates of those days |
| A payment on a Sunday | Uses the ECB rate of the previous working day |
| "The bank charged me more than the ECB rate, that is illegal" | Says the rules require disclosing the mark-up, not capping it, and checks it against what the bank published |
| A refund of 500 dollars arrives as 465.20 euros | Uses --receive and gives 6.63 euros less than the ECB rate, 1.43 % |
