**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

Scan from left to right to find left blockers, then scan in reverse to find right blockers. Sort the negated heights so taller banners rank first. Binary search returns the same rank for equal heights, and the qualifying heights for a banner of rank `r` occupy the inclusive prefix from 1 through `r`. Duplicate heights leave some rank positions unused.

Each node of a Fenwick tree covers a range of ranks. Store the latest banner in that range and the latest banner from a different crew than the first. These indices refer to the scan order. When inserting a banner, it becomes the first entry. If it shares the previous first entry's crew, keep the existing second entry. Otherwise, the previous first entry becomes the second.

```python
from bisect import bisect_left


def nearest_in_scan(
    banners: list[tuple[int, int]], ordered_heights: list[int]
) -> list[int]:
    count = len(ordered_heights)
    newest = [-1] * (count + 1)
    other_crew = [-1] * (count + 1)
    nearest = [-1] * len(banners)

    for index, (height, crew) in enumerate(banners):
        rank = bisect_left(ordered_heights, -height) + 1
        node = rank
        best = -1
        while node:
            candidate = newest[node]
            if candidate != -1 and banners[candidate][1] == crew:
                candidate = other_crew[node]
            best = max(best, candidate)
            node -= node & -node
        nearest[index] = best

        node = rank
        while node <= count:
            previous = newest[node]
            if previous != -1 and banners[previous][1] != crew:
                other_crew[node] = previous
            newest[node] = index
            node += node & -node

    return nearest


def solve(banners: list[tuple[int, int]]) -> list[tuple[int, int]]:
    ordered_heights = sorted(-height for height, _ in banners)
    left = nearest_in_scan(banners, ordered_heights)
    reversed_answers = nearest_in_scan(banners[::-1], ordered_heights)
    size = len(banners)
    return [
        (left_index, size - 1 - right_index if right_index != -1 else -1)
        for left_index, right_index in zip(left, reversed(reversed_answers))
    ]
```

## Correctness

Before processing a banner, each node describes the banners already scanned in that node's rank range. Insertion preserves this invariant because the incoming banner is newer than every stored banner. When its crew matches the former newest banner's crew, the newest banner from any other crew stays the same. When the crews differ, the former newest banner is the newest eligible second entry.

A prefix query partitions all ranks up to and including the current rank into Fenwick node ranges. In each range the newest banner qualifies if its crew differs from the query crew. If the crew matches, the second entry is the newest eligible banner by the invariant. Taking the largest scan index from those ranges returns the closest qualifying banner. Querying before insertion limits the result to banners already scanned. The reverse scan uses the same reasoning and converts scan indices back to original indices.

## Complexity and tradeoffs

With `n` banners, sorting takes `O(n log(n + 1))` time. Each banner uses a binary search, one tree query, and one tree update per scan, each in `O(log(n + 1))` time. The sorted heights, tree, directional answers, and reversed input copy use `O(n)` auxiliary space. Storage is independent of the numerical ranges of heights and crew IDs.

A segment tree over height ranks can store the same two candidates per node. It supports arbitrary rank intervals if the audit rules expand to require a height range, at the cost of a larger tree and more work per update. The Fenwick tree fits the one-sided height condition here.
