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
    """Relink the given nodes and return the new head."""
    raise NotImplementedError
