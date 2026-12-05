from typing import Literal, TypedDict


class Event(TypedDict):
    type: Literal["adjust", "count"]
    sku: str
    quantity: int


class Discrepancy(TypedDict):
    sku: str
    event_index: int
    expected: int
    observed: int


def first_discrepancies(events: list[Event]) -> list[Discrepancy]:
    raise NotImplementedError
