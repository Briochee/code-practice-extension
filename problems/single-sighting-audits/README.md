# Sighting Audit Corrections

**Difficulty** Hard

A field station records sightings in order. Each sighting has a tag ID and a signed score. Auditors request slices of the log. A second sighting of the same tag corrects the first, while three or more sightings in a slice disqualify that tag from that audit.

For each slice, return a tuple with the number of tags seen exactly once, the number seen exactly twice, and the total adjustment. Sum tag contributions using these rules.

| Sightings of a tag inside the slice | Contribution |
| --- | --- |
| Exactly one | Its score |
| Exactly two | Later score minus earlier score |
| Zero or at least three | Zero |

## Entry point

`solve(sightings: list[tuple[int, int]], audits: list[tuple[int, int]]) -> list[tuple[int, int, int]]`

Each sighting is `(tag_id, score)`. Each audit is `(left, right)` and inspects zero-based indices from `left` inclusive to `right` exclusive. Compute each audit independently using only the sightings inside its slice. Return results in input audit order, including repeated audits. Keep both input lists unchanged.

## Constraints

- Let `N = len(sightings)` and `Q = len(audits)`. Each is between 0 and 200,000.
- Tag IDs are integers from 0 to 10^9. Scores are integers from -10^9 to 10^9.
- Every audit satisfies `0 <= left <= right <= N`.
- Target `O((N + Q) log(N + 2))` time and `O(N + Q)` auxiliary space, excluding the returned list.

## Example 1

```python
sightings = [(4, 8), (9, -3), (4, 5), (4, -2), (9, 6)]
audits = [(0, 5), (1, 4), (0, 3), (0, 5)]
```

```python
[(0, 1, 9), (1, 1, -10), (1, 1, -6), (0, 1, 9)]
```

In the first audit, tag 4 appears three times, so only tag 9 contributes, with an adjustment of `6 - (-3) = 9`. In the second audit, tag 9 contributes `-3` and tag 4 contributes `-2 - 5 = -7`.

## Example 2

```python
sightings = []
audits = [(0, 0), (0, 0)]
```

```python
[(0, 0, 0), (0, 0, 0)]
```

## Run the checks

Implement `solve` in `starter/python/solution.py`. From this problem folder, run:

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

If the extension opens a separate editable copy, pass that file's path as `--solution`.
