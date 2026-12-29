import argparse
import importlib.util
import random
import sys
import tracemalloc
from pathlib import Path
from statistics import median
from time import perf_counter


def expected_by_walks(successors, routes):
    paths = []
    visits = [0] * len(successors)
    for start, _ in routes:
        path = []
        while start != -1:
            path.append(start)
            visits[start] += 1
            start = successors[start]
        paths.append(path)
    return [
        next((reel for reel in path if visits[reel] >= quota), -1)
        for path, (_, quota) in zip(paths, routes)
    ]


def cases():
    yield "merged tails", [3, 3, 4, 4, 5, -1], [
        (0, 2), (1, 4), (2, 1), (3, 3), (5, 5), (0, 6),
    ], [0, 3, 2, 3, 5, 5]
    yield "separate tails and identical routes", [1, -1, -1], [
        (0, 2), (2, 1), (-1, 1), (2, 1),
    ], [-1, 2, -1, 2]
    yield "no reels", [], [(-1, 1), (-1, 3)], [-1, -1]
    yield "no routes", [-1, 0, 0], [], []
    yield "one reel and an impossible quota", [-1], [
        (0, 2), (0, 3), (-1, 1),
    ], [0, -1, -1]
    yield "equal counts choose the earliest visit", [-1, 0, 1, 2], [
        (3, 2), (3, 2), (2, 3),
    ], [3, 3, 2]

    rng = random.Random(107)
    for number in range(240):
        size = rng.randrange(26)
        order = rng.sample(range(size), size)
        successors = [-1] * size
        for index, reel in enumerate(order):
            if index + 1 < size and rng.randrange(4):
                successors[reel] = order[rng.randrange(index + 1, size)]
        route_count = rng.randrange(36)
        routes = [
            (rng.randrange(-1, size), rng.randint(1, route_count + 3))
            for _ in range(route_count)
        ]
        yield f"generated {number}", successors, routes, expected_by_walks(successors, routes)


def benchmark(solve):
    for size in (2_000, 20_000, 200_000):
        successors = list(range(1, size)) + [-1]
        quota_limit = min(size + 1, 200_000)
        routes = [(reel, 1 + (reel * 33_331) % quota_limit) for reel in range(size)]
        expected = [
            max(reel, quota - 1) if quota <= size else -1
            for reel, quota in routes
        ]
        elapsed = []
        for _ in range(3):
            start = perf_counter()
            actual = solve(successors, routes)
            elapsed.append(perf_counter() - start)
            if actual != expected:
                raise AssertionError(f"N=R={size}: benchmark result differs from expected")
            del actual

        peaks = []
        for _ in range(3):
            tracemalloc.start()
            try:
                actual = solve(successors, routes)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            if actual != expected:
                raise AssertionError(f"N=R={size}: allocation pass result differs from expected")
            del actual
        print(
            f"N=R={size:>7,}  median elapsed {median(elapsed):.6f} s  "
            f"peak Python allocations {max(peaks) / 2**20:.2f} MiB",
            flush=True,
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()

    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("candidate", args.solution)
    if spec is None or spec.loader is None:
        parser.error("pass a Python file to --solution")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    solve = getattr(module, "solve", None)
    if not callable(solve):
        parser.error("solution must define a callable solve")

    passed = 0
    for name, successors, routes, expected in cases():
        original_successors = successors.copy()
        original_routes = routes.copy()
        try:
            actual = solve(successors, routes)
        except Exception as error:
            print(f"FAIL {name}: expected {expected!r}, raised {error!r}")
            return 1
        if (
            type(actual) is not list
            or any(type(reel) is not int for reel in actual)
            or actual != expected
        ):
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
            return 1
        if successors != original_successors or routes != original_routes:
            print(f"FAIL {name}: inputs changed")
            print(f"  successors: expected {original_successors!r}, got {successors!r}")
            print(f"  routes: expected {original_routes!r}, got {routes!r}")
            return 1
        passed += 1
    print(f"Passed {passed} correctness checks.", flush=True)
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
