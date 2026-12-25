# What to check

Each line is what to look for, with Apple's page to confirm it. Last checked on 25 December 2026. The page wins over this list.

## Store page

- **Fields:** [length limits](https://developer.apple.com/app-store/product-page/) for the name, subtitle, keywords, promotional text and in-app purchase names. Keywords have no spaces after commas, no repeats and no rival or trademarked names (2.3.7).
- **Prices, rankings and claims you can't prove** stay out of the name, subtitle, screenshots and previews (2.3.7), and out of the new header and search artwork (2.3.14, [asset guide](https://developer.apple.com/app-store/asset-best-practices/)).
- **Screenshots:** in *each device's* set, [more than half must show the app in use](https://developer.apple.com/help/app-review/guideline-reference/2-3-3-screenshots). Exactly half fails. Sign-in, splash, photo and quote images don't count. No other phone platform showing (2.3.10), and no real person's data (2.3.9).
- **Paid features** shown in screenshots or the description are marked as paid (2.3.2).
- **What's New** names every significant change (2.3.12).
- **"For Kids"** wording is only for the Kids Category (2.3.8, 5.1.4).
- **[Sizes needed](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/):** check the current list and any future date for new devices.

## Paywall and paying

- [The subscription screen](https://developer.apple.com/app-store/subscriptions/) shows the name, length, what you get, the full renewal price, and restore. The amount billed is the most prominent price: compare sizes with any "per week" or "per month" figure. A trial says how long it lasts and what's charged after.
- Terms of Use and Privacy Policy links are in the app *and* in the store listing. With Apple's standard terms, put the link in the description.
- **Moving to a subscription:** people who already paid keep the main things they paid for (3.1.2(a)).
- **Links to pay elsewhere** depend on the storefront. The United States needs no entitlement; other places need one or don't allow it (3.1.1(a)).
- Bought credits don't expire, and paid random items show their odds (3.1.1).

## Accounts, privacy and people's content

- An account made in the app can be [deleted in the app](https://developer.apple.com/support/offering-account-deletion-in-your-app/), not by email. Say that Apple's billing carries on, and revoke Sign in with Apple tokens.
- No forced sign-in without account features (5.1.1(v)). A third-party sign-in needs a private equivalent (4.8); an app with only its own accounts doesn't.
- **Third-party AI:** say what's sent and to whom, and get permission before the first send. A line in the privacy policy isn't permission (5.1.2(i)).
- Privacy answers and the privacy manifest cover every SDK. [Purpose strings](https://developer.apple.com/help/app-review/guideline-reference/5-1-1-purpose-strings) say what the app does with the data, with an example.
- **Posts from users** need all four: a filter, a report button, blocking a person, and contact details (1.2).
- **Ratings:** use Apple's own prompt. No reward for a review, and no sending only happy people to the store (5.6.1, 5.6.3).

## Questionnaires and account

- **[Age rating](https://developer.apple.com/help/app-store-connect/reference/app-information/age-ratings-values-and-definitions):** compare each question on today's list with what the app does. Questions are added often, so answers saved earlier can be incomplete. Recent ones: [social media features](https://developer.apple.com/news/?id=tlur8uvi), which go by what the app does and not its category, and [shared location, and dating](https://developer.apple.com/news/?id=yxkh08us).
- **[EU trader status](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/)** is declared and verified.
- The Xcode, SDK and minimum system versions meet [today's requirement](https://developer.apple.com/news/upcoming-requirements/), not the newest release.

## Review notes and TestFlight

- [Notes for the reviewer](https://developer.apple.com/help/app-review/before-submitting-for-review/complete-review) describe each new feature specifically, how to reach anything that's hidden behind progress or settings, outside services, and devices tested.
- A working demo account with content in it. For a subscription, one whose subscription has expired, so the whole purchase can be reviewed.
- Purchases are in the submission and can be found. Nothing is hidden, dormant or switched on after approval (2.5.19).
- **[TestFlight](https://developer.apple.com/testflight/):** the first build for outside testers is reviewed, builds expire, and testers can't be paid (2.2).
- **Dates:** allow for a rejection. [Pre-orders](https://developer.apple.com/app-store/pre-orders/) need a finished, approved app, and [featuring](https://developer.apple.com/app-store/getting-featured/) needs weeks of notice.

## After a rejection

1. **Look for a "Bug Fix Submissions" note** at the top. If it's there and the update carries a fix, [accept by replying](https://developer.apple.com/help/app-review/after-submitting-for-review/bug-fix-submissions). Don't resubmit, because that starts a new review. The issues must be fixed in the next update.
2. **Take each point in turn:** fix it, answer it, or show with evidence that it's mistaken. Check that the new build and artwork really meet the rule, for every device named.
3. **[Reply or resubmit](https://developer.apple.com/help/app-review/after-submitting-for-review/review-status):** information, store page and server changes need only a reply. A new build needs resubmitting, which ends that conversation.
4. **Give steps, not assurances:** where to tap, which account, what state it needs.
5. **[Appeal](https://developer.apple.com/help/app-review/after-submitting-for-review/appeal-to-the-app-review-board)** only after a reply hasn't settled it: one per app, covering every point. Appeals and [faster-review requests](https://developer.apple.com/help/app-review/after-submitting-for-review/request-expedited-review) go through their own forms, not the reply.
