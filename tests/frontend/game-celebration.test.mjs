import assert from 'node:assert/strict';
import { test } from 'node:test';

globalThis.matchMedia = () => ({ matches: false });
const { celebrationVariant } = await import('../../app/static/js/games/celebration.js');
const { games } = await import('../../app/static/js/games/registry.js');

test('all registered games have a distinct success theme, overridden by Christmas', () => {
  const expected = {
    memory: ['📸', '🖼️', '⭐', '🎉'],
    orchestra: ['🐸', '🐱', '🐶', '🐤'],
    maze: ['🐭', '🧀', '⭐', '🎉'],
    splits: ['🔢', '⭐', '🎉', '➕'],
    differences: ['🔍', '⭐', '🦄', '✨'],
    words: ['📚', '🔤', '⭐', '🎉']
  };
  for (const [id, game] of Object.entries(games)) {
    const variant = game.celebrationVariant;
    assert.equal(variant.id, id);
    assert.deepEqual(variant.icons, expected[id]);
    assert.equal(celebrationVariant(variant, '2026-07-12', 'auto'), variant);
    assert.equal(celebrationVariant(variant, '2026-12-25', 'off'), variant);
    assert.equal(celebrationVariant(variant, '2026-12-05', 'auto'), variant);
    assert.equal(celebrationVariant(variant, '2027-01-07', 'auto'), variant);
    for (const [date, mode] of [
      ['2026-12-06', 'auto'],
      ['2026-12-26', 'auto'],
      ['2026-12-27', 'auto'],
      ['2027-01-06', 'auto'],
      ['2026-07-12', 'on']
    ]) {
      assert.deepEqual(celebrationVariant(variant, date, mode), {
        id: 'christmas',
        icons: ['🎅', '🎄', '🎁', '🔔', '❄️', '⭐']
      });
    }
  }
});

test('orchestra celebration uses the four animals selected for the session', () => {
  const board = { animals: ['cow', 'chick', 'duck', 'pig'] };
  assert.deepEqual(games.orchestra.celebrationVariantFor(board), {
    id: 'orchestra',
    icons: ['🐮', '🐤', '🦆', '🐷']
  });
  assert.deepEqual(games.orchestra.celebrationVariantFor({}), games.orchestra.celebrationVariant);
});

const { celebrateGameCompletion } = await import('../../app/static/js/games/celebration.js');
const { state } = await import('../../app/static/js/state.js');

test('success modal has its own lifecycle, restores focus, and respects reduced motion', (t) => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  let focused;
  let reducedMotion = false;
  class Element {
    constructor(tag) {
      this.tag = tag;
      this.children = [];
      this.dataset = {};
      this.style = { setProperty() {} };
      this.listeners = {};
    }
    append(...children) {
      for (const child of children) {
        child.parent = this;
        this.children.push(child);
      }
    }
    querySelector(selector) {
      for (const child of this.children) {
        if (selector === `#${child.id}` || selector === `.${child.className}`) return child;
        const nested = child.querySelector(selector);
        if (nested) return nested;
      }
      return null;
    }
    remove() {
      if (this.parent)
        this.parent.children = this.parent.children.filter((child) => child !== this);
    }
    setAttribute() {}
    addEventListener(event, callback) {
      this.listeners[event] = callback;
    }
    focus() {
      focused = this;
    }
    showModal() {
      this.open = true;
    }
    close() {
      this.open = false;
    }
  }
  const body = new Element('body');
  globalThis.document = {
    body,
    createElement: (tag) => new Element(tag),
    querySelector: (selector) => body.querySelector(selector)
  };
  globalThis.matchMedia = (query) => ({
    matches: query === '(prefers-reduced-motion: reduce)' && reducedMotion
  });
  state.screen.christmas = 'on';
  const gameDialog = new Element('dialog');
  const done = new Element('button');
  done.id = 'game-done';
  gameDialog.append(done);
  body.append(gameDialog);
  gameDialog.showModal();
  const create = () =>
    celebrateGameCompletion('Alex', gameDialog, games.maze.celebrationVariant, () => false);
  const cleanup = create();
  const modal = body.querySelector('#game-celebration-dialog');
  assert.equal(modal.parent, body);
  assert.equal(modal.open, true);
  assert.equal(gameDialog.querySelector('#game-celebration-dialog'), null);
  assert.equal(modal.querySelector('.routine-celebration').dataset.variant, 'christmas');
  assert.equal(focused, modal.querySelector('.routine-celebration-close'));
  let prevented = false;
  modal.listeners.cancel({ preventDefault: () => (prevented = true) });
  assert.equal(prevented, true);
  assert.equal(modal.open, false);
  assert.equal(focused, done);
  cleanup(); // Idempotent, including on the next renderer cleanup.
  assert.equal(body.querySelector('#game-celebration-dialog'), null);
  create();
  t.mock.timers.tick(4599);
  assert.ok(body.querySelector('#game-celebration-dialog'));
  t.mock.timers.tick(1);
  assert.equal(body.querySelector('#game-celebration-dialog'), null);
  assert.equal(focused, done);
  reducedMotion = true;
  create()();
  assert.equal(body.querySelector('#game-celebration-dialog'), null);
});

test('success waits for the audio context to resume, and skips a dismissed celebration', async () => {
  const { prepareGameCelebrationSound } = await import('../../app/static/js/games/celebration.js');
  let resume;
  let played = 0;
  let context;
  globalThis.window = {
    AudioContext: class {
      constructor() {
        context = this;
        this.state = 'suspended';
        this.currentTime = 0;
        this.destination = {};
      }
      resume() {
        return new Promise((resolve) => {
          resume = () => {
            this.state = 'running';
            resolve();
          };
        });
      }
      async decodeAudioData() {
        return {};
      }
      createBufferSource() {
        return {
          connect() {
            return this;
          },
          start() {
            played += 1;
          }
        };
      }
      createGain() {
        return {
          gain: { setValueAtTime() {} },
          connect() {
            return this;
          }
        };
      }
    }
  };
  const fetchOriginal = globalThis.fetch;
  globalThis.fetch = async () => ({ ok: true, arrayBuffer: async () => new ArrayBuffer(1) });
  globalThis.matchMedia = () => ({ matches: true });
  const settle = () => new Promise((resolve) => setImmediate(resolve));
  try {
    prepareGameCelebrationSound();
    const gameDialog = { open: true };
    celebrateGameCompletion('Alex', gameDialog, games.splits.celebrationVariant, () => true);
    await settle();
    assert.equal(played, 0);
    resume();
    await settle();
    assert.equal(played, 1);
    context.state = 'suspended';
    prepareGameCelebrationSound();
    const dismiss = celebrateGameCompletion(
      'Alex',
      gameDialog,
      games.splits.celebrationVariant,
      () => true
    );
    dismiss();
    resume();
    await settle();
    assert.equal(played, 1);
  } finally {
    globalThis.fetch = fetchOriginal;
  }
});
