import argparse
import importlib.util
import random
import sys
import time
import tracemalloc
from pathlib import Path
from statistics import median


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("practice_candidate", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load Python file: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not callable(getattr(module, "solve", None)):
        raise ValueError("The solution file must define a callable solve")
    return module.solve


def simulate_small_case(initial_values, requests, ttl, capacity):
    settings = [(0, value) for value in initial_values]
    receipts = []
    responses = []
    for timestamp, client, key, index, expected_version, new_value in requests:
        receipts = [row for row in receipts if timestamp - row[1] < ttl]
        identity = (client, key)
        payload = (index, expected_version, new_value)
        for position, receipt in enumerate(receipts):
            stored_identity, _, stored_payload, stored_response = receipt
            if stored_identity == identity:
                if payload == stored_payload:
                    receipts.append(receipts.pop(position))
                    responses.append(stored_response)
                else:
                    responses.append(("conflict", None, None))
                break
        else:
            version, value = settings[index]
            if version == expected_version:
                settings[index] = (version + 1, new_value)
                response = ("applied", version + 1, new_value)
            else:
                response = ("stale", version, value)
            receipts.append((identity, timestamp, payload, response))
            receipts = receipts[-capacity:]
            responses.append(response)
    return responses


def cases():
    yield "example 1", [10], [
        (0, 1, 7, 0, 0, 11), (1, 2, 7, 0, 1, 22), (2, 1, 7, 0, 0, 11),
        (3, 1, 7, 0, 2, 99), (4, 1, 8, 0, 1, 30), (5, 1, 7, 0, 0, 11),
    ], 5, 3, [
        ("applied", 1, 11), ("applied", 2, 22), ("applied", 1, 11),
        ("conflict", None, None), ("stale", 2, 22), ("stale", 2, 22),
    ]
    yield "example 2", [4], [
        (0, 1, 1, 0, 0, 4), (0, 1, 2, 0, 0, 9), (1, 1, 1, 0, 0, 4),
        (2, 1, 3, 0, 1, 8), (3, 1, 2, 0, 0, 9), (4, 1, 1, 0, 2, 4),
    ], 20, 2, [
        ("applied", 1, 4), ("stale", 1, 4), ("applied", 1, 4),
        ("applied", 2, 8), ("stale", 2, 8), ("applied", 3, 4),
    ]
    yield "no requests", [7], [], 1, 1, []

    edge_cases = [
        ("conflict does not touch recency", [0], [
            (0, 0, 0, 0, 0, 1), (0, 0, 1, 0, 1, 2), (1, 0, 0, 0, 2, 3),
            (2, 0, 2, 0, 2, 3), (2, 0, 0, 0, 3, 4),
        ], 20, 2),
        ("stale receipt replays and touches recency", [0], [
            (0, 0, 0, 0, 1, 8), (0, 0, 1, 0, 0, 1), (1, 0, 0, 0, 1, 8),
            (2, 0, 2, 0, 1, 2), (3, 0, 0, 0, 1, 8), (3, 0, 1, 0, 2, 3),
        ], 20, 2),
        ("expiration order differs from recency", [3, -2], [
            (0, 0, 0, 0, 0, 4), (2, 0, 1, 1, 0, -1), (3, 0, 0, 0, 0, 4),
            (4, 0, 0, 1, 1, 2), (4, 0, 1, 1, 0, -1),
        ], 4, 2),
        ("evicted identity recreated before its old deadline", [0], [
            (0, 0, 0, 0, 0, 1), (1, 0, 1, 0, 1, 2), (2, 0, 0, 0, 2, 3),
            (5, 0, 0, 0, 2, 3), (6, 0, 0, 0, 3, 4), (7, 0, 0, 0, 3, 4),
        ], 5, 1),
        ("multiple expirations at one timestamp", [0, 0], [
            (0, 0, 0, 0, 0, 1), (0, 0, 1, 1, 0, 2), (0, 0, 0, 0, 0, 1),
            (1, 0, 0, 0, 1, 3), (1, 0, 1, 1, 1, 4),
        ], 1, 2),
    ]
    for name, initial_values, requests, ttl, capacity in edge_cases:
        expected = simulate_small_case(initial_values, requests, ttl, capacity)
        yield name, initial_values, requests, ttl, capacity, expected

    rng = random.Random(86837)
    for number in range(1, 151):
        initial_values = [rng.randint(-4, 4) for _ in range(rng.randint(1, 6))]
        requests = []
        prior_payloads = {}
        timestamp = 0
        ttl, capacity = rng.randint(1, 12), rng.randint(1, 10)
        for _ in range(rng.randint(1, 65)):
            timestamp += rng.choice((0, 0, 1, 2, 4))
            identity = (rng.randrange(2), rng.randrange(6))
            if identity in prior_payloads and rng.random() < 0.45:
                payload = prior_payloads[identity]
            else:
                payload = (rng.randrange(len(initial_values)), rng.randrange(5), rng.randint(-4, 4))
                prior_payloads[identity] = payload
            requests.append((timestamp, *identity, *payload))
        expected = simulate_small_case(initial_values, requests, ttl, capacity)
        yield f"seeded case {number}", initial_values, requests, ttl, capacity, expected


def run_checks(solve):
    passed = total = 0
    for name, initial_values, requests, ttl, capacity, expected in cases():
        total += 1
        values_before = initial_values.copy()
        requests_before = requests.copy()
        try:
            actual = solve(initial_values, requests, ttl, capacity)
        except Exception as error:
            print(f"FAIL {name}: expected {expected!r}; raised {error!r}")
            continue
        if initial_values != values_before or requests != requests_before:
            print(f"FAIL {name}: expected unchanged input lists; candidate modified its input")
        elif actual != expected:
            print(f"FAIL {name}: expected {expected!r}; got {actual!r}")
        else:
            passed += 1
    print(f"{passed}/{total} checks passed")
    return passed == total


def benchmark_inputs(size):
    groups = size // 5
    requests = []
    for index in range(groups):
        timestamp = index + (size if index >= groups // 2 else 0)
        original = (timestamp, 0, index, index, 0, -index)
        stale = (timestamp, 1, index, index, 0, index)
        conflict = (timestamp, 0, index, index, 1, index)
        requests.extend((original, stale, original, conflict, stale))
    return [0] * groups, requests, size // 9, size // 12


def run_benchmark(solve):
    print("Observed performance (three timings and three allocation passes per size)")
    for size in (5_000, 25_000, 200_000):
        inputs = benchmark_inputs(size)
        durations = []
        peaks = []
        for _ in range(3):
            started = time.perf_counter()
            result = solve(*inputs)
            durations.append(time.perf_counter() - started)
            del result
        for _ in range(3):
            tracemalloc.start()
            try:
                result = solve(*inputs)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            peaks.append(peak)
            del result
        print(
            f"{size:>7,} requests | median elapsed {median(durations) * 1_000:>8.2f} ms"
            f" | median peak Python allocations {median(peaks) / 2**20:>6.2f} MiB"
        )
    print("Allocation measurements include output and exclude prebuilt inputs.")
    print("Reason about the implementation to establish its time and space complexity.")


def main():
    parser = argparse.ArgumentParser(description="Check Retry Receipts for Conditional Writes")
    parser.add_argument("--solution", required=True, type=Path)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    try:
        solve = load_candidate(args.solution.resolve())
    except Exception as error:
        parser.exit(1, f"FAIL loading solution: {error}\n")
    if not run_checks(solve):
        return 1
    if args.benchmark:
        run_benchmark(solve)
    return 0


if __name__ == "__main__":
    sys.exit(main())
