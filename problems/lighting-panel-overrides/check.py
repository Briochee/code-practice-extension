import argparse
import importlib.util
import itertools
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path


def exhaustive(preferences, operations):
    current = preferences.copy()
    feasible = list(itertools.product(range(2), repeat=len(current)))
    results = []
    for kind, a, b, value in operations:
        accepted = True
        if kind == "wire":
            remaining = [bits for bits in feasible if bits[a] ^ bits[b] == value]
            accepted = bool(remaining)
            if accepted:
                feasible = remaining
        else:
            current[a] = (b, value)

        costs = [
            sum(penalty for bit, (position, penalty) in zip(bits, current)
                if bit != position)
            for bits in feasible
        ]
        minimum = min(costs)
        winners = costs.count(minimum)
        assert winners & (winners - 1) == 0
        results.append((accepted, minimum, winners.bit_length() - 1))
    return results


def cases():
    yield (
        "example 1", [(0, 2), (0, 2), (1, 5)],
        [("wire", 0, 1, 1), ("wire", 1, 2, 0), ("prefer", 0, 1, 8),
         ("wire", 0, 2, 0), ("prefer", 2, 0, 0)],
        [(True, 2, 1), (True, 2, 0), (True, 5, 0), (False, 5, 0), (True, 0, 0)],
    )
    yield (
        "example 2", [(1, 0)],
        [("wire", 0, 0, 1), ("wire", 0, 0, 0), ("prefer", 0, 0, 9)],
        [(False, 0, 1), (True, 0, 1), (True, 0, 0)],
    )
    yield "no operations", [(0, 8)], [], []

    preferences = [(0, 10**9)] * 6
    operations = [
        ("wire", 0, 1, 1), ("wire", 2, 3, 1), ("wire", 4, 5, 1),
        ("wire", 3, 0, 0), ("wire", 1, 2, 0), ("wire", 1, 2, 1),
        ("prefer", 5, 0, 0), ("wire", 4, 0, 1), ("prefer", 3, 1, 0),
    ]
    yield "large penalties and repeated rules", preferences, operations, exhaustive(
        preferences, operations
    )

    rng = random.Random(4521)
    for trial in range(120):
        n = rng.randint(1, 8)
        preferences = [(rng.randrange(2), rng.randrange(5)) for _ in range(n)]
        operations = []
        for _ in range(22):
            if rng.randrange(3):
                operations.append(("wire", rng.randrange(n), rng.randrange(n), rng.randrange(2)))
            else:
                operations.append(("prefer", rng.randrange(n), rng.randrange(2), rng.randrange(5)))
        yield f"seeded case {trial}", preferences, operations, exhaustive(preferences, operations)


def checks(solve):
    failures = 0
    total = 0
    for label, preferences, operations, expected in cases():
        total += 1
        original_preferences = preferences.copy()
        original_operations = operations.copy()
        try:
            actual = solve(preferences, operations)
        except Exception as error:
            print(f"FAIL {label}: expected {expected!r}, raised {error!r}")
            failures += 1
            continue

        correct_types = isinstance(actual, list) and all(
            type(row) is tuple and len(row) == 3
            and type(row[0]) is bool and type(row[1]) is int and type(row[2]) is int
            for row in actual
        )
        if actual != expected or not correct_types:
            print(f"FAIL {label}: expected {expected!r}, got {actual!r}")
            failures += 1
        elif preferences != original_preferences or operations != original_operations:
            print(f"FAIL {label}: expected both inputs unchanged, got {preferences!r}, {operations!r}")
            failures += 1
    print(f"{total - failures}/{total} checks passed")
    return failures == 0


def workload(n):
    rng = random.Random(918)
    preferences = [(rng.randrange(2), rng.randrange(100)) for _ in range(n)]
    order = list(range(n))
    rng.shuffle(order)
    operations = []
    for i in range(1, n):
        operations.append(("wire", order[i], order[(i - 1) // 2], rng.randrange(2)))
        if i % 3 == 0:
            operations.append(("prefer", rng.randrange(n), rng.randrange(2), rng.randrange(100)))
        if i % 3 == 1:
            operations.append(("wire", order[i], order[rng.randrange(i + 1)], rng.randrange(2)))
    return preferences, operations


def benchmark(solve):
    for n in (3_000, 30_000, 120_000):
        preferences, operations = workload(n)
        elapsed = []
        peaks = []
        for _ in range(3):
            inputs = preferences.copy(), operations.copy()
            start = time.perf_counter()
            result = solve(*inputs)
            elapsed.append(time.perf_counter() - start)
            del result
        for _ in range(3):
            inputs = preferences.copy(), operations.copy()
            tracemalloc.start()
            try:
                result = solve(*inputs)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del result
        print(f"n={n:>7,} q={len(operations):>7,} "
              f"median {statistics.median(elapsed) * 1000:>8.2f} ms | "
              f"median peak {statistics.median(peaks) / 1024**2:>6.2f} MiB "
              "(includes returned list)")


def main():
    parser = argparse.ArgumentParser(description="Check Lighting Panel Overrides")
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        sys.dont_write_bytecode = True
        spec = importlib.util.spec_from_file_location("candidate", args.solution.resolve())
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        solve = module.solve
    except Exception as error:
        print(f"Could not load solve from {args.solution}: {error}")
        return 1

    if not checks(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    sys.exit(main())
