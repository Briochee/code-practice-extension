**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Alternating Proof Batches

Keep a state for each prefix and each station that would receive the next batch. The state is a pair containing the minimum number of batches and the number of plans attaining that minimum, modulo `1_000_000_007`. The empty prefix can only send its next batch to A.

If the next batch goes to a station with band `[low, high]` and ends at prefix sum `total`, the preceding prefix sum must be in `[total - high, total - low]`. Coordinate compression lets each station use a segment tree to aggregate prior states over that interval. When several prefixes have the same sum, merge their states at the same coordinate. A merge keeps the smaller batch count and adds the plan counts on a tie.

```python
from bisect import bisect_left, bisect_right
from itertools import accumulate


MOD = 1_000_000_007


def merge(left, right):
    if left[0] < right[0]:
        return left
    if right[0] < left[0]:
        return right
    return (left[0], (left[1] + right[1]) % MOD)


class RangeStates:
    def __init__(self, coordinate_count, missing):
        self.size = 1 << (coordinate_count - 1).bit_length()
        self.missing = missing
        self.nodes = [missing] * (2 * self.size)

    def add(self, index, state):
        index += self.size
        while index:
            combined = merge(self.nodes[index], state)
            if combined == self.nodes[index]:
                break
            self.nodes[index] = combined
            index //= 2

    def aggregate(self, start, end):
        start += self.size
        end += self.size
        result = self.missing
        while start < end:
            if start % 2:
                result = merge(result, self.nodes[start])
                start += 1
            if end % 2:
                end -= 1
                result = merge(result, self.nodes[end])
            start //= 2
            end //= 2
        return result


def solve(
    corrections: list[int],
    band_a: tuple[int, int],
    band_b: tuple[int, int],
) -> tuple[int, int]:
    if not corrections:
        return (0, 1)

    missing = (len(corrections) + 1, 0)
    totals = list(accumulate(corrections, initial=0))
    coordinates = sorted(set(totals))
    next_a = RangeStates(len(coordinates), missing)
    next_b = RangeStates(len(coordinates), missing)
    next_a.add(bisect_left(coordinates, 0), (0, 1))

    def extend(states, total, band):
        low, high = band
        start = bisect_left(coordinates, total - high)
        end = bisect_right(coordinates, total - low)
        batches, ways = states.aggregate(start, end)
        return missing if batches == missing[0] else (batches + 1, ways)

    total = 0
    for correction in corrections:
        total += correction
        after_a = extend(next_a, total, band_a)
        after_b = extend(next_b, total, band_b)
        position = bisect_left(coordinates, total)
        next_a.add(position, after_b)
        next_b.add(position, after_a)

    answer = merge(after_a, after_b)
    return (-1, 0) if answer == missing else answer
```

## Correctness

Before processing a new end position, each tree aggregates exactly the reachable states of earlier prefixes for its next station. Initially, the empty prefix contributes one state to A.

For a batch ending at the new position, its starting prefix and station determine whether its sum is in the allowed band. The interval query includes every valid starting prefix and only those prefixes. Extending a starting state costs one batch regardless of the plan used to reach it, so a longer plan to the same prefix and station cannot improve the result. A shared prefix-sum coordinate can also discard longer plans because each stored prefix at that coordinate has identical eligibility for future ends. On a tie, the sets of plans from different starts are disjoint because their last batch starts at different positions. Tied plans from a single start also remain distinct after appending the same batch.

Both queries run before either insertion. Every chosen batch is therefore nonempty, even when zero belongs to a band. An extension goes into the opposite station's tree, restoring the invariant for the next position. The final two states cover all plans and have disjoint sets of cuts because a plan's cuts fix its ending station. Merging them gives the requested minimum and count. A reachable state can have count zero modulo the modulus, so reachability uses the batch count sentinel.

## Complexity and tradeoffs

Sorting the distinct prefix sums takes `O(n log(n + 1))` time. Each position makes two interval queries and up to two tree updates, each logarithmic in the number of distinct sums. The prefix sums, coordinates, and trees take `O(n)` space.

A direct scan of earlier prefixes is simpler and takes `O(n^2)` time. Compression requires seeing the full input before processing the first batch end, which fits this function's contract.
