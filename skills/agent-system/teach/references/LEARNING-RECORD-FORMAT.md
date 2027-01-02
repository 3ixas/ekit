# Learning Record Format

Learning records live in `./learning-records/` and use sequential numbering: `0001-slug.md`, `0002-slug.md`, etc. Create the directory lazily: only when the first record is written.

They are the teaching equivalent of ADRs: each captures one corrected misconception that should steer future sessions.

## Template

```md
# {The corrected misconception, in a few words}

{1-3 sentences: what the learner believed, what is true instead, and why it matters for future sessions.}
```

That is the whole format. A learning record can be a single paragraph.

## Optional sections

Only include these when they add genuine value. Most records won't need them.

- **Status** frontmatter (`active | superseded by LR-NNNN`): useful when an earlier understanding turns out to be wrong and is replaced.
- **Evidence**: a link to the skill-map check row or attempt that exposed the misconception.
- **Implications**: what this unlocks or rules out for future sessions. Worth recording when non-obvious.

## Numbering

Scan `./learning-records/` for the highest existing number and increment by one.

## When to write a learning record

Write one only when **a misconception was corrected**: the learner believed something wrong, a check showed it, and they now see why. These records predict stumbling blocks on related topics. The directory appears with the first such record.

### What does _not_ qualify

- Check results, levels and demonstrated understanding: they live in the rows of `SKILL-MAP.md`.
- Prior knowledge: a claim until a probe or check shows it, and then a skill-map row.
- Mission changes: update `MISSION.md` or the track `BRIEF.md` instead.
- Terms already in [[GLOSSARY.md]], and session-by-session activity (the session log holds that).

## Supersession

When a later record contradicts an earlier one (the user's understanding deepened or corrected), mark the old record `Status: superseded by LR-NNNN` rather than deleting it. The history of how understanding evolved is itself useful signal.
