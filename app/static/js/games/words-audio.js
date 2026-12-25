/** Local WAVs are generated when the image is built. Only local Dutch device voices
 * are allowed as a fallback for a checkout without generated files. */
let media = null;
let utterance = null;
let queue = [];
let generation = 0;
let report = () => {};

function advance(token) {
  if (token !== generation || !queue.length) return;
  const { file, text } = queue.shift();
  const element = new Audio(`/static/audio/words/${file}.wav`);
  media = element;
  let handled = false;
  let fallingBack = false;
  const finish = () => {
    if (token !== generation || handled) return;
    handled = true;
    media = null;
    utterance = null;
    advance(token);
  };
  const fallback = () => {
    if (token !== generation || handled || fallingBack) return;
    fallingBack = true;
    const voice = window.speechSynthesis
      ?.getVoices()
      .find((candidate) => candidate.localService && /^nl([-_]|$)/i.test(candidate.lang));
    // Never let a browser read an isolated letter as its alphabet name.
    if (!voice || !text || !window.SpeechSynthesisUtterance) {
      report('Het geluid is niet beschikbaar. Gebruik de plaatjes en letters.');
      finish();
      return;
    }
    element.onended = element.onerror = null;
    media = null;
    const speech = new SpeechSynthesisUtterance(text);
    speech.voice = voice;
    speech.lang = voice.lang;
    speech.rate = 0.8;
    utterance = speech;
    speech.onend = finish;
    speech.onerror = () => {
      if (token === generation) report('Het geluid kon niet worden afgespeeld.');
      finish();
    };
    window.speechSynthesis.speak(speech);
  };
  element.onended = finish;
  element.onerror = fallback;
  element.volume = 0.9;
  try {
    element.play()?.catch((error) => {
      if (token !== generation || handled) return;
      if (error.name === 'NotAllowedError') {
        report('Tik op de luidspreker om te luisteren.');
        finish();
      } else {
        fallback();
      }
    });
  } catch {
    fallback();
  }
}

export function stopSpeech() {
  generation++;
  queue = [];
  if (media) {
    media.onended = media.onerror = null;
    media.pause();
    media = null;
  }
  if (utterance) {
    window.speechSynthesis?.cancel();
    utterance = null;
  }
}

export function speak(clips, onNotice, append = false) {
  if (!append) stopSpeech();
  report = onNotice;
  queue.push(...clips);
  if (!media && !utterance) advance(generation);
}
