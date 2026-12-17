# Lighting Panel Overrides

**Difficulty:** Hard

Each switch in a lighting panel has a preferred position. Setting it to the opposite position incurs a penalty. Technicians can update preferences and propose wiring rules that require two switches to match or differ. After every operation, report the smallest total penalty and how many switch configurations achieve it.

## Entry point

Implement `solve(preferences, operations)` in `starter/python/solution.py`.

- `preferences[i]` is a tuple `(position, penalty)` for switch `i`. Positions are `0` or `1`. A configuration pays the penalty exactly when its switch differs from the preferred position.
- `("wire", a, b, parity)` proposes a permanent rule. Parity `0` requires equal positions and parity `1` requires different positions. Accept the rule if any configuration still satisfies all accepted rules plus the proposal. Reject it otherwise and leave the rules unchanged. Redundant, duplicate, and self-pair proposals follow the same validity rule. Preferences and penalties have no bearing on acceptance.
- `("prefer", i, position, penalty)` replaces both fields for switch `i` and always succeeds.

Return a list with one tuple `(accepted, minimum_penalty, exponent)` per operation, in input order. The Boolean `accepted` describes that operation. Evaluate the minimum over all configurations that satisfy the rules after that operation, using the current preferences. Exactly `2 ** exponent` distinct configurations attain the minimum. Configurations are distinct if they differ at any switch. Report the exponent even after rejected proposals. Do not mutate either input.

## Constraints

- `n = len(preferences)` is between 1 and 200,000. Switch indices are zero-based.
- `q = len(operations)` is between 0 and 200,000.
- All penalties are integers between 0 and 1,000,000,000 inclusive.
- Target total time is `O((n + q) α(n))`, where `α` is the inverse Ackermann function. Target auxiliary space is `O(n)` excluding the returned list.

## Example 1

```python
preferences = [(0, 2), (0, 2), (1, 5)]
operations = [
    ("wire", 0, 1, 1),
    ("wire", 1, 2, 0),
    ("prefer", 0, 1, 8),
    ("wire", 0, 2, 0),
    ("prefer", 2, 0, 0),
]
# Returns
[(True, 2, 1), (True, 2, 0), (True, 5, 0), (False, 5, 0), (True, 0, 0)]
```

The first rule has two equally cheap ways to assign switches 0 and 1. With the second rule in place, switches 0 and 2 must differ, so the fourth operation is rejected. After the final update, the unique cheapest configuration is `(1, 0, 0)`.

## Example 2

```python
preferences = [(1, 0)]
operations = [
    ("wire", 0, 0, 1),
    ("wire", 0, 0, 0),
    ("prefer", 0, 0, 9),
]
# Returns
[(False, 0, 1), (True, 0, 1), (True, 0, 0)]
```

The switch cannot differ from itself. Both positions initially cost zero, and the last operation gives position 0 a strict advantage.

## Run the checker

From this problem's directory, edit `starter/python/solution.py` or pass the path to your own implementation.

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

Benchmark mode runs after correctness checks. It reports median runtime and median peak traced Python allocations from separate measurement passes. These measurements describe the included workloads on your machine.
