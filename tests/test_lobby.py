"""Headless regression checks for the playable lobby and its input flow."""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import unittest
import pygame

from game.app import Game, canvas_position, viewport
from game.state import CLUES, LobbyState
from game.world import Player, SIZE, SPAWN, can_stand


class RulesTests(unittest.TestCase):
    def test_scan_required_and_no_duplicate_clues(self):
        state = LobbyState()
        self.assertFalse(state.pull(1))
        self.assertEqual(state.moves, 0)
        state.finish_scan()
        state.finish_scan()
        self.assertEqual(state.notes, ["zhou_warning", "panel_casing"])

    def test_original_solution_in_both_orders(self):
        for sequence in ((1, 3), (3, 1)):
            state = LobbyState()
            state.finish_scan()
            for lever in sequence:
                self.assertTrue(state.pull(lever))
            self.assertEqual(state.relays, [True] * 4)
            self.assertTrue(state.power)
            self.assertEqual(state.moves, 2)
            self.assertFalse(state.pull(0))
            self.assertEqual(state.moves, 2)

    def test_observation_and_hint_thresholds(self):
        state = LobbyState()
        state.finish_scan()
        state.pull(0)
        self.assertEqual(state.relays, [True, False, True, True])
        state.pull(0)
        self.assertEqual(state.relays, [False, True, False, True])
        for _ in range(2):
            state.pull(0)
        self.assertIn("OBSERVATION", state.hint)
        for _ in range(4):
            state.pull(0)
        self.assertIn("DIAGNOSTIC LOG", state.hint)


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode(SIZE)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.game = Game()
        self.canvas = pygame.Surface(SIZE)

    def key(self, key, repeat=False):
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, repeat=repeat))

    def walk(self, direction, frames):
        for _ in range(frames):
            self.game.update(direction, 1 / 60)
            self.assertTrue(can_stand(self.game.world.player.position))

    def approach(self):
        # Go up before left to avoid the waiting-room bench.
        self.walk((0, -1), 52)
        self.walk((-1, 0), 136)
        self.assertEqual(self.game.nearby(), "breaker")

    def scan(self):
        self.key(pygame.K_f)
        self.assertEqual(self.game.mode, "scan")
        self.game.update((1, 0), 1.9)
        self.assertEqual(self.game.mode, "results")

    def test_entire_keyboard_route_from_spawn_to_completion(self):
        self.approach()
        self.key(pygame.K_e)
        self.assertEqual(self.game.mode, "inspect")
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.mode, "inspect")
        before = self.game.world.player.position.copy()
        self.scan()
        self.assertEqual(self.game.world.player.position, before)
        self.key(pygame.K_j)
        self.assertEqual(self.game.mode, "journal")
        self.key(pygame.K_DOWN)
        self.assertEqual(self.game.journal_index, 1)
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.game.mode, "results")
        self.key(pygame.K_e)
        self.key(pygame.K_2)
        self.assertEqual(self.game.state.relays, [False, False, True, False])
        self.key(pygame.K_ESCAPE)
        self.key(pygame.K_e)
        self.assertEqual(self.game.state.moves, 1)
        self.key(pygame.K_4)
        self.assertTrue(self.game.state.power)
        self.game.update((0, 0), 0.8)
        self.assertEqual(self.game.mode, "restored")
        self.key(pygame.K_RETURN)
        self.walk((1, 0), 103)
        self.assertEqual(self.game.nearby(), "door")
        self.key(pygame.K_e)
        self.assertEqual(self.game.mode, "complete")
        self.assertTrue(self.game.state.complete)

    def test_scan_can_be_cancelled_and_repeated(self):
        self.approach()
        self.key(pygame.K_f)
        self.game.update((0, 1), 0.6)
        self.key(pygame.K_ESCAPE)
        self.assertFalse(self.game.state.scanned)
        self.assertFalse(self.game.state.notes)
        self.scan()
        self.key(pygame.K_ESCAPE)
        self.scan()
        self.assertEqual(len(self.game.state.notes), 2)

    def test_no_remote_interaction_and_down_key_stays_movement(self):
        self.key(pygame.K_f)
        self.assertEqual(self.game.mode, "world")
        self.assertFalse(self.game.state.scanned)
        self.approach()
        self.key(pygame.K_s)
        self.assertEqual(self.game.mode, "world")
        y = self.game.world.player.position.y
        self.game.update((0, 1), 0.05)
        self.assertGreater(self.game.world.player.position.y, y)

    def test_panels_freeze_player_and_key_repeat_does_not_pull(self):
        self.game.state.finish_scan()
        self.game.mode = "board"
        before = self.game.world.player.position.copy()
        self.game.update((1, 1), 0.5)
        self.assertEqual(self.game.world.player.position, before)
        self.key(pygame.K_1, repeat=True)
        self.assertEqual(self.game.state.moves, 0)
        self.key(pygame.K_1)
        self.assertEqual(self.game.state.moves, 1)
        self.key(pygame.K_j)
        self.game.update((1, 0), 0.5)
        self.key(pygame.K_j)
        self.assertEqual(self.game.mode, "board")
        self.assertEqual(self.game.state.moves, 1)

    def test_mouse_controls_work_after_window_letterboxing(self):
        self.game.state.finish_scan()
        self.game.mode = "board"
        self.game.draw(self.canvas)
        target = self.game.ui.buttons["lever_1"][0].center
        window = (1000, 1000)
        view = viewport(window)
        point = (round(view.x + target[0] * view.width / SIZE[0]), round(view.y + target[1] * view.height / SIZE[1]))
        self.game.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=point), window)
        self.assertEqual(self.game.state.moves, 1)
        self.assertEqual(self.game.selected_lever, 1)
        self.assertIsNone(canvas_position((10, 10), window))

    def test_locked_door_and_restart_confirmation(self):
        self.game.world.player.position.update(560, 430)
        self.key(pygame.K_e)
        self.assertEqual(self.game.mode, "door")
        self.assertFalse(self.game.state.complete)
        self.key(pygame.K_ESCAPE)
        self.key(pygame.K_ESCAPE)
        self.game.state.finish_scan()
        self.game.perform("restart_prompt")
        self.game.close()
        self.assertTrue(self.game.state.scanned)
        self.game.perform("restart_prompt")
        self.game.perform("restart")
        self.assertFalse(self.game.state.scanned)
        self.assertEqual(tuple(self.game.world.player.position), SPAWN)

    def test_all_screens_render_and_clue_text_fits(self):
        self.game.state.finish_scan()
        for mode in ("world", "inspect", "scan", "results", "board", "journal", "restored", "door", "complete", "pause", "restart"):
            self.game.mode = mode
            self.game.draw(self.canvas)
        for _, body in CLUES.values():
            end = self.game.ui.wrapped(self.canvas, body, (510, 269), 565, 28, leading=36)
            self.assertLess(end, 596, body)

    def test_movement_speed_and_collision_remain_consistent(self):
        distances = []
        for direction in ((1, 0), (1, 1)):
            player = Player()
            for _ in range(30):
                player.update(direction, 1 / 60)
            distances.append(player.position.distance_to(SPAWN))
        self.assertAlmostEqual(*distances, places=5)
        for direction in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)):
            player = Player()
            player.update(direction, 10)
            self.assertTrue(can_stand(player.position))


if __name__ == "__main__":
    unittest.main()
