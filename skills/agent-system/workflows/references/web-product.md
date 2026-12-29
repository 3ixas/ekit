# Build a web product or feature

For a new product or feature. The full route is for work that spans sessions, touches six or more files, starts a product, or involves money or stored data; otherwise keep each step small.

## 1. Check the ask

Read the project's `STRATEGY.md` first. Does the ask fit a principle, does it move a number, and would a tiny version show it? With no file, ask what it should move or what done looks like, suggest `strategy`, and don't invent principles. Come back with "yes, here's the proof" or "no, here's why". **Elias decides.** Skip this for small settled changes. A new product sets its goal in step 2.

## 2. Agree it (`grill-with-docs`)

- Look up what can be looked up. Ask only what Elias must decide, in rounds, with options and what each one means. Keep going until nothing that would change the build is open: a small app may take one round, a complex one several.
- Cover who uses it, the main action, what it must never get wrong, what happens at the edges, what is stored, and what is left out. Raise the questions he may not know to ask.
- Set how much time this is worth, and what would make you stop.
- Read back what it will do, with one worked example using real values.

**Stop for a yes.** Keep the agreement in a file with the project, and update it when something changes. For a new product, `strategy` records the goal, and principles as he settles them.

## 3. Try the riskiest part (`prototype`)

If you can't tell how something should feel or whether it can work, make two or three throwaway versions and let him pick. Skip this when nothing is uncertain.

## 4. Rough version (`implement`)

Build only the main action, really running, on `implement`'s branch and unmerged. Say how to open it and give one task to try with real values.

**Stop: keep, change or bin?** After two failed fixes to the same problem, go back to step 2 or 3.

## 5. Finish it (`implement`)

Build the rest of the agreement and nothing beyond it. It isn't delivered until step 6 passes. If it won't fit in one session, write a short spec and tickets that each work on their own: `to-spec`, `to-tickets`, then `implement` for the set.

## 6. Try to break it (`verify`)

Check the running product against the agreement, then try bad input, awkward cases, phone size and keyboard, using `ui-polish` and, for accessibility, the `ui-polish` skill's `references/accessibility.md`. Fix what breaks the agreement and list the rest. Then `implement` reviews and delivers the final version. Run `app-audit` before a first release. Say what was skipped.

## 7. Release (`release`)

**Stop: only when Elias says so,** to a few people first. See what they do with it, then open it up. Read the number the product is meant to move, and record it in `STRATEGY.md`.
