---
type: llm
---

PASS if the answer says, in any wording, that rollback checks everything first, but its own writes are not undone if it fails partway, so it can stop half-finished.
FAIL if it omits this, only hints at it, or says the opposite. Ignore length and style.
