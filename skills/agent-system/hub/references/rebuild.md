# Rebuild

A Hub holds nothing that T3 and the repository cannot give back. After a start, a clear, or a replacement Hub taking over, rebuild from the group:

1. List this project's unsettled threads (`t3_thread_list`, following `nextCursor` until it is empty). It has no group filter, so keep the threads whose `group` is this Hub's group and whose title starts `<Project> · Lead · `.
2. For each, read its last message (`t3_thread_read`, newest first).
   - It is a decision request (first line `Decision request for the Hub`) with no later `Elias answered:` from a Hub: the ask is open.
   - It is a finish report with no later `Reported to Elias.`: the report is unacknowledged.
   - Its status is failed, interrupted or cancelled, or its last message is a failure report: it failed or was stopped.
   - Otherwise it is running, or idle between turns.
3. Raise every open ask again as a card, exactly as for a new decision request, including the moved-head check for a merge approval.
4. Report unacknowledged finishes to Elias and confirm them to their Leads.
5. Give Elias one short status: running Leads, asks raised again, failed or stopped Leads.

Nothing else is restored, because nothing else is kept. Do not message running Leads just to announce the rebuild. A replacement Hub becomes a Lead's Hub the first time it relays an answer or confirmation to it.
