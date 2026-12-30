# EKit

The vocabulary for managing Elias's owned skills and the upstream sources they draw from.

## Language

**EKit**:
Elias's canonical personal collection of agent skills, shared instructions, and supporting tools. It is the collection used in his daily setup, including its maintained public source.
_Avoid_: Public mirror, showcase, second maintained collection

**Disposition**:
The decision recorded in an assessment about what happens to one upstream entry: merge, own, candidate, defer, or reject.
_Avoid_: Adoption, status

**Adopted**:
A merge or own disposition that has landed in an owned bundle and is cited as a source in that bundle's `metadata.json`. A disposition without that citation is not adopted.
_Avoid_: Merged (when only decided), done

**Source method**:
A pinned snapshot of an upstream method kept in an owned skill's references, opened only when the task needs that specific method.
_Avoid_: Vendored skill, copy

**Options round**:
A grilling round that answers a generative or taste decision by showing three concrete options side by side, each diverging on a named axis, one of them a stretch option, with a recommendation; the user picks, combines, or rejects all, and the choice seeds the next, more concrete round.
_Avoid_: Variants round, menu, A/B

**Stretch option**:
The bolder of an options round's three options, one the user is unlikely to have considered, included to widen the range rather than to be chosen by default. Omitted, with the reason stated, when the decision is too narrow for one.
_Avoid_: Wildcard, crazy idea

**Exploration trail**:
The record of an options round sequence kept in the phase's durable document: for each round, the options and their axes, the choice, and why the others lost.
_Avoid_: History, log

**Design surface**:
Where a design option or prototype is rendered for review: an in-repo HTML file (the default), an inline render of that file, the design mirror, or a canvas on request.
_Avoid_: Tool, medium, artifact (when meaning the general idea)

**Design mirror**:
A project's private Claude artifact holding a clean history of approved designs: an index page by date, each entry a copy of the repo HTML at sign-off. The repo file stays the source.
_Avoid_: Gallery, archive, backup

**Public baseline**:
The reviewed version of Elias's personal skill collection selected as the starting point of its public history. It excludes the original private development history.
_Avoid_: Full-history publication, public export (when implying a second maintained collection)

**Private archive**:
The preserved original skill-repository history and associated records retained outside the public baseline. It remains private recovery and reference material.
_Avoid_: Public backup branch, discarded history

**Lead**:
The role that owns judgement-heavy and open-ended work: orchestrating ticket graphs, grilling, Wayfinder and long-horizon framing, specs, ideas, tickets, architecture and product design, research and diagnosis that ends in a decision, complex implementation, long interactive sessions and escalations. The role table names the model that fills it.
_Avoid_: Main model, orchestrator model, Opus (when meaning the role)

**Engineer**:
The default implementing role for approved, bounded tickets: scoped feature slices, routine backend work, frontend and UI implementation, bounded refactors and tests. It escalates to the Lead rather than settling an open decision. The role table names the model that fills it.
_Avoid_: Senior Engineer, Workhorse (retired role names), Opus or Neon (when meaning the role)

**Helper**:
The role for settled, bounded work: syncs, lookups, mechanical edits and small builds with an agreed spec, as a Claude Project thread or a native subagent. It hands stalled work to the Engineer, and never decides or reviews. The role table names the model that fills it.
_Avoid_: Sonnet (when meaning the role), worker

**Reviewer**:
The role that reviews every implemented slice, including hard reviews, in a fresh context and preferably from a model that did not contribute to it. It never implements or designs. The role table names the model that fills it.
_Avoid_: Neon, Astra or Opus (when meaning the role), Codex reviewer

**Principal**:
The role the Lead brings in for a decision or diagnosis it cannot settle alone: a failure the Lead reproduces but cannot isolate, or conflicting evidence blocking a consequential decision. It returns the decision, evidence and a verification plan, and never takes over implementation, review or orchestration. The role table names the model that fills it.
_Avoid_: Opus or Fable (when meaning the role), advisor

**Coordinator**:
The main chat of a Claude Project. It starts a thread per ticket, says whether it runs in the cloud or on Elias's Mac, tracks the threads and reports. It never plans a feature, implements or reviews.
_Avoid_: Hub, Lead (when meaning the project's main chat)

**Cloud thread**, **local thread**:
A Claude Project thread that runs on Anthropic's machines, or on Elias's Mac. A T3 thread is neither.
_Avoid_: Remote thread, session

**Worker**:
An Engineer or Reviewer a Lead delegates to: a fresh-context child that returns its questions to the Lead rather than asking Elias.
_Avoid_: Sub-agent (when meaning the role), child thread

**Role table**:
The single mapping from each role to the provider, model and reasoning level that fill it, plus the fallback when that provider is unavailable. Skills name roles, never models.
_Avoid_: Model routing (when meaning the mapping), model config

**Escalation**:
An Engineer handing a ticket back to the Lead because it reached a decision the approved brief does not settle, or failed review twice on the same issue, with its branch and evidence preserved.
_Avoid_: Fallback (that is the provider-unavailable path), bail-out

**Routing outcome**:
The one-line record a run leaves of how its routing played out: which role and model implemented, which role reviewed, how many review findings were raised and accepted, any rework, or the cause of an escalation. The run writes it; Elias never does.
_Avoid_: Metric, score, evaluation

**Routing review**:
The Lead's reading of all routing outcomes since the last review, done when a model in the role table gets a new version or when Elias asks. It ends in proposed role-table changes that Elias accepts or rejects.
_Avoid_: Evaluation programme, trial, benchmark

**Skill recommendation**:
Advice on which skill should own a request: one owner, the supporting skills it brings in, why it fits, the phrase that invokes it, and where its authority stops. It never starts the owner without Elias's yes.
_Avoid_: Routing (that is the agent's own selection), suggestion list

**Workflow path**:
The usual route through a whole job, such as building a web product, with the points where it stops for Elias. `workflows` holds twelve.
_Avoid_: Pipeline, chain

**Skill catalogue**:
The generated summary of every active skill (purpose, invocation, role, workflow paths, added and reviewed dates) that ships with `workflows` so its advice matches the installed collection.
_Avoid_: Manifest (that is the human-readable activation record), index
