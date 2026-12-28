import { state } from './state.js';
import { esc, today } from './helpers.js';

let lastSeasonKey = '';
const previousSteps = new Map();
const smallTreePositions = [
  [78, 56],
  [48, 85],
  [91, 101],
  [52, 119]
];

export const christmasCelebration = {
  id: 'christmas',
  icons: ['🎅', '🎄', '🎁', '🔔', '❄️', '⭐']
};

export function christmasStatus(day, mode = 'auto') {
  const [, month, date] = day.split('-').map(Number);
  const inSeason = (month === 12 && date >= 6) || (month === 1 && date <= 6);
  const active = mode === 'on' || (mode === 'auto' && inSeason);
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
      const height = 55 + (row / Math.max(1, rows - 1)) * 66;
      const width = (height - 24) * 1.15;
      const [x, y] =
        total <= smallTreePositions.length
          ? smallTreePositions[index]
          : [73 + ((position + 0.5) / count - 0.5) * width, height];
      return `<i data-ornament="${index}"${index % 2 ? ' class="gold"' : ''} style="left:${(x / 146) * 100}%;top:${(y / 166) * 100}%"></i>`;
    })
    .join('');
  return `<div class="christmas-routine" aria-hidden="true"><div class="christmas-tree${total > 12 ? ' dense' : ''}" data-christmas-run="${esc(run.id)}">${balls}${complete ? '<span class="christmas-tree-star"></span>' : ''}</div><span>${complete ? 'Je boom is klaar!' : 'Bij elke stap een kerstbal'}</span></div>`;
}
