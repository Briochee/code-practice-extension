# Calibration Strip Repairs

**Difficulty** Medium

A scanner recorded one integer reading at each position along a strip. To correct its calibration, choose one contiguous section and add the same signed adjustment to every reading in it. The adjustment must be either `+step` or `-step`.

Count the sections for which at least one adjustment makes the entire strip nondecreasing. Evaluate each section against the original readings. Count a section once even if both signs work. Exactly one adjustment is required even when the strip starts out nondecreasing.

## Entry point

```python
def solve(readings: list[int], step: int, low: int, high: int) -> int:
```

A section consists of all indices from its left endpoint through its right endpoint, inclusive. Its length must be between `low` and `high`, inclusive. Sections with different endpoints are distinct. A strip is nondecreasing when every reading is at most the next one. Return the count as an integer. Leave `readings` unchanged and use its given order.

## Constraints

- Let `n = len(readings)`. Then `1 <= n <= 200_000`.
- `1 <= low <= high <= n`
- `1 <= step <= 10**9`
- `-10**9 <= readings[i] <= 10**9`
- Target `O(n)` time and `O(1)` auxiliary space.

## Examples

```python
solve([1, 1, 1, 4], 2, 1, 2)
# 6
```

Six of the seven sections work. The only failure is the single reading at index 1. The single reading at index 3 works with both signs and counts once.

```python
solve([1, 5, 3, 7], 2, 1, 2)
# 4
```

The successful sections, given by inclusive endpoint pairs, are `(0, 1)`, `(1, 1)`, `(2, 2)`, and `(2, 3)`.

```python
solve([9], 4, 1, 1)
# 1
```

The entire strip is the only section. Either sign works.

## Run the checks

Edit `starter/python/solution.py`, then run these from the problem folder with Python 3.10 or newer. Benchmark mode runs the correctness checks first and reports observed runtime and peak Python allocations separately.

```sh
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```
