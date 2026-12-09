# Late Inserts Before Seals

**Difficulty:** Medium

A dispatch manifest is stored as a singly linked list. A seal marks the start of a batch and records how many late inserts that batch can move ahead of its seal.

## Task

For each seal, consider the nodes that originally follow it up to the next seal or the end of the list. Move the first `quota` late nodes in that batch immediately before its seal. Move every late node in the batch if there are fewer than `quota`.

Keep the moved nodes in their original order. Keep the nodes that stay after the seal in their original order too. Process each batch according to the original list. An unused quota expires at the next seal, and any nodes before the first seal stay in place.

## Entry point

Implement `solve(head: Node | None) -> Node | None`. Return the head of the rearranged list, or `None` for an empty list.

Every input node must appear exactly once in the result, with its original identity. You may modify only the nodes' `next` fields. The final node's `next` must be `None`. Labels can repeat and have no bearing on which nodes move.

## Constraints

- The input is an acyclic singly linked list with `0 <= n <= 200_000`, where `n` is the number of nodes.
- Each node's `kind` is `"seal"`, `"late"`, or `"regular"`.
- For seal nodes, `0 <= quota <= 200_000`. All other nodes have a quota of zero.
- Each `label` is a nonempty string of at most 40 characters.
- Aim for `O(n)` time and `O(1)` auxiliary space, excluding the input nodes that form the returned chain.

## Examples

Each row is `[label, kind, quota]`. The rows represent nodes in traversal order.

### Example 1

Input

```json
[
  ["prefix", "late", 0],
  ["A", "seal", 2],
  ["route", "regular", 0],
  ["part-1", "late", 0],
  ["note", "regular", 0],
  ["part-2", "late", 0],
  ["part-3", "late", 0],
  ["B", "seal", 1],
  ["part-4", "late", 0]
]
```

Output

```json
[
  ["prefix", "late", 0],
  ["part-1", "late", 0],
  ["part-2", "late", 0],
  ["A", "seal", 2],
  ["route", "regular", 0],
  ["note", "regular", 0],
  ["part-3", "late", 0],
  ["part-4", "late", 0],
  ["B", "seal", 1]
]
```

### Example 2

Seal A has an empty batch. Its unused quota expires before seal B, whose quota is zero.

Input

```json
[
  ["A", "seal", 3],
  ["B", "seal", 0],
  ["part", "late", 0]
]
```

Output

```json
[
  ["A", "seal", 3],
  ["B", "seal", 0],
  ["part", "late", 0]
]
```

## Run the checker

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```
