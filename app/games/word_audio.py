"""Prepare offline Dutch speech clips, preferring imported Marleen recordings.

Import ElevenLabs speech once on the development machine with ffmpeg. Docker
then copies the recorded WAVs and derives clear, repeated onset sounds from
those recordings. eSpeak NG is only used when the voice pack is absent.
No network or speech service is used at play time.
"""

import argparse
import json
import math
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

from .word_catalog import BEGIN_WORDS, PICTURES

PROMPTS = {
    "begin": "Welk plaatje begint met de klank",
    "rhyme": "Wat rijmt er op",
    "missing": "Welke letter of klank ontbreekt in het woord",
    "build": "Maak het woord",
}
MARLEEN_SOURCE = Path(__file__).with_name("marleen_audio")
MARLEEN_ALIGNMENT = Path(__file__).with_name("marleen_alignment.json")
SAMPLE_RATE = 24000

# Millisecond windows identified in the shipped Marleen WAVs by inspecting
# their waveforms and spectrograms. Keep the consonant release and a little
# of the vowel transition for stops: a bare burst is very hard to recognize.
# These are phonetic cues, not spoken alphabet names or full answer words.
ONSET_WINDOWS = {
    "b": ("bus", 55, 116),
    "d": ("doos", 95, 158),
    "f": ("fiets", 55, 152),
    "h": ("haan", 125, 195),
    "k": ("kus", 100, 158),
    "l": ("lamp", 49, 109),
    "m": ("muis", 50, 110),
    "n": ("noot", 55, 140),
    "p": ("pet", 176, 230),
    "r": ("ring", 96, 176),
    "s": ("sok", 90, 224),
    "t": ("taart", 111, 170),
    "v": ("vis", 53, 143),
    "z": ("zon", 120, 210),
}


def spoken_recordings():
    return {**{f"word-{word}": word for word in PICTURES}, **PROMPTS}


def recordings():
    clips = spoken_recordings()
    # eSpeak phoneme input bypasses spelling out letter names.
    clips.update({f"sound-{onset}": f"[[{onset}]]" for onset in BEGIN_WORDS})
    return clips


def validate_wav(path):
    with wave.open(str(path)) as clip:
        if clip.getnframes() == 0 or clip.getsampwidth() != 2 or clip.getnchannels() != 1:
            raise ValueError(f"Empty or invalid Dutch speech clip: {path.name}")


def validate_voice_pack(directory):
    for name in spoken_recordings():
        validate_wav(directory / f"{name}.wav")


def split_recording(decoded, alignment, output):
    """Split at the provided word boundaries, retaining only nearby silence."""
    with wave.open(str(decoded)) as clip:
        if clip.getnchannels() != 1 or clip.getsampwidth() != 2:
            raise ValueError("Expected mono 16-bit voice recording")
        rate = clip.getframerate()
        total = clip.getnframes()
        if abs(total / rate - alignment["duration_seconds"]) > 0.15:
            raise ValueError("Recording duration does not match the ElevenLabs source")
        pcm = clip.readframes(total)
    clips = sorted(alignment["clips"].items(), key=lambda item: item[1]["start"])
    for index, (name, bounds) in enumerate(clips):
        start, end = bounds["start"], bounds["end"]
        previous_end = clips[index - 1][1]["end"] if index else 0
        next_start = clips[index + 1][1]["start"] if index + 1 < len(clips) else total / rate
        if not (0 <= previous_end <= start < end <= next_start + 0.001):
            raise ValueError(f"Invalid or overlapping speech boundaries: {name}")
        # Short safety margins cannot extend into an adjacent word.
        left = max(0, start - min(0.08, (start - previous_end) / 2))
        right = min(total / rate, end + min(0.08, max(0, next_start - end) / 2))
        frames = pcm[round(left * rate) * 2 : round(right * rate) * 2]
        if not frames:
            raise ValueError(f"Empty speech fragment: {name}")
        with wave.open(str(output / f"{name}.wav"), "wb") as clip:
            clip.setnchannels(1)
            clip.setsampwidth(2)
            clip.setframerate(rate)
            clip.writeframes(b"\0\0" * (rate // 20) + frames + b"\0\0" * (rate // 10))


def import_marleen(master, begin, destination=MARLEEN_SOURCE):
    """Convert the two approved source recordings to a complete local voice pack."""
    manifest = json.loads(MARLEEN_ALIGNMENT.read_text(encoding="utf-8"))
    sources = manifest["sources"]
    names = [name for source in sources.values() for name in source["clips"]]
    if len(names) != len(set(names)) or set(names) != set(spoken_recordings()):
        raise ValueError("Marleen alignment does not cover the current catalog")
    if destination.exists():
        raise FileExistsError(f"Voice pack already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        root = Path(temp)
        output = root / "clips"
        output.mkdir()
        for name, file in (("master", master), ("begin", begin)):
            decoded = root / f"{name}.wav"
            subprocess.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-i",
                    str(file),
                    "-ac",
                    "1",
                    "-ar",
                    str(SAMPLE_RATE),
                    "-c:a",
                    "pcm_s16le",
                    str(decoded),
                ],
                check=True,
            )
            split_recording(decoded, sources[name], output)
        validate_voice_pack(output)
        output.rename(destination)


def write_onset(source, target, onset):
    """Render two audible repetitions of a real Dutch consonant, with a pause."""
    word, start_ms, end_ms = ONSET_WINDOWS[onset]
    with wave.open(str(source / f"word-{word}.wav")) as clip:
        rate = clip.getframerate()
        start = round(start_ms * rate / 1000)
        end = round(end_ms * rate / 1000)
        if not (0 <= start < end <= clip.getnframes()):
            raise ValueError(f"Invalid Marleen onset window: {onset}")
        clip.setpos(start)
        samples = struct.unpack(f"<{end - start}h", clip.readframes(end - start))

    peak = max(map(abs, samples))
    rms = math.sqrt(sum(sample * sample for sample in samples) / len(samples))
    if not rms:
        raise ValueError(f"Silent Marleen onset: {onset}")

    # Bring even soft fricatives to an audible level without clipping loud
    # stops. A 5 ms fade avoids clicks at the manually selected boundaries.
    gain = min(3200 / rms, 26000 / peak)
    fade = max(1, round(rate * 0.005))
    normalized = [
        round(sample * gain * min(1, i / fade, (len(samples) - 1 - i) / fade))
        for i, sample in enumerate(samples)
    ]
    sound = struct.pack(f"<{len(normalized)}h", *normalized)
    silence = b"\0\0"
    with wave.open(str(target), "wb") as clip:
        clip.setnchannels(1)
        clip.setsampwidth(2)
        clip.setframerate(rate)
        clip.writeframes(
            silence * (rate // 10)
            + sound
            + silence * (rate * 3 // 10)
            + sound
            + silence * (rate // 5)
        )


def copy_voice_pack(source, directory):
    validate_voice_pack(source)
    directory.mkdir(parents=True, exist_ok=True)
    for name in spoken_recordings():
        shutil.copyfile(source / f"{name}.wav", directory / f"{name}.wav")
    for onset in BEGIN_WORDS:
        write_onset(source, directory / f"sound-{onset}.wav", onset)


def generate(directory, source=MARLEEN_SOURCE):
    directory.mkdir(parents=True, exist_ok=True)
    use_marleen = source.is_dir()
    if use_marleen:
        copy_voice_pack(source, directory)
    for name, speech in recordings().items():
        target = directory / f"{name}.wav"
        if not use_marleen:
            subprocess.run(
                ["espeak-ng", "-v", "nl", "-s", "130", "-w", str(target), speech],
                check=True,
            )
        validate_wav(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("app/static/audio/words"))
    parser.add_argument("--import-marleen", nargs=2, type=Path, metavar=("MASTER", "BEGIN"))
    args = parser.parse_args()
    if args.import_marleen:
        import_marleen(*args.import_marleen)
        copy_voice_pack(MARLEEN_SOURCE, args.output)
    else:
        generate(args.output)
