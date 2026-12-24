import { playNotes } from './celebrations.js';

export const remainingSeconds = (target, now) => Math.ceil((target - now) / 1000);

export function formatCountdown(seconds) {
  const left = Math.max(0, seconds);
  return [Math.floor(left / 60), left % 60].map((n) => String(n).padStart(2, '0')).join(':');
}

// Reuse the existing reminder notification sounds for both kinds of countdown.
export function playCountdownSignal(phase) {
  playNotes(
    [
      [523, 659, 784],
      [880, 880, 880],
      [523, 659, 784, 1047]
    ][phase],
    0.19
  );
}
