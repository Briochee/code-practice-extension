import argparse
import importlib.util
import random
import sys
import tracemalloc
from pathlib import Path
from statistics import median
from time import perf_counter


def load_solution(path):
    spec = importlib.util.spec_from_file_location("candidate_solution", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.solve


def simulate(tiles, edits):
    result = []
    current = list(tiles)
    for source, target in edits:
        changed = 0
        if source != target:
            changed = current.count(source)
            current = [target if color == source else color for color in current]
        seams = sum(a != b for a, b in zip(current, current[1:]))
        result.append((changed, seams))
    return result


def cases():
    yield "README example 1", [1, 2, 1, 3, 2, 2], [
        (1, 2), (2, 3), (2, 0), (3, 7), (7, 7)
    ], [(2, 2), (5, 0), (0, 0), (6, 0), (0, 0)]
    yield "README example 2", [], [(4, 9), (9, 9)], [(0, 0), (0, 0)]
    yield "no edits", [1, 2, 1], [], []
    yield "alternating boundaries", [0, 1, 0, 1, 0], [(0, 1)], [(3, 0)]
    yield "own-color adjacencies", [1, 1, 2, 2, 1, 1], [(2, 1)], [(2, 0)]
    yield "row endpoints", [1, 9, 2], [(1, 2)], [(1, 2)]
    yield "reused name", [1, 2, 1], [
        (1, 3), (1, 2), (2, 1), (3, 1), (1, 2)
    ], [(2, 2), (0, 2), (1, 2), (2, 0), (3, 0)]
    yield "extreme IDs", [-10**9, 10**9], [(10**9, -10**9)], [(1, 0)]

    rng = random.Random(91827)
    for index in range(300):
        tiles = [rng.randrange(-4, 5) for _ in range(rng.randrange(41))]
        edits = [(rng.randrange(-5, 6), rng.randrange(-5, 6))
                 for _ in range(rng.randrange(51))]
        yield f"seeded case {index + 1}", tiles, edits, simulate(tiles, edits)


def check(solve):
    failures = 0
    for count, (name, tiles, edits, expected) in enumerate(cases(), 1):
        original_tiles = tiles.copy()
        original_edits = edits.copy()
        try:
            actual = solve(tiles, edits)
        except Exception as error:
            actual = f"{type(error).__name__}: {error}"
        mutated = tiles != original_tiles or edits != original_edits
        if actual != expected or mutated:
            failures += 1
            if failures <= 8:
                print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
                if mutated:
                    print("  Input lists were modified.")
    print(f"{count - failures}/{count} checks passed")
    return failures == 0


def benchmark_input(size):
    tiles = list(range(size))
    random.Random(581).shuffle(tiles)
    edits = []
    width = 1
    while width < size:
        for start in range(0, size, 2 * width):
            edits.append((start + width, start))
        width *= 2
    edits.extend((name + 1, name) for name in range(-1, -4097, -1))
    return tiles, edits


def benchmark(solve):
    print("Median of 3 runs per size and measurement")
    for size in (2048, 16384, 131072):
        tiles, edits = benchmark_input(size)
        elapsed = []
        for _ in range(3):
            start = perf_counter()
            answer = solve(tiles, edits)
            elapsed.append(perf_counter() - start)
            del answer

        peaks = []
        for _ in range(3):
            tracemalloc.start()
            try:
                answer = solve(tiles, edits)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del answer
        print(f"{size:>7,} tiles, {len(edits):>7,} edits  "
              f"{median(elapsed) * 1000:>8.2f} ms  "
              f"{median(peaks) / 2**20:>6.2f} MiB peak")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    solve = load_solution(args.solution.resolve())
    if not check(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
