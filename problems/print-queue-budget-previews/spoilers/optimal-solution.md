**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

Number submission slots in order, starting at one. Store active page totals and active job counts in parallel Fenwick trees. Paused and canceled slots contribute zero to both trees. An active zero-page job contributes zero pages and one job.

~~~python
from typing import Literal, Union

Operation = Union[
    tuple[Literal["submit"], int, int],
    tuple[Literal["pause", "resume", "cancel", "preview"], int],
]


def solve(operations: list[Operation]) -> list[int]:
    size = len(operations)
    if size == 0:
        return []

    page_tree = [0] * (size + 1)
    count_tree = [0] * (size + 1)
    initial_step = 1 << (size.bit_length() - 1)
    jobs: dict[int, tuple[int, int, bool]] = {}
    results = []
    last_slot = 0

    def update(slot: int, page_delta: int, count_delta: int) -> None:
        while slot <= size:
            page_tree[slot] += page_delta
            count_tree[slot] += count_delta
            slot += slot & -slot

    for op in operations:
        action, value = op[:2]
        if action == "submit":
            pages = op[2]
            last_slot += 1
            jobs[value] = (last_slot, pages, True)
            update(last_slot, pages, 1)
        elif action == "preview":
            budget = value
            slot = count = 0
            step = initial_step
            while step:
                end = slot + step
                if end <= size and page_tree[end] <= budget:
                    budget -= page_tree[end]
                    count += count_tree[end]
                    slot = end
                step >>= 1
            results.append(count)
        else:
            slot, pages, active = jobs[value]
            if action == "resume":
                jobs[value] = (slot, pages, True)
                update(slot, pages, 1)
            else:
                if active:
                    update(slot, -pages, -1)
                if action == "pause":
                    jobs[value] = (slot, pages, False)
                else:
                    del jobs[value]

    return results
~~~

## Correctness

Initially all slots contribute zero. Each submission appends a new slot and activates its page and count contributions. Pause removes both contributions, resume restores both at the same slot, and cancel removes any remaining contribution and discards the ID mapping. Thus at every preview, each slot contributes exactly the active job's pages and count, or zeros if it has no active job.

Prefix page totals are nondecreasing. The preview finds the largest slot whose prefix total is within budget by trying its index bits from most to least significant. At step `s`, the accepted slot is a multiple of `2*s`, so the Fenwick node at `slot + s` covers precisely the next `s` slots. If that block fits, the search can set the bit and absorb the corresponding count. If it exceeds the budget, every longer prefix also exceeds it. If the next index is outside the tree, the bit must likewise stay clear. After the last bit, the accepted blocks partition the largest feasible prefix. Summing their active counts gives the requested answer. The inclusive comparison lets the search take zero-page jobs at an exact budget.

## Complexity and tradeoffs

Each update or preview takes `O(log(Q + 1))` time. Initialization takes `O(Q)` time and the trees and ID map use `O(Q)` auxiliary space. Total time is `O(Q log(Q + 1))` under standard hash-map assumptions. A paused job keeps its slot, so no operation shifts later jobs. The arrays reserve space for all operations even if only a few submit jobs. A prepass counting submissions could size the trees to the number of slots actually needed.
