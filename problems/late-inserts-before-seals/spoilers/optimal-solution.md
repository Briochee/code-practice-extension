> **Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Optimal solution

Keep a pointer to the last output node before the active seal, a pointer to the output tail, and the remaining quota. The two pointers can be different because regular nodes and excess late nodes stay after the seal.

Before relinking each input node, save its original successor and clear its outgoing link. Append ordinary nodes to the output tail. When appending a seal, save the old tail as the insertion predecessor and reset the quota. When taking a late node, insert it between the insertion predecessor and the seal, then make the late node the new insertion predecessor. An empty insertion predecessor means the seal is the current output head.

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(eq=False, slots=True)
class Node:
    label: str
    kind: Literal["seal", "late", "regular"]
    quota: int = 0
    next: Node | None = None


def solve(head: Node | None) -> Node | None:
    result = None
    tail = None
    seal = None
    before_seal = None
    remaining = 0
    current = head

    while current is not None:
        following = current.next
        current.next = None

        if current.kind == "late" and remaining > 0:
            current.next = seal
            if before_seal is None:
                result = current
            else:
                before_seal.next = current
            before_seal = current
            remaining -= 1
        else:
            if current.kind == "seal":
                seal = current
                before_seal = tail
                remaining = current.quota

            if tail is None:
                result = current
            else:
                tail.next = current
            tail = current

        current = following

    return result
```

After each iteration, the output contains exactly the nodes consumed so far in their required order. The remaining quota determines whether the next late node joins the moved group. Insertion at the end of that group preserves the order of moved nodes. Appending each other node at the output tail preserves the order of retained nodes. A new seal starts a new batch and records a new insertion position, so later nodes cannot change a finished batch.

Each node takes constant time to process, for `O(n)` time. The algorithm keeps a fixed number of pointers and counters, for `O(1)` auxiliary space. The pointers allow insertion before a seal even after retained nodes have been appended after it. In the worst case the final node determines whether it must move ahead of an earlier seal, and reaching that node through the singly linked list takes `Ω(n)` time. The algorithm meets that lower bound with constant auxiliary space.
