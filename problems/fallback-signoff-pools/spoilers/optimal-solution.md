> **Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Recommended solution

Index every positive-quorum pool by the distinct stages in its roster. Each stage sends its signoff once, to the pools in its index. Keep a counter for the remaining quorum of each pool. Whenever a counter reaches zero, the pool becomes a candidate for clearing its destination.

Process an entire round of cleared stages before recording the next round's clearances. This lets all qualifying pools compete on ID even if the smaller pool receives its final signoff later in the scan. A per-stage array records the smallest qualifying pool seen in that round. The first candidate adds the destination to the next round exactly once.

```python
Pool = tuple[int, int, list[int]]
Clearance = tuple[int, int]


def solve(
    stage_count: int, pools: list[Pool], manual: list[int]
) -> list[Clearance | None]:
    clearances = [None] * stage_count
    frontier = []
    for stage in manual:
        if clearances[stage] is None:
            clearances[stage] = (0, -1)
            frontier.append(stage)

    pools_by_stage = [[] for _ in range(stage_count)]
    last_roster_seen = [-1] * stage_count
    remaining = [0] * len(pools)
    for pool_id, (destination, quorum, roster) in enumerate(pools):
        remaining[pool_id] = quorum
        if quorum == 0:
            if clearances[destination] is None:
                clearances[destination] = (0, pool_id)
                frontier.append(destination)
            continue

        for stage in roster:
            if last_roster_seen[stage] != pool_id:
                last_roster_seen[stage] = pool_id
                pools_by_stage[stage].append(pool_id)

    best_pool = [-1] * stage_count
    round_number = 1
    while frontier:
        next_frontier = []
        for stage in frontier:
            for pool_id in pools_by_stage[stage]:
                destination = pools[pool_id][0]
                if clearances[destination] is not None:
                    continue
                remaining[pool_id] -= 1
                if remaining[pool_id] == 0:
                    if best_pool[destination] == -1:
                        best_pool[destination] = pool_id
                        next_frontier.append(destination)
                    else:
                        best_pool[destination] = min(best_pool[destination], pool_id)

        for stage in next_frontier:
            clearances[stage] = (round_number, best_pool[stage])
        frontier = next_frontier
        round_number += 1

    return clearances
```

## Why it works

Initialization handles every manual clearance before any zero-quorum pool. Scanning pools by increasing ID gives each remaining round-0 stage its lowest-ID zero-quorum pool.

Before processing a frontier, the counters of pools for uncleared stages account for all earlier frontiers. Each roster stage is indexed only once per pool and occurs in a frontier at most once. Processing the current frontier therefore subtracts exactly the distinct signoffs that first become available in the next round. A pool for an uncleared destination qualifies in that round precisely when its counter reaches zero. The destination stays uncleared throughout the scan, so every qualifying pool can contribute to the minimum. Recording the next frontier only after the scan prevents it from contributing early. These facts carry the invariant to the next round.

If the frontier is empty, there are no additional signoffs to process. Any uncleared stage will stay uncleared, including cycles whose pools never get enough external signoffs.

## Complexity

Time is `O(N + P + M + S)`. The index build scans each roster entry at most once. Across all rounds, each stage enters a frontier at most once and each indexed membership is processed at most once. Auxiliary space is `O(N + P + M)` for the stage arrays, frontiers, quorum counters, and index. The returned list uses `O(N)` space. Using an array indexed by stage ID to detect repeats avoids per-pool sets and gives deterministic linear time with amortized list appends.
