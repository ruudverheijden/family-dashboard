import {
  celebrateRoutineCompletion,
  prepareCompletionSound,
  prepareRoutineCompletionSound,
  playRoutineCompletionSound
} from '../celebrations.js';
import { christmasCelebration, christmasStatus } from '../christmas.js';
import { today } from '../helpers.js';
import { state } from '../state.js';

export function celebrationVariant(variant, day, mode) {
  return christmasStatus(day, mode).active ? christmasCelebration : variant;
}

function christmasActive() {
  return christmasStatus(today(), state.screen.christmas).active;
}

let audioReady;

export function prepareGameCelebrationSound() {
  // Called directly from a move so touch browsers can unlock Web Audio.
  audioReady = prepareCompletionSound();
  prepareRoutineCompletionSound(christmasActive());
}

export function celebrateGameCompletion(memberName, gameDialog, variant, sound) {
  const selected = celebrationVariant(variant, today(), state.screen.christmas);
  const christmas = selected.id === 'christmas';
  let dismissed = false;
  if (sound()) {
    Promise.all([audioReady, prepareRoutineCompletionSound(christmas)]).then(
      ([unlocked, ready]) => {
        if (unlocked && ready && !dismissed && sound() && gameDialog.open)
          playRoutineCompletionSound(christmas);
      }
    );
  }
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return () => (dismissed = true);

  // A separate modal in the top layer covers the entire viewport, including the
  // dashboard behind the game. A fixed child of a blurred dialog is clipped.
  const dialog = document.createElement('dialog');
  dialog.id = 'game-celebration-dialog';
  dialog.setAttribute('aria-label', 'Spel voltooid');
  document.body.append(dialog);
  const dismiss = celebrateRoutineCompletion(memberName, dialog, selected, () => {
    dismissed = true;
    if (dialog.open) dialog.close();
    dialog.remove();
    if (gameDialog.open) gameDialog.querySelector('#game-done')?.focus();
  });
  dialog.addEventListener('cancel', (event) => {
    event.preventDefault();
    dismiss();
  });
  dialog.showModal();
  dialog.querySelector('.routine-celebration-close').focus({ preventScroll: true });
  return dismiss;
}
