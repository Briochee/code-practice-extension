from typing import Literal

Edit = (
    tuple[Literal["reverse"], int]
    | tuple[Literal["splice"], int, int, int, int, int, int]
)


def solve(tapes: list[list[int]], edits: list[Edit]) -> list[list[int]]:
    pass
