"""One continuous session: animated prologue, arrival fade, then all built rooms."""

import pygame

from .app import Game
from .intro_samples import PROLOGUE_MANIFEST, StorySamples
from .rooms import ROOMS
from .typography import ui_font
from .world import SIZE


class Adventure:
    ARRIVAL_DURATION = 0.9

    def __init__(self, chapter="lobby", play_prologue=True, save_path=None, audio=None):
        self.game = Game(chapter, save_path=save_path, audio=audio)
        self.play_prologue = play_prologue
        self.intro = StorySamples(PROLOGUE_MANIFEST) if play_prologue else None
        self.phase = "prologue" if play_prologue else "game"
        self.arrival_time = 0.0
        self.running = True
        self.focused = True
        self.hint_font = ui_font(18)

    def begin_arrival(self):
        if self.phase != "prologue":
            return
        self.phase = "arrival"
        self.arrival_time = 0.0
        # Skipping still ends at the same doorway/title, without advancing game state.
        self.intro.select(len(self.intro.shots) - 1)
        self.intro.elapsed = self.intro.shots[-1]["duration_seconds"]
        self.intro.force_reveal = True

    def handle_event(self, event, window_size=SIZE):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.WINDOWFOCUSLOST:
            self.focused = False
            if self.game.audio is not None:
                self.game.audio.focus(False)
            if self.phase == "prologue":
                self.intro.paused = True
            elif self.phase == "game" and self.game.mode == "world":
                self.game.mode = "pause"
            return
        if event.type == pygame.WINDOWFOCUSGAINED:
            self.focused = True
            if self.game.audio is not None:
                self.game.audio.focus(True)
            return
        if not self.focused:
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F8 and not getattr(event, "repeat", False):
            self.game.perform("audio")
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F9 and self.phase != "arrival":
            if self.game.load_checkpoint():
                self.phase = "game"
            return
        if self.phase == "prologue":
            if event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
                if event.key == pygame.K_ESCAPE:
                    self.begin_arrival()
                    return
                if event.key in (pygame.K_RETURN, pygame.K_SPACE) and self.intro.index == len(self.intro.shots) - 1 and self.intro.revealed:
                    self.begin_arrival()
                    return
            self.intro.handle_event(event)
        elif self.phase == "game":
            previous_restart = self.game.restart_serial
            self.game.handle_event(event, window_size)
            if self.play_prologue and self.game.restart_serial != previous_restart:
                self.intro.select(0)
                self.intro.paused = False
                self.phase = "prologue"
            self.running = self.game.running
        # Input during the arrival fade is consumed, so skipping cannot also interact.

    def update(self, direction, dt):
        if not self.focused:
            return
        if self.phase != "game":
            self.game.toast_time = max(0, self.game.toast_time - dt)
        if self.phase == "prologue":
            self.intro.update(dt)
            if self.intro.index == len(self.intro.shots) - 1 and self.intro.elapsed >= self.intro.shots[-1]["duration_seconds"]:
                self.begin_arrival()
        elif self.phase == "arrival":
            self.arrival_time += dt
            if self.arrival_time >= self.ARRIVAL_DURATION:
                self.phase = "game"
                self.game.notify("WASD / arrows to walk. E interact. F scan. J journal. I inventory.")
        else:
            self.game.update(direction, dt)
            self.running = self.game.running
        if self.game.audio is not None:
            scene = "prologue"
            if self.phase == "game":
                home_reveal = self.game.state.ending in ("A", "B") and self.game.past.ending_time >= self.game.past.ENDING_CUT
                if not home_reveal:
                    scene = ROOMS[self.game.world.room_id].get("era") or "ruins"
            quiet = self.game.mode == "pause" or (self.phase == "prologue" and self.intro.paused)
            self.game.audio.update(scene, dt, quiet)

    def draw(self, canvas, mouse=None):
        if self.phase == "game":
            self.game.draw(canvas, mouse)
            return
        if self.phase == "prologue":
            self.intro.draw(canvas, controls=False)
            text = "Enter Reveal / Next  ·  P Pause  ·  Esc Skip  ·  F8 Audio  ·  F9 Resume checkpoint"
            if self.intro.paused:
                text = "Paused  ·  P Resume  ·  Esc Skip  ·  F8 Audio"
            if self.game.toast_time > 0:
                text = self.game.toast
            label = self.hint_font.render(text, True, (130, 153, 151))
            canvas.blit(label, label.get_rect(midtop=(640, 690)))
            return
        midpoint = self.ARRIVAL_DURATION / 2
        if self.arrival_time < midpoint:
            self.intro.draw(canvas, controls=False)
            opacity = self.arrival_time / midpoint
        else:
            self.game.draw(canvas, mouse)
            opacity = 1 - (self.arrival_time - midpoint) / midpoint
        fade = pygame.Surface(SIZE)
        fade.fill((3, 11, 16))
        fade.set_alpha(round(255 * max(0, min(1, opacity))))
        canvas.blit(fade, (0, 0))
