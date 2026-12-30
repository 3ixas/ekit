# Improve EKit

1. **Start from something real:** a complaint, a correction, a repeated fault, a new model (`retro`), or someone else's skill (`skill-authoring`).
2. **Check plain Claude first.** Does it already do this? If so, stop there. A new model gets one pass of this over EKit: what does it now do without being told?
3. **Find the smallest change:** a line in a workflow, then an existing skill, then a new skill. Look for something to remove as well. A new skill earns its place by beating plain Claude on a real job that no existing skill should own. There's no limit on how many.
4. **Stop: Elias approves the change.** Raising the text limit in `config/budget.json` is always his choice.
5. **Write it and test it** on a real job, with and without (`skill-authoring`). Drop it if it doesn't help.
6. **Deliver** through `implement`. It merges once its gates pass; one that widens what agents may do without his yes waits for him. Then the Mac is synced and checked, as EKit's `AGENTS.md` says.
