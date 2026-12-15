**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

## Reference implementation

```python
def solve(events: list[tuple[str, int]]) -> list[int]:
    badge_positions = {}
    for action, badge in events:
        if action != "save" and badge not in badge_positions:
            badge_positions[badge] = len(badge_positions)

    depth = (max(1, len(badge_positions)) - 1).bit_length()

    # Node 0 is an empty subtree at any depth. Node 1 is a present leaf.
    children = [(0, 0), (0, 0)]
    node_ids = {}

    def change(node, level, position, present):
        if level == 0:
            return present

        left, right = children[node]
        if position & (1 << (level - 1)):
            right = change(right, level - 1, position, present)
        else:
            left = change(left, level - 1, position, present)

        if left == 0 and right == 0:
            return 0
        pair = (left, right)
        existing = node_ids.get(pair)
        if existing is not None:
            return existing
        new_id = len(children)
        children.append(pair)
        node_ids[pair] = new_id
        return new_id

    root = 0
    last_saved = {}
    results = []
    for index, (action, badge) in enumerate(events):
        if action == "save":
            results.append(last_saved.get(root, -1))
            last_saved[root] = index
        else:
            root = change(root, depth, badge_positions[badge], int(action == "add"))
    return results
```

## Correctness

Assign each badge a fixed leaf position in a complete binary tree. A present leaf has ID 1, and an empty subtree has ID 0. Every other subtree's ID is allocated once for its exact ordered pair of child IDs. The dictionary compares full pairs for equality, so a hash collision cannot merge different pairs.

At a fixed level, equal badge patterns have equal IDs, and equal IDs represent equal patterns. This is immediate for leaves. At an internal level, an empty pattern uses ID 0. Two nonempty patterns are equal precisely when both corresponding child patterns match, which by induction is precisely when their child ID pairs match. All roots share a level, so their IDs can be compared directly.

Each edit sets the designated leaf to the requested state and reuses the unaffected sibling at every level. By induction over events, the root therefore represents the current roster, including after redundant adds or removes. On a save, the prior entry for that root is the latest earlier checkpoint with the same roster. Updating the entry afterward makes the current checkpoint available to later saves.

## Complexity and tradeoffs

With `n` events and `u` distinct edited badge IDs, the tree has depth `O(log(u + 2))`. Each edit touches one path and creates at most one node per internal level. Saves perform constant expected work. The total is expected `O(n log(u + 2))` time and `O(n log(u + 2))` auxiliary space. The recursive stack uses `O(log(u + 2))` space within that bound.

Copying each roster into an immutable set makes equality exact but can consume quadratic time and storage over many large checkpoints. A rolling fingerprint can make updates cheap, but a fingerprint match alone cannot certify equality. Interning exact child pairs retains nodes across edits and gives every recurring roster the same identifier.
