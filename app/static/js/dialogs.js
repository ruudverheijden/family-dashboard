import { $, esc } from './helpers.js';
import { state } from './state.js';
import { icon } from './icons.js';
import { actions } from './actions.js';

export function toast(message) {
  $('#toast').textContent = message;
  $('#toast').classList.remove('hidden');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => $('#toast').classList.add('hidden'), 4200);
}
export function hasInput() {
  return $('#dialog').open || $('#routine-dialog').open || !!$('#quick-add input')?.value;
}
export function bindBackdropClose(dialog, onClose = () => dialog.close()) {
  dialog.addEventListener('click', (event) => {
    const bounds = dialog.getBoundingClientRect();
    const outside =
      event.clientX < bounds.left ||
      event.clientX > bounds.right ||
      event.clientY < bounds.top ||
      event.clientY > bounds.bottom;
    if (event.target === dialog && outside) onClose();
  });
}
let returnFromDialog;

export function modal(title, content, { fullPage = false, onClose, onCloseLabel } = {}) {
  const dialog = $('#dialog');
  state.dialogDirty = false;
  returnFromDialog = onClose;
  dialog.classList.toggle('admin-dialog', fullPage);
  dialog.setAttribute('aria-labelledby', 'dialog-title');
  $('#dialog-content').innerHTML = fullPage
    ? `<div class="admin-shell"><header class="admin-header"><button type="button" class="admin-back" id="close-dialog">${icon('left')}<span>Terug naar dashboard</span></button><h1 id="dialog-title">${title}</h1><button type="button" id="logout" class="secondary">${icon('lock')}<span>Vergrendelen</span></button></header>${content}</div>`
    : `<div class="modal-head"><h2 id="dialog-title">${title}</h2><button id="close-dialog" type="button" aria-label="${esc(onCloseLabel || (onClose ? 'Terug naar Beheer' : 'Sluiten'))}">${icon(onClose ? 'left' : 'close')}</button></div>${content}<div id="form-error" class="form-error hidden" role="alert"></div>`;
  $('#close-dialog').onclick = closeDialog;
  if (!dialog.open) dialog.showModal();
  dialog.oninput = (event) => {
    if (!fullPage || event.target.closest('form')) state.dialogDirty = true;
  };
}
export function confirmDiscard(onLeave, message = 'Niet-opgeslagen invoer verlaten?') {
  const confirmation = $('#discard-confirmation');
  $('#discard-confirmation-message').textContent = message;
  $('#keep-editing').onclick = () => confirmation.close();
  $('#leave-without-saving').onclick = () => {
    confirmation.close();
    onLeave();
  };
  confirmation.showModal();
}
export function closeDialog() {
  if ($('[data-dialog-saving]')) return;
  const close = returnFromDialog || finishCloseDialog;
  if (state.dialogDirty) return confirmDiscard(close);
  close();
}
export function finishCloseDialog() {
  const dialog = $('#dialog');
  dialog.close();
  if (dialog.classList.contains('admin-dialog')) $('#dialog-content').replaceChildren();
  returnFromDialog = undefined;
  state.dialogDirty = false;
  if (state.pendingRefresh) actions.render();
}
export function errorInForm(err) {
  $('#form-error').textContent =
    err.message +
    (err.status === 409
      ? ' Je invoer blijft staan. Sluit dit venster en open het item opnieuw om de nieuwste versie te bewerken.'
      : '');
  $('#form-error').classList.remove('hidden');
}
export function bindForm(fn, afterSave, onSaved) {
  $('#edit-form').onsubmit = async (e) => {
    e.preventDefault();
    const form = e.target;
    const buttons = e.target.querySelectorAll('button');
    buttons.forEach((b) => (b.disabled = true));
    if (returnFromDialog) form.setAttribute('data-dialog-saving', '');
    $('#form-error').classList.add('hidden');
    try {
      await fn(new FormData(e.target));
      state.dialogDirty = afterSave ? afterSave() : false;
      if (!state.dialogDirty) $('#dialog').close();
      await actions.refresh(true);
      if (onSaved) await onSaved();
      toast('Opgeslagen');
    } catch (err) {
      errorInForm(err);
      if (err.status === 409) await actions.refresh();
    } finally {
      form.removeAttribute('data-dialog-saving');
      buttons.forEach((b) => (b.disabled = false));
    }
  };
}
export function bindAdminForm(save) {
  const form = $('#edit-form');
  const feedback = $('#admin-feedback');
  const error = $('#form-error');
  const submit = form.querySelector('[type="submit"]');
  form.after(feedback, error);
  form.addEventListener('input', () => {
    feedback.textContent = '';
  });
  form.onsubmit = async (event) => {
    event.preventDefault();
    if (form.inert) return;
    const data = new FormData(form);
    const restoreFocus = form.contains(document.activeElement);
    const navigation = [
      ...document.querySelectorAll(
        '.admin-shell :is(.admin-header button, [data-admin-page]):enabled'
      )
    ];
    navigation.forEach((button) => {
      button.disabled = true;
    });
    form.setAttribute('data-dialog-saving', '');
    form.inert = true;
    feedback.textContent = 'Opslaan…';
    error.classList.add('hidden');
    try {
      await save(data);
      state.dialogDirty = false;
      feedback.textContent = 'Opgeslagen';
    } catch (failure) {
      feedback.textContent = '';
      if (form.isConnected) errorInForm(failure);
    } finally {
      form.inert = false;
      form.removeAttribute('data-dialog-saving');
      navigation.forEach((button) => {
        button.disabled = false;
      });
      if (restoreFocus && form.isConnected) submit.focus({ preventScroll: true });
    }
  };
}
export const field = (label, name, value = '', type = 'text', extra = '') =>
  `<label>${label}<input name="${name}" type="${type}" value="${esc(value)}" ${extra}></label>`;
