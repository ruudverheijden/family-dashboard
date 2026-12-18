import { state } from './state.js';
import { $ } from './helpers.js';
import { field } from './dialogs.js';
import { prepareCompletionSound, playNotes } from './celebrations.js';

const startNotes = [523, 659, 784];

export function reminderFields(r, defaultTime) {
  return `<label class="check-label"><input type="checkbox" id="use-reminder" ${r ? 'checked' : ''}>Slimme herinnering</label>
<fieldset id="reminder-options" class="reminder-row" ${r ? '' : 'hidden disabled'}>
<div class="reminder-fields">${field('Tijdstip', 'reminder_time', r?.time || defaultTime || '08:15', 'time', 'required')}${field('Minuten vooraf', 'reminder_lead', r?.lead ?? 10, 'number', 'min="1" max="180" required')}</div>
${field('Laatste waarschuwing (minuten vooraf)', 'reminder_warning', r?.warning ?? 1, 'number', 'min="0" required')}
<small>De klok telt op de geplande dagen af naar dit tijdstip. Kies 0 voor geen laatste waarschuwing.</small>
<div class="reminder-fields"><label class="check-label"><input type="checkbox" name="reminder_sound" ${r?.sound === false ? '' : 'checked'}>Geluid</label><button type="button" class="secondary small" id="test-reminder">Geluid testen</button></div></fieldset>`;
}

export function bindReminderFields() {
  const toggle = $('#use-reminder'),
    options = $('#reminder-options');
  const { reminder_lead: lead, reminder_warning: warning } = options.elements;
  toggle.onchange = () => {
    options.hidden = options.disabled = !toggle.checked;
  };
  function validate() {
    warning.max = String(Math.max(0, Number(lead.value) - 1));
    warning.setCustomValidity(
      warning.validity.rangeOverflow ? 'Kies minder minuten dan bij de start van de aftelklok.' : ''
    );
  }
  lead.oninput = warning.oninput = validate;
  validate();
  $('#test-reminder').onclick = async () => {
    if (await prepareCompletionSound()) playNotes(startNotes, 0.19);
  };
}
export function readReminder(form) {
  if (!form.has('reminder_time')) return null;
  const reminder = {
    time: form.get('reminder_time'),
    lead: Number(form.get('reminder_lead')),
    warning: Number(form.get('reminder_warning')),
    sound: form.has('reminder_sound')
  };
  for (const key of Object.keys(reminder)) form.delete('reminder_' + key);
  return reminder;
}

export function bindReminders() {
  const dialog = document.createElement('dialog');
  dialog.id = 'reminder-clock';
  dialog.setAttribute('aria-label', 'Herinneringen');
  dialog.innerHTML = '<div></div><button type="button" class="primary">Stop voor nu</button>';
  document.body.append(dialog);
  const cards = new Map();
  function stop() {
    for (const key of cards.keys()) sessionStorage.setItem(key, 'stopped');
    dialog.close();
    cards.clear();
    dialog.firstElementChild.replaceChildren();
  }
  dialog.querySelector('button').onclick = stop;
  dialog.oncancel = stop;
  function unlock() {
    prepareCompletionSound().then((ready) => {
      if (ready) {
        document.removeEventListener('pointerdown', unlock);
        document.removeEventListener('keydown', unlock);
      }
    });
  }
  document.addEventListener('pointerdown', unlock);
  document.addEventListener('keydown', unlock);
  let cleanupAt = 0;
  function tick() {
    const now = Date.now();
    if (now >= cleanupAt) {
      for (const key of Object.keys(sessionStorage)) {
        if (key.startsWith('reminder:') && Number(key.split(':').pop()) < now - 60000)
          sessionStorage.removeItem(key);
      }
      cleanupAt = now + 86400000;
    }
    const active = new Set();
    for (const r of state.data?.reminders || []) {
      const seconds = Math.ceil((r.target - now) / 1000);
      if (seconds > r.lead * 60 || seconds <= -30) continue;
      const key = `reminder:${r.id}:${r.target}`;
      const previous = sessionStorage.getItem(key);
      if (previous === 'stopped') continue;
      active.add(key);
      let card = cards.get(key);
      if (!card) {
        card = document.createElement('section');
        card.innerHTML =
          '<h2></h2><span></span><strong role="timer"></strong><progress></progress>';
        dialog.firstElementChild.append(card);
        cards.set(key, card);
      }
      const left = Math.max(0, seconds);
      const urgent = left <= r.warning * 60;
      card.classList.toggle('urgent', urgent);
      card.querySelector('h2').textContent = r.title;
      card.querySelector('span').textContent = left ? `Om ${r.time} · nog` : 'Het is tijd!';
      card.querySelector('strong').textContent = [Math.floor(left / 60), left % 60]
        .map((n) => String(n).padStart(2, '0'))
        .join(':');
      card.querySelector('progress').value = left / (60 * r.lead);
      const phase = left === 0 ? 2 : urgent ? 1 : 0;
      if (previous === null || Number(previous) < phase) {
        sessionStorage.setItem(key, String(phase));
        if (r.sound) playNotes([startNotes, [880, 880, 880], [523, 659, 784, 1047]][phase], 0.19);
      }
    }
    for (const [key, card] of cards)
      if (!active.has(key)) {
        card.remove();
        cards.delete(key);
      }
    if (cards.size && !dialog.open) dialog.showModal();
    if (!cards.size && dialog.open) dialog.close();
  }
  setInterval(tick, 500);
  document.addEventListener('visibilitychange', tick);
}
