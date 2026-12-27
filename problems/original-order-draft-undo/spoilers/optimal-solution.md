**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

Keep two stacks of original edit indices per editor. Keep a max-priority queue of indices per field and lazily discard inactive entries. Python's heap stores negated indices to give the largest original index priority.

```python
from collections import defaultdict
from heapq import heappop, heappush


def solve(events: list[tuple[str, ...]]) -> list[tuple[str, str] | None]:
    applied = defaultdict(list)
    undone = defaultdict(list)
    field_heaps = defaultdict(list)
    active = bytearray(len(events))
    result = []

    for index, event in enumerate(events):
        operation, name = event[:2]
        if operation in ("write", "clear"):
            applied[name].append(index)
            undone[name].clear()
            active[index] = 1
            heappush(field_heaps[event[2]], -index)
        elif operation == "undo":
            if applied[name]:
                edit = applied[name].pop()
                undone[name].append(edit)
                active[edit] = 0
        elif operation == "redo":
            if undone[name]:
                edit = undone[name].pop()
                applied[name].append(edit)
                active[edit] = 1
                heappush(field_heaps[events[edit][2]], -edit)
        else:
            heap = field_heaps.get(name)
            if heap is not None:
                while heap and not active[-heap[0]]:
                    heappop(heap)
            visible = events[-heap[0]] if heap else None
            if visible and visible[0] == "write":
                result.append((visible[1], visible[3]))
            else:
                result.append(None)

    return result
```

## Correctness

An editor's applied stack contains their active edits in increasing original order. Undo removes its newest edit and places it atop the undone stack. Among the undone edits, that edit is the first one that must be restored. Repeated undos move successively older edits to the undone stack, so redo restores them in increasing original order and can append to the applied stack. A fresh write or clear appends the newest index and empties the undone stack. Discarded edits were already inactive and cannot become active again.

Every active edit has a heap entry for its field. A new edit inserts its own entry. A redo inserts an entry even if reads removed all older copies of that index. A read pops only entries whose edit is inactive. Once the heap is empty there is no active edit, and once the top is active the priority order ensures that its index is the largest active one. Multiple copies of an index represent the same edit and share its activity flag, so they have the same effect on reads. Returning the top edit's value or absence implements the required read rule. Reads append in event order.

## Complexity and tradeoffs

At most one entry is pushed per event. Each pushed entry can be popped once, even when it shares an index with another entry. Clearing redo stacks is linear in the number of discarded entries, and each discarded entry came from an earlier undo. Thus the total time is `O(n log(n + 1))` with expected constant-time dictionary operations. The stacks, heaps, activity flags, and dictionary entries use `O(n)` auxiliary space. The algorithm reads edit data from the original event list and leaves it unchanged.

Lazy deletion keeps edits and undos simple, but a single read may clean up many stale entries. An indexed heap per field could delete a specific entry at undo time and give a steadier per-read cost, at the expense of maintaining positions during each heap adjustment.
