import argparse
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def repeated_case(depth):
    operations = [("set", f"shade{i}", i) for i in range(depth)]
    for i in range(depth):
        operations.extend([("enter",), ("set", "accent", i)])
    for _ in range(depth - 1):
        operations.append(("leave", []))
    operations.extend([
        ("leave", [(f"shade{i}", f"copy{i}") for i in range(depth)]
         + [("accent", "accent")]),
        ("get", "accent"),
    ])
    operations.extend(("get", f"copy{i}") for i in range(depth))
    return operations, [0, *range(depth)]


def cases():
    yield "empty", [], []
    yield "no lookups", [("enter",), ("leave", [])], []
    yield "simultaneous exports", [
        ("set", "ink", 10), ("set", "paper", 20), ("enter",),
        ("set", "ink", 0),
        ("leave", [("ink", "paper"), ("paper", "ink"), ("ink", "accent")]),
        ("get", "ink"), ("get", "paper"), ("get", "accent"),
    ], [20, 0, 0]
    yield "absence export rolls back", [
        ("set", "ink", 7), ("enter",), ("enter",), ("hide", "ink"),
        ("leave", [("ink", "ink")]), ("get", "ink"), ("leave", []),
        ("get", "ink"),
    ], [None, 7]
    yield "repeated writes in one scope", [
        ("set", "ink", 3), ("enter",), ("set", "ink", 0), ("hide", "ink"),
        ("get", "ink"), ("set", "ink", 8), ("get", "ink"),
        ("leave", []), ("get", "ink"),
    ], [None, 8, 3]
    yield "sibling scopes and root hides", [
        ("hide", "a"), ("enter",), ("set", "a", 1),
        ("leave", [("a", "b")]), ("enter",), ("get", "a"), ("get", "b"),
        ("leave", []), ("hide", "b"), ("get", "b"),
    ], [None, 1, None]
    yield "export overwrites a parent edit", [
        ("set", "a", 3), ("enter",), ("set", "a", 2), ("enter",),
        ("set", "b", 1), ("leave", [("b", "a")]), ("get", "a"),
        ("leave", [("a", "b")]), ("get", "a"), ("get", "b"),
    ], [1, 3, 1]
    yield "missing sources clear targets", [
        ("set", "a", 1), ("set", "b", 2), ("enter",),
        ("leave", [("missing", "a"), ("a", "b"), ("missing", "absent")]),
        ("get", "a"), ("get", "b"), ("get", "absent"),
    ], [None, 1, None]
    for depth in (1, 2, 10, 1500):
        operations, expected = repeated_case(depth)
        yield f"nested export at depth {depth}", operations, expected


def check(solve):
    passed = total = 0
    for name, operations, expected in cases():
        total += 1
        original = deepcopy(operations)
        try:
            actual = solve(operations)
            if not isinstance(actual, list) or actual != expected:
                print(f"FAIL {name}: expected {expected!r}, got {actual!r}")
            elif operations != original:
                print(f"FAIL {name}: input was mutated")
            else:
                passed += 1
        except Exception as error:
            print(f"FAIL {name}: expected {expected!r}, raised {error!r}")
    print(f"{passed}/{total} checks passed")
    return passed == total


def benchmark(solve):
    for depth in (500, 5000, 33000):
        operations, expected = repeated_case(depth)
        original = deepcopy(operations)
        times = []
        for _ in range(5):
            start = perf_counter()
            actual = solve(operations)
            times.append(perf_counter() - start)
            if actual != expected or operations != original:
                print(f"FAIL benchmark depth {depth}: wrong result or changed input")
                return False
        peaks = []
        for _ in range(3):
            tracemalloc.start()
            try:
                actual = solve(operations)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            if actual != expected or operations != original:
                print(f"FAIL benchmark depth {depth}: wrong result or changed input")
                return False
        print(
            f"{len(operations):,} operations, {depth + 1:,} exports: "
            f"median time {median(times) * 1000:.2f} ms, "
            f"median peak traced allocations {median(peaks) / 1024:.1f} KiB"
        )
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()

    path = args.solution.resolve()
    spec = spec_from_file_location("practice_solution", path)
    if spec is None or spec.loader is None:
        parser.error(f"could not load a Python module from {path}")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(path.parent))
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        parser.error("solution must define a callable solve")

    passed = check(module.solve)
    if passed and args.benchmark:
        passed = benchmark(module.solve)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
