# Retry Receipts for Conditional Writes

A settings API accepts a write only when the caller supplies the current version of the setting. A client may retry after losing the response, so the service remembers the original response to each recent request. The receipt store has both a fixed retention period and a capacity limit.

## Task

Implement `solve(initial_values, requests, ttl, capacity)`. Settings are indexed from `0`, each with its initial value and version `0`. Each request is a tuple `(time, client, key, setting, expected_version, new_value)`. Process the requests in input order, including requests with equal timestamps. The receipt identity is `(client, key)`, and its payload is `(setting, expected_version, new_value)`.

For each request, apply these rules in order.

1. Remove all receipts whose creation time plus `ttl` is less than or equal to the current request time.
2. If a live receipt has the same identity and payload, return its original response and mark it as the most recently used. Its creation time stays fixed.
3. If a live receipt has the same identity and a different payload, return `("conflict", None, None)`. A conflict leaves the live receipt, its recency, and the settings as they were after expiration.
4. Otherwise, evaluate the request against the current setting. If the expected version matches, set the new value and increment the version by one, even if the value is identical. Return `("applied", new_version, new_value)`. If the expected version differs, return `("stale", current_version, current_value)` and leave the setting as it is.
5. For either fresh response from step 4, store the payload and response in a new receipt and mark it as most recently used. If the store exceeds `capacity`, evict its least recently used receipt. Successful replays and fresh receipts are the only operations that update recency. Recency follows input order, so it has no ties.

Expiration and eviction affect only receipts. A write already applied stays in effect until another write changes the setting. A key whose receipt has expired or been evicted can be used with any payload. Return one response tuple per request, in input order, and leave both input lists unchanged.

## Constraints

- `1 <= len(initial_values) <= 200_000` and `0 <= len(requests) <= 200_000`.
- `1 <= ttl <= 10**9` and `1 <= capacity <= 200_000`.
- Request times are nondecreasing integers in `[0, 10**9]`.
- `client` and `key` are integers in `[0, 10**9]`.
- `setting` is a valid index, and `expected_version` is an integer in `[0, 200_000]`.
- Initial values and new values are integers in `[-10**9, 10**9]`.

## Example 1

```python
solve([10], [
    (0, 1, 7, 0, 0, 11),
    (1, 2, 7, 0, 1, 22),
    (2, 1, 7, 0, 0, 11),
    (3, 1, 7, 0, 2, 99),
    (4, 1, 8, 0, 1, 30),
    (5, 1, 7, 0, 0, 11),
], ttl=5, capacity=3)
```

```python
[
    ("applied", 1, 11),
    ("applied", 2, 22),
    ("applied", 1, 11),
    ("conflict", None, None),
    ("stale", 2, 22),
    ("stale", 2, 22),
]
```

The clients can both use key `7`. Client `1` first replays its original success, then gets a conflict for a different payload. At time `5` its original receipt expires and the retry is evaluated against version `2`.

## Example 2

```python
solve([4], [
    (0, 1, 1, 0, 0, 4),
    (0, 1, 2, 0, 0, 9),
    (1, 1, 1, 0, 0, 4),
    (2, 1, 3, 0, 1, 8),
    (3, 1, 2, 0, 0, 9),
    (4, 1, 1, 0, 2, 4),
], ttl=20, capacity=2)
```

```python
[
    ("applied", 1, 4),
    ("stale", 1, 4),
    ("applied", 1, 4),
    ("applied", 2, 8),
    ("stale", 2, 8),
    ("applied", 3, 4),
]
```

The first request increments the version even though it writes `4` over `4`. The replay at time `1` makes key `1` most recently used, so the fresh receipt at time `2` evicts key `2`. The next request for key `2` gets the current stale response and evicts key `1`.

## Complexity target

With `N` requests, `U` distinct settings that receive an applied write, and receipt capacity `C`, aim for `O(N + 1)` total expected time and `O(U + min(C, N) + 1)` auxiliary space, excluding the input and returned list. Assume expected constant-time hash table operations. An input with zero requests returns `[]`.

## Run the checker

```powershell
python check.py --solution "C:\path\to\solution.py"
python check.py --solution "C:\path\to\solution.py" --benchmark
```
