# Model check

Runs the [skill tasks](../raw-comparison/README.md) and the [idea-to-pull-request workflow](../workflow-comparison/README.md) with and without EKit, for one model. Use it when a new model comes out, or after changing a skill, to see what still earns its place.

The sessions run in parallel on GitHub, from Elias's private `ekit-plans` repository. Each part gets a fresh machine that never had EKit on it. `.github/workflows/model-check.yml` there starts a check when a request lands on `main`, and saves the results beside it.

## Run one

1. Count the long sessions: tasks × runs × 2, plus workflow versions × workflow runs × the fresh sessions in the project's `sessions.json`, if it has one. Ask Elias before going over 15, and put the number he approved in the request. A bigger check won't start.
2. Add `model-checks/<date>-<model>/request.json` to `ekit-plans`:

```json
{
  "name": "2027-02-01-claude-opus-6",
  "why": "New model",
  "model": "claude-opus-6",
  "ekit": "<full commit>",
  "claude_code": "2.1.357",
  "skills": ["*"],
  "runs": 3,
  "workflow_runs": 2,
  "workflow_project": "delete-account",
  "workflow_arms": ["full", "raw"],
  "approved_sessions": 100,
  "compare_with": "<name of the last check>"
}
```

3. Read `SUMMARY.md` when it finishes, then the runs behind any difference. If a part failed, re-run the failed jobs from the GitHub page: the summary says when it's incomplete. A session that runs out of replies or time, or never opens its pull request, counts as a failed result. Don't re-run it for a better one.

To compare a skill before and after a change, use `"workflow_arms": ["before", "full"]` and add `"ekit_before": "<full commit>"`.

Add `"plain": false` to skip the runs without EKit, when an earlier check with the same model already has them.

`skills` takes task names, or `"*"` for all of them except `polish-*`, `replay-*`, `ios-*` and `apple-*`, which need a person or a judge to score them. Keep `claude_code` and the judge the same in both checks when you compare models, or say that they changed.

## Read the result

- **Without EKit now beats or matches with EKit:** the skill's advice may be holding the model back. Rewrite it around the mistakes the runs still make, then test it again on a new task.
- **Both sides pass everything:** the task is too easy to say anything. Replace it with a harder one.
- **Workflows:** passing checks isn't the whole result. Read the chats for skipped steps and needless questions, and have Elias compare them without knowing which is which.

Elias decides whether a skill changes, pauses or goes.

## Credentials

The runs use `CLAUDE_CODE_OAUTH_TOKEN`, a repository secret in `ekit-plans` made with `claude setup-token`. It lasts a year. Commands the model runs can't see it, and saved results, including the repository history, are searched for it before they leave the machine.
