> **Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Optimal solution

Every newly scheduled quiet deadline adds a fixed delay to the current timestamp. The same property holds for maximum-age deadlines. Each type can therefore use a FIFO queue ordered by its deadline, then by the input position that scheduled it.

A dictionary records each pending batch's opening position, latest touch position, and count. Queue entries carry the relevant input position. A canceled or written batch has no current entry in the dictionary. A reopened batch has a new opening position, and a refreshed batch has a new latest touch position. These comparisons let us discard stale queue entries lazily, including stale entries from other events at the same timestamp.

To advance beyond a timestamp, merge the two queue heads by due time, preferring maximum age at a tie. The first current deadline for a key closes the batch. Its other deadline then becomes stale. This gives exactly the required order because each queue preserves the input position used by its tie rule. Draining before each event handles events at the deadline, and the final drain writes all remaining batches.

```python
from collections import deque


def solve(
    events: list[list[int | str]], quiet_ms: int, max_age_ms: int
) -> list[list[int | str]]:
    active = {}
    age_deadlines = deque()
    quiet_deadlines = deque()
    writes = []

    def flush_through(limit):
        while age_deadlines or quiet_deadlines:
            by_age = age_deadlines and (
                not quiet_deadlines or age_deadlines[0][0] <= quiet_deadlines[0][0]
            )
            deadlines = age_deadlines if by_age else quiet_deadlines
            due, position, key = deadlines[0]
            if due > limit:
                break

            deadlines.popleft()
            batch = active.get(key)
            if batch is None:
                continue

            opening, latest, count = batch
            if position == (opening if by_age else latest):
                writes.append([due, key, count])
                del active[key]

    for position, (time, action, key) in enumerate(events):
        flush_through(time)
        if action == "cancel":
            active.pop(key, None)
            continue

        if key in active:
            opening, _, count = active[key]
        else:
            opening, count = position, 0
            age_deadlines.append((time + max_age_ms, position, key))
        active[key] = (opening, position, count + 1)
        quiet_deadlines.append((time + quiet_ms, position, key))

    flush_through(float("inf"))
    return writes
```

Each touch adds one quiet deadline and at most one maximum-age deadline. Each entry is removed at most once, and there is at most one stopping queue-head comparison per input event. The total time is O(n) under expected constant-time dictionary operations, with O(n) auxiliary space even if stale entries accumulate. The time bound is optimal in the worst case because the log itself can contain n writes.

Lazy invalidation keeps the updates simple, with a memory cost when rapid touches or cancels leave many stale entries queued before their deadlines.
