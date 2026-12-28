import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


MOD = 1_000_000_007


def exhaustive_answer(corrections, band_a, band_b):
    if not corrections:
        return (0, 1)

    best = len(corrections) + 1
    count = 0
    for cuts in range(1 << (len(corrections) - 1)):
        batch = 0
        total = 0
        for index, correction in enumerate(corrections):
            total += correction
            if index + 1 < len(corrections) and not (cuts & (1 << index)):
                continue
            low, high = (band_a, band_b)[batch % 2]
            if not low <= total <= high:
                break
            batch += 1
            total = 0
        else:
            if batch < best:
                best, count = batch, 0
            if batch == best:
                count += 1
    return (-1, 0) if count == 0 else (best, count % MOD)


def cases():
    yield "two optimal plans", [2, -1, 2, 0, 2], (1, 2), (3, 4), (2, 2)
    yield "A must start", [3, 1], (1, 1), (3, 3), (-1, 0)
    yield "empty", [], (0, 0), (-2, 2), (0, 1)
    yield "ends at A", [1, 3, 1], (1, 1), (3, 3), (3, 1)
    yield "equal prefix totals", [1, 0, 0, 3], (1, 1), (3, 3), (2, 3)
    yield "overlap", [1, 1, 1], (1, 2), (1, 2), (2, 2)
    yield "zero total", [0, 0, 0], (0, 0), (0, 0), (1, 1)
    yield "signed totals", [-3, 1, 5], (-2, -2), (5, 5), (2, 1)
    yield "large prefix totals", [10**9] * 5, (10**9, 10**9), (10**9, 10**9), (5, 1)
    yield "count modulo", [1, 0, 3, 0] * 40, (1, 1), (3, 3), (80, pow(2, 79, MOD))

    rng = Random(87026)
    for index in range(220):
        corrections = [rng.randint(-3, 3) for _ in range(rng.randrange(10))]
        band_a = tuple(sorted((rng.randint(-5, 5), rng.randint(-5, 5))))
        band_b = tuple(sorted((rng.randint(-5, 5), rng.randint(-5, 5))))
        expected = exhaustive_answer(corrections, band_a, band_b)
        yield f"seeded case {index + 1}", corrections, band_a, band_b, expected


def load_solution(path):
    sys.dont_write_bytecode = True
    spec = spec_from_file_location("candidate_solution", path.resolve())
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.solve


def check(solve):
    count = 0
    failures = 0
    for name, corrections, band_a, band_b, expected in cases():
        count += 1
        candidate_input = corrections.copy()
        try:
            actual = solve(candidate_input, band_a, band_b)
        except Exception as error:
            failures += 1
            print(f"FAIL {name}: expected {expected!r}, raised {error!r}")
            continue
        if (type(actual) is not tuple or actual != expected
                or any(type(value) is not int for value in actual)):
            failures += 1
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
        elif candidate_input != corrections:
            failures += 1
            print(f"FAIL {name}: expected input {corrections!r}, got {candidate_input!r}")
    print(f"{count - failures}/{count} checks passed")
    return failures == 0


def benchmark(solve):
    print("Corrections | median elapsed (3 runs) | max peak Python allocations (3 runs)")
    for size in (2_400, 24_000, 99_996):
        corrections = [2, 0, -1, 3, 0, 1] * (size // 6)
        samples = []
        for _ in range(3):
            candidate_input = corrections.copy()
            start = perf_counter()
            solve(candidate_input, (1, 3), (2, 4))
            samples.append(perf_counter() - start)

        peaks = []
        for _ in range(3):
            candidate_input = corrections.copy()
            tracemalloc.start()
            try:
                solve(candidate_input, (1, 3), (2, 4))
                _, peak_bytes = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            peaks.append(peak_bytes)

        print(f"{size:>11,} | {median(samples):>20.3f} s | {max(peaks) / 2**20:.2f} MiB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution)
    except Exception as error:
        parser.exit(1, f"Could not load solve: {error}\n")
    if not check(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
