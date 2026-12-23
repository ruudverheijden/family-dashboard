import assert from 'node:assert/strict';
import { test } from 'node:test';
import { editNumber, keypadMarkup } from '../../app/static/js/games/number-pad.js';

test('decimal keypad handles zero, two digits, deletion and invalid keys', () => {
  assert.equal(editNumber('', '0'), '0');
  assert.equal(editNumber('0', '2'), '2');
  assert.equal(editNumber('1', '2'), '12');
  assert.equal(editNumber('12', '3'), '12');
  assert.equal(editNumber('12', 'delete'), '1');
  assert.equal(editNumber('0', 'delete'), '');
  for (const key of ['-', '+', '.', 'a', '12', '１', 'confirm']) {
    assert.equal(editNumber('1', key), '1');
  }
  assert.deepEqual(
    [...keypadMarkup().matchAll(/data-number-key="([^"]+)"/g)].map((match) => match[1]),
    ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'delete', '0', 'confirm']
  );
});
