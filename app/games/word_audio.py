"""Prepare offline Dutch speech clips, preferring imported Marleen recordings.

Import ElevenLabs speech once on the development machine with ffmpeg. Docker
then copies the recorded WAVs and uses eSpeak NG only for missing voice packs
or isolated phonemes. No network or speech service is used at play time.
"""

import argparse
import json
import shutil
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


def copy_voice_pack(source, directory):
    validate_voice_pack(source)
    directory.mkdir(parents=True, exist_ok=True)
    for name in spoken_recordings():
        shutil.copyfile(source / f"{name}.wav", directory / f"{name}.wav")


def generate(directory, source=MARLEEN_SOURCE):
    directory.mkdir(parents=True, exist_ok=True)
    use_marleen = source.is_dir()
    if use_marleen:
        copy_voice_pack(source, directory)
    spoken = spoken_recordings()
    for name, speech in recordings().items():
        target = directory / f"{name}.wav"
        if not (use_marleen and name in spoken):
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
