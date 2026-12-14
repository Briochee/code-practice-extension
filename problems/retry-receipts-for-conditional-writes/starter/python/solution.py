Request = tuple[int, int, int, int, int, int]
Response = tuple[str, int | None, int | None]


def solve(
    initial_values: list[int], requests: list[Request], ttl: int, capacity: int
) -> list[Response]:
    raise NotImplementedError("Implement solve")
