"""Deterministic browser-only audio and clock helpers (no production changes)."""

from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect

AUDIO_PROBE = """
(() => {
  const counts = {contexts: 0, tones: 0, playbacks: 0, decodedBytes: 0, tonePeak: 0};
  const sync = () => {
    if (!document.documentElement) return;
    for (const [key, count] of Object.entries(counts)) {
      document.documentElement.dataset['testAudio' + key[0].toUpperCase() + key.slice(1)] = String(count);
    }
  };
  const increment = (key, count = 1) => { counts[key] += count; sync(); };
  document.addEventListener('DOMContentLoaded', sync, {once: true});
  sync();
  window.AudioContext = window.webkitAudioContext = class {
    state = 'running';
    currentTime = 0;
    destination = {};
    constructor() { increment('contexts'); }
    async resume() { this.state = 'running'; }
    async close() { this.state = 'closed'; }
    async decodeAudioData(bytes) {
      if (!bytes.byteLength) throw new Error('Empty recording');
      increment('decodedBytes', bytes.byteLength);
      return {};
    }
    createBufferSource() {
      return { buffer: null, connect() { return this; }, start() { increment('playbacks'); }, stop() {} };
    }
    createOscillator() {
      return { frequency: {setValueAtTime() {}}, connect() { return this; },
        start() { increment('tones'); }, stop() {} };
    }
    createGain() {
      return { gain: {setValueAtTime() {}, exponentialRampToValueAtTime(value) {
        counts.tonePeak = Math.max(counts.tonePeak, value);
        sync();
      }}, connect() { return this; } };
    }
  };
})();
"""


def install_audio_probe(page, *, reload=True):
    """Install before app initialization and the first gesture, including future reloads."""
    page.add_init_script(AUDIO_PROBE)
    if reload:
        page.reload()
        expect(page.locator("html")).to_have_attribute("data-test-audio-contexts", "0")


def expect_audio(page, metric, value):
    # Locator assertions work under Firefox CSP and wait for async playback.
    expect(page.locator("html")).to_have_attribute(f"data-test-audio-{metric}", str(value))


def audio_count(page, metric):
    return int(page.locator("html").get_attribute(f"data-test-audio-{metric}"))


def pause_clock(page, *, install=True):
    """Pause automatic dismissal before the triggering action; advance explicitly in tests."""
    if install:
        page.clock.install()
    page.clock.pause_at(datetime.now(timezone.utc) + timedelta(seconds=1))
