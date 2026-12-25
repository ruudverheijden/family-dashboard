import { esc } from '../helpers.js';
import { icon } from '../icons.js';
import { playNotes } from '../celebrations.js';
import { speak, stopSpeech } from './words-audio.js';

export const titleIcon = '🔤';
export const celebrationVariant = { id: 'words', icons: ['📚', '🔤', '⭐', '🎉'] };

const levels = [
  { title: 'Welke begint met…?', group: 'Groep 2', icon: '👂', example: 'm → 🌙' },
  { title: 'Wat rijmt erop?', group: 'Groep 2', icon: '🎵', example: '🐱 → 🐀' },
  { title: 'Welke letter ontbreekt?', group: 'Groep 3', icon: '🔎', example: 'v _ s' },
  { title: 'Maak het woord', group: 'Groep 3', icon: '🧩', example: '_ _ _' }
];

export function chooseOptions(price) {
  return new Promise((resolve) => {
    const picker = document.createElement('dialog');
    picker.id = 'words-picker';
    picker.setAttribute('aria-labelledby', 'words-picker-title');
    let level = 1;
    picker.innerHTML = `<h2 id="words-picker-title">🔤 Woordenpret</h2><p>Kies wat je wilt oefenen.</p><div class="words-levels" role="group" aria-label="Niveau">${levels
      .map(
        (item, i) =>
          `<button type="button" class="secondary" data-word-level="${i + 1}" aria-pressed="${i === 0}"><span class="words-level-icon" aria-hidden="true">${item.icon}</span><span><strong>${item.title}</strong><small>${item.group}</small><span class="words-example" aria-hidden="true">${item.example}</span></span></button>`
      )
      .join(
        ''
      )}</div><div class="form-actions"><button type="button" class="secondary" data-words-cancel>Annuleren</button><button type="button" class="primary" data-words-start>Start voor ${price} punten</button></div>`;
    const buttons = [...picker.querySelectorAll('[data-word-level]')];
    for (const button of buttons)
      button.onclick = () => {
        level = Number(button.dataset.wordLevel);
        buttons.forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
      };
    const finish = (options) => {
      picker.close();
      picker.remove();
      resolve(options);
    };
    picker.querySelector('[data-words-cancel]').onclick = () => finish(null);
    picker.querySelector('[data-words-start]').onclick = () => finish({ word_level: level });
    picker.addEventListener('cancel', (event) => {
      event.preventDefault();
      finish(null);
    });
    document.body.append(picker);
    picker.showModal();
    buttons[0].focus();
  });
}

let lastPrompt = null;
export function stopAudio() {
  lastPrompt = null;
  stopSpeech();
}

const wordClip = (word) => ({ file: `word-${word}`, text: word });
function clipsFor(level, question) {
  const prompts = [
    { file: 'begin', text: 'Welk plaatje begint met deze klank?' },
    { file: 'rhyme', text: 'Wat rijmt er op' },
    { file: 'missing', text: 'Welke letter of klank ontbreekt in het woord' },
    { file: 'build', text: 'Maak het woord' }
  ];
  return [
    prompts[level - 1],
    level === 1 ? { file: `sound-${question.onset}`, text: null } : wordClip(question.picture.word)
  ];
}

function optionMarkup(options, pictures, hint) {
  return options
    .map(
      (option, i) =>
        `<div class="words-option ${hint === i ? 'words-hint' : ''}"><button type="button" class="words-answer secondary" data-word-answer="${i}" data-game-control="word-answer-${i}" aria-label="${esc(pictures ? option.word : option)}${hint === i ? ', hint' : ''}">${pictures ? `<span aria-hidden="true">${esc(option.icon)}</span>` : esc(option)}</button>${pictures ? `<button type="button" class="words-listen secondary" data-word-listen="${i}" aria-label="Luister naar ${esc(option.word)}">${icon('volume')}</button>` : ''}</div>`
    )
    .join('');
}

export function mount(root, board, move, sound) {
  const { level, question, completed, total, feedback } = board;
  const pictures = level <= 2;
  const prompt = clipsFor(level, question);
  const title = levels[level - 1].title;
  let pending = false;
  let retryIndex = null;
  let disposed = false;
  root.innerHTML = `<div class="words-progress" role="status" aria-label="${completed} van ${total} opdrachten goed"><strong>${completed} van ${total}</strong><div class="words-stars" aria-hidden="true">${Array.from({ length: total }, (_, i) => `<span class="${i < completed ? 'filled' : ''}">${i < completed ? '★' : '☆'}</span>`).join('')}</div></div><div class="words-prompt"><h3>${title}</h3><div class="words-target" ${level === 1 ? '' : `role="img" aria-label="${esc(question.picture.word)}"`}>${level === 1 ? esc(question.onset) : esc(question.picture.icon)}</div><button type="button" class="secondary words-replay" data-game-control="word-replay" aria-label="Beluister de opdracht">${icon('volume')} <span>Luister</span></button></div>${question.slots ? `<div class="words-slots" aria-label="Woord invullen">${question.slots.map((part, i) => `<span class="${part !== null ? 'filled' : ''} ${i === question.active_slot ? 'selected' : ''}" aria-label="${part === null ? 'Leeg vakje' : esc(part)}">${part === null ? '–' : esc(part)}</span>`).join('')}</div>` : ''}<div class="words-options ${pictures ? 'picture-options' : 'letter-options'}" role="group" aria-label="Antwoorden">${optionMarkup(question.options, pictures, question.hint)}</div><p class="words-feedback" role="status" data-feedback="${feedback}">${feedback === 'mistake' ? (question.hint !== undefined ? '💡 Kijk naar de hint!' : 'Probeer het nog eens!') : feedback === 'correct' ? 'Goed gedaan!' : ''}</p><p class="words-audio-notice muted" role="status"></p>`;
  const answers = [...root.querySelectorAll('[data-word-answer]')];
  const listen = [...root.querySelectorAll('[data-word-listen]')];
  const replay = root.querySelector('.words-replay');
  const notice = (message) => {
    if (!disposed) root.querySelector('.words-audio-notice').textContent = message;
  };
  function announce(clips, append = false) {
    if (!sound()) {
      if (!append) notice('Zet geluid aan om te luisteren.');
      return;
    }
    notice('');
    speak(clips, notice, append);
  }
  replay.onclick = () => announce(prompt);
  listen.forEach((button, i) => {
    button.onclick = () => announce([wordClip(question.options[i].word)]);
  });
  const key = `${level}:${completed}`;
  if (key !== lastPrompt) {
    lastPrompt = key;
    announce(prompt, true);
  }
  function update() {
    answers.forEach((button, i) => {
      button.disabled = pending || (retryIndex !== null && retryIndex !== i);
    });
  }
  answers.forEach((button, i) => {
    button.onclick = async () => {
      if (pending || (retryIndex !== null && retryIndex !== i)) return;
      if (pictures && retryIndex === null) announce([wordClip(question.options[i].word)]);
      pending = true;
      update();
      const result = await move(i);
      if (result?.status === 'active' && sound() && !pictures) {
        playNotes(result.board.feedback === 'correct' ? [659.25, 830.61] : [392, 330]);
      }
      if (disposed) return;
      pending = false;
      retryIndex = result === 'retry' ? i : null;
      update();
    };
  });
  return () => {
    disposed = true;
  };
}
