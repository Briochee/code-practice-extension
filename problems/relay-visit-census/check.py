import argparse
import importlib.util
import statistics
import sys
import time
import tracemalloc
from pathlib import Path


CASES = [
    (
        "Example 1: cycle and dead end",
        [1, 2, 1, 2, -1, 4],
        [3, 2, 0, 4, 5, 1],
        [(3, 0), (9, 5), (9, 4), (4, 0), (6, 6), (1, 0)],
    ),
    (
        "Example 2: self-link",
        [-1, 1, 1, 0],
        [0, 0, 7, 2],
        [(2, 2), (7, 7), (7, 0), (2, 0)],
    ),
    ("Empty network", [], [], []),
    ("Unvisited components", [-1, 2, 1], [4, 0, 0], [(4, 4), (0, 0), (0, 0)]),
    (
        "Cycle with several entry relays",
        [1, 2, 0, 0, 3, 1],
        [1, 2, 3, 4, 5, 6],
        [(21, 10), (21, 8), (21, 3), (9, 0), (5, 0), (6, 0)],
    ),
    (
        "Shared downstream path",
        [2, 2, 3, -1],
        [9, 0, 3, 4],
        [(9, 0), (0, 0), (12, 0), (16, 16)],
    ),
    (
        "Large counts",
        [2, 2, -1],
        [1_000_000_000] * 3,
        [(1_000_000_000, 0), (1_000_000_000, 0), (3_000_000_000, 3_000_000_000)],
    ),
]


def load_solution(path):
    spec = importlib.util.spec_from_file_location("candidate_solution", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"cannot load Python source from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise ValueError("solution must define a callable named solve")
    return module.solve


def run_cases(solve):
    passed = 0
    for name, links, counts, expected in CASES:
        next_relay = links.copy()
        launch_counts = counts.copy()
        try:
            actual = solve(next_relay, launch_counts)
            result_ok = actual == expected
        except Exception as error:
            print(f"FAIL {name}\n  expected: {expected!r}\n  actual: {error!r}")
            continue

        inputs_ok = next_relay == links and launch_counts == counts
        if result_ok and inputs_ok:
            passed += 1
            print(f"PASS {name}")
            continue

        print(f"FAIL {name}")
        if not result_ok:
            print(f"  expected: {expected!r}\n  actual: {actual!r}")
        if not inputs_ok:
            print(f"  expected inputs: {links!r}, {counts!r}")
            print(f"  actual inputs:   {next_relay!r}, {launch_counts!r}")

    print(f"{passed}/{len(CASES)} checks passed")
    return passed == len(CASES)


def benchmark_case(size):
    cycle_start = size // 2
    links = list(range(1, size)) + [cycle_start]
    counts = [1] * size
    expected = [(index + 1, 0) for index in range(cycle_start)]
    expected.append((size, cycle_start + 1))
    expected.extend([(size, 1)] * (size - cycle_start - 1))
    return links, counts, expected


def verify_benchmark_result(next_relay, launch_counts, result, links, counts, expected):
    for name, actual, target in (
        ("report", result, expected),
        ("next_relay", next_relay, links),
        ("launch_counts", launch_counts, counts),
    ):
        if not isinstance(actual, list) or len(actual) != len(target):
            raise ValueError(f"{name}: expected list of length {len(target)}, "
                             f"actual {type(actual).__name__}")
        for index, (observed, wanted) in enumerate(zip(actual, target)):
            if observed != wanted:
                raise ValueError(f"{name}[{index}]: expected {wanted!r}, actual {observed!r}")


def benchmark(solve):
    repeats = 3
    print("\nObserved performance (3 timing runs and 3 allocation runs per size)")
    print("Peak Python allocations include the returned report and exclude input setup.")
    print("These measurements are observations. Reason about your implementation to justify its complexity.")
    print(f"{'Relays':>8}  {'Median time (ms)':>16}  {'Peak Python allocations (KiB)':>29}")

    for size in (512, 2_048, 8_192):
        links, counts, expected = benchmark_case(size)
        elapsed_ms = []
        peaks = []

        for _ in range(repeats):
            next_relay, launch_counts = links.copy(), counts.copy()
            started = time.perf_counter_ns()
            result = solve(next_relay, launch_counts)
            elapsed_ms.append((time.perf_counter_ns() - started) / 1_000_000)
            verify_benchmark_result(next_relay, launch_counts, result, links, counts, expected)
            del result

        for _ in range(repeats):
            next_relay, launch_counts = links.copy(), counts.copy()
            tracemalloc.start()
            try:
                result = solve(next_relay, launch_counts)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            peaks.append(peak)
            verify_benchmark_result(next_relay, launch_counts, result, links, counts, expected)
            del result

        print(f"{size:8,}  {statistics.median(elapsed_ms):16.3f}  {max(peaks) / 1024:29.1f}")


def main():
    parser = argparse.ArgumentParser(description="Check a Relay Visit Census solution.")
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()

    try:
        solve = load_solution(args.solution.resolve())
    except Exception as error:
        print(f"FAIL loading solution: {error!r}")
        return 1

    if not run_cases(solve):
        return 1
    if args.benchmark:
        try:
            benchmark(solve)
        except Exception as error:
            print(f"FAIL benchmark: {error!r}")
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
