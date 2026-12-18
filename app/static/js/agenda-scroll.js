const IDLE_MS = 60_000;
let element = null;
let key = '';
let lastInteraction = 0;
let savedTop = 0;
let timer;
let listeners;
let expectedTop = null;
let lastMinute = null;

function center() {
  const marker = element?.querySelector('.current-time-indicator');
  if (!marker || !element.clientHeight) return;
  const minute = parseFloat(marker.style.getPropertyValue('--current-time-top'));
  if (!Number.isFinite(minute)) return;
  // The timeline uses one pixel per minute.
  element.scrollTop = minute - element.clientHeight / 2;
  expectedTop = element.scrollTop;
  savedTop = element.scrollTop;
  lastMinute = minute;
}

function scheduleReturn() {
  clearTimeout(timer);
  if (!element || !lastInteraction || !element.querySelector('.current-time-indicator')) return;
  timer = setTimeout(
    () => {
      lastInteraction = 0;
      center();
    },
    Math.max(0, IDLE_MS - (Date.now() - lastInteraction))
  );
}

function interact() {
  lastInteraction = Date.now();
  scheduleReturn();
}

export function bindAgendaScroll(next) {
  if (next === element) return;
  if (element && element.isConnected !== false) savedTop = element.scrollTop;
  listeners?.abort();
  clearTimeout(timer);
  element = next;
  if (!next) return;
  const nextKey = next.dataset.days;
  const samePeriod = key === nextKey;
  if (!samePeriod) {
    key = nextKey;
    lastInteraction = 0;
    savedTop = 0;
    lastMinute = null;
  }
  listeners = new AbortController();
  const options = { signal: listeners.signal, passive: true };
  for (const event of ['wheel', 'touchstart', 'touchmove', 'pointerdown', 'keydown']) {
    next.addEventListener(event, interact, options);
  }
  next.addEventListener(
    'scroll',
    () => {
      if (expectedTop !== null && next.scrollTop === expectedTop) {
        expectedTop = null;
        return;
      }
      expectedTop = null;
      savedTop = next.scrollTop;
      interact();
    },
    options
  );
  if (samePeriod && lastInteraction && Date.now() - lastInteraction < IDLE_MS) {
    next.scrollTop = savedTop;
    expectedTop = next.scrollTop;
    scheduleReturn();
  } else {
    lastInteraction = 0;
    if (next.querySelector('.current-time-indicator')) center();
    else {
      next.scrollTop = samePeriod ? savedTop : 0;
      expectedTop = next.scrollTop;
    }
  }
}

export function followAgendaTime() {
  if (!element) return;
  const marker = element.querySelector('.current-time-indicator');
  if (!marker) return;
  if (lastInteraction && Date.now() - lastInteraction < IDLE_MS) return;
  const minute = parseFloat(marker.style.getPropertyValue('--current-time-top'));
  if (minute !== lastMinute) {
    lastInteraction = 0;
    center();
  }
}
