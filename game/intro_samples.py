"""Standalone cinematic preview for the first two prologue shots.

Run: python -m game.intro_samples
Enter/Space reveals the caption, then advances; arrows browse; R restarts; Esc exits.
This preview does not alter game progress or the adventure's normal startup.
"""

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

from .app import present
from .world import ROOT, SIZE

MANIFEST = ROOT / "assets" / "cutscenes" / "samples" / "shots.json"
ART_RECT = pygame.Rect(0, 0, 1280, 548)


def wrap_caption(text, font, width=1110):
    lines = []
    line = ""
    for word in text.split():
        candidate = (line + " " + word).strip()
        if line and font.size(candidate)[0] > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


def visible_caption_lines(lines, count):
    """Keep full-caption line breaks fixed while revealing characters."""
    visible = []
    for line in lines:
        visible.append(line[:max(0, count)])
        count -= len(line) + 1
    return visible


class StorySamples:
    def __init__(self):
        self.manifest = json.loads(MANIFEST.read_text())
        self.shots = self.manifest["shots"]
        self.images = [pygame.image.load(MANIFEST.parent / shot["image"]).convert() for shot in self.shots]
        self.font = pygame.font.Font(None, 32)
        self.small = pygame.font.Font(None, 18)
        self.lines = [wrap_caption(shot["caption"], self.font) for shot in self.shots]
        if any(len(lines) > 2 for lines in self.lines):
            raise ValueError("The sample captions must fit into two lines")
        self.index = 0
        self.elapsed = 0.0
        self.force_reveal = False
        self.running = True

    @property
    def revealed(self):
        count = max(0, int((self.elapsed - self.manifest["text_delay_seconds"]) * self.manifest["characters_per_second"]))
        return self.force_reveal or count >= len(self.shots[self.index]["caption"])

    def select(self, index):
        self.index = max(0, min(index, len(self.shots) - 1))
        self.elapsed = 0.0
        self.force_reveal = False

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key == pygame.K_r:
                self.select(0)
            elif event.key == pygame.K_LEFT:
                self.select(self.index - 1)
            elif event.key == pygame.K_RIGHT:
                self.select(self.index + 1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.revealed:
                    self.select((self.index + 1) % len(self.shots))
                else:
                    self.force_reveal = True

    def update(self, dt):
        self.elapsed += dt
        if self.elapsed >= self.shots[self.index]["duration_seconds"] and self.index < len(self.shots) - 1:
            self.select(self.index + 1)

    def draw(self, canvas, controls=True):
        canvas.fill((5, 11, 16))
        image = self.images[self.index]
        duration = self.shots[self.index]["duration_seconds"]
        amount = min(1, self.elapsed / duration)
        # Small smoothstep camera push, using nearest-neighbour pixel scaling.
        zoom = 1 + 0.025 * (amount * amount * (3 - 2 * amount))
        scale = max(ART_RECT.width / image.get_width(), ART_RECT.height / image.get_height()) * zoom
        dimensions = (round(image.get_width() * scale), round(image.get_height() * scale))
        picture = pygame.transform.scale(image, dimensions)
        destination = picture.get_rect(center=ART_RECT.center)
        previous_clip = canvas.get_clip()
        canvas.set_clip(ART_RECT)
        canvas.blit(picture, destination)
        canvas.set_clip(previous_clip)
        pygame.draw.line(canvas, (37, 53, 55), (0, ART_RECT.bottom), (1280, ART_RECT.bottom))
        full_lines = self.lines[self.index]
        count = len(self.shots[self.index]["caption"]) if self.force_reveal else max(0, int((self.elapsed - self.manifest["text_delay_seconds"]) * self.manifest["characters_per_second"]))
        visible_lines = visible_caption_lines(full_lines, count)
        y = 605 if len(full_lines) == 1 else 589
        for full, visible in zip(full_lines, visible_lines):
            # The anchor uses the full line width so typing cannot shift the text.
            x = (SIZE[0] - self.font.size(full)[0]) // 2
            canvas.blit(self.font.render(visible, True, (229, 224, 205)), (x, y))
            y += 39
        if controls:
            label = "ENTER Reveal / Next     LEFT / RIGHT Browse     R Restart     ESC Exit"
            hint = self.small.render(label, True, (98, 119, 120))
            canvas.blit(hint, (SIZE[0] // 2 - hint.get_width() // 2, 690))

    def export_previews(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        canvas = pygame.Surface(SIZE).convert()
        for index, shot in enumerate(self.shots):
            self.select(index)
            self.elapsed = 4.0
            self.force_reveal = True
            self.draw(canvas, controls=False)
            pygame.image.save(canvas, str(folder / f"{shot['id']}-preview.png"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--frames", type=int, default=0)
    parser.add_argument("--export-previews", action="store_true")
    args = parser.parse_args()
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(SIZE, pygame.RESIZABLE)
        pygame.display.set_caption("The Way Home | Prologue samples 01-02")
        canvas = pygame.Surface(SIZE).convert()
        preview = StorySamples()
        if args.export_previews:
            preview.export_previews(ROOT / "reference" / "storyboard")
            return
        clock = pygame.time.Clock()
        frame = 0
        while preview.running:
            dt = 1 / 60 if args.headless else min(clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                preview.handle_event(event)
            preview.update(dt)
            preview.draw(canvas)
            present(screen, canvas)
            frame += 1
            if args.frames and frame >= args.frames:
                break
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
