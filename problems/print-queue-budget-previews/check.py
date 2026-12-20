import argparse
import importlib.util
from pathlib import Path
from statistics import median
import sys
from time import perf_counter
import tracemalloc


CASES = [
    ("empty", [], []),
    ("no previews", [("submit", 1, 0), ("cancel", 1)], []),
    (
        "retained and renewed positions",
        [
            ("submit", 10, 4), ("submit", 20, 2), ("preview", 2),
            ("pause", 10), ("submit", 30, 0), ("preview", 2),
            ("resume", 10), ("preview", 4), ("cancel", 10),
            ("submit", 10, 1), ("preview", 2),
        ],
        [0, 2, 1, 2],
    ),
    (
        "zero pages and a blocking job",
        [
            ("preview", 0), ("submit", 1, 0), ("submit", 2, 1),
            ("submit", 3, 0), ("preview", 0), ("pause", 2), ("preview", 0),
        ],
        [0, 1, 2],
    ),
    (
        "cancel paused job and reuse ID",
        [
            ("submit", 1, 9), ("submit", 2, 2), ("pause", 1),
            ("cancel", 1), ("submit", 1, 0), ("preview", 1),
            ("preview", 2), ("cancel", 2), ("preview", 0),
        ],
        [0, 2, 1],
    ),
    (
        "all paused, resume out of order",
        [
            ("submit", 1, 4), ("submit", 2, 3), ("pause", 1),
            ("pause", 2), ("preview", 9), ("resume", 2),
            ("preview", 3), ("resume", 1), ("preview", 3), ("preview", 7),
        ],
        [0, 1, 0, 2],
    ),
    (
        "large page totals and repeat previews",
        [
            ("submit", 1, 10**9), ("submit", 2, 10**9),
            ("submit", 3, 10**9), ("submit", 4, 10**9),
            ("submit", 5, 10**9), ("preview", 10**9),
            ("preview", 10**9), ("preview", 10**9 - 1),
        ],
        [1, 1, 0],
    ),
    (
        "pause a zero-page job",
        [
            ("submit", 1, 0), ("submit", 2, 0), ("pause", 1),
            ("preview", 0), ("resume", 1), ("preview", 0),
        ],
        [1, 2],
    ),
]


def benchmark(solve):
    for groups in (1_000, 5_000, 25_000):
        operations = []
        for job in range(1, groups + 1):
            first = 3 * job
            operations.extend([
                ("submit", first, 0), ("submit", first + 1, 3),
                ("submit", first + 2, 0), ("pause", first + 1),
                ("preview", 0), ("resume", first + 1),
                ("preview", 3), ("cancel", first),
            ])

        elapsed = []
        for _ in range(3):
            trial = operations.copy()
            started = perf_counter()
            solve(trial)
            elapsed.append(perf_counter() - started)

        trial = operations.copy()
        tracemalloc.start()
        try:
            solve(trial)
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()

        print(
            f"{len(operations):>7,} operations | median {median(elapsed):.4f} s"
            f" | peak Python allocations {peak / 2**20:.2f} MiB"
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()

    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("candidate", args.solution)
    if spec is None or spec.loader is None:
        parser.error("Expected a Python solution file.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

    failed = 0
    for label, operations, expected in CASES:
        trial = operations.copy()
        try:
            actual = module.solve(trial)
        except Exception as error:
            print(f"FAIL {label}: expected {expected!r}, raised {error!r}")
            failed += 1
            continue
        if (
            type(actual) is not list
            or any(type(count) is not int for count in actual)
            or actual != expected
        ):
            print(f"FAIL {label}: expected {expected!r}, got {actual!r}")
            failed += 1
        elif trial != operations:
            print(f"FAIL {label}: expected input {operations!r}, got {trial!r}")
            failed += 1

    print(f"{len(CASES) - failed}/{len(CASES)} checks passed")
    if failed:
        return 1
    if args.benchmark:
        benchmark(module.solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
