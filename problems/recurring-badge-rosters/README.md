# Recurring Badge Rosters

**Difficulty:** Hard  
**Topics:** Sets, hashing

A workshop records which badges are active. At each checkpoint, it wants to know when it most recently recorded exactly the same roster. Only checkpoints count as observations, even if the same roster occurred between them.

## Task

Implement `solve(events: list[tuple[str, int]]) -> list[int]`. The roster starts empty. Process the events in input order.

- `("add", badge)` makes a badge active. Adding an active badge has no effect.
- `("remove", badge)` makes a badge inactive. Removing an inactive badge has no effect.
- `("save", 0)` records a checkpoint. Append the **event index** of the latest earlier checkpoint with the same active badges, or `-1` if none exists. Record this checkpoint even when its result is `-1`.

Event indices are zero-based positions in `events`. Two rosters match when they contain exactly the same badge IDs, regardless of activation order. Return one integer per checkpoint in input order. Leave the input unchanged.

## Constraints

- `n = len(events)` is between 0 and 40,000.
- `u` is the number of distinct badge IDs in add and remove events. IDs are integers from 0 through 10⁹. The second field of a save event is always 0.
- Roster comparisons must be exact for every valid input.
- Aim for expected `O(n log(u + 2))` time and `O(n log(u + 2))` auxiliary space, excluding the returned list.

## Example 1

Input

```python
[
    ("add", 41), ("add", 7), ("save", 0),
    ("remove", 41), ("save", 0),
    ("remove", 7), ("add", 7), ("add", 41), ("save", 0),
    ("save", 0),
]
```

Output

```python
[-1, -1, 2, 8]
```

The checkpoint at index 8 matches index 2 even though the badges were added in a different order. The checkpoint at index 9 matches index 8, the more recent occurrence.

## Example 2

Input

```python
[("remove", 0), ("save", 0), ("add", 0), ("remove", 0), ("save", 0)]
```

Output

```python
[-1, 1]
```

Both checkpoints record an empty roster. The initial empty roster has no checkpoint index.

## Run the checks

Edit `starter/python/solution.py`. From the problem folder, run these commands.

```sh
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```
