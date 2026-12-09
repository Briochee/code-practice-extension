"""Run correctness checks and optional performance measurements."""
from __future__ import annotations

import argparse
import importlib.util
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

CASES = [
    (
        "README example 1",
        [
            ("prefix", "late", 0),
            ("A", "seal", 2),
            ("route", "regular", 0),
            ("part-1", "late", 0),
            ("note", "regular", 0),
            ("part-2", "late", 0),
            ("part-3", "late", 0),
            ("B", "seal", 1),
            ("part-4", "late", 0),
        ],
        [0, 3, 5, 1, 2, 4, 6, 8, 7],
    ),
    (
        "README example 2",
        [("A", "seal", 3), ("B", "seal", 0), ("part", "late", 0)],
        [0, 1, 2],
    ),
    ("empty list", [], []),
    ("single seal", [("A", "seal", 200_000)], [0]),
    ("no seal", [("x", "late", 0), ("y", "regular", 0), ("x", "late", 0)], [0, 1, 2]),
    (
        "insertion changes the head; duplicate labels still preserve identity",
        [("same", "seal", 2), ("same", "late", 0), ("same", "late", 0), ("same", "late", 0)],
        [1, 2, 0, 3],
    ),
    (
        "unused and exhausted quotas reset independently",
        [
            ("A", "seal", 5), ("rest", "regular", 0), ("x", "late", 0),
            ("B", "seal", 1), ("y", "late", 0), ("z", "late", 0),
            ("C", "seal", 1), ("w", "late", 0),
        ],
        [2, 0, 1, 4, 3, 5, 7, 6],
    ),
    (
        "long batch with an insert at the tail",
        [("A", "seal", 1)] + [("r", "regular", 0)] * 2_000 + [("x", "late", 0)],
        [2_001, *range(2_001)],
    ),
]


def load_solution(path):
    spec = importlib.util.spec_from_file_location("candidate_solution", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load a Python module from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.Node, module.solve


def make_chain(node_type, rows):
    nodes = [node_type(*row) for row in rows]
    for index in range(1, len(nodes)):
        nodes[index - 1].next = nodes[index]
    return (nodes[0] if nodes else None), nodes


def verify(result, nodes, rows, expected):
    identities = {id(node): index for index, node in enumerate(nodes)}
    seen = set()
    actual = []
    while result is not None:
        index = identities.get(id(result))
        if index is None:
            raise AssertionError(f"expected an original node or None after {len(actual)} nodes; actual {result!r}")
        if index in seen:
            raise AssertionError(f"expected acyclic output; actual node at input index {index} repeats")
        seen.add(index)
        actual.append(index)
        result = result.next

    for position, (wanted, got) in enumerate(zip(expected, actual)):
        if wanted != got:
            raise AssertionError(
                f"output index {position}: expected input node {wanted} {rows[wanted]!r}; "
                f"actual input node {got} {rows[got]!r}"
            )
    if len(actual) != len(expected):
        raise AssertionError(f"expected {len(expected)} nodes; actual {len(actual)} nodes")
    for index, (node, row) in enumerate(zip(nodes, rows)):
        payload = (node.label, node.kind, node.quota)
        if payload != row:
            raise AssertionError(f"input node {index} payload: expected {row!r}; actual {payload!r}")


def run_checks(node_type, solve):
    passed = 0
    for name, rows, expected in CASES:
        try:
            head, nodes = make_chain(node_type, rows)
            verify(solve(head), nodes, rows, expected)
        except Exception as error:
            if isinstance(error, AssertionError):
                print(f"FAIL {name}: {error}")
            else:
                print(f"FAIL {name}: expected valid linked list; actual {type(error).__name__}: {error}")
        else:
            print(f"PASS {name}")
            passed += 1
    print(f"{passed}/{len(CASES)} checks passed")
    return passed == len(CASES)


def benchmark(node_type, solve):
    print("\nObserved performance (five timing runs, three allocation runs per size)")
    for size in (2_000, 20_000, 200_000):
        batch = [("seal", "seal", 1), ("keep", "regular", 0), ("move", "late", 0), ("extra", "late", 0)]
        rows = batch * (size // len(batch))
        expected = [
            start + offset
            for start in range(0, size, len(batch))
            for offset in (2, 0, 1, 3)
        ]
        head, nodes = make_chain(node_type, rows)
        verify(solve(head), nodes, rows, expected)

        times_ms = []
        for _ in range(5):
            head, nodes = make_chain(node_type, rows)
            start = time.perf_counter_ns()
            result = solve(head)
            elapsed = time.perf_counter_ns() - start
            times_ms.append(elapsed / 1_000_000)
            del result, head, nodes

        peaks = []
        for _ in range(3):
            head, nodes = make_chain(node_type, rows)
            tracemalloc.start()
            try:
                result = solve(head)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            peaks.append(peak)
            del result, head, nodes

        print(f"n={size:>7,}  median elapsed {statistics.median(times_ms):8.3f} ms  "
              f"median peak Python allocations {statistics.median(peaks):>9,.0f} bytes")
    print("Measurements cover solve only. Establish the complexity target by reasoning about your implementation.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()

    try:
        node_type, solve = load_solution(args.solution.resolve())
    except Exception as error:
        print(f"FAIL loading solution: {type(error).__name__}: {error}")
        return 1
    if not run_checks(node_type, solve):
        return 1
    if args.benchmark:
        try:
            benchmark(node_type, solve)
        except Exception as error:
            print(f"FAIL benchmark: {type(error).__name__}: {error}")
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
