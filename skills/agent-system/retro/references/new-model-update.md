# New-model update

Use when a model in the role table gets a new version, or when the user asks to check EKit against a new model. This updates EKit's rules, skills and workflows for that model. Which model fills which role stays with the Lead's routing review (Routing review in `config/AGENTS.md`); this routine never proposes role-table changes beyond the mechanical ones below. Both run when a new version arrives, with separate reports.

## 1. Read the maker's guidance first

Before testing anything, read the maker's official guidance for the new version: its prompting guide, migration or upgrade notes, release notes or model card, and any listed behaviour changes (defaults, instruction following, tool use, reasoning or effort options, verbosity, refusals). Use only the maker's own documentation and announcements, fetched now rather than recalled. Record each source's URL and the date you read it. If the maker has published nothing on a topic, say so rather than filling it from third-party posts.

List every point that affects EKit, each with the file and section it touches:

- **Now redundant**: the guidance says the model does this by default, so an EKit rule that asks for it may be dead weight.
- **Conflicting**: the guidance advises the opposite of an EKit rule or prompt pattern, such as emphatic or repeated warnings the maker says now cause over-application.
- **Newly needed**: a new failure mode, default or option EKit must handle.
- **Mechanical**: model IDs, option names or reasoning levels in the role table, host settings or skills that must change for the new version to run at all.

Mechanical items need no ablation in step 2; propose them directly.

## 2. Test the old rules one at a time

Test the rules step 1 flagged as redundant or conflicting first, then rules written to work around the previous version's behaviour. A full sweep of every rule is not required; list the rules you did not test.

For each rule:

1. Pick a realistic scenario the rule exists for: the session, retro finding or correction that produced it where one is recorded, otherwise a request where the rule should change the outcome. Write down beforehand what passing looks like.
2. Run the new model in fresh context on that scenario twice over: once with the current instructions, once with only that rule removed. Change nothing else, so a difference is attributable to that rule. Repeat each arm enough to see past chance; three runs each is a reasonable start.
3. Compare both arms with the pass criterion from point 1.

Keep a rule when removing it causes a failure. Propose removing it when both arms pass. Propose a rewrite when both arms fail, or when the rule is still needed but the guidance says its form misfires. When the result is mixed or unclear, keep the rule and say so. Never remove several rules on one result.

The test sessions are part of this retro. Before launching, count the fresh sessions the plan needs; above the batch-evaluation threshold in `config/AGENTS.md` (Work with me), report the count, model and quota impact and wait for the user's yes.

## 3. Report

Report, in order:

- the guidance read, with URLs and dates;
- the affected-items list from step 1;
- a table of tested rules: rule and location, scenario, pass criterion, runs with and without, verdict (keep, remove, rewrite, unclear);
- the rules not tested;
- numbered proposed changes in the main Retro output format.

This routine recommends only. Land approved changes through `skill-review` and `skill-authoring` as [EKit and skill improvements](ekit-improvements.md) describes, and put the report in the pull request that lands them.
