# The Way Home

A complete story-driven pixel-art adventure built in Python with pygame-ce.
An engineer returns to the laboratory where an experiment killed his wife forty
years ago. Restore the ruined Rewinder, enter a possible past, and decide how far
you will go to stop the test.

The full story now connects **12-shot animated prologue → ruined lobby → ruins
corridor/control room → crossing → restored living base → five endings**.
The laboratory is renewed in the past: the same architecture has intact windows,
clean floors, working equipment and living people.

![The same rooms, forty years apart](reference/review/complete-game/before-after.png)

## Run on your Mac

Double-click **Launch The Way Home.command**, or run from this folder:

```bash
bash "./Launch The Way Home.command"
```

The launcher uses the local `.venv`, creating it and installing pygame-ce if
needed. With the environment already installed:

```bash
source .venv/bin/activate
python main.py
```

Choose **Start from the beginning** for the prologue or **Start from the past**
to enter the restored lab with the earlier puzzles solved. Click either option
or select it with Up/Down and Enter. Press F9 to continue your main checkpoint.
Starting in the past uses the separate past chapter checkpoint slot.

During the prologue, Enter/Space reveals and advances captions, P pauses, and
Esc skips into the lobby.

## Install on another computer

Use Python 3.10 or newer:

```bash
git clone https://github.com/LyuxuanChen/the-way-home-2Dpygame.git
cd the-way-home-2Dpygame
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

On Windows activate with `.venv\Scripts\activate`. Artwork is included locally;
no network or image-generation service is needed to play after installation.

## Controls

| Input | Action |
|---|---|
| WASD / arrows | Walk; diagonal movement is supported |
| E | Interact with a nearby person, door, console or valve |
| F | Scan the breaker casing, collapsed debris or David's diary in the ruins |
| J / I | Open journal / inventory; press again or Esc to return |
| 1–4 / mouse | Breaker levers; numbered story choices |
| Up/Down, Enter / mouse | Select and confirm story choices |
| Type, Backspace, Enter | Answer calibration, maintenance and override puzzles |
| Esc | Close a panel or pause; the committed will gate requires an explicit choice |
| F5 / F9 | Save / restore your checkpoint |
| F6 | View endings and achievements |
| F8 | Mute / unmute the soundtrack and effects |
| Prologue Enter / P / Esc | Reveal/advance / pause / skip |

The window can be resized. Mouse input follows the displayed viewport.

The prologue, ruins, and living base each have their own ambient track. Footsteps,
paper, scanning, levers, doors, and the crossing have sound cues. You can also
toggle audio from the pause menu or start muted with `python main.py --mute`.

## The journey

**The ruins:** find the breaker, scan its casing and restore its four relays.
Continue into the corridor, recover Dr. Lin's badge, enter the control room and
scan David's diary. Use its revised time and the console's mathematical clues to
calibrate the Rewinder. Journal and inventory preserve the evidence.

**The crossing:** the calibrated console now opens the crossing rules and will
gate. Proceed to 04:16, or face the consequence of stepping back after committing.
The key crossing rules and David's archive interview are also saved in the journal.

**The living past:** explore six connected spaces: the restored lobby, living
corridor, David's preparation room, coolant maintenance, experiment hall, and
canteen. Speak to David, solve the coordinate-based maintenance lock, observe the
technician, inspect the valves, and use the designer override. Lin and your younger
self are alive in the canteen. Keep your distance.

**The endings:** the original five outcomes each play a short animated sequence
before the epilogue. Press Enter or Esc to skip to the epilogue and its restart
and quit controls.

Open **Endings & achievements** from the title screen, pause menu, or epilogue.
The page tracks all five endings and eight achievements across runs. It reveals
an ending's name once you reach it. Progress is saved separately from your
checkpoints in `saves/progress.sqlite3`. Earlier endings still recorded in a
checkpoint are imported when the game opens.
Detailed solutions are in [STORY_ROUTES.md](STORY_ROUTES.md) — spoilers.

## FADE

FADE is **action-based**, not a timer. Walking inside a room, reading clues,
looking at diagrams, waiting and incorrect puzzle answers are free. Visiting
David, coolant, the experiment hall or canteen costs 4 FADE outward and 4 on
return. Significant dialogue and console/valve actions cost 4. Being caught adds
19 before the return trip. At 100%, you dissolve before any intended success.

The HUD shows your FADE and the engineer becomes increasingly transparent.
Approaching your younger self directly also causes dissolution. Reading and
exploring the ruins are free of FADE.

## Save and continue

Checkpoints are written on room arrival and important past-world choices. Press
**F5** to save your current stable screen/position and **F9** to restore it. Save
and load buttons are also in the pause menu. Scans and transitions must finish
before saving. Damaged or missing saves leave your current session intact.

```bash
python main.py --continue
# Or use the full Mac launcher:
bash "./Launch The Way Home.command" --continue
```

The main slot is `saves/checkpoint.json`, excluded from Git. Direct chapter
launchers use separate `checkpoint-lobby.json`, `checkpoint-ruins.json`, and
`checkpoint-past.json` slots, so previews do not overwrite your full-story run.
A confirmed New game clears the current run and restarts it. The full launcher
replays the prologue; direct chapter launches restart in the lobby.

## Preview a chapter directly

| Launcher | Starting point |
|---|---|
| `Launch The Way Home.command` | Opening menu with both starting points |
| `Launch Lobby.command` | Unsolved lobby, then the rest of the game |
| `Launch Ruins.command` | Chapter 2, lobby solved; badge, diary and calibration still required |
| `Launch Past.command` | Restored base, prior chapters solved; David/coolant/ending choices untouched |
| `Launch Prologue.command` | Numbered prologue review; arrows browse, final shot holds |

Equivalent Python starts: `python main.py --chapter ruins`, `--chapter past`, or
`--skip-prologue` to start at the lobby. Direct chapter starts are review tools,
not loaded saves. Add `--continue` to a chapter launcher to resume its own slot.

## Screenshots and artwork

[Complete-game gallery](reference/review/complete-game/README.md): restored rooms,
David's dialogue, coolant diagrams, and all five ending screens.
[Numbered prologue gallery](reference/storyboard/prologue/README.md): all 12 shots.

The approved Style B artwork, original rooms and character sheet are preserved.
New art was created with the built-in image tool; exact prompts and references
are in [ASSET_PROMPTS_PAST.json](ASSET_PROMPTS_PAST.json). New rooms retain the
approved camera, palette and pixel texture. Live Python rendering adds light
variation, dust, water ripples, rain, sparks, character idles and FADE transparency.
These are modest animations, rather than fully hand-animated character scenes.

## Project files

- `main.py`, `game/app.py`: entry point, movement/interaction loop and room transitions.
- `game/session.py`, `game/intro_samples.py`: prologue, arrival and full-game session.
- `game/rooms.py`, `game/world.py`: nine room definitions, collision, sprites and ambience.
- `game/state.py`: clues, inventory, puzzle rules, story flags and FADE.
- `game/past.py`, `game/story.py`: living-base interactions, editable dialogue and endings.
- `game/ui.py`: journal, inventory, puzzles, dialogue, pause and ending interfaces.
- `game/audio.py` and `assets/audio/`: soundtrack and effects rendered by `tools/build_audio.py`.
- `assets/fonts/`: Atkinson Hyperlegible by Braille Institute. [Font license](assets/fonts/OFL.txt).
- `game/savegame.py`: versioned atomic JSON checkpoints.
- `assets/`: included artwork; `ASSET_PROMPTS*.txt/json`: generation records.
- `tools/capture_complete_game.py`: reproducible screenshot and ending-route review.
- `GAME_DEVELOPMENT_PLAN.md`: original plan and implementation status.

The original terminal game and ending guide remain in `reference/terminal-game/`.

## Validation and remaining polish

```bash
python -m unittest discover -s tests -v
python main.py --headless --frames 4
python main.py --chapter past --headless --frames 4
python tools/capture_complete_game.py
```

The 54 scripted checks cover the full route from prologue through the original
puzzles to ending A, all five past-world endings, FADE precedence, both evidence
branches, prerequisites, free reading/retries, physical younger-self contact,
checkpoints and corrupt-save recovery. Existing lobby/ruins regression tests are
retained. The gallery independently renders keyboard/walking routes to A/B/C/D/E.
These checks do not replace a native manual playthrough of every branch.

The story and its endings are implemented. Richer character animation,
accessibility settings, and packaged platform-specific executables remain
release-polish work.
