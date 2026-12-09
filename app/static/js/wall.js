import { actions } from './actions.js';
import { $ } from './helpers.js';
import { homeView } from './home.js';
import { icon } from './icons.js';
import { photosView, showPhoto, stopPhotos, toggleSlideshow } from './photos.js';
import { state } from './state.js';

const panels = [
  ['photos', 'Immich', 'image'],
  ['home', 'Home Assistant', 'home']
];
let selectedPanel = 'photos';
let expanded = false;
let homeMarkup = '';
let photoKey = '';

export function selectWallPanel(panel) {
  if (state.childMode || expanded || selectedPanel === panel) return;
  selectedPanel = panel;
  renderWall();
}

function setExpanded(next) {
  expanded = next;
  renderWall();
  $('#wall-expand').focus({ preventScroll: true });
}

function mountWall(media) {
  media.innerHTML = `<div class="wall-tabs" role="tablist" aria-label="Bovenpaneel" aria-orientation="vertical">${panels
    .map(
      ([id, label, glyph]) =>
        `<button id="wall-tab-${id}" type="button" role="tab" aria-controls="wall-panel-${id}">${icon(glyph)}<span>${label}</span></button>`
    )
    .join('')}</div><button id="wall-expand" type="button" class="secondary"></button>${panels
    .map(
      ([id]) =>
        `<div id="wall-panel-${id}" class="wall-panel" role="tabpanel" aria-labelledby="wall-tab-${id}" hidden></div>`
    )
    .join('')}`;
  $('#wall-expand').onclick = () => setExpanded(!expanded);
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
      !state.childMode &&
      !event.defaultPrevented &&
      !document.querySelector('dialog[open]')
    ) {
      event.preventDefault();
      setExpanded(false);
    }
  });
  const header = $('.topbar');
  const fitBelowHeader = () => {
    document.documentElement.style.setProperty(
      '--dashboard-header-height',
      `${header.getBoundingClientRect().height}px`
    );
  };
  new ResizeObserver(() => requestAnimationFrame(fitBelowHeader)).observe(header);
  fitBelowHeader();

  panels.forEach(([id], index) => {
    const tab = $(`#wall-tab-${id}`);
    tab.onclick = () => selectWallPanel(id);
    tab.onkeydown = (event) => {
      const target = {
        ArrowUp: panels[1 - index][0],
        ArrowDown: panels[1 - index][0],
        Home: panels[0][0],
        End: panels[1][0]
      }[event.key];
      if (!target) return;
      event.preventDefault();
      selectWallPanel(target);
      $(`#wall-tab-${target}`).focus();
    };
  });
}

export function renderWall() {
  const media = $('#wall-media');
  if (!media.firstElementChild) mountWall(media);
  media.hidden = state.childMode;
  document.body.classList.toggle('media-expanded', expanded && !state.childMode);
  const control = $('#wall-expand');
  const label = expanded ? 'Sluiten' : 'Vergroten';
  if (control.textContent.trim() !== label) {
    control.innerHTML = `${icon(expanded ? 'close' : 'expand')} ${label}`;
  }
  $('.wall-tabs').hidden = expanded;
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
  if (!state.childMode && selectedPanel === 'photos') {
    const status = state.data.status.immich;
    const key = JSON.stringify([
      state.data.photos,
      status?.ok === false ? status.message : null,
      state.data.config.slide_seconds,
      state.screen.shuffle,
      state.screen.crop
    ]);
    if (key !== photoKey) {
      photos.innerHTML = photosView();
      photoKey = key;
      showPhoto();
    }
  } else if (photos.hasChildNodes()) {
    stopPhotos();
    photos.replaceChildren();
    photoKey = '';
  }
}
