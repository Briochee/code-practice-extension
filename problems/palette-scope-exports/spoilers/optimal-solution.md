**Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

## Reference implementation

```python
from typing import Literal


Operation = (
    tuple[Literal["enter"]]
    | tuple[Literal["set"], str, int]
    | tuple[Literal["hide", "get"], str]
    | tuple[Literal["leave"], list[tuple[str, str]]]
)


def solve(operations: list[Operation]) -> list[int | None]:
    visible: dict[str, int] = {}
    history: list[dict[str, int | None]] = []
    results: list[int | None] = []

    def assign(name: str, color: int | None) -> None:
        if history and name not in history[-1]:
            history[-1][name] = visible.get(name)
        if color is None:
            visible.pop(name, None)
        else:
            visible[name] = color

    for operation in operations:
        match operation:
            case ("enter",):
                history.append({})
            case ("set", name, color):
                assign(name, color)
            case ("hide", name):
                assign(name, None)
            case ("get", name):
                results.append(visible.get(name))
            case ("leave", exports):
                captured = [(target, visible.get(source)) for source, target in exports]
                for name, previous in history.pop().items():
                    if previous is None:
                        visible.pop(name, None)
                    else:
                        visible[name] = previous
                for target, color in captured:
                    assign(target, color)

    return results
```

## Correctness

After each operation, `visible` is the current palette. A scope's history records the color or absence at its entry for each name first changed in that scope. Entering simply adds an empty history because the palette is inherited. A first assignment finds the entry value still visible for that name. Later assignments keep that saved value. A lookup reads the current palette directly.

On leave, every source is captured before any rollback or export applies, so even a swap reads the same child snapshot. Restoring the saved values recreates the parent palette. The exports then use the same assignment procedure as ordinary parent edits. This preserves the parent's original rollback values even for repeated edits and makes the exports disappear on a later parent leave unless published again. The invariant therefore holds through every operation, and lookups are returned in order.

## Complexity and tradeoffs

Each operation and export pair costs expected constant time before restoration. Each restored entry came from a first assignment, so total restoration work is at most the number of set, hide, and export assignments. Expected time is `O(n + e)`. The palette, open scopes and their histories, and the captured exports use `O(n + e)` auxiliary space. The worst-case input can force inspection of every operation and export, for example by using distinct export targets that subsequent lookups observe. The time bound is therefore optimal in the worst-case input size for this model.

Copying the visible palette on entry simplifies restoration but can copy a large palette at every nesting level. This implementation keeps one current palette and incurs work only for edited names and requested exports. Its hash-table bound assumes ordinary expected dictionary performance.
