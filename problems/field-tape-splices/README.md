# Field Tape Splices

**Difficulty** Hard

A field recorder stores takes on numbered tapes. An editor can flip a tape end for end or cut two tapes and exchange the sections after the cuts. Reconstruct the final order of the takes after all edits.

## Entry point

Implement `solve(tapes, edits)`. Each inner list in `tapes` gives the take IDs on one tape from front to back. Tape IDs are zero-based indices into this outer list. Apply edits in input order:

- `("reverse", tape)` reverses the whole tape. Reversing an empty tape has no effect.
- `("splice", a, a_before, a_after, b, b_before, b_after)` exchanges the suffixes of two distinct tapes. On tape `a`, the cut is immediately after `a_before` and immediately before `a_after`, in the current front-to-back order. Tape `b` uses the same convention. Each tape keeps its prefix, then receives the other tape's suffix. Both cuts are interpreted before either change. The order inside a transferred suffix is preserved.

A cut at the front has `before = -1`. A cut at the back has `after = -1`. On an empty tape both are `-1`. Cuts always describe valid gaps.

Return a list of lists in tape ID order, with each list in its final front-to-back order. Include empty tapes. Leave both inputs unchanged.

## Constraints

- `T = len(tapes)` is between 0 and 200,000.
- `N = sum(len(tape) for tape in tapes)` is between 0 and 200,000. Each ID from 0 through `N - 1` appears exactly once in the initial tapes.
- `M = len(edits)` is between 0 and 200,000. All referenced tape IDs and cuts are valid.
- Target `O(T + N + M)` worst-case time and `O(T + N)` auxiliary space excluding the inputs and returned lists. The same takes may be moved or reversed many times.

## Example 1

Input

```python
tapes = [[0, 1, 2], [3, 4], []]
edits = [
    ("reverse", 0),
    ("splice", 0, 1, 0, 1, 3, 4),
    ("splice", 1, -1, 3, 2, -1, -1),
    ("reverse", 2),
]
```

Output

```python
[[2, 1, 4], [], [0, 3]]
```

The first splice exchanges `[0]` and `[4]`. The second transfers all of tape 1 to tape 2, which is then reversed.

## Example 2

Input

```python
tapes = [[], [0]]
edits = [
    ("reverse", 0),
    ("splice", 0, -1, -1, 1, 0, -1),
    ("splice", 0, -1, -1, 1, -1, 0),
]
```

Output

```python
[[0], []]
```

The first splice exchanges empty suffixes. The second exchanges an empty suffix with the entire singleton tape.

## Run the checks

Edit `starter/python/solution.py`, or point the checker at your editable copy of the file. Run these commands from the problem folder:

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```
