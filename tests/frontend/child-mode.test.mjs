import assert from 'node:assert/strict';
import { test } from 'node:test';

globalThis.matchMedia = () => ({ matches: false });
const { childModeView, childRewardsView } = await import('../../app/static/js/child-mode.js');
const { taskRow, routineDetailCard } = await import('../../app/static/js/calendar.js');
const { state } = await import('../../app/static/js/state.js');

function setup() {
  state.day = '2026-12-06';
  state.member = 'alex';
  state.childMode = true;
  state.data = {
    config: { timezone: 'Europe/Amsterdam' },
    members: [{ id: 'alex', name: 'Alex', role: 'child' }],
    tasks: [],
    rewards: [],
    reward_requests: [],
    balances: {},
    runs: [
      {
        id: 'task',
        kind: 'tasks',
        member: 'alex',
        day: state.day,
        template_id: 'task-template',
        done: [0],
        body: { title: 'Opruimen', members: ['alex'], repeat: 'daily' }
      },
      {
        id: 'routine',
        kind: 'routines',
        member: 'alex',
        day: state.day,
        template_id: 'routine-template',
        done: [0],
        body: { title: 'Ochtend', steps: [{ text: 'Poetsen' }, { text: 'Aankleden' }] }
      }
    ]
  };
}

function button(html, label) {
  const result = [...html.matchAll(/<button\b[^>]*>/g)].find(([tag]) =>
    tag.includes(`aria-label="${label}"`)
  );
  assert.ok(result, `Button '${label}' must be present`);
  return result[0];
}

test('completed child tasks and steps are locked while unfinished steps remain available', () => {
  setup();
  const html = childModeView();
  for (const label of ['Afgerond Opruimen', 'Afgerond Poetsen voor Alex']) {
    const control = button(html, label);
    assert.match(control, /\bdisabled\b/);
    assert.match(control, /aria-pressed="true"/);
  }
  assert.doesNotMatch(button(html, 'Voltooi Aankleden voor Alex'), /\bdisabled\b/);
  assert.doesNotMatch(html, /aria-label="Heropen/);
});

test('parent controls allow corrections and fresh daily runs can be completed again', () => {
  setup();
  state.childMode = false;
  assert.doesNotMatch(button(taskRow(state.data.runs[0]), 'Heropen Opruimen'), /\bdisabled\b/);
  assert.doesNotMatch(
    button(routineDetailCard([state.data.runs[1]]), 'Heropen Poetsen voor Alex'),
    /\bdisabled\b/
  );
  state.childMode = true;
  state.day = '2026-12-07';
  state.data.runs = state.data.runs.map((run) => ({
    ...run,
    id: run.id + '-next',
    day: state.day,
    done: []
  }));
  const html = childModeView();
  assert.doesNotMatch(button(html, 'Voltooi Opruimen'), /\bdisabled\b/);
  assert.doesNotMatch(button(html, 'Voltooi Poetsen voor Alex'), /\bdisabled\b/);
});

test('run click handlers ignore completed child steps and repeated pending clicks', async () => {
  setup();
  const { bindContent } = await import('../../app/static/js/shell.js');
  const completed = { dataset: { run: 'task', step: '0' }, disabled: false };
  const pending = { dataset: { run: 'routine', step: '1' }, disabled: true };
  const closeButton = {};
  const profileSwitcher = {};
  globalThis.document = {
    querySelector: (selector) =>
      ({ '#child-mode-close': closeButton, '#child-profile-switcher': profileSwitcher })[selector] || null,
    querySelectorAll: (selector) => (selector === '[data-run]' ? [completed, pending] : [])
  };
  bindContent();
  // Even an outdated enabled button cannot reopen a now-completed child task.
  assert.equal(completed.onclick(), undefined);
  assert.equal(pending.onclick(), undefined);
  assert.deepEqual(state.data.runs[0].done, [0]);
  assert.deepEqual(state.data.runs[1].done, [0]);
});


test('child day and reward tabs show their own content and the selected child', () => {
  setup();
  state.data.rewards = [{ id: 'film', title: 'Film kiezen', price: 5, icon: '🍰' }];
  state.data.balances = { alex: { available: 5 } };
  state.data.savings_goal = { title: 'Samen uit', target: 10, total: 0, by_member: {} };
  const day = childModeView();
  assert.match(day, /Hoi Alex!/);
  assert.match(day, /<time datetime="2026-12-06">/);
  assert.match(day, /Mijn taken/);
  assert.match(day, /Mijn routines/);
  assert.doesNotMatch(day, /Mijn beloningen|Samen sparen|Spelletjes/);
  const rewards = childRewardsView();
  assert.match(rewards, /Hoi Alex!/);
  assert.match(rewards, /Mijn beloningen/);
  assert.match(rewards, /Film kiezen/);
  assert.match(rewards, /Vraag aan/);
  assert.match(rewards, /Samen sparen/);
  assert.doesNotMatch(rewards, /Mijn taken|Mijn routines|Spelletjes/);
});
