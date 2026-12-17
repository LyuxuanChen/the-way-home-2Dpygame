"""Pygame-native panels: weathered metal controls and a paper field journal."""

import random
import pygame

from .state import CLUES, ITEMS, LEVER_NAMES, RELAY_NAMES, seal_time
from .rooms import ROOMS, PROMPTS
from .typography import ui_font, wrap_lines
from .progress import ACHIEVEMENTS
from .story import ENDINGS

INK = (47, 48, 43)
TEXT = (217, 226, 215)
MUTED = (145, 169, 167)
AMBER = (232, 181, 101)
TEAL = (112, 207, 190)


class UI:
    def __init__(self):
        self.fonts = {size: ui_font(size, bold=size >= 32) for size in (18, 20, 22, 24, 26, 28, 32, 36, 42, 52)}
        self.serif = pygame.font.SysFont("georgia", 32)
        self.veil = pygame.Surface((1280, 720), pygame.SRCALPHA)
        self.veil.fill((3, 13, 19, 187))
        self.steel = self.texture((1016, 568), (26, 43, 49), 41, paper=False)
        self.paper = self.texture((1020, 568), (220, 206, 169), 417, paper=True)
        self.buttons = {}
        self.mouse = None
        self.frame_mode = None

    @staticmethod
    def texture(size, base, seed, paper):
        surface = pygame.Surface(size)
        surface.fill(base)
        rng = random.Random(seed)
        for _ in range(7000):
            delta = rng.randint(-12, 9) if paper else rng.randint(-5, 5)
            color = tuple(max(0, min(255, channel + delta)) for channel in base)
            surface.set_at((rng.randrange(size[0]), rng.randrange(size[1])), color)
        if not paper:
            for y in range(0, size[1], 4):
                pygame.draw.line(surface, (24, 40, 46), (0, y), (size[0], y))
        return surface

    def text(self, canvas, words, pos, size=24, color=TEXT, center=False):
        rendered = self.fonts[size].render(words, True, color)
        rect = rendered.get_rect(center=pos) if center else rendered.get_rect(topleft=pos)
        canvas.blit(rendered, rect)
        return rect

    def wrapped(self, canvas, text, pos, width, size=26, color=TEXT, leading=None):
        x, y = pos
        font = self.fonts[size]
        if leading is None:
            leading = font.get_linesize() + 5
        for line in wrap_lines(text, font, width):
            if line:
                self.text(canvas, line, (x, y), size, color)
            y += leading if line else leading // 2
        return y

    def button(self, canvas, action, label, rect, enabled=True, accent=False):
        rect = pygame.Rect(rect)
        self.buttons[action] = (rect, enabled)
        hover = enabled and self.mouse is not None and rect.collidepoint(self.mouse)
        fill = (44, 69, 73) if hover else (24, 44, 50)
        edge = AMBER if accent or hover else (81, 112, 113)
        if not enabled:
            fill, edge = (31, 41, 43), (58, 70, 72)
        pygame.draw.rect(canvas, fill, rect, border_radius=3)
        pygame.draw.rect(canvas, edge, rect, 1, border_radius=3)
        self.text(canvas, label, rect.center, 22, TEXT if enabled else (110, 125, 125), center=True)

    def action_at(self, point):
        for action, (rect, enabled) in reversed(list(self.buttons.items())):
            if enabled and rect.collidepoint(point):
                return action
        return None

    def frame(self, canvas, title, subtitle=""):
        canvas.blit(self.veil, (0, 0))
        pygame.draw.rect(canvas, (0, 7, 10), (141, 94, 1016, 568))
        canvas.blit(self.steel, (132, 84))
        pygame.draw.rect(canvas, (103, 126, 123), (132, 84, 1016, 568), 2)
        pygame.draw.rect(canvas, (173, 138, 85), (142, 94, 996, 548), 1)
        for x in (153, 1127):
            for y in (105, 630):
                pygame.draw.circle(canvas, (104, 116, 111), (x, y), 4)
                pygame.draw.line(canvas, (30, 46, 48), (x - 2, y), (x + 2, y))
        self.text(canvas, subtitle or "REWINDER / MAINTENANCE SYSTEMS", (172, 110), 18, MUTED)
        self.text(canvas, title, (172, 139), 42)
        self.button(canvas, "close", "ESC", (1065, 110, 54, 32))
        pygame.draw.line(canvas, (79, 107, 108), (172, 188), (1108, 188))

    def draw_hud(self, canvas, app):
        plate = pygame.Surface((460, 91), pygame.SRCALPHA)
        plate.fill((5, 19, 25, 214))
        canvas.blit(plate, (24, 20))
        pygame.draw.rect(canvas, AMBER, (24, 20, 3, 91))
        self.text(canvas, "THE WAY HOME", (42, 31), 32)
        self.text(canvas, ROOMS[app.world.room_id]["title"], (43, 60), 18, TEAL)
        self.text(canvas, app.objective, (43, 84), 20, TEXT)
        status = "MAIN GRID ONLINE" if app.state.power else "MAIN GRID OFFLINE"
        if app.state.past:
            status = f"FADE {app.state.fade:02d}%  /  ACTION-BASED"
        self.button(canvas, "journal", f"J  JOURNAL   /   {len(app.state.notes):02d}", (1032, 24, 224, 39))
        self.button(canvas, "inventory", f"I  INVENTORY   /   {len(app.state.inventory):02d}", (1032, 106, 224, 35))
        self.text(canvas, status, (1036, 78), 20, TEAL if app.state.power else AMBER)
        if app.state.past:
            pygame.draw.rect(canvas, (42, 63, 65), (1034, 98, 220, 4))
            pygame.draw.rect(canvas, AMBER if app.state.fade < 76 else (229, 107, 91), (1034, 98, round(220 * app.state.fade / 100), 4))
        footer = pygame.Surface((1280, 43), pygame.SRCALPHA)
        footer.fill((3, 15, 21, 221))
        canvas.blit(footer, (0, 677))
        self.text(canvas, "WASD / ARROWS  Walk     E  Interact     F  Scan     J  Journal     I  Inventory     ESC  Pause", (30, 691), 20, MUTED)
        target = app.nearby()
        if target:
            label = PROMPTS[target]
            width = self.fonts[24].size(label)[0] + 42
            rect = pygame.Rect(640 - width // 2, 628, width, 36)
            pygame.draw.rect(canvas, (10, 31, 37), rect, border_radius=4)
            pygame.draw.rect(canvas, (102, 156, 150), rect, 1, border_radius=4)
            self.text(canvas, label, rect.center, 24, TEXT, center=True)
        if app.toast_time > 0:
            width = self.fonts[24].size(app.toast)[0] + 46
            rect = pygame.Rect(640 - width // 2, 570, width, 42)
            pygame.draw.rect(canvas, (12, 34, 39), rect, border_radius=4)
            self.text(canvas, app.toast, rect.center, 24, AMBER, center=True)

    def draw_inspect(self, canvas, app):
        self.frame(canvas, "DEAD BREAKER BOARD", "LOCAL SYSTEM / MANUAL RECOVERY")
        self.wrapped(canvas, "The main grid is dead. Four unlabelled manual levers project from a shielded panel. Their wiring is completely hidden behind industrial plating.", (190, 226), 890, 28, leading=36)
        self.wrapped(canvas, "Your scanner can recover the faded instructions on the casing." if not app.state.scanned else "Scan complete. The control interlock has released. The recovered clues are in your journal.", (190, 368), 890, 26, AMBER, 34)
        self.button(canvas, "scan", "F  SCAN CASING", (190, 532, 274, 57))
        self.button(canvas, "operate", "E  OPEN CONTROLS", (485, 532, 300, 57), enabled=app.state.scanned, accent=app.state.scanned)
        self.text(canvas, "SCAN REQUIRED" if not app.state.scanned else "J  READ JOURNAL", (823, 551), 22, MUTED)

    def draw_breaker(self, canvas, app):
        state = app.state
        self.frame(canvas, "BLACK-BOX ACTUATOR PANEL", f"MANUAL CONTROL / {state.moves:02d} LEVER PULLS")
        for i, (name, locked) in enumerate(zip(RELAY_NAMES, state.relays)):
            x = 194 + i * 225
            rect = pygame.Rect(x, 210, 205, 77)
            pygame.draw.rect(canvas, (15, 29, 33), rect)
            pygame.draw.rect(canvas, (65, 92, 94), rect, 1)
            color = TEAL if locked else AMBER
            self.text(canvas, name, (x + 16, 224), 26)
            self.text(canvas, "LOCKED" if locked else "TRIPPED", (x + 16, 257), 20, color)
            pygame.draw.circle(canvas, (28, 57, 55) if locked else (64, 48, 29), (x + 174, 247), 17)
            pygame.draw.circle(canvas, color, (x + 174, 247), 9)
            pygame.draw.circle(canvas, (233, 239, 211), (x + 172, 244), 2)
        for i, name in enumerate(LEVER_NAMES):
            x = 194 + i * 225
            rect = pygame.Rect(x, 309, 205, 185)
            selected = app.selected_lever == i
            pygame.draw.rect(canvas, (33, 51, 55), rect)
            pygame.draw.rect(canvas, AMBER if selected else (64, 88, 91), rect, 2 if selected else 1)
            if not state.power:
                self.buttons[f"lever_{i}"] = (rect, True)
            rail = pygame.Rect(x + 86, 334, 33, 99)
            pygame.draw.rect(canvas, (9, 20, 25), rail, border_radius=6)
            pygame.draw.rect(canvas, (83, 103, 102), rail, 2, border_radius=6)
            down = state.throws[i]
            knob_y = 402 if down else 351
            if app.flash_lever == i and app.flash_time > 0:
                amount = 1 - app.flash_time / 0.18
                knob_y = round((351 if down else 402) * (1 - amount) + knob_y * amount)
            pygame.draw.line(canvas, (154, 156, 133), (x + 102, 426), (x + 102, knob_y), 8)
            pygame.draw.rect(canvas, (160, 104, 52), (x + 76, knob_y - 8, 52, 19), border_radius=3)
            pygame.draw.rect(canvas, AMBER, (x + 78, knob_y - 7, 48, 3))
            self.text(canvas, f"{i + 1}  {name}", (x + 103, 464), 24, TEAL if state.power else TEXT, center=True)
        self.wrapped(canvas, "ALL RELAYS LOCKED. MAIN POWER RESTORED." if state.power else state.hint, (194, 516), 880, 22, TEAL if state.power else MUTED, 26)
        self.text(canvas, "1-4 / CLICK  Pull lever     LEFT / RIGHT  Select     ENTER  Pull     J  Journal", (194, 606), 20, MUTED)

    def draw_journal(self, canvas, app):
        canvas.blit(self.veil, (0, 0))
        pygame.draw.rect(canvas, (7, 16, 20), (139, 83, 1020, 568))
        canvas.blit(self.paper, (130, 74))
        pygame.draw.rect(canvas, (108, 82, 47), (130, 74, 1020, 568), 3)
        pygame.draw.rect(canvas, (130, 101, 64), (453, 76, 12, 564))
        pygame.draw.line(canvas, (174, 150, 106), (473, 90), (473, 626), 2)
        canvas.blit(self.serif.render("FIELD JOURNAL", True, INK), (164, 103))
        self.text(canvas, "RECOVERED CLUES", (166, 155), 20, (103, 84, 54))
        self.button(canvas, "close", "ESC", (1067, 104, 54, 32))
        if not app.state.notes:
            self.wrapped(canvas, "No clues recorded yet.\n\nWalk to the breaker on the left wall and scan its casing.", (166, 215), 253, 24, INK)
            self.wrapped(canvas, "The pages are still empty.", (510, 232), 565, 32, INK, 39)
        else:
            app.journal_index = min(app.journal_index, len(app.state.notes) - 1)
            start = app.journal_index // 4 * 4
            for i in range(start, min(start + 4, len(app.state.notes))):
                clue_id = app.state.notes[i]
                rect = pygame.Rect(156, 201 + (i - start) * 83, 278, 70)
                self.buttons[f"note_{i}"] = (rect, True)
                if app.journal_index == i:
                    pygame.draw.rect(canvas, (200, 182, 139), rect)
                    pygame.draw.rect(canvas, (141, 111, 67), rect, 1)
                self.wrapped(canvas, CLUES[clue_id][0], (169, rect.y + 13), 248, 24, INK, 26)
            title, body = CLUES[app.state.notes[app.journal_index]]
            self.wrapped(canvas, title.upper(), (510, 168), 565, 32, INK, 37)
            pygame.draw.line(canvas, (159, 133, 89), (510, 242), (1094, 242))
            self.wrapped(canvas, body, (510, 269), 565, 28, INK, 36)
            self.text(canvas, f"{app.journal_index + 1:02d} / {len(app.state.notes):02d}", (1050, 601), 20, (120, 94, 58))
        self.text(canvas, "UP / DOWN  Select clue     J / ESC  Close", (164, 604), 20, (103, 84, 54))

    def draw_inventory(self, canvas, app):
        canvas.blit(self.veil, (0, 0))
        canvas.blit(self.paper, (130, 74))
        pygame.draw.rect(canvas, (108, 82, 47), (130, 74, 1020, 568), 3)
        pygame.draw.line(canvas, (148, 119, 78), (457, 92), (457, 625), 2)
        canvas.blit(self.serif.render("INVENTORY", True, INK), (164, 103))
        self.text(canvas, "RECOVERED OBJECTS", (166, 155), 20, (103, 84, 54))
        self.button(canvas, "close", "ESC", (1067, 104, 54, 32))
        if not app.state.inventory:
            self.wrapped(canvas, "Your satchel is empty.", (166, 221), 250, 26, INK)
            self.wrapped(canvas, "Objects you recover will be kept here.", (510, 240), 550, 28, INK)
        else:
            app.inventory_index = min(app.inventory_index, len(app.state.inventory) - 1)
            for i, item_id in enumerate(app.state.inventory):
                rect = pygame.Rect(156, 201 + i * 83, 278, 70)
                self.buttons[f"item_{i}"] = (rect, True)
                if app.inventory_index == i:
                    pygame.draw.rect(canvas, (200, 182, 139), rect)
                    pygame.draw.rect(canvas, (141, 111, 67), rect, 1)
                self.wrapped(canvas, ITEMS[item_id][0], (169, rect.y + 13), 248, 24, INK, 26)
            item_id = app.state.inventory[app.inventory_index]
            title, body = ITEMS[item_id]
            self.text(canvas, title.upper(), (510, 175), 32, INK)
            pygame.draw.line(canvas, (159, 133, 89), (510, 233), (1094, 233))
            if item_id == "lin_badge":
                card = pygame.Rect(525, 283, 175, 232)
                pygame.draw.rect(canvas, (162, 149, 119), card.move(4, 5), border_radius=7)
                pygame.draw.rect(canvas, (230, 221, 192), card, border_radius=7)
                pygame.draw.rect(canvas, (89, 110, 106), (539, 297, 147, 27))
                self.text(canvas, "REWINDER", (612, 311), 22, TEXT, center=True)
                pygame.draw.rect(canvas, (161, 173, 161), (560, 338, 105, 106))
                pygame.draw.circle(canvas, (92, 110, 107), (612, 371), 20)
                pygame.draw.ellipse(canvas, (92, 110, 107), (576, 389, 72, 49))
                self.text(canvas, "DR. LIN", (612, 464), 26, INK, center=True)
                self.text(canvas, "LEGACY STAFF", (612, 493), 18, INK, center=True)
            elif item_id == "personal_photo":
                pygame.draw.rect(canvas, (232, 215, 173), (525, 282, 166, 218))
                pygame.draw.rect(canvas, (59, 94, 96), (538, 295, 140, 164))
                app.world.load_cast()
                portrait = app.world.cast["lin"]
                canvas.blit(portrait, portrait.get_rect(midbottom=(608, 457)))
                self.text(canvas, "LIN", (607, 477), 22, INK, center=True)
            else:
                for inset in (10, 5, 0):
                    pygame.draw.rect(canvas, (161, 139, 97), (529 + inset, 286 + inset, 166, 218))
                pygame.draw.rect(canvas, (232, 215, 173), (525, 282, 166, 218))
                self.text(canvas, "Revised: 04:16", (540, 306), 24, INK)
                for row in range(6):
                    pygame.draw.line(canvas, (166, 142, 98), (541, 354 + row * 20), (673 - row % 2 * 15, 354 + row * 20))
            self.wrapped(canvas, body, (733, 279), 361, 26, INK)
        self.text(canvas, "Up / Down Select item  ·  I / Esc Close", (164, 604), 20, (103, 84, 54))

    def draw_calibration(self, canvas, app):
        self.frame(canvas, "CORE CALIBRATION", "ANTI-TAMPER MODE / REVISED TARGET REQUIRED")
        if app.state.calibration_failures >= 3:
            self.wrapped(canvas, "RECOVERY MODE: Choose the sealed form of David's revised test time.", (190, 225), 850, 28, TEXT, 36)
            for i, code in enumerate(("2100", "0416", "2322")):
                self.button(canvas, f"fallback_{i}", f"{i + 1}    {code}", (390, 323 + i * 76, 500, 57), accent=i == 0)
            self.text(canvas, "J  Consult journal     ESC  Leave console", (190, 606), 22, MUTED)
            return
        pygame.draw.rect(canvas, (12, 29, 34), (190, 216, 488, 77))
        self.text(canvas, "LAST SELF-TEST", (208, 228), 18, MUTED)
        self.text(canvas, f"INPUT 1234    >    ECHO {seal_time('1234')}", (208, 255), 28, TEAL)
        self.wrapped(canvas, "David's handwritten card:\n\nCount the digits in order:\n+ shift, - shift, x shift, / shift.\n\nThen let the shadows cross:\n1st trades with 3rd; 2nd with 4th.", (195, 316), 480, 26, TEXT, 29)
        pygame.draw.rect(canvas, (8, 26, 31), (724, 216, 368, 144))
        pygame.draw.rect(canvas, (61, 125, 119), (724, 216, 368, 144), 1)
        self.text(canvas, "SEALED TARGET", (747, 232), 20, MUTED)
        for i in range(4):
            slot = pygame.Rect(752 + i * 79, 269, 64, 65)
            pygame.draw.rect(canvas, (29, 57, 59), slot)
            self.text(canvas, app.code_input[i] if i < len(app.code_input) else "_", slot.center, 52, TEAL, center=True)
        for i, digit in enumerate("123456789"):
            self.button(canvas, f"digit_{digit}", digit, (744 + i % 3 * 113, 383 + i // 3 * 50, 100, 43))
        self.button(canvas, "backspace", "DELETE", (744, 533, 100, 43))
        self.button(canvas, "digit_0", "0", (857, 533, 100, 43))
        self.button(canvas, "submit", "ENTER", (970, 533, 100, 43), enabled=len(app.code_input) == 4, accent=True)
        self.text(canvas, "TYPE / CLICK  Digits     ENTER  Submit     J  Journal     ESC  Leave", (190, 606), 20, MUTED)

    def draw_message(self, canvas, app, title, text, buttons):
        self.frame(canvas, title)
        self.wrapped(canvas, text, (190, 230), 882, 28, TEXT, 37)
        for i, (action, label) in enumerate(buttons):
            self.button(canvas, action, label, (190 + i * 301, 554, 280, 54), accent=i == 0)

    def draw_scan(self, canvas, app):
        progress = min(1, app.scan_time / app.SCAN_DURATION)
        beam = pygame.Surface((1280, 720), pygame.SRCALPHA)
        origin = (round(app.world.player.position.x + 18), round(app.world.player.position.y - 80))
        focus = pygame.Rect(ROOMS[app.world.room_id]["scan_focus"][app.scan_target])
        pygame.draw.polygon(beam, (74, 226, 201, 26), (origin, focus.topleft, focus.bottomright))
        pygame.draw.rect(beam, (111, 241, 211, 200), focus, 2)
        y = focus.top + round(progress * (focus.height - 2))
        pygame.draw.line(beam, (154, 255, 222, 235), (focus.left + 2, y), (focus.right - 2, y), 2)
        canvas.blit(beam, (0, 0))
        pygame.draw.rect(canvas, (10, 32, 39), (417, 591, 446, 62), border_radius=4)
        label = {"breaker": "RECOVERING CASING INSCRIPTIONS", "rubble": "READING MATERIALS BENEATH DEBRIS", "diary": "RECOVERING EARLIER WRITING"}[app.scan_target]
        self.text(canvas, label, (439, 602), 22, TEAL)
        pygame.draw.rect(canvas, (39, 67, 72), (440, 632, 398, 4))
        pygame.draw.rect(canvas, TEAL, (440, 632, round(398 * progress), 4))
        self.text(canvas, "ESC  Cancel", (902, 617), 20, MUTED)

    def draw_progress(self, canvas, progress):
        self.frame(canvas, "Endings & achievements", "THE WAY HOME")
        endings = progress.endings
        achievements = progress.achievements
        self.text(canvas, "Endings reached", (184, 208), 24)
        self.text(canvas, f"{len(endings)} / {len(ENDINGS)}", (456, 208), 24, AMBER)
        self.text(canvas, "Achievements", (544, 208), 24)
        self.text(canvas, f"{len(achievements)} / {len(ACHIEVEMENTS)}", (1040, 208), 24, AMBER)

        for index, (code, (title, _)) in enumerate(ENDINGS.items()):
            reached = code in endings
            y = 246 + index * 53
            rect = pygame.Rect(184, y, 320, 45)
            pygame.draw.rect(canvas, (23, 45, 50), rect, border_radius=3)
            pygame.draw.rect(canvas, (171, 134, 78) if reached else (61, 84, 87), rect, 1, border_radius=3)
            pygame.draw.circle(canvas, AMBER if reached else (80, 102, 104), (203, y + 22), 5, 0 if reached else 1)
            label = f"{code}  {title}" if reached else "Undiscovered ending"
            self.text(canvas, label, (221, y + 11), 24, TEXT if reached else MUTED)

        for index, (key, (title, description)) in enumerate(ACHIEVEMENTS.items()):
            unlocked = key in achievements
            y = 246 + index * 46
            rect = pygame.Rect(544, y, 552, 41)
            pygame.draw.rect(canvas, (23, 45, 50), rect, border_radius=3)
            pygame.draw.rect(canvas, (171, 134, 78) if unlocked else (61, 84, 87), rect, 1, border_radius=3)
            pygame.draw.circle(canvas, AMBER if unlocked else (80, 102, 104), (563, y + 20), 5, 0 if unlocked else 1)
            self.text(canvas, title, (580, y + 1), 24, TEXT)
            self.text(canvas, description, (580, y + 21), 18, MUTED)
            self.text(canvas, "Unlocked" if unlocked else "Locked", (1014, y + 11), 18, AMBER if unlocked else MUTED)
        if progress.write_failed:
            self.text(canvas, "Progress could not be saved. Open this page again to retry.", (184, 623), 18, AMBER)

    def draw(self, canvas, app, mouse=None):
        self.buttons = {}
        self.frame_mode = app.mode
        self.mouse = mouse
        if app.past.active:
            app.past.draw(canvas)
        elif app.mode == "progress":
            self.draw_progress(canvas, app.progress)
        elif app.mode == "world":
            self.draw_hud(canvas, app)
        elif app.mode == "scan":
            self.draw_scan(canvas, app)
        elif app.mode == "inspect":
            self.draw_inspect(canvas, app)
        elif app.mode == "board":
            self.draw_breaker(canvas, app)
        elif app.mode == "journal":
            self.draw_journal(canvas, app)
        elif app.mode == "inventory":
            self.draw_inventory(canvas, app)
        elif app.mode == "calibration":
            self.draw_calibration(canvas, app)
        elif app.mode == "results":
            self.draw_message(canvas, app, "TWO CLUES RECOVERED", "The scanner reveals Zhou's faded warning and the panel's operating instructions. Both have been copied to your journal.\n\nThe manual-control interlock releases. You can now test the four levers.", [("journal", "J  READ CLUES"), ("operate", "E  OPEN CONTROLS"), ("close", "RETURN TO LOBBY")])
        elif app.mode == "restored":
            self.draw_message(canvas, app, "MAIN POWER RESTORED", f"Four magnetic locks snap into place. The relays hold, and the corridor circuit wakes.\n\nYou restored power in {app.state.moves} lever pulls. Check the control-room door when you are ready.", [("close", "ENTER  CONTINUE"), ("journal", "J  READ JOURNAL")])
        elif app.mode == "door":
            self.draw_message(canvas, app, "CONTROL-ROOM DOOR", "The door's power interlock is dark. The main grid must be restored before the corridor circuit can respond.", [("close", "ENTER  RETURN")])
        elif app.mode == "complete":
            self.draw_message(canvas, app, "A WAY FORWARD", "The corridor circuit responds. Beyond the cracked glass, a monitor stirs in the dark.\n\nThe lobby is restored. Somewhere in this ruined base, the Rewinder is waiting.", [("enter_corridor", "ENTER  CONTINUE"), ("close", "STAY IN LOBBY"), ("journal", "J  READ JOURNAL")])
        elif app.mode == "message":
            self.draw_message(canvas, app, app.message_title, app.message_text, [("close", "ENTER  CONTINUE"), ("inventory", "I  INVENTORY"), ("journal", "J  JOURNAL")])
        elif app.mode == "badge":
            self.draw_message(canvas, app, "A FAMILIAR PHOTOGRAPH", "Her staff badge is trapped beneath the collapsed panel. You recognize the photograph before you read the name.\n\nHow will you recover it?", [("pry", "1  PRY THE PANEL"), ("gap", "2  LOOK FOR A GAP"), ("close", "LEAVE IT FOR NOW")])
        elif app.mode == "rubble_results":
            text = "The scanner catches a glint of laminate beneath the metal. A staff badge is trapped at the edge of the panel. Examine the debris to retrieve it." if not app.state.badge else "Nothing remains beneath the panel. Dr. Lin's badge is safely in your satchel."
            self.draw_message(canvas, app, "DEBRIS SCAN COMPLETE", text, [("close", "ENTER  CONTINUE"), ("inventory", "I  INVENTORY")])
        elif app.mode == "clearance":
            self.draw_message(canvas, app, "LEGACY CLEARANCE ACCEPTED", "WELCOME BACK, DR. LIN.\n\nThe system still remembers her. The lock releases, and the control room opens.", [("enter_control", "ENTER  CONTROL ROOM"), ("close", "STAY IN CORRIDOR")])
        elif app.mode == "desk":
            self.draw_message(canvas, app, "DAVID'S DESK", "A ruined diary rests among the papers. Your scanner can recover its earlier writing." if not app.state.diary else "You have recovered David's revision and his private words. Both remain in your journal; the recovered pages are in your satchel.", [("scan", "F  SCAN DIARY"), ("journal", "J  READ JOURNAL"), ("close", "RETURN")])
        elif app.mode == "diary_results":
            self.draw_message(canvas, app, "DAVID'S DIARY RECOVERED", "Revised: 04:16.\nAfter tonight, everything is different. - D.\n\nA second note reads: You will need to remember the order of simple mathematical operations.\n\nThe revised time and his exact words are in your journal.", [("journal", "J  READ CLUES"), ("inventory", "I  RECOVERED PAGES"), ("close", "ENTER  CONTINUE")])
        elif app.mode == "rejected":
            hint = "Coordinate not on the mainline. No penalty; try again.\n\nFour equations, one shift: 1+?, 2-?, 3x?, 4/? - all four must agree."
            if app.state.calibration_failures >= 2:
                hint += "\n\nThe shift is 2. Do not forget the shadows cross at the end."
            self.draw_message(canvas, app, "CALIBRATION REJECTED", hint, [("retry", "ENTER  TRY AGAIN"), ("journal", "J  READ JOURNAL"), ("close", "LEAVE CONSOLE")])
        elif app.mode == "ready":
            self.draw_message(canvas, app, "COORDINATES LOCKED", "The hands settle at 04:16. Every past view settles with them, like dust.\n\nThe Rewinder is ready. Enter the crossing to reach the morning of the test. Read its rules before committing.", [("crossing", "ENTER  THE CROSSING"), ("journal", "J  READ JOURNAL"), ("close", "KEEP EXPLORING")])
        elif app.mode == "pause":
            self.draw_message(canvas, app, "PAUSED", "Walking and reading cost no FADE. Only travel and significant actions in the past advance it.\n\nCheckpoints are saved on room arrival and important story choices. F5 saves your current position; F9 restores your last checkpoint.", [("close", "RESUME"), ("restart_prompt", "NEW GAME"), ("quit", "QUIT")])
            self.button(canvas, "save", "F5 Save checkpoint", (190, 480, 210, 48))
            self.button(canvas, "load", "F9 Load checkpoint", (415, 480, 210, 48))
            audio_available = app.audio is not None and app.audio.available
            audio_label = "Audio unavailable"
            if audio_available:
                audio_label = "F8 Audio off" if app.audio.muted else "F8 Audio on"
            self.button(canvas, "audio", audio_label, (640, 480, 210, 48), enabled=audio_available)
            self.button(canvas, "progress", "Endings & achievements", (865, 480, 210, 48))
        elif app.mode == "restart":
            self.draw_message(canvas, app, "RESTART THE ADVENTURE?", "This will clear this session's discoveries, inventory, puzzle progress, and restored power, and start the adventure again.", [("restart", "START AGAIN"), ("close", "KEEP EXPLORING")])
        if app.mode != "world" and app.toast_time > 0 and not app.past.ending_playing:
            label = self.fonts[20].render(app.toast, True, AMBER)
            plate = label.get_rect(center=(640, 110 if app.mode == "past_ending" else 692)).inflate(26, 14)
            pygame.draw.rect(canvas, (9, 30, 36), plate, border_radius=3)
            canvas.blit(label, label.get_rect(center=plate.center))
