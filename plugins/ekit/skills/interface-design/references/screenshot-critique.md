# Screenshot critique

Inspect rendered screens, not source or intent. Use representative target sizes and relevant states; for responsive web work include desktop, tablet and phone where applicable. Record what was captured and any unavailable surfaces. When supported, a fresh-context reviewer can use the screenshots, brief, selected references and `DESIGN.md` without the builder's rationale.

## Shared checks

Check the user's main task and next action, hierarchy, readable content, coherence with the approved direction, responsive changes, and collisions or clipping. Inspect relevant empty, loading, error and long-content states. Check keyboard, accessibility and actual interactions on the real surface; screenshots alone cannot prove them.

Look for redundant taglines, secondary labels and helper text. Where copy compensates for confusing hierarchy, grouping or controls, improve the design; retain text that helps people understand, decide, act or avoid errors.

## Choose a lens

- **Website:** Is the subject and main message clear? Does the composition, imagery, copy and signature support the claims throughout the page? Does the phone layout work as a composition? Compare sections, spacing, alignment and type with the references.
- **App:** Can someone find the important information and take the next action? Is density suitable for the work, are labels and data legible and consistent, and do the relevant states and controls make sense? Check representative tasks and content at each supported size.

- **AI chat screen:** Use with the app lens for any screen built around a message box (composer) and an assistant.
  - *Message box:* Do neighbouring controls of the same kind match in size, weight, colour and spacing? Is a value the user needs to know, such as the chosen model or mode, written out rather than left to an icon? Does the box fit its content without a tall empty area? Is its edge still easy to find, in light and dark, when the styling is quiet?
  - *States:* Render it empty, with a short message, with a long message and an attachment, with sending disabled, and while a reply is running with a way to stop it. Does focus stay visible, and does the text survive a failed send?
  - *Beneath the box:* Do suggestions offer a next action specific to this product and this user, or would the same ones fit any assistant?
  - *Conversation:* Judge a real exchange, not only the greeting. Can the user tell what the assistant did, what it is doing and what needs their approval, with detail available on demand? Does an action that is hard to undo ask first?

Counts of type sizes, alignment edges or repeated layouts are prompts for investigation, not acceptance thresholds. Judge them against the product, content, accessibility and approved direction; do not force a marketing-page layout onto an app.

## Fix and stop

Name the largest material problems, fix them from the project decisions, recapture and repeat. For a direction Elias has not yet seen, the [render-critique loop](design-surfaces.md#render-critique-loop) caps this at three rounds. On a built surface there is no fixed round count: keep going while each round removes material problems without introducing new ones. Show Elias the rendered result when a remaining problem is a matter of taste or direction rather than a defect, when two successive rounds fail to improve it, or at a milestone worth seeing before further rounds build on it; record the feedback and continue. Stop when no material problem remains, Elias ends it, or the task's time allowance is spent. If Elias cannot respond to a checkpoint, stop and report the current best result instead of continuing past it. Report unresolved findings and unverified states. Do not remove familiar patterns without replacing any lost content or function.
