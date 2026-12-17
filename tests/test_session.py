"""Connected entry point, live cutscene motion, and continuous chapter progression."""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import pygame

from game.session import Adventure
from game.intro_samples import ART_RECT
from game.world import SIZE
from test_ruins import walk_to


class ConnectedAdventureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode(SIZE)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.session = Adventure()
        self.canvas = pygame.Surface(SIZE)

    def key(self, key, text=""):
        self.session.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=text, repeat=False))

    def arrive(self):
        self.key(pygame.K_ESCAPE)
        self.session.update((0, 0), self.session.ARRIVAL_DURATION)
        self.assertEqual(self.session.phase, "game")

    def test_start_menu_can_open_the_prologue_or_jump_to_the_past(self):
        self.session = Adventure(show_start_menu=True)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.session.phase, "prologue")
        self.assertFalse(self.session.game.state.power)

        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        full_slot = Path(directory.name) / "checkpoint.json"
        self.session = Adventure(save_path=full_slot, show_start_menu=True)
        progress = self.session.game.progress
        self.key(pygame.K_F6)
        self.assertEqual(self.session.game.mode, "progress")
        self.session.draw(self.canvas)
        self.assertEqual(set(self.session.game.ui.buttons), {"close"})
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.session.phase, "start_menu")
        self.session.draw(self.canvas)
        rect, _ = self.session.game.ui.buttons["start_1"]
        # The game is drawn at half size with horizontal letterboxing.
        clicked = (rect.centerx // 2 + 80, rect.centery // 2)
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=clicked)
        self.session.handle_event(event, window_size=(800, 360))
        self.assertEqual(self.session.phase, "game")
        self.assertEqual(self.session.game.world.room_id, "past_lobby")
        self.assertEqual(self.session.game.mode, "past_arrival")
        self.assertTrue(self.session.game.state.calibrated)
        self.assertFalse(self.session.game.state.david_ready)
        self.assertEqual(self.session.game.state.fade, 0)
        self.assertEqual(self.session.game.save_path, full_slot.with_name("checkpoint-past.json"))
        self.assertFalse(self.session.game.progress.achievements)
        self.assertIs(self.session.game.progress, progress)

    def test_automatic_prologue_visits_all_shots_then_fades_into_unsolved_lobby(self):
        state = self.session.game.state
        start = self.session.game.world.player.position.copy()
        seen = set()
        for _ in range(1020):
            if self.session.phase == "prologue":
                seen.add(self.session.intro.index)
            self.session.update((1, 0), 0.1)
            if self.session.phase == "arrival":
                break
        self.assertEqual(seen, set(range(12)))
        self.assertEqual(self.session.phase, "arrival")
        for dt in (0.2, 0.3, 0.4):
            self.session.update((1, 0), dt)
            self.session.draw(self.canvas)
        self.assertEqual(self.session.phase, "game")
        self.assertIs(self.session.game.state, state)
        self.assertEqual(self.session.game.world.player.position, start)
        self.assertFalse(state.scanned)
        self.assertFalse(state.power)
        self.session.update((0, -1), 0.1)
        self.assertNotEqual(self.session.game.world.player.position, start)

    def test_skip_and_last_caption_advance_enter_game_without_leaking_input(self):
        self.session.intro.select(11)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.session.phase, "prologue")
        self.key(pygame.K_RETURN)
        self.assertEqual(self.session.phase, "arrival")
        self.key(pygame.K_e)
        self.key(pygame.K_ESCAPE)
        self.session.update((0, 0), 1)
        self.assertEqual(self.session.game.mode, "world")
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.session.game.mode, "pause")

    def test_each_shot_has_motion_with_text_frozen_and_pause_freezes_picture(self):
        intro = self.session.intro
        for index in range(12):
            intro.select(index)
            intro.force_reveal = True
            intro.elapsed = 0.2
            intro.draw(self.canvas, controls=False)
            first = pygame.image.tobytes(self.canvas.subsurface(ART_RECT), "RGB")
            intro.elapsed = 1.4
            intro.draw(self.canvas, controls=False)
            second = pygame.image.tobytes(self.canvas.subsurface(ART_RECT), "RGB")
            self.assertNotEqual(first, second, f"Shot {index + 1} is static")
            intro.paused = True
            intro.update(1)
            intro.draw(self.canvas, controls=False)
            self.assertEqual(second, pygame.image.tobytes(self.canvas.subsurface(ART_RECT), "RGB"))
            intro.paused = False

    def test_focus_loss_pauses_prologue_and_close_works_in_every_phase(self):
        self.session.update((0, 0), 1)
        self.session.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.session.update((0, 0), 5)
        self.assertEqual(self.session.intro.elapsed, 1)
        self.session.handle_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
        self.session.update((0, 0), 5)
        self.assertEqual(self.session.intro.elapsed, 1)
        self.key(pygame.K_p)
        self.session.update((0, 0), 0.5)
        self.assertEqual(self.session.intro.elapsed, 1.5)
        for phase in ("prologue", "arrival", "game"):
            self.session.phase = phase
            self.session.running = True
            self.session.handle_event(pygame.event.Event(pygame.QUIT))
            self.assertFalse(self.session.running)

    def test_direct_chapter_and_confirmed_new_game(self):
        direct = Adventure(chapter="ruins", play_prologue=False)
        self.assertEqual(direct.phase, "game")
        self.assertEqual(direct.game.world.room_id, "corridor")
        self.assertIsNone(direct.intro)
        self.arrive()
        self.session.game.state.finish_scan()
        self.key(pygame.K_ESCAPE)
        self.session.game.perform("restart_prompt")
        self.session.draw(self.canvas)
        rect, enabled = self.session.game.ui.buttons["restart"]
        self.assertTrue(enabled)
        self.session.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
        self.assertEqual(self.session.phase, "prologue")
        self.assertEqual(self.session.intro.index, 0)
        self.assertFalse(self.session.game.state.scanned)
        self.assertEqual(self.session.game.world.room_id, "lobby")

    def test_continuous_session_reaches_calibration_through_both_levels(self):
        self.arrive()
        game = self.session.game
        walk_to(game, "breaker")
        self.key(pygame.K_f)
        self.session.update((0, 0), 1.9)
        self.key(pygame.K_e)
        self.key(pygame.K_2)
        self.key(pygame.K_4)
        self.session.update((0, 0), 0.8)
        self.key(pygame.K_RETURN)
        walk_to(game, "door")
        self.key(pygame.K_e)
        self.key(pygame.K_RETURN)
        self.session.update((0, 0), 0.6)
        self.assertEqual(game.world.room_id, "corridor")
        walk_to(game, "rubble")
        self.key(pygame.K_e)
        self.key(pygame.K_2)
        self.key(pygame.K_RETURN)
        walk_to(game, "control_door")
        self.key(pygame.K_e)
        self.key(pygame.K_RETURN)
        self.session.update((0, 0), 0.6)
        self.assertEqual(game.world.room_id, "control")
        walk_to(game, "diary")
        self.key(pygame.K_f)
        self.session.update((0, 0), 1.9)
        self.key(pygame.K_RETURN)
        walk_to(game, "corridor_exit")
        self.key(pygame.K_e)
        self.session.update((0, 0), 0.6)
        walk_to(game, "core")
        self.key(pygame.K_e)
        for digit in "2322":
            self.key(ord(digit), digit)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.session.phase, "game")
        self.assertEqual(game.mode, "ready")
        self.assertTrue(game.state.calibrated)
        self.assertEqual(game.state.inventory, ["lin_badge", "diary_pages"])


if __name__ == "__main__":
    unittest.main()
