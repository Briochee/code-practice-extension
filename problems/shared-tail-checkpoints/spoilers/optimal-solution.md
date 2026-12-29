**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Shared Tail Checkpoints reference solution

```python
from bisect import bisect_right
from collections import deque


def solve(successors: list[int], routes: list[tuple[int, int]]) -> list[int]:
    size = len(successors)
    predecessors = [[] for _ in successors]
    ends = []
    for reel, successor in enumerate(successors):
        if successor == -1:
            ends.append(reel)
        else:
            predecessors[successor].append(reel)

    queries = [[] for _ in successors]
    visits = [0] * size
    for index, (start, quota) in enumerate(routes):
        if start != -1:
            visits[start] += 1
            queries[start].append((index, quota))

    pending = [len(incoming) for incoming in predecessors]
    ready = deque(reel for reel, count in enumerate(pending) if count == 0)
    while ready:
        reel = ready.popleft()
        successor = successors[reel]
        if successor != -1:
            visits[successor] += visits[reel]
            pending[successor] -= 1
            if pending[successor] == 0:
                ready.append(successor)

    answers = [-1] * len(routes)
    path = []
    negative_counts = []
    for end in ends:
        stack = [(end, False)]
        while stack:
            reel, leaving = stack.pop()
            if leaving:
                path.pop()
                negative_counts.pop()
                continue

            path.append(reel)
            negative_counts.append(-visits[reel])
            for index, quota in queries[reel]:
                position = bisect_right(negative_counts, -quota) - 1
                if position >= 0:
                    answers[index] = path[position]

            stack.append((reel, True))
            stack.extend((incoming, False) for incoming in predecessors[reel])

    return answers
```

## Why it works

A route reaches a reel either by starting there or by visiting one of its immediate predecessors. A route can arrive through only one immediate predecessor because it follows a single successor path and cannot revisit a reel. The queue processes each reel after all of its predecessors, so the propagated sum counts every route exactly once at each reel it visits.

Every path ends at a reel with successor `-1`. Walking predecessor links from each end visits every reel exactly once because each reel has a unique successor path. On arrival at a reel, the traversal's current path lists exactly that successor path in reverse. Every route visiting one reel also visits its successor, so the counts along the reversed path are nonincreasing. Negating them gives a nondecreasing list suitable for binary search.

For each quota the qualifying reels form a prefix of the reversed path. The rightmost member of that prefix is the first reel visited in the route's own direction. The right bound from `bisect_right` includes reels with counts equal to the quota, and an empty prefix leaves the result at `-1`. Empty routes also retain `-1`.

## Complexity and tradeoffs

Building predecessor lists and propagating counts take `O(N + R)` time. The reverse traversal does `O(N)` work outside of the route searches, which each take `O(log(N + 2))` time. Auxiliary space is `O(N + R)` for predecessor lists, queued queries, counts, and traversal state. Iteration handles a 200,000-reel path without relying on Python's recursion limit.

Walking each route independently is simple and useful as a small-case oracle. On long shared tails its total work can reach `O(NR)`. Precomputing power-of-two jumps gives another way to search each path in logarithmic time and uses `O(N log(N + 2))` preprocessing space. The reference shares one active traversal path across all searches and keeps memory linear.
