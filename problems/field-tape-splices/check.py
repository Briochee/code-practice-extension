import argparse
from copy import deepcopy
import importlib.util
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def load_solution(path):
    sys.dont_write_bytecode = True
    path = path.resolve()
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("candidate", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise ValueError("Expected a callable solve(tapes, edits)")
    return module.solve


def cases():
    yield "README mixed edits", [[0, 1, 2], [3, 4], []], [
        ("reverse", 0),
        ("splice", 0, 1, 0, 1, 3, 4),
        ("splice", 1, -1, 3, 2, -1, -1),
        ("reverse", 2),
    ], [[2, 1, 4], [], [0, 3]]
    yield "README empty suffix", [[], [0]], [
        ("reverse", 0),
        ("splice", 0, -1, -1, 1, 0, -1),
        ("splice", 0, -1, -1, 1, -1, 0),
    ], [[0], []]
    yield "no tapes", [], [], []
    yield "no edits", [[3, 1], [], [2, 0]], [], [[3, 1], [], [2, 0]]
    yield "two empty tapes", [[], []], [
        ("splice", 0, -1, -1, 1, -1, -1),
    ], [[], []]
    yield "join two singletons", [[0], [1]], [
        ("splice", 0, 0, -1, 1, -1, 1),
        ("reverse", 0),
    ], [[1, 0], []]
    yield "move reversed suffix to front", [[0, 1, 2], [3]], [
        ("reverse", 0),
        ("splice", 0, 2, 1, 1, -1, 3),
    ], [[2, 3], [1, 0]]

    random = Random(68173)
    for case in range(320):
        initial = [[] for _ in range(random.randint(2, 6))]
        takes = list(range(random.randint(0, 28)))
        random.shuffle(takes)
        for take in takes:
            random.choice(initial).append(take)
        current = deepcopy(initial)
        edits = []
        for _ in range(random.randint(0, 65)):
            a, b = random.sample(range(len(current)), 2)
            if random.randrange(3) == 0:
                current[a].reverse()
                edits.append(("reverse", a))
                continue
            left, right = current[a], current[b]
            i = random.randrange(len(left) + 1)
            j = random.randrange(len(right) + 1)
            edits.append((
                "splice", a, left[i - 1] if i else -1,
                left[i] if i < len(left) else -1,
                b, right[j - 1] if j else -1,
                right[j] if j < len(right) else -1,
            ))
            current[a], current[b] = left[:i] + right[j:], right[:j] + left[i:]
        yield f"seeded case {case}", initial, edits, current


def run_checks(solve):
    count = 0
    for name, tapes, edits, expected in cases():
        original = deepcopy((tapes, edits))
        try:
            actual = solve(tapes, edits)
        except Exception as error:
            print(f"FAIL {name}: expected {expected!r}, raised {error!r}")
            return False
        if actual != expected:
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
            print(f"Input tapes and edits: {original!r}")
            return False
        if (tapes, edits) != original:
            print(f"FAIL {name}: expected unchanged inputs {original!r}, got {(tapes, edits)!r}")
            return False
        count += 1
    print(f"Passed {count} checks.")
    return True


def benchmark_input(size):
    half = size // 2
    tapes = [list(range(half)), list(range(half, size))]
    # Each four-edit block restores the starting state.
    block = [
        ("reverse", 0),
        ("splice", 0, -1, half - 1, 1, -1, half),
        ("reverse", 1),
        ("splice", 0, -1, half, 1, -1, 0),
    ]
    return tapes, block * (size // len(block))


def benchmark(solve):
    print("Median wall time (3 runs) and maximum traced Python allocations")
    print("(2 separate runs, excluding input construction).")
    for size in (2_000, 20_000, 200_000):
        tapes, edits = benchmark_input(size)
        expected = deepcopy(tapes)
        times = []
        peaks = []
        for _ in range(3):
            start = perf_counter()
            actual = solve(tapes, edits)
            times.append(perf_counter() - start)
            if actual != expected:
                raise ValueError(f"Unexpected benchmark result at size {size}")
            del actual
        for _ in range(2):
            tracemalloc.start()
            try:
                actual = solve(tapes, edits)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del actual
        print(
            f"N={size:,}, M={len(edits):,}: median {median(times) * 1000:.2f} ms, "
            f"peak {max(peaks) / 1024:.1f} KiB"
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    solve = load_solution(args.solution)
    if not run_checks(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
