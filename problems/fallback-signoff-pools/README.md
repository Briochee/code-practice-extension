# Fallback Signoff Pools

**Difficulty:** Medium

A release is split into stages. Each stage can be cleared manually or through any one of its fallback signoff pools. Each pool has a roster of upstream stages and its own quorum. Stages cleared in one round can contribute to pools starting in the next round.

## Task

Implement `solve(stage_count, pools, manual)`. Stages are numbered from `0` through `stage_count - 1`. Each entry in `pools` is a tuple `(destination, quorum, roster)`. A pool's ID is its zero-based index in that list. `manual` lists the stages cleared manually before round 0.

- In round 0, clear every stage listed in `manual` and every stage with a zero-quorum pool. If both rules apply to one stage, record the manual clearance.
- In each later round, an uncleared stage clears if any one of its pools has at least `quorum` **distinct** roster stages that cleared in earlier rounds. A stage stays cleared. Its signoff counts separately in every pool that lists it.
- If multiple pools for a stage qualify in its clearance round, record the smallest of those pool IDs. The order in which stages clear within a round has no effect.
- Stop when a round produces no new clearances. A stage can appear in its own roster, rosters can repeat IDs, and dependencies can form cycles. An empty roster with a positive quorum can never qualify.

Return a list indexed by stage ID. Each entry is `(round, pool_id)` for a cleared stage or `None` for a stage that never clears. Use `-1` as `pool_id` for manual clearance. Leave both input lists and all rosters unchanged.

## Constraints

- `N = stage_count`, `P = len(pools)`, `S = len(manual)`, and `M` is the total number of roster entries, including repeats.
- `0 <= N, P, S <= 200_000` and `0 <= M <= 600_000`.
- All destination, roster, and manual stage IDs are integers in `0..N-1`. Manual IDs may repeat.
- Quorums are integers in `0..N`. A quorum can exceed the number of distinct entries in its roster.
- Target `O(N + P + M + S)` time and `O(N + P + M)` auxiliary space.

## Example 1

```python
stage_count = 7
pools = [
    (2, 2, [0, 0, 1]),
    (3, 2, [2, 1]),
    (3, 1, [2]),
    (4, 1, [5]),
    (5, 1, [4]),
    (6, 2, [0, 0]),
]
manual = [0, 0, 1]
# Output
[(0, -1), (0, -1), (1, 0), (2, 1), None, None, None]
```

Stage 2 gets two distinct signoffs by round 1. Stage 3 can use either pool 1 or pool 2 in round 2, so it records pool 1. Stages 4 and 5 have no outside signoff to start their cycle. Stage 6 only has one distinct signoff available.

## Example 2

```python
stage_count = 4
pools = [
    (0, 0, []),
    (0, 0, [2]),
    (1, 0, []),
    (2, 1, [0]),
    (2, 1, [1]),
    (3, 1, [3]),
]
manual = [1]
# Output
[(0, 0), (0, -1), (1, 3), None]
```

Stage 0 starts with pool 0. Stage 1 starts with manual clearance. Their signoffs arrive together for stage 2, so pool 3 wins the tie. Stage 3 cannot clear by signing off on itself.

## Run the checks

From the problem folder, use the path to your editable solution in VS Code.

```text
python check.py --solution "<path to my solution.py>"
python check.py --solution "<path to my solution.py>" --benchmark
```
