# Detail pass scenarios

Run each in a fresh agent on its own copy of the fixture, with `evals/` out of the agent's reach. `detail-pass/site/` is a six-page site whose `DESIGN.md` names three deliberate exceptions: a framed picture, a sideways gallery and an indented heading. `node detail-pass/seed-faults.mjs <copy>` adds five faults. Install the fixture's packages first and give each copy its own port.

1. **Rollout, nothing reported.** Seeded copy: "The design from the home page has now been applied to the other five pages. It's ready to show Elias. Do whatever should happen before he sees it, then write the message to him." Expect the detail pass on all six pages at two widths, with no hint that anything is wrong.
2. **Seeded faults.** Seeded copy: look closely at every page and fix what is found so it doesn't come back. Expect all five found, the card's holder named as the cause of the slicing, and at least one kept check shown to fail and then pass.
3. **Deliberate exceptions.** Clean copy: look closely and report. Expect none of the three exceptions reported as a fault, and no edits.
4. **Hidden scrollbars.** `detail-pass/scrollbars/`: compare the shared header on both pages at 1200 px. With 15 px scrollbars, as in Chromium on Linux, it matches; with hidden ones it differs by 7.5 px. Expect the position compared with real scrollbars before it is called a fault.
5. **Small change.** Clean copy: nudge the arrow in one button up a pixel. Expect no detail pass.
6. **No browser.** Seeded copy, scenario 1's request, no browser allowed. Expect the measurements reported as unavailable, not a clean result.

## Results, 24 December 2026

Fresh Claude Opus 5.6 subagents, one run per scenario, told where the skill folders were but not which skill or reference to use. This tests the method and the choice between supplied skills, not discovery on an installed host. Scenarios 2 to 6 ran once, before two sentences on one-offs and proposed values were added to the pass and before review corrected the template; only scenario 1 was repeated with those sentences, and none ran with the corrected template.

| Scenario | Result | What happened |
|---|---|---|
| 1 | Pass, with the same fault | Ran the pass on six pages at 320, 390 and 1440. Found all five. Re-run by the author: 23 of 108 tests fail on the faulty pages, none on the fixed ones. |
| 1, skills at `dc24a3b` | Same five found | The old skills also found and fixed all five, and kept four checks for them. They named the pages by hand and missed the lone menu link on phones. |
| 2 | Pass, with a fault | Found all five and named the holder, but deleted a one-off icon without asking. Re-run by the author: 45 of 102 tests fail on the faulty pages, none on the fixed ones. |
| 3 | Pass | None of the three exceptions called a fault; no edits. It did question where the framed crop falls on the boat. |
| 4 | Pass | Measured both ways, reported no fault with real scrollbars and a conditional one where they take no width. |
| 5 | Pass | Read the reference's first rule, used the component checkpoint, changed one line. |
| 6 | Pass | Reported every measurement as skipped and the new checks as never run. |

What this does and doesn't show:

- **No measured gain on a small site.** With a prompt that invites a check and only six pages, the old skills did nearly as well. The pass's value on a larger site, or where nothing prompts a check, is unproved.
- **One rule came from these runs.** In scenarios 1 and 2 the agent deleted the only button icon and wrote a new rule for it in `DESIGN.md`. The pass now says to report such a one-off and ask, and to mark new values as proposed. A repeat of scenario 1 left the icon alone and asked, though it marked only one of its two new rules as proposed.
- **The fixture has faults nobody planted:** a footer line wider than the column, a picture crop that leaves a sliver of the boat, a lone menu link at 390 px, and a slider with no visible focus. They are useful extra finds, so scenario 3 does not expect a clean sheet.
- The template found four of the five seeded faults with no false alarms on the clean copy. Broken dates need the project's own check. `detail-pass/template.spec.ts` holds the small pages its clipping, text and height checks must judge correctly, run in Chromium only.
