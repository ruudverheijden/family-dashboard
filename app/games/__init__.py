"""Game registry. Engines own rules; services own purchases and session lifecycle."""

from . import differences, maze, memory, orchestra, splits

GAMES = {
    "memory": memory,
    "orchestra": orchestra,
    "maze": maze,
    "splits": splits,
    "differences": differences,
}
SESSION_SECONDS = 180
