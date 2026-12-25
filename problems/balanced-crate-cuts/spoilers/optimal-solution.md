**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Balanced Crate Cuts

## Reference implementation

```python
from collections import Counter


def solve(codes: list[int], min_shared: int) -> list[tuple[int, int]]:
    totals = Counter(codes)
    left_counts: dict[int, int] = {}
    shared_count = 0
    unbalanced_count = 0
    qualifying = []

    for cut, code in enumerate(codes, start=1):
        if cut == len(codes):
            break

        total = totals[code]
        before = left_counts.get(code, 0)
        after = before + 1
        left_counts[code] = after

        shared_before = 0 < before < total
        shared_after = 0 < after < total
        unbalanced_before = shared_before and abs(2 * before - total) > 1
        unbalanced_after = shared_after and abs(2 * after - total) > 1

        shared_count += int(shared_after) - int(shared_before)
        unbalanced_count += int(unbalanced_after) - int(unbalanced_before)

        if unbalanced_count == 0 and shared_count >= min_shared:
            qualifying.append((cut, shared_count))

    return qualifying
```

## Correctness

At cut zero, all crates are on the right and both counters are zero. Suppose the left counts and both counters are correct before advancing the cut. The move shifts one crate to the left, so only its product code can change either counter.

For that code, let `x` be its left count and `t` its total count. The right count is `t - x`, and the code is shared exactly when `0 < x < t`. Among shared codes, this code violates the balance rule exactly when `abs(2*x - t) > 1`. Removing each old contribution and adding the new one keeps both counters correct after the move. This covers a code becoming shared, becoming exclusive, or remaining shared while its balance changes.

A cut qualifies exactly when the number of unbalanced shared codes is zero and the number of shared codes meets the quota. The loop tests every legal cut once in order, so its output contains all and only the required pairs in the required order.

## Complexity and tradeoffs

Counting totals and sweeping the lane take expected `O(n)` time with Python dictionaries. Each map holds at most `k` codes, so auxiliary space is `O(k)` apart from the output. The running time is worst-case optimal in input length in the expected-time model because there are inputs with `n - 1` output pairs, such as distinct codes and a zero quota.

Recounting from both slices at each cut is a direct way to check small inputs, but requires quadratic time. A table indexed by product code could give direct access, but its size would depend on the largest code rather than the number of distinct codes. Dictionaries give a space bound that fits sparse product codes.
