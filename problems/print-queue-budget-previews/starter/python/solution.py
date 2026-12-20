from typing import Literal, Union

Operation = Union[
    tuple[Literal["submit"], int, int],
    tuple[Literal["pause", "resume", "cancel", "preview"], int],
]


def solve(operations: list[Operation]) -> list[int]:
    pass
