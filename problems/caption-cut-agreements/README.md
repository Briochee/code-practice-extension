# Caption Cut Agreements

**Difficulty** Medium

Video editors mark ranges of frames where they would accept a caption cut. An editor can also mark ranges where they withdraw their own approval. Given all the marks and a quorum, return every range where enough distinct editors approve a cut.

## Entry point

```python
def solve(marks: list[tuple[int, str, int, int]], quorum: int) -> list[tuple[int, int]]:
```

Each mark is `(editor, kind, start, end)` and covers the integer frames `start <= frame < end`. The kind is either `"approve"` or `"withdraw"`. At a frame, an editor contributes one vote if at least one of their approval marks covers it and none of their withdrawal marks covers it. A withdrawal applies only to its editor. Marks describe simultaneous coverage, so their order has no effect.

Return the maximal half-open ranges `(start, end)` where at least `quorum` editors vote. Sort the ranges by increasing start and merge adjacent qualifying ranges even when the set of voting editors changes at the boundary. Return an empty list when no frame qualifies. Preserve the input list.

## Constraints

- Let `n = len(marks)`. Then `0 <= n <= 200_000`.
- `1 <= quorum <= 200_000`.
- Editor IDs are integers in `[0, 10**9]`.
- Every mark satisfies `0 <= start < end <= 10**12`.
- Marks may be repeated, nested, or supplied in any order.
- Target `O(n log(n + 1))` time and `O(n)` auxiliary space.

## Examples

```python
marks = [
    (7, "approve", 0, 8),
    (7, "approve", 2, 9),
    (7, "withdraw", 3, 5),
    (8, "approve", 1, 7),
    (9, "approve", 4, 6),
]
quorum = 2
# Output
[(1, 3), (4, 7)]
```

At frame 3 only editor 8 votes. At frame 4 editors 8 and 9 vote, and editor 7 resumes voting at frame 5.

```python
marks = [
    (5, "approve", 0, 2),
    (5, "approve", 0, 2),
    (5, "withdraw", 1, 2),
]
quorum = 2
# Output
[]
```

The two approval marks belong to the same editor and count as one vote at frame 0.

## Run the checks

From the problem folder, pass the path to the editable solution file. If you edit the starter directly, use these commands.

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```

Benchmark mode also reports median runtime and peak traced Python allocations from separate measurement passes.
