> **Stop before reading.** First write down your approach, run the tests, and try a benchmark. If you’re still stuck, record where your reasoning breaks down. Open this file when you’re ready to compare or review your work.

# Reference solution

Keep the live receipts in two orders. One order tracks creation for expiration and the other tracks most recent use for eviction. A fixed TTL and nondecreasing request times put deadlines in creation order, even when some timestamps are equal. A replay moves only the entry in the recency order. Delete a receipt from both orders when it expires or gets evicted.

```python
from collections import OrderedDict


def solve(initial_values, requests, ttl, capacity):
    settings = {}
    deadlines = OrderedDict()
    recent = OrderedDict()
    responses = []

    for time, client, key, setting, expected_version, new_value in requests:
        while deadlines:
            oldest = next(iter(deadlines))
            if deadlines[oldest] > time:
                break
            del deadlines[oldest]
            del recent[oldest]

        identity = (client, key)
        payload = (setting, expected_version, new_value)
        if identity in recent:
            original_payload, response = recent[identity]
            if payload == original_payload:
                recent.move_to_end(identity)
                responses.append(response)
            else:
                responses.append(("conflict", None, None))
            continue

        version, value = settings.get(setting, (0, initial_values[setting]))
        if version == expected_version:
            version += 1
            value = new_value
            settings[setting] = (version, value)
            response = ("applied", version, value)
        else:
            response = ("stale", version, value)

        deadlines[identity] = time + ttl
        recent[identity] = (payload, response)
        if len(recent) > capacity:
            evicted, _ = recent.popitem(last=False)
            del deadlines[evicted]
        responses.append(response)

    return responses
```

Before handling a request, removing expired receipts from the front of `deadlines` leaves exactly the live receipts. A matching identity and payload returns the stored response and updates its recency. A conflicting payload leaves both orders intact. With no live receipt, `settings` gives the latest applied state for the requested setting, and the initial value supplies version `0` for settings with no applied write. Appending a fresh receipt to both orders and evicting from the front of `recent` maintains both invariants for the next request.

Each fresh receipt enters both maps once and is removed at most once. There is at most one unsuccessful expiration check per request. Total time is `O(N + 1)` in expectation, which meets the `Omega(N + 1)` bound from returning one response per request. The two receipt maps contain at most `min(C, N)` entries each after processing a request. The settings map tracks only applied writes, giving `O(U + min(C, N) + 1)` auxiliary space. The duplicate map entries let either removal order delete the corresponding entry directly and keep memory bounded during repeated evictions.
