# Banner Sightline Audit

**Difficulty** Medium

A festival hangs banners along a single rail. Each banner has a height and a crew ID. For the audit of a particular banner, any banner hung by the same crew is treated as transparent. An audit flags the closest banner on each side that is at least as tall and belongs to a different crew.

## Entry point

```python
def solve(banners: list[tuple[int, int]]) -> list[tuple[int, int]]:
```

Each input tuple is `(height, crew_id)`. The list gives the physical order from left to right. Return one `(left, right)` tuple per banner in the same order. Use zero-based indices and use `-1` for a side with no qualifying banner.

For banner `i`, the left answer is the largest qualifying index below `i`, and the right answer is the smallest qualifying index above `i`. Equal heights qualify. Heights and crew IDs can repeat. Leave the input list unchanged.

## Constraints

- `n = len(banners)` is between 0 and 200,000 inclusive.
- Each height is an integer from 1 to 1,000,000,000.
- Each crew ID is an integer from 0 to 1,000,000,000.
- Target worst-case time is `O(n log(n + 1))` and target auxiliary space is `O(n)`, excluding the returned list.

## Example 1

Input

```python
banners = [(6, 0), (5, 1), (8, 1), (5, 2), (8, 0)]
```

Output

```python
[(-1, 2), (0, 3), (-1, 4), (2, 4), (2, -1)]
```

Banner 1 skips banner 2 because both belong to crew 1. Banner 3 qualifies on its right at equal height. Banner 2's right answer is banner 4, also at equal height.

## Example 2

Input

```python
banners = [(9, 4), (2, 4), (9, 4)]
```

Output

```python
[(-1, -1), (-1, -1), (-1, -1)]
```

All three banners belong to the same crew.

## Run the checks

Edit `starter/python/solution.py` and run these commands from this problem folder with Python 3.10 or later.

```powershell
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

Benchmark mode runs the checks before measuring runtime and peak Python allocations in separate passes. The measurements depend on your machine.
