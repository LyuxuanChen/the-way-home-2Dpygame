"""Profile progress stays earned when a run is restarted or a checkpoint loaded."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from game.app import Game
from game.progress import Progress
from game.savegame import write_checkpoint
from game.world import SIZE


class ProgressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode(SIZE)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.save_dir = Path(directory.name)

    def test_distinct_endings_and_unlocks_merge_across_sessions(self):
        first = Progress(self.save_dir)
        second = Progress(self.save_dir)
        self.assertEqual(first.record("A"), ["A Story Told"])
        self.assertFalse(first.record("A"))
        first.record("power")
        second.record("B")
        self.assertEqual(second.endings, {"A", "B"})
        self.assertEqual(second.record("C"), ["Different Paths"])
        second.record("D")
        self.assertEqual(second.record("E"), ["Every Timeline"])
        reopened = Progress(self.save_dir)
        self.assertEqual(reopened.endings, set("ABCDE"))
        self.assertEqual(reopened.achievements, {"power", "first_ending", "three_endings", "all_endings"})

    def test_old_ending_checkpoint_is_counted_without_unlocking_skipped_milestones(self):
        old_game = Game("past")
        old_game.state.end("C")
        old_game.past.show_ending(animate=False)
        write_checkpoint(old_game, self.save_dir / "checkpoint-past.json")
        profile = Progress(self.save_dir)
        self.assertEqual(profile.endings, {"C"})
        self.assertEqual(profile.achievements, {"first_ending"})

    def test_epilogue_page_and_restart_keep_the_collection(self):
        slot = self.save_dir / "checkpoint-past.json"
        game = Game("past", save_path=slot)
        game.past.end("B")
        game.past.finish_ending_animation()
        game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_3))
        self.assertEqual(game.mode, "progress")
        self.assertFalse(game.checkpoint())
        game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertEqual(game.mode, "past_ending")
        game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
        self.assertFalse(game.state.ending)
        self.assertTrue(game.load_checkpoint())
        self.assertFalse(game.state.ending)
        self.assertEqual(Game(save_path=slot).progress.endings, {"B"})
