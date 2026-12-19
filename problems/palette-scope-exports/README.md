# Palette Scope Exports

**Difficulty** · Medium

A design editor previews color changes in nested component scopes. A scope initially sees the same palette as its parent. When the editor leaves a scope, it can publish selected colors back to the parent, optionally under different names.

Implement `solve(operations: list[Operation]) -> list[int | None]` in the Python starter. Start with an empty palette in the root scope and process operations in order.

| Operation | Effect |
| --- | --- |
| `("enter",)` | Open a child scope that inherits the currently visible palette. |
| `("set", name, color)` | Set the visible color for `name` in the current scope. Colors are integers, including zero. |
| `("hide", name)` | Make `name` absent in the current scope, even if it was inherited. |
| `("get", name)` | Append the visible color for `name`, or `None` if absent. |
| `("leave", exports)` | Close the current child scope and publish its selected colors into the immediate parent. |

Each export is a `(source, target)` pair. Read every source from the child palette immediately before it closes. Discard the child's changes, then apply the captured values to their targets in the parent. An absent source makes its target absent in the parent. A name can appear as both a source and a target, and multiple pairs can read the same source. Export targets are unique within a single leave. The exported changes belong to the parent scope and follow the same rules when that scope closes.

Return one result per `get` in input order. Do not mutate the operations or export lists.

## Constraints

- Let `n` be the number of operations and `e` the total number of export pairs. Both are nonnegative and `n + e <= 200_000`.
- Names are case-sensitive strings of 1 to 24 lowercase ASCII letters, digits, or underscores. Colors are integers from 0 to 16,777,215.
- Leaves always close an open child and all child scopes are closed by the end. The root is never closed.
- Target expected time is `O(n + e)` and target auxiliary space is `O(n + e)`, excluding the input and returned list.

## Example 1

```python
operations = [
    ("set", "ink", 10),
    ("set", "paper", 20),
    ("enter",),
    ("set", "ink", 0),
    ("leave", [("ink", "paper"), ("paper", "ink"), ("ink", "accent")]),
    ("get", "ink"),
    ("get", "paper"),
    ("get", "accent"),
]
solve(operations) == [20, 0, 0]
```

The child sees ink as 0 and inherits paper as 20. All three exports use those values.

## Example 2

```python
operations = [
    ("set", "ink", 7),
    ("enter",),
    ("enter",),
    ("hide", "ink"),
    ("leave", [("ink", "ink")]),
    ("get", "ink"),
    ("leave", []),
    ("get", "ink"),
]
solve(operations) == [None, 7]
```

The inner scope exports an absence to its parent. Closing that parent without exports restores the root's visible ink.

## Run the checks

From the problem folder, edit `starter/python/solution.py` and run the following commands. If you made a working copy elsewhere, pass its path to `--solution`.

```shell
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

Benchmark mode reports median elapsed time and peak traced Python allocations in separate passes. These measurements depend on the machine and Python version.
