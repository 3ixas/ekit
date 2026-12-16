# Hub message formats

Fixed text, so that a Hub, a cleared Hub and Elias can all recognize each message. The `Elias answered:` prefix is the one the relay prototype of 2026-12-14 proved end to end.

## Lead brief (Hub → new Lead)

Appended after Elias's brief and the evidence links:

```
Your Hub is <Hub thread id> (<Project> · Hub). You have a Hub, so follow the shared decision-request rule: do not ask Elias yourself. Send the Hub a decision request in the shape below and stop, restating it whole as your last message. Stay in this thread for the whole effort: do not relay the ticket to a launched thread or launch an escalation or quota thread; delegate implementation and review to workers and keep the PR yourself. Tell the Hub when your effort finishes or fails, not routine progress. Settle yourself after the Hub replies "Reported to Elias."
```

Follow it with the decision-request shape below. For a grilling or Wayfinder thread, replace the second and third sentences with: "Elias works in this thread directly, so ask him here."

The stay-in-thread sentence is the explicit "stay in this thread" the delivery skills' relay rules honour, so a Hub-launched Lead never relays its ticket away and drops out of the Hub's group and rebuild.

## Decision request (Lead → Hub)

```
Decision request for the Hub · <Project> · Lead · #<ticket>
Ask: <one decision>
Options: <recommended first>, <other>, …
Recommendation: <option and a one-line reason>
Waiting on it: <what is blocked>
Link: <PR, preview or thread>
Commit: <head SHA>            (merge approvals only)
From: <Lead thread id>
```

It must be decidable on a phone by itself. The Lead's last message while it waits restates the whole request, so a cleared Hub can recover it.

## Answer (Hub → Lead)

```
Elias answered: <his chosen option and any words he added, verbatim>
Commit: <SHA approved>        (merge approvals only)
Hub: <Hub thread id>
```

## Finish and failure reports (Lead → Hub)

```
Finished for the Hub · <Project> · Lead · #<ticket>
<outcome in a sentence or two>
<links: PR, merge commit, artifact>
<anything Elias must do, or "Nothing for Elias.">
```

`Failed for the Hub · …` has the same shape, with what failed, what was preserved and what the Lead needs.

## Confirmation (Hub → Lead)

```
Reported to Elias.
Hub: <Hub thread id>
```

## Hub change (replacement Hub → Lead)

Sent only by a replacement Hub during its rebuild, to a running, idle or waiting Lead that still reports to the old Hub:

```
Hub change: your Hub is now <Hub thread id> (<Project> · Hub). Send decision requests and reports here. If you are mid-task, note it and carry on. If you are waiting on a decision request, reply with that decision request alone, unchanged, as your whole reply. Otherwise reply only "Noted."
Hub: <Hub thread id>
```

## Card (Hub → Elias)

One structured question per decision:

- header: the project and ticket, short (for example `EKit #122`);
- question: the Lead's ask, prefixed `From <Project> · Lead · #<ticket>: `;
- options: the Lead's, recommended first, each with a one-line description;
- the Hub's challenge or different recommendation, if any, in the message just before the question, kept short.

## Which Hub a Lead reports to

A Lead's Hub is the thread named in its launch brief, updated to the `Hub:` line of any later answer, confirmation or Hub change. A replacement Hub takes over its Leads with the Hub change during its rebuild, with no handoff from the old Hub.
