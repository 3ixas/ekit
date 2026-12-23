---
name: full-stop
description: Build agreed work, prove it, have it reviewed and open its pull request, then stop without merging. Use when Elias says "full stop" or asks for agreed work to be built.
---

1. **Set up.** Work on a branch from the default branch. Leave other people's changes alone.
2. **List the proof.** Write down each thing that was agreed and the check that will prove it on the real behaviour. If something can't be checked, say so.
3. **Build** only what was agreed, in steps you can test. If you reach a product decision that wasn't settled, ask.
4. **Prove it.** Run the tests for what you changed as you go, and the project's full check once at the end. Go through your list and record what you saw.
5. **Review.** Start one reviewer in a fresh context, read-only, with the diff, the agreement and the project's standards, but not your own conclusions. Ask it for wrong behaviour, effects on existing callers, anything agreed that is missing, and anything added that wasn't. Check each finding against the code, fix the real ones, and prove those fixes. Review again only if the fixes changed behaviour.
6. **Open the pull request** in the way the project describes. Say why the change exists, what people will notice, what you saw when you checked it, any gaps, and how to undo it.
7. **Stop.** Don't merge. Report the pull request, starting with anything that weakens the result. Under short bold headings, say what works, how you checked it and what others need to do. Leave out any heading with nothing under it, and end with:

```
> **Goal:** <the result he wanted>
> **Done:** <what is finished, with the pull request>
> **Next:** <what happens now>
> **Needs you:** <his next action, or nothing>
```
