import argparse
import importlib.util
import random
import statistics
import sys
import tracemalloc
from pathlib import Path
from time import perf_counter


def cases():
    yield (
        "example 1",
        [(7, 2, 1, 120), (7, 6, 9, 170), (7, 2, 8, 110),
         (7, 6, 12, None), (7, 10, 7, 200), (7, 6, 9, 175)],
        [(7, 8, 7), (7, 8, 8), (7, 8, 9), (7, 8, 12), (7, 10, 7), (8, 10, 12)],
        [120, 110, 175, None, 200, None],
    )
    yield "example 2", [(0, 0, 1, None), (0, 0, 1, 0)], [
        (0, 0, 0), (0, 0, 1), (0, 0, 1)
    ], [None, 0, 0]
    yield "both empty", [], [], []
    yield "no revisions", [], [(0, 0, 0)], [None]
    yield "no queries", [(0, 0, 0, 1)], [], []
    yield "other lane and range limits", [(1, 0, 0, 9), (2, 10**9, 0, 10**9)], [
        (2, 10**9 - 1, 10**9), (2, 10**9, 0), (3, 10**9, 10**9), (1, 0, 0)
    ], [None, 10**9, None, 9]
    yield "suspension and reopening", [
        (1, 2, 7, 900), (1, 5, 8, None), (1, 5, 9, 500), (1, 5, 8, None),
        (1, 6, 9, None)
    ], [(1, 6, 9), (1, 5, 9), (1, 5, 8), (1, 4, 9), (1, 6, 7)], [
        None, 500, None, 900, 900
    ]

    rng = random.Random(619)
    for number in range(100):
        revisions = [
            (rng.randrange(4), rng.randrange(9), rng.randrange(9),
             rng.choice((None, 0, 10, 20, 30)))
            for _ in range(rng.randrange(60))
        ]
        queries = [
            (rng.randrange(5), rng.randrange(10), rng.randrange(10))
            for _ in range(rng.randrange(25))
        ]
        expected = []
        for lane, shipped, known in queries:
            matches = [
                (effective, published, index, rate)
                for index, (other_lane, effective, published, rate) in enumerate(revisions)
                if other_lane == lane and effective <= shipped and published <= known
            ]
            expected.append(max(matches)[3] if matches else None)
        yield f"seeded audit {number + 1}", revisions, queries, expected


def load_solution(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.path.insert(0, str(Path(path).resolve().parent))
    spec.loader.exec_module(module)
    return module.solve


def check(solve):
    passed = total = 0
    for name, revisions, queries, expected in cases():
        total += 1
        original_revisions, original_queries = revisions.copy(), queries.copy()
        try:
            actual = solve(revisions, queries)
        except Exception as error:
            actual = f"{type(error).__name__}: {error}"

        if revisions != original_revisions or queries != original_queries:
            print(f"FAIL {name} (input mutation)")
            print(f"  expected inputs: {original_revisions!r}, {original_queries!r}")
            print(f"  actual inputs:   {revisions!r}, {queries!r}")
        elif (
            type(actual) is not list
            or actual != expected
            or any(value is not None and type(value) is not int for value in actual)
        ):
            print(f"FAIL {name}\n  expected: {expected!r}\n  actual:   {actual!r}")
        else:
            passed += 1
    print(f"{'PASS' if passed == total else 'FAIL'} {passed}/{total} checks")
    return passed == total


def benchmark(solve):
    print("Observed performance (five timing runs and three allocation runs per size).")
    print("Median solve time and maximum traced Python allocations, including output.")
    print("Input construction and copying are outside both measurements.")
    print("Reason about the implementation to verify the complexity target.")
    for size in (2_000, 20_000, 200_000):
        rng = random.Random(241)
        date_count = size // 8
        revisions = [
            (rng.randrange(8), rng.randrange(date_count), rng.randrange(date_count),
             None if i % 7 == 0 else i)
            for i in range(size)
        ]
        queries = [
            (rng.randrange(9), rng.randrange(date_count), rng.randrange(date_count))
            for _ in range(size)
        ]

        elapsed = []
        for _ in range(5):
            args = revisions.copy(), queries.copy()
            start = perf_counter()
            result = solve(*args)
            elapsed.append(perf_counter() - start)
            del result

        peaks = []
        for _ in range(3):
            args = revisions.copy(), queries.copy()
            tracemalloc.start()
            try:
                result = solve(*args)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del result

        print(f"R=Q={size:>7,}  {statistics.median(elapsed) * 1_000:>9.2f} ms"
              f"  {max(peaks) / 1_048_576:>8.2f} MiB", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution)
    except Exception as error:
        parser.exit(1, f"FAIL loading solve: {type(error).__name__}: {error}\n")
    if not check(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
