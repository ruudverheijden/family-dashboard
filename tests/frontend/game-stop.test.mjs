import assert from 'node:assert/strict';
import { test } from 'node:test';

globalThis.matchMedia = () => ({ matches: false });
const { bindGames, isGameOpen } = await import('../../app/static/js/games/index.js');
const { state } = await import('../../app/static/js/state.js');
const { actions } = await import('../../app/static/js/actions.js');

// A small DOM double exercises the real shared stop coordinator without a browser.
test('confirmed stop suppresses the end screen while the client clock expires or another screen finishes', async (t) => {
  const elements = new Map();
  const finishScreens = [];
  class Element {
    dataset = {};
    open = false;
    disabled = false;
    children = [];
    set innerHTML(markup) {
      if (markup.includes('id="game-done"')) finishScreens.push(markup);
      if (this.id === 'game-dialog') {
        for (const id of ['game-stop', 'game-sound', 'game-board', 'game-error', 'game-countdown'])
          elements.set(`#${id}`, new Element());
      }
      if (this.id === 'game-stop-confirmation') this.children = [new Element(), new Element()];
    }
    querySelector(selector) {
      if (selector === '.secondary') return this.children[0];
      if (selector === '.danger') return this.children[1];
      return null;
    }
    querySelectorAll(selector) {
      return selector === 'button' ? this.children : [];
    }
    setAttribute() {}
    getAttribute() {
      return '';
    }
    addEventListener() {}
    focus() {}
    contains() {
      return false;
    }
    showModal() {
      this.open = true;
    }
    close() {
      this.open = false;
    }
    replaceChildren() {
      for (const id of ['game-stop', 'game-sound', 'game-board', 'game-error', 'game-countdown'])
        elements.delete(`#${id}`);
    }
  }
  const resume = new Element();
  resume.dataset.resumeGame = 'test-session';
  globalThis.document = {
    body: { append: (...nodes) => nodes.forEach((node) => elements.set(`#${node.id}`, node)) },
    createElement: () => new Element(),
    querySelector: (selector) => elements.get(selector) || null,
    querySelectorAll: (selector) => (selector === '[data-resume-game]' ? [resume] : []),
    addEventListener() {},
    removeEventListener() {},
    activeElement: null,
    hidden: false
  };
  globalThis.window = { addEventListener() {} };
  state.data = { games: [{ id: 'maze', title: 'Doolhof' }] };
  actions.refresh = () => {};
  const initialTime = Date.now();
  let now = initialTime;
  t.mock.method(Date, 'now', () => now);
  let tick;
  t.mock.method(globalThis, 'setInterval', (callback) => {
    tick = callback;
    return 42;
  });
  t.mock.method(globalThis, 'clearInterval', () => {});
  const original = {
    id: 'test-session',
    game_id: 'maze',
    member_id: 'member',
    status: 'active',
    version: 1,
    expires_at: (initialTime + 1000) / 1000,
    board: { position: [1, 1], grid: [[0]] }
  };
  const response = (body, status = 200) => ({ ok: status < 400, status, json: async () => body });
  let current = original;
  let resolveStop;
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    if (options.method === 'POST')
      return new Promise((resolve) => {
        resolveStop = resolve;
      });
    return response(current);
  });
  bindGames();
  await resume.onclick();
  assert.ok(isGameOpen());
  elements.get('#game-stop').onclick();
  const confirmation = elements.get('#game-stop-confirmation');
  const stop = confirmation.querySelector('.danger');
  const inFlight = stop.onclick();
  assert.ok(confirmation.open);
  assert.ok(stop.disabled);
  now += 2000;
  tick();
  assert.ok(confirmation.open);
  assert.deepEqual(finishScreens, []);
  resolveStop(response({ ...original, status: 'stopped', version: 2 }));
  await inFlight;
  assert.equal(isGameOpen(), false);
  assert.equal(confirmation.open, false);
  assert.deepEqual(finishScreens, []);

  now = initialTime;
  await resume.onclick();
  elements.get('#game-stop').onclick();
  const secondStop = confirmation.querySelector('.danger').onclick();
  current = { ...original, status: 'completed', version: 2 };
  resolveStop(response({ detail: 'Deze spelsessie is afgelopen.' }, 409));
  await secondStop;
  assert.equal(isGameOpen(), false);
  assert.equal(confirmation.open, false);
  assert.deepEqual(finishScreens, []);
});
