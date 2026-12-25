import { esc } from '../helpers.js';
import { playNotes } from '../celebrations.js';
import { picturePair } from './difference-art.js';

export const titleIcon = '🔍';
export const celebrationVariant = { id: 'differences', icons: ['🔍', '⭐', '🦄', '✨'] };

export function chooseOptions(price) {
  return new Promise((resolve) => {
    const picker = document.createElement('dialog');
    picker.id = 'differences-picker';
    picker.setAttribute('aria-labelledby', 'differences-picker-title');
    let count = 5;
    picker.innerHTML = `<h2 id="differences-picker-title">🔍 Zoek de verschillen</h2><p>Hoeveel verschillen wil je zoeken?</p><div class="differences-choices" role="group" aria-label="Moeilijkheid">${[
      [5, 'Makkelijk', '🟢'],
      [7, 'Normaal', '🟡'],
      [10, 'Moeilijk', '🔴']
    ]
      .map(
        ([n, label, emoji]) =>
          `<button class="secondary" type="button" data-difference-count="${n}" aria-pressed="${n === count}"><span aria-hidden="true">${emoji}</span><strong>${n}</strong><span>${label}</span></button>`
      )
      .join(
        ''
      )}</div><div class="form-actions"><button type="button" class="secondary" data-differences-cancel>Annuleren</button><button type="button" class="primary" data-differences-start>Start voor ${price} punten</button></div>`;
    const buttons = [...picker.querySelectorAll('[data-difference-count]')];
    for (const button of buttons)
      button.onclick = () => {
        count = Number(button.dataset.differenceCount);
        buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
      };
    const finish = (options) => {
      picker.close();
      picker.remove();
      resolve(options);
    };
    picker.querySelector('[data-differences-cancel]').onclick = () => finish(null);
    picker.querySelector('[data-differences-start]').onclick = () =>
      finish({ difference_count: count });
    picker.addEventListener('cancel', (event) => {
      event.preventDefault();
      finish(null);
    });
    document.body.append(picker);
    picker.showModal();
    buttons[0].focus();
  });
}

function marker(detail, kind) {
  return `<span aria-hidden="true" class="difference-marker ${kind}" style="left:${detail.x}%;top:${detail.y}%;width:${Math.max(7, detail.rx * 2 + 2)}%;height:${Math.max(7, detail.ry * 2 + 2)}%"></span>`;
}

function pictures(board, review = false) {
  let marks = board.details
    .map((d) =>
      board.found.includes(d.id)
        ? marker(
            d,
            !review && board.feedback === 'correct' && d.id === board.found.at(-1)
              ? 'found new'
              : 'found'
          )
        : review
          ? marker(d, 'missed')
          : d.id === board.hint
            ? marker(d, 'hint')
            : ''
    )
    .join('');
  if (!review && board.feedback === 'mistake' && board.last)
    marks += `<span aria-hidden="true" class="difference-mistake" style="left:${board.last[0]}%;top:${board.last[1]}%">×</span>`;
  return `<div class="differences-pair">${['Links', 'Rechts'].map((side, i) => `<div class="difference-picture" ${review ? '' : `tabindex="0" role="application" aria-label="${side}: tik op een verschil. Gebruik de pijltjes en Enter met het toetsenbord." data-game-control="picture-${i}"`}><canvas width="1024" height="1024" aria-label="${esc(board.title)} – ${side}"></canvas>${marks}${review ? '' : '<span aria-hidden="true" class="difference-key-cursor"></span>'}</div>`).join('')}</div><p class="difference-load" role="status">Plaatjes laden…</p>`;
}

function load(root, board, ready) {
  let disposed = false;
  picturePair(board)
    .then((pair) => {
      if (disposed) return;
      root.querySelectorAll('canvas').forEach((element, index) => {
        element.getContext('2d').drawImage(pair[index], 0, 0);
      });
      root.querySelector('.difference-load').hidden = true;
      root.querySelector('.differences-pair').classList.add('ready');
      ready?.();
    })
    .catch(() => {
      if (!disposed)
        root.querySelector('.difference-load').textContent =
          'De plaatjes konden niet worden geladen. Herlaad het dashboard om verder te spelen.';
    });
  return () => (disposed = true);
}

export function mount(root, board, move, sound) {
  const count = board.details.length;
  const found = board.found.length;
  root.innerHTML = `<div class="differences-toolbar"><div class="differences-progress" role="status" aria-label="${found} van ${count} gevonden"><strong>${found} van ${count} gevonden</strong><div class="difference-slots" aria-hidden="true">${Array.from({ length: count }, (_, i) => `<span class="${i < found ? 'filled' : ''}">${i < found ? '✓' : ''}</span>`).join('')}</div></div><button class="secondary difference-hint" type="button" data-game-control="hint" disabled>💡 Hint <span>${board.hints_left}/3</span></button></div><div class="difference-instructions"><span>${esc(board.title)} · Tik op een verschil in een van de plaatjes.</span><button type="button" class="secondary difference-retry" hidden>Probeer opnieuw</button></div>${pictures(board)}`;
  const frames = [...root.querySelectorAll('.difference-picture')];
  const hint = root.querySelector('.difference-hint');
  const retry = root.querySelector('.difference-retry');
  let ready = false,
    disposed = false,
    pending = false,
    retryValue = null;
  let timer;
  const unload = load(root, board, () => {
    ready = true;
    hint.disabled = !board.hints_left;
    timer = setTimeout(
      () => {
        root
          .querySelectorAll('.difference-marker.hint, .difference-mistake')
          .forEach((el) => el.remove());
      },
      board.feedback === 'hint' ? 2500 : 850
    );
  });

  async function submit(value) {
    if (!ready || pending || (retryValue !== null && value !== retryValue)) return;
    pending = true;
    hint.disabled = true;
    retry.disabled = true;
    const result = await move(value);
    if (result?.status === 'active' && sound()) {
      if (result.board.feedback === 'correct') playNotes([659.25, 830.61]);
      if (result.board.feedback === 'mistake') playNotes([392, 330]);
    }
    if (disposed) return;
    pending = false;
    retryValue = result === 'retry' ? value : null;
    retry.hidden = retryValue === null;
    retry.disabled = false;
    hint.disabled = !!retryValue || !board.hints_left;
  }
  for (const frame of frames) {
    let x = 500,
      y = 500;
    const cursor = frame.querySelector('.difference-key-cursor');
    frame.onclick = (event) => {
      const rect = frame.getBoundingClientRect();
      x = Math.max(0, Math.min(1000, Math.round(((event.clientX - rect.x) * 1000) / rect.width)));
      y = Math.max(0, Math.min(1000, Math.round(((event.clientY - rect.y) * 1000) / rect.height)));
      submit(`${x}:${y}`);
    };
    frame.onkeydown = (event) => {
      const offset = event.shiftKey ? 10 : 50;
      if (event.key === 'Enter' || event.key === ' ') submit(`${x}:${y}`);
      else if (event.key === 'ArrowLeft') x = Math.max(0, x - offset);
      else if (event.key === 'ArrowRight') x = Math.min(1000, x + offset);
      else if (event.key === 'ArrowUp') y = Math.max(0, y - offset);
      else if (event.key === 'ArrowDown') y = Math.min(1000, y + offset);
      else return;
      event.preventDefault();
      cursor.style.left = `${x / 10}%`;
      cursor.style.top = `${y / 10}%`;
    };
  }
  hint.onclick = () => submit('hint');
  retry.onclick = () => submit(retryValue);
  return () => {
    disposed = true;
    clearTimeout(timer);
    unload();
  };
}

export function review(root, board) {
  root.innerHTML = `<p class="differences-review">Tijd om! Je vond ${board.found.length} van de ${board.details.length} verschillen. De oranje cirkels laten de gemiste verschillen zien.</p>${pictures(board, true)}`;
  return load(root, board);
}
