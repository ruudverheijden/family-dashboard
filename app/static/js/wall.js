import { actions } from './actions.js';
import { $ } from './helpers.js';
import { homeView } from './home.js';
import { icon } from './icons.js';
import { photosView, showPhoto, stopPhotos, toggleSlideshow } from './photos.js';
import { mountSplit } from './split.js';
import { state } from './state.js';

const panels = [
  ['photos', 'Immich', 'image'],
  ['home', 'Home Assistant', 'home']
];
let selectedPanel = 'photos';
let expanded = false;
let paneScrollBeforeExpansion = 0;
let homeMarkup = '';
let photoKey = '';
let syncSplit;

export function selectWallPanel(panel) {
  if (!expanded) switchWallPanel(panel);
}

function switchWallPanel(panel) {
  if (selectedPanel === panel) return;
  selectedPanel = panel;
  state.lastActivity = Date.now();
  renderWall();
}

function setExpanded(next) {
  const pane = $('#dashboard-pane');
  if (next) paneScrollBeforeExpansion = pane.scrollTop;
  expanded = next;
  renderWall();
  if (!next) pane.scrollTop = paneScrollBeforeExpansion;
  $('#wall-expand').focus({ preventScroll: true });
}

function mountWall(media) {
  const closeChildMode = $('#child-mode-close');
  const label = closeChildMode.textContent.trim();
  closeChildMode.setAttribute('aria-label', label);
  closeChildMode.title = label;
  closeChildMode.innerHTML = icon('close');

  // Older dashboard HTML has ungrouped tabs and both child controls in the header.
  const nav = $('.dashboard-nav');
  if (!nav.querySelector('.dashboard-tab-buttons')) {
    const buttons = document.createElement('div');
    buttons.className = 'dashboard-tab-buttons';
    buttons.append(...nav.querySelectorAll('[data-tab], #timer-toggle'));
    nav.append($('#child-profile-switcher'), closeChildMode, buttons);
  }

  // A running local server may still serve the previous header markup.
  let tabs = $('.wall-tabs');
  if (!tabs) {
    tabs = document.createElement('div');
    tabs.className = 'wall-tabs';
    tabs.setAttribute('role', 'tablist');
    tabs.setAttribute('aria-label', 'Bovenpaneel');
    tabs.setAttribute('aria-orientation', 'horizontal');
    $('.topbar .dashboard-status').before(tabs);
  }
  tabs.hidden = false;
  tabs.innerHTML = panels
    .map(
      ([id, label, glyph]) =>
        `<button id="wall-tab-${id}" type="button" role="tab" aria-label="${label}" title="${label}" aria-controls="wall-panel-${id}">${icon(glyph)}<span>${label}</span></button>`
    )
    .join('');
  const expand = document.createElement('button');
  expand.id = 'wall-expand';
  expand.type = 'button';
  const mediaControls = document.createElement('div');
  mediaControls.className = 'wall-controls';
  tabs.before(mediaControls);
  mediaControls.append(tabs, expand);
  $('#calendar-date').after($('#weather-toggle'));
  media.innerHTML = panels
    .map(
      ([id]) =>
        `<div id="wall-panel-${id}" class="wall-panel" role="tabpanel" aria-labelledby="wall-tab-${id}" hidden></div>`
    )
    .join('');
  nav.addEventListener('click', (event) => {
    if (
      !expanded ||
      !event.target.closest('button:not(:disabled)') ||
      event.target.closest('#timer-toggle')
    )
      return;
    expanded = false;
    renderWall();
  });
  syncSplit = mountSplit();
  expand.onclick = () => setExpanded(!expanded);
  media.addEventListener('click', (event) => {
    const button = event.target.closest('button');
    if (button?.dataset.action === 'admin') actions.openAdmin(button.dataset.integration);
    if (button?.dataset.photo === 'pause') toggleSlideshow(button);
    if (button?.dataset.photo === 'prev') showPhoto(-1);
    if (button?.dataset.photo === 'next') showPhoto(1);
  });
  document.addEventListener('keydown', (event) => {
    if (
      event.key === 'Escape' &&
      expanded &&
      !event.defaultPrevented &&
      !document.querySelector('dialog[open]')
    ) {
      event.preventDefault();
      setExpanded(false);
    }
  });
  const header = $('.topbar');
  const recordMediaActivity = () => {
    state.lastActivity = Date.now();
  };
  for (const target of [header, media]) {
    for (const event of ['pointerdown', 'keydown', 'input']) {
      target.addEventListener(event, recordMediaActivity);
    }
  }

  panels.forEach(([id], index) => {
    const tab = $(`#wall-tab-${id}`);
    tab.onclick = () => switchWallPanel(id);
    tab.onkeydown = (event) => {
      const target = {
        ArrowLeft: panels[1 - index][0],
        ArrowRight: panels[1 - index][0],
        Home: panels[0][0],
        End: panels[1][0]
      }[event.key];
      if (!target) return;
      event.preventDefault();
      switchWallPanel(target);
      $(`#wall-tab-${target}`).focus();
    };
  });
}

export function renderWall() {
  const media = $('#wall-media');
  if (!media.firstElementChild) mountWall(media);
  media.hidden = false;
  syncSplit();
  document.body.classList.toggle('media-expanded', expanded);
  const control = $('#wall-expand');
  const label = expanded ? 'Sluiten' : 'Vergroten';
  if (control.title !== label) {
    control.title = label;
    control.setAttribute('aria-label', label);
    control.innerHTML = icon(expanded ? 'close' : 'expand');
  }
  media.setAttribute(
    'aria-label',
    expanded ? panels.find(([id]) => id === selectedPanel)[1] : 'Immich en Home Assistant'
  );
  for (const [id] of panels) {
    const active = selectedPanel === id;
    const tab = $(`#wall-tab-${id}`);
    $(`#wall-panel-${id}`).hidden = !active;
    tab.setAttribute('aria-selected', String(active));
    tab.tabIndex = active ? 0 : -1;
  }

  const home = $('#wall-panel-home');
  if (selectedPanel === 'home' || home.hasChildNodes()) {
    const markup = homeView();
    if (markup !== homeMarkup) {
      home.innerHTML = markup;
      homeMarkup = markup;
    }
  }

  const photos = $('#wall-panel-photos');
  if (selectedPanel === 'photos') {
    const status = state.data.status.immich;
    const key = JSON.stringify([
      state.data.photos,
      status?.ok === false ? status.message : null,
      state.data.config.slide_seconds,
      state.screen.shuffle,
      state.screen.crop,
      expanded && state.data.photos.length > 1,
      state.screen.wallCount,
      state.screen.wallSeconds,
      state.screen.wallDynamic,
      state.screen.wallAnimations
    ]);
    if (key !== photoKey) {
      stopPhotos();
      photos.innerHTML = photosView(expanded);
      photoKey = key;
      showPhoto();
    }
  } else if (photos.hasChildNodes()) {
    stopPhotos();
    photos.replaceChildren();
    photoKey = '';
  }
}
