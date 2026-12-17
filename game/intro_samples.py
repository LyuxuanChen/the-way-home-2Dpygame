"""Cinematic sample/prologue player and numbered review screenshot exporter.

Run: python -m game.intro_samples
Enter/Space reveals the caption, then advances; arrows browse; R restarts; Esc exits.
This preview does not alter game progress or the adventure's normal startup.
"""

import argparse
import json
import math
import os
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

from .app import present
from .audio import GameAudio
from .world import ROOT, SIZE
from .cinematic_effects import CinematicEffects
from .typography import ui_font, wrap_lines

MANIFEST = ROOT / "assets" / "cutscenes" / "samples" / "shots.json"
PROLOGUE_MANIFEST = ROOT / "assets" / "cutscenes" / "prologue" / "shots.json"
ART_RECT = pygame.Rect(0, 0, 1280, 548)


def wrap_caption(text, font, width=1110):
    return wrap_lines(text, font, width)


def visible_caption_lines(lines, count):
    """Keep full-caption line breaks fixed while revealing characters."""
    visible = []
    for line in lines:
        visible.append(line[:max(0, count)])
        count -= len(line) + 1
    return visible


class StorySamples:
    def __init__(self, manifest_path=MANIFEST, review=False):
        self.manifest_path = Path(manifest_path)
        self.manifest = json.loads(self.manifest_path.read_text())
        self.shots = self.manifest["shots"]
        if not self.shots or any(shot["duration_seconds"] <= 0 for shot in self.shots):
            raise ValueError("The sequence needs shots with positive durations")
        if self.manifest["characters_per_second"] <= 0:
            raise ValueError("Caption speed must be positive")
        self.review = review
        self.images = [pygame.image.load(self.manifest_path.parent / shot["image"]).convert() for shot in self.shots]
        self.frame_images = [
            [pygame.image.load(self.manifest_path.parent / frame["image"]).convert() for frame in shot.get("frames", [])]
            for shot in self.shots
        ]
        self.font = ui_font(32)
        self.small = ui_font(18)
        self.title_font = ui_font(72, bold=True)
        self.lines = [wrap_caption(shot["caption"], self.font) for shot in self.shots]
        if any(len(lines) > 2 for lines in self.lines):
            raise ValueError("The sample captions must fit into two lines")
        self.index = 0
        self.elapsed = 0.0
        self.force_reveal = False
        self.running = True
        self.paused = False
        self.previous_index = None
        self.effects = CinematicEffects()

    def character_count(self):
        shot = self.shots[self.index]
        if self.force_reveal:
            return len(shot["caption"])
        time = max(0, self.elapsed - self.manifest["text_delay_seconds"])
        speed = self.manifest["characters_per_second"]
        for pause in sorted(shot.get("typing_pauses", []), key=lambda item: item["at_character"]):
            start = pause["at_character"] / speed
            if time > start:
                time -= min(pause["seconds"], time - start)
        return min(len(shot["caption"]), int(time * speed + 1e-8))

    @property
    def revealed(self):
        return self.character_count() >= len(self.shots[self.index]["caption"])

    def select(self, index):
        self.previous_index = self.index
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
                self.paused = False
            elif event.key == pygame.K_p:
                self.paused = not self.paused
            elif event.key == pygame.K_HOME:
                self.select(0)
            elif event.key == pygame.K_END:
                self.select(len(self.shots) - 1)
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
        if self.paused:
            return
        self.elapsed += dt
        while self.elapsed >= self.shots[self.index]["duration_seconds"] and self.index < len(self.shots) - 1:
            remaining = self.elapsed - self.shots[self.index]["duration_seconds"]
            self.select(self.index + 1)
            self.elapsed = remaining

    def active_frame(self, index=None, elapsed=None):
        index = self.index if index is None else index
        elapsed = self.elapsed if elapsed is None else elapsed
        active = -1
        for i, frame in enumerate(self.shots[index].get("frames", [])):
            if elapsed >= frame["at_seconds"]:
                active = i
        return active

    def draw_picture(self, canvas, index, elapsed):
        shot = self.shots[index]
        frame = self.active_frame(index, elapsed)
        image = self.images[index] if frame == -1 else self.frame_images[index][frame]
        amount = min(1, max(0, elapsed / shot["duration_seconds"]))
        eased = amount * amount * (3 - 2 * amount)
        motion = shot.get("motion", "push")
        zoom = {"hold": 1.0, "drift": 1.018 + 0.008 * eased, "pull": 1.025 - 0.025 * eased, "pan_left": 1.03, "pan_right": 1.03, "tremor": 1.015}.get(motion, 1 + 0.025 * eased)
        scale = max(ART_RECT.width / image.get_width(), ART_RECT.height / image.get_height()) * zoom
        dimensions = (max(ART_RECT.width, round(image.get_width() * scale)), max(ART_RECT.height, round(image.get_height() * scale)))
        picture = pygame.transform.scale(image, dimensions)
        destination = picture.get_rect(center=ART_RECT.center)
        if motion in ("pan_left", "pan_right"):
            travel = (dimensions[0] - ART_RECT.width) // 2
            destination.x += round((2 * eased - 1) * travel * (1 if motion == "pan_right" else -1))
        elif motion == "drift":
            destination.move_ip(round(2 * math.sin(elapsed * 0.6)), round(1.5 * math.sin(elapsed * 0.45)))
        elif motion == "tremor":
            strength = max(0, 1 - elapsed / 1.1)
            destination.move_ip(round(math.sin(elapsed * 31) * 3 * strength), round(math.cos(elapsed * 23) * 2 * strength))
        canvas.blit(picture, destination)
        effects = self.effects.draw(shot.get("ambient"), elapsed)
        canvas.blit(pygame.transform.scale(effects, dimensions), destination)

    def draw(self, canvas, controls=True):
        canvas.fill((5, 11, 16))
        previous_clip = canvas.get_clip()
        canvas.set_clip(ART_RECT)
        shot = self.shots[self.index]
        if shot.get("transition") == "dissolve" and self.previous_index == self.index - 1 and self.elapsed < 0.6:
            self.draw_picture(canvas, self.previous_index, self.shots[self.previous_index]["duration_seconds"])
            next_picture = pygame.Surface(SIZE).convert()
            self.draw_picture(next_picture, self.index, self.elapsed)
            next_picture.set_alpha(round(255 * self.elapsed / 0.6))
            canvas.blit(next_picture, (0, 0))
        else:
            self.draw_picture(canvas, self.index, self.elapsed)
        title = shot.get("title_overlay")
        if title and self.elapsed >= title["start_seconds"]:
            lettering = self.title_font.render(title["text"], True, (235, 225, 195))
            lettering.set_alpha(round(255 * min(1, (self.elapsed - title["start_seconds"]) / 0.8)))
            canvas.blit(lettering, lettering.get_rect(center=(640, 240)))
        if self.review:
            label = f"SHOT {self.index + 1:02d} / {len(self.shots):02d}  |  {shot['title'].upper()}"
            if shot.get("frames"):
                label += f"  |  STATE {self.active_frame() + 2}"
            marker = self.small.render(label, True, (236, 215, 174))
            plate = pygame.Surface((marker.get_width() + 24, 30), pygame.SRCALPHA)
            plate.fill((4, 17, 22, 220))
            canvas.blit(plate, (18, 18))
            canvas.blit(marker, (30, 26))
        canvas.set_clip(previous_clip)
        pygame.draw.line(canvas, (37, 53, 55), (0, ART_RECT.bottom), (1280, ART_RECT.bottom))
        full_lines = self.lines[self.index]
        count = self.character_count()
        visible_lines = visible_caption_lines(full_lines, count)
        line_step = self.font.get_linesize() + 6
        caption_height = self.font.get_height() + (len(full_lines) - 1) * line_step
        y = 620 - caption_height // 2
        for full, visible in zip(full_lines, visible_lines):
            # The anchor uses the full line width so typing cannot shift the text.
            x = (SIZE[0] - self.font.size(full)[0]) // 2
            canvas.blit(self.font.render(visible, True, (229, 224, 205)), (x, y))
            y += line_step
        if controls:
            label = "Enter Reveal / Next  ·  Left / Right Browse  ·  P Pause  ·  R Restart  ·  F8 Audio  ·  Esc Exit"
            hint = self.small.render(label, True, (98, 119, 120))
            canvas.blit(hint, (SIZE[0] // 2 - hint.get_width() // 2, 690))

    def export_previews(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        canvas = pygame.Surface(SIZE).convert()
        for index, shot in enumerate(self.shots):
            self.select(index)
            self.elapsed = shot.get("capture_seconds", 4.0)
            self.force_reveal = True
            self.draw(canvas, controls=False)
            pygame.image.save(canvas, str(folder / f"{shot['id']}-preview.png"))
            if self.review and shot.get("frames"):
                times = [2.0] + [frame["at_seconds"] + 0.5 for frame in shot["frames"]]
                for state, time in enumerate(times, 1):
                    self.elapsed = time
                    self.draw(canvas, controls=False)
                    pygame.image.save(canvas, str(folder / f"{shot['id']}-state-{state:02d}.png"))
        if self.review:
            overview = pygame.Surface((1500, 80 + math.ceil(len(self.shots) / 3) * 320))
            overview.fill((7, 19, 25))
            heading = self.font.render("THE WAY HOME / NUMBERED PROLOGUE REVIEW", True, (229, 224, 205))
            overview.blit(heading, (24, 25))
            for index, shot in enumerate(self.shots):
                image = pygame.image.load(folder / f"{shot['id']}-preview.png")
                x, y = 18 + index % 3 * 500, 80 + index // 3 * 320
                label = self.small.render(f"{index + 1:02d}  {shot['title']}", True, (226, 201, 153))
                overview.blit(label, (x, y))
                overview.blit(pygame.transform.scale(image, (480, 270)), (x, y + 26))
            pygame.image.save(overview, str(folder / "overview.png"))
            self.export_review_guide(folder)

    def export_review_guide(self, folder):
        lines = [
            "# The Way Home — numbered prologue review",
            "",
            "Twelve connected shots, with editable captions and a screenshot for every shot.",
            "Use the shot numbers when requesting edits. This is a review pass; the prologue",
            "is also the opening of the connected game launched with `python main.py`.",
            "",
            "![All 12 numbered shots](overview.png)",
            "",
            "## Watch and review",
            "",
            'From the project root run `bash "./Launch Prologue.command"`.',
            'To start at a particular shot: `bash "./Launch Prologue.command" --shot 6`.',
            "",
            "- Enter / Space: reveal the caption, then advance.",
            "- Left / Right: browse shots; Home / End: jump to the first / last.",
            "- P: pause/resume; R: restart; Esc: exit.",
            "- The last shot holds so it can be reviewed.",
            "",
            f"The automatic sequence lasts {sum(shot['duration_seconds'] for shot in self.shots):.0f} seconds.",
            "Motion includes camera drift, water ripples, drifting dust, light variation,",
            "machine pulses, sparks, embers, rain, a two-state disappearance, a photo",
            "match dissolve, a restrained accident tremor, and the final title. Audio is not added yet.",
            "Artwork was generated with the built-in image tool; [exact prompts](GENERATION_PROMPTS.json) are tracked.",
            "Captions and timing: `assets/cutscenes/prologue/shots.json` in the project root.",
            "",
        ]
        for index, shot in enumerate(self.shots, 1):
            caption = shot["caption"].replace("\n", " / ")
            lines.extend([
                f"## Shot {index:02d} — {shot['title']}", "",
                f"**Caption:** {caption}", "",
                f"**Framing:** {shot['lens_reference']}.", "",
                f"**Motion:** {shot.get('motion', 'push')}. **Ambient effect:** {shot.get('ambient', 'none')}. **Duration:** {shot['duration_seconds']:g} seconds.", "",
                f"![Shot {index:02d}](\u003c{shot['id']}-preview.png\u003e)", "",
            ])
            if shot.get("frames"):
                for state in range(1, len(shot["frames"]) + 2):
                    lines.extend([f"[Shot {index:02d}, state {state}]({shot['id']}-state-{state:02d}.png)", ""])
        (folder / "README.md").write_text("\n".join(lines).rstrip() + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--mute", action="store_true", help="Start muted. Press F8 to enable audio.")
    parser.add_argument("--frames", type=int, default=0)
    parser.add_argument("--export-previews", action="store_true")
    parser.add_argument("--sequence", choices=("samples", "prologue"), default="samples")
    parser.add_argument("--review", action="store_true", help="Label shots for review")
    parser.add_argument("--shot", type=int, default=1, help="Start at a one-based shot number")
    args = parser.parse_args()
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.display.init()
    pygame.font.init()
    try:
        screen = pygame.display.set_mode(SIZE, pygame.RESIZABLE)
        pygame.display.set_caption("The Way Home | Prologue review")
        canvas = pygame.Surface(SIZE).convert()
        manifest = PROLOGUE_MANIFEST if args.sequence == "prologue" else MANIFEST
        preview = StorySamples(manifest, review=args.review)
        if not 1 <= args.shot <= len(preview.shots):
            parser.error(f"--shot must be between 1 and {len(preview.shots)}")
        preview.select(args.shot - 1)
        if args.export_previews:
            folder = ROOT / "reference" / "storyboard"
            preview.export_previews(folder / "prologue" if args.sequence == "prologue" else folder)
            return
        audio = None if args.headless else GameAudio(muted=args.mute)
        clock = pygame.time.Clock()
        frame = 0
        while preview.running:
            dt = 1 / 60 if args.headless else min(clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                if audio and event.type == pygame.KEYDOWN and event.key == pygame.K_F8 and not getattr(event, "repeat", False):
                    audio.toggle()
                else:
                    preview.handle_event(event)
            preview.update(dt)
            if audio:
                audio.update("prologue", dt, preview.paused)
            preview.draw(canvas)
            present(screen, canvas)
            frame += 1
            if args.frames and frame >= args.frames:
                break
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
