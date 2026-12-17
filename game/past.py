"""Crossing, living-base choices, action-based FADE, and all five endings."""

import pygame

from .story import PANELS, ENDINGS, DIAGRAMS
from .rooms import ROOMS
from .world import ROOT, SIZE
from .cinematic_effects import CinematicEffects

DESTINATIONS = {"preparation_entry": "preparation", "coolant_entry": "coolant", "hall_entry": "hall", "canteen_entry": "canteen"}
EXCURSIONS = frozenset(DESTINATIONS.values())


class PastChapter:
    def __init__(self, app):
        self.app = app
        self.selection = 0
        self.answer = ""
        self.feedback = ""
        self.vent = 1
        self.after_transition = ""
        self.ending_time = 0.0
        self.ending_picture = None
        self.effects = CinematicEffects()

    @property
    def active(self):
        return self.app.mode.startswith("past_")

    @property
    def panel(self):
        return self.app.mode.removeprefix("past_")

    def show(self, name):
        self.app.mode = "past_" + name
        self.selection = 0
        self.feedback = ""
        if name in ("keypad", "override"):
            self.answer = ""

    def pay(self, amount=4):
        if not self.app.state.spend(amount):
            self.show_ending()
            return False
        return True

    def end(self, code, reason=""):
        self.app.state.end(code, reason)
        self.show_ending()

    def show_ending(self):
        self.show("ending")
        self.ending_time = 0.0
        code = self.app.state.ending
        if code in ("A", "B"):
            self.app.play_sound("confirm")
        elif code == "E":
            self.app.play_sound("crossing")
        filename = {"A": "ending-home.png", "B": "ending-home.png", "C": "past-canteen.png", "D": "past-hall.png"}.get(code)
        self.ending_picture = pygame.image.load(ROOT / "assets" / filename).convert() if filename else None
        self.app.pending_room = None
        self.after_transition = ""
        self.app.checkpoint()

    def crossing(self):
        if not self.app.state.calibrated or self.app.state.past:
            return
        self.app.state.add_note("crossing_rules")
        self.app.state.add_note("archive_promise")
        self.show("rules")

    def cross(self):
        state = self.app.state
        if not state.calibrated or state.past or state.ending:
            return
        state.past = True
        state.fade = 0
        self.after_transition = "arrival"
        self.app.travel("past_lobby", duration=2.4)

    def visit(self, room):
        if room not in EXCURSIONS or self.app.world.room_id != "past_corridor":
            return
        if not self.pay():
            return
        state = self.app.state
        if room == "coolant":
            state.technician_hidden = False
            state.coolant_failures = 0
            self.after_transition = "technician" if state.coolant_unlocked else "coolant"
        elif room == "canteen":
            self.after_transition = "canteen"
        self.app.travel(room)

    def leave(self):
        if self.app.world.room_id in EXCURSIONS and self.pay():
            self.app.state.technician_hidden = False
            self.app.travel("past_corridor")

    def on_arrival(self):
        if self.after_transition:
            name, self.after_transition = self.after_transition, ""
            self.show(name)

    def interact(self, target):
        if target == "past_corridor":
            self.app.travel("past_corridor")
        elif target == "past_foyer":
            self.app.travel("past_lobby")
        elif target in DESTINATIONS:
            self.visit(DESTINATIONS[target])
        elif target == "past_return":
            self.leave()
        elif target == "david":
            self.show("waiting" if self.app.state.david_ready else "identity")
        elif target == "technician":
            self.show("technician" if self.app.state.coolant_unlocked else "coolant")
        elif target and target.startswith("vent_"):
            if not self.app.state.coolant_unlocked:
                self.show("coolant")
            elif not self.app.state.technician_hidden:
                self.show("technician")
            else:
                self.vent = int(target[-1])
                self.show("valve")
        elif target == "override_console":
            self.show("experiment")
        elif target == "younger_self":
            self.show("canteen")
        else:
            self.app.notify("Move close to a door, person, valve, or console. E to interact.")

    def choices(self):
        if self.panel == "ending":
            return [("restart_game", "Restart from the beginning"), ("quit_game", "Quit")]
        if self.panel == "diagrams":
            return [("coolant", "Return to the maintenance lock")]
        if self.panel == "keypad":
            return [("submit_answer", "Unlock door"), ("coolant", "Back")]
        if self.panel == "override":
            if self.app.state.override_failures >= 3:
                return [("wrong", "Fame"), ("home", "To go home"), ("wrong", "Endless energy"), ("wrong", "Power")]
            return [("submit_answer", "Submit passphrase"), ("experiment", "Back")]
        options = PANELS.get(self.panel, ("", "", []))[2]
        return [(action, label) for action, label in options if action != "diary" or self.app.state.diary]

    def choose(self, index):
        options = self.choices()
        if 0 <= index < len(options):
            self.act(options[index][0])

    def act(self, action):
        state = self.app.state
        if not self.active:
            return
        if action == "close":
            self.app.mode = "world"
        elif action == "gate":
            self.show("gate")
        elif action == "cross":
            self.cross()
        elif action == "step_back":
            self.end("E", "You stepped back after committing to the unresolved crossing.")
        elif action == "leave":
            self.leave()
        elif action == "truth":
            if self.pay():
                self.show("creed")
        elif action == "lie":
            if self.pay():
                self.show("lie")
        elif action == "promise":
            if self.pay():
                self.show("evidence")
        elif action in ("photo", "diary"):
            if not state.david_ready and (action != "diary" or state.diary) and self.pay():
                state.david_ready = True
                state.cosign = action == "diary"
                state.add_note("david_cosign" if state.cosign else "david_permission")
                self.show("cosign" if state.cosign else "permission")
        elif action == "wait":
            state.technician_hidden = True
            self.app.mode = "world"
            self.app.notify("The technician turns away. Approach a labelled valve and press E.")
        elif action == "caught":
            if self.pay(19):
                self.show("caught")
        elif action == "vent":
            if state.coolant_unlocked and state.technician_hidden and self.pay():
                if self.vent == 2:
                    self.end("C")
                else:
                    self.app.mode = "world"
                    self.app.notify("The vent equalises silently. That was not Zhou's vent. +4 FADE.")
        elif action == "override":
            self.show("override" if state.david_ready else "locked")
        elif action == "rush":
            if self.pay():
                self.end("D")
        elif action == "approach":
            self.end("E", "Direct contact with your younger self collapses the crossing.")
        elif action in ("submit_answer", "home", "wrong"):
            self.submit(action)
        elif action == "restart_game":
            self.app.mode = "restart"
            self.app.perform("restart")
        elif action == "quit_game":
            self.app.running = False
        elif action in PANELS or action in ("diagrams", "keypad"):
            self.show(action)
        self.app.checkpoint()

    def submit(self, action="submit_answer"):
        state = self.app.state
        if self.panel == "keypad":
            if self.answer == "1473":
                state.coolant_unlocked = True
                state.add_note("coolant_code")
                self.show("technician")
                self.app.checkpoint()
            else:
                state.coolant_failures += 1
                self.answer = ""
                self.feedback = "Incorrect. Reading and retries are free."
                if state.coolant_failures >= 4:
                    self.feedback = "The shapes form 1, 4, 7, 3. Enter 1473."
                elif state.coolant_failures >= 2:
                    self.feedback = "Each connected shape is a handwritten digit."
        elif self.panel == "override" and state.david_ready:
            answer = "".join(character.lower() for character in self.answer if character.isalnum())
            correct = action == "home" or (state.override_failures < 3 and answer in ("home", "gohome", "togohome"))
            if correct:
                if self.pay():
                    self.end("A" if state.cosign else "B")
            else:
                state.override_failures += 1
                self.answer = ""
                self.feedback = "Think of David's archive interview. No FADE cost."
                if state.override_failures >= 2:
                    self.feedback = 'DAVID: "I\'m building a way home."'

    def handle_event(self, event):
        if event.type == pygame.TEXTINPUT and self.panel in ("keypad", "override"):
            # KEYDOWN is the single text source below, avoiding double entry.
            return
        if event.type != pygame.KEYDOWN or getattr(event, "repeat", False):
            return
        key = event.key
        text_entry = self.panel == "keypad" or (self.panel == "override" and self.app.state.override_failures < 3)
        if text_entry:
            if key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                self.answer = self.answer[:-1]
            elif key == pygame.K_RETURN:
                self.submit()
            elif key == pygame.K_ESCAPE:
                self.show("coolant" if self.panel == "keypad" else "experiment")
            else:
                text = getattr(event, "unicode", "")
                limit = 4 if self.panel == "keypad" else 40
                if text and text.isprintable() and (self.panel != "keypad" or text in "0123456789"):
                    self.answer = (self.answer + text)[:limit]
            return
        options = self.choices()
        if pygame.K_1 <= key <= pygame.K_5:
            self.choose(key - pygame.K_1)
        elif key in (pygame.K_UP, pygame.K_LEFT):
            self.selection = (self.selection - 1) % max(1, len(options))
        elif key in (pygame.K_DOWN, pygame.K_RIGHT):
            self.selection = (self.selection + 1) % max(1, len(options))
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            self.choose(self.selection)
        elif key == pygame.K_ESCAPE:
            if self.panel in ("identity", "creed", "evidence", "cosign", "permission", "waiting", "caught", "canteen", "experiment", "locked", "assault", "coolant"):
                self.leave()
            elif self.panel == "diagrams":
                self.show("coolant")
            elif self.panel in ("arrival", "rules", "valve", "technician"):
                self.app.mode = "world"
            # The will gate and endings require an explicit choice.

    def update(self, dt):
        if self.panel == "ending":
            self.ending_time += dt
        if self.app.state.past and not self.app.state.ending and self.app.world.room_id == "canteen" and self.app.mode == "world":
            younger = next((x, y) for name, x, y in ROOMS["canteen"]["actors"] if name == "younger")
            if self.app.world.player.position.distance_to(younger) < 48:
                self.end("E", "You walked into direct contact with your younger self.")

    def draw_signs(self, canvas):
        ui = self.app.ui
        for label, x, y in ROOMS[self.app.world.room_id].get("signs", []):
            width = ui.fonts[20].size(label)[0] + 22
            pygame.draw.rect(canvas, (13, 42, 47), (x - width // 2, y - 12, width, 26))
            pygame.draw.rect(canvas, (116, 151, 138), (x - width // 2, y - 12, width, 26), 1)
            ui.text(canvas, label, (x, y), 20, (233, 207, 153), center=True)

    def draw(self, canvas):
        ui, state = self.app.ui, self.app.state
        if self.panel == "ending":
            if self.ending_picture:
                zoom = 1 + min(self.ending_time, 20) * 0.001
                picture = pygame.transform.scale(self.ending_picture, (round(SIZE[0] * zoom), round(SIZE[1] * zoom)))
                canvas.blit(picture, picture.get_rect(center=(640, 360)))
            motes = self.effects.draw("quiet", self.ending_time)
            canvas.blit(pygame.transform.scale(motes, SIZE), (0, 0))
            name, body = ENDINGS[state.ending]
            if state.ending_reason:
                body += "\n\n" + state.ending_reason
            title = f"ENDING {state.ending} / {name}"
            title_width = ui.fonts[42].size(title)[0] + 40
            plate = pygame.Surface((title_width, 65), pygame.SRCALPHA)
            plate.fill((4, 17, 23, 225))
            canvas.blit(plate, (30, 24))
            ui.text(canvas, title, (50, 39), 42)
            band = pygame.Surface((1280, 328), pygame.SRCALPHA)
            band.fill((4, 17, 23, 237))
            canvas.blit(band, (0, 392))
            ui.wrapped(canvas, body, (60, 413), 1160, 24, leading=27)
            for index, (_, label) in enumerate(self.choices()):
                ui.button(canvas, f"story_{index}", f"{index + 1}  {label}", (60 + index * 600, 664, 560, 40), accent=index == self.selection)
            return
        elif self.panel in ("keypad", "override"):
            title = "MAINTENANCE KEYPAD" if self.panel == "keypad" else "DESIGNER OVERRIDE"
            body = "Rebuild the four symbols. Enter the four-digit code." if self.panel == "keypad" else "WHAT DOES THE CREATOR DESIRE?"
        elif self.panel == "diagrams":
            title, body = "ZHOU'S COORDINATE DIAGRAMS", "Read each grid as one handwritten digit, from left to right. Coordinates are joined in order."
        else:
            title, body = PANELS[self.panel][:2]
            if self.panel == "valve":
                title = f"COOLANT — VENT {self.vent}"
        ui.frame(canvas, title, f"REWINDER / {'FADE ' + str(state.fade) + '%' if state.past else 'CROSSING PROTOCOL'}")
        # The mandatory-choice screens cannot be dismissed by the generic ESC button.
        if self.panel in ("gate", "ending"):
            ui.buttons.pop("close", None)
            pygame.draw.rect(canvas, (26, 43, 49), (1062, 106, 62, 39))
        if self.panel == "diagrams":
            ui.wrapped(canvas, body, (180, 208), 920, 24, leading=28)
            for index, points in enumerate(DIAGRAMS):
                left, top, step = 195 + index * 228, 275, 24
                for gx in range(7):
                    for gy in range(7):
                        pygame.draw.circle(canvas, (78, 111, 115), (left + gx * step, top + (6 - gy) * step), 2)
                vertices = [(left + x * step, top + (6 - y) * step) for x, y in points]
                pygame.draw.lines(canvas, (226, 188, 116), False, vertices, 3)
                for point in vertices:
                    pygame.draw.circle(canvas, (151, 228, 208), point, 4)
                ui.text(canvas, f"{index + 1:02d}   x: 0–6 / y: 0–6", (left, 447), 18)
                coordinates = " ".join(f"({x},{y})" for x, y in points)
                ui.wrapped(canvas, coordinates, (left, 474), 205, 18, leading=20)
        else:
            ui.wrapped(canvas, body, (185, 211), 905, 26, leading=31)
        if self.panel in ("keypad", "override") and not (self.panel == "override" and state.override_failures >= 3):
            pygame.draw.rect(canvas, (7, 23, 29), (190, 315, 895, 59))
            ui.text(canvas, (self.answer or "_") + (" |" if int(self.app.world.time * 2) % 2 == 0 else ""), (208, 329), 32, (126, 224, 202))
            ui.text(canvas, "TYPE ANSWER  /  BACKSPACE delete  /  ENTER submit", (190, 392), 20)
        if self.feedback:
            ui.wrapped(canvas, self.feedback, (190, 424), 895, 24, (237, 188, 109), 29)
        options = self.choices()
        top = 604 - (len(options) - 1) * 47
        for index, (_, label) in enumerate(options):
            ui.button(canvas, f"story_{index}", f"{index + 1}  {label}", (182, top + index * 47, 916, 41), accent=index == self.selection)
