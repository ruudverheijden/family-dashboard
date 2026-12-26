import { renderBirthdayNotifications } from './birthdays.js';
import { bindAgendaScroll } from './agenda-scroll.js';
import { christmasCelebration, christmasStatus, updateChristmas } from './christmas.js';
import { bindSavingsCard } from './savings.js';
import { gamesView, bindGames } from './games/index.js';
import { isAgendaOpen, state } from './state.js';
import { $, avatar, esc, fmt, parseDay, personName, plusDay, today, uuid } from './helpers.js';
import { api, mutate } from './api.js';
import {
  calendarShell,
  renderCalendarStatus,
  routineDetailCard,
  syncAgendaColumnWidths,
  updateHeaderDate
} from './calendar.js';
import { groceriesView } from './groceries.js';
import { renderWall } from './wall.js';
import { icon } from './icons.js';
import {
  childModeView,
  childRewardsView,
  navigateChildRoutine,
  resetChildRoutineSelection
} from './child-mode.js';
import { requestReward } from './rewards.js';
import { toast } from './dialogs.js';
import { actions } from './actions.js';
import {
  celebrateRoutineCompletion,
  celebrateTaskCompletion,
  playCompletionSound,
  playRoutineCompletionSound,
  prepareRoutineCompletionSound,
  prepareCompletionSound
} from './celebrations.js';

const taskHideTimers = new Map();
const dashboardViews = {
  calendar: ['Kalender', calendarShell],
  games: ['Spelletjes', gamesView],
  groceries: ['Boodschappen', groceriesView],
  'child-dashboard': ['Mijn dag', childModeView],
  'child-rewards': ['Mijn beloningen', childRewardsView]
};
let lastToday = '';
let openedRoutine = null;
let routinePanelHTML = '';
let refreshQueued = false;
let queuedRefreshWaiters = [];
let dashboardMarkup = '';
let profileMarkup = '';
let parentScroll;

function delayCompletedTaskHide(runId) {
  clearTimeout(taskHideTimers.get(runId));
  state.agendaTasksAwaitingHide.add(runId);
  taskHideTimers.set(
    runId,
    setTimeout(() => {
      taskHideTimers.delete(runId);
      state.agendaTasksAwaitingHide.delete(runId);
      render();
    }, 5000)
  );
}

function cancelCompletedTaskHide(runId) {
  clearTimeout(taskHideTimers.get(runId));
  taskHideTimers.delete(runId);
  state.agendaTasksAwaitingHide.delete(runId);
}

export function applyTheme() {
  document.documentElement.dataset.theme = state.darkMode ? 'dark' : 'light';
  document.documentElement.style.colorScheme = state.darkMode ? 'dark' : 'light';
  $('meta[name="theme-color"]').content = state.darkMode ? '#171b18' : '#f7f5f0';
}
function stateQuery() {
  const params = new URLSearchParams();
  if (state.day) params.set('day', state.day);
  if (isAgendaOpen() && state.view !== 'day')
    params.set('period', state.view === 'week' ? 'week' : 'three-day');
  return params.toString();
}
export async function refresh(force = false) {
  if (state.busy) {
    if (!force) return;
    refreshQueued = true;
    return new Promise((resolve) => queuedRefreshWaiters.push(resolve));
  }
  state.busy = true;
  try {
    const currentDay = today();
    // Follow today across midnight or tab suspension; preserve deliberate date browsing.
    if (state.childMode || (lastToday && state.day === lastToday)) state.day = currentDay;
    if (lastToday && state.childModeReturn?.day === lastToday)
      state.childModeReturn.day = currentDay;
    lastToday = currentDay;
    const query = stateQuery();
    const fresh = await api('/api/state' + (query ? '?' + query : ''));
    // Navigation may have changed the requested period while this response was in flight.
    if (query !== stateQuery()) {
      refreshQueued = true;
      return;
    }
    $('#connection').classList.add('hidden');
    const serialized = JSON.stringify(fresh);
    state.data = fresh;
    renderBirthdayNotifications(fresh.birthday_notifications);
    if (!state.day) state.day = fresh.day;
    renderRoutinePanel();
    if (serialized !== state.lastJSON || force || state.pendingRefresh) {
      state.lastJSON = serialized;
      const active = document.activeElement;
      const editing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(active?.tagName);
      if (!$('#dialog').open && !editing) render();
      else state.pendingRefresh = true;
    }
  } catch (e) {
    const message =
      e.status >= 500
        ? `De server gaf een foutmelding (${e.status}). ${e.message}`
        : e.status
          ? `Het dashboard kon niet worden geladen (${e.status}). ${e.message}`
          : e.networkError
            ? 'Geen verbinding met de server. Controleer de verbinding en probeer opnieuw.'
            : e.message;
    if (state.data) {
      $('#connection [data-connection-message]').textContent = message;
      $('#connection').classList.remove('hidden');
    } else {
      $('#connection').classList.add('hidden');
      if (!$('#retry-load')) {
        $('#dashboard-content').innerHTML =
          `<section class="load-error" role="alert"><h2>Het dashboard kon niet worden geladen</h2><p id="load-error-message"></p><button id="retry-load" class="primary">Opnieuw proberen</button></section>`;
        $('#retry-load').onclick = () => refresh(true);
      }
      $('#load-error-message').textContent = message;
    }
  } finally {
    state.busy = false;
    if (refreshQueued) {
      refreshQueued = false;
      const waiters = queuedRefreshWaiters;
      queuedRefreshWaiters = [];
      await refresh(true);
      for (const resolve of waiters) resolve();
    }
  }
}
export function render() {
  if (!state.data) return;
  document.querySelectorAll('[data-tab]').forEach((b) => {
    const active = b.dataset.tab === state.tab;
    b.classList.toggle('active', active);
    if (active) b.setAttribute('aria-current', 'page');
    else b.removeAttribute('aria-current');
  });
  document.body.classList.toggle('child-mode', state.childMode);
  $('#child-dashboard-tab').hidden = !state.childMode;
  $('#child-rewards-tab').hidden = !state.childMode;
  $('#child-mode-close').hidden = !state.childMode;
  const children = state.data.members.filter((member) => (member.role || 'child') === 'child');
  const profiles = JSON.stringify(
    children.map((member) => [member.id, member.name, avatar(member)])
  );
  if (profiles !== profileMarkup) {
    const switcher = $('#child-profile-switcher');
    const existing = new Map(
      [...switcher.children].map((button) => [button.dataset.childProfile, button])
    );
    for (const [id, button] of existing) {
      if (!children.some((child) => child.id === id)) button.remove();
    }
    children.forEach((member, index) => {
      const button = existing.get(member.id) || document.createElement('button');
      button.type = 'button';
      button.className = 'child-profile-button';
      button.dataset.childMode = 'enter';
      button.dataset.childProfile = member.id;
      button.setAttribute('aria-label', `Kindmodus voor ${member.name}`);
      button.title = member.name;
      const image = avatar(member);
      if (button.dataset.avatarMarkup !== image) {
        button.innerHTML = image;
        button.dataset.avatarMarkup = image;
      }
      if (switcher.children[index] !== button)
        switcher.insertBefore(button, switcher.children[index] || null);
    });
    profileMarkup = profiles;
  }
  updateBrand();
  const content = $('#dashboard-content');
  const [label, view] = dashboardViews[state.tab];
  content.setAttribute('aria-label', label);
  const markup = view();
  if (markup !== dashboardMarkup) {
    content.innerHTML = markup;
    dashboardMarkup = markup;
  }
  updateHeaderDate();
  renderWall();
  renderCalendarStatus();
  bindContent();
  bindAgendaScroll($('.calendar-time-scroll'));

  function updateBrand() {
    const { brand_title: title, brand_subtitle: subtitle, brand_image: image } = state.data.config;
    const logo = $('.brandmark');
    logo.innerHTML = image
      ? `<img src="/brand-image/${state.data.config.brand_version}" alt="">`
      : '<span>s</span><span>✳</span>';
    $('#brand-title').textContent = title;
    $('#brand-caption').textContent = subtitle;
    $('.brand').setAttribute('aria-label', `${title} startpagina`);
    document.title = `${title} — gezinsdashboard`;
  }
  updateChristmas();
  syncAgendaColumnWidths();
  state.pendingRefresh = false;
}
export async function operation(fn, button) {
  if (button) button.disabled = true;
  if (button?.closest('#routine-dialog')) $('#routine-dialog-error').textContent = '';
  try {
    await fn();
    await refresh(true);
  } catch (e) {
    toast(e.message);
    if (button?.closest('#routine-dialog')) $('#routine-dialog-error').textContent = e.message;
    if (e.status === 409) await refresh(true);
  } finally {
    if (button) button.disabled = false;
  }
}
function bindRunControls(root = document) {
  root.querySelectorAll('[data-run]').forEach(
    (b) =>
      (b.onclick = () => {
        const r = state.data.runs.find((x) => x.id === b.dataset.run);
        const step = Number(b.dataset.step);
        if (b.disabled || !r || (state.childMode && r.done.includes(step))) return;
        return operation(async () => {
          const completing = !r.done.includes(step),
            done = completing ? [...r.done, step] : r.done.filter((s) => s !== step),
            completingChildRoutine =
              completing &&
              r.kind === 'routines' &&
              state.childMode &&
              state.tab === 'child-dashboard' &&
              done.length === r.body.steps.length;
          const christmasCompletion =
            completingChildRoutine && christmasStatus(today(), state.screen.christmas).active;
          const soundReady = completing ? prepareCompletionSound() : null;
          const routineSoundReady = completingChildRoutine
            ? prepareRoutineCompletionSound(christmasCompletion)
            : null;
          await mutate('runs', r, {
            done
          });
          if (soundReady) {
            Promise.all([soundReady, routineSoundReady]).then(([ready, routineReady]) => {
              if (!ready) return;
              if (!christmasCompletion) playCompletionSound();
              if (routineReady) playRoutineCompletionSound(christmasCompletion);
            });
          }
          if (r.kind === 'tasks') {
            if (completing) delayCompletedTaskHide(r.id);
            else cancelCompletedTaskHide(r.id);
          }
          if (completing) {
            if (r.kind === 'routines') {
              if (state.tab === 'child-dashboard') celebrateTaskCompletion(b);
              if (done.length === r.body.steps.length)
                celebrateRoutineCompletion(
                  personName(r.member),
                  b.closest('dialog') || document.body,
                  christmasCompletion ? christmasCelebration : null
                );
            } else celebrateTaskCompletion(b);
          }
        }, b);
      })
  );
}
function renderRoutinePanel() {
  const dialog = $('#routine-dialog');
  if (!openedRoutine || !dialog.open) return;
  const matchingRuns = state.data.runs.filter(
    (run) =>
      run.kind === 'routines' &&
      run.day === openedRoutine.day &&
      run.template_id === openedRoutine.id
  );
  const selected = matchingRuns.find((run) => run.id === openedRoutine.runId);
  const group = selected
    ? matchingRuns.filter((run) => JSON.stringify(run.body) === JSON.stringify(selected.body))
    : [];
  const content = group.length
    ? routineDetailCard(group, false)
    : '<p>Deze routine is niet meer beschikbaar in deze selectie.</p>';
  const body = $('#routine-dialog-body');
  if (routinePanelHTML === content) return;
  routinePanelHTML = content;
  const active = dialog.contains(document.activeElement) ? document.activeElement : null;
  const focusedRun = active?.dataset.run,
    focusedStep = active?.dataset.step;
  body.innerHTML = content;
  bindRunControls(body);
  if (focusedRun)
    body.querySelector(`[data-run="${focusedRun}"][data-step="${focusedStep}"]`)?.focus();
}
function openRoutinePanel(button) {
  const dialog = $('#routine-dialog');
  openedRoutine = {
    id: button.dataset.openRoutine,
    day: button.dataset.routineDay,
    runId: button.dataset.routineRun
  };
  routinePanelHTML = '';
  $('#routine-dialog-error').textContent = '';
  $('#routine-dialog-title').textContent =
    `Routine · ${fmt(parseDay(openedRoutine.day), { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}`;
  $('#routine-dialog-close').onclick = () => dialog.close();
  dialog.onclose = () => {
    const previous = openedRoutine;
    openedRoutine = null;
    if (!previous) return;
    const source =
      document.querySelector(`[data-routine-run="${previous.runId}"]`) ||
      document.querySelector(
        `[data-open-routine="${previous.id}"][data-routine-day="${previous.day}"]`
      );
    source?.focus();
  };
  if (state.day !== openedRoutine.day) {
    state.day = openedRoutine.day;
    render();
    refresh(true);
  }
  dialog.showModal();
  renderRoutinePanel();
}
export function bindContent() {
  bindSavingsCard();
  bindGames();
  document.querySelectorAll('[data-open-routine]').forEach((button) => {
    button.onclick = () => openRoutinePanel(button);
  });
  $('#child-profile-switcher').onclick = (event) => {
    const button = event.target.closest('[data-child-mode="enter"]');
    if (!button) return;
    const selectedChild = state.data.members.find(
      (member) => member.id === button.dataset.childProfile && (member.role || 'child') === 'child'
    );
    if (!selectedChild || !canLeaveDraft()) return;
    parentScroll = { page: window.scrollY, pane: $('#dashboard-pane').scrollTop };
    state.childModeReturn = {
      tab: state.tab,
      sub: state.sub,
      member: state.member,
      day: state.day,
      view: state.view
    };
    state.quickDraft = '';
    state.childMode = true;
    state.tab = 'child-dashboard';
    state.member = selectedChild.id;
    state.day = today();
    state.view = 'day';
    resetChildRoutineSelection();
    render();
    $('#dashboard-pane').scrollTop = 0;
    window.scrollTo(0, 0);
    $('#child-dashboard-tab').focus({ preventScroll: true });
    refresh();
  };
  document.querySelectorAll('[data-child-member]').forEach(
    (button) =>
      (button.onclick = () => {
        const selectedMember = state.data.members.find(
          (member) => member.id === button.dataset.childMember
        );
        if (!selectedMember || (selectedMember.role || 'child') !== 'child') return;
        state.member = selectedMember.id;
        render();
      })
  );
  document.querySelectorAll('[data-child-routine-nav]').forEach(
    (button) =>
      (button.onclick = () => {
        if (navigateChildRoutine(Number(button.dataset.childRoutineNav))) render();
      })
  );
  $('#child-mode-close').onclick = () => {
    const childId = state.member;
    state.childMode = false;
    Object.assign(state, state.childModeReturn);
    state.childModeReturn = null;
    render();
    $('#dashboard-pane').scrollTop = parentScroll.pane;
    window.scrollTo(0, parentScroll.page);
    document.querySelector(`[data-child-profile="${CSS.escape(childId)}"]`)?.focus({
      preventScroll: true
    });
    refresh(true);
  };
  document
    .querySelectorAll('[data-tab]')
    .forEach((button) => (button.onclick = () => navigate(button.dataset.tab)));
  document.querySelectorAll('[data-member]').forEach(
    (b) =>
      (b.onclick = () => {
        state.member = b.dataset.member;
        render();
      })
  );
  document
    .querySelectorAll('[data-sub]')
    .forEach((b) => (b.onclick = () => navigate('calendar', b.dataset.sub)));
  document.querySelectorAll('[data-view]').forEach(
    (b) =>
      (b.onclick = () => {
        state.view = b.dataset.view;
        state.calendarViewPreference = state.view;
        try {
          localStorage.setItem('samen-calendar-view', state.view);
        } catch {
          toast('De agendaweergave kan niet op dit scherm worden opgeslagen.');
        }
        refresh(true);
      })
  );
  document.querySelectorAll('[data-date]').forEach(
    (b) =>
      (b.onclick = () => {
        state.day = plusDay(state.day, Number(b.dataset.date));
        refresh(true);
      })
  );
  document.querySelectorAll('[data-day]').forEach(
    (b) =>
      (b.onclick = () => {
        state.day = b.dataset.day;
        refresh(true);
      })
  );
  document
    .querySelectorAll('[data-new]')
    .forEach((b) => (b.onclick = () => actions.editEntity(b.dataset.new)));
  document.querySelectorAll('[data-edit]').forEach(
    (b) =>
      (b.onclick = () => {
        const [k, id] = b.dataset.edit.split(':');
        actions.editEntity(
          k,
          state.data[k].find((x) => x.id === id)
        );
      })
  );
  bindRunControls();
  document.querySelectorAll('[data-grocery]').forEach(
    (b) =>
      (b.onclick = () =>
        operation(async () => {
          const g = state.data.groceries.find((x) => x.id === b.dataset.grocery);
          await mutate('groceries', g, {
            ...g,
            done: !g.done
          });
        }, b))
  );
  document
    .querySelectorAll('#dashboard-content [data-action]')
    .forEach((b) => (b.onclick = () => action(b.dataset.action, b)));
  document
    .querySelectorAll('[data-request-reward]')
    .forEach((b) => (b.onclick = () => requestReward(b.dataset.requestReward, b)));
  const form = $('#quick-add');
  if (form && !form.onsubmit) {
    form.elements.namedItem('name').oninput = () => {
      state.quickDraft = form.elements.namedItem('name').value;
    };
    let submission;
    form.onsubmit = async (e) => {
      e.preventDefault();
      if (!submission || submission.name !== form.elements.namedItem('name').value.trim())
        submission = {
          name: form.elements.namedItem('name').value.trim(),
          id: uuid(),
          request: uuid()
        };
      const b = form.querySelector('button');
      b.disabled = true;
      try {
        await mutate(
          'groceries',
          {
            id: submission.id,
            version: 0
          },
          {
            name: submission.name,
            done: false
          },
          'save',
          submission.request
        );
        form.reset();
        state.quickDraft = '';
        submission = null;
        document.activeElement.blur();
        await refresh(true);
        toast('Toegevoegd aan jullie lijst');
      } catch (err) {
        toast(err.message);
      } finally {
        b.disabled = false;
      }
    };
  }
}
function canLeaveDraft() {
  return (
    !$('#quick-add input')?.value ||
    confirm('Je hebt nog een niet-opgeslagen boodschap. Invoer verlaten?')
  );
}

export function navigate(next, section) {
  if (next === state.tab && (!section || section === state.sub)) return;
  if (!canLeaveDraft()) return;
  state.quickDraft = '';
  state.tab = next;
  if (section) state.sub = section;
  render();
  $('#dashboard-pane').scrollTop = 0;
  if (isAgendaOpen() && !state.childMode) refresh(true);
}
export async function action(name, button) {
  if (name === 'admin') return actions.openAdmin();
  if (name === 'today') {
    state.day = today();
    return refresh(true);
  }
  if (name === 'history') return actions.showHistory();
  if (name.startsWith('templates-')) return actions.showTemplates(name.slice(10));
  if (name === 'clear-groceries') {
    if (!confirm('Alle afgevinkte boodschappen verwijderen?')) return;
    await operation(async () => {
      for (const g of state.data.groceries.filter((x) => x.done))
        await mutate('groceries', g, {}, 'delete');
    }, button);
  }
}
