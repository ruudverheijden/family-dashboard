import { playNotes } from '../celebrations.js';
import { editNumber, keypadMarkup } from './number-pad.js';

export const titleIcon = '🔢';

export function chooseOptions(price) {
  return new Promise((resolve) => {
    const picker = document.createElement('dialog');
    picker.id = 'splits-picker';
    picker.setAttribute('aria-labelledby', 'splits-picker-title');
    let total = 10;
    picker.innerHTML = `<h2 id="splits-picker-title"><span aria-hidden="true">${titleIcon}</span> Splitspalen</h2><p>Kies welk getal je wilt oefenen.</p><div class="splits-choice-grid" role="group" aria-label="Splitsgetal">${Array.from({ length: 20 }, (_, i) => `<button type="button" class="secondary" data-splits-total="${i + 1}" aria-pressed="${i + 1 === total}">${i + 1}</button>`).join('')}</div><p class="splits-selection" aria-live="polite"></p><div class="form-actions"><button type="button" class="secondary" data-splits-cancel>Annuleren</button><button type="button" class="primary" data-splits-start>Start voor ${price} punten</button></div>`;
    const buttons = [...picker.querySelectorAll('[data-splits-total]')];
    function update() {
      for (const button of buttons)
        button.setAttribute('aria-pressed', String(Number(button.dataset.splitsTotal) === total));
      picker.querySelector('.splits-selection').textContent =
        `Je oefent met splitsen tot ${total}.`;
    }
    function finish(options) {
      picker.close();
      picker.remove();
      resolve(options);
    }
    buttons.forEach((button) => {
      button.onclick = () => {
        total = Number(button.dataset.splitsTotal);
        update();
      };
    });
    picker.querySelector('[data-splits-cancel]').onclick = () => finish(null);
    picker.querySelector('[data-splits-start]').onclick = () => finish({ total });
    picker.addEventListener('cancel', (event) => {
      event.preventDefault();
      finish(null);
    });
    update();
    document.body.append(picker);
    picker.showModal();
    buttons[total - 1].focus();
  });
}

function nextRow(board) {
  if (board.feedback === 'mistake') return board.last_row;
  for (let offset = 1; offset <= board.answers.length; offset++) {
    const row = ((board.last_row ?? -1) + offset) % board.answers.length;
    if (board.answers[row] === null) return row;
  }
  return -1;
}

export function mount(root, board, move, sound) {
  const { total, numbers, answers } = board;
  let active = nextRow(board);
  let draft = '';
  let feedback = board.feedback;
  let submitting = false;
  let retrying = false;
  let disposed = false;
  const correct = answers.filter((answer) => answer !== null).length;
  root.innerHTML = `<div class="splits-intro"><p>Vul het ontbrekende getal in.</p><span class="splits-progress">${correct} van ${numbers.length} goed</span></div><div class="splits-layout"><section class="splits-tower" aria-label="Splitspaal"><div class="splits-roof"><span>${total}</span></div><div class="splits-rows">${numbers.map((number, row) => `<div class="splits-row"><span class="splits-number">${number}</span><button type="button" class="splits-answer" data-splits-row="${row}" data-game-control="split-row-${row}" ${answers[row] !== null ? 'disabled' : ''}></button></div>`).join('')}</div></section><section class="splits-controls"><p class="splits-equation"></p>${keypadMarkup()}<p class="splits-feedback" role="status" aria-live="polite"></p></section></div>`;
  const rows = [...root.querySelectorAll('[data-splits-row]')];
  const keys = [...root.querySelectorAll('[data-number-key]')];
  function update() {
    rows.forEach((button, row) => {
      const solved = answers[row] !== null;
      const selected = row === active;
      button.classList.toggle('solved', solved);
      button.classList.toggle('selected', selected);
      button.classList.toggle('mistake', selected && feedback === 'mistake');
      button.setAttribute('aria-pressed', String(selected));
      const value = solved ? String(answers[row]) : selected ? draft : '';
      button.textContent = value || '–';
      button.setAttribute(
        'aria-label',
        `Rij ${row + 1}, ${numbers[row]} plus ${value || 'leeg'}${solved ? ', goed' : ''}`
      );
      button.disabled = solved || submitting || retrying;
    });
    const equation = root.querySelector('.splits-equation');
    equation.textContent = `${numbers[active]} + ${draft || '?'} = ${total}`;
    const message = root.querySelector('.splits-feedback');
    message.textContent =
      feedback === 'mistake'
        ? 'Probeer het nog eens!'
        : feedback === 'correct'
          ? 'Goed gedaan!'
          : '';
    message.dataset.feedback = feedback;
    keys.forEach((key) => {
      key.disabled =
        submitting ||
        (retrying && key.dataset.numberKey !== 'confirm') ||
        (key.dataset.numberKey === 'confirm' && !draft);
    });
  }
  async function submit() {
    if (submitting || !draft) return;
    submitting = true;
    update();
    const result = await move(`${active}:${Number(draft)}`);
    if (result?.status === 'active' && result.board && sound()) {
      if (result.board.feedback === 'correct') playNotes([659.25, 830.61]);
      else if (result.board.feedback === 'mistake') playNotes([392, 330]);
    }
    if (disposed) return;
    submitting = false;
    retrying = result === 'retry';
    update();
  }
  function press(key) {
    if (submitting || (retrying && key !== 'confirm')) return;
    if (key === 'confirm') {
      submit();
      return;
    }
    draft = editNumber(draft, key);
    feedback = '';
    update();
  }
  rows.forEach((button, row) => {
    button.onclick = () => {
      if (row === active) return;
      active = row;
      draft = '';
      feedback = '';
      update();
    };
  });
  keys.forEach((key) => (key.onclick = () => press(key.dataset.numberKey)));
  const keydown = (event) => {
    if (
      !root.closest('dialog').contains(document.activeElement) ||
      event.ctrlKey ||
      event.metaKey ||
      event.altKey
    )
      return;
    const key =
      event.key === 'Backspace' ? 'delete' : event.key === 'Enter' ? 'confirm' : event.key;
    // Enter on a focused button keeps its ordinary accessible activation behavior.
    if (event.key === 'Enter' && document.activeElement.matches('button')) return;
    if (/^[0-9]$/.test(key) || ['delete', 'confirm'].includes(key)) {
      event.preventDefault();
      press(key);
    }
  };
  document.addEventListener('keydown', keydown);
  update();
  return () => {
    disposed = true;
    document.removeEventListener('keydown', keydown);
  };
}

export const celebrationVariant = { id: 'splits', icons: ['🔢', '⭐', '🎉', '➕'] };
