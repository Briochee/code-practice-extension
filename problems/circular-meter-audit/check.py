import argparse
import importlib.util
import random
import sys
import time
import tracemalloc
from pathlib import Path
from statistics import median


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("meter_candidate", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load Python file: {path}")

    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise ValueError("The solution file must define a callable solve")
    return module.solve


def direct_count(readings, low, high, target_delta, target_mask):
    counts = []
    for start in range(len(readings)):
        count = total = checksum = 0
        for length in range(1, high + 1):
            delta, mask = readings[(start + length - 1) % len(readings)]
            total += delta
            checksum ^= mask
            if length >= low and total == target_delta and checksum == target_mask:
                count += 1
        counts.append(count)
    return counts


def cases():
    yield "wraparound", [(3, 1), (-2, 2), (1, 3), (-1, 1)], (2, 4, 2, 0), [1, 0, 0, 1]
    yield "repeated checksums", [(0, 1)] * 4, (1, 4, 0, 0), [2, 2, 2, 2]
    yield "one reading misses", [(2, 7)], (1, 1, 2, 6), [0]
    yield "one reading matches", [(-2, 65535)], (1, 1, -2, 65535), [1]
    yield "duplicate windows at one start", [(1, 0), (-1, 0), (0, 0)], (1, 3, 0, 0), [2, 1, 2]
    yield "full turn only", [(4, 8), (-3, 9)], (2, 2, 1, 1), [1, 1]
    yield "high bits and large totals", [(10**9, 32768)] * 3, (1, 3, 3 * 10**9, 32768), [1, 1, 1]
    yield "no empty window", [(1, 0), (1, 0)], (1, 2, 0, 0), [0, 0]

    rng = random.Random(38171)
    for number in range(1, 101):
        size = rng.randint(1, 20)
        readings = [(rng.randint(-3, 3), rng.randrange(8)) for _ in range(size)]
        low = rng.randint(1, size)
        high = rng.randint(low, size)
        start = rng.randrange(size)
        length = rng.randint(low, high)
        total = checksum = 0
        for offset in range(length):
            delta, mask = readings[(start + offset) % size]
            total += delta
            checksum ^= mask
        args = (low, high, total, checksum)
        yield f"seeded case {number}", readings, args, direct_count(readings, *args)


def check(solve):
    passed = failed = 0
    for name, readings, args, expected in cases():
        original = readings.copy()
        try:
            actual = solve(readings, *args)
        except Exception as exc:
            failed += 1
            if failed <= 8:
                print(f"FAIL {name}: expected {expected!r}, got {type(exc).__name__}: {exc}")
        else:
            correct_type = type(actual) is list and all(type(value) is int for value in actual)
            if correct_type and actual == expected and readings == original:
                passed += 1
                continue
            failed += 1
            if failed <= 8:
                print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
                if not correct_type:
                    print("  Expected a list of integers.")
                if readings != original:
                    print(f"  Expected unchanged input {original!r}, got {readings!r}")
    if failed > 8:
        print(f"Suppressed details for {failed - 8} additional failures.")
    print(f"{'PASS' if not failed else 'FAIL'}: {passed} passed, {failed} failed")
    return failed == 0


def benchmark(solve):
    print("Observed performance (median of 3 runs per measurement)")
    print("Peak Python allocations include the result and exclude the prepared input.")
    print("Timing and allocation tracking use separate runs.")
    print("Reason about your implementation to establish its complexity.")
    for size in (2_000, 20_000, 200_000):
        rng = random.Random(70291)
        base = [(rng.randint(-12, 12), rng.randrange(256)) for _ in range(size)]
        for low, high in ((size // 4, size // 2), (size - 3, size)):
            args = (low, high, 0, 0)
            elapsed_samples = []
            peak_samples = []
            for _ in range(3):
                readings = base.copy()
                start = time.perf_counter()
                result = solve(readings, *args)
                elapsed_samples.append(time.perf_counter() - start)
                del result
            for _ in range(3):
                readings = base.copy()
                tracemalloc.start()
                try:
                    result = solve(readings, *args)
                    peak_samples.append(tracemalloc.get_traced_memory()[1])
                finally:
                    tracemalloc.stop()
                del result
            print(
                f"n={size:>7,}  w={high - low + 1:>6,}  "
                f"{median(elapsed_samples) * 1_000:>9.3f} ms  "
                f"{median(peak_samples) / 1024:>10,.1f} KiB peak"
            )


def main():
    parser = argparse.ArgumentParser(description="Check a Circular Meter Audit solution.")
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_candidate(args.solution.resolve())
    except Exception as exc:
        print(f"FAIL loading solution: {type(exc).__name__}: {exc}")
        return 1
    if not check(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    sys.exit(main())
