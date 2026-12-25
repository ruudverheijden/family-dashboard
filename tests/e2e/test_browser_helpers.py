"""Test the audio test double against a real browser, including document reload."""

import pytest
from browser_helpers import expect_audio, install_audio_probe


def test_audio_probe_counts_first_context_and_resets_on_reload(dashboard):
    page = dashboard
    install_audio_probe(page)
    page.evaluate("""async () => {
      const audio = new AudioContext();
      audio.createOscillator().start();
      await audio.decodeAudioData(new ArrayBuffer(16));
      audio.createBufferSource().start();
    }""")
    expect_audio(page, "contexts", 1)
    expect_audio(page, "tones", 1)
    expect_audio(page, "playbacks", 1)
    expect_audio(page, "decoded-bytes", 16)
    page.reload()
    expect_audio(page, "contexts", 0)
    expect_audio(page, "tones", 0)
    expect_audio(page, "playbacks", 0)
    expect_audio(page, "decoded-bytes", 0)


@pytest.mark.skip_browser("firefox")
def test_native_web_audio_schedules_tone_without_playback_hardware(dashboard):
    page = dashboard
    # Do not replace the real Web Audio implementation in this separate probe.
    # Scheduling an oscillator is not a claim that the runner emits audible sound.
    result = page.evaluate("""async () => {
      const audio = new AudioContext();
      try {
        const oscillator = audio.createOscillator();
        const gain = audio.createGain();
        oscillator.frequency.value = 660;
        oscillator.frequency.setValueAtTime(660, audio.currentTime);
        gain.gain.setValueAtTime(0.001, audio.currentTime);
        oscillator.connect(gain).connect(audio.destination);
        oscillator.start(audio.currentTime);
        oscillator.stop(audio.currentTime + 0.02);
        return oscillator.frequency.value;
      } finally { await audio.close(); }
    }""")
    assert result == 660
