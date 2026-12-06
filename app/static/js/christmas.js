import { state } from './state.js';
import { esc, today } from './helpers.js';

let lastSeasonKey = '';
const previousSteps = new Map();

export function christmasStatus(day, mode = 'auto') {
  const [, month, date] = day.split('-').map(Number);
  const active = mode === 'on' || (mode === 'auto' && month === 12 && date >= 6 && date <= 26);
  let caption = 'Kerstsfeer in huis';
  if (month === 12 && date < 24) caption = `Nog ${25 - date} nachtjes tot kerst`;
  if (month === 12 && date === 24) caption = 'Morgen is het kerst!';
  if (month === 12 && (date === 25 || date === 26)) caption = 'Fijne kerst!';
  return { active, caption };
}

export function updateChristmas() {
  const day = today();
  const mode = state.screen.christmas || 'auto';
  const { active, caption } = christmasStatus(day, mode);
  document.documentElement.classList.toggle('christmas', active);
  const brandCaption = document.querySelector('#brand-caption');
  const text = active ? caption : state.data?.config.brand_subtitle || '';
  if (brandCaption && brandCaption.textContent !== text) brandCaption.textContent = text;
  const key = `${day}/${mode}/${state.member}`;
  if (key !== lastSeasonKey) previousSteps.clear();
  lastSeasonKey = key;
  document.querySelectorAll('[data-christmas-run]').forEach((tree) => {
    const runId = tree.dataset.christmasRun;
    const done = [...tree.querySelectorAll('[data-ornament]')].map((ball) => ball.dataset.ornament);
    const previous = previousSteps.get(runId);
    if (active && previous) {
      tree.querySelectorAll('[data-ornament]').forEach((ball) => {
        if (!previous.has(ball.dataset.ornament)) ball.classList.add('christmas-ornament-new');
      });
    }
    previousSteps.set(runId, new Set(done));
  });
}

export function christmasTree(run) {
  const total = run.body.steps.length;
  const complete = total > 0 && run.done.length === total;
  const rows = Math.ceil(Math.sqrt(total));
  const balls = run.done
    .map((index) => {
      const row = Math.floor(Math.sqrt(index));
      const position = index - row * row;
      const count = 2 * row + 1;
      const y = 28 + (row / Math.max(1, rows - 1)) * 55;
      const width = (y - 10) * 0.8;
      const x = 50 + ((position + 0.5) / count - 0.5) * width;
      return `<i data-ornament="${index}" style="left:${x}%;top:${y}%;--ball-color:${['#db5547', '#f3cf70', '#e9e2d5'][index % 3]}"></i>`;
    })
    .join('');
  return `<div class="christmas-routine" aria-hidden="true"><div class="christmas-tree" data-christmas-run="${esc(run.id)}"><span class="christmas-tree-trunk"></span><span class="christmas-tree-leaves"></span>${balls}${complete ? '<span class="christmas-tree-star">★</span>' : ''}</div><span>${complete ? 'Je boom is klaar!' : 'Bij elke stap een kerstbal'}</span></div>`;
}
