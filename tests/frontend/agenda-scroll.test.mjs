import assert from 'node:assert/strict';
import { test } from 'node:test';
import { bindAgendaScroll, followAgendaTime } from '../../app/static/js/agenda-scroll.js';

test('centers today, preserves browsing through rerenders and returns after inactivity', () => {
  const originalNow = Date.now;
  const originalSet = globalThis.setTimeout;
  const originalClear = globalThis.clearTimeout;
  let time = 1000;
  let scheduled;
  Date.now = () => time;
  globalThis.setTimeout = (fn, delay) => {
    scheduled = { fn, at: time + delay };
    return scheduled;
  };
  globalThis.clearTimeout = (timer) => {
    if (scheduled === timer) scheduled = null;
  };
  let minute = 600;
  function timeline(today = true) {
    const target = new EventTarget();
    target.dataset = { days: today ? 'today' : 'tomorrow' };
    target.clientHeight = 360;
    let top = 0;
    Object.defineProperty(target, 'scrollTop', {
      get: () => top,
      set: (value) => {
        top = Math.max(0, Math.min(1080, value));
      }
    });
    target.querySelector = () =>
      today
        ? {
            style: { getPropertyValue: () => String(minute) }
          }
        : null;
    return target;
  }
  try {
    let scroll = timeline();
    bindAgendaScroll(scroll);
    assert.equal(scroll.scrollTop, 420);
    scroll.dispatchEvent(new Event('scroll'));
    scroll.scrollTop = 100;
    scroll.dispatchEvent(new Event('scroll'));
    time += 30000;
    scroll.dispatchEvent(new Event('wheel'));
    const replacement = timeline();
    bindAgendaScroll(replacement);
    assert.equal(replacement.scrollTop, 100);
    time += 59999;
    minute = 601;
    followAgendaTime();
    assert.equal(replacement.scrollTop, 100);
    time++;
    assert.equal(scheduled.at, time);
    scheduled.fn();
    assert.equal(replacement.scrollTop, 421);
    minute = 602;
    followAgendaTime();
    assert.equal(replacement.scrollTop, 422);
    minute = 10;
    followAgendaTime();
    assert.equal(replacement.scrollTop, 0);
    scroll = timeline(false);
    bindAgendaScroll(scroll);
    scroll.scrollTop = 300;
    scroll.dispatchEvent(new Event('scroll'));
    assert.equal(scheduled, null);
  } finally {
    bindAgendaScroll(null);
    Date.now = originalNow;
    globalThis.setTimeout = originalSet;
    globalThis.clearTimeout = originalClear;
  }
});
