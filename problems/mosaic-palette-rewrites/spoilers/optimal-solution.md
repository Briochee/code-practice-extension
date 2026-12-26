**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Mosaic Palette Rewrites — reference solution

Give each occupied color an internal group ID and keep its tile positions together. An edit that renames a group to an unoccupied color just changes the name in the map. When both colors are present, move the smaller group into the larger one, then give the combined group the requested target name. Record the number of tiles in the source group before deciding which group to move.

```python
def solve(tiles: list[int], edits: list[tuple[int, int]]) -> list[tuple[int, int]]:
    group_for_color = {}
    positions = {}
    owner = []
    seams = 0

    for index, color in enumerate(tiles):
        if color not in group_for_color:
            group_for_color[color] = index
            positions[index] = []
        group = group_for_color[color]
        if owner and owner[-1] != group:
            seams += 1
        owner.append(group)
        positions[group].append(index)

    result = []
    for source, target in edits:
        if source == target or source not in group_for_color:
            result.append((0, seams))
            continue

        source_group = group_for_color.pop(source)
        changed = len(positions[source_group])
        if target not in group_for_color:
            group_for_color[target] = source_group
            result.append((changed, seams))
            continue

        target_group = group_for_color[target]
        small, large = source_group, target_group
        if len(positions[small]) > len(positions[large]):
            small, large = large, small

        moved = positions.pop(small)
        for index in moved:
            if index > 0 and owner[index - 1] == large:
                seams -= 1
            if index + 1 < len(owner) and owner[index + 1] == large:
                seams -= 1
        for index in moved:
            owner[index] = large

        positions[large].extend(moved)
        group_for_color[target] = large
        result.append((changed, seams))

    return result
```

## Correctness

At the start of each edit, every occupied color maps to exactly one group. Each group contains precisely the positions of its current color, and the owner array records those memberships. Initialization establishes this correspondence and counts every unequal adjacent pair once.

An absent source or self-edit preserves the groups. An edit into an absent target changes the name of the source group and preserves all neighbor equalities. When both colors occur, the edited groups unite and every other group stays the same. Exactly those seams with one endpoint in each of the two groups disappear. The first pass over the smaller group counts each of these seams through its unique endpoint in that group. It uses the old owners throughout the pass, so edges inside the smaller group are excluded. The second pass then updates memberships, and the mapping assigns the merged group to the target color. In both edit forms, the size of the original source group gives the changed count. Induction gives the correct pair after every edit.

## Complexity and tradeoffs

Initialization takes expected `O(n)` time and each edit has expected `O(1)` map overhead. Every time a tile moves, its group size at least doubles, so each tile is visited during at most `floor(log2(n))` merges. Python list extensions cost amortized time proportional to the number of appended positions. The expected total time is `O(n + q + n log(n + 1))` and auxiliary space is `O(n + 1)` excluding results. The bound uses expected dictionary operations and amortized list growth.

A direct row scan per edit is simpler and uses predictable per-edit work, but can take `O(nq)` total time. The grouped approach spends extra space on membership data and can still have a linear-time individual edit. Keeping group IDs independent of palette names lets a large source group retain its storage when the target group is small.
