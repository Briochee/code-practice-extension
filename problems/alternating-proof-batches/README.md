# Alternating Proof Batches

**Difficulty:** Hard

A print shop logs signed corrections in the order they arrive. It must send the entire log to two proofing stations in consecutive, nonempty batches. Station A gets the first batch, station B gets the second, and they keep alternating. Either station can get the last batch. Each station accepts a batch only when the sum of its corrections falls within that station's inclusive tolerance band.

Find the fewest batches that can cover the log and count the ways to achieve that minimum. Two plans differ if they cut between corrections at different positions, even if the corresponding batch totals are equal.

## Python contract

```python
def solve(
    corrections: list[int],
    band_a: tuple[int, int],
    band_b: tuple[int, int],
) -> tuple[int, int]:
```

Each band is a pair `(low, high)`. Preserve the order of corrections and leave the input list unchanged. Return `(minimum_batches, optimal_plan_count % 1_000_000_007)`. Return `(-1, 0)` if there is no valid plan. An empty log has one valid plan with zero batches, so return `(0, 1)`.

## Constraints

- Let `n = len(corrections)`, with `0 <= n <= 100_000`.
- Corrections and both endpoints of each band are integers between `-10**9` and `10**9`, inclusive. Each band has `low <= high`. The bands can overlap or be equal.
- Target `O(n log(n + 1))` time and `O(n)` auxiliary space for nonempty logs.

## Examples

### Two optimal plans

```python
solve([2, -1, 2, 0, 2], (1, 2), (3, 4))
# (2, 2)
```

Station A can take just `[2]` or take `[2, -1]`. In either case, station B can take the remaining corrections. A single batch would total 5, outside A's band.

### A batch cannot skip station A

```python
solve([3, 1], (1, 1), (3, 3))
# (-1, 0)
```

Neither nonempty prefix fits A's band, so the shop cannot begin processing the log.

### Empty log

```python
solve([], (0, 0), (-2, 2))
# (0, 1)
```

## Run the checks

Implement `solve` in the editable solution file. From the problem folder, pass its path to the checker. These commands use the starter's path as an example.

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

Benchmark mode runs the correctness checks first. It then measures elapsed time and peak Python allocations in separate passes. Benchmark figures describe the measured runs.
