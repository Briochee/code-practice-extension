import argparse
from copy import deepcopy
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
import tracemalloc


ZERO = [[0, 0], [0, 0]]
CASES = [
    ("handoff fee", [[0, 5], [8, 0], [0, 1]], [[0, 2], [4, 0]], (3, [0, 1, 1])),
    ("consecutive handoffs impossible", [[0, None], [None, 0], [0, None]], ZERO, None),
    ("tie on the final cue", [[0, None], [1, 1]], ZERO, (1, [0, 0])),
    ("empty rehearsal", [], ZERO, (0, [])),
    ("empty cue", [[0, 0], [None, None]], ZERO, None),
    ("single cue", [[None, 5, 5]], [[0] * 3 for _ in range(3)], (5, [1])),
    ("single desk", [[5], [0], [9]], [[0]], (14, [0, 0, 0])),
    ("final handoff", [[5, 0], [1, None]], [[0, 8], [2, 0]], (3, [1, 0])),
    ("handoffs with one boundary between them", [[0, None], [None, 0],
        [None, 0], [0, None]], [[0, 2], [7, 0]], (9, [0, 1, 1, 0])),
    ("global tie", [[1, 0], [0, 1]], [[0, 2], [2, 0]], (1, [0, 0])),
    ("wait for a cheaper handoff", [[0, None], [0, 2], [None, 0]], ZERO, (0, [0, 0, 1])),
    ("wide desk IDs", [[None] * 7 + [1_000_000]], [[0] * 8 for _ in range(8)],
        (1_000_000, [7])),
]


def check(solve):
    failures = 0
    for name, costs, fees, expected in CASES:
        inputs = deepcopy((costs, fees))
        try:
            actual = solve(*inputs)
        except Exception as error:
            print(f"FAIL {name}: expected {expected!r}, raised {error!r}")
            failures += 1
            continue
        if actual != expected:
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
            failures += 1
        elif inputs != (costs, fees):
            print(f"FAIL {name}: expected unchanged inputs {(costs, fees)!r}, got {inputs!r}")
            failures += 1
    print(f"{len(CASES) - failures}/{len(CASES)} checks passed")
    return failures == 0


def benchmark(solve):
    print("Measured separately: median elapsed time and median peak Python allocations")
    for size in (1_000, 5_000, 20_000):
        rng = Random(size)
        costs = [
            [rng.randrange(20)] + [None if rng.randrange(8) == 0 else rng.randrange(20)
                                    for _ in range(4)]
            for _ in range(size)
        ]
        fees = [[0 if a == b else rng.randrange(1, 10) for b in range(5)] for a in range(5)]
        timings = []
        peaks = []
        for _ in range(5):
            start = perf_counter()
            result = solve(costs, fees)
            timings.append(perf_counter() - start)
            del result
        for _ in range(3):
            tracemalloc.start()
            try:
                result = solve(costs, fees)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del result
        print(f"n={size:>6,}, d=5  {median(timings) * 1000:8.2f} ms"
              f"  {median(peaks) / 1024:9.1f} KiB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()

    path = args.solution.resolve()
    namespace = {"__name__": "submitted_solution", "__file__": str(path)}
    exec(compile(path.read_bytes(), str(path), "exec"), namespace)
    if not check(namespace["solve"]):
        return 1
    if args.benchmark:
        benchmark(namespace["solve"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
