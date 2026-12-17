"""Shared room rendering and movement for The Way Home.

Run with Python 3.10+ and pygame-ce. All artwork is loaded relative to this file.
WASD / arrows move; Escape or the window close button exits.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
import random

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
from .rooms import ROOMS


ROOT = Path(__file__).resolve().parent.parent
SIZE = (1280, 720)
SPEED = 155.0
PLAYER_HEIGHT = 140

# Collision uses the character's feet, rather than the entire tall sprite.
# These coordinates describe the walkable floor in assets/lobby.png.
FLOOR = ROOMS["lobby"]["floor"]
OBSTACLES = [pygame.Rect(rect) for rect in ROOMS["lobby"]["obstacles"]]
SPAWN = ROOMS["lobby"]["spawn"]


def inside_polygon(point, polygon):
    """Even/odd polygon test, also suitable for an irregular room outline."""
    x, y = point
    inside = False
    previous = polygon[-1]
    for current in polygon:
        ax, ay = previous
        bx, by = current
        if (ay > y) != (by > y):
            crossing = (bx - ax) * (y - ay) / (by - ay) + ax
            if x < crossing:
                inside = not inside
        previous = current
    return inside


def can_stand(position, room_id="lobby", *, check_actors=True):
    room = ROOMS[room_id]
    # Four corners of a small footprint keep feet away from walls and furniture.
    for dx, dy in ((-12, -5), (12, -5), (-12, 5), (12, 5)):
        point = (position[0] + dx, position[1] + dy)
        if not inside_polygon(point, room["floor"]):
            return False
        if any(pygame.Rect(obstacle).collidepoint(point) for obstacle in room["obstacles"]):
            return False
    if check_actors:
        for name, x, y in room.get("actors", ()):
            # Combine the player's footprint with David's. The rest of the sprite
            # can overlap in screen space when the player walks behind him.
            if name == "david" and abs(position[0] - x) < 32 and abs(position[1] - y) < 17:
                return False
    return True


class Player:
    def __init__(self):
        self.position = pygame.Vector2(SPAWN)
        self.room_id = "lobby"
        self.facing = "down"
        self.distance = 0.0
        self.moving = False

    def update(self, direction, dt):
        direction = pygame.Vector2(direction)
        if direction.length_squared() > 1:
            direction = direction.normalize()
        if direction.length_squared():
            if abs(direction.x) > abs(direction.y):
                self.facing = "right" if direction.x > 0 else "left"
            else:
                self.facing = "down" if direction.y > 0 else "up"
        old = self.position.copy()
        delta = direction * SPEED * dt
        # Substeps prevent walking through furniture after a slow frame.
        steps = max(1, math.ceil(delta.length() / 3))
        for _ in range(steps):
            for axis in (0, 1):
                candidate = self.position.copy()
                candidate[axis] += delta[axis] / steps
                if can_stand(candidate, self.room_id):
                    self.position = candidate
        travelled = self.position.distance_to(old)
        self.distance += travelled
        self.moving = travelled > 0.01

    @property
    def frame(self):
        return int(self.distance / 18) % 4 if self.moving else 1


def load_walk_frames(path):
    sheet = pygame.image.load(path).convert_alpha()
    frames = {}
    cell_w, cell_h = sheet.get_width() // 4, sheet.get_height() // 4
    for row, facing in enumerate(("down", "left", "right", "up")):
        cells = []
        for column in range(4):
            cell = sheet.subsurface((column * cell_w, row * cell_h, cell_w, cell_h)).copy()
            bounds = cell.get_bounding_rect(min_alpha=32)
            if bounds.width < 3 or bounds.height < 3:
                raise ValueError(f"Empty sprite frame: {facing}, {column}")
            cells.append((cell, bounds))
        # A consistent scale within the row avoids frame-to-frame size changes.
        scale = PLAYER_HEIGHT / max(bounds.height for _, bounds in cells)
        row_frames = []
        for cell, bounds in cells:
            image = cell.subsurface(bounds).copy()
            dimensions = (max(1, round(image.get_width() * scale)), max(1, round(image.get_height() * scale)))
            row_frames.append(pygame.transform.scale(image, dimensions))
        frames[facing] = row_frames
    return frames


def make_glow(radius, color, strength):
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    # Small concentric rings are cached once, not recreated every frame.
    for r in range(radius, 0, -2):
        amount = (1 - r / radius) ** 2 * strength
        shade = tuple(round(component * amount) for component in color)
        pygame.draw.circle(glow, (*shade, 255), (radius, radius), r)
    return glow


class Lobby:
    def __init__(self):
        self.player = Player()
        source = pygame.image.load(ROOT / "assets" / "lobby.png").convert()
        self.background = pygame.transform.scale(source, SIZE)
        self.room_id = "lobby"
        self.backgrounds = {"lobby": self.background}
        self.sprites = load_walk_frames(ROOT / "assets" / "engineer-walk-clean.png")
        self.time = 0.0
        rng = random.Random(417)
        self.dust = [(rng.uniform(80, 1200), rng.uniform(330, 665), rng.uniform(1, 5), rng.uniform(0, math.tau)) for _ in range(48)]
        self.particles = pygame.Surface(SIZE, pygame.SRCALPHA)
        self.warm_glows = [make_glow(110, (255, 143, 53), 0.065 + step * 0.005) for step in range(8)]
        self.cool_glow = make_glow(78, (62, 192, 186), 0.045)
        self.shadow = pygame.Surface((72, 24), pygame.SRCALPHA)
        self.cast = None
        for inset in range(6):
            pygame.draw.ellipse(self.shadow, (0, 9, 13, 7 + inset * 6), (inset * 3, inset, 72 - inset * 6, 24 - inset * 2))

    def enter(self, room_id, position=None):
        if room_id not in self.backgrounds:
            image = pygame.image.load(ROOT / "assets" / ROOMS[room_id]["background"]).convert()
            self.backgrounds[room_id] = pygame.transform.scale(image, SIZE)
        arrival = position or ROOMS[room_id]["spawn"]
        if not can_stand(arrival, room_id, check_actors=False):
            raise ValueError(f"Arrival position is blocked in {room_id}: {arrival}")
        if not can_stand(arrival, room_id):
            # A checkpoint from before NPC collision may place the player on David.
            x, y = arrival
            candidates = ((x, y + 18), (x, y - 18), (x - 33, y), (x + 33, y))
            arrival = next((point for point in candidates if can_stand(point, room_id)), ROOMS[room_id]["spawn"])
        self.room_id = self.player.room_id = room_id
        self.background = self.backgrounds[room_id]
        self.player.position.update(arrival)
        self.player.moving = False
        self.player.facing = "down"

    def update(self, direction, dt):
        self.time += dt
        self.player.update(direction, dt)

    def load_cast(self):
        if self.cast is not None:
            return
        sheet = pygame.image.load(ROOT / "assets" / "past-cast.png").convert_alpha()
        cell_width = sheet.get_width() // 4
        self.cast = {}
        for i, name in enumerate(("david", "lin", "younger", "technician")):
            cell = sheet.subsurface((i * cell_width, 0, cell_width, sheet.get_height()))
            bounds = cell.get_bounding_rect(min_alpha=32)
            if bounds.height < 3:
                raise ValueError(f"Empty NPC sprite: {name}")
            sprite = cell.subsurface(bounds)
            self.cast[name] = pygame.transform.scale(sprite, (round(sprite.get_width() * 136 / sprite.get_height()), 136))

    def draw(self, canvas, show_hint=True, player_alpha=255):
        canvas.blit(self.background, (0, 0))
        flicker = 0.90 + 0.055 * math.sin(self.time * 2.6) + 0.025 * math.sin(self.time * 13)
        glow_index = max(0, min(7, round((flicker - 0.82) / 0.16 * 7)))
        canvas.blit(self.warm_glows[glow_index], ROOMS[self.room_id]["warm_light"], special_flags=pygame.BLEND_RGB_ADD)
        x, y = round(self.player.position.x), round(self.player.position.y)
        sprite = self.sprites[self.player.facing][self.player.frame]
        if player_alpha < 255:
            sprite = sprite.copy()
            sprite.set_alpha(player_alpha)
        figures = [(y, x, sprite, player_alpha)]
        if player_alpha:
            glow = self.cool_glow
            if player_alpha < 255:
                glow = glow.copy()
                glow.fill((player_alpha,) * 3, special_flags=pygame.BLEND_RGB_MULT)
            canvas.blit(glow, (x - 78, y - 126), special_flags=pygame.BLEND_RGB_ADD)
        if ROOMS[self.room_id].get("actors"):
            self.load_cast()
            for index, (name, actor_x, actor_y) in enumerate(ROOMS[self.room_id]["actors"]):
                if name == "technician":
                    actor_x += round(math.sin(self.time * 0.6) * 22)
                actor_y += round(math.sin(self.time * 1.8 + index) * 0.7)
                figures.append((actor_y, actor_x, self.cast[name], 255))
        for foot_y, foot_x, image, alpha in sorted(figures, key=lambda item: item[0]):
            if not alpha:
                continue
            shadow = self.shadow
            if alpha < 255:
                shadow = shadow.copy()
                shadow.set_alpha(alpha)
            canvas.blit(shadow, (foot_x - 36, foot_y - 10))
            canvas.blit(image, (foot_x - image.get_width() // 2, foot_y - image.get_height() + 3))
        self.particles.fill((0, 0, 0, 0))
        for start_x, start_y, speed, phase in self.dust:
            px = start_x + math.sin(self.time * 0.25 + phase) * 12
            py = 330 + ((start_y - 330 - self.time * speed) % 335)
            alpha = round(22 + 22 * (math.sin(phase + self.time * 0.6) + 1) / 2)
            pygame.draw.rect(self.particles, (185, 206, 187, alpha), (round(px), round(py), 2, 2))
        canvas.blit(self.particles, (0, 0))
