**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

Use a disjoint-set forest that records the XOR of a switch's position and its parent's position. Each root has two costs, one for each possible root position. The global penalty is the sum of the smaller cost at each root. The exponent is the number of roots whose two costs tie.

```python
def solve(preferences, operations):
    n = len(preferences)
    parent = list(range(n))
    size = [1] * n
    difference = [0] * n
    preferred = [position for position, _ in preferences]
    penalty = [weight for _, weight in preferences]
    cost = [[weight * position, weight * (1 - position)]
            for position, weight in preferences]
    minimum = 0
    exponent = sum(weight == 0 for weight in penalty)

    def find(node):
        if parent[node] != node:
            root, parent_difference = find(parent[node])
            difference[node] ^= parent_difference
            parent[node] = root
        return parent[node], difference[node]

    def count_component(root, sign):
        nonlocal minimum, exponent
        zero, one = cost[root]
        minimum += sign * min(zero, one)
        exponent += sign * (zero == one)

    results = []
    for kind, a, b, value in operations:
        accepted = True
        root_a, offset_a = find(a)
        if kind == "wire":
            root_b, offset_b = find(b)
            root_difference = value ^ offset_a ^ offset_b
            if root_a == root_b:
                accepted = root_difference == 0
            else:
                if size[root_a] < size[root_b]:
                    root_a, root_b = root_b, root_a
                count_component(root_a, -1)
                count_component(root_b, -1)
                parent[root_b] = root_a
                difference[root_b] = root_difference
                size[root_a] += size[root_b]
                cost[root_a][0] += cost[root_b][root_difference]
                cost[root_a][1] += cost[root_b][1 ^ root_difference]
                count_component(root_a, 1)
        else:
            count_component(root_a, -1)
            old_mismatch = 1 ^ preferred[a] ^ offset_a
            new_mismatch = 1 ^ b ^ offset_a
            cost[root_a][old_mismatch] -= penalty[a]
            cost[root_a][new_mismatch] += value
            preferred[a], penalty[a] = b, value
            count_component(root_a, 1)

        results.append((accepted, minimum, exponent))
    return results
```

## Correctness

Initially each switch is its own component, where either root position satisfies the empty rule set. Inductively, each switch's position is its root position XOR its offset. Path compression combines two consecutive XOR offsets into one and preserves that relationship.

When both switches already have the same root, their relative position is fixed. The proposal succeeds exactly when its required parity matches that relative position. With different roots, either orientation of the surviving root can satisfy the proposal by choosing the other root's position according to the required XOR. XOR is symmetric, so swapping the roots to keep the larger tree on top leaves the required root difference unchanged. The merge sums the two components' costs in the corresponding orientations. A preference update removes the old penalty and adds the new one in the respective root orientations that disagree with the switch's preference.

Components have independent choices. Each contributes its smaller orientation cost to the optimum and contributes two choices exactly when those costs tie. Multiplying the number of choices across components gives the reported power of two. Updating the affected component summaries preserves both totals after every operation.

## Complexity and tradeoffs

Initialization uses `O(n)` time and space. Union by size and path compression give `O((n + q) α(n))` total amortized time. There is constant extra work per operation beyond the forest operations. Auxiliary space is `O(n)` excluding the output, and union by size bounds recursive find depth by `O(log n)`. Keeping both orientation costs makes preference replacements local to one component. This approach relies on permanent accepted rules and does not support splitting a component after rule removal.
