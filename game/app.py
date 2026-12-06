"""Nonblocking game loop and lobby interactions."""

import argparse
import os
from pathlib import Path

import pygame

from .state import LobbyState
from .ui import UI
from .world import Lobby, SIZE, make_glow
from .rooms import ROOMS


def viewport(window_size):
    width, height = window_size
    scale = min(width / SIZE[0], height / SIZE[1])
    size = (max(1, round(SIZE[0] * scale)), max(1, round(SIZE[1] * scale)))
    return pygame.Rect((width - size[0]) // 2, (height - size[1]) // 2, *size)


def canvas_position(point, window_size):
    rect = viewport(window_size)
    if not rect.collidepoint(point):
        return None
    return ((point[0] - rect.x) * SIZE[0] / rect.width, (point[1] - rect.y) * SIZE[1] / rect.height)


class Game:
    SCAN_DURATION = 1.8

    def __init__(self, chapter="lobby"):
        self.world = Lobby()
        self.ui = UI()
        self.state = LobbyState()
        self.mode = "world"
        self.return_mode = "world"
        self.selected_lever = 0
        self.journal_index = 0
        self.scan_time = 0.0
        self.flash_time = 0.0
        self.flash_lever = -1
        self.power_transition = 0.0
        self.toast = ""
        self.toast_time = 0.0
        self.running = True
        self.online_glow = make_glow(165, (113, 185, 163), 0.10)
        self.scan_target = "breaker"
        self.inventory_index = 0
        self.code_input = ""
        self.transition_time = 0.0
        self.pending_room = None
        self.transition_applied = False
        self.message_title = ""
        self.message_text = ""
        collected = Path(__file__).resolve().parent.parent / "assets" / "ruins-corridor-collected.png"
        self.collected_patch = pygame.transform.scale(pygame.image.load(collected).convert(), SIZE)
        if chapter == "ruins":
            self.state.finish_scan()
            self.state.pull(1)
            self.state.pull(3)
            self.state.complete = True
            self.world.enter("corridor")

    @property
    def objective(self):
        if self.world.room_id != "lobby":
            if self.state.calibrated:
                return "Coordinates locked. The Rewinder is ready."
            if not self.state.badge:
                return "Find clearance beneath the fallen panel."
            if not self.state.diary:
                return "Use the badge. Recover David's revised time."
            return "Return to the corridor. Calibrate the core."
        if self.state.power:
            return "Power restored. Enter the ruins corridor."
        if self.state.scanned:
            return "Restore all four relays to LOCKED."
        return "Find the breaker on the left wall."

    def nearby(self):
        x, y = self.world.player.position
        for target, rect in ROOMS[self.world.room_id]["targets"].items():
            if pygame.Rect(rect).collidepoint(x, y):
                return target
        return None

    def travel(self, room_id, position=None):
        if not self.state.power or (room_id == "control" and not self.state.badge):
            return False
        self.pending_room = (room_id, position)
        self.transition_time = 0
        self.transition_applied = False
        self.mode = "transition"
        return True

    def message(self, title, text):
        self.message_title, self.message_text = title, text
        self.mode = "message"

    def notify(self, text):
        self.toast, self.toast_time = text, 3.5

    def close(self):
        if self.mode in ("journal", "inventory"):
            self.mode = self.return_mode
        elif self.mode == "restart":
            self.mode = "pause"
        else:
            if self.mode == "scan":
                self.scan_time = 0
                self.notify("Scan cancelled. No new clues recorded.")
            self.mode = "world"

    def open_journal(self):
        if self.mode in ("scan", "transition"):
            return
        if self.mode == "journal":
            self.close()
        else:
            if self.mode != "inventory":
                self.return_mode = self.mode
            self.mode = "journal"

    def open_inventory(self):
        if self.mode in ("scan", "transition"):
            return
        if self.mode == "inventory":
            self.close()
        else:
            # Switching between book panels returns to the original activity.
            if self.mode != "journal":
                self.return_mode = self.mode
            self.mode = "inventory"

    def interact(self):
        target = self.nearby()
        if target == "breaker":
            self.world.player.facing = "up"
            self.mode = "board" if self.state.scanned else "inspect"
        elif target == "door":
            self.world.player.facing = "up"
            self.mode = "complete" if self.state.power else "door"
            if self.state.power:
                self.state.complete = True
        elif target == "lobby_exit":
            self.travel("lobby", (600, 491))
        elif target == "control_door":
            self.world.player.facing = "up"
            if self.state.badge:
                self.mode = "clearance"
            else:
                self.message("CONTROL ROOM LOCKED", "A staff badge is required. Something shines beneath the collapsed panel in the corridor.")
        elif target == "corridor_exit":
            self.travel("corridor", (660, 505))
        elif target == "rubble":
            if self.state.badge:
                self.message("EMPTY GAP", "You already recovered Dr. Lin's badge. The collapsed panel holds nothing else.")
            else:
                self.mode = "badge"
        elif target == "diary":
            self.world.player.facing = "up"
            self.mode = "desk"
        elif target == "core":
            self.world.player.facing = "up"
            self.open_calibration()
        else:
            self.notify("Move close to an object or doorway to interact.")

    def start_scan(self):
        target = self.nearby()
        if target not in ROOMS[self.world.room_id]["scan_focus"]:
            self.notify("Move close to a scannable object: a casing, debris, or diary.")
            return
        self.scan_target = target
        self.scan_time = 0
        self.world.player.facing = "up"
        self.mode = "scan"

    def open_calibration(self):
        if self.state.calibrated:
            self.mode = "ready"
        elif not self.state.diary:
            self.message("CALIBRATION NEEDS EVIDENCE", "TARGET TIME WAS REVISED. Find David's revision in the control room before entering the sealed coordinates.")
        else:
            self.code_input = ""
            self.mode = "calibration"

    def submit_code(self):
        if self.mode != "calibration" or len(self.code_input) != 4:
            return
        result = self.state.calibrate(self.code_input)
        self.mode = "ready" if result == "ready" else "rejected"

    def pull(self, lever):
        if self.mode != "board":
            return
        if self.state.pull(lever):
            self.selected_lever = lever
            self.flash_lever, self.flash_time = lever, 0.18
            if self.state.power:
                self.power_transition = 0.7

    def perform(self, action):
        if action == "close":
            self.close()
        elif action == "journal":
            self.open_journal()
        elif action == "inventory":
            self.open_inventory()
        elif action == "scan" and self.mode in ("inspect", "desk"):
            self.start_scan()
        elif action == "operate" and self.mode in ("inspect", "results") and self.state.scanned:
            self.mode = "board"
        elif action.startswith("lever_") and self.mode == "board":
            self.pull(int(action[-1]))
        elif action.startswith("note_") and self.mode == "journal":
            self.journal_index = int(action.split("_")[1])
        elif action.startswith("item_") and self.mode == "inventory":
            self.inventory_index = int(action.split("_")[1])
        elif action == "enter_corridor" and self.mode == "complete":
            self.travel("corridor")
        elif action == "enter_control" and self.mode == "clearance" and self.state.badge:
            self.travel("control")
        elif action in ("pry", "gap") and self.mode == "badge":
            if self.state.recover_badge():
                line = "Your shoulder files a complaint." if action == "pry" else "The badge slides through a gap."
                self.message("BADGE RECOVERED", line + " You brush forty years of dust from her face.\n\nDr. Lin's badge is in your inventory. It grants legacy control-room clearance.")
        elif action == "retry" and self.mode == "rejected":
            self.open_calibration()
        elif action.startswith("digit_") and self.mode == "calibration" and self.state.calibration_failures < 3:
            if len(self.code_input) < 4:
                self.code_input += action[-1]
        elif action == "backspace" and self.mode == "calibration":
            self.code_input = self.code_input[:-1]
        elif action == "submit":
            self.submit_code()
        elif action.startswith("fallback_") and self.mode == "calibration" and self.state.calibration_failures >= 3:
            self.code_input = ("2100", "0416", "2322")[int(action[-1])]
            self.submit_code()
        elif action == "restart_prompt" and self.mode == "pause":
            self.mode = "restart"
        elif action == "restart" and self.mode == "restart":
            # Reuse loaded artwork; reset only gameplay and player state.
            self.state = LobbyState()
            self.world.player = type(self.world.player)()
            self.world.enter("lobby")
            self.mode = "world"
            self.return_mode = "world"
            self.selected_lever = self.journal_index = 0
            self.flash_time = self.power_transition = self.scan_time = self.toast_time = 0
            self.code_input = ""
            self.pending_room = None
            self.inventory_index = 0
        elif action == "quit" and self.mode == "pause":
            self.running = False

    def handle_event(self, event, window_size=SIZE):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            point = canvas_position(event.pos, window_size)
            if point is not None and self.ui.frame_mode == self.mode:
                action = self.ui.action_at(point)
                if action:
                    self.perform(action)
            return
        if event.type != pygame.KEYDOWN or getattr(event, "repeat", False):
            return
        key = event.key
        if self.mode == "transition":
            return
        if key == pygame.K_ESCAPE:
            if self.mode == "world":
                self.mode = "pause"
            else:
                self.close()
            return
        if key == pygame.K_j:
            self.open_journal()
            return
        if key == pygame.K_i:
            self.open_inventory()
            return
        if self.mode == "world":
            if key == pygame.K_e:
                self.interact()
            elif key == pygame.K_f:
                self.start_scan()
        elif self.mode == "inspect":
            if key == pygame.K_f:
                self.start_scan()
            elif key in (pygame.K_e, pygame.K_RETURN) and self.state.scanned:
                self.mode = "board"
        elif self.mode == "board":
            if pygame.K_1 <= key <= pygame.K_4:
                self.pull(key - pygame.K_1)
            elif key in (pygame.K_LEFT, pygame.K_a):
                self.selected_lever = (self.selected_lever - 1) % 4
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_lever = (self.selected_lever + 1) % 4
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.pull(self.selected_lever)
        elif self.mode == "journal" and self.state.notes:
            if key in (pygame.K_DOWN, pygame.K_RIGHT):
                self.journal_index = (self.journal_index + 1) % len(self.state.notes)
            elif key in (pygame.K_UP, pygame.K_LEFT):
                self.journal_index = (self.journal_index - 1) % len(self.state.notes)
        elif self.mode == "inventory" and self.state.inventory:
            if key in (pygame.K_DOWN, pygame.K_RIGHT):
                self.inventory_index = (self.inventory_index + 1) % len(self.state.inventory)
            elif key in (pygame.K_UP, pygame.K_LEFT):
                self.inventory_index = (self.inventory_index - 1) % len(self.state.inventory)
        elif self.mode == "badge" and key in (pygame.K_1, pygame.K_2):
            self.perform("pry" if key == pygame.K_1 else "gap")
        elif self.mode == "desk" and key == pygame.K_f:
            self.start_scan()
        elif self.mode == "clearance" and key in (pygame.K_RETURN, pygame.K_e):
            self.perform("enter_control")
        elif self.mode == "complete" and key in (pygame.K_RETURN, pygame.K_e):
            self.perform("enter_corridor")
        elif self.mode == "rejected" and key == pygame.K_RETURN:
            self.open_calibration()
        elif self.mode == "calibration":
            if self.state.calibration_failures >= 3:
                if pygame.K_1 <= key <= pygame.K_3:
                    self.perform(f"fallback_{key - pygame.K_1}")
            elif key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                self.code_input = self.code_input[:-1]
            elif key == pygame.K_RETURN:
                self.submit_code()
            else:
                character = getattr(event, "unicode", "")
                if not character and pygame.K_0 <= key <= pygame.K_9:
                    character = str(key - pygame.K_0)
                if len(character) == 1 and character in "0123456789" and len(self.code_input) < 4:
                    self.code_input += character
        elif self.mode == "results" and key in (pygame.K_e, pygame.K_RETURN):
            self.mode = "board"
        elif key == pygame.K_RETURN and self.mode in ("restored", "door", "pause", "message", "diary_results", "rubble_results", "ready"):
            self.close()

    def update(self, direction, dt):
        self.toast_time = max(0, self.toast_time - dt)
        self.flash_time = max(0, self.flash_time - dt)
        self.world.update(direction if self.mode == "world" else (0, 0), dt)
        if self.mode == "transition":
            self.transition_time += dt
            if self.transition_time >= 0.25 and not self.transition_applied:
                self.world.enter(*self.pending_room)
                self.transition_applied = True
            if self.transition_time >= 0.5:
                self.mode = "world"
                self.pending_room = None
        if self.mode == "scan":
            self.scan_time += dt
            if self.scan_time >= self.SCAN_DURATION:
                if self.scan_target == "breaker":
                    self.state.finish_scan()
                    self.mode = "results"
                elif self.scan_target == "diary":
                    self.state.recover_diary()
                    self.mode = "diary_results"
                else:
                    self.mode = "rubble_results"
        if self.power_transition > 0:
            self.power_transition = max(0, self.power_transition - dt)
            # Reading a journal does not unexpectedly close it when the timer ends.
            if self.power_transition == 0 and self.mode == "board":
                self.mode = "restored"

    def draw(self, canvas, mouse=None):
        self.world.draw(canvas, show_hint=False)
        if self.state.power and self.world.room_id == "lobby":
            canvas.blit(self.online_glow, (405, 240), special_flags=pygame.BLEND_RGB_ADD)
            pygame.draw.rect(canvas, (99, 204, 166), (500, 377, 238, 3))
            pygame.draw.rect(canvas, (110, 204, 168), (403, 286, 4, 15))
        if self.world.room_id == "lobby":
            for i, locked in enumerate(self.state.relays):
                center = (246 + i * 31, 245)
                pygame.draw.circle(canvas, (28, 37, 33), center, 9)
                pygame.draw.circle(canvas, (101, 208, 175) if locked else (225, 165, 78), center, 5)
        elif self.world.room_id == "corridor":
            pygame.draw.rect(canvas, (108, 213, 170) if self.state.badge else (223, 156, 73), (829, 281, 5, 11))
            if self.state.calibrated:
                pygame.draw.rect(canvas, (153, 225, 179), (1033, 281, 66, 2))
            if self.state.badge and self.collected_patch is not None:
                canvas.blit(self.collected_patch, (370, 545), (370, 545, 49, 34))
        self.ui.draw(canvas, self, mouse)
        if self.mode == "transition":
            fade = pygame.Surface(SIZE)
            fade.fill((3, 11, 16))
            fade.set_alpha(round(255 * max(0, 1 - abs(self.transition_time - 0.25) / 0.25)))
            canvas.blit(fade, (0, 0))


def present(screen, canvas):
    rect = viewport(screen.get_size())
    screen.fill((5, 11, 16))
    screen.blit(pygame.transform.scale(canvas, rect.size), rect)
    pygame.display.flip()


def main():
    parser = argparse.ArgumentParser(description="The Way Home: prologue, lobby and ruins chapter")
    parser.add_argument("--chapter", choices=("lobby", "ruins"), help="Start directly in a chapter, skipping the prologue")
    parser.add_argument("--skip-prologue", action="store_true", help="Start in the lobby immediately")
    parser.add_argument("--frames", type=int, default=0)
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--demo", action="store_true", help="Walk a preview route")
    args = parser.parse_args()
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(SIZE, pygame.RESIZABLE)
        pygame.display.set_caption("The Way Home | The ruined base")
        canvas = pygame.Surface(SIZE).convert()
        from .session import Adventure
        game = Adventure(chapter=args.chapter or "lobby", play_prologue=args.chapter is None and not args.skip_prologue)
        clock = pygame.time.Clock()
        frame = 0
        while game.running:
            dt = 1 / 60 if args.headless else min(clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                game.handle_event(event, screen.get_size())
            keys = pygame.key.get_pressed()
            direction = (
                int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
                int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP]),
            )
            if not pygame.key.get_focused():
                direction = (0, 0)
            if args.demo:
                direction = ((-1, 0), (0, -1), (1, 0), (0, 1))[(frame // 120) % 4]
            game.update(direction, dt)
            game.draw(canvas, canvas_position(pygame.mouse.get_pos(), screen.get_size()))
            present(screen, canvas)
            frame += 1
            if args.frames and frame >= args.frames:
                break
        if args.screenshot:
            args.screenshot.parent.mkdir(parents=True, exist_ok=True)
            pygame.image.save(canvas, str(args.screenshot))
    finally:
        pygame.quit()
