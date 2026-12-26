# Mosaic Palette Rewrites

Difficulty: Hard  
Language: Python 3.9+

A mosaic is laid out in a single row. During a palette review, an artist can replace an entire color with another color in one edit. After each edit, the editor needs to know how many tiles changed and how many seams still separate different colors.

Implement:

```python
def solve(tiles: list[int], edits: list[tuple[int, int]]) -> list[tuple[int, int]]:
```

An edit `(source, target)` replaces the current color of every tile colored `source` with `target`. If the source is absent or the two colors are equal, zero tiles change. A color that disappears can be used again in later edits. A seam is a pair of consecutive tiles with different colors. The ends of the row do not touch.

Return one tuple `(changed, seams)` per edit in input order. Count changed tiles during that edit and seams immediately afterward. Leave both input lists unchanged.

## Constraints

- `n = len(tiles)` and `q = len(edits)` each range from 0 to 200,000.
- All color IDs are integers in `[-10**9, 10**9]`.
- Aim for `O(n + q + n log(n + 1))` expected total time and `O(n + 1)` auxiliary space, excluding the returned list.

## Example 1

```python
tiles = [1, 2, 1, 3, 2, 2]
edits = [(1, 2), (2, 3), (2, 0), (3, 7), (7, 7)]
```

Output

```python
[(2, 2), (5, 0), (0, 0), (6, 0), (0, 0)]
```

The first edit produces `[2, 2, 2, 3, 2, 2]`. The second makes every tile color 3. The third has no tiles of its source color.

## Example 2

```python
tiles = []
edits = [(4, 9), (9, 9)]
```

Output

```python
[(0, 0), (0, 0)]
```

## Run the checker

Edit `starter/python/solution.py`. From the problem folder, run:

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

Benchmark mode also reports median elapsed time and peak Python allocations from separate passes.
