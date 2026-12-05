'use strict';

const assert = require('node:assert/strict');
const { resolve } = require('node:path');
const test = require('node:test');
const solutionPath = process.env.PRACTICE_SOLUTION;
const { trackDockPressure } = require(solutionPath ? resolve(solutionPath) : './starter/javascript/solution.cjs');

test('overlapping bookings, cancellations, and ID reuse', () => {
  assert.deepEqual(trackDockPressure(6, [
    { type: 'book', id: 'paint', start: 1, end: 4, trucks: 2 },
    { type: 'book', id: 'tiles', start: 3, end: 6, trucks: 3 },
    { type: 'cancel', id: 'paint' },
    { type: 'book', id: 'paint', start: 0, end: 2, trucks: 3 },
    { type: 'cancel', id: 'tiles' },
    { type: 'cancel', id: 'paint' },
  ]), [
    { peak: 2, firstSlot: 1 },
    { peak: 5, firstSlot: 3 },
    { peak: 3, firstSlot: 3 },
    { peak: 3, firstSlot: 0 },
    { peak: 3, firstSlot: 0 },
    { peak: 0, firstSlot: 0 },
  ]);
});

test('touching ranges share no slot and ties go to the earliest slot', () => {
  assert.deepEqual(trackDockPressure(5, [
    { type: 'book', id: 'crates', start: 2, end: 5, trucks: 4 },
    { type: 'book', id: 'pallets', start: 0, end: 2, trucks: 4 },
    { type: 'book', id: 'tools', start: 1, end: 4, trucks: 1 },
    { type: 'cancel', id: 'pallets' },
  ]), [
    { peak: 4, firstSlot: 2 },
    { peak: 4, firstSlot: 0 },
    { peak: 5, firstSlot: 1 },
    { peak: 5, firstSlot: 2 },
  ]);
});

test('one slot with duplicate ranges under different IDs', () => {
  assert.deepEqual(trackDockPressure(1, [
    { type: 'book', id: 'a', start: 0, end: 1, trucks: 1 },
    { type: 'book', id: 'b', start: 0, end: 1, trucks: 1 },
    { type: 'cancel', id: 'a' },
  ]), [
    { peak: 1, firstSlot: 0 },
    { peak: 2, firstSlot: 0 },
    { peak: 1, firstSlot: 0 },
  ]);
});

test('no operations yield no snapshots', () => {
  assert.deepEqual(trackDockPressure(5, []), []);
});
