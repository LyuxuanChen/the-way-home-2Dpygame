"""Small, deterministic pixel effects rendered live over preserved cutscene art."""

import math
import pygame

def soft_light(radius, color):
    light = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for ring in range(radius, 0, -3):
        alpha = round(45 * (1 - ring / radius) ** 2)
        pygame.draw.circle(light, (*color, alpha), (radius, radius), ring)
    return light


class CinematicEffects:
    def __init__(self):
        self.layer = pygame.Surface((1280, 548), pygame.SRCALPHA)
        self.warm = soft_light(105, (255, 151, 63))
        self.cool = soft_light(95, (62, 213, 218))

    def draw(self, kind, time):
        """Return a transparent art-sized overlay; captions never enter this layer."""
        layer = self.layer
        layer.fill((0, 0, 0, 0))
        if not kind:
            return layer
        # Slow motes keep even the quiet portraits and photograph shots alive.
        for i in range(28):
            x = (i * 137.3 + math.sin(time * 0.3 + i) * 13) % 1280
            y = (i * 89.7 - time * (2 + i % 5)) % 548
            alpha = round(18 + 24 * (0.5 + 0.5 * math.sin(time * 0.8 + i)))
            pygame.draw.rect(layer, (180, 206, 197, alpha), (int(x), int(y), 2, 2))

        if kind == "river":
            for i in range(34):
                x = (i * 61 + time * (3 + i % 3)) % 1280
                y = 365 + (i * 29) % 170
                width = 5 + round(6 * (1 + math.sin(time * 1.6 + i)))
                color = (219, 158, 75, 40) if i % 5 == 0 else (78, 151, 171, 38)
                pygame.draw.rect(layer, color, (round(x), y, width, 1))
        elif kind in ("machine", "trial", "paradox"):
            pulse = 0.5 + 0.5 * math.sin(time * 1.7)
            self.cool.set_alpha(round(65 + 65 * pulse))
            layer.blit(self.cool, (710, 220))
            # Tiny status lamps, deliberately confined to the left console.
            for i in range(5):
                color = (93, 219, 195, 80 if math.sin(time * 2 + i) > 0 else 22)
                pygame.draw.rect(layer, color, (210 + i * 12, 365, 3, 2))
        elif kind in ("sparks", "embers"):
            count = 40 if kind == "sparks" else 18
            for i in range(count):
                age = (time * (15 + i % 11) + i * 23) % 270
                x = (i * 103 + math.sin(time * 0.8 + i) * 18) % 1280
                y = 545 - age
                alpha = round(150 * (1 - age / 270))
                pygame.draw.rect(layer, (244, 154 + i % 55, 65, alpha), (round(x), round(y), 2, 3))
        elif kind in ("rain", "threshold"):
            for i in range(90):
                x = (i * 73 - time * 19) % 1280
                y = (i * 67 + time * (140 + i % 70)) % 548
                pygame.draw.line(layer, (129, 187, 193, 45), (round(x), round(y)), (round(x - 2), round(y + 7)))
            for i in range(12):
                radius = 2 + int((time * 5 + i * 0.8) % 8)
                pygame.draw.ellipse(layer, (91, 159, 167, 28), (i * 113, 505 + i % 4 * 8, radius * 3, 2))
        elif kind == "home":
            # Follow the illustrated steam trail above the kettle.
            for i in range(18):
                age = (time * 0.68 + i / 18) % 1
                x = 252 - age * 14 + math.sin(age * 8 + time * 1.4 + i) * (2 + 10 * age)
                y = 326 - age * 71
                alpha = round(39 * math.sin(math.pi * age))
                size = 2 + round(age * 5)
                pygame.draw.rect(layer, (202, 190, 167, alpha), (round(x), round(y), size, size))
            # Short streaks stay inside the visible strip of glass next to Lin.
            for i in range(31):
                x = 798 + (i * 43) % 105
                y = (i * 59 + time * (55 + i % 7 * 5)) % 241
                pygame.draw.line(layer, (152, 203, 202, 48), (x, round(y)), (x - 1, round(y + 5)))
        elif kind == "archive":
            # A faint moving archive scan band, rather than distorting David's face.
            band_y = round(time * 13) % 548
            pygame.draw.rect(layer, (104, 167, 177, 12), (0, band_y, 1280, 2))

        if kind in ("dust", "desk", "archive", "rain", "threshold"):
            centers = {"dust": (760, 235), "desk": (285, 165), "archive": (110, 165), "rain": (715, 295), "threshold": (510, 105)}
            x, y = centers[kind]
            self.warm.set_alpha(round(62 + 25 * math.sin(time * 2.1) + 8 * math.sin(time * 9.2)))
            layer.blit(self.warm, (x - 105, y - 105))
        return layer
