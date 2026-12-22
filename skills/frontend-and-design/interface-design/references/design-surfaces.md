# Design surfaces

The one rule for where a design direction or visual prototype is made, reviewed and kept. `interface-design`, `prototype`, `grilling`'s options rounds and explanation pages all follow it. A **design surface** is where an option or prototype is rendered for review: an in-repo HTML file (the default), an inline render of that file, the design mirror, or a canvas on request.

## Choose the surface

Pick by the fidelity the question needs first; when two rows match, the higher-fidelity need wins (real data over a static file). A need such as sharing or comments adds a surface on top; it never replaces the default.

| Situation | Surface |
|---|---|
| Options round or direction in a project repo | HTML file under `docs/design/prototypes/<YYYY-MM-DD>-<topic>/`, shown inline by path |
| Options round with no project repo | Inline HTML only, not saved; where nothing renders inline, a private artifact, or an HTML file linked by its absolute path |
| Predict-then-reveal check on a visible decision during grilling | An explanation page the grilling thread makes with the `prototype` skill's `references/explanation-pages.md`: a private artifact, with its HTML in the dated folder in a project repo, and that HTML file alone on hosts without artifacts |
| The question depends on real data, real auth or app context | In-app `?variant=` route on a `prototype/*` branch, shown in the live preview |
| Feel, motion or interaction only | HTML file in the same dated folder, with the interaction coded |
| Approved at sign-off | Copy to the design mirror and link it from `DESIGN.md` |
| Elias asks for comments or a link on work in progress | Publish that file as a private artifact, separate from the mirror |
| Elias asks for a canvas | The host's Design type, following its own instructions; `DESIGN.md` stays canonical and the repo HTML stays the source |
| Small settled change | No new prototype or mirror entry: use the existing system, `ui-polish` and `verify` |

For directions and options rounds: in T3, show a repo file inline by passing its path to `html_preview`, then `html_render`; that reaches every provider and the phone. In a Claude thread outside T3, publish the file as a private artifact and link it: that shows it in the app and on the phone, and the repo file stays the source. Republish the same artifact each round. Anywhere else, link the file by its absolute path. An explanation page is a private artifact wherever the host can publish one, in T3 too, and falls back to these routes only where it can't. Do not present options as screenshots; screenshots are the agent's own check evidence and `DESIGN.md` or PR illustrations.

## Shape the prototype

- **One self-contained file.** By default a single HTML file, needing no build step or running app, shows every direction, reachable through a switcher bar (arrow keys too) or laid side by side. Either counts as side by side for an options round: every option arrives together, one click apart. It opens on its own, including on a phone.
- **Real material.** Use the project's real CSS, fonts and tokens where they exist, copied into the file's own `<style>`, with small images and fonts embedded as data URIs: T3's `html_preview` does not load relative files. Use the real brand assets, and realistic content with the states the direction must cover. No placeholders.
- **Generation method.** Write the HTML as [generator prompting](generator-prompting.md) describes: reproduce an existing screen before varying it, describe structure, refine after selection. Read it again when feedback arrives as a marked-up screenshot.
- **In-app route only when needed.** Use `prototype`'s in-app `?variant=` route only when the answer depends on real data, auth or app context that a static file cannot fake honestly.

## Render-critique loop

Before round one, name the practitioner whose work this should stand beside, using the references. Then, before Elias sees any direction:

1. Render it headless, in this thread, at the target sizes `DESIGN.md` records (at least phone and desktop for a responsive web surface).
2. Critique each screenshot against the recorded references (open the Mobbin screens beside it), `DESIGN.md` and the [AI-default patterns](ai-default-patterns.md), using the [screenshot critique](screenshot-critique.md) checks.
3. For motion or interaction, also capture a frame sequence or short recording and drive the interaction; a still screenshot cannot judge feel.
4. Fix the material problems and render again.
5. Before the last round, give a fresh subagent only the screenshots, the brief and the references, and ask it to critique them as that practitioner would. Check its points against the render, then fix the ones that hold.

Run at most three rounds; most of the gain comes in rounds one to three. Stop early only when that practitioner would have nothing material left to flag. If a problem survives two fixes, rebuild that part within the agreed direction. After round three, stop and list the remaining minor issues rather than drift. Report what each round changed in one line per round. Save the final screenshots beside the HTML file, or on the `prototype/*` branch for an in-app route. Never commit screenshots of personal or account data to main.

If rendering is unavailable, say so plainly and present the direction as unrendered. Never claim a visual check that did not happen.

## Where files live

- **Static direction files** belong on main under `docs/design/prototypes/<YYYY-MM-DD>-<topic>/`, with their screenshots beside them, as `DESIGN.md` evidence. Commit them when the task's authority covers commits; otherwise leave them in the working tree and say so.
- **Code prototypes inside the app** live on `prototype/*` branches and never land on main.
- **Pruning.** Once a direction is approved, keep the files the exploration trail cites, chosen and rejected, with their screenshots, and delete the rest. Keep every agreed explanation page: it is the build's reference.

## Design mirror

A **design mirror** is a project's private Claude artifact holding a clean history of approved designs. The repo file stays the source.

- **Shape.** One private multi-file artifact per project, titled `<Project> · Designs`. Its index page lists approved directions newest first, each with date, topic and a link to its own page. Each page is a copy of the repo HTML at sign-off, showing the approved direction (open on it, or with the other directions removed), with its fonts and images bundled as artifact files so it renders on its own. When the approved direction came from an in-app route, first write a static HTML page of the approved variant with representative, non-personal content into the dated folder, and mirror that.
- **When.** Add the entry automatically at sign-off, a private write, once `DESIGN.md` records the approval. Create the mirror on the project's first sign-off and reuse it after that: the `DESIGN.md` link names it.
- **History.** A later approval, including a re-approval of an earlier direction, adds a new dated entry. Never overwrite an entry.
- **Link.** `DESIGN.md` links the mirror.
- **No artifact server** (a Codex or Antigravity thread, or the server is down): write `Design mirror: pending (<date>, <topic>)` in `DESIGN.md`, one line per approved entry. The next Claude session that opens the project's `DESIGN.md` adds each entry and replaces the lines with the mirror link.
- **Work in progress** becomes an artifact only to show it in a Claude thread outside T3, as an explanation page, or when Elias asks for comments or a link, and never as a mirror entry.

## Canvas on request

When Elias asks for a canvas he can edit by hand, use the host's Design type and follow its own instructions. `DESIGN.md` stays canonical and the repo HTML stays the source; when Elias finishes editing, carry his canvas decisions back into both before sign-off, since the mirror copies only the repo file.

## Authority

During design work, agents may create and update private artifacts, the design mirror and, on request, Design canvases without asking. Sharing any design, mirror included, or making it public always needs Elias's yes. Before any project material reaches an artifact or canvas, apply the NDA and client provider check from the Roles section.
