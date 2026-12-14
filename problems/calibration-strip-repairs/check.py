import argparse
from importlib.util import module_from_spec, spec_from_file_location
import random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def load_solution(path):
    spec = spec_from_file_location("candidate_solution", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"cannot import {path}")
    sys.dont_write_bytecode = True
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise ValueError("expected a callable named solve")
    return module.solve


def oracle(readings, step, low, high):
    count = 0
    for length in range(low, high + 1):
        for left in range(len(readings) - length + 1):
            right = left + length
            for delta in (step, -step):
                shifted = readings[:]
                for i in range(left, right):
                    shifted[i] += delta
                if all(a <= b for a, b in zip(shifted, shifted[1:])):
                    count += 1
                    break
    return count


def cases():
    yield "sorted with ties", ([1, 1, 1, 4], 2, 1, 2), 6
    yield "repair either side", ([1, 5, 3, 7], 2, 1, 2), 4
    yield "one reading", ([9], 4, 1, 1), 1
    yield "two drops", ([4, 2, 0], 2, 1, 2), 0
    yield "step too small", ([3, 0], 2, 1, 2), 0
    yield "whole plateau", ([0, 0, 0], 1, 3, 3), 1
    yield "whole strip with a drop", ([2, 1], 1, 2, 2), 0
    yield "extreme values", ([10**9, -10**9], 10**9, 1, 1), 0
    yield "count beyond 32 bits", (list(range(200_000)), 1, 1, 200_000), 20_000_100_000

    rng = random.Random(2881)
    for i in range(180):
        n = rng.randint(1, 12)
        readings = [rng.randint(-6, 6) for _ in range(n)]
        if i % 3 == 0:
            readings.sort()
        elif i % 3 == 1:
            readings.sort()
            j = rng.randrange(n)
            readings[j] += rng.choice((-3, 3))
        low = rng.randint(1, n)
        args = (readings, rng.randint(1, 8), low, rng.randint(low, n))
        yield f"seeded case {i}", args, oracle(*args)


def benchmark(solve):
    print("Observed performance (three runs per metric and input)")
    for n in (10_000, 50_000, 200_000):
        readings = [3 * (i // 3) for i in range(n)]
        args = (readings, 2, n // 4, n // 2)
        times = []
        peaks = []
        for _ in range(3):
            start = perf_counter()
            solve(*args)
            times.append(perf_counter() - start)
        for _ in range(3):
            tracemalloc.start()
            try:
                solve(*args)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
        print(f"n={n:,}: {median(times) * 1000:.2f} ms median, "
              f"{median(peaks):,.0f} bytes median peak Python allocations")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution)
    except Exception as exc:
        print(f"Could not load solution: {type(exc).__name__}: {exc}")
        return 1

    count = 0
    for name, (readings, step, low, high), expected in cases():
        original = readings[:]
        try:
            actual = solve(readings, step, low, high)
        except Exception as exc:
            print(f"{name}: expected {expected}, raised {type(exc).__name__}: {exc}")
            return 1
        if type(actual) is not int or actual != expected:
            print(f"{name}: expected {expected}, got {actual!r}")
            return 1
        if readings != original:
            i = next((i for i, (a, b) in enumerate(zip(original, readings))
                      if a != b), None)
            change = (f"length {len(readings)}" if i is None
                      else f"index {i} changed from {original[i]} to {readings[i]}")
            print(f"{name}: expected unchanged readings, got {change}")
            return 1
        count += 1
    print(f"Passed {count} cases")
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
