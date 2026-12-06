"""Full prologue sequence, numbering, animation states and caption timing."""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import unittest
import pygame

from game.intro_samples import PROLOGUE_MANIFEST, StorySamples, wrap_caption
from game.world import SIZE


class FullPrologueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.display.init()
        pygame.font.init()
        pygame.display.set_mode(SIZE)
        cls.player = StorySamples(PROLOGUE_MANIFEST, review=True)

    @classmethod
    def tearDownClass(cls):
        cls.player = None
        pygame.quit()

    def setUp(self):
        self.player.select(0)
        self.player.paused = False
        self.canvas = pygame.Surface(SIZE)

    def test_twelve_ordered_shots_have_readable_captions_and_assets(self):
        self.assertEqual(len(self.player.shots), 12)
        for index, (shot, image) in enumerate(zip(self.player.shots, self.player.images), 1):
            self.assertEqual(shot["number"], index)
            self.assertTrue(shot["id"].startswith(f"shot-{index:02d}-"))
            self.assertAlmostEqual(image.get_width() / image.get_height(), 2.35, delta=0.05)
            self.assertLessEqual(len(self.player.lines[index - 1]), 2)
            self.assertGreater(shot["duration_seconds"], len(shot["caption"]) / 30 + 1)

    def test_entire_timeline_visits_every_shot_and_holds_at_end(self):
        seen = {self.player.index}
        for _ in range(1200):
            self.player.update(0.1)
            seen.add(self.player.index)
        self.assertEqual(seen, set(range(12)))
        self.assertEqual(self.player.index, 11)
        self.assertTrue(self.player.revealed)

    def test_emotional_pause_and_explicit_line_break(self):
        self.player.select(7)
        self.assertEqual(wrap_caption(self.player.shots[7]["caption"], self.player.font)[0], "I survived.")
        self.player.elapsed = 0.6 + 11 / 30 + 0.6
        self.assertEqual(self.player.character_count(), 11)
        self.player.elapsed += 1.4
        self.assertGreater(self.player.character_count(), 11)

    def test_paradox_switches_to_the_disappearance_frame(self):
        self.player.select(5)
        self.player.elapsed = 2.0
        self.assertEqual(self.player.active_frame(), -1)
        self.player.elapsed = 4.5
        self.assertEqual(self.player.active_frame(), 0)
        first = pygame.image.tobytes(self.player.images[5], "RGB")
        second = pygame.image.tobytes(self.player.frame_images[5][0], "RGB")
        self.assertNotEqual(first, second)

    def test_every_shot_renders_initial_typing_and_numbered_review_frame(self):
        for index in range(12):
            self.player.select(index)
            for time in (0, 1.2, self.player.shots[index]["capture_seconds"]):
                self.player.elapsed = time
                self.player.draw(self.canvas, controls=False)
                self.assertEqual(self.canvas.get_clip(), self.canvas.get_rect())
            labelled = pygame.image.tobytes(self.canvas.subsurface((18, 18, 300, 30)), "RGB")
            self.player.review = False
            self.player.draw(self.canvas, controls=False)
            plain = pygame.image.tobytes(self.canvas.subsurface((18, 18, 300, 30)), "RGB")
            self.player.review = True
            self.assertNotEqual(labelled, plain)

    def test_pause_browse_home_end_and_restart(self):
        self.player.select(3)
        self.player.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
        self.player.update(5)
        self.assertEqual(self.player.elapsed, 0)
        self.player.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_END))
        self.assertEqual(self.player.index, 11)
        self.player.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_HOME))
        self.assertEqual(self.player.index, 0)
        self.player.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
        self.assertFalse(self.player.paused)


if __name__ == "__main__":
    unittest.main()
