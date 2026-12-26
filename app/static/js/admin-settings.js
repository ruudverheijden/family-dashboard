import {
  birthdaySettings,
  bindBirthdaySettings,
  updateBirthdayContacts
} from './birthday-settings.js';
import { actions } from './actions.js';
import { api } from './api.js';
import { bindAdminForm, errorInForm, field } from './dialogs.js';
import { $, esc, selected, uuid } from './helpers.js';
import { icon } from './icons.js';
import { homeDashboardUrl } from './home.js';
import { state } from './state.js';
import { bindWeatherSettings, refreshWeather, weatherSettings } from './weather.js';

let homeCheck;
const homeResults = {
  visible: 'Dashboard zichtbaar',
  login: 'Aanmelden nodig',
  unavailable: 'Dashboard niet zichtbaar'
};

export function settingsMarkup(page, cfg) {
  const sections = {
    dashboard: () => `<p class="admin-scope">Geldt voor alle schermen.</p>
      <section class="settings-section">
        <h3>Logo en teksten</h3>
        ${field('Titel', 'brand_title', cfg.brand_title, 'text', 'maxlength="40" required')}
        ${field('Subtitel', 'brand_subtitle', cfg.brand_subtitle, 'text', 'maxlength="80"')}
        <div class="brand-image-controls">
          <div id="brand-image-preview" class="brand-image-preview">${cfg.brand_image ? `<img src="${esc(cfg.brand_image)}" alt="">` : '<span>s</span><span>✳</span>'}</div>
          <div class="brand-image-actions">
            <label for="brand-image-file">Gezinsfoto voor het logo</label>
            <input id="brand-image-file" type="file" accept="image/jpeg,image/png,image/webp">
            <small>JPEG, PNG of WebP. De afbeelding wordt verkleind.</small>
            <button type="button" id="remove-brand-image" class="secondary small" ${cfg.brand_image ? '' : 'hidden'}>Foto verwijderen</button>
          </div>
        </div>
        <input id="brand_image" name="brand_image" type="hidden" value="${esc(cfg.brand_image)}">
      </section>
      <section class="settings-section"><h3>Tijd</h3>${field('Tijdzone', 'timezone', cfg.timezone, 'text', 'required')}</section>
      ${weatherSettings(cfg)}`,
    contacts: () => birthdaySettings(cfg),
    calendar: () => `<section class="settings-section"><h3>CalDAV</h3>
      <p>Alleen-lezen. Kies per account welke agenda’s je wilt tonen. Synchronisatie loopt elke drie minuten.</p>
      <div id="accounts">${cfg.caldav.map(accountMarkup).join('')}</div>
      <button type="button" id="add-account" class="secondary">${icon('plus')}Account toevoegen</button>
    </section>`,
    home: () => `<section class="settings-section">
      ${field('Serveradres', 'ha_url', cfg.ha_url, 'url', 'placeholder="http://homeassistant.local:8123"')}
      ${field('Dashboardpad', 'ha_dashboard', cfg.ha_dashboard || '/lovelace/0', 'text', 'required placeholder="/lovelace/0"')}
      <p>Vul het pad van je dashboard in, bijvoorbeeld <code>/lovelace/0</code>. Dit scherm moet het Home Assistant-adres kunnen bereiken en zo nodig zijn aangemeld.</p>
    </section>`,
    immich: () => `<section class="settings-section"><h3>Verbinding</h3>
      ${field('Serveradres (zonder /api)', 'immich_url', cfg.immich_url, 'url', 'placeholder="http://immich.local:2283"')}
      ${field(cfg.immich_configured ? 'Nieuwe API-sleutel (leeg = behouden)' : 'API-sleutel', 'immich_key', '', 'password', 'autocomplete="new-password"')}
    </section>
    <section class="settings-section"><h3>Albums en diavoorstelling</h3>
      <button type="button" id="discover-albums" class="secondary">Albums ophalen</button>
      <div id="albums" class="discovery">${cfg.albums.map((id) => `<label class="check-label"><input type="checkbox" name="albums" value="${esc(id)}" checked>Geselecteerd album ${esc(id.slice(0, 8))}</label>`).join('') || '<p class="muted">Geen albums geselecteerd.</p>'}</div>
      ${field('Wisseltijd (seconden)', 'slide_seconds', cfg.slide_seconds, 'number', 'min="5" max="300" required')}
    </section>`
  };
  return `${page === 'dashboard' ? '' : `<p id="integration-status" class="admin-scope" role="status">${integrationStatus(page, cfg, true)}</p>`}
    <form id="edit-form" class="admin-sections">${sections[page]()}
      <div class="form-actions"><button type="submit" class="primary">Opslaan</button></div>
    </form>
    ${
      page === 'home'
        ? `<section class="settings-section">
      <h3>Controleren op dit scherm</h3>
      <button type="button" class="secondary" id="home-check-toggle" aria-controls="home-check-preview" aria-expanded="false">Dashboard testen</button>
      <div id="home-check-preview" hidden></div>
    </section>`
        : ''
    }
    ${
      page === 'calendar' || page === 'immich' || page === 'contacts'
        ? `<section class="settings-section"><h3>Synchronisatie</h3>
      <button type="button" id="sync-now" class="secondary">${icon('routine')}Nu synchroniseren</button>
    </section>`
        : ''
    }`;
}

export function integrationStatus(page, cfg, detailed = false) {
  if (page === 'home') {
    const url = homeDashboardUrl(cfg);
    if (!url) return 'Niet ingesteld';
    const result = homeCheck?.url === url ? homeResults[homeCheck.result] : null;
    return result
      ? `Op dit scherm gecontroleerd · ${result}`
      : 'Nog niet gecontroleerd op dit scherm';
  }
  if (page === 'immich') {
    if (!cfg.immich_url || !cfg.immich_configured) return 'Niet ingesteld';
    const status = state.data.status.immich;
    return esc(
      status
        ? detailed
          ? status.message
          : status.ok
            ? 'Bijgewerkt'
            : 'Controleer verbinding'
        : 'Nog niet bijgewerkt'
    );
  }
  const accounts = page === 'contacts' ? cfg.contact_accounts : cfg.caldav;
  if (!accounts.length) return 'Geen accounts';
  const prefix = page === 'contacts' ? 'contacts' : 'caldav';
  const statuses = accounts.map(({ id }) => state.data.status[`${prefix}:${id}`]);
  if (detailed)
    return statuses
      .map(
        (status, i) =>
          `${esc(accounts[i].name || `Account ${i + 1}`)} · ${esc(status?.message || 'Nog niet bijgewerkt')}`
      )
      .join('<br>');
  if (statuses.every((status) => status?.ok)) return 'Bijgewerkt';
  return statuses.some((status) => status && !status.ok && status.message !== 'Nog niet bijgewerkt')
    ? 'Controleer verbinding'
    : 'Nog niet bijgewerkt';
}

export function bindSettings(page, cfg) {
  const form = $('#edit-form');
  let version = cfg.version;
  let read;
  if (page === 'dashboard') {
    const brandImage = bindBrandImage(form);
    const weatherLocation = bindWeatherSettings(cfg.weather_location);
    read = async (data) => ({
      brand_title: data.get('brand_title'),
      brand_subtitle: data.get('brand_subtitle'),
      brand_image: await brandImage(),
      timezone: data.get('timezone'),
      weather_enabled: data.has('weather_enabled'),
      weather_location: weatherLocation()
    });
  } else if (page === 'contacts') {
    read = bindBirthdaySettings(cfg);
  } else if (page === 'calendar') {
    $('#add-account').onclick = () => {
      const accounts = $('#accounts');
      accounts.insertAdjacentHTML(
        'beforeend',
        accountMarkup(
          {
            id: uuid(),
            url: '',
            username: '',
            calendars: []
          },
          accounts.children.length
        )
      );
      state.dialogDirty = true;
      bindAccounts();
      accounts.lastElementChild.querySelector('input').focus();
    };
    bindAccounts();
    read = () => ({ caldav: [...form.querySelectorAll('.account')].map(readAccount) });
  } else if (page === 'home') {
    read = (data) => ({ ha_url: data.get('ha_url'), ha_dashboard: data.get('ha_dashboard') });
  } else {
    $('#discover-albums').onclick = openAlbumPicker;
    read = (data) => ({
      immich_url: data.get('immich_url'),
      immich_key: data.get('immich_key'),
      slide_seconds: Number(data.get('slide_seconds')),
      albums: data.getAll('albums')
    });
  }
  const syncButton = $('#sync-now');
  const status = $('#integration-status');
  const resetHomeCheck = page === 'home' ? bindHomeCheck(cfg, status) : null;
  const synchronize = async () => {
    syncButton.disabled = true;
    status.textContent = 'Synchroniseren…';
    try {
      await api(`/api/admin/sync?service=${page}`, { method: 'POST' });
      await actions.refresh(true);
      if (page === 'contacts') {
        updateBirthdayContacts(cfg, await api('/api/admin/settings'), form);
      }
    } finally {
      status.innerHTML = integrationStatus(page, cfg, true);
      syncButton.disabled = false;
    }
  };
  if (syncButton)
    syncButton.onclick = async () => {
      if ($('[data-dialog-saving]')) return;
      if (state.dialogDirty) {
        errorInForm(new Error('Sla de wijzigingen eerst op.'));
        return;
      }
      $('#form-error').classList.add('hidden');
      try {
        await synchronize();
      } catch (error) {
        if ($('#dialog').open && form.isConnected) errorInForm(error);
      }
    };
  bindAdminForm(async (data) => {
    const changes = await read(data);
    await api('/api/admin/settings', {
      method: 'POST',
      body: JSON.stringify({ ...changes, version })
    });
    version++;
    if (page === 'calendar') {
      cfg.caldav = changes.caldav.map(({ id }) => ({ id }));
      form.querySelectorAll('[name="caldav-pass"]').forEach((input) => {
        input.value = '';
      });
    } else if (page === 'contacts') {
      cfg.contact_accounts = changes.contact_accounts.map(({ id, name }) => ({ id, name }));
      cfg.birthday_excluded = changes.birthday_excluded;
      form.querySelectorAll('input[type="password"]').forEach((input) => {
        input.value = '';
      });
    } else if (page === 'immich') {
      cfg.immich_configured = Boolean(
        changes.immich_key || (changes.immich_url && cfg.immich_configured)
      );
      cfg.immich_url = changes.immich_url;
      form.immich_key.value = '';
    } else if (page === 'home') {
      const previousUrl = homeDashboardUrl(cfg);
      cfg.ha_url = changes.ha_url;
      cfg.ha_dashboard = changes.ha_dashboard;
      if (previousUrl !== homeDashboardUrl(cfg)) homeCheck = undefined;
      resetHomeCheck();
    }
    if (page === 'dashboard') refreshWeather(true);
    await actions.refresh(true);
    if (state.data) actions.render();
    if (syncButton && !syncButton.disabled)
      synchronize().catch((error) => {
        if ($('#dialog').open && form.isConnected) errorInForm(error);
      });
  });
}

function bindHomeCheck(cfg, status) {
  const toggle = $('#home-check-toggle');
  const panel = $('#home-check-preview');
  const reset = () => {
    panel.replaceChildren();
    panel.hidden = true;
    toggle.setAttribute('aria-expanded', 'false');
    toggle.textContent = 'Dashboard testen';
    toggle.disabled = !homeDashboardUrl(cfg);
    status.textContent = integrationStatus('home', cfg);
  };
  toggle.onclick = () => {
    if (!panel.hidden) {
      reset();
      return;
    }
    if ($('[data-dialog-saving]')) return;
    if (state.dialogDirty) {
      errorInForm(new Error('Sla het adres en dashboardpad eerst op.'));
      return;
    }
    const url = homeDashboardUrl(cfg);
    $('#form-error').classList.add('hidden');
    panel.innerHTML = `
      <p>Zie je het dashboard, dan werkt het op dit scherm. Zie je het inlogscherm, meld je dan daar aan. Bij een leeg scherm kun je het dashboard in een nieuw tabblad openen om de verbinding en aanmelding daar te controleren.</p>
      <a href="${esc(url)}" target="_blank" rel="noopener noreferrer">Openen in een nieuw tabblad</a>
      <iframe id="home-check-frame" title="Home Assistant-voorvertoning" src="${esc(url)}" referrerpolicy="no-referrer"></iframe>
      <label>Wat zie je?<select id="home-check-result">
        <option value="">Kies wat je ziet</option>
        ${Object.entries(homeResults)
          .map(
            ([value, label]) =>
              `<option value="${value}" ${homeCheck?.url === url && homeCheck.result === value ? 'selected' : ''}>${label}</option>`
          )
          .join('')}
      </select></label>`;
    panel.querySelector('select').onchange = (event) => {
      const result = event.target.value;
      homeCheck = result ? { url, result } : undefined;
      status.textContent = integrationStatus('home', cfg);
    };
    panel.hidden = false;
    toggle.setAttribute('aria-expanded', 'true');
    toggle.textContent = 'Voorvertoning sluiten';
  };
  reset();
  return reset;
}

function bindBrandImage(form) {
  let brandImageTask = Promise.resolve();
  let brandImageError = null;
  let brandImageSelection = 0;
  const updateBrandImagePreview = (value) => {
    const preview = $('#brand-image-preview');
    preview.innerHTML = value
      ? `<img src="${esc(value)}" alt="">`
      : '<span>s</span><span>✳</span>';
  };
  $('#brand-image-file').onchange = (event) => {
    const file = event.target.files[0];
    if (!file) return;
    const selection = ++brandImageSelection;
    brandImageError = null;
    brandImageTask = (async () => {
      if (
        !['image/jpeg', 'image/png', 'image/webp'].includes(file.type) ||
        file.size > 12 * 1024 * 1024
      )
        throw new Error('Kies een JPEG-, PNG- of WebP-foto van maximaal 12 MB.');
      const bitmap = await createImageBitmap(file);
      try {
        const scale = Math.min(1, 512 / Math.max(bitmap.width, bitmap.height)),
          canvas = document.createElement('canvas');
        canvas.width = Math.max(1, Math.round(bitmap.width * scale));
        canvas.height = Math.max(1, Math.round(bitmap.height * scale));
        const context = canvas.getContext('2d');
        context.fillStyle = '#fff';
        context.fillRect(0, 0, canvas.width, canvas.height);
        context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
        const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.82));
        if (!blob || blob.size > 400_000)
          throw new Error('Deze foto kan niet klein genoeg worden gemaakt. Kies een andere foto.');
        const image = await new Promise((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve(reader.result);
          reader.onerror = () => reject(new Error('De foto kon niet worden gelezen.'));
          reader.readAsDataURL(blob);
        });
        if (!form.isConnected || selection !== brandImageSelection) return;
        $('#brand_image').value = image;
        updateBrandImagePreview(image);
        $('#remove-brand-image').hidden = false;
        state.dialogDirty = true;
      } finally {
        bitmap.close();
      }
    })().catch((error) => {
      if (!form.isConnected || selection !== brandImageSelection) return;
      brandImageError = error;
      errorInForm(error);
    });
  };
  $('#remove-brand-image').onclick = () => {
    brandImageSelection++;
    brandImageTask = Promise.resolve();
    $('#brand_image').value = '';
    $('#brand-image-file').value = '';
    updateBrandImagePreview('');
    $('#remove-brand-image').hidden = true;
    brandImageError = null;
    state.dialogDirty = true;
  };
  return async () => {
    await brandImageTask;
    if (brandImageError) throw brandImageError;
    return form.brand_image.value;
  };
}

function accountMarkup(a, index) {
  return `<div class="account" data-account="${esc(a.id)}"><div class="account-head"><h3>CalDAV-account ${index + 1}</h3><button type="button" class="danger remove-account" aria-label="Account verwijderen">${icon('close')}</button></div>${field('Serveradres', 'caldav-url', a.url, 'url', 'required placeholder="https://calendar.example.org/dav/"')}${field('Gebruikersnaam', 'caldav-user', a.username, 'text', 'required autocomplete="off"')}${field(a.configured ? 'Nieuw wachtwoord (leeg = behouden)' : 'Wachtwoord', 'caldav-pass', '', 'password', 'autocomplete="new-password"')}<button type="button" class="secondary discover-cal">Agenda’s ophalen</button><div class="discovery">${calendarChoices(a.calendars || [], a.calendars || [])}</div></div>`;
}
function calendarChoices(available, chosen) {
  return available
    .map((c) => {
      const existing = chosen.find((x) => x.url === c.url);
      return `<div class="calendar-choice" data-url="${esc(c.url)}" data-name="${esc(c.name)}"><label class="check-label"><input type="checkbox" ${existing ? 'checked' : ''}>${esc(c.name)}</label><label>Gezinslid<select><option value="">Hele gezin</option>${state.data.members.map((m) => `<option value="${m.id}"${selected(existing?.member, m.id)}>${esc(m.name)}</option>`).join('')}</select></label></div>`;
    })
    .join('');
}
async function openAlbumPicker() {
  const button = $('#discover-albums'),
    form = $('#edit-form'),
    dialog = $('#album-dialog'),
    content = $('#album-dialog-content');
  const chosen = new Set(
    [...document.querySelectorAll('#albums [name=albums]:checked')].map((input) => input.value)
  );
  button.disabled = true;
  content.innerHTML = `<div class="modal-head"><h2 id="album-picker-title">Immich-albums kiezen</h2><button type="button" id="close-album-dialog" aria-label="Sluiten">${icon('close')}</button></div><p class="album-picker-intro">Selecteer de albums die je in het dashboard wilt tonen.</p><div id="album-picker-list" class="album-picker-list"><p class="muted">Albums ophalen…</p></div><div class="form-actions"><button type="button" id="cancel-album-selection" class="secondary">Annuleren</button><button type="button" id="apply-album-selection" class="primary" disabled>Selectie toepassen</button></div><div id="album-picker-error" class="form-error hidden" role="alert"></div>`;
  dialog.showModal();
  const close = () => dialog.close();
  $('#close-album-dialog').onclick = close;
  $('#cancel-album-selection').onclick = close;
  try {
    const albums = await api('/api/admin/discover/immich', {
      method: 'POST',
      body: JSON.stringify({
        url: form.immich_url.value,
        key: form.immich_key.value
      })
    });
    if (!Array.isArray(albums))
      throw new Error('De albumlijst heeft een ongeldig antwoord opgeleverd.');
    $('#album-picker-list').innerHTML =
      albums
        .map(
          (album) =>
            `<label class="check-label"><input type="checkbox" value="${esc(album.id)}" ${chosen.has(album.id) ? 'checked' : ''}>${esc(album.name)}</label>`
        )
        .join('') || '<p class="muted">Geen toegankelijke albums gevonden.</p>';
    const applyButton = $('#apply-album-selection');
    applyButton.disabled = false;
    applyButton.onclick = () => {
      const selected = [...document.querySelectorAll('#album-picker-list input:checked')].map(
        (input) => ({
          id: input.value,
          name: input.parentElement.textContent.trim()
        })
      );
      $('#albums').innerHTML =
        selected
          .map(
            (album) =>
              `<label class="check-label"><input type="checkbox" name="albums" value="${esc(album.id)}" checked>${esc(album.name)}</label>`
          )
          .join('') || '<p class="muted">Geen albums geselecteerd.</p>';
      $('#albums').dispatchEvent(
        new Event('input', {
          bubbles: true
        })
      );
      close();
    };
  } catch (error) {
    $('#album-picker-error').textContent = error.message;
    $('#album-picker-error').classList.remove('hidden');
  } finally {
    button.disabled = false;
  }
}
function readAccount(el) {
  return {
    id: el.dataset.account,
    url: el.querySelector('[name=caldav-url]').value,
    username: el.querySelector('[name=caldav-user]').value,
    password: el.querySelector('[name=caldav-pass]').value,
    calendars: [...el.querySelectorAll('.calendar-choice')]
      .filter((c) => c.querySelector('input').checked)
      .map((c) => ({
        url: c.dataset.url,
        name: c.dataset.name,
        member: c.querySelector('select').value
      }))
  };
}
function bindAccounts() {
  document.querySelectorAll('.account').forEach((el) => {
    el.querySelector('.remove-account').onclick = () => {
      if (confirm('Dit account uit de configuratie verwijderen? Sla daarna de instellingen op.')) {
        el.dispatchEvent(
          new Event('input', {
            bubbles: true
          })
        );
        el.remove();
        state.dialogDirty = true;
      }
    };
    el.querySelector('.discover-cal').onclick = async () => {
      const b = el.querySelector('.discover-cal');
      b.disabled = true;
      try {
        const a = readAccount(el),
          available = await api('/api/admin/discover/caldav', {
            method: 'POST',
            body: JSON.stringify(a)
          });
        el.querySelector('.discovery').innerHTML =
          calendarChoices(available, a.calendars) || '<p>Geen agenda’s gevonden.</p>';
      } catch (e) {
        errorInForm(e);
      } finally {
        b.disabled = false;
      }
    };
  });
}
