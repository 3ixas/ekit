> **Cloud thread rules.** This copy comes from the `ekit` plugin. When this session runs in a Claude cloud thread, these rules win over the text below:
>
> - **Names:** plugin skills are listed as `ekit:<name>`. When a step needs an owned skill you don't have, do that step from the instructions here and name the missing skill in your report. `ekit:implement` also handles one specified ticket; `implement-ticket` isn't installed.
> - **Roles:** the shared instructions and their Roles section aren't loaded here. Use the project instructions for roles and reviewers. If they name no reviewer, review in a fresh-context subagent and record it as `same-model` with the reason `cloud thread, no other reviewer configured`.
> - **T3 Code isn't this thread's host:** a connector may offer `t3_thread_launch` and similar tools, but they act on Elias's Mac. Use them only when Elias or the project instructions ask for it. Where the text says to relay, escalate or hand over to another thread, ask Elias in this thread instead.
> - **Endpoint:** stop at a pull request that is open and ready for Elias. Don't merge it, arm auto-merge or add it to a merge queue unless Elias asks for that in this project.
> - **Files:** only pushed commits and files delivered to the project last. Put evidence and handoffs in the pull request or your final message, not under `~/`.
