# Circular Meter Audit

A meter stores readings in a ring. Each reading carries a signed correction and a bit mask. An audit accepts a window only when its correction total and XOR checksum match the audit targets.

## Task

For each reading, count the valid windows that start there. A window takes between `min_length` and `max_length` consecutive readings, inclusive. After the last reading, it continues at index 0. A window can use each reading at most once. Windows with different starting indices or lengths are distinct, even when they contain the same readings.

A window is valid when the sum of its corrections equals `target_delta` and the bitwise XOR of its masks equals `target_mask`.

## Python contract

```python
solve(
    readings: list[tuple[int, int]],
    min_length: int,
    max_length: int,
    target_delta: int,
    target_mask: int,
) -> list[int]
```

Each reading is a `(correction, mask)` tuple. Return a list of length `n` in input-index order. The value at index `i` is the number of valid lengths for a window starting at `i`. Leave `readings` unchanged.

## Constraints and performance target

- `n = len(readings)` and `1 <= n <= 200_000`.
- `1 <= min_length <= max_length <= n`.
- Corrections are between `-10**9` and `10**9`, inclusive.
- `-n * 10**9 <= target_delta <= n * 10**9`.
- Each mask and `target_mask` is a 16-bit unsigned integer.
- Target expected `O(n)` time and `O(w)` auxiliary space, where `w = max_length - min_length + 1`. Auxiliary space excludes the input and returned list. Aim to meet the space bound even when `max_length` is large and `w` is small.

## Examples

**Wraparound**

```python
solve([(3, 1), (-2, 2), (1, 3), (-1, 1)], 2, 4, 2, 0)
# [1, 0, 0, 1]
```

Starting at 0, the length-3 window has corrections that sum to 2 and masks whose XOR is 0. Starting at 3, the length-2 window wraps through index 0 and also matches.

**Repeated checksums and a full turn**

```python
solve([(0, 1), (0, 1), (0, 1), (0, 1)], 1, 4, 0, 0)
# [2, 2, 2, 2]
```

Lengths 2 and 4 match at every start.

**Single reading**

```python
solve([(2, 7)], 1, 1, 2, 6)
# [0]
```

The only possible window matches the correction target and fails the checksum target.

## Local check

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

The pack was verified against its reference implementation and a deliberately incorrect implementation. The benchmark was run at three sizes.
