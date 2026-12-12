Pool = tuple[int, int, list[int]]
Clearance = tuple[int, int]


def solve(
    stage_count: int, pools: list[Pool], manual: list[int]
) -> list[Clearance | None]:
    """Return each stage's clearance round and pool ID, or None."""
    raise NotImplementedError
