# Rates as Known

**Difficulty:** Hard

A carrier publishes rates for shipping lanes. A rate has an effective date and a publication date, and corrections can arrive after the date they apply to. An invoice audit asks what a clerk could have quoted using the information available on a specific day.

## Task

Implement `solve(revisions, queries)`. Each revision is a tuple `(lane, effective_day, published_day, rate)`. Each query is a tuple `(lane, shipment_day, known_day)`.

For each query:

1. Consider revisions for its lane with `effective_day <= shipment_day` and `published_day <= known_day`.
2. Choose the greatest effective day among those revisions.
3. Among revisions on that effective day, choose the greatest publication day. If several match, choose the one appearing last in the input.
4. Return the chosen rate. A rate of `None` suspends the lane for that lookup. If the chosen revision suspends the lane, or if no revision qualifies, return `None`.

Return one list entry per query, in input order, including duplicates. Both date cutoffs are inclusive. The two date fields are independent. Revisions and queries can arrive in any order. Leave both lists and their order unchanged.

## Constraints

- `R = len(revisions)` and `Q = len(queries)`, with each between 0 and 200,000.
- Lane IDs and all days are integers in `0..10**9`.
- Rates are integer cents in `0..10**9`, or `None`. Zero is a valid rate.
- Target `O((R + Q) log(R + Q + 2))` time and `O(R + Q)` auxiliary space.

## Example 1

```python
revisions = [
    (7, 2, 1, 120),
    (7, 6, 9, 170),
    (7, 2, 8, 110),
    (7, 6, 12, None),
    (7, 10, 7, 200),
    (7, 6, 9, 175),
]
queries = [
    (7, 8, 7),
    (7, 8, 8),
    (7, 8, 9),
    (7, 8, 12),
    (7, 10, 7),
    (8, 10, 12),
]
# Output
[120, 110, 175, None, 200, None]
```

For shipment day 8, the day-6 rate first becomes visible on day 9. Two revisions share that publication day, so the later input row wins. The suspension becomes visible on day 12 and takes precedence over the older effective-day rates.

## Example 2

```python
revisions = [(0, 0, 1, None), (0, 0, 1, 0)]
queries = [(0, 0, 0), (0, 0, 1), (0, 0, 1)]
# Output
[None, 0, 0]
```

The only publication day is past the first query's cutoff. Both later queries see the zero-cent rate.

## Run the checks

In VS Code, copy the path from the editable solution tab. From the problem folder, run:

```text
python check.py --solution "<path to my solution.py>"
python check.py --solution "<path to my solution.py>" --benchmark
```
