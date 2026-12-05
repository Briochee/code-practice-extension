'use strict';

/**
 * @typedef {{type: 'book', id: string, start: number, end: number, trucks: number}
 *   | {type: 'cancel', id: string}} Operation
 * @typedef {{peak: number, firstSlot: number}} Snapshot
 * @param {number} slotCount
 * @param {Operation[]} operations
 * @returns {Snapshot[]}
 */
function trackDockPressure(slotCount, operations) {
  throw new Error('Implement trackDockPressure in your editable solution.cjs.');
}

module.exports = { trackDockPressure };
