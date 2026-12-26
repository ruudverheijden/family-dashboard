// Render local modifications on an identical copy of the bundled illustration.
// The cache keeps exactly one pair; moving, hinting and polling reuse it.
let cached;
const SIZE = 1024;
const px = (value) => (value * SIZE) / 100;
const clamp = (value) => Math.max(0, Math.min(1, value));

function canvas() {
  const element = document.createElement('canvas');
  element.width = element.height = SIZE;
  return element;
}

function hueOf(r, g, b, max, chroma) {
  if (!chroma) return 0;
  let sector =
    max === r ? (g - b) / chroma : max === g ? 2 + (b - r) / chroma : 4 + (r - g) / chroma;
  return (sector * 60 + 360) % 360;
}

function recolor(data, detail) {
  const cx = px(detail.x);
  const cy = px(detail.y);
  const rx = px(detail.rx);
  const ry = px(detail.ry);
  const left = Math.max(0, Math.floor(cx - rx));
  const top = Math.max(0, Math.floor(cy - ry));
  const right = Math.min(SIZE, Math.ceil(cx + rx));
  const bottom = Math.min(SIZE, Math.ceil(cy + ry));
  for (let y = top; y < bottom; y++) {
    for (let x = left; x < right; x++) {
      const i = (y * SIZE + x) * 4;
      const r = data[i],
        g = data[i + 1],
        b = data[i + 2];
      const max = Math.max(r, g, b),
        min = Math.min(r, g, b);
      const chroma = max - min;
      if (chroma < 22) continue;
      const hue = hueOf(r, g, b, max, chroma);
      const delta = Math.abs(((hue - detail.hue + 540) % 360) - 180);
      const edge = Math.hypot((x - cx) / rx, (y - cy) / ry);
      const weight = clamp((48 - delta) / 22) * clamp((1 - edge) * 7) * clamp((chroma - 22) / 27);
      if (!weight) continue;
      const sector = ((hue + detail.shift + 360) % 360) / 60;
      const secondary = chroma * (1 - Math.abs((sector % 2) - 1));
      const color = [
        [chroma, secondary, 0],
        [secondary, chroma, 0],
        [0, chroma, secondary],
        [0, secondary, chroma],
        [secondary, 0, chroma],
        [chroma, 0, secondary]
      ][Math.floor(sector)];
      for (let channel = 0; channel < 3; channel++)
        data[i + channel] = data[i + channel] * (1 - weight) + (min + color[channel]) * weight;
    }
  }
}

function stamp(ctx, d) {
  ctx.save();
  ctx.translate(px(d.x), px(d.y));
  ctx.scale(px(d.rx) * 0.83, px(d.ry) * 0.83);
  ctx.beginPath();
  if (d.shape === 'star') {
    for (let i = 0; i < 10; i++) {
      const angle = -Math.PI / 2 + (i * Math.PI) / 5;
      const radius = i % 2 ? 0.46 : 1;
      const x = Math.cos(angle) * radius,
        y = Math.sin(angle) * radius;
      if (i) ctx.lineTo(x, y);
      else ctx.moveTo(x, y);
    }
    ctx.closePath();
  } else if (d.shape === 'heart') {
    ctx.moveTo(0, 0.95);
    ctx.bezierCurveTo(-2, -0.5, -0.5, -1.7, 0, -0.5);
    ctx.bezierCurveTo(0.5, -1.7, 2, -0.5, 0, 0.95);
    ctx.closePath();
  } else {
    ctx.ellipse(0, 0, 0.98, 0.98, 0, 0, Math.PI * 2);
  }
  ctx.fillStyle = d.color;
  ctx.globalAlpha = 0.92;
  ctx.fill();
  ctx.clip();
  const light = ctx.createLinearGradient(-1, -1, 0.8, 1);
  light.addColorStop(0, 'rgba(255,255,255,.32)');
  light.addColorStop(0.6, 'rgba(255,255,255,0)');
  light.addColorStop(1, 'rgba(0,0,0,.13)');
  ctx.fillStyle = light;
  ctx.fillRect(-1, -1, 2, 2);
  ctx.restore();
}

function clone(data, source, d) {
  const cx = Math.round(px(d.x));
  const cy = Math.round(px(d.y));
  const sx = Math.round(px(d.source_x));
  const sy = Math.round(px(d.source_y));
  const rx = Math.round(px(d.rx));
  const ry = Math.round(px(d.ry));
  for (let y = Math.max(-ry, -cy, -sy); y < Math.min(ry, SIZE - cy, SIZE - sy); y++) {
    for (let x = Math.max(-rx, -cx, -sx); x < Math.min(rx, SIZE - cx, SIZE - sx); x++) {
      const weight = clamp((1 - Math.hypot((x + 0.5) / rx, (y + 0.5) / ry)) / 0.3);
      if (!weight) continue;
      const i = ((cy + y) * SIZE + cx + x) * 4;
      const j = ((sy + y) * SIZE + sx + x) * 4;
      for (let channel = 0; channel < 3; channel++)
        data[i + channel] = data[i + channel] * (1 - weight) + source[j + channel] * weight;
    }
  }
}

async function makePair(board) {
  const image = new Image();
  image.src = `/static/images/differences/${encodeURIComponent(board.scene)}.jpg`;
  await image.decode();
  const original = canvas(),
    changed = canvas();
  original.getContext('2d').drawImage(image, 0, 0, SIZE, SIZE);
  const ctx = changed.getContext('2d', { willReadFrequently: true });
  ctx.drawImage(original, 0, 0);
  // Keep the full canvas stride for pixel reads and writes. Small, unaligned
  // rectangles and composited patches can produce seams on some WebViews.
  let raster, source;
  const flush = () => {
    if (!raster) return;
    ctx.putImageData(raster, 0, 0);
    raster = null;
  };
  for (const detail of board.details) {
    if (detail.kind === 'stamp') {
      flush();
      stamp(ctx, detail);
    } else if (detail.kind === 'tint' || detail.kind === 'clone') {
      raster ??= ctx.getImageData(0, 0, SIZE, SIZE);
      if (detail.kind === 'tint') recolor(raster.data, detail);
      else {
        source ??= original.getContext('2d').getImageData(0, 0, SIZE, SIZE).data;
        clone(raster.data, source, detail);
      }
    }
  }
  flush();
  return [original, changed];
}

export function picturePair(board) {
  const key = JSON.stringify([board.scene, board.details]);
  if (cached?.key !== key) {
    const promise = makePair(board).catch((error) => {
      if (cached?.key === key) cached = null;
      throw error;
    });
    cached = { key, promise };
  }
  return cached.promise;
}
