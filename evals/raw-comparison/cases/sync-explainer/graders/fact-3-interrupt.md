---
type: llm
---

PASS if the answer says, in any wording, that an interruption such as Ctrl-C, a kill or a power cut is NOT covered by that automatic restore (the handler catches only Exception, or the process never reaches it), so files can be left half-changed.
FAIL if it omits this, only hints at it, or says the opposite. Ignore length and style.
