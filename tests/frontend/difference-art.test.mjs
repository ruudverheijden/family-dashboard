import assert from 'node:assert/strict';
import { test } from 'node:test';
import { picturePair } from '../../app/static/js/games/difference-art.js';

const size = 1024;
const position = (x, y) => (y * size + x) * 4;

test('raster differences preserve pixel alignment and opacity, including odd widths and clipped edges', async (t) => {
  // A coordinate-dependent opaque source makes even a one-pixel shift observable.
  const source = new Uint8ClampedArray(size * size * 4);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      source.set([150 + (x % 97), 40 + (y % 59), 40 + (y % 59), 255], position(x, y));
    }
  }
  let reads = 0;
  let writes = 0;
  class RasterCanvas {
    pixels = new Uint8ClampedArray(source.length);
    getContext() {
      return {
        drawImage: (image, ...args) => {
          assert.deepEqual(args.slice(0, 2), [0, 0]);
          this.pixels.set(image.pixels);
        },
        getImageData: (...rect) => {
          // No variable-stride subrectangle transfers or patch canvases.
          assert.deepEqual(rect, [0, 0, size, size]);
          reads++;
          return { data: this.pixels.slice(), width: size, height: size };
        },
        putImageData: (image, ...offset) => {
          assert.deepEqual(offset, [0, 0]);
          assert.equal(image.data.length, source.length);
          this.pixels.set(image.data);
          writes++;
        }
      };
    }
  }
  const oldImage = globalThis.Image;
  const oldDocument = globalThis.document;
  t.after(() => {
    globalThis.Image = oldImage;
    globalThis.document = oldDocument;
  });
  globalThis.Image = class {
    pixels = source;
    async decode() {}
  };
  globalThis.document = { createElement: () => new RasterCanvas() };

  const tint = (x, y, rx, ry) => ({ kind: 'tint', x, y, rx, ry, hue: 0, shift: 120 });
  const details = [
    tint(21.3, 37.2, 4.7, 3.8),
    tint(1.1, 98.5, 3.5, 4.1),
    { kind: 'clone', x: 65, y: 60, rx: 4.3, ry: 2.8, source_x: 21.3, source_y: 37.2 }
  ];
  const [left, right] = await picturePair({ scene: 'test-alignment', details });
  assert.equal(reads, 2);
  assert.equal(writes, 1);
  assert.deepEqual(left.pixels, source);

  const pixel = (buffer, x, y) => [...buffer.slice(position(x, y), position(x, y) + 4)];
  for (const detail of details.slice(0, 2)) {
    const x = Math.round((detail.x * size) / 100);
    const y = Math.round((detail.y * size) / 100);
    const [r, g, b] = pixel(source, x, y);
    assert.deepEqual(pixel(right.pixels, x, y), [g, r, b, 255]);
  }
  const clone = details[2];
  const coordinate = (n) => Math.round((n * size) / 100);
  assert.deepEqual(
    pixel(right.pixels, coordinate(clone.x), coordinate(clone.y)),
    pixel(source, coordinate(clone.source_x), coordinate(clone.source_y))
  );
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const i = position(x, y);
      assert.equal(right.pixels[i + 3], 255);
      const inside = details.some(
        (d) =>
          Math.hypot((x / 10.24 - d.x) / (d.rx + 0.2), (y / 10.24 - d.y) / (d.ry + 0.2)) < 1
      );
      if (!inside) {
        for (let c = 0; c < 3; c++) assert.equal(right.pixels[i + c], source[i + c]);
      }
    }
  }
});
