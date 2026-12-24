# 07 Pause a membership

**Blocked by:** none
**Review:** hard

## What to build

A member can pause their membership for one, two or three whole months, starting from the next month. They pay £5 a month while paused instead of the full price, and they can't book swims in a paused month.

## Rules

- Members pause their own membership. Staff can pause anyone's.
- A member who owes money can't pause. The error is `owes_money`.
- A member who is already paused, or has a pause coming up, can't pause again. The error is `already_paused`.
- Any other number of months is refused with `bad_length`.
- The member gets an email that says which month they start paying in full again.

## Acceptance

- [ ] A paused member is charged £5 at month end, once.
- [ ] A paused member can't book a swim in a paused month, and can the month after.
- [ ] Each error above is returned for its case.
- [ ] The email names the right month.

## Out of scope

Ending a pause early. Pausing several members at once.
