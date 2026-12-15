import { $ } from './helpers.js';
import { state } from './state.js';

export const defaultSplit = 40;
const min = 25;
const max = 70;
const clamp = (value) => Math.round(Math.max(min, Math.min(max, value)));
const orientation = matchMedia('(orientation: portrait)');
const preference = () => (orientation.matches ? 'splitPortrait' : 'splitLandscape');

export function mountSplit() {
  const app = $('#app');
  const divider = document.createElement('div');
  divider.id = 'dashboard-splitter';
  divider.tabIndex = 0;
  divider.setAttribute('role', 'separator');
  divider.setAttribute('aria-orientation', 'horizontal');
  divider.setAttribute('aria-label', 'Hoogte bovenpaneel');
  divider.setAttribute('aria-controls', 'wall-media');
  divider.setAttribute('aria-valuemin', min);
  divider.setAttribute('aria-valuemax', max);
  $('#wall-media').after(divider);

  let pointer = null;
  let value;

  function display(next) {
    value = clamp(next);
    app.style.setProperty('--media-share', value / 100);
    divider.setAttribute('aria-valuenow', value);
    divider.title = `Bovenpaneel ${value}%`;
  }

  function save() {
    state.screen[preference()] = value;
    localStorage.setItem('samen-screen', JSON.stringify(state.screen));
  }

  function sync() {
    const locked = Boolean(state.screen.splitLocked);
    divider.tabIndex = locked ? -1 : 0;
    divider.setAttribute('aria-disabled', locked);
    if (pointer === null) display(state.screen[preference()] ?? defaultSplit);
  }

  divider.onpointerdown = (event) => {
    if (pointer !== null || event.button !== 0 || state.screen.splitLocked) return;
    pointer = event.pointerId;
    divider.setPointerCapture(pointer);
    divider.focus({ preventScroll: true });
    app.classList.add('split-dragging');
  };
  divider.onpointermove = (event) => {
    if (event.pointerId !== pointer) return;
    const bounds = app.getBoundingClientRect();
    const handle = divider.offsetHeight;
    display(((event.clientY - bounds.top - handle / 2) / (bounds.height - handle)) * 100);
  };
  divider.onpointerup = (event) => {
    if (event.pointerId === pointer) save();
  };
  divider.onlostpointercapture = () => {
    pointer = null;
    app.classList.remove('split-dragging');
    sync();
  };
  divider.onkeydown = (event) => {
    if (state.screen.splitLocked) return;
    const next = {
      ArrowUp: value - 2,
      ArrowDown: value + 2,
      Home: min,
      End: max
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    display(next);
    save();
  };
  orientation.addEventListener('change', sync);
  sync();
  return sync;
}
