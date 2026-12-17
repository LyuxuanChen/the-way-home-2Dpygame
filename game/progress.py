"""Endings and achievements shared by every chapter and checkpoint slot."""

from contextlib import closing
import sqlite3

from .savegame import read_checkpoint
from .story import ENDINGS

ACHIEVEMENTS = {
    "power": ("First Light", "Restore power to the ruined base."),
    "diary": ("Field Researcher", "Recover David's diary from the ruins."),
    "crossing": ("Across Time", "Step through the Rewinder into the past."),
    "cosign": ("Two Signatures", "Earn David's co-signature."),
    "coolant": ("Maintenance Access", "Unlock the coolant room."),
    "first_ending": ("A Story Told", "Reach an ending."),
    "three_endings": ("Different Paths", "Discover three distinct endings."),
    "all_endings": ("Every Timeline", "Discover all five endings."),
}
ENDING_GOALS = {"first_ending": 1, "three_endings": 3, "all_endings": len(ENDINGS)}
EVENTS = ENDINGS.keys() | (ACHIEVEMENTS.keys() - ENDING_GOALS.keys())
CHECKPOINTS = ("checkpoint.json", "checkpoint-lobby.json", "checkpoint-ruins.json", "checkpoint-past.json")


class Progress:
    def __init__(self, save_dir=None):
        self.path = save_dir / "progress.sqlite3" if save_dir is not None else None
        self.events = set()
        self.write_failed = False
        if save_dir is not None:
            for name in CHECKPOINTS:
                try:
                    _, state = read_checkpoint(save_dir / name)
                except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
                    continue
                if state.ending:
                    self.events.add(state.ending)
            self.sync()

    @property
    def endings(self):
        return self.events & ENDINGS.keys()

    @property
    def achievements(self):
        count = len(self.endings)
        return (self.events & ACHIEVEMENTS.keys()) | {
            key for key, required in ENDING_GOALS.items() if count >= required
        }

    def record(self, event):
        if event not in EVENTS:
            raise ValueError(f"Unknown progress event: {event}")
        before = self.achievements
        if event not in self.events or self.write_failed:
            self.events.add(event)
            self.sync()
        unlocked = self.achievements - before
        return [title for key, (title, _) in ACHIEVEMENTS.items() if key in unlocked]

    def sync(self):
        if self.path is None:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(self.path, timeout=0.25)) as connection, connection:
                connection.execute("CREATE TABLE IF NOT EXISTS events (event TEXT PRIMARY KEY)")
                connection.executemany("INSERT OR IGNORE INTO events VALUES (?)", ((event,) for event in self.events))
                stored = {event for (event,) in connection.execute("SELECT event FROM events")}
        except (OSError, sqlite3.Error):
            # Keep earned progress in memory and retry on the next event or page open.
            self.write_failed = True
        else:
            self.events.update(stored & EVENTS)
            self.write_failed = False
