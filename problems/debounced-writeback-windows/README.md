# Debounced Writeback Windows

**Difficulty** Hard

A cache receives updates for many keys. It batches writes so bursts are cheap, but a continuously updated key still needs to reach storage within a fixed time.

## Task

Implement `solve(events, quiet_ms, max_age_ms)` and return a log of the batches written to storage.

Each input event is a list `[time, action, key]`. Process events in input order, including events with the same timestamp.

- A `"touch"` opens a batch for the key if none is pending. Its opening time and latest touch time are both the event time, and its count starts at 1.
- A `"touch"` on a pending batch increments its count and updates its latest touch time. The opening time stays fixed.
- A `"cancel"` drops the key's pending batch without writing it. A cancel with no pending batch has no effect.

A batch becomes due at the earlier of its latest touch time plus `quiet_ms` and its opening time plus `max_age_ms`. At an exact tie, treat it as due by maximum age. Before processing an event at time `t`, write every pending batch due at or before `t` using each batch's actual due time. After the input ends, write all remaining batches at their due times. A write closes its batch.

Return a list of lists in the form `[due_time, key, touch_count]`. Sort the writes by due time as part of the required output behavior. At the same due time, maximum-age writes precede quiet-time writes. Within the maximum-age group, use the input order of the opening touches. Within the quiet-time group, use the input order of the latest touches.

## Contract and constraints

- Python 3.10 or later. The entry point is `solve(events: list[list[int | str]], quiet_ms: int, max_age_ms: int) -> list[list[int | str]]`.
- `n = len(events)` is between 0 and 200,000. Timestamps are nondecreasing integers from 0 to 10¹².
- Both delays are integers between 1 and 10¹², with no required ordering between them.
- Keys are case-sensitive strings of 1 to 32 ASCII letters, digits, underscores or hyphens. Actions are exactly `"touch"` or `"cancel"`.
- Leave the input list and all its rows unchanged.
- Target **O(n)** expected time, assuming standard hash table operations, and **O(n)** auxiliary space excluding the returned log. Here `n` counts both event types, independent of the timestamp range.

## Example 1

Input

```python
events = [
    [0, "touch", "A"],
    [2, "touch", "A"],
    [2, "touch", "B"],
    [4, "touch", "A"],
    [5, "cancel", "A"],
    [5, "touch", "B"],
]
quiet_ms = 3
max_age_ms = 5
```

Output

```python
[[5, "A", 3], [5, "B", 1], [8, "B", 1]]
```

Both initial batches write at time 5 before the cancel. A reaches maximum age, so it writes before B, which reaches its quiet deadline. The touch for B at time 5 opens a fresh batch.

## Example 2

Input

```python
events = [
    [0, "cancel", "x"],
    [1, "touch", "x"],
    [1, "touch", "x"],
    [2, "cancel", "x"],
]
quiet_ms = 5
max_age_ms = 2
```

Output

```python
[]
```

The first cancel has no effect. The second cancel removes both touches before their batch is due.

## Local checks

Run `python check.py --solution "starter/python/solution.py"` after filling in the starter, or pass the path to your working copy. Add `--benchmark` to run performance measurements after the checks pass.
