# Rehearsal Cue Handoffs

**Difficulty:** Medium

Assign each cue in a rehearsal to one control desk. Each desk has a cost for running each cue, and some desks cannot run certain cues. Moving control between desks incurs a fee that depends on the direction of the handoff. After a handoff, the new desk must run the next cue as well if one exists.

Implement `solve(cue_costs, handoff_fees)`.

- `cue_costs[i][d]` is the integer cost for desk `d` to run cue `i`. A value of `None` means desk `d` cannot run that cue.
- `handoff_fees[a][b]` is the fee for moving from desk `a` to desk `b` between adjacent cues. Staying at a desk costs no fee. The initial desk is free to choose.
- A handoff occurs whenever two adjacent cues use different desks. Two consecutive boundaries cannot both contain handoffs. A handoff into the final cue is allowed.
- Return `(minimum_total_cost, desks)`, where `desks` is a list of zero-based desk IDs in cue order. The total includes every cue cost and every handoff fee. Among equal-cost schedules, return the lexicographically smallest desk list, comparing IDs at the first differing cue.
- Return `None` if no feasible schedule exists. For an empty rehearsal, return `(0, [])`. Leave both inputs unchanged.

## Constraints

- `n = len(cue_costs)` is between 0 and 200,000. `d = len(handoff_fees)` is between 1 and 8. Also, `n * d * d <= 2_000_000`.
- Each cue row has exactly `d` entries. The fee matrix is `d × d` with zeroes on its diagonal. Every numeric cost or fee is an integer from 0 through 1,000,000.
- Target `O(n * d²)` time and `O(n * d)` auxiliary space, excluding the inputs and returned schedule. The empty rehearsal takes constant time and space.

## Examples

```python
cue_costs = [[0, 5], [8, 0], [0, 1]]
handoff_fees = [[0, 2], [4, 0]]
# Output
(3, [0, 1, 1])
```

Desk 0 runs the first cue. The handoff to desk 1 costs 2, and desk 1 runs the remaining two cues for 0 and 1.

```python
cue_costs = [[0, None], [None, 0], [0, None]]
handoff_fees = [[0, 0], [0, 0]]
# Output
None
```

The only assignment with available desks requires handoffs at both consecutive boundaries.

```python
cue_costs = [[0, None], [1, 1]]
handoff_fees = [[0, 0], [0, 0]]
# Output
(1, [0, 0])
```

Both schedules cost 1. The second cue breaks the tie in favor of desk 0.

## Run the checks

Edit `starter/python/solution.py` or point the checker at your own Python file. Run these commands from the problem folder.

```text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
```
