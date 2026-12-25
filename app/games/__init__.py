"""Game registry. Engines own rules; services own purchases and session lifecycle."""

from . import differences, maze, memory, orchestra, splits, words

GAMES = {
    "memory": memory,
    "orchestra": orchestra,
    "maze": maze,
    "splits": splits,
    "differences": differences,
    "words": words,
}
SESSION_SECONDS = 180
