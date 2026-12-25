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

function recolor(ctx, detail) {
  const cx = px(detail.x);
  const cy = px(detail.y);
  const rx = px(detail.rx);
  const ry = px(detail.ry);
  const left = Math.max(0, Math.floor(cx - rx));
  const top = Math.max(0, Math.floor(cy - ry));
  const width = Math.min(SIZE, Math.ceil(cx + rx)) - left;
  const height = Math.min(SIZE, Math.ceil(cy + ry)) - top;
  const image = ctx.getImageData(left, top, width, height);
  const data = image.data;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const i = (y * width + x) * 4;
      const r = data[i],
        g = data[i + 1],
        b = data[i + 2];
      const max = Math.max(r, g, b),
        min = Math.min(r, g, b);
      const chroma = max - min;
      if (chroma < 22) continue;
      const hue = hueOf(r, g, b, max, chroma);
      const delta = Math.abs(((hue - detail.hue + 540) % 360) - 180);
      const edge = Math.hypot((left + x - cx) / rx, (top + y - cy) / ry);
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
  ctx.putImageData(image, left, top);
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

function clone(ctx, source, d) {
  const rx = Math.round(px(d.rx)),
    ry = Math.round(px(d.ry));
  const patch = document.createElement('canvas');
  patch.width = rx * 2;
  patch.height = ry * 2;
  const p = patch.getContext('2d');
  p.drawImage(
    source,
    px(d.source_x) - rx,
    px(d.source_y) - ry,
    rx * 2,
    ry * 2,
    0,
    0,
    rx * 2,
    ry * 2
  );
  p.globalCompositeOperation = 'destination-in';
  p.translate(rx, ry);
  p.scale(rx, ry);
  const mask = p.createRadialGradient(0, 0, 0.7, 0, 0, 1);
  mask.addColorStop(0, 'black');
  mask.addColorStop(1, 'transparent');
  p.fillStyle = mask;
  p.fillRect(-1, -1, 2, 2);
  ctx.drawImage(patch, Math.round(px(d.x)) - rx, Math.round(px(d.y)) - ry);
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
  for (const detail of board.details) {
    if (detail.kind === 'tint') recolor(ctx, detail);
    else if (detail.kind === 'stamp') stamp(ctx, detail);
    else if (detail.kind === 'clone') clone(ctx, original, detail);
  }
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
