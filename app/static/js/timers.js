import { state } from './state.js';
import { $, avatar, esc, today, uuid } from './helpers.js';
import { api } from './api.js';
import { actions } from './actions.js';
import { icon } from './icons.js';
import { bindBackdropClose } from './dialogs.js';
import {
  playRoutineCompletionSound,
  prepareCompletionSound,
  prepareRoutineCompletionSound
} from './celebrations.js';
import { christmasStatus } from './christmas.js';
import { formatCountdown, playCountdownSignal } from './countdown.js';
import {
  advanceTimer,
  completeTimerMember,
  decideTimerMember,
  finishTimerReview,
  maxTimerPoints,
  needsTimerReview,
  previewTimerAdjustments,
  restoreTimer,
  reviewReady,
  createTimer,
  extendTimer,
  maxTimerMinutes,
  remainingTime,
  timerMinutes,
  timerSeconds,
  timerTypes,
  toggleTimerPause
} from './timer-state.js';

const signedPoints = (amount) => (amount > 0 ? `+${amount}` : amount < 0 ? `−${-amount}` : '0');

const timerKey = 'samen-active-timer';
const timerSignalPeak = 0.21;
const timerUsesChristmasSound = () => christmasStatus(today(), state.screen.christmas).active;
const labels = {
  goal: ['Doeltimer', 'target', 'Eten, opruimen, aankleden'],
  regular: ['Gewone timer', 'timer', 'Spelen, schermtijd, koken']
};

function load(storage, key, fallback) {
  try {
    return JSON.parse(storage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}

function save(storage, key, value) {
  try {
    if (value === null) storage.removeItem(key);
    else storage.setItem(key, JSON.stringify(value));
  } catch {
    // The timer remains usable even if browser storage is unavailable.
  }
}

export function bindTimers() {
  let timer = restoreTimer(load(sessionStorage, timerKey, null), uuid());
  let type = 'goal',
    minutes = 5,
    memberIds = [],
    points = 0,
    displayedAdjustments = [],
    reviewing = false,
    needsLogin = false;
  const children = () => (state.data?.members || []).filter((m) => (m.role || 'child') === 'child');
  const child = (id) =>
    children().find((m) => m.id === id) || { id, name: 'Onbekend kind', avatar: '?' };
  const eligibleIds = () => children().map((m) => m.id);
  const button = document.createElement('button');
  button.type = 'button';
  button.id = 'timer-toggle';
  button.setAttribute('aria-haspopup', 'dialog');
  button.setAttribute('aria-controls', 'family-timer');
  button.innerHTML = `<span>${icon('timer')}</span><span id="timer-nav-label">Timer</span>`;
  ($('.dashboard-tab-buttons') || $('.dashboard-nav')).append(button);
  const dialog = document.createElement('dialog');
  dialog.id = 'family-timer';
  dialog.setAttribute('aria-labelledby', 'family-timer-title');
  document.body.append(dialog);

  function storeTimer(next) {
    timer = next;
    save(sessionStorage, timerKey, next);
  }

  function show() {
    if (!dialog.open) dialog.showModal();
  }

  function close() {
    dialog.close();
  }

  function clearTimer() {
    storeTimer(null);
    needsLogin = false;
    close();
    updateButton();
  }

  function updateButton(now = Date.now()) {
    button.classList.toggle('active', !!timer);
    button.classList.toggle(
      'timer-nav-urgent',
      timer?.type === 'goal' && timerSeconds(timer, now) <= 60
    );
    button.classList.toggle('timer-nav-paused', timer?.paused != null && !timer.result);
    const label = timer ? formatCountdown(timerSeconds(timer, now)) : 'Timer';
    const labelElement = $('#timer-nav-label');
    if (labelElement.textContent !== label || !button.hasAttribute('aria-label')) {
      labelElement.textContent = label;
      button.setAttribute('aria-label', timer ? `Timer, ${label}` : 'Timer');
    }
  }

  function updateSetup() {
    dialog
      .querySelectorAll('[data-timer-type]')
      .forEach((item) =>
        item.setAttribute('aria-pressed', String(item.dataset.timerType === type))
      );
    dialog
      .querySelectorAll('[data-timer-minutes]')
      .forEach((item) =>
        item.setAttribute('aria-pressed', String(Number(item.dataset.timerMinutes) === minutes))
      );
    $('#timer-duration').textContent = `${minutes} min`;
    $('#timer-minus').disabled = minutes <= 1;
    $('#timer-plus').disabled = minutes >= maxTimerMinutes;
    dialog
      .querySelectorAll('[data-timer-member]')
      .forEach((item) =>
        item.setAttribute('aria-pressed', String(memberIds.includes(item.dataset.timerMember)))
      );
    if (!memberIds.length || type !== 'goal') points = 0;
    $('#timer-points').hidden = type !== 'goal';
    $('#timer-points-value').textContent = points ? `±${points}` : '0';
    $('#timer-points-minus').disabled = points === 0;
    $('#timer-points-plus').disabled = !memberIds.length || points >= maxTimerPoints;
    $('#timer-points-note').textContent = !memberIds.length
      ? 'Selecteer minimaal één kind om punten te gebruiken.'
      : points
        ? `Per kind: +${points} bij behaald, −${points} bij niet behaald.`
        : 'Geen punten ingesteld.';
    if ($('#timer-member-summary'))
      $('#timer-member-summary').textContent = memberIds.length
        ? `${memberIds.length} ${memberIds.length === 1 ? 'kind' : 'kinderen'} geselecteerd`
        : 'Iedereen (geen persoonlijke timer)';
  }

  function resetMemberSelection() {
    const ids = Array.from(
      dialog.querySelectorAll('[data-timer-member]'),
      (item) => item.dataset.timerMember
    );
    memberIds = type === 'goal' ? ids : ids.filter((id) => state.childMode && id === state.member);
  }

  function setup() {
    dialog.dataset.mode = 'setup';
    const members = children();
    points = 0;
    dialog.innerHTML = `<div class="modal-head"><h2 id="family-timer-title">Timer instellen</h2><button type="button" data-timer-action="close" aria-label="Sluiten">${icon('close')}</button></div>
      <div class="timer-setup-body">
      <div role="group" aria-label="Timertype" class="timer-type-options">${timerTypes.map((key) => `<button type="button" class="secondary" data-timer-type="${key}" aria-pressed="false">${icon(labels[key][1])}<strong>${labels[key][0]}</strong><small>${labels[key][2]}</small></button>`).join('')}</div>
      <div class="timer-duration-group"><span class="timer-field-label">Duur in minuten</span><div class="timer-quick-minutes" role="group" aria-label="Duur in minuten">${timerMinutes.map((n) => `<button type="button" class="secondary" data-timer-minutes="${n}" aria-pressed="false">${n}</button>`).join('')}</div>
      <div class="timer-duration-adjust"><button id="timer-minus" type="button" class="secondary" aria-label="Minuut minder">${icon('minus')}</button><output id="timer-duration" aria-live="polite"></output><button id="timer-plus" type="button" class="secondary" aria-label="Minuut meer">${icon('plus')}</button></div></div>
      ${members.length ? `<div class="timer-member-group"><span class="timer-field-label">Voor wie?</span><div class="timer-profile-list" role="group" aria-label="Voor wie?">${members.map((m) => `<button type="button" class="timer-profile-button" data-timer-member="${esc(m.id)}" aria-pressed="false" aria-label="${esc(m.name)}"><span class="timer-profile-avatar">${avatar(m)}<span class="timer-profile-check">${icon('check')}</span></span><span>${esc(m.name)}</span></button>`).join('')}</div><small id="timer-member-summary" class="muted" aria-live="polite"></small></div>` : ''}
      <section id="timer-points" class="timer-points"><span class="timer-field-label">Punten per kind</span><div class="timer-duration-adjust"><button type="button" id="timer-points-minus" class="secondary" aria-label="Punt minder">${icon('minus')}</button><output id="timer-points-value" aria-live="polite"></output><button type="button" id="timer-points-plus" class="secondary" aria-label="Punt meer">${icon('plus')}</button></div><small id="timer-points-note" class="muted"></small></section>
      <div class="timer-setup-actions"><button type="button" data-timer-action="start" class="primary">${icon('play')} Start timer</button></div>
      </div>`;
    resetMemberSelection();
    updateSetup();
    show();
  }

  function runningMembers() {
    if (!timer.memberIds.length) return '';
    return `<div class="timer-profile-list timer-running-members" role="group" aria-label="${timer.type === 'goal' ? 'Klaar per kind' : 'Geselecteerde kinderen'}">${timer.memberIds
      .map((id) => {
        const m = child(id);
        const content = `<span class="timer-profile-avatar">${avatar(m)}<span class="timer-profile-check">${icon('check')}</span></span><span>${esc(m.name)}</span>`;
        return timer.type === 'goal'
          ? `<button type="button" class="timer-profile-button" data-timer-complete="${esc(id)}" aria-label="Klaar voor ${esc(m.name)}" aria-pressed="${timer.completedIds.includes(id)}">${content}<small data-timer-completion-status>${timer.completedIds.includes(id) ? 'Klaar' : 'Nog bezig'}</small></button>`
          : `<span class="timer-profile-button timer-profile-static">${content}</span>`;
      })
      .join('')}</div>`;
  }

  function renderRunning() {
    dialog.dataset.mode = 'running';
    const name = timer.memberIds.length === 1 ? ` · ${esc(child(timer.memberIds[0]).name)}` : '';
    dialog.innerHTML = `<div class="timer-live-header"><h2 id="family-timer-title">${icon(labels[timer.type][1])} ${labels[timer.type][0]}${name}</h2><button type="button" class="secondary" data-timer-action="close" aria-label="Minimaliseren">${icon('minus')}<span>Minimaliseren</span></button></div>
      <div class="timer-live-body"><div class="timer-dial-slot"><div class="timer-dial" role="timer" aria-live="off"><svg viewBox="0 0 200 200" aria-hidden="true"><circle class="timer-track" cx="100" cy="100" r="87"/><circle class="timer-ring" cx="100" cy="100" r="87" pathLength="100" transform="rotate(-90 100 100)"/></svg><div class="timer-digits"><strong id="timer-remaining"></strong><span id="timer-running-status"></span></div></div></div>
      <div class="timer-live-controls">${runningMembers()}<div class="timer-live-actions"><button type="button" class="secondary" data-timer-action="pause" id="timer-pause"></button><button type="button" class="secondary" data-timer-action="extend">${icon('plus')} 1 minuut</button>${timer.type === 'goal' && !timer.memberIds.length ? '<button type="button" class="primary" data-timer-action="done">Klaar!</button>' : ''}<button type="button" class="secondary" data-timer-action="stop">Stoppen</button></div></div></div>`;
    updateRunning();
    show();
    $('#timer-pause').focus({ preventScroll: true });
  }

  function updateRunning(now = Date.now()) {
    if (!timer || timer.result || dialog.dataset.mode !== 'running') return;
    const seconds = timerSeconds(timer, now);
    const phase = timer.type === 'goal' && seconds <= 60 ? 'urgent' : 'normal';
    dialog.dataset.phase = phase;
    const remaining = $('#timer-remaining');
    const status = $('#timer-running-status');
    const label = formatCountdown(seconds);
    const statusLabel =
      timer.paused !== null ? 'Gepauzeerd' : phase === 'normal' ? 'Nog te gaan' : 'Bijna voorbij';
    if (remaining.textContent !== label) remaining.textContent = label;
    if (status.textContent !== statusLabel) status.textContent = statusLabel;
    dialog.querySelector('.timer-ring').style.strokeDashoffset = String(
      100 * (1 - Math.min(1, remainingTime(timer, now) / timer.duration))
    );
    const pause = $('#timer-pause');
    const paused = timer.paused !== null;
    if (pause.dataset.paused !== String(paused)) {
      pause.dataset.paused = String(paused);
      pause.innerHTML = paused ? `${icon('play')} Hervatten` : `${icon('pause')} Pauzeren`;
    }
    dialog.querySelector('[data-timer-action="extend"]').disabled =
      timer.duration >= maxTimerMinutes * 60000;
    dialog.querySelectorAll('[data-timer-complete]').forEach((item) => {
      const done = timer.completedIds.includes(item.dataset.timerComplete);
      if (item.getAttribute('aria-pressed') !== String(done)) {
        item.setAttribute('aria-pressed', String(done));
        item.querySelector('[data-timer-completion-status]').textContent = done
          ? 'Klaar'
          : 'Nog bezig';
      }
    });
  }

  function renderReview() {
    if (dialog.open) dialog.close();
    if (!state.data) {
      dialog.dataset.mode = 'review-loading';
      dialog.innerHTML =
        '<div class="modal-head"><h2 id="family-timer-title">De tijd is voorbij!</h2></div><p>Gezinsgegevens worden geladen…</p><button type="button" class="secondary" data-timer-action="close">Later beoordelen</button>';
      show();
      return;
    }
    dialog.dataset.mode = 'review';
    const title = timer.result === 'completed' ? 'Iedereen is klaar!' : 'De tijd is voorbij!';
    dialog.dataset.phase = 'normal';
    dialog.innerHTML = `<div class="modal-head"><h2 id="family-timer-title">${title}</h2></div>
      <form id="timer-review-form"><p>Is het doel behaald?</p><div class="timer-review-rows">${timer.memberIds
        .map((id) => {
          const m = child(id);
          return `<div class="timer-review-row" data-review-member="${esc(id)}"><div class="timer-review-person">${avatar(m)}<div><strong>${esc(m.name)}</strong><small data-review-amount class="muted"></small></div></div><div class="timer-review-options" role="group" aria-label="Doel behaald voor ${esc(m.name)}"><button type="button" class="secondary" data-review-choice="yes" aria-pressed="false" aria-label="Ja, doel behaald voor ${esc(m.name)}">${icon('check')} Ja</button><button type="button" class="secondary" data-review-choice="no" aria-pressed="false" aria-label="Nee, doel niet behaald voor ${esc(m.name)}">${icon('close')} Nee</button></div></div>`;
        })
        .join('')}</div>
      <p class="timer-review-total" id="timer-review-total" aria-live="polite"></p>
      <label id="timer-review-auth" hidden>Beheerwachtwoord<input id="timer-review-password" type="password" autocomplete="current-password"></label>
      <p id="timer-review-error" class="form-error" role="alert"></p>
      <div class="timer-review-actions"><button type="button" class="secondary" data-timer-action="close">Later beoordelen</button><button type="submit" class="primary" id="timer-review-confirm">Bevestigen</button></div></form>`;
    $('#timer-review-form').onsubmit = submitReview;
    updateReview();
    show();
  }

  function updateReview() {
    if (dialog.dataset.mode !== 'review' || !timer || !needsTimerReview(timer)) return;
    displayedAdjustments =
      timer.submission?.adjustments ||
      previewTimerAdjustments(timer, state.data?.balances || {}, eligibleIds());
    const plus = displayedAdjustments.reduce((sum, item) => sum + Math.max(0, item.amount), 0);
    const minus = displayedAdjustments.reduce((sum, item) => sum + Math.min(0, item.amount), 0);
    for (const row of dialog.querySelectorAll('[data-review-member]')) {
      const id = row.dataset.reviewMember;
      const decision = timer.decisions[id];
      row.querySelectorAll('[data-review-choice]').forEach((item) => {
        item.setAttribute('aria-pressed', String(item.dataset.reviewChoice === decision));
        item.disabled = reviewing || !!timer.submission;
      });
      const amount = displayedAdjustments.find((item) => item.member_id === id)?.amount;
      const message = !timer.points
        ? 'Geen puntenwijziging'
        : !eligibleIds().includes(id)
          ? 'Kind niet beschikbaar · geen puntenwijziging'
          : !decision
            ? timer.awardSuccess
              ? `+${timer.points} bij behaald · maximaal −${timer.points} bij niet behaald`
              : `Maximaal ${timer.points} minpunten`
            : decision === 'yes' && !timer.awardSuccess
              ? 'Geen puntenwijziging'
              : decision === 'no' && amount > -timer.points
                ? `${signedPoints(amount)} punten · beperkt tot beschikbaar saldo`
                : `${signedPoints(amount)} punten`;
      const label = row.querySelector('[data-review-amount]');
      if (label.textContent !== message) label.textContent = message;
    }
    const summary = timer.points
      ? `Pluspunten: ${signedPoints(plus)} · minpunten: ${signedPoints(minus)}`
      : 'Geen punten ingesteld.';
    if ($('#timer-review-total').textContent !== summary)
      $('#timer-review-total').textContent = summary;
    const showLogin = needsLogin && displayedAdjustments.length > 0;
    $('#timer-review-auth').hidden = !showLogin;
    $('#timer-review-password').required = showLogin;
    $('#timer-review-password').disabled = reviewing;
    $('#timer-review-confirm').disabled = reviewing || !reviewReady(timer);
    dialog.querySelector('[data-timer-action="close"]').disabled = reviewing;
  }

  async function submitReview(event) {
    event.preventDefault();
    if (reviewing || !reviewReady(timer)) return;
    if (!timer.submission && !displayedAdjustments.length) {
      storeTimer(finishTimerReview(timer));
      needsLogin = false;
      renderResult();
      return;
    }
    // Freeze the exact confirmed preview before any request; retry the identical payload
    // even after a refresh or an ambiguous network error.
    const alreadyPending = !!timer.submission;
    if (!timer.submission)
      storeTimer({
        ...timer,
        submission: { timer_id: timer.id, points: timer.points, adjustments: displayedAdjustments }
      });
    reviewing = true;
    $('#timer-review-error').textContent = '';
    const password = $('#timer-review-password').value;
    $('#timer-review-password').value = '';
    updateReview();
    let loggedIn = false;
    try {
      if (needsLogin) {
        await api('/api/login', { method: 'POST', body: JSON.stringify({ password }) });
        loggedIn = true;
        needsLogin = false;
      }
      const result = await api('/api/admin/timers/points', {
        method: 'POST',
        body: JSON.stringify(timer.submission)
      });
      storeTimer(finishTimerReview(timer, result.adjustments));
      renderResult();
      actions.refresh(true);
    } catch (error) {
      if (error.status === 401) {
        needsLogin = true;
        if (!alreadyPending) storeTimer({ ...timer, submission: null });
      }
      if (
        error.status === 404 ||
        (error.status === 409 &&
          error.message === 'De beschikbare punten zijn gewijzigd. Controleer de nieuwe aftrek.')
      ) {
        // The server explicitly rejected the entire transaction: show a fresh preview.
        storeTimer({ ...timer, submission: null });
        await actions.refresh(true);
      }
      if (
        error.status === 409 &&
        error.message === 'Deze timer is al met andere uitkomsten verwerkt.'
      ) {
        // A duplicated tab may have already submitted this timer. No new mutation is possible.
        const acknowledge = document.createElement('button');
        acknowledge.type = 'button';
        acknowledge.className = 'secondary';
        acknowledge.textContent = 'Sluiten zonder nieuwe boeking';
        acknowledge.dataset.timerAction = 'acknowledge';
        if (!dialog.querySelector('[data-timer-action="acknowledge"]'))
          $('#timer-review-form').append(acknowledge);
      }
      $('#timer-review-error').textContent =
        needsLogin && error.status === 401 && !password
          ? 'Meld je aan als beheerder om de puntenwijziging te bevestigen.'
          : error.message;
    } finally {
      if (loggedIn) {
        try {
          await api('/api/logout', { method: 'POST' });
        } catch {
          // A temporary timer login ends automatically when the server session expires.
        }
      }
      reviewing = false;
      if (dialog.dataset.mode === 'review') {
        updateReview();
        if (!$('#timer-review-auth').hidden)
          $('#timer-review-password').focus({ preventScroll: true });
      }
    }
  }

  function renderResult() {
    if (timer.memberIds.length && !state.data) {
      if (dialog.open) dialog.close();
      dialog.dataset.mode = 'result-loading';
      dialog.innerHTML =
        '<div class="modal-head"><h2 id="family-timer-title">Timer afgelopen</h2></div><p>Gezinsgegevens worden geladen…</p><button type="button" class="secondary" data-timer-action="close">Later bekijken</button>';
      show();
      return;
    }
    if (needsTimerReview(timer)) {
      renderReview();
      return;
    }
    if (dialog.open) dialog.close();
    dialog.dataset.mode = 'result';
    const success = timer.result === 'completed';
    const sad = !success && timer.type === 'goal';
    dialog.dataset.phase = sad ? 'urgent' : 'normal';
    const face = success ? '😊' : sad ? '🙁' : '⏰';
    const outcomes =
      timer.reviewed && timer.memberIds.length
        ? `<ul class="timer-result-members">${timer.memberIds
            .map((id) => {
              const m = child(id);
              const amount = timer.adjustments.find((item) => item.member_id === id)?.amount || 0;
              return `<li>${avatar(m)}<span>${esc(m.name)} · ${timer.decisions[id] === 'yes' ? 'Behaald' : 'Niet behaald'}</span><strong>${amount ? `${signedPoints(amount)} punten` : 'Geen puntenwijziging'}</strong></li>`;
            })
            .join('')}</ul>`
        : '';
    dialog.innerHTML = `<div class="timer-result-body"><span class="timer-result-icon" aria-hidden="true">${face}</span><h2 id="family-timer-title">${success ? 'Goed gedaan!' : 'De tijd is voorbij!'}</h2>${outcomes}<button type="button" class="primary" data-timer-action="acknowledge">Sluiten</button></div>`;
    show();
    dialog.querySelector('[data-timer-action="acknowledge"]').focus({ preventScroll: true });
  }

  function tick() {
    const now = Date.now();
    if (timer && !timer.result) {
      const next = advanceTimer(timer, now);
      if (next.timer !== timer) {
        storeTimer(next.timer);
        if (timer.result === 'expired') {
          const expiredId = timer.id;
          const christmas = timerUsesChristmasSound();
          prepareRoutineCompletionSound(christmas).then((ready) => {
            if (timer?.id !== expiredId) return;
            if (ready) playRoutineCompletionSound(christmas);
            else playCountdownSignal(2, timerSignalPeak);
          });
        } else if (next.signal !== null) playCountdownSignal(next.signal, timerSignalPeak);
        if (timer.result) renderResult();
      }
      if (dialog.open) updateRunning(now);
    }
    if (
      dialog.open &&
      ['review-loading', 'result-loading'].includes(dialog.dataset.mode) &&
      state.data
    )
      renderResult();
    else if (dialog.open && dialog.dataset.mode === 'review' && !reviewing) updateReview();
    updateButton(now);
  }

  button.onclick = () => {
    tick();
    if (!timer) setup();
    else if (timer.result) {
      if (!dialog.open) renderResult();
    } else renderRunning();
  };
  bindBackdropClose(dialog, () => {
    if (dialog.dataset.mode === 'setup') close();
  });
  dialog.addEventListener('cancel', (event) => {
    event.preventDefault();
    if (reviewing) return;
    if (timer?.result && !needsTimerReview(timer)) clearTimer();
    else close();
  });
  dialog.addEventListener('click', (event) => {
    const target = event.target.closest('button');
    if (!target || target.disabled) return;
    const action = target.dataset.timerAction;
    if (dialog.dataset.mode === 'setup') {
      if (target.dataset.timerType && target.dataset.timerType !== type) {
        type = target.dataset.timerType;
        resetMemberSelection();
      }
      if (target.dataset.timerMinutes) minutes = Number(target.dataset.timerMinutes);
      if (target.id === 'timer-minus') minutes--;
      if (target.id === 'timer-plus') minutes++;
      if (target.dataset.timerMember) {
        const id = target.dataset.timerMember;
        memberIds = memberIds.includes(id)
          ? memberIds.filter((member) => member !== id)
          : [...memberIds, id];
      }
      if (target.id === 'timer-points-minus') points--;
      if (target.id === 'timer-points-plus') points++;
      if (action === 'start') {
        const started = createTimer(type, minutes, memberIds, Date.now(), points, uuid());
        storeTimer(started);
        const audioReady = prepareCompletionSound();
        prepareRoutineCompletionSound(timerUsesChristmasSound());
        audioReady.then((ready) => {
          if (ready && timer === started) playCountdownSignal(0, timerSignalPeak);
        });
        renderRunning();
        updateButton();
        return;
      }
      updateSetup();
    }
    if (reviewing) return;
    if (dialog.dataset.mode === 'review' && target.dataset.reviewChoice) {
      const id = target.closest('[data-review-member]').dataset.reviewMember;
      storeTimer(decideTimerMember(timer, id, target.dataset.reviewChoice));
      updateReview();
      return;
    }
    if (action === 'close') close();
    if (action === 'acknowledge') clearTimer();
    if (dialog.dataset.mode === 'running' && timer) {
      tick(); // Do not allow pause, extension or completion after expiry.
      if (timer.result) return;
      if (action === 'pause') storeTimer(toggleTimerPause(timer, Date.now()));
      if (action === 'extend') storeTimer(extendTimer(timer, Date.now()));
      if (action === 'stop') clearTimer();
      if (action === 'done' || target.dataset.timerComplete) {
        storeTimer(completeTimerMember(timer, target.dataset.timerComplete || '', Date.now()));
        if (timer.result) {
          playCountdownSignal(2, timerSignalPeak);
          renderResult();
        }
      }
      tick();
    }
  });
  if (timer) storeTimer(timer);
  if (timer?.result) renderResult();
  tick();
  setInterval(tick, 250);
  document.addEventListener('visibilitychange', tick);
}
