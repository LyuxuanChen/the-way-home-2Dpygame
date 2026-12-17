"""Checkpoints preserve branches and fail without replacing a running session."""

import json
import os
from pathlib import Path
import tempfile
import unittest
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from game.app import Game
from game.session import Adventure
from game.world import SIZE


class CheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode(SIZE)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "checkpoint.json"

    def test_signature_fade_inventory_and_dialogue_round_trip(self):
        game = Game("past", save_path=self.path)
        game.world.enter("preparation", (660, 585))
        game.state.fade = 36
        game.state.david_ready = game.state.cosign = True
        game.state.add_note("david_cosign")
        game.past.show("cosign")
        self.assertTrue(game.checkpoint())
        restored = Game(save_path=self.path)
        self.assertTrue(restored.load_checkpoint())
        self.assertEqual(restored.world.room_id, "preparation")
        self.assertEqual(tuple(restored.world.player.position), (660, 585))
        self.assertEqual(restored.mode, "past_cosign")
        self.assertEqual(restored.state.fade, 36)
        self.assertTrue(restored.state.cosign)
        self.assertEqual(restored.state.inventory[-1], "personal_photo")
        self.assertFalse(self.path.with_suffix(".tmp").exists())

    def test_bad_or_missing_saves_leave_live_state_unchanged(self):
        game = Game(save_path=self.path)
        state = game.state
        self.assertFalse(game.load_checkpoint())
        for content in ("not json", '{"version": 999}', '{"version": 1, "state": {}}'):
            self.path.write_text(content)
            self.assertFalse(game.load_checkpoint())
            self.assertIs(game.state, state)
            self.assertEqual(game.world.room_id, "lobby")
        self.assertTrue(game.checkpoint())
        data = json.loads(self.path.read_text())
        data["position"] = [0, 0]
        self.path.write_text(json.dumps(data))
        self.assertFalse(game.load_checkpoint())
        self.assertIs(game.state, state)

    def test_old_checkpoint_on_david_loads_at_a_clear_position(self):
        game = Game("past", save_path=self.path)
        game.world.enter("hall")
        game.mode = "world"
        game.world.player.position.update(830, 555)
        self.assertTrue(game.checkpoint())
        restored = Game(save_path=self.path)
        self.assertTrue(restored.load_checkpoint())
        self.assertEqual(restored.world.room_id, "hall")
        self.assertEqual(tuple(restored.world.player.position), (830, 573))

    def test_f9_continues_from_prologue_without_restarting_it(self):
        game = Game("past", save_path=self.path)
        game.mode = "world"
        game.state.fade = 24
        game.checkpoint()
        session = Adventure(save_path=self.path)
        self.assertEqual(session.phase, "prologue")
        session.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F9))
        self.assertEqual(session.phase, "game")
        self.assertEqual(session.game.world.room_id, "past_lobby")
        self.assertEqual(session.game.state.fade, 24)
        session.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F9))
        self.assertEqual(session.phase, "game")

    def test_transition_and_scan_do_not_replace_last_checkpoint(self):
        game = Game(save_path=self.path)
        game.checkpoint()
        before = self.path.read_bytes()
        for mode in ("scan", "transition"):
            game.mode = mode
            self.assertFalse(game.checkpoint())
            self.assertEqual(self.path.read_bytes(), before)

    def test_ending_checkpoint_reopens_the_same_ending(self):
        game = Game("past", save_path=self.path)
        game.state.end("B")
        game.past.show_ending()
        restored = Game(save_path=self.path)
        self.assertTrue(restored.load_checkpoint())
        self.assertEqual(restored.mode, "past_ending")
        self.assertEqual(restored.state.ending, "B")
        self.assertFalse(restored.past.ending_playing)
        restored.draw(pygame.Surface(SIZE))
        restored.open_inventory()
        self.assertTrue(restored.checkpoint())
        self.assertTrue(restored.load_checkpoint())
        self.assertEqual(restored.mode, "inventory")
        restored.close()
        self.assertEqual(restored.mode, "past_ending")
        self.assertIsNotNone(restored.past.ending_picture)


if __name__ == "__main__":
    unittest.main()
