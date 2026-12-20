# Print Queue Budget Previews

**Difficulty:** Medium

A print desk wants to show how many queued jobs can finish within a page budget. Operators can pause jobs, resume them in their former position, and cancel them. Previews leave the queue untouched.

Implement `solve(operations: list[Operation]) -> list[int]`. Each operation is a tuple in one of these forms.

| Operation | Effect |
| --- | --- |
| `("submit", job_id, pages)` | Add an active job at the end of the queue. |
| `("pause", job_id)` | Skip this job in previews until it resumes. It retains its original queue position. |
| `("resume", job_id)` | Make this paused job active at its retained position. |
| `("cancel", job_id)` | Remove this job whether active or paused. A later submission with this ID gets a new position at the end. |
| `("preview", budget)` | Return the number of jobs in the longest prefix of the active queue whose total pages are at most the budget. |

Process operations in input order and return one count per preview, in that order. A preview can count zero-page jobs when the remaining budget is zero. The first active job that exceeds the remaining budget ends the preview, including when jobs later in the queue have zero pages. Do not modify the input.

## Constraints

- Let `Q = len(operations)`, with `0 <= Q <= 200_000`.
- Job IDs are integers in `[1, 10**9]`. Page counts and budgets are integers in `[0, 10**9]`.
- A submit uses an ID that is absent. A pause targets an active job, a resume targets a paused job, and a cancel targets an existing job.
- Target `O(Q log(Q + 1))` total time under standard hash-map assumptions and `O(Q)` auxiliary space, excluding the result.

## Example 1

Input

~~~python
[
    ("submit", 10, 4),
    ("submit", 20, 2),
    ("preview", 2),
    ("pause", 10),
    ("submit", 30, 0),
    ("preview", 2),
    ("resume", 10),
    ("preview", 4),
    ("cancel", 10),
    ("submit", 10, 1),
    ("preview", 2),
]
~~~

Output

~~~python
[0, 2, 1, 2]
~~~

The first preview stops at job 10. While it is paused, jobs 20 and 30 both fit. Resuming job 10 puts it ahead of job 20 again. After cancellation and resubmission, job 10 goes behind jobs 20 and 30.

## Example 2

Input

~~~python
[
    ("preview", 0),
    ("submit", 1, 0),
    ("submit", 2, 1),
    ("submit", 3, 0),
    ("preview", 0),
    ("pause", 2),
    ("preview", 0),
]
~~~

Output

~~~python
[0, 1, 2]
~~~

Job 3 cannot be counted until job 2 is paused.

## Run the checks

Fill in `starter/python/solution.py`. From the problem folder, run:

~~~text
python check.py --solution "starter/python/solution.py"
python check.py --solution "starter/python/solution.py" --benchmark
~~~

Benchmark mode runs the checks first, then reports median elapsed time and peak Python allocations from separate runs. These measurements describe the supplied workloads on your machine.
