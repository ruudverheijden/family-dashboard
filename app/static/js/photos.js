import { state } from './state.js';
import { icon } from './icons.js';
import { $, empty, esc, fmt } from './helpers.js';
import { wallLayout } from './photo-wall.js';

const photoImage = '<img id="photo" alt="Foto uit geselecteerd Immich-album">';

function pauseLabel() {
  return state.paused ? 'Diavoorstelling hervatten' : 'Diavoorstelling pauzeren';
}

function pauseContent() {
  return `${icon(state.paused ? 'play' : 'pause')} ${state.paused ? 'Afspelen' : 'Pauzeren'}`;
}

function scheduleNextPhoto() {
  clearTimeout(state.photoTimer);
  if (!state.paused)
    state.photoTimer = setTimeout(
      () => showPhoto(1),
      ($('.photo-wall')
        ? Number(state.screen.wallSeconds) || 10
        : state.data.config.slide_seconds) * 1000
    );
}

const RESUME_IDLE_MS = 60_000;
let resumeTimer;

function scheduleIdleResume() {
  clearTimeout(resumeTimer);
  if (!state.paused) return;
  resumeTimer = setTimeout(() => setSlideshowPaused(false), RESUME_IDLE_MS);
}

function setSlideshowPaused(paused) {
  state.paused = paused;
  clearTimeout(resumeTimer);
  clearTimeout(state.photoTimer);
  const button = $('[data-photo="pause"]');
  if (button) {
    button.setAttribute('aria-label', pauseLabel());
    button.innerHTML = pauseContent();
  }
  if (paused) scheduleIdleResume();
  else if ($('.photo-wall') || $('#photo')?.naturalWidth) scheduleNextPhoto();
}

export function bindSlideshowActivity() {
  for (const event of ['pointerdown', 'pointermove', 'touchmove', 'wheel', 'keydown', 'input']) {
    document.addEventListener(event, scheduleIdleResume, { passive: true, capture: true });
  }
}

export function toggleSlideshow() {
  setSlideshowPaused(!state.paused);
}

export function photosView(expanded = false) {
  const wall = expanded && state.data.photos.length > 1;
  return state.data.photos.length
    ? `<section class="photo-view"><div class="photo-stage${wall ? ' photo-wall' : ''}"${state.screen.wallAnimations === false ? ' data-static' : ''}>${wall ? '' : photoImage}</div><div class="photo-controls"><button class="secondary" data-photo="prev" aria-label="Vorige foto">${icon('left')}</button><button class="primary" data-photo="pause" aria-label="${pauseLabel()}">${pauseContent()}</button><button class="secondary" data-photo="next" aria-label="Volgende foto">${icon('right')}</button></div><div class="photo-caption" id="photo-caption"></div></section>`
    : empty(
        'Jullie herinneringen verdienen een plekje.',
        'Selecteer in Beheer de Immich-albums die hier mogen verschijnen. Alleen foto’s uit die albums worden getoond.',
        'image',
        `<button class="primary" data-action="admin" data-integration="immich">${icon('image')}Albums kiezen</button>`
      ) +
        (state.data.status.immich?.ok === false
          ? `<p class="notice">${esc(state.data.status.immich.message)}</p>`
          : '');
}
export const photoCache = new Map();
export let photoOrder = [],
  photoOrderKey = '',
  photoRequest = 0;
export function clearPhotoCache(keep = new Set()) {
  for (const [id, entry] of photoCache) {
    if (keep.has(id)) continue;
    entry.controller.abort();
    if (entry.url) URL.revokeObjectURL(entry.url);
    photoCache.delete(id);
  }
}
export function loadPhoto(id) {
  if (photoCache.has(id)) return photoCache.get(id).promise;
  const entry = {
    controller: new AbortController(),
    url: null
  };
  entry.promise = (async () => {
    const response = await fetch('/api/photos/' + encodeURIComponent(id), {
      signal: entry.controller.signal
    });
    if (!response.ok) {
      const error = new Error(
        'De foto’s zijn momenteel niet beschikbaar. Probeer het later opnieuw.'
      );
      if (response.status === 403) {
        const body = await response.json();
        error.message = body.detail;
      }
      throw error;
    }
    const blob = await response.blob();
    if (entry.controller.signal.aborted) throw new DOMException('Geannuleerd', 'AbortError');
    entry.url = URL.createObjectURL(blob);
    return entry.url;
  })();
  photoCache.set(id, entry);
  // Preload failures are shown only when that photo is selected.
  entry.promise.catch(() => {});
  return entry.promise;
}
export async function showPhoto(direction = 0) {
  clearTimeout(state.photoTimer);
  const request = ++photoRequest;
  if (!state.data.photos.length || !$('.photo-view')) {
    clearPhotoCache();
    return;
  }
  const key = JSON.stringify([Boolean(state.screen.shuffle), state.data.photos.map((p) => p.id)]);
  if (key !== photoOrderKey) {
    photoOrderKey = key;
    photoOrder = [...state.data.photos];
    if (state.screen.shuffle) {
      for (let i = photoOrder.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [photoOrder[i], photoOrder[j]] = [photoOrder[j], photoOrder[i]];
      }
    }
    state.photoIndex = 0;
  } else {
    // Metadata can change without altering the slideshow order.
    const latest = new Map(state.data.photos.map((photo) => [photo.id, photo]));
    photoOrder = photoOrder.map((photo) => latest.get(photo.id));
  }
  if ($('.photo-wall')) return showPhotoWall(request, direction);
  state.photoIndex = (state.photoIndex + direction + photoOrder.length) % photoOrder.length;
  const current = photoOrder[state.photoIndex];
  if (!$('#photo')) $('.photo-stage').innerHTML = photoImage;
  const img = $('#photo');
  const upcoming = Array.from(
    {
      length: Math.min(5, photoOrder.length - 1)
    },
    (_, i) => photoOrder[(state.photoIndex + i + 1) % photoOrder.length]
  );
  clearPhotoCache(new Set([current.id, ...upcoming.map((p) => p.id)]));
  img.style.objectFit = state.screen.crop ? 'cover' : 'contain';
  $('#photo-caption').textContent =
    `${current.album} · ${state.photoIndex + 1} / ${photoOrder.length}`;
  try {
    const url = await loadPhoto(current.id);
    if (request !== photoRequest || !img.isConnected) return;
    img.onload = () => {
      if (request === photoRequest && img.isConnected) scheduleNextPhoto();
    };
    img.onerror = () => {
      clearTimeout(state.photoTimer);
      $('.photo-stage').innerHTML =
        '<p role="alert" style="color:white;padding:30px">De foto’s zijn momenteel niet beschikbaar. Probeer het later opnieuw.</p>';
    };
    img.dataset.assetId = current.id;
    img.src = url;
    for (const photo of upcoming) loadPhoto(photo.id);
  } catch (error) {
    if (request !== photoRequest || !img.isConnected || error.name === 'AbortError') return;
    $('.photo-stage').innerHTML =
      `<p role="alert" style="color:white;padding:30px">${esc(error.message)}</p>`;
  }
}

let wallObserver;
let wallStep = 0;

function makePrint(photo, img) {
  const print = document.createElement('figure');
  print.className = 'photo-print';
  print.dataset.assetId = photo.id;
  print.dataset.rotation = (Math.random() * 6 - 3).toFixed(2);
  print.append(img);
  const day = photo.taken_date ? new Date(`${photo.taken_date}T00:00:00Z`) : null;
  const date =
    day && Number.isFinite(day.getTime())
      ? fmt(day, { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
      : '';
  if (photo.location || date) {
    const caption = document.createElement('figcaption');
    if (photo.location) {
      const location = document.createElement('span');
      location.className = 'print-location';
      location.textContent = photo.location;
      location.title = photo.location;
      caption.append(location);
    }
    if (date) {
      const time = document.createElement('time');
      time.dateTime = photo.taken_date;
      time.textContent = date;
      caption.append(time);
    }
    print.append(caption);
  }
  return print;
}

function layoutWall(stage) {
  const prints = [...stage.querySelectorAll('.photo-print:not(.photo-leaving)')];
  const boxes = wallLayout(
    prints.map((print) => {
      const img = print.querySelector('img');
      return img.naturalWidth / img.naturalHeight;
    }),
    stage.clientWidth,
    stage.clientHeight,
    state.screen.wallDynamic !== false,
    prints.map((print) => Number(print.dataset.rotation)),
    prints.map((print) => Boolean(print.querySelector('figcaption')))
  );
  if (!boxes.length) return;
  prints.forEach((print, i) => {
    const { captionHeight, ...style } = boxes[i];
    Object.assign(print.style, style);
    print.style.setProperty('--caption-height', captionHeight);
  });
}

async function showPhotoWall(request, direction) {
  const stage = $('.photo-wall');
  wallStep += direction;
  const count = Math.min(
    photoOrder.length,
    Number(state.screen.wallCount) || (Math.floor(Math.abs(wallStep) / 4) % 2 ? 4 : 3)
  );
  const index = (offset) =>
    (((state.photoIndex + offset) % photoOrder.length) + photoOrder.length) % photoOrder.length;
  state.photoIndex = index(direction);
  const desired = Array.from({ length: count }, (_, i) => photoOrder[index(i)]);
  const existing = [...stage.querySelectorAll('.photo-print:not(.photo-leaving)')];
  const keep = new Set(
    [...desired, photoOrder[index(count)], photoOrder[index(-1)]].map((p) => p.id)
  );
  // Retain visible images during an asynchronous transition.
  existing.forEach((img) => keep.add(img.dataset.assetId));
  clearPhotoCache(keep);
  const incoming = await Promise.all(
    desired
      .filter((photo) => !existing.some((img) => img.dataset.assetId === photo.id))
      .map(async (photo) => {
        try {
          const img = new Image();
          img.alt = 'Foto uit geselecteerd Immich-album';
          img.src = await loadPhoto(photo.id);
          await img.decode();
          return makePrint(photo, img);
        } catch {
          return null;
        }
      })
  );
  if (request !== photoRequest || !stage.isConnected) return;
  const added = incoming.filter(Boolean);
  const leaving = existing.filter(
    (img) => !desired.some((photo) => photo.id === img.dataset.assetId)
  );
  const animate =
    state.screen.wallAnimations !== false &&
    !matchMedia('(prefers-reduced-motion: reduce)').matches;
  const replaced = [];
  const newImages = [...added];
  // Reuse the DOM order, while giving each incoming print its own dimensions.
  for (const old of leaving) {
    const next = added.shift();
    if (next) {
      old.replaceWith(next);
      if (animate) {
        old.classList.add('photo-leaving');
        old.setAttribute('aria-hidden', 'true');
        next.after(old);
        replaced.push(old);
      }
    } else old.remove();
  }
  stage.append(...added);
  layoutWall(stage);
  if (animate) {
    for (const old of replaced) {
      old
        .animate([{ opacity: 1 }, { opacity: 0 }], {
          duration: 850,
          easing: 'ease-out'
        })
        .finished.then(
          () => old.remove(),
          () => old.remove()
        );
    }
    for (const print of newImages) {
      print.animate(
        [
          { opacity: 0, transform: 'scale(0.98)' },
          { opacity: 1, transform: 'scale(1)' }
        ],
        { duration: 850, easing: 'ease-out' }
      );
    }
  }
  if (!wallObserver) {
    wallObserver = new ResizeObserver(() => layoutWall(stage));
    wallObserver.observe(stage);
  }
  $('#photo-caption').textContent =
    `${stage.querySelectorAll('.photo-print:not(.photo-leaving)').length} foto’s · ${photoOrder.length} in albumselectie`;
  if (!stage.querySelector('.photo-print:not(.photo-leaving)')) {
    stage.innerHTML =
      '<p role="alert" style="color:white">De foto’s zijn momenteel niet beschikbaar.</p>';
  } else stage.querySelector('[role="alert"]')?.remove();
  // Drop failed entries so subsequent rotations can retry.
  for (const [id, entry] of photoCache) {
    if (
      desired.some((photo) => photo.id === id) &&
      ![...stage.querySelectorAll('.photo-print:not(.photo-leaving)')].some(
        (img) => img.dataset.assetId === id
      )
    ) {
      if (entry.url) URL.revokeObjectURL(entry.url);
      entry.controller.abort();
      photoCache.delete(id);
    }
  }
  clearPhotoCache(
    new Set([...desired, photoOrder[index(count)], photoOrder[index(-1)]].map((p) => p.id))
  );
  loadPhoto(photoOrder[index(count)].id);
  scheduleNextPhoto();
}

export function stopPhotos() {
  wallObserver?.disconnect();
  wallObserver = undefined;
  wallStep = 0;
  clearTimeout(state.photoTimer);
  state.photoTimer = undefined;
  ++photoRequest;
  clearPhotoCache();
}
