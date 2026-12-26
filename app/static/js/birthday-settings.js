import { field } from './dialogs.js';
import { $, esc, uuid } from './helpers.js';
import { state } from './state.js';

const check = (label, name, checked) =>
  `<label class="check-label"><input type="checkbox" name="${name}" ${checked ? 'checked' : ''}>${label}</label>`;

function accountMarkup(account) {
  const google = account.provider === 'google';
  return `<div class="account contact-account" data-account="${esc(account.id)}" data-provider="${esc(account.provider)}">
  <div class="account-head"><h3>${google ? 'Google Contacts' : 'CardDAV (Infomaniak)'}</h3>
  <button type="button" class="danger remove-contact-account" aria-label="Contactaccount verwijderen">×</button></div>
  ${field('Naam van de koppeling', 'name', account.name, 'text', 'maxlength="80"')}
  ${
    google
      ? `${field('OAuth-client-ID', 'client_id', account.client_id, 'text', 'required autocomplete="off"')}
      ${field(account.configured ? 'Nieuw OAuth-clientgeheim (leeg = behouden)' : 'OAuth-clientgeheim', 'client_secret', '', 'password', 'autocomplete="new-password"')}
      ${field(account.configured ? 'Nieuw refresh token (leeg = behouden)' : 'Refresh token', 'refresh_token', '', 'password', 'autocomplete="new-password"')}
      <p class="muted small">Maak een eigen OAuth-client in Google Cloud met People API en de alleen-lezen contactenscope. Gebruik de <a href="https://developers.google.com/oauthplayground/" target="_blank" rel="noopener noreferrer">OAuth 2.0 Playground</a> met je eigen clientgegevens om een refresh token te verkrijgen. Zie de installatiehandleiding.</p>`
      : `${field('CardDAV-serveradres', 'url', account.url, 'url', 'required placeholder="https://sync.infomaniak.com"')}
      ${field('Gebruikersnaam', 'username', account.username, 'text', 'required autocomplete="off"')}
      ${field(account.configured ? 'Nieuw app-wachtwoord (leeg = behouden)' : 'App-wachtwoord', 'password', '', 'password', 'autocomplete="new-password"')}
      <p class="muted small">Alle toegankelijke adresboeken worden opgehaald. Je kunt ook een direct adresboekadres gebruiken. <a href="https://www.infomaniak.com/nl/support/faq/1544/" target="_blank" rel="noopener noreferrer">Infomaniak-handleiding</a>.</p>`
  }</div>`;
}

function contactsMarkup(cfg) {
  const excluded = new Set(cfg.birthday_excluded);
  return (
    cfg.birthday_contacts
      .map(
        (contact) =>
          `<label class="check-label"><input type="checkbox" data-contact-id="${esc(contact.id)}" ${excluded.has(contact.id) ? '' : 'checked'}> ${esc(contact.name)} · ${contact.day}-${contact.month}${contact.year ? '-' + contact.year : ''}</label>`
      )
      .join('') || '<p class="muted">Nog geen verjaardagen opgehaald.</p>'
  );
}

export function birthdaySettings(cfg) {
  return `<section class="settings-section"><h3>Contactaccounts</h3>
    <p>Alleen-lezen. Verbind meerdere accounts om hun verjaardagen samen te tonen.</p>
    <div id="contact-accounts">${cfg.contact_accounts.map(accountMarkup).join('')}</div>
    <div class="form-actions"><button type="button" id="add-carddav" class="secondary">Infomaniak / CardDAV toevoegen</button>
    <button type="button" id="add-google" class="secondary">Google Contacts toevoegen</button></div>
    </section>
    <section class="settings-section"><h3>Verjaardagen</h3>
      ${check('Verjaardagen in agenda', 'birthdays_in_calendar', cfg.birthdays_in_calendar)}
      ${check('Verjaardagsmeldingen op dashboard', 'birthday_notifications', cfg.birthday_notifications)}
      ${check('Leeftijd tonen (indien bekend)', 'birthday_show_age', cfg.birthday_show_age)}
      ${field('Tijdstip melding', 'birthday_notification_time', cfg.birthday_notification_time, 'time', 'required')}
    </section>
    <section class="settings-section"><h3>Getoonde contacten</h3><p>Vink contacten uit waarvan je geen verjaardagen wilt zien.</p>
    <div id="birthday-contacts-list">${contactsMarkup(cfg)}</div></section>`;
}

export function bindBirthdaySettings(cfg) {
  const accounts = $('#contact-accounts');
  const bind = () => {
    accounts.querySelectorAll('.remove-contact-account').forEach((button) => {
      button.onclick = () => {
        button.closest('.contact-account').remove();
        state.dialogDirty = true;
      };
    });
  };
  const add = (provider) => {
    accounts.insertAdjacentHTML(
      'beforeend',
      accountMarkup({
        id: uuid(),
        provider,
        name: provider === 'google' ? 'Google Contacts' : 'Infomaniak',
        url: 'https://sync.infomaniak.com',
        username: '',
        client_id: ''
      })
    );
    state.dialogDirty = true;
    bind();
    accounts.lastElementChild.querySelector('input').focus();
  };
  $('#add-carddav').onclick = () => add('carddav');
  $('#add-google').onclick = () => add('google');
  bind();
  return (data) => {
    const excluded = new Set(cfg.birthday_excluded);
    document.querySelectorAll('[data-contact-id]').forEach((input) => {
      if (input.checked) excluded.delete(input.dataset.contactId);
      else excluded.add(input.dataset.contactId);
    });
    return {
      contact_accounts: [...accounts.querySelectorAll('.contact-account')].map((element) => ({
        id: element.dataset.account,
        provider: element.dataset.provider,
        ...Object.fromEntries([...element.querySelectorAll('input')].map((i) => [i.name, i.value]))
      })),
      birthdays_in_calendar: data.has('birthdays_in_calendar'),
      birthday_notifications: data.has('birthday_notifications'),
      birthday_show_age: data.has('birthday_show_age'),
      birthday_notification_time: data.get('birthday_notification_time'),
      birthday_excluded: [...excluded]
    };
  };
}

export function updateBirthdayContacts(cfg, fresh, form) {
  if (!form.isConnected) return;
  cfg.birthday_contacts = fresh.birthday_contacts;
  // Do not overwrite checkbox edits made while a manual synchronization was running.
  const list = $('#birthday-contacts-list');
  const choices = new Map(
    [...list.querySelectorAll('[data-contact-id]')].map((i) => [i.dataset.contactId, i.checked])
  );
  list.innerHTML = contactsMarkup(cfg);
  list.querySelectorAll('[data-contact-id]').forEach((input) => {
    if (choices.has(input.dataset.contactId)) input.checked = choices.get(input.dataset.contactId);
  });
}
