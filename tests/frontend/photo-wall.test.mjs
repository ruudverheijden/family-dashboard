import assert from 'node:assert/strict';
import { test } from 'node:test';
import { wallLayout } from '../../app/static/js/photo-wall.js';

test('photo wall lays out mixed aspect ratios without overlapping or leaving the stage', () => {
  for (const [width, height] of [
    [1920, 900],
    [900, 1600],
    [390, 650]
  ]) {
    for (const dynamic of [true, false]) {
      for (const ratios of [
        [1.8, 0.6],
        [1.8, 0.6, 1.3],
        [0.6, 1.8, 0.6, 1.8]
      ]) {
        const boxes = wallLayout(ratios, width, height, dynamic).map((box) =>
          Object.fromEntries(Object.entries(box).map(([key, value]) => [key, parseFloat(value)]))
        );
        assert.equal(boxes.length, ratios.length);
        for (const [i, a] of boxes.entries()) {
          assert.ok(a.width > 0 && a.height > 0);
          assert.ok(a.left >= 0 && a.top >= 0);
          assert.ok(a.left + a.width <= width && a.top + a.height <= height);
          for (const b of boxes.slice(i + 1)) {
            assert.ok(
              a.left + a.width <= b.left ||
                b.left + b.width <= a.left ||
                a.top + a.height <= b.top ||
                b.top + b.height <= a.top
            );
          }
        }
      }
    }
  }
});

test('fixed layout is independent of photo aspect ratios', () => {
  assert.deepEqual(
    wallLayout([0.6, 1.8, 0.6], 1920, 900, false),
    wallLayout([1.8, 0.6, 1.8], 1920, 900, false)
  );
});
