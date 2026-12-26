import { actions } from './actions.js';
import { api } from './api.js';
import { toast } from './dialogs.js';
import { $, esc, fmt, parseDay } from './helpers.js';

let lastMarkup = '';

export function renderBirthdayNotifications(items = []) {
  const panel = $('#birthday-notifications');
  if (!panel) return;
  const markup = items
    .map((item) => {
      const age = item.age == null ? '' : ` · ${item.age} jaar`;
      const when = item.today
        ? 'Vandaag jarig'
        : `Jarig geweest op ${fmt(parseDay(item.date), { day: 'numeric', month: 'long', year: 'numeric' })}`;
      return `<div class="birthday-notice"><span class="birthday-cake" aria-hidden="true">🎂</span>
      <div><strong>${esc(item.name)}${esc(age)}</strong><small>${esc(when)}</small></div>
      <button type="button" class="secondary" data-birthday-id="${esc(item.id)}" data-birthday-date="${esc(item.date)}" aria-label="Verjaardag van ${esc(item.name)} afhandelen">✓ <span>Afgehandeld</span></button></div>`;
    })
    .join('');
  if (markup === lastMarkup) return;
  panel.innerHTML = markup;
  panel.hidden = !items.length;
  lastMarkup = markup;
  panel.querySelectorAll('[data-birthday-id]').forEach((button) => {
    button.onclick = async () => {
      button.disabled = true;
      try {
        await api(
          `/api/birthdays/${encodeURIComponent(button.dataset.birthdayId)}/${encodeURIComponent(button.dataset.birthdayDate)}/dismiss`,
          { method: 'POST' }
        );
        await actions.refresh(true);
      } catch (error) {
        toast(error.message);
      } finally {
        button.disabled = false;
      }
    };
  });
}
