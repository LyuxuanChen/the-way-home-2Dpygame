"""Render a reproducible visual review from real gameplay inputs; no save files changed.

Run from the project root: .venv/bin/python tools/capture_complete_game.py
The paired ruined-room views are reference renders; ending routes use walking,
interaction, dialogue, and puzzle inputs from the integration-test helpers.
"""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

import pygame
from game.app import Game
from game.world import SIZE
from test_past import press, type_answer, reach_hub, authorise, open_override, visit
from test_ruins import walk_to


def main():
    pygame.display.init()
    pygame.font.init()
    pygame.display.set_mode(SIZE)
    folder = ROOT / "reference/review/complete-game"
    folder.mkdir(parents=True, exist_ok=True)
    canvas = pygame.Surface(SIZE)
    captures = []

    def capture(game, name, label):
        game.toast_time = 0
        game.draw(canvas)
        pygame.image.save(canvas, str(folder / (name + ".png")))
        captures.append((name, label))

    try:
        for room, chapter in (("lobby", "lobby"), ("corridor", "ruins"), ("control", "ruins")):
            game = Game(chapter)
            game.world.enter(room)
            capture(game, "ruined-" + room, "Ruined " + room)

        game = Game("past")
        press(game, pygame.K_1)
        capture(game, "past-lobby", "01 / Restored lobby")
        reach_hub(game)
        capture(game, "past-corridor", "02 / Living corridor")
        visit(game, "preparation_entry")
        capture(game, "past-preparation", "03 / David's preparation room")
        walk_to(game, "david")
        press(game, pygame.K_e)
        capture(game, "david-identity", "David / Identity")
        for key in (pygame.K_1, pygame.K_1, pygame.K_2):
            press(game, key)
        capture(game, "david-cosign", "David / Two signatures")
        press(game, pygame.K_1)
        game.update((0, 0), 0.6)
        visit(game, "hall_entry")
        capture(game, "past-hall", "04 / Experiment hall")
        walk_to(game, "past_return")
        press(game, pygame.K_e)
        game.update((0, 0), 0.6)
        visit(game, "coolant_entry")
        press(game, pygame.K_1)
        capture(game, "coolant-diagrams", "Coolant / Coordinate puzzle")
        press(game, pygame.K_1)
        press(game, pygame.K_2)
        type_answer(game, "1473")
        press(game, pygame.K_2)
        capture(game, "past-coolant", "05 / Coolant room")
        walk_to(game, "past_return")
        press(game, pygame.K_e)
        game.update((0, 0), 0.6)
        visit(game, "canteen_entry")
        press(game, pygame.K_3)
        capture(game, "past-canteen", "06 / Lin and your younger self")

        outcomes = {}
        for ending in "ABCDE":
            game = Game("past")
            reach_hub(game)
            if ending in ("A", "B"):
                authorise(game, "diary" if ending == "A" else "photo")
                open_override(game)
                type_answer(game, "home")
            elif ending == "C":
                visit(game, "coolant_entry")
                press(game, pygame.K_2)
                type_answer(game, "1473")
                press(game, pygame.K_2)
                walk_to(game, "vent_2")
                press(game, pygame.K_e)
                press(game, pygame.K_1)
            elif ending == "D":
                visit(game, "hall_entry")
                walk_to(game, "override_console")
                press(game, pygame.K_e)
                press(game, pygame.K_2)
                press(game, pygame.K_1)
            else:
                visit(game, "canteen_entry")
                press(game, pygame.K_2)
            assert game.state.ending == ending
            game.update((0, 0), game.past.ENDING_DURATION)
            capture(game, "ending-" + ending.lower(), "Ending " + ending)
            outcomes[ending] = game.state.fade

        comparison = pygame.Surface((1280, 1250))
        comparison.fill((7, 20, 27))
        font = pygame.font.Font(None, 30)
        comparison.blit(font.render("THE WAY HOME / THE SAME ROOMS, FORTY YEARS APART", True, (235, 219, 182)), (24, 22))
        pairs = [("lobby", "lobby"), ("corridor", "corridor"), ("control", "preparation")]
        for row, (ruined, restored) in enumerate(pairs):
            for column, (name, label) in enumerate((("ruined-" + ruined, "RUINS / " + ruined.upper()), ("past-" + restored, "PAST / " + restored.upper()))):
                x, y = column * 640, 70 + row * 392
                comparison.blit(font.render(label, True, (170, 212, 202)), (x + 20, y))
                picture = pygame.image.load(folder / (name + ".png"))
                comparison.blit(pygame.transform.scale(picture, (640, 360)), (x, y + 30))
        pygame.image.save(comparison, str(folder / "before-after.png"))
        lines = ["# Complete story build — visual review", "", "All six past-world rooms and all five endings are implemented.", "", "Run `bash \"./Launch The Way Home.command\"` for the full story, or `bash \"./Launch Past.command\"` to preview the living base.", "", "![Ruins and restored past](before-after.png)", "", "Artwork: built-in image generation. Exact prompts: `ASSET_PROMPTS_PAST.json` at the project root.", "", "The paired ruined rooms are reference renders. Past-room and ending captures follow", "scripted keyboard/walking routes. This gallery is not a claim of a native manual playthrough.", "", "Rebuild with `.venv/bin/python tools/capture_complete_game.py`.", "", "## Rooms, dialogue and puzzles", ""]
        for name, label in captures:
            if name.startswith("ruined-"):
                continue
            lines += ["### " + label, "", f"![{label}]({name}.png)", ""]
        lines += ["## Route validation", "", "| Ending | FADE on the direct route |", "|---|---:|"]
        lines += [f"| {code} | {fade}% |" for code, fade in outcomes.items()]
        (folder / "README.md").write_text("\n".join(lines) + "\n")
        print(f"Exported {len(captures)} screenshots, before/after comparison, and all five ending routes: {outcomes}")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
