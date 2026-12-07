# Relay Visit Census

**Difficulty:** Medium

## Summary

Each relay in a message network has at most one outgoing link. Every message follows those links until it reaches a dead end or tries to revisit a relay. Produce a per-relay report from the network layout and the number of messages launched at each relay.

## Task

Relays are numbered from 0 to `n - 1`. Relay `i` launches `launch_counts[i]` messages. Each message follows this procedure independently.

1. Count a visit at its starting relay.
2. If the current relay has no outgoing link, count a stop at the current relay.
3. If the next relay has already been visited by this message, count a stop at that next relay. The attempted return does not count as another visit.
4. Otherwise, move to the next relay, count a visit, and repeat from step 2.

A message that stops takes no further steps. A self-link counts as one visit followed by a stop at the same relay.

## Python entry point

```python
def solve(next_relay: list[int], launch_counts: list[int]) -> list[tuple[int, int]]:
```

- `next_relay[i]` is the destination of relay `i`'s outgoing link, or `-1` if it has no link.
- Return a list in relay index order. Entry `i` is the tuple `(visits, stops)` for relay `i`. Include relays with zero visits and stops.
- Leave both input lists unchanged.

## Constraints and target

- `n` is the number of relays and the length of both input lists. `0 <= n <= 200_000`.
- Each destination is `-1` or a valid relay index. Self-links and disconnected components are allowed.
- `0 <= launch_counts[i] <= 1_000_000_000`.
- Target `O(n)` time and `O(n)` auxiliary space, excluding the input and returned list. The time bound is independent of the total number of messages launched.

## Example 1

```python
next_relay = [1, 2, 1, 2, -1, 4]
launch_counts = [3, 2, 0, 4, 5, 1]

# Output
[(3, 0), (9, 5), (9, 4), (4, 0), (6, 6), (1, 0)]
```

The messages from relays 0 and 1 first enter the loop at relay 1, so five messages stop there. The four messages from relay 3 first enter the loop at relay 2 and stop there. All nine visit both loop relays.

## Example 2

```python
next_relay = [-1, 1, 1, 0]
launch_counts = [0, 0, 7, 2]

# Output
[(2, 2), (7, 7), (7, 0), (2, 0)]
```

Seven messages reach the self-linked relay 1. Each counts one visit there and stops when it would traverse the self-link. The two messages from relay 3 stop at relay 0, which has no outgoing link.

## Run the checks

```sh
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```
