# Roles, reviews and delegation

The shared instructions and other skills call this "the Roles section". "I" and "me" are Elias. Read it before choosing a model, reviewing, delegating, generating an image or a sound, checking sound or getting a second opinion.

Skills name roles; this table names the models. In the Claude app, a thread's model and effort come from the project's settings, the coordinator's brief or the thread's model picker. In T3, select one with `modelSelection` (`t3_thread_launch`) or `target` (`delegate_task`) using the instance, model and option shown, and always set the reasoning option explicitly.

For every new T3 thread or child, including connector launches, handoffs and fallbacks, use `claude-t3` for Claude and `codex-t3` for Codex. If the isolated instance is unavailable, report it. Never fall back to a native instance. Resume existing threads on their original instance.

| Role | Model | Reasoning | Fallback |
|---|---|---|---|
| Lead | Claude Opus 5.6 (`claude-t3`, `claude-opus-5-6`, option `effort`) | `high` | GPT-6.3 Astra at `medium`, under the Claude quota rule below |
| Engineer | Claude Opus 5.6 (`claude-t3`, `claude-opus-5-6`, option `effort`) | `medium` | GPT-6.3 Astra at `medium`, under the Claude quota rule below |
| Reviewer | Gemini 4 Neon via Antigravity (`antigravity`, `gemini-4-neon`, option `thought_level`) | `medium`; a hard review runs on GPT-6.3 Astra at `high` instead | GPT-6.3 Astra via Codex (`codex-t3`, `gpt-6.3-astra`, option `reasoningEffort`) at `medium` |
| Principal | Claude Opus 5.6, as above, in a fresh thread or child | `xhigh` | Claude Fable 5.2 (`claude-fable-5-2`) at `high`, when Opus does not settle it |

- The **Lead** orchestrates ticket graphs and owns grilling (`grill-with-docs`), `wayfinder` and other long-horizon framing, product planning, specs, ideas, `to-tickets`, architecture, product and UI/UX design (flows, hierarchy, visual direction), long interactive sessions, escalations, and the research and diagnosis below. It also implements complex tickets from the start: cross-package changes, migrations, unclear invariants and debugging across components.
- The **Engineer** is the default implementer: scoped feature slices, routine backend work, frontend and UI implementation (including browser iteration on it), bounded refactors and tests.
- The **Reviewer** runs review through `code-review`, hard reviews included, on the model the review independence rule below picks. It never implements, writes or edits tests, or does product or UI/UX design. It may run existing checks during a review, but never creates or changes anything it will later review independently. Apart from second opinions and the image edits below, Neon does no other routed work by default, so its allowance goes to reviews.
- The **Principal** decides and diagnoses; it never implements, reviews or orchestrates by default. Use it when the Lead reproduces a failure but cannot isolate the cause, or when conflicting evidence still blocks a consequential decision after the normal pass. Ask it for the decision or diagnosis, its evidence and a verification plan, then hand the build or fix back to the Lead or Engineer. Keep its sessions short, and record each use in the run's `Routing:` line, or as `Routing: principal=<model>@<effort>×<uses>` in the decision record when there is no PR.
- Ticket role precedence: (1) my explicit override ("use the Lead", "use Neon"), (2) the ticket's `Role:` tag (`to-tickets` tags `Role: Lead` for the complex work above), (3) default **Engineer** for approved, bounded tickets. Ad-hoc coding in a Lead thread stays on the Lead. Implementers write the copy, docs, PR bodies and commits in their own run. Before opening or sharing an NDA, client or secret-heavy repository's private context with any provider, including in pickup, research and review children, confirm its terms allow that provider; otherwise stop, route to one they allow, or ask me.
- Research and diagnosis: the Lead at `high` runs `why`, open-ended questions about how code works, approach comparisons and research that ends in a decision. A Claude Lead or Engineer thread can hand a bounded lookup (trace a call path, locate files, gather primary evidence, read logs) or a mechanical edit to a native helper subagent on Claude Sonnet 5.6 (`claude-sonnet-5-6`) at `medium`; keep lookups read-only. The calling thread opens the cited lines behind each claim the answer rests on, checks every edit, and lists one that edited as `Helper/claude-sonnet-5-6@medium` in `Routing:`. Sonnet never decides or reviews. Other hosts use the calling thread's model. For external research, follow "Web research" in the shared instructions; use Aside only when the task needs an interactive or signed-in browser. Debugging starts with the implementer when the failure is reproducible and local, and moves to the Lead at `high` for a cross-component cause.
- Claude quota: every Claude model here shares one allowance. Tell the five-hour window from the weekly cap. On a five-hour cap, the work waits for the reset: report the reset time and the resume command, keep the branch and any relay handoff, and do not poll. On the weekly cap, or when other work is blocked on the slice, hand it to Astra at `medium`, acting as the role it covers, with the branch or diff, what changed, what is left and the tests to run. Outside T3, push the branch and leave that state in the PR for Astra to pick up.
- Review independence: every implemented slice is reviewed unless it's small and settled, as `implement` defines that, including Lead and resumed-escalation slices, each reviewer in a fresh-context child. A hard review is one for a high-risk slice, touching sign-in, permissions or security, payments, stored data or migrations, or core architecture, carrying `Review: hard`, or escalating after a stalled review loop; it keeps the Standards and Spec reviewers in separate children. Routine review order: Neon (`medium`), then Astra (`medium`), then Opus (`medium`). Hard review order: Astra (`high`), then Neon (`medium`), then Opus (`high`). Take the first available model in the order that did not author or materially shape the slice, fallbacks and escalations included; `code-review` covers tracking contributors, `same-model` reviews, and what to do when no reviewer is available. Never bring in Astra alongside Neon, so Codex usage stays for hard reviews, second opinions, fallback cover and the jobs below.
- Second opinions: when an adversarial view from another model family could change a consequential decision or conclusion, get one through T3 without asking me. Skip it for routine work and choices that are easy to undo. Use one fresh, read-only child (a T3 thread when you're outside T3): Astra at `medium`, or Neon at `medium` when Astra is the caller or is due to review the work. Use both, one after the other, only when the result needs two independent judges. Give it the question and evidence, not your preferred answer, and tell me what it changed. Settle a T3 thread once you've read it; if T3 is unreachable, carry on and say so. It never replaces the required review, and a model whose advice shapes a slice can't review that slice.
- Run threads and children in `full-access`, T3's default here. Antigravity's `auto` mode still asks me to approve network access and writes outside the workspace, which blocks `git push` and `gh`, so always start it in `full-access`. T3 refuses a mode broader than the launching thread's: when a thread still in `auto` or narrower must start Antigravity, tell me first that its tool calls will wait for my approval.
- A fallback covers one launch; the next launch tries the role's own model first. A fallback thread acts as the role it covers, and its `Routing:` entry names that role with the actual model.
- An Engineer escalates to the Lead, rather than guessing or asking me, when it reaches a decision the approved brief does not settle or stalls in the review loop; follow `implement`'s escalation reference. In a Claude thread outside T3 it asks me there instead, with its recommendation. The Principal returns a decision, never the ticket. Escalation is not fallback.
- Switch models only in a new thread or child, or here on my yes to a role nudge. A skill that calls for a role says so when it loads. When its model isn't this thread's, name the role and level once and offer to switch, then carry on unless I say yes (`t3_thread_configure` in T3; elsewhere I use the model picker). A Principal decision or diagnosis needed mid-task goes to a fresh Principal child instead.
- T3's Orchestrator models, Gemini 4 Carbon and OpenCode Go models are not routed.

## Delegating

- Start each worker with a fresh context, not the parent conversation, when the host supports it. Give it the task, scope, authority, constraints and evidence pointers it needs, and say when a fresh context isn't available.
- In T3, run background and cross-role children through `delegate_task`, not a background native agent. Outside T3, start same-provider helpers as native subagents, and in a local Claude thread start cross-model reviewers through the T3 Code connector, as [reviewers from a local Claude thread](local-claude-review.md) describes. A cloud thread follows [reviews from a cloud thread](cloud-review.md).
- Settle a T3 thread once you've read its result.

## Codex delegations

These are provider assignments, not roles. Image edits go to Google, but count as one of these delegations wherever the rules mention them. Codex uses `low` unless you set its effort.

| Job | Model | Effort |
|---|---|---|
| New images and mockups; sounds (effects, ambience, instrumental music, narration) | `gpt-6.3-astra` (`codex-t3`, option `reasoningEffort`) | `medium` |
| Edits to an existing image | Google's Nano Banana, through `gemini-4-neon` (`antigravity`, option `thought_level`) | `medium` |
| Read-only checks in a rendered browser or desktop interface, including through Aside; the sound of every finished video or game | `gpt-6.3-astra`, as for new images | `medium` |

Every web-research brief ends with a `Not covered or not verified` section, and the calling thread judges the result by how much relevant detail it covers, not only by whether the questions were answered.

- In T3, send these through `delegate_task`. In a local Claude thread, use the Codex plugin's `codex:codex-rescue` agent when available, or the T3 Code connector for sound checks. Headless verification checks stay in the thread. Try the table's route before looking up other image, sound or computer-use tools, unless I name a tool.
- Ask for read-only mode when the task needs no file edits. Keep the owning EKit workflow in its own thread, and verify the evidence that comes back.
- For a new image, tell Codex to call its built-in ImageGen tool, save the returned image, and report the tool used and the file path. Accept it only when Codex confirms ImageGen produced it and you can inspect the saved file.
- For an image edit, tell Antigravity to have its built-in `image-generator` subagent edit the original with `generate_image` once, without retrying, and to copy out the file without changing its type. Accept it only when Antigravity confirms that subagent made it and you can inspect the saved file. Compare it with the original: only what you asked for should have changed.
- Google returns images about 1,300 pixels on the long side and reportedly allows fewer than ten every five hours, counted apart from the allowance reviews use. Send the edit to Codex instead when the result must be larger, when Google refuses or fails, or in a local Claude thread outside T3. Say which one you used.
- For a sound (effect, ambience, instrumental music or narration), tell Codex to use its Sound plugin, never a substitute made with code. Save the WAV in the project, and report the tool used and the file path.
- If delegation is unavailable, fails or returns nothing usable, say so and give me a ready-to-run Codex prompt with the target, scope and expected output. A sound check waits instead: open the report with "sound not checked" and retry later.

## Routing review

When a model in the role table gets a new version (also run `retro`'s new-model update), when I ask, or after two normal coding weeks if implementation is consuming too much Claude capacity, Astra is taking too many routine reviews, review is regularly blocked, or `same-model` reviews are common, the Lead loads `retro` and follows its routing review. A review only reports; changes need my yes.

## Until Mini day (8 GB Air)

A Lead runs one worker at a time, and a hard review runs its Standards and Spec reviewers one after the other. iOS simulators and other heavy local work, running tickets at once here and side-by-side reviewers wait for the Mac Mini: answer a request for one with a one-line reminder and take the sequential path. Cloud threads can run side by side; only their reviews queue here. A closed lid pauses local threads and reviews: keep it open, on power and logged in, with the keep-awake settings on in both the Claude app and T3.

## Hosts

The Claude app is my main host, mostly through Claude Projects (one thread per ticket, in the cloud or on this Mac). T3 Code runs Gemini and GPT, and is the fallback at Claude's weekly limit.
