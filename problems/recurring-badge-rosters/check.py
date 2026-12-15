import argparse
import gc
import importlib.util
import random
import sys
import tracemalloc
from pathlib import Path
from statistics import median
from time import perf_counter


def load_solution(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module.solve


def examples():
    yield "reordered badges", [
        ("add", 41), ("add", 7), ("save", 0),
        ("remove", 41), ("save", 0),
        ("remove", 7), ("add", 7), ("add", 41), ("save", 0),
        ("save", 0),
    ], [-1, -1, 2, 8]
    yield "empty roster", [
        ("remove", 0), ("save", 0), ("add", 0),
        ("remove", 0), ("save", 0),
    ], [-1, 1]
    yield "no events", [], []
    yield "no checkpoints", [("add", 5), ("remove", 5)], []
    yield "all checkpoints", [("save", 0)] * 4, [-1, 0, 1, 2]
    yield "duplicate add and absent remove", [
        ("add", 9), ("save", 0), ("add", 9), ("remove", 4),
        ("save", 0), ("remove", 9), ("save", 0),
    ], [-1, 1, -1]
    yield "same size and sum", [
        ("add", 1), ("add", 6), ("save", 0),
        ("remove", 1), ("remove", 6), ("add", 2), ("add", 5),
        ("save", 0),
    ], [-1, -1]
    yield "sparse IDs", [
        ("add", 10**9), ("save", 0), ("add", 0), ("save", 0),
        ("remove", 0), ("save", 0),
    ], [-1, -1, 1]
    yield "unsaved visit", [
        ("add", 7), ("remove", 7), ("save", 0), ("add", 7),
        ("save", 0),
    ], [-1, -1]


def expected_for_small_case(events):
    active = set()
    checkpoints = []
    results = []
    for index, (action, badge) in enumerate(events):
        if action == "add":
            active.add(badge)
        elif action == "remove":
            active.discard(badge)
        else:
            match = next(
                (previous for previous, roster in reversed(checkpoints) if roster == active),
                -1,
            )
            results.append(match)
            checkpoints.append((index, active.copy()))
    return results


def random_cases():
    rng = random.Random(81021)
    for number in range(150):
        events = []
        for _ in range(rng.randrange(1, 81)):
            action = rng.choice(("add", "remove", "save", "save"))
            badge = 0 if action == "save" else rng.choice((0, 1, 7, 32, 10**9))
            events.append((action, badge))
        yield f"seeded case {number}", events, expected_for_small_case(events)


def benchmark_events(size):
    events = []
    badges = size // 4
    for badge in range(badges):
        events.extend((("add", badge), ("save", 0)))
    for badge in reversed(range(badges)):
        events.extend((("remove", badge), ("save", 0)))
    return events


def benchmark(solve):
    print("Benchmark (five timing runs and three allocation runs per size)")
    print("Events   Median ms   Median peak Python allocations (MiB)")
    for size in (2_000, 10_000, 40_000):
        events = benchmark_events(size)
        elapsed = []
        for _ in range(5):
            candidate_input = events.copy()
            started = perf_counter()
            output = solve(candidate_input)
            elapsed.append(perf_counter() - started)
            del output

        peaks = []
        for _ in range(3):
            candidate_input = events.copy()
            gc.collect()
            tracemalloc.start()
            try:
                output = solve(candidate_input)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del output
        print(f"{size:>6}   {median(elapsed) * 1000:>9.2f}   {median(peaks) / 2**20:>36.3f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution.resolve())
    except Exception as error:
        print(f"Could not load solve: {type(error).__name__}: {error}")
        return 1

    cases = [*examples(), *random_cases()]
    for name, events, expected in cases:
        candidate_input = events.copy()
        try:
            actual = solve(candidate_input)
        except Exception as error:
            print(f"FAIL {name}: expected {expected!r}, raised {type(error).__name__}: {error}")
            return 1
        if candidate_input != events:
            print(f"FAIL {name}: expected unchanged input {events!r}, got {candidate_input!r}")
            return 1
        if type(actual) is not list or any(type(value) is not int for value in actual) or actual != expected:
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
            return 1

    print(f"Passed {len(cases)} checks.")
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
