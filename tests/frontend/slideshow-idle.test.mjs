import assert from 'node:assert/strict';
import { test } from 'node:test';

globalThis.matchMedia = () => ({ matches: false });
const { state } = await import('../../app/static/js/state.js');
const { bindSlideshowActivity, toggleSlideshow } = await import('../../app/static/js/photos.js');

test('manual pause resumes only after a full minute without activity', () => {
  const originalDocument = globalThis.document;
  const originalSet = globalThis.setTimeout;
  const originalClear = globalThis.clearTimeout;
  let now = 0;
  let pending = null;
  const document = new EventTarget();
  const button = { setAttribute() {}, innerHTML: '' };
  document.querySelector = (selector) => (selector.includes('pause') ? button : null);
  globalThis.document = document;
  globalThis.setTimeout = (fn, delay) => (pending = { fn, at: now + delay });
  globalThis.clearTimeout = (timer) => {
    if (pending === timer) pending = null;
  };
  try {
    state.paused = false;
    bindSlideshowActivity();
    toggleSlideshow();
    assert.equal(state.paused, true);
    assert.equal(pending.at, 60000);
    now = 59000;
    document.dispatchEvent(new Event('wheel'));
    assert.equal(pending.at, 119000);
    now = 118999;
    document.dispatchEvent(new Event('keydown'));
    assert.equal(pending.at, 178999);
    now = 178999;
    pending.fn();
    assert.equal(state.paused, false);
    assert.match(button.innerHTML, /Pauzeren/);
    toggleSlideshow();
    toggleSlideshow();
    assert.equal(state.paused, false);
    assert.equal(pending, null);
  } finally {
    globalThis.document = originalDocument;
    globalThis.setTimeout = originalSet;
    globalThis.clearTimeout = originalClear;
    state.paused = false;
  }
});
