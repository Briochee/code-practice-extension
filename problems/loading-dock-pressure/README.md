# Loading Dock Pressure

A dispatch service needs to know how many trucks could show up at its busiest time slot. Bookings arrive and get canceled throughout the day. After every change, return the busiest slot's truck count and the earliest slot with that count.

Implement `trackDockPressure(slotCount, operations)` in JavaScript. Slots are integers from `0` through `slotCount - 1`, and they all start with zero trucks. Process operations in input order.

- `{ type: 'book', id, start, end, trucks }` adds `trucks` to every slot in `[start, end)`. The ID is currently inactive.
- `{ type: 'cancel', id }` removes the active booking with that ID, undoing all of its contributions. The same ID can be booked again with different details after cancellation.
- After each operation, append `{ peak, firstSlot }`. `peak` is the maximum across **all** slots, and `firstSlot` is the smallest index attaining it. An empty dock yields `{ peak: 0, firstSlot: 0 }`. Zero operations yield `[]`.

All inputs are valid. `1 <= slotCount <= 200,000`, `0 <= operations.length <= 200,000`, and each booking has `0 <= start < end <= slotCount` and an integer `1 <= trucks <= 1,000,000`. IDs are strings of 1 to 32 characters. You may read the input array in advance.

## Example 1

```js
trackDockPressure(6, [
  { type: 'book', id: 'paint', start: 1, end: 4, trucks: 2 },
  { type: 'book', id: 'tiles', start: 3, end: 6, trucks: 3 },
  { type: 'cancel', id: 'paint' },
  { type: 'book', id: 'paint', start: 0, end: 2, trucks: 3 },
  { type: 'cancel', id: 'tiles' },
  { type: 'cancel', id: 'paint' },
]);
```

```js
[
  { peak: 2, firstSlot: 1 },
  { peak: 5, firstSlot: 3 },
  { peak: 3, firstSlot: 3 },
  { peak: 3, firstSlot: 0 },
  { peak: 3, firstSlot: 0 },
  { peak: 0, firstSlot: 0 },
]
```

## Example 2

```js
trackDockPressure(5, [
  { type: 'book', id: 'crates', start: 2, end: 5, trucks: 4 },
  { type: 'book', id: 'pallets', start: 0, end: 2, trucks: 4 },
  { type: 'book', id: 'tools', start: 1, end: 4, trucks: 1 },
  { type: 'cancel', id: 'pallets' },
]);
```

```js
[
  { peak: 4, firstSlot: 2 },
  { peak: 4, firstSlot: 0 },
  { peak: 5, firstSlot: 1 },
  { peak: 5, firstSlot: 2 },
]
```

## Complexity target

With `S` slots, `M` operations, and at most `A` simultaneously active bookings, aim for `O(S + M log(S + 1))` total time, assuming constant expected time for ID lookups. Use `O(S + A)` auxiliary space, excluding input and output.

## Run the checks

Open **Loading Dock Pressure** in **Explorer → Practice**. Right-click the opened `solution.cjs` editor tab and choose **Copy Path**. In PowerShell, from the `problems/loading-dock-pressure` directory, set `PRACTICE_SOLUTION` to that path and run the checks with Node.js 20 or later. The environment variable points both scripts at your private solution file.

```powershell
$env:PRACTICE_SOLUTION = 'C:\path\to\your\solution.cjs'
node --test test.cjs
node bench.cjs
node bench.cjs 10000
```

The first command checks both examples and edge cases. The benchmark defaults to 200,000 slots and 200,000 operations. Its optional argument is the number of bookings, from 1 to 100,000. The benchmark checks every result, reports elapsed solution time, and prints the Node process's peak resident memory. Peak RSS includes the runtime, generated input, and output. Use multiple sizes to compare growth alongside your complexity analysis.
