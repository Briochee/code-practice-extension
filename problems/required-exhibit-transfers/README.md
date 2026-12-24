# Required Exhibit Transfers

**Difficulty** Hard

A museum offers several ways to move an exhibit from its current hall to its destination. Operations wants to know which halls and individual transfers every possible route must use. Two transfers can connect the same halls but use different equipment. Those transfers are distinct choices.

## Task

Implement `solve(hall_count, transfers, origin, destination)`.

- Halls are numbered from `0` through `hall_count - 1`.
- `transfers[i] = (a, b)` is a one-way transfer from hall `a` to hall `b`, with ID `i`. Multiple entries may have identical endpoints.
- A route starts at `origin`, follows directed transfers, and ends at `destination`. Halls visited by a route include both endpoints.
- Return `(required_halls, required_transfer_ids)` as a tuple of two lists, each sorted numerically in ascending order. An item is required if it occurs on every route.
- Return `None` if no route exists. If `origin == destination`, the zero-transfer route exists and the answer is `([origin], [])`.
- Do not mutate `transfers`.

## Constraints

Let `n = hall_count` and `m = len(transfers)`.

- `1 <= n <= 200_000` and `0 <= m <= 200_000`.
- All hall IDs are valid. The directed graph has no cycles.
- Hall numbers and transfer positions can be in any order.
- Target `O(n + m)` time and `O(n + m)` auxiliary space, excluding the returned lists.

## Example 1

```python
hall_count = 7
transfers = [(3, 5), (4, 2), (4, 2), (2, 0), (2, 1), (0, 3), (1, 3), (4, 6)]
origin = 4
destination = 5

# Output
([2, 3, 4, 5], [0])
```

Each route must visit hall 2, but either of the parallel transfers can get there. Hall 6 is reachable from the origin and has no onward route to the destination.

## Example 2

```python
hall_count = 3
transfers = [(2, 1), (0, 1)]
origin = 2
destination = 0

# Output
None
```

## Example 3

```python
hall_count = 2
transfers = [(0, 1)]
origin = 0
destination = 0

# Output
([0], [])
```

## Run the checker

Edit `starter/python/solution.py` and run these commands from the pack folder. Substitute the path to your editable copy if it lives elsewhere.

```sh
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

Benchmark mode runs the correctness checks first. It measures median elapsed time and peak traced Python allocations in separate passes. Measurements depend on your environment.
