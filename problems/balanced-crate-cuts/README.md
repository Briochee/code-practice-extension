# Balanced Crate Cuts

**Difficulty** — Medium

A loading lane holds a row of crates. Each crate carries an integer product code. You will split the row once, between adjacent crates, to send a nonempty shipment to each of two depots.

A product code is **shared** at a cut if it occurs in both shipments. Each shared code must have counts that differ by at most one between the shipments. A code that goes entirely to one depot is allowed, regardless of its count. The cut must also share at least `min_shared` distinct codes.

## Entry point

```python
def solve(codes: list[int], min_shared: int) -> list[tuple[int, int]]:
```

Return one pair `(cut, shared_count)` for every qualifying cut, in increasing order of `cut`. The cut is the number of crates in the left shipment, so the shipments are `codes[:cut]` and `codes[cut:]`. Return an empty list when no cut qualifies. Leave `codes` unchanged.

## Constraints

- `n = len(codes)` is between 0 and 200,000.
- Every code is an integer between 0 and 1,000,000,000.
- `0 <= min_shared <= 200_000`. The quota can exceed the number of distinct codes.
- Target expected `O(n)` time and `O(k)` auxiliary space, where `k` is the number of distinct codes. The returned list is excluded from auxiliary space.

## Examples

Two neighboring cuts qualify because the single crate with code 30 can go entirely to either depot.

```python
codes = [10, 20, 10, 30, 10, 20, 10]
min_shared = 1

# Output
[(3, 2), (4, 2)]
```

With a zero quota, a cut can qualify even when the shipments share no codes.

```python
codes = [4, 4, 8]
min_shared = 0

# Output
[(1, 1), (2, 0)]
```

A single crate cannot form two nonempty shipments.

```python
codes = [7]
min_shared = 0

# Output
[]
```

## Run the checks

From this problem folder, pass the path to whichever solution file you are editing. For the bundled starter, use these commands.

```sh
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

The benchmark also runs the correctness checks, then reports median elapsed time and median peak Python allocations from separate runs on deterministic inputs.
