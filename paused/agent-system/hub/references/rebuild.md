# Rebuild

A Hub holds nothing that T3 and the repository cannot give back. After a start, a clear, or a replacement Hub taking over, rebuild from the group:

1. List this project's unsettled threads (`t3_thread_list`, following `nextCursor` until it is empty). It has no group filter, so keep the threads whose `group` is this Hub's group and whose title starts `<Project> · Lead · `.
2. For each, read its last message (`t3_thread_read`, newest first) and classify it:
   - Its last message is a decision request (first line `Decision request for the Hub`) with no later `Elias answered:` from a Hub: the ask is open.
   - Its last message is a finish report with no later `Reported to Elias.`: the report is unacknowledged.
   - Its status is failed, interrupted or cancelled, or its last message is a failure report: it failed or was stopped.
   - Otherwise it is running, or idle between turns.
3. **Replacement only.** For each Lead that is running, idle, or waiting on an open ask, find which Hub it reports to: the `Hub:` line of the latest answer, confirmation or Hub change in its thread, or, when it has none, the Hub id in its launch brief (read from the start, `afterPosition=-1`). If that is not this thread's id, send it the Hub change from [formats](formats.md) (`t3_thread_send`, mode `auto`), so its next decision request or report comes here. Leave failed or stopped Leads as they are, and do not send it to a Lead with an unacknowledged finish (step 5's confirmation carries the new `Hub:` line). After a same-thread clear every Lead already reports to this thread, so send nothing.
4. Raise every open ask again as a card, exactly as for a new decision request, including the moved-head check for a merge approval.
5. Report unacknowledged finishes to Elias and confirm them to their Leads.
6. Give Elias one short status: running Leads, Leads moved to this Hub, asks raised again, failed or stopped Leads.

Nothing else is restored, because nothing else is kept. Do not message a Lead just to announce a rebuild; the Hub change is the only rebuild message, and only on a replacement.
