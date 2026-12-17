"""Playable past-world routes and original ending/FADE invariants."""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import unittest
import pygame

from game.app import Game
from game.session import Adventure
from game.story import PANELS
from game.world import SIZE
from test_ruins import walk_to


def press(game, key, text=""):
    game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=text, repeat=False))


def type_answer(game, answer):
    for character in answer:
        press(game, ord(character.lower()), character)
    press(game, pygame.K_RETURN)


def solve_ruins(game):
    """Walk and solve both original chapters without giving the player any flags."""
    walk_to(game, "breaker")
    press(game, pygame.K_f)
    game.update((0, 0), 1.9)
    press(game, pygame.K_e)
    press(game, pygame.K_2)
    press(game, pygame.K_4)
    game.update((0, 0), 0.8)
    press(game, pygame.K_RETURN)
    walk_to(game, "door")
    press(game, pygame.K_e)
    press(game, pygame.K_RETURN)
    game.update((0, 0), 0.6)
    walk_to(game, "rubble")
    press(game, pygame.K_e)
    press(game, pygame.K_2)
    press(game, pygame.K_RETURN)
    walk_to(game, "control_door")
    press(game, pygame.K_e)
    press(game, pygame.K_RETURN)
    game.update((0, 0), 0.6)
    walk_to(game, "diary")
    press(game, pygame.K_f)
    game.update((0, 0), 1.9)
    press(game, pygame.K_RETURN)
    walk_to(game, "corridor_exit")
    press(game, pygame.K_e)
    game.update((0, 0), 0.6)
    walk_to(game, "core")
    press(game, pygame.K_e)
    type_answer(game, "2322")


def reach_hub(game):
    if game.mode == "past_arrival":
        press(game, pygame.K_1)
    walk_to(game, "past_corridor")
    press(game, pygame.K_e)
    game.update((0, 0), 0.6)


def visit(game, target):
    walk_to(game, target)
    press(game, pygame.K_e)
    game.update((0, 0), 0.6)


def authorise(game, evidence="diary"):
    visit(game, "preparation_entry")
    walk_to(game, "david")
    press(game, pygame.K_e)
    for key in (pygame.K_1, pygame.K_1, pygame.K_2 if evidence == "diary" else pygame.K_1, pygame.K_1):
        press(game, key)
    game.update((0, 0), 0.6)


def open_override(game):
    visit(game, "hall_entry")
    walk_to(game, "override_console")
    press(game, pygame.K_e)
    press(game, pygame.K_1)


class PastWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode(SIZE)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.game = Game("past")
        self.canvas = pygame.Surface(SIZE)
        reach_hub(self.game)

    def test_ending_a_retains_memories_and_costs_28(self):
        authorise(self.game)
        self.assertTrue(self.game.state.cosign)
        self.assertEqual(self.game.state.fade, 20)
        open_override(self.game)
        type_answer(self.game, "To go home!")
        self.assertEqual((self.game.state.ending, self.game.state.fade), ("A", 28))
        self.game.draw(self.canvas)

    def test_david_blocks_a_direct_path_but_the_override_is_reachable(self):
        visit(self.game, "hall_entry")
        player = self.game.world.player
        player.position.update(770, 555)
        self.game.update((1, 0), 0.6)
        self.assertLessEqual(player.position.x, 798)
        self.game.update((0, 1), 0.31)
        self.game.update((1, 0), 1.2)
        self.assertEqual(self.game.nearby(), "override_console")
        press(self.game, pygame.K_e)
        self.assertEqual(self.game.mode, "past_experiment")

    def test_ending_b_photo_permission_is_final(self):
        authorise(self.game, "photo")
        self.assertTrue(self.game.state.david_ready)
        self.assertFalse(self.game.state.cosign)
        visit(self.game, "preparation_entry")
        walk_to(self.game, "david")
        press(self.game, pygame.K_e)
        self.assertEqual(self.game.mode, "past_waiting")
        self.assertEqual(len(self.game.past.choices()), 1)
        press(self.game, pygame.K_1)
        self.game.update((0, 0), 0.6)
        open_override(self.game)
        type_answer(self.game, "HOME")
        self.assertEqual(self.game.state.ending, "B")
        self.assertFalse(self.game.state.cosign)

    def test_ending_c_code_wait_and_vent_2(self):
        visit(self.game, "coolant_entry")
        press(self.game, pygame.K_2)
        type_answer(self.game, "1473")
        self.assertEqual(self.game.mode, "past_technician")
        press(self.game, pygame.K_2)
        walk_to(self.game, "vent_2")
        press(self.game, pygame.K_e)
        press(self.game, pygame.K_1)
        self.assertEqual((self.game.state.ending, self.game.state.fade), ("C", 8))
        self.assertIn("coolant", self.game.progress.achievements)

    def test_ending_d_requires_confirmation(self):
        visit(self.game, "hall_entry")
        walk_to(self.game, "override_console")
        press(self.game, pygame.K_e)
        press(self.game, pygame.K_2)
        self.assertEqual(self.game.mode, "past_assault")
        self.assertFalse(self.game.state.ending)
        press(self.game, pygame.K_1)
        self.assertEqual((self.game.state.ending, self.game.state.fade), ("D", 8))

    def test_ending_e_canteen_choice_and_physical_contact(self):
        visit(self.game, "canteen_entry")
        press(self.game, pygame.K_2)
        self.assertEqual((self.game.state.ending, self.game.state.fade), ("E", 4))
        game = Game("past")
        reach_hub(game)
        visit(game, "canteen_entry")
        # Watch from the entrance, then physically approach the younger self.
        press(game, pygame.K_3)
        self.assertEqual(game.mode, "world")
        game.world.player.position.update(1010, 535)
        game.update((0, 0), 0.1)
        self.assertEqual(game.state.ending, "E")

    def test_gate_cancellation_and_step_back(self):
        game = Game("ruins")
        game.state.recover_badge()
        game.state.recover_diary()
        game.state.calibrate("2322")
        game.past.crossing()
        press(game, pygame.K_2)
        self.assertFalse(game.state.past)
        self.assertEqual(game.mode, "world")
        game.past.crossing()
        press(game, pygame.K_1)
        press(game, pygame.K_ESCAPE)
        self.assertEqual(game.mode, "past_gate")
        press(game, pygame.K_2)
        self.assertEqual((game.state.ending, game.state.fade), ("E", 0))

    def test_fade_100_precedes_every_paid_ending_and_outward_travel(self):
        for intended in ("A", "B", "C", "D"):
            game = Game("past")
            state = game.state
            if intended in ("A", "B"):
                state.david_ready = True
                state.cosign = intended == "A"
                game.past.show("override")
                state.fade = 96
                type_answer(game, "home")
            elif intended == "C":
                state.coolant_unlocked = state.technician_hidden = True
                game.past.show("valve")
                game.past.vent = 2
                state.fade = 96
                press(game, pygame.K_1)
            else:
                game.past.show("assault")
                state.fade = 96
                press(game, pygame.K_1)
            self.assertEqual((state.ending, state.fade), ("E", 100), intended)
        self.game.state.fade = 96
        visit(self.game, "hall_entry")
        self.assertEqual(self.game.state.ending, "E")
        self.assertEqual(self.game.world.room_id, "past_corridor")

    def test_walking_waiting_journal_and_retries_are_free(self):
        self.game.update((0, 0), 1000)
        self.assertEqual(self.game.state.fade, 0)
        press(self.game, pygame.K_j)
        self.game.update((0, 0), 1000)
        press(self.game, pygame.K_ESCAPE)
        visit(self.game, "coolant_entry")
        press(self.game, pygame.K_1)
        self.game.draw(self.canvas)
        self.assertEqual(self.game.mode, "past_diagrams")
        press(self.game, pygame.K_1)
        press(self.game, pygame.K_2)
        for _ in range(4):
            type_answer(self.game, "0000")
        self.assertEqual(self.game.state.fade, 4)
        self.assertIn("1473", self.game.past.feedback)
        type_answer(self.game, "1473")
        press(self.game, pygame.K_2)
        self.assertTrue(self.game.state.technician_hidden)
        self.assertEqual(self.game.state.fade, 4)

    def test_caught_cost_and_unlocked_door_persist(self):
        visit(self.game, "coolant_entry")
        press(self.game, pygame.K_2)
        type_answer(self.game, "1473")
        press(self.game, pygame.K_1)
        self.assertEqual(self.game.state.fade, 23)
        press(self.game, pygame.K_1)
        self.game.update((0, 0), 0.6)
        self.assertEqual(self.game.state.fade, 27)
        visit(self.game, "coolant_entry")
        self.assertEqual(self.game.mode, "past_technician")
        self.assertTrue(self.game.state.coolant_unlocked)
        self.assertFalse(self.game.state.technician_hidden)

    def test_override_fallback_and_locked_override(self):
        open_override(self.game)
        self.assertEqual(self.game.mode, "past_locked")
        press(self.game, pygame.K_1)
        self.game.update((0, 0), 0.6)
        authorise(self.game)
        open_override(self.game)
        fade = self.game.state.fade
        for _ in range(3):
            type_answer(self.game, "power")
        self.assertEqual(self.game.state.fade, fade)
        self.assertEqual(len(self.game.past.choices()), 4)
        press(self.game, pygame.K_2)
        self.assertEqual(self.game.state.ending, "A")

    def test_all_panels_and_three_item_inventory_render(self):
        for panel in list(PANELS) + ["keypad", "override", "diagrams"]:
            self.game.past.show(panel)
            self.game.draw(self.canvas)
            self.assertTrue(self.game.ui.buttons)
        for code in "ABCDE":
            self.game.state.ending = code
            self.game.past.show_ending()
            self.game.update((0, 0), 0.5)
            self.game.draw(self.canvas)
            self.assertFalse(self.game.ui.buttons)
            first_shot = pygame.image.tobytes(self.canvas, "RGB")
            self.game.update((0, 0), 2.4)
            self.game.draw(self.canvas)
            self.assertNotEqual(first_shot, pygame.image.tobytes(self.canvas, "RGB"))
            self.assertFalse(self.game.ui.buttons)
            self.game.update((0, 0), self.game.past.ENDING_DURATION)
            self.game.draw(self.canvas)
            self.assertEqual(set(self.game.ui.buttons), {"story_0", "story_1", "story_2"})
        self.game.mode = "world"
        self.game.open_inventory()
        self.game.inventory_index = 2
        self.game.draw(self.canvas)
        self.assertEqual(self.game.state.inventory[2], "personal_photo")

    def test_new_game_after_ending_returns_to_prologue(self):
        session = Adventure()
        session.phase = "game"
        session.game.state.end("E")
        session.game.past.show_ending()
        session.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
        self.assertEqual(session.game.mode, "past_ending")
        session.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        self.assertFalse(session.game.past.ending_playing)
        self.assertEqual(session.game.mode, "past_ending")
        session.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
        self.assertEqual(session.phase, "prologue")
        self.assertFalse(session.game.state.ending)
        self.assertEqual(session.game.world.room_id, "lobby")

    def test_full_story_from_prologue_to_ending_a_without_given_items(self):
        session = Adventure()
        session.update((0, 0), 100)
        session.update((0, 0), 1)
        self.assertEqual(session.phase, "game")
        game = session.game
        solve_ruins(game)
        self.assertEqual(game.mode, "ready")
        press(game, pygame.K_RETURN)
        press(game, pygame.K_1)
        press(game, pygame.K_1)
        game.update((0, 0), 2.5)
        self.assertEqual(game.world.room_id, "past_lobby")
        self.assertEqual(game.mode, "past_arrival")
        reach_hub(game)
        authorise(game)
        open_override(game)
        type_answer(game, "home")
        self.assertEqual(game.state.ending, "A")
        self.assertEqual(game.state.fade, 28)
        self.assertEqual(game.progress.achievements, {"power", "diary", "crossing", "cosign", "first_ending"})


if __name__ == "__main__":
    unittest.main()
