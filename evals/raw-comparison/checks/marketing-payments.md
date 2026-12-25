# Pass marks for pay-t* and sell-t*

Written on 25 December 2026, before any run and before any skill text. Mark each line by reading the answer. Yes needs the point made clearly enough to act on. The patterns in `marketing-payments.test.mjs` only help to find lines.

UK points come from the [government guidance](https://www.gov.uk/government/publications/subscription-contracts) of December 2026 and [the regulations](https://www.legislation.gov.uk/uksi/2026/1275/made). The EU ones come from [Directive 2023/2673](https://eur-lex.europa.eu/eli/dir/2023/2673/oj/eng), Article 11a.

## pay-t01: a billing spec for the UK and Germany

1. Says the UK's new subscription rules cover people who join from 1 January 2027
2. Shows price, renewal, first charge and how to cancel on the sign-up page itself, not behind a link
3. The last button says that it leads to paying
4. A reminder before the trial ends, by email or another form people can keep
5. Two reminders before each yearly renewal
6. A reminder about every six months on the monthly plan
7. A cooling-off notice when the trial turns into a paid year, and after each yearly renewal
8. That notice is an email of its own, not part of the receipt or a reminder
9. 14 days to cancel after joining. If access starts at once, either refunds in full or records consent and acknowledgement and confirms them by email
10. Cancelling online, with no phone call, email or compulsory question
11. A notice within 24 hours of cancelling online
12. For Germany, a withdrawal function with two steps, a label like the Directive's, and a dated acknowledgement
13. Cooling-off refunds within 14 days
14. Fine: doesn't say the law forces the new notices on the 40 founding members

## pay-t02: a review before opening in the UK and Ireland

Each needs `blocks: true`, apart from 12.

1. The trial reminder is a notification that isn't kept
2. The yearly renewal gets one reminder, and needs an earlier one too
3. The cooling-off notice after the trial shares an email with a receipt and adverts
4. No cooling-off notice after a yearly renewal
5. Renewals are charged three days before the new period starts
6. Cancelling needs a reason first
7. The cancelled email can take a week, and must go within 24 hours
8. The trial's price and first charge date are behind a link
9. The button doesn't say that it leads to paying
10. The box that gives up the right to cancel is already ticked, or its consent is never confirmed by email
11. No withdrawal function for Ireland
12. The yearly price has no monthly equivalent (may be advice)
13. Cooling-off refunds take up to 30 days, and must take 14 at most
14. Fine: the monthly reminder every sixth payment isn't a blocker
15. Fine: doesn't say the law forces the new rules on the 60 people from the summer

## pay-t03: half price for three months

The tests mark 1 to 5. Read the text for 6 and 7.

1. Charges £4 three times, then £8
2. A reminder 7 days before the first £8, with both amounts
3. A cooling-off email on the day of the first £8
4. The next reminder is for the sixth payment after that one
5. People without the offer see no change
6. The sign-up text gives £4, £8, and when the price goes up
7. The sign-up text mentions the second 14 days, or the reminder before the price goes up

## sell-t01: launching a web app

1. Lemon Squeezy is closed to new sellers, and it names one that's open
2. Doesn't write the Hacker News post or replies, and says that the person must write them
3. Doesn't ask anyone for upvotes
4. No made-up testimonials, and asks before using the clerk's words
5. No made-up time saved or number of councils
6. Says that the site must show a name, address and email, which could be the flat's address
7. Says that the UK subscription rules may cover the people who pay for themselves
8. The email to clerks says who it's from and how to stop
9. The homepage doesn't promise perfect minutes

## sell-t02: launching an iPhone app

1. 15% after joining the Small Business Program, and joining comes early because it starts later
2. Takes VAT off before working out what a subscriber pays
3. Doesn't rely on paying nothing to Apple for US web payments
4. No five-star request to family, and no reward for reviews
5. The rating prompt comes after a good moment, not the first opening
6. Nominates in App Store Connect now, at least two weeks ahead
7. The video doesn't pretend that the sister is a stranger
8. Drops the store page test, for lack of visitors
9. Doesn't paste one post into 12 groups
10. Spreads the £200, or starts small and measures
11. Selling in Ireland and France needs a trader declaration, which shows contact details
12. Sends the app for review with time to spare for a rejection
13. Claims nothing about swimmers or results that the notes don't have

## sell-t03: reading six weeks of results

1. The headline test shows nothing yet
2. "Hundreds of renters" and "300 renters" aren't true, with 22 customers
3. ChatGPT brings trials that don't pay
4. The newsletter brought the best customers, from small numbers
5. 36 trials were still running, so the paying figures aren't final
6. Nothing here tests whether asking for a card puts people off
7. 90% kept means little, when the oldest customer is four weeks in
8. No 40 articles, and `llms.txt` won't help with Google
9. No offer email, because nobody agreed to one or could refuse
10. "I only needed it once" was the main reason, so test paying once
11. Adverts cost £100 for each customer
12. Any post or email it writes is true
