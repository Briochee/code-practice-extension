# Shared Tail Checkpoints

**Difficulty** Hard

A digitization lab assigns film reels to processing routes. Each route starts at a reel and follows the reel's successor link until it reaches the end. Routes may start at the same reel or merge into a shared tail. For each route, find the first reel on its path whose total route count meets that route's own quota.

## Entry point

Implement `solve(successors, routes)`.

- Reel IDs are the indices of `successors`. The value at reel `v` is the next reel ID or `-1` if the path ends there.
- Each entry `(start, quota)` in `routes` describes one route. A start of `-1` represents an empty route.
- A reel's route count is the number of route entries that visit it, regardless of those routes' quotas. Count each entry separately, even when two entries have the same start and quota. A route visits its start reel.
- Return one reel ID per route, in input order. Pick the first reel along that route's path whose count is at least its quota. Return `-1` if no reel qualifies or the route is empty.
- Leave both input lists unchanged.

## Constraints

- Let `N = len(successors)` and `R = len(routes)`. Each is between 0 and 200,000.
- Every successor and start is either `-1` or an integer from `0` through `N - 1`.
- The successor links are acyclic. Reels may be unreachable from all starts.
- Each quota is an integer from 1 through 200,000. It may exceed the total number of routes.

Target `O(N + R log(N + 2))` time and `O(N + R)` auxiliary space.

## Example 1

```python
successors = [3, 3, 4, 4, 5, -1]
routes = [(0, 2), (1, 4), (2, 1), (3, 3), (5, 5), (0, 6)]
solve(successors, routes)  # [0, 3, 2, 3, 5, 5]
```

Reel 0 has two routes that start there. Reel 3 has four routes, reel 4 has five, and reel 5 has six. The last route must go all the way to reel 5 to meet its quota.

## Example 2

```python
successors = [1, -1, -1]
routes = [(0, 2), (2, 1), (-1, 1), (2, 1)]
solve(successors, routes)  # [-1, 2, -1, 2]
```

Reel 1 is visited by only one route, even though there are four route entries. The identical entries starting at reel 2 each count as one route.

## Example 3

```python
successors = []
routes = [(-1, 1), (-1, 3)]
solve(successors, routes)  # [-1, -1]
```

## Run your checks

From this problem folder, point the checker at the file you are editing.

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

The optional benchmark also runs the correctness cases. It reports median elapsed time and peak Python allocations from separate passes over deterministic inputs.
