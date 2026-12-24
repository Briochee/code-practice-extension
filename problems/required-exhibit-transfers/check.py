import argparse
import importlib.util
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def load_solution(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("candidate", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    solve = getattr(module, "solve", None)
    if not callable(solve):
        raise ValueError(f"{path} must define a callable solve")
    return solve


def explicit_cases():
    return [
        ("parallel choices", 7,
         [(3, 5), (4, 2), (4, 2), (2, 0), (2, 1), (0, 3), (1, 3), (4, 6)],
         4, 5, ([2, 3, 4, 5], [0])),
        ("unreachable destination", 3, [(2, 1), (0, 1)], 2, 0, None),
        ("zero transfers", 2, [(0, 1)], 0, 0, ([0], [])),
        ("empty graph", 2, [], 0, 1, None),
        ("source-only and destination-only branches", 6,
         [(3, 0), (4, 1), (1, 5), (0, 5), (4, 2)],
         4, 5, ([1, 4, 5], [1, 2])),
        ("direct shortcut", 4, [(3, 1), (1, 2), (2, 0), (3, 0)],
         3, 0, ([0, 3], [])),
        ("parallel sole connection", 2, [(0, 1), (0, 1)], 0, 1, ([0, 1], [])),
        ("reverse indexing along a route", 4, [(1, 0), (2, 1), (3, 2)],
         3, 0, ([0, 1, 2, 3], [0, 1, 2])),
    ]


def expected_by_removal(n, transfers, origin, destination):
    outgoing = [[] for _ in range(n)]
    for transfer_id, (tail, head) in enumerate(transfers):
        outgoing[tail].append((transfer_id, head))

    def has_route(closed_hall=None, closed_transfer=None):
        if origin == closed_hall:
            return False
        seen = {origin}
        pending = [origin]
        while pending:
            hall = pending.pop()
            if hall == destination:
                return True
            for transfer_id, head in outgoing[hall]:
                if transfer_id != closed_transfer and head != closed_hall and head not in seen:
                    seen.add(head)
                    pending.append(head)
        return False

    if not has_route():
        return None
    halls = [hall for hall in range(n) if not has_route(closed_hall=hall)]
    ids = [transfer_id for transfer_id in range(len(transfers))
           if not has_route(closed_transfer=transfer_id)]
    return halls, ids


def generated_cases():
    rng = Random(716025)
    for case in range(300):
        n = rng.randint(2, 11)
        order = rng.sample(range(n), n)
        transfers = []
        density = rng.choice((0.15, 0.4, 0.7))
        for i, tail in enumerate(order):
            for head in order[i + 1:]:
                if rng.random() < density:
                    transfers.append((tail, head))
                    if rng.random() < 0.25:
                        transfers.append((tail, head))
        rng.shuffle(transfers)
        if case % 4 == 0:
            origin, destination = rng.randrange(n), rng.randrange(n)
        else:
            origin, destination = order[0], order[-1]
        expected = expected_by_removal(n, transfers, origin, destination)
        yield f"generated case {case}", n, transfers, origin, destination, expected

    # More than 2**64 routes, with required halls and one required physical transfer.
    n = 82
    transfers = [(i, i + 1) for i in range(n - 1)]
    transfers.extend((i, i + 1) for i in range(1, n - 1))
    yield "many routes", n, transfers, 0, n - 1, (list(range(n)), [0])


def matches(actual, expected):
    if expected is None:
        return actual is None
    return (
        type(actual) is tuple
        and len(actual) == 2
        and all(type(part) is list and all(type(item) is int for item in part)
                for part in actual)
        and actual == expected
    )


def check(solve):
    count = 0
    for label, n, transfers, origin, destination, expected in (
        *explicit_cases(), *generated_cases()
    ):
        count += 1
        original = transfers.copy()
        try:
            actual = solve(n, transfers, origin, destination)
        except Exception as error:
            print(f"FAIL {label}: expected {expected!r}, raised {error!r}")
            return False
        if not matches(actual, expected):
            print(f"FAIL {label}: expected {expected!r}, got {actual!r}")
            return False
        if transfers != original:
            print(f"FAIL {label}: expected unchanged transfers {original!r}, got {transfers!r}")
            return False
    print(f"Passed {count} checks")
    return True


def benchmark_input(n):
    chain = n // 2
    transfers = [(i, i + 1) for i in range(chain - 1)]
    transfers.extend((i, i + 1) for i in range(0, chain - 1, 4))
    transfers.extend((i, i + 2) for i in range(1, chain - 2, 4))
    transfers.extend((i, chain + i) for i in range(0, chain, 2))
    Random(921).shuffle(transfers)
    return transfers, chain - 1


def benchmark(solve):
    for n in (2_000, 20_000, 200_000):
        transfers, destination = benchmark_input(n)
        times = []
        for _ in range(5):
            started = perf_counter()
            result = solve(n, transfers, 0, destination)
            times.append(perf_counter() - started)
            del result

        peaks = []
        for _ in range(3):
            tracemalloc.start()
            try:
                result = solve(n, transfers, 0, destination)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del result

        elapsed = median(times)
        peak_mib = max(peaks) / (1024 ** 2)
        print(f"n={n:>7,}  m={len(transfers):>7,}  "
              f"median={elapsed:.6f} s  peak Python allocations={peak_mib:.2f} MiB")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", type=Path, required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    solve = load_solution(args.solution)
    if not check(solve):
        return 1
    if args.benchmark:
        benchmark(solve)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
