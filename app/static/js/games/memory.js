import { esc } from '../helpers.js';
import { api } from '../api.js';

export const celebrationVariant = { id: 'memory', icons: ['📸', '🖼️', '⭐', '🎉'] };

export async function chooseOptions(price, { memberId, photos }) {
  const pairs = await new Promise((resolve) => {
    const picker = document.createElement('dialog');
    picker.id = 'memory-picker';
    picker.setAttribute('aria-labelledby', 'memory-picker-title');
    let count = 6;
    picker.innerHTML = `<h2 id="memory-picker-title">🃏 Foto-memory</h2><p>Hoeveel fotoparen wil je zoeken?</p><div class="memory-choices" role="group" aria-label="Moeilijkheid">${[
      [6, 'Makkelijk', '🟢'],
      [8, 'Normaal', '🟡'],
      [10, 'Moeilijk', '🔴']
    ]
      .map(
        ([n, label, emoji]) =>
          `<button class="secondary" type="button" data-memory-pairs="${n}" aria-pressed="${n === count}" ${photos.length < n ? 'disabled' : ''}><span aria-hidden="true">${emoji}</span><strong>${n} paren</strong><span>${label}</span><span class="muted">${n * 2} kaarten</span></button>`
      )
      .join(
        ''
      )}</div>${photos.length < 10 ? '<p class="muted">Selecteer meer foto’s in Immich om de overige niveaus te spelen.</p>' : ''}<div class="form-actions"><button type="button" class="secondary" data-memory-cancel>Annuleren</button><button type="button" class="primary" data-memory-start>Start voor ${price} punten</button></div>`;
    const buttons = [...picker.querySelectorAll('[data-memory-pairs]')];
    for (const button of buttons)
      button.onclick = () => {
        count = Number(button.dataset.memoryPairs);
        buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
      };
    const finish = (result) => {
      picker.close();
      picker.remove();
      resolve(result);
    };
    picker.querySelector('[data-memory-cancel]').onclick = () => finish(null);
    picker.querySelector('[data-memory-start]').onclick = () => finish(count);
    picker.addEventListener('cancel', (event) => {
      event.preventDefault();
      finish(null);
    });
    document.body.append(picker);
    picker.showModal();
    buttons[0].focus();
  });
  if (!pairs) return null;
  const { photo_ids } = await api(
    `/api/games/memory/photos?${new URLSearchParams({ member_id: memberId, pairs })}`
  );
  // Decode the exact selected images before spending points; the server shuffles their positions.
  try {
    await Promise.all(
      photo_ids.map(async (id) => {
        const response = await fetch(`/api/photos/${encodeURIComponent(id)}`);
        if (!response.ok) throw new Error();
        const bitmap = await createImageBitmap(await response.blob());
        bitmap.close();
      })
    );
  } catch {
    throw new Error('De foto’s laden niet. Controleer Immich; er zijn geen punten afgeschreven.');
  }
  return { memory_pairs: pairs, memory_photo_ids: photo_ids };
}

export function mount(root, board, move) {
  const pairs = board.cards.length / 2;
  root.innerHTML = `<p>Zoek twee dezelfde foto’s. ${board.matched.length / 2} van ${pairs} paren gevonden.</p><div class="memory-board" data-pairs="${pairs}">${board.cards.map((photo, index) => `<button class="memory-card" aria-label="Kaart ${index + 1}${board.matched.includes(index) ? ', gevonden' : ''}" ${board.open.includes(index) || board.matched.includes(index) ? 'disabled' : ''} data-game-control="card-${index}" data-card="${index}">${photo ? `<img src="/api/photos/${encodeURIComponent(photo)}" alt="Omgedraaide foto" data-game-photo>` : '<span class="memory-back-default" aria-hidden="true">✳</span><span class="memory-back-christmas" aria-hidden="true"></span>'}</button>`).join('')}</div><p class="muted">${esc(board.moves)} pogingen · Tik op een volgende kaart om een ongelijk paar weer te verbergen.</p>`;
  root
    .querySelectorAll('[data-card]')
    .forEach((b) => (b.onclick = () => move(Number(b.dataset.card))));
  root.querySelectorAll('[data-game-photo]').forEach((img) => {
    img.onerror = () => {
      img.alt = 'Foto niet beschikbaar; stop de sessie en controleer Immich.';
    };
  });
  return () => {};
}
