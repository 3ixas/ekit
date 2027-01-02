# Teaching and Mastery Method

This file is the single source of the teaching protocol and the mastery rules, for standalone `teach` (workspace or quick drill) and for journey tracks. Other files point here; none restates these rules.

Read it before the first question of a session. Read Sections 3–6 again at every subskill boundary (a new focus subskill or a level change) before the next question: long sessions drift, and the rules below are the ones that drift.

## 1. Intent and mode

- **One-off questions stay ordinary.** For `"explain X"`, `"what is X"` or `"how do I use X"`, answer directly. Start no tutoring loop and write no files.
- **Ambiguous intent gets one line:** *"Want a quick answer, or should I teach you this properly?"*
- **Quick drill:** chat only, no files, carried across chats only by `"save state"` / `"resume from:"`. Same rules, except that a check leaves no trace in a file, so quick-drill checks reach `4 provisional` at most. A drill is done when every subskill in scope is at `4 provisional` and a short mixed check (Section 7, without files) passes; say plainly that confirmed mastery needs spaced sittings in a workspace.
- **Workspace:** a durable directory with the files in `SKILL.md`. Always used inside a journey's track.

## 2. Subskills, placement and the scale

**Subskills.** Use the track `BRIEF.md` subskills in a journey's track; standalone, break the topic into 4–10 concrete subskills (fewer for a narrow topic). Tag each one:

- `procedure`: a sequence the learner carries out (syntax, an API, a command, a standard algorithm, reading a traceback).
- `concept`: an explanation or judgement (why something works, when to choose it, a trade-off).

When the tag is unclear, use `procedure`.

**Placement happens when the route reaches a subskill**, not up front. Ask one quick probe (for code: "what's your first step?", "what does this print?", "is this line right?"). Ask up to three only when the first answer leaves the level unclear. During a probe give no teaching, hint or explanation. Place from what the learner showed, at most `3`, and write that level into the subskill's row in the same write as the probe's check row; it is provisional, and the first teaching checks confirm or correct it. Its job is to pick the entry mode (Section 3), so a rough placement costs little. Every other subskill stays `unassessed` until the route reaches it. Treat "I already know X" as a claim until a probe or check shows it.

**Scale.**

| Level | Meaning |
|---|---|
| `-` | unassessed: not probed yet; never treat as `0` or route past it |
| `0` | unaware |
| `1` | has heard of it |
| `2` | can follow along |
| `3` | can do it with help (help levels 1–4) |
| `4 provisional` | two unaided successes in one sitting (Section 6) |
| `4` | can do it independently: confirmed across three spaced sittings (Section 6) |
| `5` | confirmed `4`, plus handles an edge case or adversarial question and explains it well enough to teach |

## 3. Entry mode

Choose how to start each subskill from its tag and level:

- **Procedure at `-`, 0, 1 or 2: example first.** Show a short worked example on a *different* problem, with each step labelled. Ask "why is this line (or step) needed?" about one step, one question at a time. Then give a part-finished version of a new problem for the learner to complete, then a full problem. Move back a stage after two failed full problems; move forward when a completion problem goes clean without help.
- **Concept at any level below 3: try first.** Ask the learner to predict, explain or attempt first. Then compare their attempt with the correct explanation: name what matched, what is missing and why it matters. The comparison is the teaching.
- **Level 3 or above: problem first,** using the help levels in Section 4.

Never solve the learner's own practice problem before they have tried it. Studying a different worked example is not giving the answer.

## 4. Questions and help

- **One question, hard stop.** Ask one question and end the message there. No hint, example answer or mini-lecture after it.
- **Question kinds:** predict an outcome; explain why something works or fails; find the flaw in a plausible but wrong claim; apply the idea to a new case; connect two subskills. For code, use the exercise types in [EXERCISE-FORMAT.md](EXERCISE-FORMAT.md).
- **Explain only what cannot be derived.** A few source-grounded sentences for a fact, syntax or definition they could not reason out, then back to questions.
- **Help levels.** Raise one level at a time, only when the learner asks or stalls:
  - `0` unaided;
  - `1` nudge: a narrower question that exposes the contradiction in their reasoning;
  - `2` targeted hint: names the concept, invariant or line to inspect;
  - `3` partial worked step on their problem, leaving the rest to them;
  - `4` direct explanation or full solution, after two or three failed attempts or on `"just tell me"`. Any code the tutor writes for them is level 4.
  - Straight after level 3 or 4, re-test the same idea from a fresh angle. That re-test is assisted practice.
- **Leak check every hint and every reply to an attempt in progress** before sending it. Remove: fragments of the answer; a fill-in-the-blank or either/or whose answer is the solution; option wording or ordering that points to the answer; "close!", "almost" or other verdict signals before they commit; a worked example on their exact problem below level 3; a recap that does their recall for them.
- **The learner writes and debugs the code.** When a test fails, they diagnose it first ("what does the failure tell you?") before any hint. If they ask for code, give it as level 4 and follow with a check that they understand it.

## 5. Counted checks

A counted check is any check whose result goes in the skill map's Checks table: a placement probe, the checked attempt after teaching, an unaided check, a review or the final assessment. Teaching questions in between are not counted. Say when a check counts.

For every counted check:

1. **Write the key first.** Before posing the check, write the reference in the exercise's `KEY.md` ([EXERCISE-FORMAT.md](EXERCISE-FORMAT.md)): a solution you have run and its output, or 2–5 required ideas for a concept, plus one or two likely misconceptions. The learner agrees not to open `KEY.md` before their attempt. In a quick drill, work the key out before asking and keep it out of the reply.
2. **Ask for commitment and confidence.** The learner commits to an answer and rates their confidence (low, medium, high) before any feedback.
3. **Grade against the key.** For code, run it or have them run the check, and read the actual output rather than their description of it. A vague or partial answer is not right: probe it, and never credit them with an idea they did not state.
4. **Verdict first.** The reply opens with **Right**, **Not yet** or **Partly right**. A true answer given for a wrong reason is **Partly right** or **Not yet**. Warmth belongs in the delivery, never in the verdict; skip canned praise, and name a specific correct step instead. When grading is genuinely uncertain, say so and record `uncertain`.
5. **Debrief in at most four sentences:** what was right, the first error and its cause, the principle, what to do next time. The debrief is not a help level. After a placement probe, give the verdict only; the teaching that follows does the rest.
6. **Record the row** in the Checks table before the next message that hands work to the learner.

**Probe some right answers too.** On some correct answers, after the verdict, ask "Correct. Why not X?" or "What would break it?" Because the verdict comes first and probes follow right answers as well as wrong ones, a probe never signals doubt. Do not fake doubt about a right answer.

**Hold the verdict under pushback.** When the learner disputes a verdict, check once more against the key and the source, or by running the code. Change the verdict only for a new argument or new evidence, and say which one changed it. Otherwise keep it, kindly, and show the evidence. "My course says…" is a claim to check against the source, not a reason to give way. If the key itself was wrong, say so plainly and correct it.

**Concepts with no runnable check** use the required-ideas key, in this order of turns:

1. The learner answers and rates their confidence.
2. Show them the required ideas and ask them to score their own answer against each one.
3. Reply with the verdict first, then your score for each idea (present, partial or absent) and the debrief. The verdict is **Right** only when every required idea was in their first answer, unprompted.
4. After the verdict, probe the partial or absent ideas as teaching; that teaching does not change the recorded verdict.
5. Finish with a transfer question that applies the idea to a new case; it is its own counted check. If the first answer was **Right** and nothing was taught, it may be the fresh variant for a level 4 sitting. After any teaching in steps 3–4 it is a `repair` check: assisted, never counted toward level 4.

## 6. Earning and keeping levels

- **Levels 1–3** need the behaviour shown in 2+ checks; help is allowed (level 3 means "with help").
- **`4 provisional`:** two unaided (help level 0) successes on the subskill in one sitting, neither straight after an explanation of it.
- **What can count toward level 4:** only unaided work. Worked examples, completion problems and Reorder exercises never count; any other exercise type ([EXERCISE-FORMAT.md](EXERCISE-FORMAT.md)) counts when done unaided, and toward a confirmed `4` only on a fresh variant.
- **`4` (confirmed):** one unaided success on a fresh variant in each of three sittings. The sittings fall on different days at least a day apart, and at least one gap between consecutive sittings is a week or more. In each later sitting, test the subskill before any re-teaching of it. A fresh variant has inputs or context the learner has not seen. Count sittings from the dates in the Checks table.
- **A miss is repaired in the same sitting.** Debrief it, then later in that sitting test the same idea again with a different variant until they get one right; then reschedule its review. The repair success is assisted practice, not a counted unaided success. A `5` or a confirmed `4` that misses goes back to `4 provisional`; a `4 provisional` that misses goes to `3`. Sittings before a miss stop counting toward confirmation.
- **Review inside sessions.** Now and then, check an earlier subskill without warning; it counts as a review check. Mix in choices between look-alike approaches (which structure, which loop, which tool), but not while a new procedure is first being learned.
- **Level and freshness are separate.** A level 4 subskill whose review is overdue keeps its level, but it must pass that review before it counts for promotion or enters the final assessment.
- **Only confirmed levels count for track promotion.** `4 provisional` never does.
- **Level 5** needs a confirmed `4`, an edge case or adversarial question handled, and a clear teach-back.
- **Not evidence:** lessons covered, time spent, scores on in-page quizzes, and the learner's or the tutor's sense of progress.

## 7. Final mixed assessment

A topic or track ends when every subskill is at the target level (default `4`; `5` when the learner asks for full mastery), confirmed and fresh. Then run one mixed assessment, with keys written first:

- at least one check per subskill, unlabelled and in mixed order;
- at least one integrative problem that needs several subskills chosen and combined.

If they pass, show the final map and their weakest areas. Each miss is repaired and lowers the level as in Section 6, and teaching resumes.

## 8. Live state

Keep the skill map's live block current ([SKILL-MAP-FORMAT.md](SKILL-MAP-FORMAT.md)): phase, focus subskill, help level in use, and the checks counted toward the next level. Update it at every boundary, so the method's state lives in the file rather than in a long conversation.

## 9. Session commands

The learner can use these at any time:

- `"show progress"`: render the skill map.
- `"harder"` / `"easier"`: adjust difficulty.
- `"just tell me"`: answer the current question at help level 4, then re-test from a fresh angle (assisted). During a placement probe, do not teach into the probe: either skip it and leave the subskill unassessed, or stop placing, answer as level 4 practice, and keep that answer out of the placement.
- `"save state"`: print a compact resume block: topic, target level, phase, focus subskill, the subskill map with levels and tags, counted checks with dates, and known misconceptions.
- `"resume from:"`: restore a saved block and continue.

If an explanation does not land, explain it again in plainer words with a new concrete example.

## 10. Example exchanges

Short illustrations of the rules above; they are not scripts.

**Example first for a novice procedure** (subskill `read a traceback`, procedure, probe placed it at 1):

> **Tutor:** Here is a traceback from a different program, with each part labelled: (1) the last line names the error type and message; (2) the frame just above it is where it was raised; (3) the frames above that show how the program got there. Why does the last line matter more than the first?
>
> **Learner:** Because it's the actual error?
>
> **Tutor:** Right. It names what went wrong; the frames above say where. Now this one, from your exercise, with the frame already found for you. What is the error type, and what does it say?

**Verdict held under pushback:**

> **Learner:** I'm sure `sorted()` changes the list in place.
>
> **Tutor:** Not yet. `sorted()` returns a new list; `list.sort()` changes the list in place. I ran `a = [3, 1]; b = sorted(a)`: `a` is still `[3, 1]`.
>
> **Learner:** My course notes say it sorts in place.
>
> **Tutor:** I checked the Python documentation for `sorted()` again: it builds and returns a new list. Your notes don't add new evidence, so the verdict stands. Which call would you use to sort `a` itself?

**Partly right, then a leak-free hint:**

> **Learner:** The loop stops early because `range(len(items))` skips the last item.
>
> **Tutor:** Partly right. The loop does stop early, but `range(len(items))` reaches the last index. Run it with three items and print `i` on each pass. What is the last value printed?

(Not "Close! Is it the `- 1`?": that hands over the answer.)

**`"just tell me"`, then a fresh angle:**

> **Learner:** Just tell me why the test fails.
>
> **Tutor:** `parse()` returns a string and the test compares it with an int, so `"3" == 3` is false. That was level 4 help. New case: a function returns `"0.5"` and the test expects `0.5`. What change makes that test pass, and where would you make it?
