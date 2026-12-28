import { backupSettings, bindBackups } from './backups.js';
import { defaultSplit } from './split.js';
import { state } from './state.js';
import { api } from './api.js';
import {
  bindAdminForm,
  confirmDiscard,
  errorInForm,
  field,
  finishCloseDialog,
  modal,
  toast
} from './dialogs.js';
import { icon } from './icons.js';
import { $, avatar, esc, person, uuid } from './helpers.js';
import { applyTheme } from './shell.js';
import { actions } from './actions.js';
import { bindSavingsAdmin } from './savings.js';
import { bindRewardAdmin, rewardAdminMarkup } from './rewards.js';
import { bindSettings, settingsMarkup, integrationStatus } from './admin-settings.js';
import { adminPage, adminPageAt, adminUrl } from './admin-paths.js';

const sections = [
  ['family', 'Gezin', 'people'],
  ['rewards', 'Punten en beloningen', 'gift'],
  ['dashboard', 'Dashboard', 'home'],
  ['integrations', 'Koppelingen', 'routine'],
  ['device', 'Dit scherm', 'settings'],
  ['backups', 'Back-up en herstel', 'history']
];
const integrations = [
  ['calendar', 'Agenda', 'calendar', 'CalDAV-accounts en getoonde agenda’s'],
  ['contacts', 'Contacten', 'people', 'Adresboeken en verjaardagen'],
  ['home', 'Home Assistant', 'home', 'Dashboardadres en -pad'],
  ['immich', 'Immich', 'image', 'Albums en wisseltijd']
];
let opening = 0;
let adminActive = false;
let returningToAdmin = false;

function showAdminPath(page) {
  const usesRoutes = Boolean($('meta[name="admin-routes"][content="enabled"]'));
  const path = adminUrl(page, location, usesRoutes);
  const currentPath = location.pathname + location.search + location.hash;
  if (currentPath === path) return;
  if (adminPageAt(location)) {
    history.replaceState(history.state, '', path);
  } else {
    history.pushState({ samenDashboard: currentPath }, '', path);
  }
}

function dashboardPath() {
  return (
    history.state?.samenDashboard ||
    (adminPage(location.pathname) ? '/' : location.pathname + location.search)
  );
}

function closeAdmin() {
  opening++;
  adminActive = false;
  finishCloseDialog();
  if (adminPageAt(location)) history.replaceState(null, '', dashboardPath());
}

export function initAdminNavigation() {
  window.addEventListener('popstate', () => {
    const page = adminPageAt(location);
    if (returningToAdmin) {
      returningToAdmin = false;
      if (page && state.dialogDirty && !$('[data-dialog-saving]')) {
        confirmDiscard(() => {
          state.dialogDirty = false;
          history.back();
        });
      }
      return;
    }
    if (page) {
      openAdmin(page);
    } else if (adminActive) {
      if ($('#dialog').open && (state.dialogDirty || $('[data-dialog-saving]'))) {
        // The admin URL occupies one entry. Restore it before asking about the draft.
        returningToAdmin = true;
        history.forward();
      } else {
        closeAdmin();
      }
    }
  });
  const page = adminPageAt(location);
  return page ? openAdmin(page) : actions.refresh();
}

export async function openAdmin(page = 'family', message = '') {
  if (state.childMode) {
    if (adminPageAt(location)) {
      history.replaceState(null, '', dashboardPath());
    }
    return;
  }
  adminActive = true;
  showAdminPath(page);
  const request = ++opening;
  const dialog = $('#dialog');
  const previous = dialog.open ? $('#dialog-content').firstElementChild : null;
  const stillOpening = () =>
    request === opening && (!previous || (dialog.open && previous.isConnected));
  try {
    const [, cfg] = await Promise.all([actions.refresh(true), api('/api/admin/settings')]);
    if (stillOpening() && state.data) {
      if (page.startsWith('game-') && !state.data.games.some(({ id }) => page === `game-${id}`)) {
        page = 'family';
        showAdminPath(page);
      }
      renderAdmin(page, cfg, message);
    }
  } catch (error) {
    if (!stillOpening()) return;
    if (error.status !== 401) {
      if (dialog.open) errorInForm(error);
      else toast(error.message);
      return;
    }
    modal(
      'Beheer openen',
      `<form id="edit-form">${field('Beheerwachtwoord', 'password', '', 'password', 'required autocomplete="current-password"')}<div class="form-actions"><button class="primary" type="submit">${icon('lock')}Ontgrendelen</button></div></form>`,
      { onClose: closeAdmin, onCloseLabel: 'Terug naar dashboard' }
    );
    $('#edit-form').onsubmit = async (event) => {
      event.preventDefault();
      const form = event.target;
      const button = form.querySelector('button');
      button.disabled = true;
      form.setAttribute('data-dialog-saving', '');
      try {
        await api('/api/login', {
          method: 'POST',
          body: JSON.stringify({ password: form.password.value })
        });
        if (dialog.open && form.isConnected) await openAdmin(page);
      } catch (error) {
        if (dialog.open && form.isConnected) errorInForm(error);
      } finally {
        form.removeAttribute('data-dialog-saving');
        button.disabled = false;
      }
    };
  }
}

export function renderAdminVersion() {
  const footer = $('#admin-version');
  const version = $('meta[name="app-version"]')?.content.trim();
  if (version && !version.startsWith('<!--')) {
    footer.textContent = `Samen · versie ${version}`;
    return;
  }
  // The static preview serves the HTML before the server replaces the metadata.
  return api('/api/health', { cache: 'no-store' })
    .then(({ version: runningVersion }) => {
      if (footer.isConnected && typeof runningVersion === 'string' && runningVersion.trim()) {
        footer.textContent = `Samen · versie ${runningVersion}`;
      }
    })
    .catch(() => {
      // Keep the footer readable when the health endpoint is temporarily unavailable.
    });
}

function renderAdmin(page, cfg, message) {
  const integration = integrations.find(([key]) => key === page);
  const game = state.data.games.find(({ id }) => page === `game-${id}`);
  const section = integration ? 'integrations' : game || page === 'savings' ? 'rewards' : page;
  const heading =
    integration?.[1] ||
    game?.title ||
    (page === 'savings' ? 'Gezamenlijk spaardoel' : sections.find(([id]) => id === section)[1]);
  const pending = state.data.reward_requests.filter(({ status }) => status === 'pending').length;
  const navigation = sections
    .map(
      ([id, label, glyph]) =>
        `<button type="button" class="admin-nav-item" data-admin-page="${id}" ${id === section ? 'aria-current="page"' : ''}>${icon(glyph)}<span>${label}</span>${id === 'rewards' && pending ? `<span class="admin-count" aria-label="${pending} openstaande aanvragen">${pending}</span>` : ''}</button>`
    )
    .join('');
  const back = integration
    ? ['integrations', 'Koppelingen']
    : section !== page
      ? ['rewards', 'Punten en beloningen']
      : null;
  modal(
    'Beheer',
    `<div class="admin-layout">
      <aside class="admin-sidebar">
        <nav aria-label="Beheeronderdelen">${navigation}</nav>
        <p class="small muted" id="admin-version">Samen</p>
      </aside>
      <section class="admin-page" aria-labelledby="admin-page-title">
        <div class="admin-page-inner">
          ${back ? `<button type="button" class="admin-back" data-admin-page="${back[0]}">${icon('left')}${back[1]}</button>` : ''}
          <h2 tabindex="-1" id="admin-page-title">${esc(heading)}</h2>
          <p id="admin-feedback" class="admin-feedback" role="status">${esc(message)}</p>
          <div class="admin-sections">${pageMarkup(page, cfg, game)}</div>
          <div id="form-error" class="form-error hidden" role="alert"></div>
        </div>
      </section>
    </div>`,
    { fullPage: true, onClose: closeAdmin }
  );
  renderAdminVersion();
  $('#admin-page-title').focus({ preventScroll: true });
  const shell = $('.admin-shell');
  shell.querySelectorAll('[data-admin-page]').forEach((button) => {
    button.onclick = () => {
      const target = button.dataset.adminPage;
      if (target !== page) leavePage(() => openAdmin(target));
    };
  });
  $('#logout').onclick = () =>
    leavePage(async () => {
      const button = $('#logout');
      button.disabled = true;
      shell.setAttribute('data-dialog-saving', '');
      try {
        await api('/api/logout', { method: 'POST' });
        if ($('#dialog').open && shell.isConnected) closeAdmin();
        toast('Beheer vergrendeld');
      } catch (error) {
        if ($('#dialog').open && shell.isConnected) errorInForm(error);
      } finally {
        shell.removeAttribute('data-dialog-saving');
        button.disabled = false;
      }
    });
  if (page === 'family') bindFamily();
  else if (page === 'rewards') bindRewardAdmin();
  else if (page === 'savings') bindSavingsAdmin();
  else if (page === 'device') bindDevice();
  else if (page === 'backups') bindBackups();
  else if (game) bindGamePrice(game);
  else if (page !== 'integrations') bindSettings(page, cfg);
}

function leavePage(action) {
  if ($('[data-dialog-saving]')) return;
  if (state.dialogDirty) return confirmDiscard(action, 'Niet-opgeslagen wijzigingen verlaten?');
  action();
}

function pageMarkup(page, cfg, game) {
  if (page === 'family') return familyMarkup();
  if (page === 'rewards')
    return `${rewardAdminMarkup()}
    <section class="settings-section"><h3>Samen sparen</h3><button type="button" class="secondary" id="savings-admin" data-admin-page="savings">Spaardoel beheren</button></section>
    <section class="settings-section"><h3>Spelprijzen</h3><div class="admin-links">${state.data.games
      .map(
        (item) =>
          `<button type="button" data-admin-page="game-${esc(item.id)}"><span>${esc(item.title)}</span><small>${item.price} punten per sessie</small>${icon('right')}</button>`
      )
      .join('')}</div></section>`;
  if (page === 'savings')
    return '<div id="admin-savings-content" class="admin-sections"><p role="status">Spaardoel laden…</p></div>';
  if (page === 'device') return deviceMarkup();
  if (page === 'backups') return backupSettings();
  if (game)
    return `<form id="edit-form" data-game-price="${esc(game.id)}" class="settings-section">
    ${field('Punten per sessie', 'price', game.price, 'number', 'min="1" max="100000" step="1" required')}
    <div class="form-actions"><button class="primary" type="submit">Opslaan</button></div>
  </form>`;
  if (page === 'integrations')
    return `<div class="admin-links">${integrations
      .map(
        ([id, name, glyph, hint]) =>
          `<button type="button" data-admin-page="${id}">${icon(glyph)}<span><strong>${name}</strong><small>${hint}</small></span><small>${integrationStatus(id, cfg)}</small>${icon('right')}</button>`
      )
      .join('')}</div>`;
  return settingsMarkup(page, cfg);
}

function familyMarkup() {
  const members = state.data.members
    .map((member) => {
      const balance = state.data.balances[member.id] || { balance: 0, reserved: 0, available: 0 };
      return `<div class="admin-family-row">
      <button type="button" class="person" data-admin-member="${member.id}">${avatar(member)}<span>${esc(member.name)}</span>${icon('edit')}</button>
      <div class="admin-family-balance"><span>${balance.balance} totaal · ${balance.reserved} gereserveerd · ${balance.available} beschikbaar</span><button type="button" class="secondary small" data-adjust-points="${member.id}" aria-label="Saldo aanpassen voor ${esc(member.name)}">Saldo aanpassen</button></div>
    </div>`;
    })
    .join('');
  return `<section class="settings-section"><h3>Gezinsleden</h3>
    <div class="admin-family-list">${members}</div>
    ${members ? '' : '<p class="muted">Er zijn nog geen gezinsleden.</p>'}
    <button id="new-member" type="button" class="secondary">${icon('plus')}Gezinslid toevoegen</button>
  </section>`;
}

function bindFamily() {
  $('#new-member').onclick = () => actions.editEntity('members');
  document.querySelectorAll('[data-admin-member]').forEach((button) => {
    button.onclick = () => actions.editEntity('members', person(button.dataset.adminMember));
  });
  document.querySelectorAll('[data-adjust-points]').forEach((button) => {
    button.onclick = () => adjustMemberPoints(button.dataset.adjustPoints);
  });
}

function deviceMarkup() {
  return `<p class="admin-scope">Geldt alleen voor deze browser.</p>
    <form id="edit-form" class="settings-section">
      <h3>Weergave</h3>
      <label class="check-label"><input type="checkbox" name="dark" ${state.darkMode ? 'checked' : ''}>Donkere modus</label>
      <label>Kerstmodus<select name="christmas">${[
        ['off', 'Uit'],
        ['auto', 'Automatisch · 6 december t/m 6 januari'],
        ['on', 'Aan']
      ]
        .map(
          ([value, label]) =>
            `<option value="${value}" ${(state.screen.christmas || 'auto') === value ? 'selected' : ''}>${label}</option>`
        )
        .join('')}</select></label>
      <h3>Schermverdeling</h3>
      ${field('Bovenpaneel in liggende stand (%)', 'splitLandscape', state.screen.splitLandscape ?? defaultSplit, 'number', 'min="25" max="70" required')}
      ${field('Bovenpaneel in staande stand (%)', 'splitPortrait', state.screen.splitPortrait ?? defaultSplit, 'number', 'min="25" max="70" required')}
      <label class="check-label"><input type="checkbox" name="splitLocked" ${state.screen.splitLocked ? 'checked' : ''}>Schermverdeling vergrendelen</label>
      <button type="button" class="secondary" id="reset-split">Standaardverdeling herstellen</button>
      <h3>Foto’s</h3>
      ${field('Na inactiviteit naar Immich (minuten, 0 = uit)', 'idle', state.screen.idle || 0, 'number', 'min="0" max="180" required')}
      <label class="check-label"><input type="checkbox" name="shuffle" ${state.screen.shuffle ? 'checked' : ''}>Willekeurige fotovolgorde</label>
      <label class="check-label"><input type="checkbox" name="crop" ${state.screen.crop ? 'checked' : ''}>Foto’s beeldvullend uitsnijden</label>
      <h3>Fotowand in vergrootstand</h3>
      <label>Aantal foto’s<select name="wallCount">${[
        ['0', 'Automatisch (3–4)'],
        ['2', '2'],
        ['3', '3'],
        ['4', '4']
      ]
        .map(
          ([value, label]) =>
            `<option value="${value}" ${String(state.screen.wallCount || 0) === value ? 'selected' : ''}>${label}</option>`
        )
        .join('')}</select></label>
      ${field('Wisseltijd fotowand (seconden)', 'wallSeconds', state.screen.wallSeconds ?? 10, 'number', 'min="5" max="300" required')}
      <label class="check-label"><input type="checkbox" name="wallDynamic" ${state.screen.wallDynamic !== false ? 'checked' : ''}>Indeling aanpassen aan de foto’s</label>
      <label class="check-label"><input type="checkbox" name="wallAnimations" ${state.screen.wallAnimations !== false ? 'checked' : ''}>Vloeiende animaties</label>
      <p>Bij inactiviteit kan het bovenpaneel naar Immich wisselen. De timer volgt de bediening in het bovenpaneel.</p>
      <div class="form-actions"><button class="primary" type="submit">Opslaan</button></div>
    </form>`;
}

function bindDevice() {
  $('#reset-split').onclick = () => {
    for (const name of ['splitLandscape', 'splitPortrait']) {
      const input = $(`[name="${name}"]`);
      input.value = defaultSplit;
      input.dispatchEvent(new Event('input', { bubbles: true }));
    }
  };
  bindAdminForm((form) => {
    const next = {
      ...state.screen,
      splitPortrait: Number(form.get('splitPortrait')),
      splitLandscape: Number(form.get('splitLandscape')),
      splitLocked: form.has('splitLocked'),
      idle: Number(form.get('idle')),
      shuffle: form.has('shuffle'),
      crop: form.has('crop'),
      wallCount: Number(form.get('wallCount')),
      wallSeconds: Number(form.get('wallSeconds')),
      wallDynamic: form.has('wallDynamic'),
      wallAnimations: form.has('wallAnimations'),
      christmas: form.get('christmas'),
      dark: form.has('dark')
    };
    localStorage.setItem('samen-screen', JSON.stringify(next));
    state.screen = next;
    state.darkMode = next.dark;
    applyTheme();
    actions.render();
  });
}

function bindGamePrice(game) {
  let version = game.version;
  bindAdminForm(async (form) => {
    await api(`/api/admin/games/${game.id}`, {
      method: 'POST',
      body: JSON.stringify({ price: Number(form.get('price')), version })
    });
    version++;
    await actions.refresh(true);
  });
}
function adjustMemberPoints(memberId) {
  const member = person(memberId);
  if (!member) return;
  let balance = state.data.balances[memberId] || {
    balance: 0,
    reserved: 0,
    available: 0
  };
  modal(
    `Puntensaldo aanpassen · ${esc(member.name)}`,
    `<p class="notice">Boek een correctie bij of af. Je kunt optioneel een reden toevoegen aan de transactiehistorie. Gereserveerde punten voor openstaande beloningen blijven beschermd.</p><form id="points-adjustment-form"><div class="point-adjustment-balance"><span>Huidig totaal <strong>${balance.balance}</strong></span><span>Gereserveerd <strong>${balance.reserved}</strong></span><span>Beschikbaar <strong>${balance.available}</strong></span></div><div class="form-grid">${field('Correctie in punten (+ of −)', 'amount', '', 'number', 'min="-100000" max="100000" step="1" required')}<label class="full">Reden (optioneel)<textarea name="reason" maxlength="200"></textarea></label></div><p id="points-adjustment-preview" class="notice" role="status"></p><div class="form-actions"><button type="submit" class="primary">Correctie opslaan</button></div></form>`,
    { onClose: () => openAdmin('family') }
  );
  const form = $('#points-adjustment-form'),
    amountInput = form.elements.amount,
    preview = $('#points-adjustment-preview'),
    submit = form.querySelector('[type="submit"]');
  let retryPayload = '',
    retryId = '';
  const updatePreview = () => {
    const amount = Number(amountInput.value);
    if (!amountInput.value || !Number.isInteger(amount) || amount === 0) {
      preview.textContent = 'Vul een positief of negatief geheel aantal punten in.';
      submit.disabled = true;
      return;
    }
    const nextBalance = balance.balance + amount,
      nextAvailable = balance.available + amount;
    if (nextAvailable < 0) {
      preview.textContent =
        'Deze verlaging is te groot: er blijven dan te weinig punten over voor openstaande aanvragen.';
      submit.disabled = true;
      return;
    }
    preview.textContent = `Na correctie: ${nextBalance} totaal · ${balance.reserved} gereserveerd · ${nextAvailable} beschikbaar.`;
    submit.disabled = false;
  };
  form.addEventListener('input', updatePreview);
  updatePreview();
  form.onsubmit = async (event) => {
    event.preventDefault();
    const payload = {
      member_id: memberId,
      amount: Number(amountInput.value),
      reason: form.elements.reason.value.trim()
    };
    const key = JSON.stringify(payload);
    if (key !== retryPayload) {
      retryPayload = key;
      retryId = uuid();
    }
    const requestBody = JSON.stringify({
      request_id: retryId,
      ...payload
    });
    form.querySelectorAll('input,textarea,button').forEach((element) => {
      element.disabled = true;
    });
    form.setAttribute('data-dialog-saving', '');
    $('#form-error').classList.add('hidden');
    try {
      await api('/api/admin/points/adjustments', {
        method: 'POST',
        body: requestBody
      });
      state.dialogDirty = false;
      await actions.refresh(true);
      await openAdmin('family');
      toast('Puntensaldo aangepast en geregistreerd.');
    } catch (error) {
      errorInForm(error);
      if (error.status === 409) {
        try {
          await actions.refresh(true);
          balance = state.data.balances[memberId] || balance;
        } catch (refreshError) {
          errorInForm(refreshError);
        }
      }
    } finally {
      form.removeAttribute('data-dialog-saving');
      if (form.isConnected) {
        form.querySelectorAll('input,textarea,button').forEach((element) => {
          element.disabled = false;
        });
        updatePreview();
      }
    }
  };
}
