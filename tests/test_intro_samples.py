"""Timing and text-layout checks for the standalone prologue preview."""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import unittest
import pygame

from game.intro_samples import ART_RECT, StorySamples, visible_caption_lines
from game.world import SIZE


class StorySampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode(SIZE)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_enter_reveals_before_advancing_and_restart_resets(self):
        sample = StorySamples()
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, repeat=False)
        sample.update(1)
        self.assertFalse(sample.revealed)
        sample.handle_event(event)
        self.assertTrue(sample.revealed)
        self.assertEqual(sample.index, 0)
        sample.handle_event(event)
        self.assertEqual(sample.index, 1)
        self.assertEqual(sample.elapsed, 0)
        sample.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r, repeat=False))
        self.assertEqual(sample.index, 0)
        self.assertFalse(sample.force_reveal)

    def test_automatic_advance_holds_on_last_shot(self):
        sample = StorySamples()
        sample.update(sample.shots[0]["duration_seconds"])
        self.assertEqual(sample.index, 1)
        sample.update(30)
        self.assertEqual(sample.index, 1)
        self.assertTrue(sample.revealed)

    def test_caption_line_breaks_stay_fixed_during_typing(self):
        lines = ["First line.", "Second line."]
        self.assertEqual(visible_caption_lines(lines, 0), ["", ""])
        self.assertEqual(visible_caption_lines(lines, len(lines[0])), [lines[0], ""])
        self.assertEqual(visible_caption_lines(lines, len(lines[0]) + 2), [lines[0], "S"])
        self.assertEqual(visible_caption_lines(lines, 100), lines)

    def test_assets_and_all_caption_states_render(self):
        sample = StorySamples()
        canvas = pygame.Surface(SIZE)
        for index, image in enumerate(sample.images):
            self.assertAlmostEqual(image.get_width() / image.get_height(), 2.35, delta=0.04)
            sample.select(index)
            self.assertLessEqual(len(sample.lines[index]), 2)
            for elapsed in (0, 1.2, 4, 9):
                sample.elapsed = elapsed
                sample.draw(canvas, controls=False)
                self.assertEqual(canvas.get_clip(), canvas.get_rect())
                self.assertNotEqual(canvas.get_at(ART_RECT.center)[:3], (5, 11, 16))


if __name__ == "__main__":
    unittest.main()
