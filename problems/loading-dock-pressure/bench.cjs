'use strict';

const assert = require('node:assert/strict');
const { resolve } = require('node:path');
const { performance } = require('node:perf_hooks');
const solutionPath = process.env.PRACTICE_SOLUTION;
const { trackDockPressure } = require(solutionPath ? resolve(solutionPath) : './starter/javascript/solution.cjs');

const bookingCount = Number(process.argv[2] ?? 100_000);
if (!Number.isInteger(bookingCount) || bookingCount < 1 || bookingCount > 100_000) {
  throw new RangeError('Pass a booking count between 1 and 100,000.');
}

const slotCount = bookingCount * 2;
const trucksPerBooking = 1_000_000;
const operations = [];
// These ranges nest around the middle. Booking and canceling in reverse order
// lets us predict each snapshot from the number of active bookings alone.
for (let index = 0; index < bookingCount; index++) {
  operations.push({
    type: 'book', id: String(index), start: index, end: slotCount - index,
    trucks: trucksPerBooking,
  });
}
for (let index = bookingCount - 1; index >= 0; index--) {
  operations.push({ type: 'cancel', id: String(index) });
}

const start = performance.now();
const snapshots = trackDockPressure(slotCount, operations);
const elapsedMs = performance.now() - start;
const peakRssMiB = process.resourceUsage().maxRSS / 1024;

assert.ok(Array.isArray(snapshots), 'Return an array of snapshots.');
assert.equal(snapshots.length, operations.length, 'Return one snapshot per operation.');
for (let index = 0; index < operations.length; index++) {
  const active = Math.min(index + 1, operations.length - index - 1);
  const expected = { peak: active * trucksPerBooking, firstSlot: Math.max(0, active - 1) };
  assert.deepEqual(snapshots[index], expected, `Snapshot after operation ${index}`);
}

console.log(`${slotCount.toLocaleString()} slots, ${operations.length.toLocaleString()} operations verified`);
console.log(`Solution time: ${elapsedMs.toFixed(2)} ms`);
console.log(`Peak process RSS (through solution return): ${peakRssMiB.toFixed(2)} MiB`);
