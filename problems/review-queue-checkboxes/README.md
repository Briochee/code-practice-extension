# Review Queue Checkboxes

**Difficulty:** Medium

A document review screen updates its checkboxes immediately while the server confirms or rejects each gesture. Replies can arrive out of order, and users can keep making selections while replies are pending.

## Task

Return the row indices that are checked after processing the event log. A gesture inverts one or more checkboxes. A later rejection undoes exactly the inversions from that gesture, even when other gestures changed some of the same rows in the meantime.

Rows are indexed from 0. `editable[i]` controls whether a gesture can change row `i`, and `checked[i]` supplies its initial checkbox state. Locked rows retain their initial state. The anchor starts unset.

| Event | Effect |
| --- | --- |
| `("click", ticket, row)` | If the row is editable, invert its checkbox and set the anchor to it. |
| `("shift", ticket, row)` | If the row is editable and an anchor exists, invert every editable checkbox from the anchor to the row, inclusive, in either direction. Keep the existing anchor. If the anchor is unset, invert only the target and set the anchor to it. |
| `("accept", ticket)` | Confirm the gesture. Its effect has already been applied. |
| `("reject", ticket)` | Invert the exact set of checkboxes affected by the original gesture again, using their current states. The anchor stays as it is. |

A click or shift on a locked target has no effect on the checkboxes or anchor, but its ticket can still receive a reply. Gestures with no reply by the end keep their effects. Replies never change the anchor.

## Python entry point

Implement `solve(editable, checked, events) -> list[int]` in `starter/python/solution.py`. Pass events as tuples with the shapes in the table. Return the checked row indices in ascending order, including checked locked rows. Preserve all three inputs. The checker uses Python 3.10 or newer.

## Constraints

- Let `n` be the number of rows and `q` the number of events. The two boolean lists have the same length, with `0 <= n, q <= 200_000`.
- Let `p` be the maximum number of tickets awaiting a reply at any point, including ignored gestures.
- Each gesture uses a unique ticket of 1 to 32 ASCII letters or digits and a valid row index. A reply always names an earlier gesture and is the only reply for that ticket.
- Target expected time is `O(n + q)`. Target auxiliary space is `O(n + p)`, excluding the input and returned list.

## Example 1

```python
editable = [True, False, True, True, True, False, True]
checked = [False, True, True, False, False, True, False]
events = [
    ("click", "a", 0),
    ("shift", "b", 4),
    ("click", "c", 6),
    ("reject", "a"),
    ("shift", "d", 3),
    ("accept", "d"),
    ("reject", "b"),
    ("accept", "c"),
]
# Output
[1, 2, 3, 4, 5]
```

The anchor is still 6 after rejecting ticket `a`, so ticket `d` affects rows 3, 4, and 6. Tickets `c` and `d` both invert row 6, leaving it unchecked.

## Example 2

```python
editable = [False, True, False, True]
checked = [True, False, False, True]
events = [
    ("click", "ignored", 0),
    ("shift", "first", 3),
    ("shift", "pending", 1),
    ("reject", "first"),
    ("accept", "ignored"),
]
# Output
[0, 1]
```

The click on locked row 0 leaves the anchor unset. The first shift therefore sets the anchor to row 3. Ticket `pending` still affects rows 1 and 3 when the log ends.
