"""One continuous session: animated prologue, arrival fade, then all built rooms."""

import pygame

from .app import Game, canvas_position
from .intro_samples import PROLOGUE_MANIFEST, StorySamples
from .rooms import ROOMS
from .typography import ui_font
from .world import SIZE


class Adventure:
    ARRIVAL_DURATION = 0.9
    START_OPTIONS = (
        ("Start from the beginning", pygame.Rect(102, 326, 450, 55)),
        ("Start from the past", pygame.Rect(102, 399, 450, 55)),
        ("Endings & achievements", pygame.Rect(102, 472, 450, 55)),
    )

    def __init__(self, chapter="lobby", play_prologue=True, save_path=None, audio=None, show_start_menu=False):
        self.game = Game(chapter, save_path=save_path, audio=audio)
        self.play_prologue = play_prologue
        self.intro = StorySamples(PROLOGUE_MANIFEST) if play_prologue else None
        self.phase = "prologue" if play_prologue else "game"
        self.start_selection = 0
        if show_start_menu and self.intro is not None:
            self.phase = "start_menu"
            art = self.intro.images[-1]
            width = round(art.get_width() * SIZE[1] / art.get_height())
            self.menu_art = pygame.transform.scale(art, (width, SIZE[1]))
            self.menu_title = ui_font(62, bold=True).render("THE WAY HOME", True, (237, 224, 193))
            self.menu_plate = pygame.Surface((506, 425), pygame.SRCALPHA)
            self.menu_plate.fill((8, 21, 28, 239))
        self.arrival_time = 0.0
        self.running = True
        self.focused = True
        self.hint_font = ui_font(18)

    def choose_start(self, selection):
        if selection == 0:
            self.phase = "prologue"
            return
        if selection == 2:
            self.game.open_progress()
            return
        # Share the existing chapter preview slot with Launch Past.command.
        save_path = self.game.save_path
        if save_path is not None:
            save_path = save_path.with_name("checkpoint-past.json")
        self.game = Game("past", save_path=save_path, audio=self.game.audio, progress=self.game.progress)
        self.play_prologue = False
        self.intro = None
        self.phase = "game"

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
        if self.phase == "start_menu":
            if self.game.mode == "progress":
                self.game.handle_event(event, window_size)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                point = canvas_position(event.pos, window_size)
                if point is not None:
                    for index, (_, rect) in enumerate(self.START_OPTIONS):
                        if rect.collidepoint(point):
                            self.choose_start(index)
                            break
            elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
                if event.key in (pygame.K_UP, pygame.K_DOWN):
                    direction = 1 if event.key == pygame.K_DOWN else -1
                    self.start_selection = (self.start_selection + direction) % len(self.START_OPTIONS)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.choose_start(self.start_selection)
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.choose_start(event.key - pygame.K_1)
                elif event.key == pygame.K_F6:
                    self.game.open_progress()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
        elif self.phase == "prologue":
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
        elif self.phase == "game":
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
        if self.phase == "start_menu":
            canvas.blit(self.menu_art, self.menu_art.get_rect(midright=(SIZE[0], SIZE[1] // 2)))
            if self.game.mode == "progress":
                self.game.ui.draw(canvas, self.game, mouse)
                return
            canvas.blit(self.menu_plate, (74, 184))
            pygame.draw.rect(canvas, (177, 144, 94), (74, 184, 506, 425), 1)
            canvas.blit(self.menu_title, (102, 224))
            self.game.ui.mouse = mouse
            for index, (label, rect) in enumerate(self.START_OPTIONS):
                self.game.ui.button(canvas, f"start_{index}", label, rect, accent=index == self.start_selection)
            hint = self.game.toast if self.game.toast_time > 0 else "Up / Down and Enter  ·  F9 Continue  ·  F8 Audio"
            canvas.blit(self.hint_font.render(hint, True, (173, 189, 181)), (102, 564))
            return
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
