> **Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

Record each inversion as two boundary changes in a difference array. Keep the endpoints of each unresolved gesture so a rejection can record the same inversion again. Apply the combined parity to editable rows in a single final scan.

```python
from typing import Literal

Gesture = tuple[Literal["click", "shift"], str, int]
Reply = tuple[Literal["accept", "reject"], str]
Event = Gesture | Reply


def solve(
    editable: list[bool], checked: list[bool], events: list[Event]
) -> list[int]:
    changes = bytearray(len(editable) + 1)
    pending: dict[str, tuple[int, int]] = {}
    anchor: int | None = None

    def invert(first: int, last: int) -> None:
        changes[first] ^= 1
        changes[last + 1] ^= 1

    for event in events:
        kind, ticket = event[:2]
        if kind in ("accept", "reject"):
            interval = pending.pop(ticket, None)
            if kind == "reject" and interval is not None:
                invert(*interval)
            continue

        row = event[2]
        if not editable[row]:
            continue
        if kind == "click" or anchor is None:
            anchor = row

        first, last = min(anchor, row), max(anchor, row)
        pending[ticket] = (first, last)
        invert(first, last)

    result = []
    parity = 0
    for row, (can_edit, is_checked) in enumerate(zip(editable, checked)):
        parity ^= changes[row]
        if is_checked ^ (can_edit and bool(parity)):
            result.append(row)
    return result
```

Each pair of boundary changes contributes parity one at exactly the indices in the gesture's interval. Overlapping inversions combine by XOR, so recording the same interval again on rejection cancels only that gesture's contribution. The mask of locked rows is fixed throughout the log, so it can be applied during the final scan. The live anchor determines intervals as gestures arrive, independently of their eventual replies. Ignored gestures produce no interval and need no dictionary entry. Iterating the rows in index order gives the required output ordering.

Each event takes expected constant time with bounded-length ticket strings and dictionary operations. The final scan takes `O(n)` time, for `O(n + q)` expected time overall. The difference array uses `O(n)` space and there are at most `p` records in the dictionary, giving `O(n + p)` auxiliary space excluding the output. The time bound is worst-case optimal in the input dimensions. An arbitrary initial checkbox state can require inspecting all `n` rows. With a single editable row and a sequence of clicks followed by separate replies, any of a linear number of reply outcomes can change the final parity. Resolving the events in this packed representation therefore takes linear time in the worst case. This implementation computes only the final state. It would need a different representation to answer general queries about intermediate checkbox states.
