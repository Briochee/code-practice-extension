**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

## Reference implementation

```python
def solve(
    cue_costs: list[list[int | None]],
    handoff_fees: list[list[int]],
) -> tuple[int, list[int]] | None:
    n = len(cue_costs)
    if n == 0:
        return (0, [])

    desks = range(len(handoff_fees))
    infinity = float("inf")
    # Suffix costs including cue i, given its desk and how control arrived.
    free = [[infinity for _ in desks] for _ in range(n)]
    after_handoff = [[infinity for _ in desks] for _ in range(n)]

    for i in range(n - 1, -1, -1):
        for desk, cost in enumerate(cue_costs[i]):
            if cost is None:
                continue
            if i == n - 1:
                free[i][desk] = after_handoff[i][desk] = cost
                continue

            stay = free[i + 1][desk]
            after_handoff[i][desk] = cost + stay
            best = stay
            for next_desk in desks:
                if next_desk != desk:
                    move = handoff_fees[desk][next_desk] + after_handoff[i + 1][next_desk]
                    best = min(best, move)
            free[i][desk] = cost + best

    total = min(free[0])
    if total == infinity:
        return None

    result = []
    remaining = total
    previous = None
    previous_was_handoff = False
    for i, row in enumerate(cue_costs):
        for desk in desks:
            moved = previous is not None and previous != desk
            if moved and previous_was_handoff:
                continue
            fee = handoff_fees[previous][desk] if moved else 0
            suffix = after_handoff[i][desk] if moved else free[i][desk]
            if fee + suffix == remaining:
                result.append(desk)
                remaining -= fee + row[desk]
                previous = desk
                previous_was_handoff = moved
                break

    return (total, result)
```

## Correctness

Each suffix state fixes the desk at its first cue and records whether a handoff brought control there. An unavailable desk gives an infeasible state. At the final cue, each available desk costs exactly its cue cost. At any earlier cue, staying puts the next cue in the free state at the same desk. Switching is allowed from a free state and puts the next cue in its after-handoff state while adding the directional fee. These options exhaust the legal next steps. Induction from the last cue gives the minimum suffix cost for every state.

At cue 0, any available desk can be chosen without a fee. The smallest free-state cost therefore gives the global minimum. During reconstruction, a desk can extend the chosen prefix to an optimal solution exactly when its fee and suffix cost match the remaining budget. Trying desks in ascending ID order gives the smallest possible ID at each position among the optimal completions of that prefix. This yields the lexicographically smallest optimal schedule.

## Complexity and tradeoffs

There are two tables of `n * d` entries. An entry examines at most `d` next desks, and reconstruction examines at most `d` desks per cue. Time is `O(n * d²)` and auxiliary space is `O(n * d)` for nonempty inputs. Keeping the suffix tables allows reconstruction in a single forward pass. If only the minimum cost were requested, rolling rows would reduce auxiliary space to `O(d)`.
