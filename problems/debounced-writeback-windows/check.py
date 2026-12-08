"""Run the public examples, edge checks, and optional benchmark."""
import argparse
from copy import deepcopy
import importlib.util
from pathlib import Path
from statistics import median
import sys
from time import perf_counter
import tracemalloc


CASES = [
    (
        "example 1",
        [[0, "touch", "A"], [2, "touch", "A"], [2, "touch", "B"],
         [4, "touch", "A"], [5, "cancel", "A"], [5, "touch", "B"]],
        3, 5, [[5, "A", 3], [5, "B", 1], [8, "B", 1]],
    ),
    (
        "example 2",
        [[0, "cancel", "x"], [1, "touch", "x"], [1, "touch", "x"],
         [2, "cancel", "x"]],
        5, 2, [],
    ),
    ("empty input", [], 1, 1, []),
    (
        "quiet and maximum age tie goes in the age group",
        [[0, "touch", "z"], [1, "touch", "a"], [1, "touch", "b"],
         [1, "touch", "z"]],
        2, 3, [[3, "z", 2], [3, "a", 1], [3, "b", 1]],
    ),
    (
        "quiet ties use latest touch order",
        [[0, "touch", "a"], [1, "touch", "z"], [1, "touch", "a"]],
        2, 10, [[3, "z", 1], [3, "a", 2]],
    ),
    (
        "age ties use opening order",
        [[0, "touch", "z"], [0, "touch", "a"], [1, "touch", "z"]],
        5, 2, [[2, "z", 2], [2, "a", 1]],
    ),
    (
        "stale deadlines from same-timestamp cancel and reopen",
        [[0, "touch", "b"], [0, "touch", "a"], [0, "cancel", "b"],
         [0, "touch", "b"]],
        9, 2, [[2, "a", 1], [2, "b", 1]],
    ),
    (
        "stale quiet deadline from a refresh",
        [[0, "touch", "y"], [2, "touch", "y"], [3, "touch", "y"]],
        3, 10, [[6, "y", 3]],
    ),
    (
        "events at the deadline and a long gap",
        [[0, "touch", "x"], [1, "touch", "x"], [1, "cancel", "x"],
         [10**12, "touch", "x"], [10**12, "touch", "X"]],
        1, 10**12, [[1, "x", 1], [10**12 + 1, "x", 1], [10**12 + 1, "X", 1]],
    ),
    (
        "writes during a gap retain their due times",
        [[0, "touch", "z"], [1, "touch", "a"], [20, "touch", "z"]],
        3, 8, [[3, "z", 1], [4, "a", 1], [23, "z", 1]],
    ),
]


def load_solution(path):
    spec = importlib.util.spec_from_file_location("candidate_solution", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Could not load Python source from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    solve = getattr(module, "solve", None)
    if not callable(solve):
        raise ValueError("The solution must define a callable solve.")
    return solve


def check(solve):
    passed = 0
    for name, events, quiet_ms, max_age_ms, expected in CASES:
        candidate_input = deepcopy(events)
        try:
            actual = solve(candidate_input, quiet_ms, max_age_ms)
            matches = (
                type(actual) is list
                and all(
                    type(row) is list
                    and len(row) == 3
                    and type(row[0]) is int
                    and type(row[1]) is str
                    and type(row[2]) is int
                    for row in actual
                )
                and actual == expected
            )
            if matches and candidate_input == events:
                print(f"PASS {name}")
                passed += 1
                continue
        except Exception as error:
            actual = f"{type(error).__name__}: {error}"

        print(f"FAIL {name}\n  expected: {expected!r}\n  actual:   {actual!r}")
        if candidate_input != events:
            print(f"  expected input: {events!r}\n  actual input:   {candidate_input!r}")

    print(f"{passed}/{len(CASES)} checks passed.")
    return passed == len(CASES)


def benchmark(solve):
    print("Observed performance (median of 5 timing runs and 5 allocation runs).")
    print("Reason about your implementation to establish its complexity.")
    for size in (2_000, 20_000, 200_000):
        key_count = size // 8
        events = [
            [index // 32, "cancel" if index % 9 == 0 else "touch",
             f"key-{(index * 37) % key_count}"]
            for index in range(size)
        ]
        elapsed = []
        peaks = []
        for _ in range(5):
            candidate_input = deepcopy(events)
            start = perf_counter()
            result = solve(candidate_input, 500, 1100)
            elapsed.append(perf_counter() - start)
            del result

        for _ in range(5):
            candidate_input = deepcopy(events)
            tracemalloc.start()
            try:
                result = solve(candidate_input, 500, 1100)
                peaks.append(tracemalloc.get_traced_memory()[1])
                del result
            finally:
                tracemalloc.stop()

        print(
            f"{size:>7,} events  {median(elapsed) * 1_000:>9.2f} ms  "
            f"{median(peaks) / 1024:>9.1f} KiB peak Python allocations"
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution.resolve())
    except Exception as error:
        parser.exit(1, f"FAIL loading solution: {type(error).__name__}: {error}\n")

    if not check(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
