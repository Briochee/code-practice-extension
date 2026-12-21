**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Field Tape Splices

Store two unordered neighbor slots per take and record the front and back of each tape separately. A missing neighbor or endpoint is represented by `-1`. The ordered gap supplied in a splice identifies the two ends of the connection directly, even after a reversal.

```python
from typing import Literal

Edit = (
    tuple[Literal["reverse"], int]
    | tuple[Literal["splice"], int, int, int, int, int, int]
)


def solve(tapes: list[list[int]], edits: list[Edit]) -> list[list[int]]:
    count = sum(map(len, tapes))
    neighbor_one = [-1] * count
    neighbor_two = [-1] * count
    fronts = []
    backs = []
    for tape in tapes:
        fronts.append(tape[0] if tape else -1)
        backs.append(tape[-1] if tape else -1)
        previous = -1
        for take in tape:
            neighbor_one[take] = previous
            if previous != -1:
                neighbor_two[previous] = take
            previous = take

    def replace_neighbor(take: int, old: int, new: int) -> None:
        if take == -1:
            return
        if neighbor_one[take] == old:
            neighbor_one[take] = new
        else:
            neighbor_two[take] = new

    for edit in edits:
        if edit[0] == "reverse":
            tape = edit[1]
            fronts[tape], backs[tape] = backs[tape], fronts[tape]
            continue

        _, a, a_before, a_after, b, b_before, b_after = edit
        replace_neighbor(a_before, a_after, b_after)
        replace_neighbor(b_after, b_before, a_before)
        replace_neighbor(b_before, b_after, a_after)
        replace_neighbor(a_after, a_before, b_before)

        if a_before == -1:
            fronts[a] = b_after
        if b_before == -1:
            fronts[b] = a_after
        a_old_back, b_old_back = backs[a], backs[b]
        backs[a] = b_old_back if b_after != -1 else a_before
        backs[b] = a_old_back if a_after != -1 else b_before

    result = []
    for front in fronts:
        tape = []
        previous, take = -1, front
        while take != -1:
            tape.append(take)
            next_take = (
                neighbor_two[take]
                if neighbor_one[take] == previous
                else neighbor_one[take]
            )
            previous, take = take, next_take
        result.append(tape)
    return result
```

## Correctness

Initially each tape is a path with the stated endpoints, and each take's slots contain its path neighbors, padded with missing neighbors. A reversal preserves these undirected connections and exchanges the two endpoints, which gives the opposite traversal order.

In a splice the four segments are disjoint, because the cuts are on different tapes and a cut partitions its tape. Only the gap boundaries need new neighbors. The four replacements connect the end of each prefix to the start of the incoming suffix in both directions. A missing segment leaves the opposite segment's boundary exposed. For a singleton with two missing neighbors either slot can be filled, since their order carries no meaning. A nonempty prefix keeps its original front. When the prefix is empty, the incoming suffix starts at the new front. The new back is the old back of the incoming suffix's tape when that suffix exists, or the retained prefix's last take otherwise. These rules also produce two missing endpoints when both parts are empty. The path invariant therefore holds after every edit.

Starting at a final front, follow the neighbor other than the one just visited. Each step advances toward the back of that tape until the missing boundary is reached. This reconstructs the required lists in tape ID order.

## Complexity and tradeoffs

Initialization and reconstruction take `O(T + N)` time. Each edit takes constant worst-case time, for `O(T + N + M)` total time and `O(T + N)` auxiliary space. Worst-case time is optimal because constructing the returned tape lists costs `Omega(T + N)` and any edit may affect the result, so the edit stream must be read in the worst case.

The input supplies both sides of each cut in their current order. This representation uses that information to splice in constant time. It provides no efficient lookup by position within a tape. A list-based simulation is simpler for short tapes, but repeated splices of long suffixes can take linear time per edit.
