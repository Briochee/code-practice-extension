from typing import Literal

Gesture = tuple[Literal["click", "shift"], str, int]
Reply = tuple[Literal["accept", "reject"], str]
Event = Gesture | Reply


def solve(
    editable: list[bool], checked: list[bool], events: list[Event]
) -> list[int]:
    """Return the checked row indices in ascending order."""
    raise NotImplementedError
