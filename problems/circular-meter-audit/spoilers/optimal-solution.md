> **Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Recommended solution

View the ring as a repeating sequence. A prefix signature is the pair consisting of the sum and XOR of all readings before a position. Given the signature `(start_sum, start_mask)` at a start position, an end position matches exactly when its signature equals `(start_sum + target_delta, start_mask ^ target_mask)`. Subtraction isolates an interval sum and XOR cancels each bit contributed by the shared prefix.

At start `s`, the permissible end positions run from `s + min_length` to `s + max_length`, inclusive. Store the frequencies of their signatures. The number of valid lengths is a single frequency lookup. Track the prefix signatures at the start and at both ends of the permissible range. When the start advances, remove the old first end, advance all three signatures, and insert the new last end. Modular indexing supplies the repeated readings.

Initialization installs exactly the signatures for start 0. Each advance removes the only position leaving the range and inserts the only position entering it, so the invariant holds for every start. Frequencies preserve distinct lengths with identical signatures, and deleting zero-frequency keys prevents the map from growing with expired positions.

```python
from collections import Counter


def solve(
    readings: list[tuple[int, int]],
    min_length: int,
    max_length: int,
    target_delta: int,
    target_mask: int,
) -> list[int]:
    n = len(readings)
    first_sum = first_mask = 0
    for index in range(min_length):
        delta, mask = readings[index]
        first_sum += delta
        first_mask ^= mask

    last_sum, last_mask = first_sum, first_mask
    ends = Counter({(first_sum, first_mask): 1})
    for index in range(min_length, max_length):
        delta, mask = readings[index]
        last_sum += delta
        last_mask ^= mask
        ends[last_sum, last_mask] += 1

    counts = [0] * n
    start_sum = start_mask = 0
    for start, (delta, mask) in enumerate(readings):
        wanted = (start_sum + target_delta, start_mask ^ target_mask)
        counts[start] = ends.get(wanted, 0)
        if start == n - 1:
            break

        leaving = (first_sum, first_mask)
        ends[leaving] -= 1
        if ends[leaving] == 0:
            del ends[leaving]

        first_delta, first_bits = readings[(start + min_length) % n]
        first_sum += first_delta
        first_mask ^= first_bits

        last_delta, last_bits = readings[(start + max_length) % n]
        last_sum += last_delta
        last_mask ^= last_bits
        ends[last_sum, last_mask] += 1

        start_sum += delta
        start_mask ^= mask

    return counts
```

Let `n` be the number of readings and `w = max_length - min_length + 1`. Initialization scans at most `n` readings and the scan does a constant number of expected-time hash table operations per start, for `O(n)` expected time. Writing the `n` output counts already requires `Ω(n)` time. At most `w` end signatures fit in the map, giving `O(w)` auxiliary space. Tracking three running signatures avoids storing a prefix array and relies on random access to the input list.
