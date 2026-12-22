**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Sweep by audit endpoint

Group the audits by exclusive right endpoint. Process the sightings in order. For each endpoint, maintain three values for every possible left endpoint: the singleton count, the double count, and the adjustment.

For a particular tag, let `p1`, `p2`, and `p3` be its latest three positions in the processed prefix, in decreasing order, using `-1` for missing positions. A left endpoint in `[p2 + 1, p1 + 1)` includes exactly one sighting. A left endpoint in `[p3 + 1, p2 + 1)` includes exactly two. These intervals are empty when the relevant sighting is missing. The tag contributes zero everywhere else. When a new sighting arrives, remove the tag's old contributions and add the new ones. The oldest of the three positions needs no score because it only determines the boundary of the double interval.

A difference array supports an interval addition by updating its two boundaries. Store the three difference arrays in Fenwick trees so each audit can recover its values at the chosen left endpoint with prefix sums. Bucket the queries by endpoint to avoid an extra sorting term when the log is small and the audit list is large.

```python
def solve(
    sightings: list[tuple[int, int]],
    audits: list[tuple[int, int]],
) -> list[tuple[int, int, int]]:
    size = len(sightings)
    by_right = [[] for _ in range(size + 1)]
    for index, (left, right) in enumerate(audits):
        if left < right:
            by_right[right].append((left, index))

    answers = [(0, 0, 0)] * len(audits)
    singles = [0] * (size + 2)
    doubles = [0] * (size + 2)
    scores = [0] * (size + 2)

    def update(boundary, single_delta, double_delta, score_delta):
        index = boundary + 1
        while index < len(scores):
            singles[index] += single_delta
            doubles[index] += double_delta
            scores[index] += score_delta
            index += index & -index

    def read(left):
        index = left + 1
        single_count = double_count = adjustment = 0
        while index:
            single_count += singles[index]
            double_count += doubles[index]
            adjustment += scores[index]
            index -= index & -index
        return single_count, double_count, adjustment

    # Each entry holds the three positions and the two latest scores.
    recent = {}
    for position, (tag, score) in enumerate(sightings):
        first, second, third, latest_score, previous_score = recent.get(
            tag, (-1, -1, -1, 0, 0)
        )
        if first >= 0:
            update(second + 1, -1, 0, -latest_score)
            update(first + 1, 1, 0, latest_score)
        if second >= 0:
            old_correction = latest_score - previous_score
            update(third + 1, 0, -1, -old_correction)
            update(second + 1, 0, 1, old_correction)

        update(first + 1, 1, 0, score)
        update(position + 1, -1, 0, -score)
        if first >= 0:
            correction = score - latest_score
            update(second + 1, 0, 1, correction)
            update(first + 1, 0, -1, -correction)
        recent[tag] = (position, first, second, score, latest_score)

        for left, index in by_right[position + 1]:
            answers[index] = read(left)

    return answers
```

## Correctness

Before any sighting, every tag contributes zero. After each processed sighting, only its tag changes. Removing that tag's previous intervals and adding the updated intervals leaves each left endpoint with exactly the sum of the current tag contributions. The interval endpoints follow from including the most recent one or two positions and excluding the next older position. The Fenwick prefix sum includes an interval's opening update and cancels it at the exclusive end, so it returns precisely the maintained totals for a left endpoint. When a bucket is answered, the processed sightings are exactly the prefix ending at that audit's right endpoint. The left endpoint then selects precisely the requested slice. Empty slices keep their initialized zero result. Writing to each audit's original index preserves order and multiplicity.

## Complexity and tradeoffs

Each sighting performs at most eight boundary updates. Each nonempty audit makes one prefix query. With expected constant-time dictionary operations, total time is `O((N + Q) log(N + 2))`. The trees, tag histories, and audit buckets use `O(N + Q)` auxiliary space. A direct scan has less setup and may be faster for a few short audits, but its cost grows with the sum of the slice lengths. This sweep needs the audits up front because it answers them in endpoint order.
