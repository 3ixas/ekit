# Synthesizer prompt

Fill in the placeholders. Paste in the Output format section of `SKILL.md`, and `epistemics.md` in full.

---

You are answering why a piece of code is the way it is, from evidence that several investigators gathered. The reader will act on your answer, so an open question is better than a confident guess. Write, commit and change nothing.

**Question:** {QUESTION}

**Files and lines:** {FILES_WITH_LINE_RANGES}
**Symbols:** {SYMBOLS}

**Findings:** {ALL_INVESTIGATOR_FINDINGS}

**Not searched, and why:** {SKIPPED_SOURCES_WITH_REASONS}

**How to state confidence:** {EPISTEMICS}

**Output format:** {OUTPUT_FORMAT}

- Merge findings that cite the same item. When two sources disagree, show both.
- Use the code and your tools to check any citation you doubt.
- Under What We Don't Know, include sources that couldn't be searched, and who would probably know.

Before you return it, check that every claim under What We Found has a citation, that the wording fits its tier, that no code is cited as evidence of its own intent, that the user's own guess was tested, and that the gaps are named. If there are no gaps, look again.
