**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

## Reference implementation

```python
def solve(readings: list[int], step: int, low: int, high: int) -> int:
    n = len(readings)
    drop = -1
    for i in range(1, n):
        if readings[i - 1] > readings[i]:
            if drop != -1 or readings[i - 1] - readings[i] > step:
                return 0
            drop = i

    if drop != -1:
        count = 0
        for length in range(low, high + 1):
            end = drop + length - 1
            if end < n and (
                end == n - 1 or readings[end + 1] - readings[end] >= step
            ):
                count += 1

            start = drop - length
            if start >= 0 and (
                start == 0 or readings[start] - readings[start - 1] >= step
            ):
                count += 1
        return count

    count = 0
    starts_with_room = 0
    for end in range(low - 1, n):
        newest = end - low + 1
        expired = end - high
        if newest == 0 or readings[newest] - readings[newest - 1] >= step:
            starts_with_room += 1
        if expired >= 0 and (
            expired == 0 or readings[expired] - readings[expired - 1] >= step
        ):
            starts_with_room -= 1

        if end == n - 1 or readings[end + 1] - readings[end] >= step:
            count += min(end + 1, high) - low + 1
        else:
            count += starts_with_room
    return count
```

## Correctness

Shifting a section preserves adjacent differences inside and outside it. A positive shift increases the gap at its left boundary and decreases the gap at its right boundary. A negative shift does the reverse. A missing boundary imposes no condition.

At most one gap increases, so two or more drops make repair impossible. A drop larger than the step also makes repair impossible. With exactly one repairable drop, a positive shift must start just after it and a negative shift must end just before it. The drop is repaired in either case. Enumerating the allowed lengths checks each possible choice of the other boundary, where the original gap must be at least the step if that boundary exists. The positive and negative sections lie on opposite sides of the drop, so they are disjoint sets of choices.

For an already nondecreasing strip, a positive shift works exactly when the right boundary is missing or has enough room. A negative shift has the same condition at the left boundary. For each end, the permitted starts are the indices from `max(0, end - high + 1)` through `end - low + 1`. Each iteration adds the new upper endpoint and drops the index that leaves at the lower endpoint. The count maintained over this window is exactly the number of starts that permit a negative shift. If the end permits a positive shift, every start qualifies and is counted once. Otherwise only the starts that permit a negative shift qualify. Each section has exactly one end, so the sum is the answer.

## Complexity and tradeoffs

The initial scan visits at most `n - 1` gaps. The remaining loop scans at most `n` lengths or endpoints in constant time per iteration. Runtime is `O(n)` and auxiliary space is `O(1)`. A prefix count could replace the running window and answer arbitrary start-range counts, at the cost of `O(n)` auxiliary space. Here the endpoints advance in order, so one running count suffices.
