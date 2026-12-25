import assert from 'node:assert/strict';
import { test } from 'node:test';
import { speak, stopSpeech } from '../../app/static/js/games/words-audio.js';

test('local word clips play in order, and muting discards queued prompts', () => {
  const started = [];
  const players = [];
  globalThis.Audio = class {
    constructor(src) {
      this.src = src;
      players.push(this);
    }
    play() {
      started.push(this.src);
      return Promise.resolve();
    }
    pause() {
      this.paused = true;
    }
  };
  const notices = [];
  const notice = (message) => notices.push(message);
  speak([{ file: 'word-kat', text: 'kat' }], notice);
  speak([{ file: 'rhyme' }, { file: 'word-muis' }], notice, true);
  assert.deepEqual(started, ['/static/audio/words/word-kat.wav']);
  players[0].onended();
  assert.equal(started.at(-1), '/static/audio/words/rhyme.wav');
  const stale = players[1].onended;
  stopSpeech();
  assert.equal(players[1].paused, true);
  stale();
  assert.equal(started.length, 2);
  assert.deepEqual(notices, []);
  delete globalThis.Audio;
});

test('missing file uses only a local Dutch voice, never a letter name', async () => {
  const spoken = [];
  let speech;
  globalThis.Audio = class {
    play() {
      return Promise.reject(new Error('missing local recording'));
    }
    pause() {}
  };
  globalThis.window = {
    speechSynthesis: {
      getVoices: () => [
        { localService: false, lang: 'nl-NL' },
        { localService: true, lang: 'en-US' },
        { localService: true, lang: 'nl-NL' }
      ],
      speak: (value) => {
        spoken.push(value.text);
        speech = value;
      },
      cancel() {}
    },
    SpeechSynthesisUtterance: class {}
  };
  globalThis.SpeechSynthesisUtterance = class {
    constructor(text) {
      this.text = text;
    }
  };
  const notices = [];
  speak(
    [{ file: 'word-maan', text: 'maan' }, { file: 'sound-m', text: null }],
    (message) => notices.push(message)
  );
  await new Promise((resolve) => setImmediate(resolve));
  assert.deepEqual(spoken, ['maan']);
  assert.equal(speech.voice.localService, true);
  speech.onend();
  await new Promise((resolve) => setImmediate(resolve));
  assert.deepEqual(spoken, ['maan']);
  assert.equal(notices.length, 1);
  stopSpeech();
  delete globalThis.Audio;
  delete globalThis.window;
  delete globalThis.SpeechSynthesisUtterance;
});
