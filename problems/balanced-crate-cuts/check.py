import argparse
from collections import Counter
import gc
import importlib.util
from pathlib import Path
import random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def load_solution(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("candidate_solution", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load Python solution at {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise ValueError(f"No callable solve in {path}")
    return module.solve


def enumerate_cuts(codes, quota):
    results = []
    for cut in range(1, len(codes)):
        left = Counter(codes[:cut])
        right = Counter(codes[cut:])
        shared = left.keys() & right.keys()
        if len(shared) >= quota and all(
            abs(left[code] - right[code]) <= 1 for code in shared
        ):
            results.append((cut, len(shared)))
    return results


def cases():
    yield "neighboring cuts", [10, 20, 10, 30, 10, 20, 10], 1, [(3, 2), (4, 2)]
    yield "zero quota", [4, 4, 8], 0, [(1, 1), (2, 0)]
    yield "one crate", [7], 0, []
    yield "empty lane", [], 0, []
    yield "quota too high", [1, 1, 2, 2], 2, []
    yield "even count", [6] * 6, 1, [(3, 1)]
    yield "odd count", [6] * 5, 1, [(2, 1), (3, 1)]
    yield "exclusive groups", [2, 2, 2, 2, 9, 9, 9, 9], 0, [
        (2, 1), (4, 0), (6, 1)
    ]
    yield "distinct shared codes", [0, 10**9, 0, 10**9], 2, [(2, 2)]
    yield "all exclusive", [3, 1, 7, 5], 0, [(1, 0), (2, 0), (3, 0)]

    rng = random.Random(41802)
    for index in range(250):
        alphabet = rng.randrange(1, 10)
        codes = [rng.randrange(alphabet) for _ in range(rng.randrange(36))]
        quota = rng.randrange(alphabet + 2)
        yield f"seeded case {index + 1}", codes, quota, enumerate_cuts(codes, quota)


def check(solve):
    count = 0
    for name, codes, quota, expected in cases():
        count += 1
        supplied = codes.copy()
        try:
            actual = solve(supplied, quota)
        except Exception as error:
            raise AssertionError(
                f"{name}: codes={codes}, min_shared={quota}\n"
                f"Expected {expected!r}\n"
                f"Actual exception: {type(error).__name__}: {error}"
            ) from error
        if supplied != codes:
            raise AssertionError(
                f"{name}: expected unchanged codes {codes!r}, got {supplied!r}"
            )
        if type(actual) is not list or any(
            type(pair) is not tuple
            or len(pair) != 2
            or any(type(value) is not int for value in pair)
            for pair in actual
        ) or actual != expected:
            raise AssertionError(
                f"{name}: codes={codes}, min_shared={quota}\n"
                f"Expected {expected!r}\nActual   {actual!r}"
            )
    print(f"{count} correctness checks passed.")


def benchmark_input(size):
    # Each block uses fresh codes with a mix of even and odd multiplicities.
    block = [0, 1, 0, 1, 1, 0, 1, 0, 2, 1]
    return [10 * (i // len(block)) + block[i % len(block)] for i in range(size)]


def benchmark(solve):
    print("n       median time (ms)   median peak Python allocations (MiB)")
    for size in (5_000, 50_000, 200_000):
        codes = benchmark_input(size)
        elapsed = []
        for _ in range(5):
            supplied = codes.copy()
            gc.collect()
            start = perf_counter()
            result = solve(supplied, 1)
            elapsed.append((perf_counter() - start) * 1_000)
            del result

        peaks = []
        for _ in range(3):
            supplied = codes.copy()
            gc.collect()
            tracemalloc.start()
            try:
                result = solve(supplied, 1)
                peaks.append(tracemalloc.get_traced_memory()[1] / (1024 * 1024))
            finally:
                tracemalloc.stop()
            del result

        print(f"{size:>7,d} {median(elapsed):>16.3f} {median(peaks):>35.2f}")


def main():
    parser = argparse.ArgumentParser(description="Check Balanced Crate Cuts.")
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution.resolve(strict=True))
        check(solve)
        if args.benchmark:
            benchmark(solve)
    except Exception as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
