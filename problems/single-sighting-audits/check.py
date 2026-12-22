import argparse
import importlib.util
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def expected_by_scan(sightings, audits):
    results = []
    for left, right in audits:
        scores_by_tag = {}
        for tag, score in sightings[left:right]:
            scores_by_tag.setdefault(tag, []).append(score)
        singles = doubles = adjustment = 0
        for scores in scores_by_tag.values():
            if len(scores) == 1:
                singles += 1
                adjustment += scores[0]
            elif len(scores) == 2:
                doubles += 1
                adjustment += scores[1] - scores[0]
        results.append((singles, doubles, adjustment))
    return results


def test_cases():
    yield (
        "example 1",
        [(4, 8), (9, -3), (4, 5), (4, -2), (9, 6)],
        [(0, 5), (1, 4), (0, 3), (0, 5)],
        [(0, 1, 9), (1, 1, -10), (1, 1, -6), (0, 1, 9)],
    )
    yield "example 2", [], [(0, 0), (0, 0)], [(0, 0, 0)] * 2
    yield "no audits", [(1, 8)], [], []
    yield "empty slices", [(1, -3)], [(1, 1), (0, 0)], [(0, 0, 0)] * 2
    yield (
        "repeated corrections",
        [(0, 10**9), (0, -10**9), (0, 0), (0, 0)],
        [(2, 4), (0, 4), (1, 3), (0, 2), (1, 2)],
        [(0, 1, 0), (0, 0, 0), (0, 1, 10**9), (0, 1, -2 * 10**9), (1, 0, -10**9)],
    )
    rng = Random(273)
    for index in range(150):
        size = rng.randrange(31)
        sightings = [(rng.randrange(8), rng.randint(-9, 9)) for _ in range(size)]
        audits = [tuple(sorted(rng.choices(range(size + 1), k=2))) for _ in range(35)]
        yield f"seeded case {index + 1}", sightings, audits, expected_by_scan(sightings, audits)


def run_checks(solve):
    passed = 0
    for name, sightings, audits, expected in test_cases():
        original_sightings, original_audits = sightings.copy(), audits.copy()
        try:
            actual = solve(sightings, audits)
        except Exception as error:
            print(f"FAIL {name}: expected {expected!r}, raised {error!r}")
            return False
        if actual != expected:
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
            return False
        if sightings != original_sightings or audits != original_audits:
            print(f"FAIL {name}: expected inputs to remain unchanged")
            return False
        passed += 1
    print(f"Passed {passed} cases.")
    return True


def benchmark(solve):
    print("Median of 3 runs per metric. Peak Python allocations include output and exclude inputs.")
    for size in (2_000, 20_000, 200_000):
        rng = Random(844)
        sightings = [(rng.randrange(size // 4), rng.randint(-100, 100)) for _ in range(size)]
        audits = [tuple(sorted(rng.choices(range(size + 1), k=2))) for _ in range(size)]
        times, peaks = [], []
        for _ in range(3):
            start = perf_counter()
            result = solve(sightings, audits)
            times.append(perf_counter() - start)
            del result
        for _ in range(3):
            tracemalloc.start()
            try:
                result = solve(sightings, audits)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del result
        print(f"N=Q={size:>7,}  {median(times):.3f} s  {median(peaks) / 2**20:.2f} MiB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("candidate", args.solution.resolve())
    if spec is None or spec.loader is None:
        parser.error("the solution must be a Python file")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not run_checks(module.solve):
        return 1
    if args.benchmark:
        benchmark(module.solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
