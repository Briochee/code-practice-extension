from typing import Literal


Operation = (
    tuple[Literal["enter"]]
    | tuple[Literal["set"], str, int]
    | tuple[Literal["hide", "get"], str]
    | tuple[Literal["leave"], list[tuple[str, str]]]
)


def solve(operations: list[Operation]) -> list[int | None]:
    raise NotImplementedError
