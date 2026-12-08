"""Run the public checks and optionally benchmark a candidate solution."""

import argparse
import gc
import importlib.util
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns
import tracemalloc


def load_solution(path):
    path = path.resolve()
    spec = importlib.util.spec_from_file_location("candidate_solution", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise TypeError("Solution must export a callable solve")
    return module.solve


CASES = [
    (
        "example 1: out-of-order replies",
        [True, False, True, True, True, False, True],
        [False, True, True, False, False, True, False],
        [
            ("click", "a", 0), ("shift", "b", 4), ("click", "c", 6),
            ("reject", "a"), ("shift", "d", 3), ("accept", "d"),
            ("reject", "b"), ("accept", "c"),
        ],
        [1, 2, 3, 4, 5],
    ),
    (
        "example 2: ignored click and pending shift",
        [False, True, False, True],
        [True, False, False, True],
        [
            ("click", "ignored", 0), ("shift", "first", 3),
            ("shift", "pending", 1), ("reject", "first"),
            ("accept", "ignored"),
        ],
        [0, 1],
    ),
    ("empty queue", [], [], [], []),
    (
        "initial checked rows in ascending order",
        [False, True, False, True, True],
        [True, True, False, False, True],
        [],
        [0, 1, 4],
    ),
    (
        "both locked targets preserve the anchor",
        [True, False, True, True, False],
        [False, True, False, False, False],
        [
            ("click", "a", 3), ("shift", "b", 1), ("click", "c", 4),
            ("reject", "b"), ("shift", "d", 0), ("reject", "c"),
        ],
        [0, 1, 2],
    ),
    (
        "rejected anchor gesture still supplies the anchor",
        [True, True, True, True],
        [False, False, False, False],
        [("click", "a", 3), ("reject", "a"), ("shift", "b", 1)],
        [1, 2, 3],
    ),
    (
        "shift keeps the original anchor",
        [True, True, True, True],
        [False, False, False, False],
        [("click", "a", 1), ("shift", "b", 3), ("shift", "c", 0)],
        [0, 1, 2, 3],
    ),
    (
        "same-row shift and rejection after a newer inversion",
        [True],
        [True],
        [("click", "a", 0), ("shift", "b", 0), ("reject", "a")],
        [],
    ),
    (
        "all rows locked",
        [False, False],
        [False, True],
        [("shift", "a", 1), ("click", "b", 1), ("reject", "a")],
        [1],
    ),
]


def run_checks(solve):
    passed = 0
    for name, editable, checked, events, expected in CASES:
        original = (editable, checked, events)
        args = tuple(values.copy() for values in original)
        try:
            actual = solve(*args)
        except Exception as exc:
            print(f"FAIL {name}: expected {expected!r}, raised {type(exc).__name__}: {exc}")
            continue
        matches = (
            isinstance(actual, list)
            and all(type(row) is int for row in actual)
            and actual == expected
        )
        if not matches:
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
        for label, before, after in zip(("editable", "checked", "events"), original, args):
            if before != after:
                print(f"FAIL {name}: {label} was mutated; expected {before!r}, got {after!r}")
                matches = False
        if matches:
            print(f"PASS {name}")
            passed += 1
    print(f"{passed}/{len(CASES)} checks passed")
    return passed == len(CASES)


def benchmark_input(n):
    editable = [index % 7 != 1 for index in range(n)]
    checked = [index % 13 == 0 for index in range(n)]
    events = [("click", "anchor", 0), ("accept", "anchor")]
    gesture_count = n // 2
    for index in range(gesture_count):
        row = n // 2 + index
        events.append(("shift", str(index), row))
    for index in reversed(range(gesture_count)):
        reply = "reject" if index % 3 == 0 else "accept"
        events.append((reply, str(index)))
    return editable, checked, events


def run_benchmark(solve):
    repeats = 5
    print(f"\nObserved performance ({repeats} runs per size in each pass)")
    print("Timing and Python allocation tracking use separate passes.")
    print("Peak bytes include the returned list and exclude benchmark input setup.")
    for n in (512, 4096, 32768):
        source = benchmark_input(n)
        elapsed_ms = []
        for _ in range(repeats):
            args = tuple(values.copy() for values in source)
            start = perf_counter_ns()
            result = solve(*args)
            elapsed_ms.append((perf_counter_ns() - start) / 1_000_000)
            del result

        peaks = []
        for _ in range(repeats):
            args = tuple(values.copy() for values in source)
            gc.collect()
            tracemalloc.start()
            try:
                result = solve(*args)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            peaks.append(peak)
            del result

        print(
            f"n={n:>6} q={len(source[2]):>6} "
            f"median={median(elapsed_ms):>9.3f} ms "
            f"median peak Python allocations={median(peaks):>10,.0f} bytes"
        )
    print("The complexity target requires reasoning about the implementation.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution)
    except Exception as exc:
        print(f"Could not load solution: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    if not run_checks(solve):
        return 1
    if args.benchmark:
        try:
            run_benchmark(solve)
        except Exception as exc:
            print(f"Benchmark failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
