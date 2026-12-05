# Warehouse Reconciliation

A warehouse starts with zero units of every SKU. You receive a log of stock adjustments and physical counts. Find the first time each SKU's physical count disagrees with the quantity in the log.

Process events in the order given. Each event has a `type`, a `sku`, and a `quantity`.

- An `adjust` event adds its quantity to the current stock for that SKU. The quantity can be negative.
- A `count` event compares the physical quantity to the current stock. If this is the SKU's first discrepancy, record its SKU, zero-based event index, expected stock, and observed stock. Every count then sets the SKU's current stock to the observed quantity.

Return the recorded discrepancies in event order. Return an empty list if every count agrees. The input contains valid events, and quantities for `count` events are nonnegative.

## Example 1

Input

```json
[
  {"type":"adjust","sku":"tape","quantity":8},
  {"type":"count","sku":"tape","quantity":6},
  {"type":"adjust","sku":"tape","quantity":-2},
  {"type":"count","sku":"tape","quantity":3},
  {"type":"count","sku":"labels","quantity":2}
]
```

Output

```json
[
  {"sku":"tape","event_index":1,"expected":8,"observed":6},
  {"sku":"labels","event_index":4,"expected":0,"observed":2}
]
```

## Example 2

Input

```json
[
  {"type":"count","sku":"labels","quantity":0},
  {"type":"adjust","sku":"tape","quantity":5},
  {"type":"adjust","sku":"tape","quantity":-1},
  {"type":"count","sku":"tape","quantity":4}
]
```

Output

```json
[]
```

## Complexity target

With `E` events and `S` distinct SKUs, aim for `O(E)` expected time and `O(S)` auxiliary space, excluding the returned list.
