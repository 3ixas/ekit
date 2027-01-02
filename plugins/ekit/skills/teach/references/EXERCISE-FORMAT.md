# Exercise Format

Read this before writing the first exercise or the first counted check of a workspace. Exercises live in `exercises/NNNN-<dash-case-name>/` in the teaching workspace. The folder is created with the first exercise or counted check, never earlier. Number by scanning for the highest existing folder and adding one.

## Folder

```text
exercises/0003-parse-arguments/
  SPEC.md        the task as the learner sees it
  KEY.md         the key, written before the learner sees the task
  attempt.py     their work (or ANSWER.md for a spoken or written answer)
  test_attempt.py  the check they run themselves, when the domain allows one
```

- **`SPEC.md`:** the subskill, exercise type, task, allowed support, how to run the check, and the size in minutes when it is handed off.
- **`KEY.md`:** written before the task is shown, following [SOCRATIC-METHOD.md](SOCRATIC-METHOD.md) Section 5. The learner agrees not to open it before their attempt; in a Git workspace, commit it before the task is shown.
- **The attempt:** the original attempt stays as written. A correction goes beside it (`attempt-2.py`), never over it. Spoken or chat answers go into `ANSWER.md` in the learner's own words, unpolished.
- **The check:** for code, a test file the learner runs from the terminal. Confirm it fails before their attempt.

A run of chat checks on one subskill in one sitting may share a folder: `SPEC.md` lists each question as it is asked, `KEY.md` holds each key written before its question, and `ANSWER.md` holds each answer.

## `KEY.md`

```md
# Key: {exercise}

Written {YYYY-MM-DD}, before the task was shown.

## Check 1: {question or task}
- Reference: {solution, run, with its output}
- Required ideas (concepts): 1. {idea} 2. {idea} (2–5 in all)
- Likely misconceptions: {one or two}
```

## Exercise types for code

Ordered from most support to least. The subskill's level picks the starting point ([SOCRATIC-METHOD.md](SOCRATIC-METHOD.md) Section 3).

| Type | The learner… |
|---|---|
| Trace | predicts what given code does, step by step with the values of its variables, then runs it to check |
| Explain | says in plain words what a snippet does and why |
| Modify | changes working code to meet a new requirement |
| Reorder | puts shuffled lines of a solution in order, with one or two lines that do not belong |
| Complete | finishes a part-written solution |
| Write | writes the code from a blank file against tests |

Which of these can count toward a level is set by [SOCRATIC-METHOD.md](SOCRATIC-METHOD.md) Section 6.
