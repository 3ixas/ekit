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
The role that owns judgement-heavy and open-ended work: orchestrating ticket graphs, grilling, specs, ideas, tickets, architecture and product design, research and diagnosis that ends in a decision, complex implementation, long interactive sessions and escalations. The role table names the model that fills it. A Lead thread under a Hub fills the Lead role for one ticket or effort.
_Avoid_: Main model, orchestrator model, Opus (when meaning the role)

**Engineer**:
The default implementing role for approved, bounded tickets: scoped feature slices, routine backend work, frontend and UI implementation, bounded refactors and tests. It escalates to the Lead rather than settling an open decision. The role table names the model that fills it.
_Avoid_: Senior Engineer, Workhorse (retired role names), Opus or Neon (when meaning the role)

**Reviewer**:
The role that reviews every implemented slice, including hard reviews, in a fresh context and preferably from a model that did not contribute to it. It never implements or designs. The role table names the model that fills it.
_Avoid_: Neon, Astra or Opus (when meaning the role), Codex reviewer

**Principal**:
The role the Lead brings in for a decision or diagnosis it cannot settle alone: Wayfinder-scale framing, a failure the Lead reproduces but cannot isolate, or conflicting evidence blocking a consequential decision. It returns the decision, evidence and a verification plan, and never takes over implementation, review or orchestration. The role table names the model that fills it.
_Avoid_: Fable (when meaning the role), advisor

**Hub**:
The one pinned thread Elias talks to for a project, titled `<Project> · Hub`. It launches Leads, puts their decision requests to him and relays his answers verbatim; it never implements, reviews, merges or answers for him. It is a seat of the Lead role, not a separate role.
_Avoid_: Decision Desk, Desk, main thread, coordinator thread

**Worker**:
An Engineer or Reviewer a Lead delegates to: a fresh-context child that returns its questions to the Lead rather than asking Elias or the Hub.
_Avoid_: Sub-agent (when meaning the role), child thread

**Decision request**:
The fixed-shape message a Lead sends its Hub so the Hub can ask Elias one structured question: the ask, the recommendation, what is waiting, a link, and the PR and head commit for a merge.
_Avoid_: Card (when meaning the Lead's message), ping, prose ask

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
The usual ordered sequence of skills for a recurring situation, such as grill-with-docs → to-spec → to-tickets → implement for nontrivial product work.
_Avoid_: Pipeline, chain

**Skill catalogue**:
The generated summary of every active skill (purpose, invocation, role, workflow paths, added and reviewed dates) that ships with which-skill so its advice matches the installed collection.
_Avoid_: Manifest (that is the human-readable activation record), index
