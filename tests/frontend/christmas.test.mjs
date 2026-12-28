import assert from 'node:assert/strict';
import { test } from 'node:test';

// Native modules need only browser media-query support to initialize screen state.
globalThis.matchMedia = () => ({ matches: false });
const { christmasStatus, christmasTree, updateChristmas } = await import(
  '../../app/static/js/christmas.js'
);
const { state } = await import('../../app/static/js/state.js');

test('automatic season boundaries and festive captions across years', () => {
  for (const year of [2026, 2027, 2028]) {
    for (const [date, active] of [
      ['01-01', true],
      ['01-06', true],
      ['01-07', false],
      ['11-30', false],
      ['12-05', false],
      ['12-06', true],
      ['12-26', true],
      ['12-27', true],
      ['12-31', true]
    ]) {
      assert.equal(christmasStatus(`${year}-${date}`).active, active);
    }
  }
  assert.equal(christmasStatus('2026-12-06').caption, 'Nog 19 nachtjes tot kerst');
  assert.equal(christmasStatus('2026-12-24').caption, 'Morgen is het kerst!');
  assert.equal(christmasStatus('2026-12-25').caption, 'Fijne kerst!');
  assert.equal(christmasStatus('2026-12-26').caption, 'Fijne kerst!');
  assert.equal(christmasStatus('2027-01-06').caption, 'Kerstsfeer in huis');
  assert.equal(christmasStatus('2026-07-12', 'on').active, true);
  assert.equal(christmasStatus('2026-12-25', 'off').active, false);
});

test('season uses the configured timezone and restores the configured subtitle', () => {
  const originalDate = globalThis.Date;
  globalThis.Date = class extends originalDate {
    constructor(...args) {
      super(...(args.length ? args : ['2026-12-05T23:30:00Z']));
    }
  };
  let active;
  const caption = { textContent: '' };
  globalThis.document = {
    documentElement: { classList: { toggle: (_, value) => (active = value) } },
    querySelector: () => caption,
    querySelectorAll: () => []
  };
  state.screen = {};
  state.data = { config: { timezone: 'Europe/Amsterdam', brand_subtitle: 'Samen thuis' } };
  try {
    updateChristmas();
    assert.equal(active, true);
    assert.equal(caption.textContent, 'Nog 19 nachtjes tot kerst');
    state.data.config.timezone = 'America/New_York';
    updateChristmas();
    assert.equal(active, false);
    assert.equal(caption.textContent, 'Samen thuis');
    state.screen.christmas = 'on';
    updateChristmas();
    assert.equal(active, true);
    state.screen.christmas = 'off';
    updateChristmas();
    assert.equal(caption.textContent, 'Samen thuis');
  } finally {
    globalThis.Date = originalDate;
  }
});

test('routine ornaments follow step identities through completion and reopening', () => {
  const run = { id: 'run-1', body: { steps: ['one', 'two', 'three'] }, done: [2] };
  let html = christmasTree(run);
  assert.equal((html.match(/data-ornament=/g) || []).length, 1);
  assert.match(html, /data-ornament="2"/);
  assert.doesNotMatch(html, /christmas-tree-star/);
  run.done = [2, 0, 1];
  html = christmasTree(run);
  assert.match(html, /christmas-tree-star/);
  run.done = [2, 1];
  html = christmasTree(run);
  assert.equal((html.match(/data-ornament=/g) || []).length, 2);
  assert.doesNotMatch(html, /data-ornament="0"/);
  assert.doesNotMatch(html, /christmas-tree-star/);
  run.id = '\"><script>';
  assert.match(christmasTree(run), /&quot;&gt;&lt;script&gt;/);
});
