import { state } from '../state.js';
import { $, avatar, esc, uuid } from '../helpers.js';
import { api } from '../api.js';
import { actions } from '../actions.js';
import { toast } from '../dialogs.js';
import { icon } from '../icons.js';
import { games } from './registry.js';
import { celebrateGameCompletion, prepareGameCelebrationSound } from './celebration.js';

const purchaseRetries = new Map();
let dialog,
  stopConfirmation,
  session,
  cleanup = () => {},
  timer,
  pending = false,
  soundEnabled = true;
let moveRetry = null;
let stopping = false;
let purchasePending = false;
let syncController = null;
let pageActive = true;

function abortSync() {
  syncController?.abort();
  syncController = null;
}

export function isGameOpen() {
  return purchasePending || Boolean(dialog?.open);
}

export function gamesView() {
  const member = state.data.members.find((m) => m.id === state.member);
  const balance = state.data.balances[state.member]?.available || 0;
  const active = state.data.game_sessions?.find((s) => s.member_id === state.member);
  return `<section class="games-page"><h1>Spelletjes</h1><p>Kies je naam en koop één spelsessie met je punten.</p><div class="game-profiles" role="group" aria-label="Speler">${state.data.members.map((m) => `<button class="secondary ${m.id === state.member ? 'active' : ''}" data-member="${m.id}" aria-pressed="${m.id === state.member}">${avatar(m)}${esc(m.name)}</button>`).join('')}</div><p>${member ? `${esc(member.name)} · ${balance} punten beschikbaar` : 'Kies eerst een gezinslid.'}</p>${active ? `<p class="notice">Je hebt een lopende spelsessie. ${active.expires_at === null ? 'Je kunt op je eigen tempo verder spelen.' : 'De tijd loopt door als je dit scherm verlaat.'}</p><button class="primary" data-resume-game="${active.id}">Verder spelen</button>` : ''}<div class="reward-grid">${state.data.games.map((g) => `<article class="panel reward-card"><span class="reward-icon" aria-hidden="true">${esc(g.icon)}</span><h2>${esc(g.title)}</h2><p>${esc(g.description)}</p>${g.id === 'memory' ? '<p class="muted">Foto’s uit jullie geselecteerde Immich-albums. Minstens 6 foto’s nodig.</p>' : ''}<button class="primary" data-buy-game="${g.id}" ${!member || active || balance < g.price || (g.id === 'memory' && state.data.photos.length < 6) ? 'disabled' : ''}>Speel voor ${g.price} punten</button></article>`).join('')}</div><p class="muted">Eén aankoop = één spel. Stoppen of tijd om? De sessie eindigt zonder teruggave van punten. Spelprijzen stel je in via Beheer.</p>${state.childMode ? '<button class="secondary" data-tab="child-dashboard">Terug naar mijn dag</button>' : ''}</section>`;
}

function ensureDialog() {
  if (dialog) return;
  // Do not leave an old page's read-only polling request running during navigation.
  window.addEventListener('pagehide', () => {
    pageActive = false;
    abortSync();
  });
  window.addEventListener('pageshow', () => {
    pageActive = true;
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) abortSync();
  });
  dialog = document.createElement('dialog');
  dialog.id = 'game-dialog';
  dialog.setAttribute('aria-labelledby', 'game-title');
  stopConfirmation = document.createElement('dialog');
  stopConfirmation.id = 'game-stop-confirmation';
  stopConfirmation.setAttribute('aria-labelledby', 'game-stop-title');
  stopConfirmation.setAttribute('aria-describedby', 'game-stop-message');
  stopConfirmation.innerHTML = `<h2 id="game-stop-title">Spel stoppen?</h2><p id="game-stop-message">Je spel eindigt en je krijgt je punten niet terug.</p><div class="form-actions"><button type="button" class="secondary" autofocus>Verder spelen</button><button type="button" class="danger">Ja, stoppen</button></div>`;
  function continueGame() {
    if (pending) return;
    stopConfirmation.close();
    $('#game-stop')?.focus({ preventScroll: true });
  }
  stopConfirmation.querySelector('.secondary').onclick = continueGame;
  stopConfirmation.addEventListener('cancel', (event) => {
    event.preventDefault();
    continueGame();
  });
  stopConfirmation.querySelector('.danger').onclick = async () => {
    if (pending) return;
    const buttons = stopConfirmation.querySelectorAll('button');
    buttons.forEach((button) => (button.disabled = true));
    try {
      await send('stop');
    } finally {
      buttons.forEach((button) => (button.disabled = false));
      // A failed request returns to the game so the error and retry remain accessible.
      if (stopConfirmation.open) continueGame();
    }
  };
  document.body.append(dialog, stopConfirmation);
  dialog.addEventListener('cancel', (e) => {
    e.preventDefault();
    stop();
  });
}

function stop() {
  if (pending) return;
  if (session.status === 'active') {
    if (!stopConfirmation.open) {
      if (session.game_id === 'words') games.words.stopAudio();
      stopConfirmation.showModal();
    }
    return;
  }
  close();
}

function close() {
  abortSync();
  games[session?.game_id]?.stopAudio?.();
  cleanup();
  cleanup = () => {};
  clearInterval(timer);
  stopConfirmation.close();
  dialog.close();
  dialog.replaceChildren();
  session = null;
  moveRetry = null;
  stopping = false;
  actions.refresh(true);
}

function draw(next) {
  if (
    !stopping &&
    next.status === 'active' &&
    next.expires_at !== null &&
    next.expires_at * 1000 <= Date.now()
  )
    next = { ...next, status: 'expired' };
  const completedNow = session?.status === 'active' && next.status === 'completed';
  const changed =
    !session ||
    session.id !== next.id ||
    session.version !== next.version ||
    session.status !== next.status;
  session = next;
  // A terminal server response after confirming Stoppen always returns directly.
  // Another device may already have completed the session, or its clock may have expired.
  if (session.status === 'stopped' || (stopping && session.status !== 'active')) {
    close();
    return;
  }
  if (!changed) return;
  const focused = dialog.contains(document.activeElement) ? document.activeElement : null;
  const focusKey = focused?.dataset.gameControl;
  const focusId = focused?.id;
  if (session.status !== 'active') {
    abortSync();
    stopConfirmation.close();
    games[session.game_id].stopAudio?.();
  }
  cleanup();
  dialog.dataset.game = session.game_id;
  const titleIcon = games[session.game_id].titleIcon;
  const title = state.data.games.find((g) => g.id === session.game_id)?.title || 'Spelletje';
  dialog.innerHTML = `<header class="game-header"><h2 id="game-title">${titleIcon ? `<span class="game-title-icon" aria-hidden="true">${esc(titleIcon)}</span>` : ''}${esc(title)}</h2><span id="game-countdown" role="status"></span><div class="game-header-actions"><button type="button" class="secondary game-sound" id="game-sound"></button><button class="secondary" id="game-stop">${session.status === 'active' ? 'Stoppen' : 'Sluiten'}</button></div></header><div id="game-board"></div><p id="game-error" role="alert"></p>`;
  $('#game-stop').onclick = stop;
  const updateSound = () => {
    const button = $('#game-sound');
    button.innerHTML = `${icon(soundEnabled ? 'volume' : 'muted')}<span>Geluid ${soundEnabled ? 'aan' : 'uit'}</span>`;
    button.setAttribute('aria-pressed', String(soundEnabled));
    button.setAttribute('aria-label', soundEnabled ? 'Geluid uitzetten' : 'Geluid aanzetten');
    button.title = button.getAttribute('aria-label');
  };
  $('#game-sound').onclick = () => {
    soundEnabled = !soundEnabled;
    if (!soundEnabled) games[session.game_id].stopAudio?.();
    updateSound();
  };
  updateSound();
  if (session.status === 'active') {
    cleanup = games[session.game_id].mount(
      $('#game-board'),
      session.board,
      (value) => send('move', value),
      () => soundEnabled
    );
  } else {
    $('#game-board').innerHTML =
      `<div class="game-finish"><span aria-hidden="true">${session.status === 'completed' ? '🌟' : '👋'}</span><h3>${session.status === 'completed' ? 'Goed gedaan! Je spel is klaar.' : 'Je spelsessie is afgelopen.'}</h3><p>Bedankt voor het spelen!</p><button class="primary" id="game-done">Terug naar het dashboard</button></div>`;
    if (session.status === 'expired' && games[session.game_id].review) {
      const review = document.createElement('div');
      $('#game-board').prepend(review);
      cleanup = games[session.game_id].review(review, session.board);
    }
    $('#game-done').onclick = close;
    clearInterval(timer);
    if (completedNow) {
      const member = state.data.members.find((person) => person.id === session.member_id);
      cleanup = celebrateGameCompletion(
        member?.name || 'topper',
        dialog,
        games[session.game_id].celebrationVariantFor?.(session.board) ??
          games[session.game_id].celebrationVariant,
        () => soundEnabled
      );
    }
  }
  if (dialog.open && !$('#game-celebration-dialog')?.open) {
    const target =
      $('#game-done') ||
      (focusKey
        ? dialog.querySelector(`[data-game-control="${CSS.escape(focusKey)}"]:not(:disabled)`)
        : null) ||
      (focusId ? dialog.querySelector(`#${CSS.escape(focusId)}`) : null) ||
      (focusKey ? dialog.querySelector('[data-game-control]:not(:disabled)') : null);
    target?.focus();
  }
}

async function send(action, value = null) {
  if (pending || session?.status !== 'active') return;
  if (moveRetry && (moveRetry.action !== action || moveRetry.value !== value)) {
    $('#game-error').textContent = 'Probeer eerst dezelfde zet opnieuw te versturen.';
    return 'retry';
  }
  if (action === 'move' && soundEnabled) prepareGameCelebrationSound();
  pending = true;
  stopping = action === 'stop';
  abortSync();
  moveRetry ||= { request_id: uuid(), version: session.version, action, value };
  try {
    const next = await api(`/api/game-sessions/${session.id}/actions`, {
      method: 'POST',
      body: JSON.stringify(moveRetry)
    });
    moveRetry = null;
    draw(next);
    if ($('#game-error')) $('#game-error').textContent = '';
    return next;
  } catch (e) {
    if (e.status && e.status < 500) moveRetry = null;
    if (e.status === 409) await sync(true);
    if ($('#game-error'))
      $('#game-error').textContent =
        e.message + (moveRetry ? ' Tik nogmaals om dezelfde zet opnieuw te versturen.' : '');
    return moveRetry ? 'retry' : null;
  } finally {
    pending = false;
    stopping = moveRetry?.action === 'stop';
  }
}

async function sync(force = false) {
  if (!session || !pageActive || document.hidden || (syncController && !force)) return;
  abortSync();
  const controller = new AbortController();
  syncController = controller;
  const id = session.id;
  try {
    const next = await api(`/api/game-sessions/${id}`, { signal: controller.signal });
    if (
      !controller.signal.aborted &&
      session?.id === id &&
      next.version >= session.version &&
      (!pending || force)
    )
      draw(next);
  } catch (e) {
    if (!controller.signal.aborted && session?.id === id && $('#game-error'))
      $('#game-error').textContent = e.message;
  } finally {
    if (syncController === controller) syncController = null;
  }
}

function open(next) {
  abortSync();
  ensureDialog();
  if (session) games[session.game_id].stopAudio?.();
  cleanup();
  clearInterval(timer);
  session = null;
  moveRetry = null;
  stopping = false;
  draw(next);
  if (!session) return;
  dialog.showModal();
  if (session.status === 'active')
    timer = setInterval(() => {
      if (!session) return;
      const remaining =
        session.expires_at === null
          ? null
          : Math.max(0, Math.ceil(session.expires_at - Date.now() / 1000));
      if ($('#game-countdown'))
        $('#game-countdown').textContent =
          remaining !== null && remaining <= 30 ? `Nog ${remaining} seconden` : '';
      if (remaining === 0 && !stopping) draw({ ...session, status: 'expired' });
      else if (!pending && !moveRetry) sync();
    }, 1000);
}

async function buy(id, button) {
  if (purchasePending) return;
  purchasePending = true;
  button.disabled = true;
  const game = state.data.games.find((g) => g.id === id);
  const memberId = state.member;
  const key = `${memberId}:${id}:${game.version}`;
  let body = purchaseRetries.get(key);
  try {
    if (!body && games[id].chooseOptions) {
      const options = await games[id].chooseOptions(game.price, {
        memberId,
        photos: state.data.photos
      });
      if (!options) return;
      body = {
        request_id: uuid(),
        member_id: memberId,
        price: game.price,
        version: game.version,
        ...options
      };
    }
    body ||= {
      request_id: uuid(),
      member_id: memberId,
      price: game.price,
      version: game.version
    };
    purchaseRetries.set(key, body);
    const next = await api(`/api/games/${id}/sessions`, {
      method: 'POST',
      body: JSON.stringify(body)
    });
    purchaseRetries.delete(key);
    open(next);
    actions.refresh(true);
  } catch (e) {
    if (e.status && e.status < 500) purchaseRetries.delete(key);
    toast(e.message);
  } finally {
    purchasePending = false;
    button.disabled = false;
  }
}

export function bindGames() {
  document
    .querySelectorAll('[data-buy-game]')
    .forEach((b) => (b.onclick = () => buy(b.dataset.buyGame, b)));
  document.querySelectorAll('[data-resume-game]').forEach(
    (b) =>
      (b.onclick = async () => {
        try {
          open(await api(`/api/game-sessions/${b.dataset.resumeGame}`));
        } catch (e) {
          toast(e.message);
        }
      })
  );
}
