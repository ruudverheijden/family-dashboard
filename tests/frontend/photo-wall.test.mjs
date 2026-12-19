import assert from 'node:assert/strict';
import { test } from 'node:test';
import { wallLayout } from '../../app/static/js/photo-wall.js';

const epsilon = 0.00001;

function numericBox(box) {
  return Object.fromEntries(Object.entries(box).map(([key, value]) => [key, parseFloat(value)]));
}

function rotatedBounds(box) {
  const radians = (box.rotate * Math.PI) / 180;
  const sin = Math.abs(Math.sin(radians));
  const cos = Math.abs(Math.cos(radians));
  const width = box.width * cos + box.height * sin;
  const height = box.height * cos + box.width * sin;
  return {
    left: box.left + (box.width - width) / 2,
    top: box.top + (box.height - height) / 2,
    width,
    height
  };
}

test('photo wall fits the original image inside its rotated white frame without overlap', () => {
  for (const [width, height] of [
    [1920, 900],
    [900, 1600],
    [390, 650],
    [1280, 420]
  ]) {
    for (const dynamic of [true, false]) {
      for (const ratios of [
        [1.8, 0.6],
        [1.8, 0.6, 1.3],
        [0.6, 1.8, 0.6, 1.8],
        [3.2, 2.4, 1.8, 1.5],
        [0.3, 0.4, 0.5, 0.6],
        [10, 0.1, 2.4]
      ]) {
        const angles = [-3, 2, -1.5, 3].slice(0, ratios.length);
        const captions = angles.map((_, i) => i % 2 === 0);
        const boxes = wallLayout(ratios, width, height, dynamic, angles, captions).map(numericBox);
        assert.equal(boxes.length, ratios.length);
        for (const [i, box] of boxes.entries()) {
          assert.ok(box.borderWidth > 0);
          assert.equal(box.rotate, angles[i]);
          assert.equal(box.captionHeight > 0, captions[i]);
          const photoRatio =
            (box.width - 2 * box.borderWidth) /
            (box.height - 2 * box.borderWidth - box.captionHeight);
          assert.ok(Math.abs(photoRatio - ratios[i]) < epsilon);
          const a = rotatedBounds(box);
          assert.ok(a.width > 0 && a.height > 0);
          assert.ok(a.left >= 0 && a.top >= 0);
          assert.ok(a.left + a.width <= width && a.top + a.height <= height);
          for (const b of boxes.slice(i + 1).map(rotatedBounds)) {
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

test('fixed layout retains the same print centers for different aspect ratios and angles', () => {
  const centers = (ratios, angles) =>
    wallLayout(ratios, 1920, 900, false, angles)
      .map(numericBox)
      .map((box) => [box.left + box.width / 2, box.top + box.height / 2]);
  for (const [i, [x, y]] of centers([0.6, 1.8, 0.6], [-3, 1, 2]).entries()) {
    const [otherX, otherY] = centers([1.8, 0.6, 1.8], [3, -2, 1])[i];
    assert.ok(Math.abs(x - otherX) < epsilon && Math.abs(y - otherY) < epsilon);
  }
});

test('a panoramic print remains substantial beside mixed portrait and landscape prints', () => {
  const boxes = wallLayout([1.42, 3.53, 0.73, 1.89], 1886, 870, true, [2, -1, -2, 3]).map(
    numericBox
  );
  const areas = boxes.map((box) => box.width * box.height);
  assert.ok(Math.min(...areas) / Math.max(...areas) > 0.15);
  assert.ok(areas.reduce((sum, area) => sum + area, 0) > 1886 * 870 * 0.45);
});
