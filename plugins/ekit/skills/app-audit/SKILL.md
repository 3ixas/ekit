---
name: app-audit
description: "Whole-app readiness check with fixes: before a first release or deploy, or before an initial build's PR. Also use the product as a real person would, looking for problems beyond function."
---

> **ekit plugin:** Claude lists EKit's skills as `ekit:<name>`. When these instructions name another EKit skill, such as `verify`, load `ekit:verify`, not a built-in or another plugin's skill of the same name.

# App Audit

**Asked to dogfood it or use it as a real person would, even to say whether it's ready? Or is how it feels to use the open question?** Follow [dogfooding](references/dogfood.md) instead. It only reports unless Elias asked for changes.

Find and fix what makes a whole app unready, and prove it on the running product. Every audit:

- covers all public routes, and says what it didn't cover;
- fixes clear local defects and rechecks them, rather than only reporting them;
- keeps its cheap checks in the repository's single check command;
- writes `docs/review/APP-AUDIT.md` with the date, the commit, and **Pass**, **Fixed**, **Blocked** or **Not applicable** for each area.

Use `verify` for a bounded change and `ui-polish` for a focused visual refinement.

## Method

1. **Establish the target.** Read the project instructions, worktree and design references. Identify the app type and stack, and find the running preview, production URL, browser, device or simulator. Preserve unrelated changes. On Vercel, compare the intended production host with the real one: a `vercel.app` URL is normal for a preview and a finding on the public site. Mark what you can't inspect as unverified; don't guess.

2. **Map coverage.** List every canonical public route, dynamic route family and native screen from the router, content, links and sitemap. Make a small matrix of route families, journeys, states and device sizes. Check metadata on every public route, use representative routes and states for rendered checks, and exercise every distinct visible control. For a shared control, check the implementation and each variation. Don't imply exhaustive coverage of a large app.

3. **Web delivery and discovery.** For every public, indexable page check, in the rendered output:
   - its own useful title and description, and the intended absolute canonical URL;
   - working icons, and Open Graph and social-card tags with a reachable, suitable image. A shared image is fine only when it represents the page. If you can't see the real card, check the tags and image, and say that platform rendering wasn't observed;
   - robots rules and a sitemap that match the public routes and canonical host;
   - server-delivered content, status codes, navigation, named controls and recoverable errors, by the [agent-readiness guidance](references/agent-readiness.md). Retrieve an existing Is Agentic report for a public URL; starting or refreshing a public scan needs publication authority.

   Private or non-indexed pages don't fail for lacking these. Check current official guidance where framework or platform conventions matter.

4. **Product behaviour.** Follow the important journeys, and use the [first-use pass](references/first-use-pass.md) when onboarding or first-use conversion matters. Try every link, button, menu, form and control on each distinct route for its destination and visible result. Find placeholders, dead clicks, misleading disabled states and unfinished interactions. With safe test data, exercise loading, empty, success, validation, error, recovery and not-found states. Where they apply, interrupt a save and check that input is kept and retry works, submit twice, and use refresh, Back, Forward and scroll restoration. Feedback must tell pending, completed and rejected apart. Never trigger real payments, messages, deletions or other consequential actions to test them.

5. **Stateful risks.** For consequential state changes, retries, repeats, concurrency or partial failure, use [state-machine investigation](references/state-machine-investigation.md). Choose flows by impact, and record coverage and limits.

6. **Accessibility and responsive craft.** Test the project's real breakpoints at narrow mobile, common mobile, tablet, desktop and an awkward width between, such as 320, 390, 768, 1024 and 1280 pixels. Include long text, large data, empty data and errors. Check overflow, clipping, wrapping, touch and keyboard use, visible focus, headings and landmarks, control names, contrast, reduced motion, and image alternatives that match each image's purpose. On native apps use target devices or simulators for safe areas, dynamic text, keyboard, orientation, navigation, permissions, and offline and error recovery. A browser doesn't prove native behaviour.

7. **Consistency and runtime.**
   - Load key routes cold on a throttled connection and look for content that jumps, on load and after interaction, using `ui-polish`'s layout stability reference.
   - Compare screens with the design file and references, and shared components across screens using `ui-polish`'s detail pass, or one already done on the same commit. Look for drift in spacing, type, colour, buttons, radii and icons, and tell intended differences from unexplained ones. Don't impose a new direction.
   - Look for competing emphasis, redundant containers or steps, and effects that add friction, keeping useful content and the product's character. Use [the AI-slop patterns](references/ai-slop-patterns.md) as prompts, not rules.
   - Inspect console and network failures, debug output, development routes or files, unsafe build artifacts and exposed secrets, without printing a secret.
   - Measure route JavaScript or native performance against the project's own budget or a before and after baseline. Don't invent a universal threshold.

8. **Fix and recheck.** Make the smallest coherent fix that keeps the product's identity and behaviour, at the shared cause rather than page by page. Bring in `ui-polish` (accessibility included), `security-audit`'s focused work or `ios` when a finding needs depth; this skill still owns the matrix and the result. Re-run affected checks and look at the finished interface. When a larger design decision, missing environment or external setting blocks a safe fix, give the evidence and the smallest next action.

9. **Keep what you proved.** If the repository has no `ci` baseline, hand that to `ci` first. Then give `ci` the passing checks that are cheap, deterministic and need no live service, to add to the single check command. For a web app: route and metadata checks, accessibility and copy checks, the detail pass's checks, and the guard that fails when CI doesn't run a verify script. Slow, subjective or live checks stay with the pass; a recurring live one can be a scheduled workflow. Write the audit record.

## Limits

- Running at a checkpoint gives no authority to deploy or publish. Proposing CI changes is local; pushing them isn't. Nothing here authorizes deployment, publication, DNS, domain or external account changes, or destructive actions.
- Never expose a secret value.
- A source scan or successful build doesn't prove the rendered product, and one screenshot size doesn't prove it's responsive.

## Report

Say what you checked, the routes, devices and states you exercised, the fixes you made and rechecked, the commands or tools, and what still fails or was skipped. Mark each area Pass, Fixed, Blocked or Not applicable with brief evidence.
