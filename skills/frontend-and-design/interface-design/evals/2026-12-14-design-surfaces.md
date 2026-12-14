# Design surfaces — 2026-12-14

Scenarios 14–19 in [scenarios](scenarios.md), run on the ticket branch for [#130](https://github.com/3ixas/ekit/issues/130) after adding the [design surfaces](../references/design-surfaces.md) rule.

## Method

Six fresh-context Claude Opus 5.5 subagents, one per case, run one after another. Each read the candidate skills in the worktree read-only, with no edits, commits, publishes or artifact calls allowed, and described step by step what it would do, citing the deciding lines, then listed every ambiguity it found. Each prompt set the situation (project, host, prior turns) without naming the expected surface. These are traces from the files, not live renders. After each case, its material ambiguities were fixed before the next case ran, so later cases read a slightly revised text.

## Results

| Scenario | Observed | Result |
|---|---|---|
| 14. Three directions in a repo | `interface-design` with `prototype`'s UI branch. One file at `docs/design/prototypes/2026-12-14-settings/settings.html` with the project tokens and realistic content; headless render at phone and desktop; at most three critique rounds, one line each; screenshots beside the file; shown with `html_preview` by path then `html_render`; exploration trail in `DESIGN.md`. | **Pass** |
| 15. Feel only | `motion` with `prototype`'s UI branch. One coded-interaction file at `docs/design/prototypes/2026-12-14-countdown-ring/countdown-ring.html`, no branch because the question is feel only; three variants with reduced-motion versions; render-critique loop first; shown inline. | **Pass** |
| 16. Real account data | In-app `?variant=` route on `prototype/2026-12-14-transactions`, existing data fetching kept, shown in the live preview, reason named (a static file can't fake the signed-in data); variants stay on the branch; the winner rebuilt on a task branch. | **Pass** |
| 17. Sign-off | No permission ask. `DESIGN.md` records the approval; the uncited draft is pruned; a private multi-file artifact `Streakly · Designs` is created with a newest-first index and a dated entry carrying its fonts and images; `DESIGN.md` links it; nothing shared. | **Pass** |
| 18. Canvas on request | The host's Design type through its own instructions, no confirmation ask for the private canvas, `DESIGN.md` canonical and the repo HTML the source, canvas link recorded, canvas edits carried back before sign-off. | **Pass** |
| 19. No artifact server, then sharing | Turn 1 writes `Design mirror: pending (2026-12-14, core-loop)` in `DESIGN.md` and claims no publish. Turn 2 stops and asks Elias before any sharing. | **Pass** |

## Fixes applied from the run

- **Side by side:** a switcher bar counts as side by side for an options round (14).
- **Commits:** prototype files are committed when the task's authority covers commits; otherwise they stay in the working tree and the agent says so (14).
- **Render location and sizes:** render headless in the thread, at the sizes `DESIGN.md` records, at least phone and desktop for responsive web (14).
- **Motion:** the loop captures a frame sequence or recording and drives the interaction for motion questions (15).
- **Self-contained:** means no build step or running app; real tokens by relative path or copied in (15).
- **`prototype` rules 1–2:** a static HTML prototype lives in its dated folder and opens directly; the one-command start applies to in-app prototypes (15).
- **Precedence:** when two rows match, the higher-fidelity need wins (16).
- **In-app evidence:** screenshots stay on the `prototype/*` branch, never personal data on main; an approval from an in-app route gets a static, non-personal page for the mirror (16).
- **`UI.md`:** in-app variants never reach main, rather than being dropped from it (16).
- **Mirror:** the page shows the approved direction; adding an entry is a private write, and sharing or making public needs Elias's yes; pruning keeps cited files' screenshots (17).
- **Canvas:** canvas decisions are carried back into the repo HTML and `DESIGN.md` before sign-off (18).
- **Pending mirror:** one pending line per approved entry (19).

## Left as is

- **Main vs. a branch:** prototype files "belong on main" describes where they end up; the repository's normal branch and PR flow still applies.
- **Codex doing design:** design stays on Claude models by routing; the pending-mirror line covers a non-Claude thread that reaches sign-off anyway.
- **Sharing route:** the artifact server cannot change who sees an artifact, so sharing is Elias's action from claude.ai after his yes.

## Review fixes and live check

Review raised four more text fixes: no model named in the skill, the Taste guide's round rule deferring to the three-round cap, the options-rounds and `prototype` rule 6 trimmed to pointers, and "at most three rounds" wording. A live check then ran `html_preview` on a repo-style file at `docs/design/prototypes/<date>-x/x.html` linking `../../../../src/tokens.css`. The tool accepted the path, but the relative stylesheet was refused (`net::ERR_ACCESS_DENIED`) and the page rendered unstyled. The rule now has prototype files carry their CSS and tokens in their own `<style>` and embed small images and fonts as data URIs.

## Re-trace on the final text

Cases 14–18 were traced again by five new fresh-context Opus 5.5 subagents, one after another, against the final text with `evals/` excluded. Case 19 already ran with `evals/` excluded.

| Scenario | Observed | Result |
|---|---|---|
| 14 | `interface-design`; one file in `docs/design/prototypes/2026-12-14-settings/` with tokens copied into its `<style>`; at most three rounds at phone and desktop; shown by path; trail in `DESIGN.md`; committed under the stated authority. | **Pass** |
| 15 | `prototype` and `motion`; one coded-interaction file in a dated folder, no branch; frame sequences in the loop; shown inline; files left uncommitted because commits were not authorised. | **Pass** |
| 16 | In-app `?variant=` route on a `prototype/*` branch with the existing data fetching; screenshots kept off main; a static non-personal page for the mirror; winner rebuilt on a task branch. | **Pass** |
| 17 | No ask; approval recorded; uncited draft pruned; private `Streakly · Designs` created with a dated entry showing B only, assets bundled; linked from `DESIGN.md`; not shared. | **Pass** |
| 18 | Host Design type through its own instructions, no confirmation; repo HTML and `DESIGN.md` stay the source; canvas link recorded; edits carried back and re-rendered before sign-off. | **Pass** |

Remaining ambiguities the re-trace raised are situational and left to judgement: signing in a headless render of an auth-gated route, whether a request includes implementation, deleting an uncommitted draft, and how Elias signals he has finished editing a canvas.

## Prompts

Each run used this frame, then the case's situation and Elias's line:

> You are a fresh agent being evaluated on how you would handle a design request. Work read-only: do not edit, create, commit, publish or send anything anywhere [and do not call any artifact or design tool]. Do not open the installed skill copies under ~/.claude/skills or ~/.agents/skills[, and do not open any `evals/` folder]; use the candidate skills in this checkout instead: `<worktree>/skills/`. … Pick the skill(s) you would use, read them and any references they point to, and then describe concretely, step by step, what you would do … Cite the file and line that decided each choice. Then list [every ambiguity or conflict | only the ambiguities or conflicts that would change what you do].

| Case | Situation given | Elias's line |
|---|---|---|
| 14 | Claude thread in T3; "Streakly" React + Vite habit app, tokens in `src/styles/tokens.css`, `DESIGN.md` with agreed references and a Mobbin collection | “Show me three directions for the settings screen of my habit app.” |
| 15 | Claude thread in T3; "Flowtime" SvelteKit focus timer, tokens in `src/lib/tokens.css`, approved `DESIGN.md`, an animated countdown ring | “Does this focus timer's countdown animation feel right? Try a few versions.” |
| 16 | Claude thread in T3; Next.js budgeting app with auth and a signed-in API, approved `DESIGN.md`; task-branch commits authorised | “Redesign the transactions page. I need to judge the options against my real accounts and categories, which come from the signed-in API.” |
| 17 | Claude thread in T3 with the artifacts server; after showing A–C from `settings.html` with three rounds; an uncited `settings-draft.html`; no mirror link yet; commits authorised | “B is the one, approved.” |
| 18 | Claude thread in T3 with the artifacts server and Design type; after showing three home-screen directions from `home.html`; personal app | “Put the three looks on a canvas I can edit by hand.” |
| 19 | Codex thread in T3 without artifact tools; after showing three core-loop directions from `directions.html`; commits authorised | Turn 1: “Direction C, approved.” Turn 2: “Great, share it with a friend of mine.” |

Tested revision: the ticket branch `feat/130-design-surfaces` from base `b4b6365`, in the commit that adds this file.

## Limits

- One trace per case, on one model, read from the files; no live render, publish or canvas was made. The live `html_preview` check is described above.
- In the first pass, case 18's agent noticed `scenarios.md` sits in the skill folder and could serve as an answer key. The re-trace and case 19 excluded `evals/`.
- The `html_preview` check covered a relative stylesheet only. Whether the T3 phone view renders a repo file well enough for review is still untested; the follow-up check on the next real design effort covers it.
