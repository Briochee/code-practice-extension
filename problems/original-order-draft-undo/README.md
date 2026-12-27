# Original-Order Draft Undo

**Difficulty:** Medium

A shared draft starts with no fields. Editors can write or clear any field, but each editor can undo and redo only their own edits. A redone edit gets its original place in the shared draft's history, even if another editor has since changed the same field.

Implement `solve(events: list[tuple[str, ...]]) -> list[tuple[str, str] | None]`.

Process events in list order.

| Event | Effect |
| --- | --- |
| `("write", editor, field, value)` | Add an active edit that sets the field to the given value. |
| `("clear", editor, field)` | Add an active edit that makes the field absent. Clearing an absent field still adds an edit. |
| `("undo", editor)` | Deactivate the most recent active edit by this editor, across all fields. An edit can be undone even if it currently has no visible effect. With no active edit, do nothing. |
| `("redo", editor)` | Reactivate this editor's most recently undone edit that can still be redone. Its original position determines precedence. With no eligible edit, do nothing. |
| `("read", field)` | Append the visible result for the field to the output. |

Each write or clear permanently discards that editor's pending redo history, including edits to other fields. A read, undo, or redo leaves other editors' histories alone.

For each read, use the active write or clear for that field with the greatest **original event index**. Return `(editor, value)` if that edit is a write, and `None` if it is a clear or there is no active edit. An empty string is a valid written value. Return one result per read in read order. Leave the input list unchanged.

## Constraints

- Let `n = len(events)`, with `0 <= n <= 200_000`.
- Every event has a valid shape. Editor and field names are nonempty strings. Names and values are case-sensitive ASCII strings of at most 32 characters.
- Target `O(n log(n + 1))` total time and `O(n)` auxiliary space, excluding the returned list.

## Example 1

```python
events = [
    ("write", "Ada", "title", "Dawn"),
    ("write", "Ben", "title", "Noon"),
    ("undo", "Ada"),
    ("redo", "Ada"),
    ("read", "title"),
    ("undo", "Ben"),
    ("read", "title"),
    ("redo", "Ben"),
    ("read", "title"),
]
```

```python
[("Ben", "Noon"), ("Ada", "Dawn"), ("Ben", "Noon")]
```

Ada's redo restores her earlier write. When Ben undoes his later write, Ada's value becomes visible.

## Example 2

```python
events = [
    ("clear", "Ada", "caption"),
    ("undo", "Ada"),
    ("write", "Ben", "caption", ""),
    ("write", "Ada", "title", "Dawn"),
    ("redo", "Ada"),
    ("read", "caption"),
    ("undo", "Ben"),
    ("read", "caption"),
    ("read", "title"),
]
```

```python
[("Ben", ""), None, ("Ada", "Dawn")]
```

Ada's title write discards her pending caption redo. Ben's empty caption is visible until he undoes it.

## Check your solution

Edit `starter/python/solution.py`, then run these commands from the problem folder. For an editable copy elsewhere, pass its path in place of the starter path.

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```
