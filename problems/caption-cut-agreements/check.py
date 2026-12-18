import argparse
from copy import deepcopy
import importlib.util
import random
from statistics import median
import sys
from time import perf_counter
import tracemalloc


EXAMPLE = [
    (7, "approve", 0, 8),
    (7, "approve", 2, 9),
    (7, "withdraw", 3, 5),
    (8, "approve", 1, 7),
    (9, "approve", 4, 6),
]


def small_oracle(marks, quorum):
    frames = []
    for frame in range(max((end for _, _, _, end in marks), default=0)):
        approvals = {
            editor for editor, kind, start, end in marks
            if kind == "approve" and start <= frame < end
        }
        withdrawals = {
            editor for editor, kind, start, end in marks
            if kind == "withdraw" and start <= frame < end
        }
        if len(approvals - withdrawals) >= quorum:
            frames.append(frame)
    ranges = []
    for frame in frames:
        if ranges and ranges[-1][1] == frame:
            ranges[-1] = (ranges[-1][0], frame + 1)
        else:
            ranges.append((frame, frame + 1))
    return ranges


def cases():
    yield "README example", EXAMPLE, 2, [(1, 3), (4, 7)]
    duplicate = [(5, "approve", 0, 2)] * 2 + [(5, "withdraw", 1, 2)]
    yield "README duplicate example", duplicate, 2, []
    yield "empty", [], 1, []
    yield "withdrawal only", [(0, "withdraw", 0, 10)], 1, []
    handoff = [(5, "approve", 10, 20), (9, "approve", 0, 10)]
    yield "adjacent editor handoff", handoff, 1, [(0, 20)]
    yield "no simultaneous votes", handoff, 2, []
    overlap = [
        (4, "withdraw", 2, 7), (4, "withdraw", 5, 9),
        (4, "approve", 1, 12), (0, "withdraw", 1, 12),
    ]
    yield "overlapping withdrawals", overlap, 1, [(1, 2), (9, 12)]
    limit = 10**12
    sparse = [(0, "approve", 0, limit), (0, "withdraw", 1, limit - 1)]
    yield "wide coordinate gaps", sparse, 1, [(0, 1), (limit - 1, limit)]

    rng = random.Random(48318)
    for index in range(180):
        marks = []
        for _ in range(rng.randrange(30)):
            start = rng.randrange(16)
            marks.append((
                rng.randrange(5), rng.choice(("approve", "withdraw")),
                start, rng.randrange(start + 1, 17),
            ))
        quorum = rng.randrange(1, 7)
        yield f"seeded case {index}", marks, quorum, small_oracle(marks, quorum)


def verify(solve):
    count = 0
    for name, marks, quorum, expected in cases():
        original = deepcopy(marks)
        try:
            actual = solve(marks, quorum)
        except Exception as exc:
            print(f"FAIL {name}: expected {expected!r}, raised {exc!r}")
            return False
        if actual != expected or marks != original:
            print(f"FAIL {name}: expected {expected!r}, actual {actual!r}")
            if marks != original:
                print(f"Expected unchanged input {original!r}, actual {marks!r}")
            return False
        count += 1
    print(f"{count} cases passed.")
    return True


def benchmark(solve):
    for blocks in (400, 4_000, 40_000):
        marks = []
        expected = []
        for block in range(blocks):
            offset = 10 * block
            marks.extend(
                (editor + 3 * block, kind, start + offset, end + offset)
                for editor, kind, start, end in EXAMPLE
            )
            expected.extend([(offset + 1, offset + 3), (offset + 4, offset + 7)])
        random.Random(2718).shuffle(marks)

        elapsed = []
        peaks = []
        for measure_allocations in (False, True):
            for _ in range(3):
                candidate_input = marks.copy()
                if measure_allocations:
                    tracemalloc.start()
                try:
                    start = perf_counter()
                    actual = solve(candidate_input, 2)
                    if measure_allocations:
                        peaks.append(tracemalloc.get_traced_memory()[1])
                    else:
                        elapsed.append(perf_counter() - start)
                finally:
                    if measure_allocations:
                        tracemalloc.stop()
                if actual != expected or candidate_input != marks:
                    print(f"FAIL benchmark at {len(marks):,} marks")
                    if actual != expected:
                        print(f"Expected {len(expected):,} ranges beginning {expected[:4]!r}")
                        print(f"Actual begins {repr(actual)[:140]}")
                    if candidate_input != marks:
                        print("Expected unchanged input, actual input was modified.")
                    return False
                del actual
        print(f"{len(marks):7,} marks | median {median(elapsed):.6f} s"
              f" | median peak {median(peaks) / 1024:,.1f} KiB")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--solution", required=True)
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()

    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("candidate", args.solution)
    if spec is None or spec.loader is None:
        parser.error(f"cannot load Python file {args.solution!r}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    if not verify(module.solve):
        return 1
    return 0 if not args.benchmark or benchmark(module.solve) else 1


if __name__ == "__main__":
    sys.exit(main())
