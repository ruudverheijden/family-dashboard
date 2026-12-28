"""Marleen imports are complete and do not replace phonemes with letter names."""

import json
import shutil
import struct
import wave
from pathlib import Path

import pytest

from app.games import word_audio


def write_wav(path, data, rate=1000):
    with wave.open(str(path), "wb") as clip:
        clip.setnchannels(1)
        clip.setsampwidth(2)
        clip.setframerate(rate)
        clip.writeframes(data)


def test_marleen_alignment_matches_catalog():
    manifest = json.loads(word_audio.MARLEEN_ALIGNMENT.read_text())
    names = []
    for source in manifest["sources"].values():
        previous_end = 0
        for name, bounds in source["clips"].items():
            assert previous_end <= bounds["start"] < bounds["end"] <= source["duration_seconds"]
            names.append(name)
            previous_end = bounds["end"]
    assert len(names) == len(set(names))
    assert set(names) == set(word_audio.spoken_recordings())


def test_shipped_marleen_voice_pack_is_complete_and_audible():
    paths = list(word_audio.MARLEEN_SOURCE.glob("*.wav"))
    assert {path.stem for path in paths} == set(word_audio.spoken_recordings())
    word_audio.validate_voice_pack(word_audio.MARLEEN_SOURCE)
    for path in paths:
        with wave.open(str(path)) as clip:
            assert clip.getframerate() == word_audio.SAMPLE_RATE
            assert any(clip.readframes(clip.getnframes())), path.name


def test_split_keeps_neighbouring_words_out(tmp_path):
    decoded = tmp_path / "source.wav"
    first, second = b"\x01\x00", b"\x02\x00"
    write_wav(decoded, first * 400 + b"\0\0" * 200 + second * 400)
    alignment = {
        "duration_seconds": 1,
        "clips": {"word-a": {"start": 0, "end": 0.4}, "word-b": {"start": 0.6, "end": 1}},
    }
    word_audio.split_recording(decoded, alignment, tmp_path)
    for name, expected, other in (("word-a", first, second), ("word-b", second, first)):
        with wave.open(str(tmp_path / f"{name}.wav")) as clip:
            data = clip.readframes(clip.getnframes())
        assert data[::2].count(expected[0]) == 400
        assert other[0] not in data[::2]
    alignment["duration_seconds"] = 2
    with pytest.raises(ValueError, match="duration"):
        word_audio.split_recording(decoded, alignment, tmp_path)


def test_generated_voice_pack_uses_marleen_for_words_and_all_onsets(tmp_path, monkeypatch):
    source = tmp_path / "marleen"
    shutil.copytree(word_audio.MARLEEN_SOURCE, source)

    def unexpected_synthesis(*args, **kwargs):
        pytest.fail("The complete Marleen voice pack must not use a synthetic voice")

    monkeypatch.setattr(word_audio.subprocess, "run", unexpected_synthesis)
    output = tmp_path / "output"
    word_audio.generate(output, source)
    assert {path.stem for path in output.glob("*.wav")} == set(word_audio.recordings())
    for name in word_audio.spoken_recordings():
        assert (output / f"{name}.wav").read_bytes() == (source / f"{name}.wav").read_bytes()

    assert set(word_audio.ONSET_WINDOWS) == set(word_audio.BEGIN_WORDS)
    for onset, (word, start, end) in word_audio.ONSET_WINDOWS.items():
        assert word in word_audio.BEGIN_WORDS[onset]
        with wave.open(str(output / f"sound-{onset}.wav")) as clip:
            rate = clip.getframerate()
            assert rate == word_audio.SAMPLE_RATE
            frames = clip.getnframes()
            samples = struct.unpack(f"<{frames}h", clip.readframes(frames))
        length = round(end * rate / 1000) - round(start * rate / 1000)
        first = rate // 10
        second = first + length + rate * 3 // 10
        sound = samples[first : first + length]
        assert sound == samples[second : second + length]
        assert 8000 <= max(map(abs, sound)) <= 26000
        assert sound[0] == sound[-1] == 0
        assert not any(samples[:first])
        assert not any(samples[first + length : second])
        assert not any(samples[second + length :])
        assert frames >= rate * 0.7

    (source / "begin.wav").unlink()
    with pytest.raises(FileNotFoundError):
        word_audio.generate(output, source)


def test_missing_voice_pack_retains_phonetic_espeak_fallback(tmp_path, monkeypatch):
    generated = []

    def synthesize(args, *, check):
        assert check
        path = Path(args[args.index("-w") + 1])
        generated.append((path.stem, args[-1]))
        write_wav(path, b"\x02\x00" * 100)

    monkeypatch.setattr(word_audio.subprocess, "run", synthesize)
    word_audio.generate(tmp_path / "output", tmp_path / "absent")
    assert dict(generated) == word_audio.recordings()
