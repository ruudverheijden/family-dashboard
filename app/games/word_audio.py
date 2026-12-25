"""Generate offline Dutch speech clips once, at image build time or locally.

Requires eSpeak NG (Dutch voice). No network or speech service is used at play time.
"""

import argparse
import subprocess
import wave
from pathlib import Path

from .word_catalog import BEGIN_WORDS, PICTURES

PROMPTS = {
    "begin": "Welk plaatje begint met de klank",
    "rhyme": "Wat rijmt er op",
    "missing": "Welke letter of klank ontbreekt in het woord",
    "build": "Maak het woord",
}


def recordings():
    clips = {f"word-{word}": word for word in PICTURES}
    clips.update(PROMPTS)
    # eSpeak phoneme input bypasses spelling out letter names.
    clips.update({f"sound-{onset}": f"[[{onset}]]" for onset in BEGIN_WORDS})
    return clips


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    for name, speech in recordings().items():
        target = directory / f"{name}.wav"
        subprocess.run(
            ["espeak-ng", "-v", "nl", "-s", "130", "-w", str(target), speech],
            check=True,
        )
        with wave.open(str(target)) as clip:
            if clip.getnframes() == 0 or clip.getsampwidth() != 2:
                raise ValueError(f"Empty or invalid Dutch speech clip: {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("app/static/audio/words"))
    generate(parser.parse_args().output)
