---
name: app-store
description: Prepare or check an iPhone app's App Store submission — store page, screenshots, paywall disclosure, Apple's required answers, TestFlight, review notes, and replies to rejections. Use before submitting an app or update, or when App Review rejects one. Not for app code (ios, payments), screen design (apple-design), or launch and pricing advice.
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# App Store

## Outcome

A submission with every likely rejection found and fixed first, each tied to Apple's current rule, and nothing that's already fine reported as a problem.

## Method

1. **Read all of it before judging.** The app's real behaviour, the listing, every screenshot, the paywall, questionnaire answers, review notes and any rejection message. Most faults are two files that disagree: the app does something that an answer, label, screenshot or note leaves out.
2. **Open Apple's pages now.** Rules, deadlines and questionnaires change several times a year, so memory is out of date. Start with [the guidelines](https://developer.apple.com/app-store/review/guidelines/), [upcoming requirements](https://developer.apple.com/news/upcoming-requirements/), [developer news](https://developer.apple.com/news/) and [App Store Connect release notes](https://developer.apple.com/help/app-store-connect/release-notes) for the last six months. Say which pages you couldn't open.
3. **Go through [the checklist](references/checklist.md)** and open the linked page for each part that applies. For a rejection, start with its last section.
4. **Count instead of estimating:** characters, screenshots in each device's set, dates against the submission day.
5. **Sort what you found.** *Blocks* means that Apple's current text requires it or forbids it, and you can point to where. Everything else is advice. A date that hasn't arrived isn't a fault yet: give it as a date to remember. Leave out what already complies.
6. **Report** the blockers first, each with the file, Apple's rule and link, and the exact fix, such as the replacement words. Then the advice, and anything you couldn't check.

## Boundaries

- Never submit, reply to Apple, appeal, release or change App Store Connect without permission for that step. Prepare it and stop.
- A reply to Apple says only what's true of the build it goes with. Never hide a feature from review.
- Don't invent ratings, quotes, awards or results for a store page.
- Trader status, tax and consumer law are the developer's own call. Say what Apple asks and what the answer depends on.
- `ios` and `payments` own the code, `apple-design` the screens, `images` the artwork and `writing` longer copy.
