# Taste note

Elias keeps one private note of the design choices he has made across projects, why he made them, and the design idea behind each: `design-taste.md` in `3ixas/ekit-plans`. He is building his own eye for design with it, so it teaches as well as records. The note is evidence about past choices, never a brief or a house style.

Always read the current version, because other sessions change it often and nothing updates local copies. In a checkout of that repository (its Mac path is in the shared instructions), run `git fetch origin main`, then `git show origin/main:design-taste.md`; never trust the file on disk. Without a checkout, use the GitHub API; in a cloud thread, attach the repository if it's missing, as [saving from another project](#save-from-another-project) says. If only an old copy can be read, say how old it is. If none can be reached, say so in one line and carry on without it.

## Use it when designing

Open it after the product, audience and job are framed, so the subject leads.

- Use it to ask sharper questions and to explain options, for example: “You passed on dense rows in one project and chose them in another. Which does this need?”
- Search references from the product brief, not from the note, and never drop a reference or direction because the note leans the other way.
- A choice recorded for one project belongs to that project. Treat only the note's patterns as leanings, and check them against this product too.
- In an options round, let a direction lean on the patterns that suit this job, so it starts close to his taste. Make sure at least one departs from them, and say which. The note updates itself, so without that check it would slowly narrow what he sees.
- Never carry a colour, typeface, size, motif or layout from another project because the note mentions it.
- The project's agreed qualities, `DESIGN.md`, usability and accessibility outrank the note.

When showing options, name the design idea that separates them in plain words, with something visible to look for. One idea per decision is enough.

## Keep it current

Elias has given standing permission (2026-12-23) to update the note during any design work without asking about each entry. It should always show his current taste.

**When.** Update it after a round in which he picks, rejects, corrects or reacts to how something looks, moves or reads, and at the latest before the session ends. That includes changes he makes on a canvas, which you see when carrying them back. The session talking to him writes it; helpers and implementers report choices to that session.

**What counts.** Only what he said or did. Skip silence, bug fixes, one-off content and your own preferences, and make no update when a round taught nothing new. Never ask a question only to fill the note.

**How to write it:**

- **Entry:** add a row to the table of choices by project: date, project, what he chose, over what, and why. Quote his reason, or mark a guess as a *reading*. Mark a recommendation he accepted as agreed. Add it under choices seen in one project only when it also teaches a design idea the note lacks.
- **Pattern:** add one when a second, different project repeats a choice. Word it as a quality with its design idea and something to try, without values.
- **Newer choice against an older pattern:** if the job differs, record it under where his choices disagree and say what differed. If the job is alike, his taste has moved: reword or retire the pattern, and add a dated line under how his taste has changed. Keep the old rows in the table, because they show how his eye developed.
- **Size:** merge overlapping patterns and shorten old rows before the note becomes long to read.
- **Privacy:** leave out client names, confidential work and personal details. Never copy the note's contents into a public repository, a prototype or a shared page.

**How to save it.** Fetch again just before writing, and make the smallest edit to the version on `origin/main`, never to one read earlier. Work in a temporary detached worktree of `origin/main` so uncommitted work in the main checkout is left alone, commit only the note, push with `git push origin HEAD:main` without force, and remove the worktree once the push lands. Through the GitHub API, send the file's current `sha`. If the push or update is refused, fetch, reapply your edit to the new version and try again; keep every entry another session added. If you can't write there, put the entry in your final message, marked as not saved.

**Tell him.** Say in one line what changed, such as “Taste note: added your pick of B, and reworded the pattern on spacing.” He can correct or undo any of it, and his correction wins.

### Save from another project

A cloud thread whose project doesn't include `3ixas/ekit-plans` attaches it for this session with `add_repo` and `access: "push"`. Permission checks may still block the save, because they trust the repositories a thread started with. If they do, and project memory doesn't show he already declined:

1. Tell Elias first, in the thread: adding `ekit-plans` to this project lets his design choices save here, and every later thread in the project could then read and change his private plans and handoffs.
2. Call `add_repo` once more with `access: "push"` and `save_to_project: true`, which shows him a card to allow or decline.
3. If he allows it, try the save again; access may only start with the next thread. If he declines, record that in project memory so no later thread asks again.

Whenever the entry still can't be saved, put it in your final message, marked as not saved, and carry on designing.
