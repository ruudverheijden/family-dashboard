/** A decimal keypad without a native on-screen keyboard. */
export function keypadMarkup() {
  return `<div class="number-pad" role="group" aria-label="Cijfertoetsenbord">${Array.from(
    { length: 9 },
    (_, i) => i + 1
  )
    .map(digitButton)
    .join(
      ''
    )}<button type="button" class="secondary" data-number-key="delete" data-game-control="number-delete" aria-label="Verwijder laatste cijfer">⌫</button>${digitButton(0)}<button type="button" class="primary" data-number-key="confirm" data-game-control="number-confirm" aria-label="Controleer antwoord">✓</button></div>`;
}

function digitButton(digit) {
  return `<button type="button" class="secondary" data-number-key="${digit}" data-game-control="number-${digit}">${digit}</button>`;
}

export function editNumber(draft, key, maxDigits = 2) {
  if (key === 'delete') return draft.slice(0, -1);
  if (!/^[0-9]$/.test(key) || draft.length >= maxDigits) return draft;
  return draft === '0' ? key : draft + key;
}
