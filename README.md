# The Way Home — lobby and ruins chapter

A story-driven pixel-art puzzle adventure built with Python and pygame-ce.
Explore an abandoned laboratory, recover evidence, and restore a machine that
could change the past.

The current playable build includes the lobby, ruins corridor, and control room,
ending when the Rewinder's revised coordinates have been calibrated.

![The ruins corridor](preview-ruins-corridor.png)

## Full prologue preview

Watch all 12 connected cinematic shots with typewriter captions, brief camera
motion, David's disappearance, and the final title:

```bash
bash "./Launch Prologue.command"
# Start at a particular shot:
bash "./Launch Prologue.command" --shot 6
```

Use **Left/Right** to browse, **P** to pause, **Enter/Space** to reveal the caption
and advance, and **R** to restart. Every shot has a visible review number.
See the [numbered screenshot gallery](reference/storyboard/prologue/README.md)
and use those numbers when requesting changes.

![All 12 prologue shots](reference/storyboard/prologue/overview.png)

This review player is separate from the playable adventure's startup. Captions,
timing, and camera moves are editable in `assets/cutscenes/prologue/shots.json`.
Source artwork and exact generation prompts are tracked alongside the preview.

### Original two-shot samples

The first two cinematic pixel-art compositions and a standalone typewriter-caption
preview are available in [the storyboard samples](reference/storyboard/README.md).
Run `bash "./Launch Story Samples.command"` to watch them. The samples are separate
from the playable adventure's normal startup.

## Install

Use Python 3.10 or newer:

```bash
git clone https://github.com/LyuxuanChen/the-way-home-2Dpygame.git
cd the-way-home-2Dpygame
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows activate with `.venv\Scripts\activate`. After installation, run
`python main.py` from the beginning, or `python main.py --chapter ruins` for Chapter 2.

## Try the new level directly

Close any older game window, then double-click **Launch Ruins.command**, or run:

```bash
bash "./Launch Ruins.command"
```

This starts Chapter 2 with the lobby already solved and its two clues recorded.
The badge, diary, and calibration still need to be completed by the player.
It is a chapter starting point, not a loaded save.

## Play continuously from the beginning

Double-click **Launch Lobby.command**, or run:

```bash
bash "./Launch Lobby.command"
```

The Mac launcher uses this checkout's `.venv`. If needed, it creates the
environment and installs `requirements.txt`.

## Chapter 1 — restore power

1. Walk up, then left toward the breaker beneath the amber lamp.
2. Press **E** to inspect it or **F** to scan its casing directly.
3. Read the recovered clues with **J**.
4. Open the controls and restore all four relays to **LOCKED**.
5. Check the central door, then press Enter to continue into the ruins corridor.

The exact original relay mapping, scan prerequisite, and progressive hints are
preserved. Closing the control panel does not reset its levers.

## Chapter 2 — recover the revised time

1. Explore the corridor and examine the collapsed panel on the left.
2. Recover Dr. Lin's badge by prying the panel or finding a gap.
3. Press **I** to inspect the badge. Use the central control-room reader with **E**;
   the badge is presented automatically when it is in your inventory.
4. Enter the control room. Walk below David's desk and scan the diary with **F**.
5. Read the recovered writing in the journal, and inspect the recovered pages in inventory.
6. Return through the doorway marked CORRIDOR. Approach the CORE console on the right.
7. Use the self-test, handwritten instructions, and revised time to enter the sealed coordinates.

Wrong calibration answers cost nothing. The original progressive hints and
recovery choices are retained. This build ends at **Coordinates locked / Rewinder ready**;
the crossing and the living past are the next story chapter and are not implemented yet.

## Controls

| Key / input | Action |
|---|---|
| WASD / arrows | Walk, including diagonally |
| E | Interact with a nearby object, console, or doorway |
| F | Scan nearby casing, debris, or diary |
| J | Open/close journal |
| I | Open/close inventory |
| Up/Down / click an entry | Select a clue or item |
| 1–4 / click a lever | Pull a lever in the breaker panel |
| Left/Right, then Enter/Space | Select and pull a lever |
| 1 / 2 in the badge encounter | Choose how to recover it |
| Digits / onscreen keypad | Enter calibration coordinates |
| Backspace / Delete | Remove the last coordinate digit |
| Enter | Submit coordinates or continue when prompted |
| Esc | Close the current panel; in the room, open the pause menu |
| Window close / Quit in pause menu | Exit |

Panels and keypad buttons support mouse clicks after window resizing. Journal
entries paginate automatically as the collection grows. Reading, scanning, and
puzzles suspend movement while ambient graphics continue.

## Progress and scope

Room changes use short fades. Backtracking preserves relay state, clues, badge,
diary, calibration attempts, and calibration success for the session. Repeated
pickups/scans do not duplicate objects or notes. The badge disappears from the
floor after recovery. Both badge-recovery choices preserve the original outcome.

There is no timer or FADE cost in the ruins. Quitting or confirming **New game**
clears progress; save/load is not available yet. The Chapter 2 launcher makes it
possible to revisit the new level without replaying the breaker puzzle.

## Run on another computer

Use Python 3.10 or newer:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
# Or start directly at Chapter 2:
python main.py --chapter ruins
```

On Windows activate with `.venv\Scripts\activate`. All artwork is local, and no
network is required after pygame-ce has been installed.

## Code and assets

- `main.py`: entry point and command-line chapter selection.
- `game/app.py`: event loop, scene transitions, interaction flow, and scanning.
- `game/state.py`: clues, inventory, relay rules, and calibration transformation.
- `game/rooms.py`: room artwork names, floor geometry, obstacles, entrances, and target areas.
- `game/world.py`: player movement, collision, character animation, and room rendering.
- `game/ui.py`: breaker, journal, inventory, keypad, and reading panels.
- `game/intro_samples.py`: cinematic player, typewriter captions, review labels, and screenshot export.
- `assets/cutscenes/prologue/shots.json`: all 12 captions, timings, camera moves, and animation states.
- `reference/storyboard/prologue/`: numbered screenshots, overview, and exact artwork prompts.
- `assets/lobby.png`, `assets/engineer-walk-clean.png`: preserved approved artwork.
- `assets/ruins-corridor.png`, `assets/ruins-control-room.png`: new matching room backgrounds.
- `assets/ruins-corridor-collected.png`: generated after-pickup artwork, used only as a small local patch.
- `ASSET_PROMPTS.txt`, `ASSET_PROMPTS_RUINS.txt`: exact built-in image generation prompts.
- `preview.png`: preserved original style reference.
- `preview-ruins-corridor.png`, `preview-ruins-control-room.png`, `preview-diary.png`,
  `preview-inventory.png`, and `preview-calibration.png`: screenshots from the game.
- `GAME_DEVELOPMENT_PLAN.md`: full plan, reference files, and implementation status.

The original terminal game is preserved in `reference/terminal-game/`.
The Style B concept is preserved in `reference/style/`. New room artwork was generated
with the built-in image tool using the approved lobby as the visual reference.

## Verification

From this folder, with the environment activated:

```bash
python -m unittest discover -s tests -v
python main.py --headless --frames 4
python main.py --chapter ruins --headless --frames 4
bash "./Launch Prologue.command" --headless --frames 4
# Recreate the numbered screenshots and gallery:
bash "./Launch Prologue.command" --headless --export-previews
```

The scripted tests include the entire walk from the original spawn through
both levels to calibration success, all room interaction targets being reachable,
locked-door and diary prerequisites, both badge choices, backtracking, repeat/cancel
scans, journal pagination, inventory navigation, keypad mouse input, wrong answers,
and fallback thresholds. Earlier lobby regression tests are retained. The prologue
checks cover the complete 12-shot timeline, caption timing and emotional pause,
the disappearance state change, review labels, and keyboard navigation.

The screenshots were also captured along an input-driven playthrough. These
headless checks do not replace native manual playtesting.
