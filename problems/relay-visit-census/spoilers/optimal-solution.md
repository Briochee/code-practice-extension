> **Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

```python
from collections import deque


def solve(next_relay: list[int], launch_counts: list[int]) -> list[tuple[int, int]]:
    n = len(next_relay)
    incoming = [0] * n
    for destination in next_relay:
        if destination != -1:
            incoming[destination] += 1

    arrivals = launch_counts.copy()
    report = [(0, 0)] * n
    ready = deque(relay for relay in range(n) if incoming[relay] == 0)

    while ready:
        relay = ready.popleft()
        destination = next_relay[relay]
        visits = arrivals[relay]
        if destination == -1:
            report[relay] = (visits, visits)
            continue

        report[relay] = (visits, 0)
        arrivals[destination] += visits
        incoming[destination] -= 1
        if incoming[destination] == 0:
            ready.append(destination)

    for start in range(n):
        if incoming[start] == 0:
            continue

        cycle = []
        relay = start
        while incoming[relay] != 0:
            cycle.append(relay)
            incoming[relay] = 0
            relay = next_relay[relay]

        visits = sum(arrivals[relay] for relay in cycle)
        for relay in cycle:
            report[relay] = (visits, arrivals[relay])

    return report
```

## Why it works

Process relays with no remaining incoming links first. When a relay is removed, all of its predecessors have already been removed and have forwarded their message counts. A relay on a directed cycle cannot be removed in this phase because its predecessor on that cycle still contributes an incoming link. Therefore, every removed relay receives its own launches plus the messages passed forward by its predecessors. Those messages visit it once. They either all stop there if it is a dead end or all move on.

The remaining graph consists of disjoint directed cycles. Every remaining relay has at least one incoming link within that graph, and each has at most one outgoing link. Counting links shows that every remaining relay has exactly one of each. The accumulated count at each cycle relay comprises the messages launched there or first entering the cycle there. Every such message visits each relay on the cycle exactly once and stops at the relay where it first entered. The sum of the cycle's counts is therefore the visit total at every relay in the cycle, and each relay's own count gives its stop total.

## Complexity and tradeoffs

Counting links, removing acyclic relays, and processing cycles take `O(n)` time. The degree and arrival arrays, queue, and temporary cycle list use `O(n)` auxiliary space. The time bound is optimal because the output contains `n` entries. Saving a cycle's relay indices lets the solution assign its totals after summing the arrivals without rewalking the links. The iterative approach handles long chains without relying on Python's recursion limit.
