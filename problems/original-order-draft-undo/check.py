import argparse
from pathlib import Path
import runpy
from statistics import median
from time import perf_counter
import tracemalloc


def test_cases():
    yield "empty", [], []
    yield "unknown editor and no field", [
        ("undo", "Ada"), ("redo", "Ada"), ("read", "title"),
    ], [None]
    yield "no reads", [("write", "Ada", "title", "Dawn")], []
    yield "example 1", [
        ("write", "Ada", "title", "Dawn"),
        ("write", "Ben", "title", "Noon"),
        ("undo", "Ada"), ("redo", "Ada"), ("read", "title"),
        ("undo", "Ben"), ("read", "title"), ("redo", "Ben"),
        ("read", "title"),
    ], [("Ben", "Noon"), ("Ada", "Dawn"), ("Ben", "Noon")]
    yield "example 2", [
        ("clear", "Ada", "caption"), ("undo", "Ada"),
        ("write", "Ben", "caption", ""), ("write", "Ada", "title", "Dawn"),
        ("redo", "Ada"), ("read", "caption"), ("undo", "Ben"),
        ("read", "caption"), ("read", "title"),
    ], [("Ben", ""), None, ("Ada", "Dawn")]
    yield "clear competes in original order", [
        ("clear", "Ada", "field"), ("undo", "Ada"), ("read", "field"),
        ("write", "Ben", "field", "later"), ("redo", "Ada"),
        ("read", "field"), ("undo", "Ben"), ("read", "field"),
        ("redo", "Ben"), ("read", "field"),
    ], [None, ("Ben", "later"), None, ("Ben", "later")]
    yield "clear of missing field consumes an undo", [
        ("write", "Ada", "title", "Dawn"), ("clear", "Ada", "caption"),
        ("undo", "Ada"), ("read", "title"), ("undo", "Ada"),
        ("read", "title"), ("redo", "Ada"), ("read", "title"),
        ("redo", "Ada"), ("read", "caption"),
    ], [("Ada", "Dawn"), None, ("Ada", "Dawn"), None]
    yield "redo remains editor-local", [
        ("write", "Ada", "title", "Dawn"), ("undo", "Ada"),
        ("write", "Ben", "title", "Noon"), ("undo", "Ben"),
        ("clear", "Ada", "caption"), ("redo", "Ada"), ("redo", "Ben"),
        ("read", "title"), ("undo", "Ben"), ("read", "title"),
    ], [("Ben", "Noon"), None]
    yield "clear restored above an older write", [
        ("write", "Ada", "title", "Dawn"), ("clear", "Ben", "title"),
        ("read", "title"), ("undo", "Ben"), ("read", "title"),
        ("redo", "Ben"), ("read", "title"),
    ], [None, ("Ada", "Dawn"), None]
    yield "case sensitive names", [
        ("write", "Ada", "title", "a"), ("write", "ada", "title", "b"),
        ("write", "Ada", "Title", "c"), ("undo", "Ada"),
        ("read", "Title"), ("read", "title"), ("undo", "ada"),
        ("read", "title"),
    ], [None, ("ada", "b"), ("Ada", "a")]

    for length in range(1, 65):
        events = [("write", "Ada", "field", str(i)) for i in range(length)]
        for _ in range(length):
            events.extend([("undo", "Ada"), ("read", "field")])
        for _ in range(length):
            events.extend([("redo", "Ada"), ("read", "field")])
        expected = [("Ada", str(i)) for i in range(length - 2, -1, -1)]
        expected.append(None)
        expected.extend(("Ada", str(i)) for i in range(length))
        yield f"undo and redo a stack of {length}", events, expected


def benchmark_input(rounds):
    events = []
    expected = []
    for index in range(rounds):
        value = str(index)
        events.extend([
            ("write", "Ada", "title", value),
            ("write", "Ben", "title", value),
            ("undo", "Ben"), ("read", "title"),
            ("redo", "Ben"), ("undo", "Ada"), ("read", "title"),
            ("redo", "Ada"), ("read", "title"),
            ("write", "Ada", f"note-{index}", value),
        ])
        expected.extend([("Ada", value), ("Ben", value), ("Ben", value)])
    return events, expected


def benchmark(solve):
    print("Events | Median of 5 runs | Peak Python allocations (max of 3 runs)")
    for rounds in (500, 4_000, 20_000):
        events, expected = benchmark_input(rounds)
        if solve(events) != expected:
            raise ValueError(f"Incorrect benchmark output for {len(events):,} events")
        elapsed = []
        for _ in range(5):
            start = perf_counter()
            result = solve(events)
            elapsed.append(perf_counter() - start)
            del result
        peaks = []
        for _ in range(3):
            tracemalloc.start()
            try:
                result = solve(events)
                peaks.append(tracemalloc.get_traced_memory()[1])
                del result
            finally:
                tracemalloc.stop()
        print(f"{len(events):>6,} | {median(elapsed):>13.6f} s | "
              f"{max(peaks) / (1024 ** 2):>8.2f} MiB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    solve = runpy.run_path(str(args.solution.resolve())).get("solve")
    if not callable(solve):
        parser.error("the solution file must define solve(events)")

    passed = 0
    total = 0
    for name, events, expected in test_cases():
        total += 1
        original = events.copy()
        try:
            actual = solve(events)
        except Exception as exc:
            print(f"FAIL {name}: expected {expected!r}, raised {exc!r}")
            continue
        if events != original:
            print(f"FAIL {name}: expected input {original!r}, got {events!r}")
        elif not isinstance(actual, list) or actual != expected:
            print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
        else:
            passed += 1
    print(f"{passed}/{total} checks passed")
    if passed != total:
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
