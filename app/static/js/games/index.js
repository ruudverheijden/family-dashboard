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
  return `<section class="games-page"><h1>Spelletjes</h1><p>Kies je naam en koop één spelsessie met je punten.</p><div class="game-profiles" role="group" aria-label="Speler">${state.data.members.map((m) => `<button class="secondary ${m.id === state.member ? 'active' : ''}" data-member="${m.id}" aria-pressed="${m.id === state.member}">${avatar(m)}${esc(m.name)}</button>`).join('')}</div><p>${member ? `${esc(member.name)} · ${balance} punten beschikbaar` : 'Kies eerst een gezinslid.'}</p>${active ? `<p class="notice">Je hebt een lopende spelsessie. De tijd loopt door als je dit scherm verlaat.</p><button class="primary" data-resume-game="${active.id}">Verder spelen</button>` : ''}<div class="reward-grid">${state.data.games.map((g) => `<article class="panel reward-card"><span class="reward-icon" aria-hidden="true">${esc(g.icon)}</span><h2>${esc(g.title)}</h2><p>${esc(g.description)}</p>${g.id === 'memory' ? '<p class="muted">Foto’s uit jullie geselecteerde Immich-albums. Minstens 6 foto’s nodig.</p>' : ''}<button class="primary" data-buy-game="${g.id}" ${!member || active || balance < g.price || (g.id === 'memory' && state.data.photos.length < 6) ? 'disabled' : ''}>Speel voor ${g.price} punten</button></article>`).join('')}</div><p class="muted">Eén aankoop = één spel. Stoppen of tijd om? De sessie eindigt zonder teruggave van punten. Spelprijzen stel je in via Beheer.</p>${state.childMode ? '<button class="secondary" data-tab="child-dashboard">Terug naar mijn dag</button>' : ''}</section>`;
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
    stopConfirmation.close();
    $('#game-stop').focus({ preventScroll: true });
  }
  stopConfirmation.querySelector('.secondary').onclick = continueGame;
  stopConfirmation.addEventListener('cancel', (event) => {
    event.preventDefault();
    continueGame();
  });
  stopConfirmation.querySelector('.danger').onclick = () => {
    stopConfirmation.close();
    send('stop');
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
    if (!stopConfirmation.open) stopConfirmation.showModal();
    return;
  }
  close();
}

function close() {
  abortSync();
  games[session?.game_id]?.stopAudio?.();
  cleanup();
  clearInterval(timer);
  stopConfirmation.close();
  dialog.close();
  session = null;
  moveRetry = null;
  actions.refresh(true);
}

function draw(next) {
  if (next.status === 'active' && next.expires_at * 1000 <= Date.now())
    next = { ...next, status: 'expired' };
  const completedNow = session?.status === 'active' && next.status === 'completed';
  const changed =
    !session ||
    session.id !== next.id ||
    session.version !== next.version ||
    session.status !== next.status;
  session = next;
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
    $('#game-done').onclick = close;
    clearInterval(timer);
    if (completedNow) {
      const member = state.data.members.find((person) => person.id === session.member_id);
      cleanup = celebrateGameCompletion(
        member?.name || 'topper',
        dialog,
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
  draw(next);
  dialog.showModal();
  if (next.status === 'active')
    timer = setInterval(() => {
      if (!session) return;
      const remaining = Math.max(0, Math.ceil(session.expires_at - Date.now() / 1000));
      if ($('#game-countdown'))
        $('#game-countdown').textContent = remaining <= 30 ? `Nog ${remaining} seconden` : '';
      if (!remaining) draw({ ...session, status: 'expired' });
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
      const options = await games[id].chooseOptions(game.price);
      if (!options) return;
      body = {
        request_id: uuid(),
        member_id: memberId,
        price: game.price,
        version: game.version,
        ...options
      };
    }
    // Verify selected photos load before spending points. No independent photo cache.
    if (id === 'memory' && !body) {
      try {
        await Promise.all(
          state.data.photos.slice(0, 6).map(async (p) => {
            const response = await fetch(`/api/photos/${encodeURIComponent(p.id)}`);
            if (!response.ok)
              throw new Error(
                'De foto’s laden niet. Controleer Immich; er zijn geen punten afgeschreven.'
              );
            const bitmap = await createImageBitmap(await response.blob());
            bitmap.close();
          })
        );
      } catch {
        throw new Error(
          'De foto’s laden niet. Controleer Immich; er zijn geen punten afgeschreven.'
        );
      }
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
