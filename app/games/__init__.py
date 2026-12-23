"""Game registry. Engines own rules; services own purchases and session lifecycle."""

from . import maze, memory, orchestra, splits

GAMES = {"memory": memory, "orchestra": orchestra, "maze": maze, "splits": splits}
SESSION_SECONDS = 180
