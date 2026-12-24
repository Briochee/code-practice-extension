**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

Topologically order the graph. A reverse pass marks halls that can reach the destination. A forward pass starting at the origin then marks halls that lie on a complete route by following only transfers whose head can reach the destination. Assign ranks to those halls in topological order.

For a transfer with tail rank `a` and head rank `b`, where both endpoints have ranks, record two intervals.

- The transfer skips the halls at ranks in `[a + 1, b)`.
- The transfer crosses the gaps after ranks in `[a, b)`.

Difference arrays count both intervals in linear time. A hall is required if its skip count is zero. A transfer is required if the crossing count at the gap after its tail is one.

```python
from collections import deque


def solve(
    hall_count: int,
    transfers: list[tuple[int, int]],
    origin: int,
    destination: int,
) -> tuple[list[int], list[int]] | None:
    if origin == destination:
        return [origin], []

    outgoing = [[] for _ in range(hall_count)]
    indegree = [0] * hall_count
    for tail, head in transfers:
        outgoing[tail].append(head)
        indegree[head] += 1

    ready = deque(hall for hall, degree in enumerate(indegree) if degree == 0)
    order = []
    while ready:
        hall = ready.popleft()
        order.append(hall)
        for head in outgoing[hall]:
            indegree[head] -= 1
            if indegree[head] == 0:
                ready.append(head)

    reaches_destination = bytearray(hall_count)
    reaches_destination[destination] = 1
    for hall in reversed(order):
        if not reaches_destination[hall]:
            reaches_destination[hall] = any(reaches_destination[head] for head in outgoing[hall])
    if not reaches_destination[origin]:
        return None

    on_route = bytearray(hall_count)
    on_route[origin] = 1
    rank = [-1] * hall_count
    ranked_count = 0
    for hall in order:
        if on_route[hall]:
            rank[hall] = ranked_count
            ranked_count += 1
            for head in outgoing[hall]:
                if reaches_destination[head]:
                    on_route[head] = 1

    skip_counts = [0] * ranked_count
    gap_counts = [0] * ranked_count
    for tail, head in transfers:
        a, b = rank[tail], rank[head]
        if a >= 0 and b >= 0:
            skip_counts[a + 1] += 1
            skip_counts[b] -= 1
            gap_counts[a] += 1
            gap_counts[b] -= 1

    for i in range(1, ranked_count):
        skip_counts[i] += skip_counts[i - 1]
        gap_counts[i] += gap_counts[i - 1]

    required_halls = [hall for hall, r in enumerate(rank) if r >= 0 and skip_counts[r] == 0]
    required_ids = [
        transfer_id
        for transfer_id, (tail, head) in enumerate(transfers)
        if rank[tail] >= 0 and rank[head] >= 0 and gap_counts[rank[tail]] == 1
    ]
    return required_halls, required_ids
```

## Correctness

The reverse pass works because each head has already been processed by the time its tail is visited. In the forward pass, a marked hall is reachable from the origin and can reach the destination. Any hall on a complete route is marked by following that route in topological order. A transfer between two marked halls also lies on some complete route: concatenate a prefix to its tail, the transfer, and a suffix from its head. Topological ranks strictly increase along this walk, so it repeats no halls.

The origin has the smallest marked rank and the destination has the largest. If a complete route avoids an interior ranked hall, some consecutive pair in the route straddles that hall's rank. Conversely, any transfer straddling the rank is on a complete route, which skips the hall because ranks strictly increase. The endpoints cannot be skipped. The skip counts therefore identify exactly the required halls.

At every gap between marked halls, each complete route crosses once. If only one transfer crosses the gap after a given transfer's tail, every route must use that transfer. If another transfer crosses the same gap, it lies on some complete route, and that route cannot also use the given transfer. Each parallel transfer contributes its own crossing. Finally, enumerating hall numbers and transfer IDs gives the requested output order.

## Complexity and tradeoffs

The topological ordering, reachability passes, interval counts, and output each take `O(n + m)` time in total. The adjacency lists, ranks, and working arrays use `O(n + m)` auxiliary space.

Counting complete routes with exact integers is another way to judge whether an item appears on every route. In a DAG, the number of routes can grow exponentially, so those counts may require linearly many bits per hall. The interval counts here are bounded by the number of transfers. This approach uses the acyclic-input guarantee for the topological order and its strictly increasing ranks.
