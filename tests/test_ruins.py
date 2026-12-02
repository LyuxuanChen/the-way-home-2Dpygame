"""Progression, room reachability, diary/calibration, and backtracking checks."""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

from collections import deque
import unittest
import pygame

from game.app import Game
from game.rooms import ROOMS
from game.state import LobbyState, seal_time
from game.world import SIZE, can_stand


def walk_to(game, target):
    """Find a collision-safe grid route, then actually walk it through update()."""
    start = tuple(round(value / 10) * 10 for value in game.world.player.position)
    target_rect = pygame.Rect(ROOMS[game.world.room_id]["targets"][target])
    queue = deque([start])
    parent = {start: None}
    found = None
    while queue:
        current = queue.popleft()
        if target_rect.collidepoint(current) and can_stand(current, game.world.room_id):
            found = current
            break
        for dx, dy in ((10, 0), (-10, 0), (0, 10), (0, -10)):
            point = (current[0] + dx, current[1] + dy)
            if point not in parent and can_stand(point, game.world.room_id):
                parent[point] = current
                queue.append(point)
    if found is None:
        raise AssertionError(f"Unreachable: {game.world.room_id}/{target}")
    route = []
    while found is not None:
        route.append(found)
        found = parent[found]
    for waypoint in reversed(route):
        for _ in range(12):
            delta = pygame.Vector2(waypoint) - game.world.player.position
            if delta.length() < 0.2:
                break
            game.update(delta.normalize(), min(1 / 60, delta.length() / 155))
            if not can_stand(game.world.player.position, game.world.room_id):
                raise AssertionError("Walked into a solid object")
    if game.nearby() != target:
        raise AssertionError(f"Wrong target: expected {target}, got {game.nearby()}")


class CalibrationRulesTests(unittest.TestCase):
    def test_original_math_and_evidence_gate(self):
        self.assertEqual(seal_time("1234"), "6230")
        self.assertEqual(seal_time("0416"), "2322")
        state = LobbyState()
        self.assertEqual(state.calibrate("2322"), "evidence")
        self.assertEqual(state.calibration_failures, 0)
        state.power = True
        self.assertTrue(state.recover_badge())
        self.assertFalse(state.recover_badge())
        self.assertTrue(state.recover_diary())
        state.recover_diary()
        self.assertEqual(state.inventory, ["lin_badge", "diary_pages"])
        self.assertEqual(state.notes.count("davids_diary"), 1)
        self.assertEqual(state.calibrate("0416"), "incorrect")
        self.assertEqual(state.calibrate("23-22"), "ready")
        self.assertTrue(state.calibrated)


class RuinsTests(unittest.TestCase):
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

    def key(self, code, text=""):
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=code, unicode=text, repeat=False))

    def reach_corridor(self):
        walk_to(self.game, "breaker")
        self.key(pygame.K_f)
        self.game.update((0, 0), 1.9)
        self.key(pygame.K_e)
        self.key(pygame.K_2)
        self.key(pygame.K_4)
        self.game.update((0, 0), 0.8)
        self.key(pygame.K_RETURN)
        walk_to(self.game, "door")
        self.key(pygame.K_e)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.mode, "transition")
        self.game.update((0, 0), 0.6)
        self.assertEqual(self.game.world.room_id, "corridor")

    def recover_and_enter(self, choice=pygame.K_2):
        walk_to(self.game, "rubble")
        self.key(pygame.K_e)
        self.key(choice)
        self.assertTrue(self.game.state.badge)
        self.key(pygame.K_RETURN)
        walk_to(self.game, "control_door")
        self.key(pygame.K_e)
        self.assertEqual(self.game.mode, "clearance")
        self.key(pygame.K_RETURN)
        self.game.update((0, 0), 0.6)
        self.assertEqual(self.game.world.room_id, "control")

    def recover_diary(self):
        walk_to(self.game, "diary")
        self.key(pygame.K_f)
        before = self.game.world.player.position.copy()
        self.game.update((1, 0), 1.9)
        self.assertEqual(self.game.world.player.position, before)
        self.assertTrue(self.game.state.diary)
        self.assertEqual(self.game.mode, "diary_results")
        self.key(pygame.K_RETURN)

    def reach_core(self):
        walk_to(self.game, "corridor_exit")
        self.key(pygame.K_e)
        self.game.update((0, 0), 0.6)
        walk_to(self.game, "core")
        self.key(pygame.K_e)

    def test_whole_adventure_walked_from_spawn_to_rewinder_ready(self):
        self.reach_corridor()
        self.recover_and_enter()
        self.recover_diary()
        self.key(pygame.K_i)
        self.assertEqual(self.game.state.inventory, ["lin_badge", "diary_pages"])
        self.key(pygame.K_j)
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.game.mode, "world")
        self.reach_core()
        self.assertEqual(self.game.mode, "calibration")
        for digit in "2322":
            self.key(ord(digit), digit)
        self.key(pygame.K_RETURN)
        self.assertTrue(self.game.state.calibrated)
        self.assertEqual(self.game.mode, "ready")
        self.assertEqual(len(self.game.state.notes), 5)

    def test_direct_chapter_entry_only_completes_the_lobby(self):
        game = Game(chapter="ruins")
        self.assertEqual(game.world.room_id, "corridor")
        self.assertTrue(game.state.power)
        self.assertTrue(game.state.complete)
        self.assertEqual(game.state.notes, ["zhou_warning", "panel_casing"])
        self.assertFalse(game.state.badge)
        self.assertFalse(game.state.diary)
        self.assertFalse(game.state.calibrated)

    def test_gates_badge_diary_and_locked_doors(self):
        self.assertFalse(self.game.travel("corridor"))
        self.reach_corridor()
        walk_to(self.game, "control_door")
        self.key(pygame.K_e)
        self.assertEqual(self.game.mode, "message")
        self.assertIn("badge", self.game.message_text)
        self.assertFalse(self.game.travel("control"))
        self.key(pygame.K_RETURN)
        walk_to(self.game, "core")
        self.key(pygame.K_e)
        self.assertEqual(self.game.mode, "message")
        self.assertEqual(self.game.state.calibration_failures, 0)

    def test_pry_route_backtracking_and_no_duplicate_pickup(self):
        self.reach_corridor()
        self.recover_and_enter(pygame.K_1)
        walk_to(self.game, "corridor_exit")
        self.key(pygame.K_e)
        self.game.update((0, 0), 0.6)
        walk_to(self.game, "rubble")
        self.key(pygame.K_e)
        self.assertIn("already recovered", self.game.message_text)
        self.key(pygame.K_RETURN)
        walk_to(self.game, "lobby_exit")
        self.key(pygame.K_e)
        self.game.update((0, 0), 0.6)
        self.assertEqual(self.game.world.room_id, "lobby")
        self.assertTrue(self.game.state.power)
        self.assertEqual(self.game.state.moves, 2)
        self.assertEqual(self.game.state.inventory, ["lin_badge"])

    def test_failed_codes_hint_threshold_fallback_and_panel_persistence(self):
        self.reach_corridor()
        self.recover_and_enter()
        self.recover_diary()
        self.reach_core()
        for attempt in range(3):
            for digit in "0000":
                self.key(pygame.K_0, digit)
            self.key(pygame.K_RETURN)
            self.assertEqual(self.game.mode, "rejected")
            self.assertEqual(self.game.state.calibration_failures, attempt + 1)
            self.key(pygame.K_RETURN)
        self.game.draw(self.canvas)
        self.assertIn("fallback_2", self.game.ui.buttons)
        self.key(pygame.K_2)
        self.assertFalse(self.game.state.calibrated)
        self.key(pygame.K_RETURN)
        self.key(pygame.K_3)
        self.assertTrue(self.game.state.calibrated)

    def test_cancel_diary_scan_journal_pagination_and_inventory_navigation(self):
        self.reach_corridor()
        self.recover_and_enter()
        walk_to(self.game, "diary")
        self.key(pygame.K_f)
        self.game.update((0, 0), 0.5)
        self.key(pygame.K_ESCAPE)
        self.assertFalse(self.game.state.diary)
        self.recover_diary()
        self.key(pygame.K_j)
        for _ in range(4):
            self.key(pygame.K_DOWN)
        self.game.draw(self.canvas)
        self.assertIn("note_4", self.game.ui.buttons)
        self.assertNotIn("note_0", self.game.ui.buttons)
        self.key(pygame.K_i)
        self.key(pygame.K_DOWN)
        self.assertEqual(self.game.inventory_index, 1)
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.game.mode, "world")

    def test_mouse_keypad_rejects_early_submit_and_accepts_four_digits(self):
        self.game.state.power = True
        self.game.state.recover_badge()
        self.game.state.recover_diary()
        self.game.open_calibration()
        self.key(pygame.K_RETURN)
        self.assertEqual(self.game.state.calibration_failures, 0)
        for action in ("digit_2", "digit_3", "digit_9", "backspace", "digit_2", "digit_2", "submit"):
            self.game.draw(self.canvas)
            rect, enabled = self.game.ui.buttons[action]
            self.assertTrue(enabled)
            self.game.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center))
        self.assertTrue(self.game.state.calibrated)

    def test_all_room_targets_are_reachable_and_all_new_screens_render(self):
        self.game.state.power = True
        self.game.state.recover_badge()
        self.game.state.recover_diary()
        for room_id, room in ROOMS.items():
            for target in room["targets"]:
                self.game.world.enter(room_id)
                self.game.mode = "world"
                walk_to(self.game, target)
        for mode in ("badge", "rubble_results", "clearance", "desk", "diary_results", "calibration", "rejected", "ready", "inventory", "transition"):
            self.game.mode = mode
            self.game.draw(self.canvas)
        self.game.state.calibration_failures = 3
        self.game.mode = "calibration"
        self.game.draw(self.canvas)


if __name__ == "__main__":
    unittest.main()
