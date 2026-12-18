**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

## Reference implementation

```python
from itertools import groupby
from operator import itemgetter


def solve(marks: list[tuple[int, str, int, int]], quorum: int) -> list[tuple[int, int]]:
    events = []
    for editor, kind, start, end in marks:
        is_approval = kind == "approve"
        events.append((start, editor, is_approval, 1))
        events.append((end, editor, is_approval, -1))
    events.sort(key=itemgetter(0))

    counts = {}
    votes = 0
    opened = None
    result = []
    for frame, changes in groupby(events, key=itemgetter(0)):
        for _, editor, is_approval, delta in changes:
            approvals, withdrawals = counts.get(editor, (0, 0))
            was_voting = approvals > 0 and withdrawals == 0
            if is_approval:
                approvals += delta
            else:
                withdrawals += delta
            is_voting = approvals > 0 and withdrawals == 0
            votes += is_voting - was_voting
            if approvals or withdrawals:
                counts[editor] = (approvals, withdrawals)
            else:
                counts.pop(editor, None)

        if votes >= quorum:
            if opened is None:
                opened = frame
        elif opened is not None:
            result.append((opened, frame))
            opened = None
    return result
```

## Correctness

Each interval contributes a start and an end event. After all events at a frame are applied, each editor's two counts equal the number of their marks of each kind covering that frame. Counts remain valid through the next event coordinate. For each update, the change in the editor's vote is the difference between their new and old vote indicators. These differences telescope, so the total after the whole group equals the number of distinct editors whose approval is active and unwithdrawn.

Between successive event coordinates the vote total is constant. The implementation opens a range when the total first reaches quorum and closes it at the first coordinate where the total drops below quorum. Evaluating the threshold after the entire frame group prevents intermediate changes at the same coordinate from splitting a range. The last endpoint leaves zero active marks, so every opened range closes. Scanning in coordinate order yields all maximal qualifying ranges in order.

## Complexity and tradeoffs

For `n` marks, sorting `2n` events takes `O(n log(n + 1))` time. The scan uses `O(n)` expected time for dictionary updates and `O(n)` auxiliary space for events and active editor counts. The returned list has at most `n` ranges. Coordinate gaps have no impact on storage or scan time.

A per-frame simulation is simpler and works well for short videos. Here even one mark can span a trillion frames. An alternative is to process each editor's timeline separately, produce that editor's effective approval ranges, then sweep their endpoints together. That also meets the time bound and can reduce the number of endpoints in the final sweep when many marks overlap. It requires two passes and an intermediate representation of the effective ranges.
