# REVIEW-QUEUE.md Format

`REVIEW-QUEUE.md` schedules spaced review. It sits at the workspace root standalone, and at the journey root in a journey (Teach writes its rows there). It appears when the first item is taught. It is the single home of the row format and the interval rule; levels still change only by [the method](SOCRATIC-METHOD.md) Section 6. The queue only decides when to look again.

## Template

```md
# Review queue

| Capability | Subskill | Vary by | Last result | Interval | Next due | Last variant |
|---|---|---|---|---|---|---|
| {what the learner can do, in one line} | {track-id / subskill in a journey; the subskill standalone} | {what changes between variants; or exact recall: fact} | new / clean / hinted / missed | {whole days} | {YYYY-MM-DD} | {the last variant posed, or -} |
```

## Rows are item families

- A row names a **capability** and **how to vary it**, never one fixed prompt. Each review poses a new variant from the family, then records it in Last variant so the next one differs.
- Word-for-word recall is only for real facts (a name, a flag, a constant). Mark those `exact recall: fact` in Vary by. The answer stays fixed, so the variant is the cue or context that asks for it: a cue the learner has not seen is a fresh variant, and Last variant records it.
- The Capability text is the row's key: keep it unique in the file. Escape a `|` inside a cell as `\|`. Leave a blank line between the table and any text after it: the table ends only at a blank line, and every line above that must be a row.

## Interval rule

- A newly taught item starts with Last result `new`, Interval 1 and Next due the next day.
- **clean**: right, unaided, on a fresh variant. The interval moves up one step of the ladder 1, 3, 7, 14, 30, 60, 120 days, and stays at 120 at the top. An interval between steps moves to the next step above it.
- **hinted**: right, but needed any help, or the variant was not fresh. The interval stays the same.
- **missed**: repair it in the sitting first (the method's miss rule), then record it. The interval becomes 1 day.
- Next due = the review date + the new interval.

The ladder exists to reach long gaps cheaply; it is not claimed to be an optimal schedule.

## Using the queue

With Python 3, the bundled script lists what is due and writes the result. Run it from the Teach skill's directory, or give the script's full path:

```sh
python3 scripts/review_queue.py due REVIEW-QUEUE.md
python3 scripts/review_queue.py record REVIEW-QUEUE.md "<exact Capability text>" clean --variant "<variant or cue posed>"
```

`due` prints at most three due rows (Next due on or before today), oldest due first; `--limit` changes the cap and `--today YYYY-MM-DD` the date. `record` takes `clean`, `hinted` or `missed` and the variant posed, and rewrites only that row. Both stop with a message and write nothing on a malformed table, an unknown result, a bad date, or a Capability that matches no row or several.

Without Python, apply the same rule by hand: pick at most three rows with Next due on or before today, oldest first; after the review, set Last result, the interval by the rule above, Next due and Last variant on that row only.

Never tell the learner how many items are overdue or remain; offer the chosen items as the warm-up.

## Older queues

A journey started before this format may hold a six-column queue (`Item`, `Track / Subskill`, `Source`, `Last result`, `Interval`, `Next due`); the script refuses it. Convert it once, by hand. First move the old table, unchanged, to `REVIEW-QUEUE-OLD.md` beside it, so its Source links and original prompts are kept. Then, keeping every row's Interval and Next due, rewrite each Item as the capability it tests, move Track / Subskill to Subskill, write Vary by, change `assisted` to `hinted`, drop Source, and set Last variant to the old Item if it was a fixed prompt, otherwise `-`.
