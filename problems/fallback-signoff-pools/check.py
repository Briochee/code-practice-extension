import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from random import Random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


def simulate(stage_count, pools, manual):
    """Small-case oracle that reevaluates every pool against each round's snapshot."""
    cleared = {stage: (0, -1) for stage in manual}
    for pool_id, (destination, quorum, _) in enumerate(pools):
        if quorum == 0:
            cleared.setdefault(destination, (0, pool_id))

    round_number = 1
    while True:
        pending = {}
        for pool_id, (destination, quorum, roster) in enumerate(pools):
            if destination not in cleared and len(set(roster).intersection(cleared)) >= quorum:
                pending.setdefault(destination, (round_number, pool_id))
        if not pending:
            return [cleared.get(stage) for stage in range(stage_count)]
        cleared.update(pending)
        round_number += 1


def cases():
    yield "example 1", 7, [
        (2, 2, [0, 0, 1]), (3, 2, [2, 1]), (3, 1, [2]),
        (4, 1, [5]), (5, 1, [4]), (6, 2, [0, 0]),
    ], [0, 0, 1], [(0, -1), (0, -1), (1, 0), (2, 1), None, None, None]
    yield "example 2", 4, [
        (0, 0, []), (0, 0, [2]), (1, 0, []),
        (2, 1, [0]), (2, 1, [1]), (3, 1, [3]),
    ], [1], [(0, 0), (0, -1), (1, 3), None]
    yield "empty", 0, [], [], []
    yield "no initial clearance", 2, [(0, 1, []), (1, 1, [0])], [], [None, None]
    yield "manual without pools", 3, [], [2, 2, 0], [(0, -1), None, (0, -1)]
    yield "tie despite reverse arrival", 3, [
        (2, 1, [0]), (2, 1, [1]),
    ], [1, 0], [(0, -1), (0, -1), (1, 0)]
    yield "later pool cannot replace winner", 3, [
        (2, 1, [1]), (2, 1, [0]), (1, 1, [0]),
    ], [0], [(0, -1), (1, 2), (1, 1)]
    yield "cycle with an outside signoff", 3, [
        (1, 1, [2, 0]), (2, 1, [1]), (0, 1, [2]),
    ], [0], [(0, -1), (1, 0), (2, 1)]
    yield "independent pool counts", 4, [
        (3, 2, [0]), (3, 2, [1]), (3, 2, [0, 2]), (2, 1, [1]),
    ], [0, 1], [(0, -1), (0, -1), (1, 3), (2, 2)]
    shared_roster = [0, 0]
    yield "same roster object in two pools", 3, [
        (1, 1, shared_roster), (2, 1, shared_roster),
    ], [0], [(0, -1), (1, 0), (1, 1)]

    random = Random(547)
    for index in range(160):
        stage_count = random.randint(1, 12)
        manual = [random.randrange(stage_count) for _ in range(random.randrange(6))]
        pools = []
        for _ in range(random.randrange(25)):
            roster = [random.randrange(stage_count) for _ in range(random.randrange(9))]
            quorum = random.randint(0, min(stage_count, len(roster) + 1))
            pools.append((random.randrange(stage_count), quorum, roster))
        yield f"seeded case {index + 1}", stage_count, pools, manual, simulate(
            stage_count, pools, manual
        )


def load_solution(path):
    path = path.resolve()
    spec = spec_from_file_location("candidate", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {path}")
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.path.insert(0, str(path.parent))
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise TypeError("Expected a callable named solve")
    return module.solve


def valid_shape(result):
    return type(result) is list and all(
        value is None or (
            type(value) is tuple and len(value) == 2
            and type(value[0]) is int and type(value[1]) is int
        )
        for value in result
    )


def check(solve):
    passed = total = 0
    for name, stage_count, pools, manual, expected in cases():
        total += 1
        original_pools = [(destination, quorum, roster.copy()) for destination, quorum, roster in pools]
        original_manual = manual.copy()
        try:
            actual = solve(stage_count, pools, manual)
        except Exception as error:
            actual = f"{type(error).__name__}: {error}"

        if pools != original_pools or manual != original_manual:
            print(f"FAIL {name} (input mutation)")
            print(f"  expected inputs: {original_pools!r}, {original_manual!r}")
            print(f"  actual inputs:   {pools!r}, {manual!r}")
        elif not valid_shape(actual) or actual != expected:
            print(f"FAIL {name}\n  expected: {expected!r}\n  actual:   {actual!r}")
        else:
            passed += 1

    print(f"{'PASS' if passed == total else 'FAIL'} {passed}/{total} checks")
    return passed == total


def chain_inputs(size):
    pools = [(1, 1, [0, 0])]
    pools.extend((stage, 2, [stage - 1, stage - 2, stage - 1]) for stage in range(2, size))
    return size, pools, [0]


def benchmark(solve):
    print("Observed performance on chains (five timing and three allocation runs per size).")
    print("Input construction is outside both measurements. Peak Python allocations include output.")
    print("Reason about the implementation to verify the complexity target.")
    for size in (2_000, 20_000, 200_000):
        expected = [(0, -1)] + [(stage, stage - 1) for stage in range(1, size)]
        result = solve(*chain_inputs(size))
        if not valid_shape(result) or result != expected:
            print(f"FAIL benchmark chain output at N={size:,}")
            return False
        del expected, result

        elapsed = []
        for _ in range(5):
            args = chain_inputs(size)
            start = perf_counter()
            result = solve(*args)
            elapsed.append(perf_counter() - start)
            del result

        peaks = []
        for _ in range(3):
            args = chain_inputs(size)
            tracemalloc.start()
            try:
                result = solve(*args)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
            del result

        print(f"N={size:>7,}  median {median(elapsed) * 1_000:>8.2f} ms  "
              f"peak {max(peaks) / 1_048_576:>6.2f} MiB", flush=True)
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_solution(args.solution)
    except Exception as error:
        parser.exit(1, f"FAIL loading solve: {type(error).__name__}: {error}\n")
    if not check(solve):
        return 1
    if args.benchmark and not benchmark(solve):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
