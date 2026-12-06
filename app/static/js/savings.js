import { actions } from './actions.js';
import { api } from './api.js';
import { bindForm, confirmDiscard, errorInForm, field, modal, toast } from './dialogs.js';
import { $, esc, person, uuid } from './helpers.js';
import { state } from './state.js';

const adminUrl = '/api/admin/savings-goals';
const stars = (amount) => `${amount} ${amount === 1 ? 'ster' : 'sterren'}`;

function retryableMutation(url, method = 'POST') {
  let previous;
  let requestId;
  return (payload) => {
    const key = JSON.stringify(payload);
    if (key !== previous) {
      previous = key;
      requestId = uuid();
    }
    return api(url, {
      method,
      body: JSON.stringify({ ...payload, request_id: requestId })
    });
  };
}

export function savingsCard() {
  const goal = state.data.savings_goal;
  if (!goal) return '';
  const mine = goal.by_member[state.member] || 0;
  const remaining = goal.target - goal.total;
  const available = state.data.balances[state.member]?.available || 0;
  return `<section class="child-activities savings-card" aria-labelledby="savings-heading">
    <h2 id="savings-heading">Samen sparen</h2>
    <h3><span aria-hidden="true">${esc(goal.icon)}</span> ${esc(goal.title)}</h3>
    <progress aria-label="Voortgang spaardoel" value="${goal.total}" max="${goal.target}"></progress>
    <p><strong>${goal.total} van ${stars(goal.target)}</strong> · ${remaining ? `nog ${remaining} te gaan` : 'Samen gelukt!'}</p>
    <p>Jij gaf ${stars(mine)}.</p>
    ${remaining ? `<button type="button" class="primary" id="savings-contribute" ${available < 1 ? 'disabled' : ''}>Bijdragen</button>` : ''}
  </section>`;
}

export function bindSavingsCard() {
  const button = $('#savings-contribute');
  if (button) button.onclick = openContribution;
}

function openContribution() {
  const goal = state.data.savings_goal;
  if (!goal || goal.status !== 'saving') return;
  const memberId = state.member;
  const available = state.data.balances[memberId]?.available || 0;
  const maximum = Math.min(available, goal.target - goal.total);
  if (maximum < 1) return;
  let reached = false;
  modal(
    `Bijdragen aan ${esc(goal.title)}`,
    `<form id="edit-form">
      ${field('Aantal sterren', 'amount', 1, 'number', `min="1" max="${maximum}" step="1" required`)}
      <p id="savings-remaining" class="notice" role="status"></p>
      <div class="form-actions"><button type="submit" class="primary">Bijdrage bevestigen</button></div>
    </form>`
  );
  const input = $('#edit-form').elements.amount;
  const preview = () => {
    $('#savings-remaining').textContent = input.validity.valid
      ? `Je houdt ${stars(available - Number(input.value))} over.`
      : `Kies maximaal ${stars(maximum)}.`;
  };
  input.oninput = preview;
  preview();
  const send = retryableMutation(`/api/savings-goals/${goal.id}/contributions`);
  bindForm(
    async (data) => {
      const result = await send({ member_id: memberId, amount: Number(data.get('amount')) });
      reached = result.reached;
    },
    null,
    () => {
      if (reached) {
        modal(
          'Samen gelukt!',
          `<p>Jullie hebben alle sterren voor ${esc(goal.title)} gespaard.</p>`
        );
      }
    }
  );
}

export function bindSavingsAdmin() {
  $('#edit-form').insertAdjacentHTML(
    'beforebegin',
    '<section class="settings-section"><h3>Samen sparen</h3><button type="button" class="secondary" id="savings-admin">Spaardoel beheren</button></section>'
  );
  $('#savings-admin').onclick = () => {
    if (state.dialogDirty) return confirmDiscard(openSavingsAdmin);
    openSavingsAdmin();
  };
}

function historyMarkup(history) {
  return history.length
    ? `<h3>Eerdere spaardoelen</h3><ul>${history
        .map(
          (item) =>
            `<li>${esc(item.icon)} ${esc(item.title)} · ${item.status === 'completed' ? `Afgerond · ${stars(item.total)}` : 'Geannuleerd'}</li>`
        )
        .join('')}</ul>`
    : '';
}

async function openSavingsAdmin() {
  const previous = $('#dialog-content').firstElementChild;
  try {
    const { goal, contributions, history } = await api(adminUrl);
    if (!$('#dialog').open || !previous?.isConnected) return;
    modal(
      'Gezamenlijk spaardoel',
      `<button type="button" class="secondary" id="back-to-savings-admin">Terug naar Beheer</button>
      ${goal ? `<p><strong>${goal.total} van ${stars(goal.target)}</strong>${goal.status === 'reached' ? ' · Samen gelukt!' : ''}</p>` : ''}
      <form id="edit-form">
        ${field('Titel', 'title', goal?.title, 'text', 'maxlength="80" required')}
        ${field('Pictogram', 'icon', goal?.icon || '⭐', 'text', 'maxlength="12" required')}
        ${field('Doel in sterren', 'target', goal?.target, 'number', `min="1" max="100000" required ${contributions.length ? 'readonly' : ''}`)}
        ${contributions.length ? '<p class="muted">Na de eerste bijdrage staat het doelbedrag vast.</p>' : ''}
        <div class="form-actions"><button type="submit" class="primary">${goal ? 'Doel opslaan' : 'Doel starten'}</button></div>
      </form>
      ${
        goal
          ? `<section id="savings-decisions"><h3>Bijdragen</h3>${
              contributions
                .map(
                  (payment) =>
                    `<div class="history-item">${esc(person(payment.member_id)?.name || 'Gezinslid')} · ${stars(payment.amount)}
            ${payment.refunded ? ' · teruggeboekt' : `<button type="button" class="secondary small" data-savings-decision="refund" data-contribution="${payment.id}">Terugboeken</button>`}</div>`
                )
                .join('') || '<p class="muted">Er zijn nog geen bijdragen.</p>'
            }
        <div class="form-actions">
          ${goal.status === 'reached' ? '<button type="button" class="primary" data-savings-decision="complete">Doel afronden</button>' : ''}
          <button type="button" class="danger" data-savings-decision="cancel">Doel annuleren</button>
        </div></section>`
          : ''
      }
      ${historyMarkup(history)}`
    );
    $('#back-to-savings-admin').onclick = () => {
      if (state.dialogDirty) return confirmDiscard(actions.openAdmin);
      actions.openAdmin();
    };
    const send = goal
      ? retryableMutation(`${adminUrl}/${goal.id}`, 'PUT')
      : retryableMutation(adminUrl);
    bindForm(
      (data) =>
        send({
          version: goal?.version || 0,
          title: data.get('title'),
          icon: data.get('icon'),
          target: Number(data.get('target'))
        }),
      null,
      async () => {
        await actions.openAdmin();
        if ($('#savings-admin')) await openSavingsAdmin();
      }
    );
    if (goal) bindDecisions(goal);
  } catch (error) {
    toast(error.message);
  }
}

function bindDecisions(goal) {
  const send = retryableMutation(`${adminUrl}/${goal.id}/decision`);
  const confirmations = {
    refund: 'Deze bijdrage teruggeven aan het kind?',
    cancel: 'Spaardoel annuleren en alle bijdragen teruggeven?',
    complete: 'Spaardoel afronden? De bijgedragen sterren zijn dan besteed.'
  };
  document.querySelectorAll('[data-savings-decision]').forEach((button) => {
    button.onclick = async () => {
      const action = button.dataset.savingsDecision;
      const message = state.dialogDirty
        ? `${confirmations[action]} Je niet-opgeslagen wijzigingen vervallen.`
        : confirmations[action];
      if (!confirm(message)) return;
      const buttons = [...$('#dialog-content').querySelectorAll('button:not(:disabled)')];
      buttons.forEach((item) => (item.disabled = true));
      try {
        await send({
          version: goal.version,
          action,
          contribution_id: button.dataset.contribution || null
        });
        state.dialogDirty = false;
        await actions.refresh(true);
        await openSavingsAdmin();
      } catch (error) {
        errorInForm(error);
      } finally {
        buttons.forEach((item) => (item.disabled = false));
      }
    };
  });
}
