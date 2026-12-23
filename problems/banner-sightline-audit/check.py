import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def small_case_expected(banners):
    expected = []
    for index, (height, crew) in enumerate(banners):
        qualifying = [
            other
            for other, (other_height, other_crew) in enumerate(banners)
            if other_height >= height and other_crew != crew
        ]
        left = max((other for other in qualifying if other < index), default=-1)
        right = min((other for other in qualifying if other > index), default=-1)
        expected.append((left, right))
    return expected


def cases():
    yield (
        "worked example",
        [(6, 0), (5, 1), (8, 1), (5, 2), (8, 0)],
        [(-1, 2), (0, 3), (-1, 4), (2, 4), (2, -1)],
    )
    yield "one crew", [(9, 4), (2, 4), (9, 4)], [(-1, -1)] * 3
    yield "empty rail", [], []
    yield "one banner", [(1, 0)], [(-1, -1)]
    yield (
        "all heights equal",
        [(7, 0), (7, 0), (7, 1), (7, 1), (7, 0)],
        [(-1, 2), (-1, 2), (1, 4), (1, 4), (3, -1)],
    )
    yield (
        "closer qualifies before taller",
        [(10**9, 10**9), (3, 0), (2, 1), (3, 2), (10**9, 10**9)],
        [(-1, -1), (0, 3), (1, 3), (1, 4), (-1, -1)],
    )
    rng = Random(4109)
    for trial in range(240):
        height_limit = rng.choice((1, 4, 20, 10**9))
        crew_limit = rng.choice((1, 2, 5, 10**9))
        banners = [
            (rng.randint(1, height_limit), rng.randrange(crew_limit))
            for _ in range(rng.randrange(1, 55))
        ]
        yield f"generated rail {trial}", banners, small_case_expected(banners)


def run_checks(solve):
    count = 0
    for name, banners, expected in cases():
        original = banners.copy()
        try:
            actual = solve(banners)
        except Exception as exc:
            print(f"FAIL {name}\n  expected {expected!r}\n  raised {exc!r}")
            return False
        if banners != original:
            print(f"FAIL {name} changed its input")
            print(f"  expected input {original!r}\n  actual input   {banners!r}")
            return False
        if actual != expected:
            print(f"FAIL {name}\n  input    {banners!r}")
            print(f"  expected {expected!r}\n  actual   {actual!r}")
            return False
        count += 1
    print(f"Passed {count} correctness cases.")
    return True


def benchmark(solve):
    print("Median of three timing passes and three separate allocation passes.")
    print("Peak Python allocations include the result and exclude the input.")
    for size in (5_000, 40_000, 200_000):
        # Heights increase strictly. Each crew occupies one contiguous block.
        block_size = 251
        banners = [(index + 1, index // block_size) for index in range(size)]
        expected = []
        for index in range(size):
            next_block = (index // block_size + 1) * block_size
            expected.append((-1, next_block if next_block < size else -1))
        timings = []
        allocation_peaks = []
        for _ in range(3):
            start = perf_counter()
            actual = solve(banners)
            timings.append(perf_counter() - start)
            if actual != expected:
                report_benchmark_failure(size, expected, actual)
                return False
            del actual
        for _ in range(3):
            tracemalloc.start()
            try:
                actual = solve(banners)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            if actual != expected:
                report_benchmark_failure(size, expected, actual)
                return False
            del actual
            allocation_peaks.append(peak)
        print(f"n={size:>7,}  {median(timings):.3f} s"
              f"  {median(allocation_peaks) / 1024**2:.2f} MiB")
    return True


def report_benchmark_failure(size, expected, actual):
    if isinstance(actual, list) and len(actual) == size:
        for index, (wanted, received) in enumerate(zip(expected, actual)):
            if wanted != received:
                print(f"FAIL benchmark n={size}, banner {index}: "
                      f"expected {wanted!r}, actual {received!r}")
                return
    print(f"FAIL benchmark n={size}: expected a list of {size} pairs, "
          f"actual {repr(actual)[:120]}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    try:
        spec = spec_from_file_location("candidate", args.solution)
        if spec is None or spec.loader is None:
            raise ValueError(f"cannot load {args.solution}")
        module = module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        solve = module.solve
        if not callable(solve):
            raise TypeError("solve must be callable")
    except Exception as exc:
        print(f"Could not load solve: {exc}")
        return 1
    if not run_checks(solve):
        return 1
    if args.benchmark and not benchmark(solve):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
