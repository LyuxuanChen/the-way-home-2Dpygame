# The Way Home — Python graphical game development plan

Created: 2 December 2026. Updated: 7 December 2026. Status: the complete original story is playable from animated prologue through the ruins, crossing, restored living laboratory, and all five endings. Local checkpoints are implemented; release polish remains.

## 1. Decisions already made

- **Language: Python.** Continue with **pygame-ce**. A switch to Godot or GDScript is not part of this plan.
- **Approved visual direction: the current atmospheric pixel-art lobby**, developed from Style B. The user explicitly approved this style on 2 December 2026.
- Keep the existing story, characters, puzzle rules, branching choices, and five endings as the starting point for the graphical remake.
- Build a single-player, offline, desktop game with a visible character exploring rooms from an elevated 2D viewpoint.
- Develop in small playable steps. Every step should preserve the approved appearance and keep the game launchable.
- The user requested implementation of the first lobby on 2 December 2026. The lobby and subsequent ruins chapter have now been implemented; the remaining chapters below are planned work.

## 2. How large is the whole game?

This is a **medium-sized solo project**, rather than a small extension of the terminal interface. The existing story and puzzle logic save considerable design work. The graphical version still needs room artwork, character animation, interaction systems, UI, scene transitions, save/load, sound, and testing across every route.

Python is suitable for this scope. The main workload is creating and integrating consistent content, rather than finding a more powerful language.

A complete remake is likely to take **multiple weeks of focused work or several months of part-time work**. This is a rough planning estimate, not a deadline. Learning time, artwork revisions, and the amount of animation can change it substantially. A complete first chapter is a much smaller and more useful initial target.

Keep the first release contained: the existing story, its required locations, short animated story sequences, and the five existing endings. Longer cutscenes, extra locations, new puzzles, voice acting, and additional platforms can be considered after that version works.

## 3. Exact files to use as references

The current project folder is:

```text
.
```

### Approved visual and implementation references

| Priority | File | Use |
|---|---|---|
| 1 | [preview.png](<preview.png>) | Screenshot from the actual Python game. This is the primary reference for the approved final appearance, character scale, and room composition. |
| 2 | [assets/lobby.png](<assets/lobby.png>) | Clean room background without the player. Match its palette, detail, perspective, materials, and lighting in new rooms. |
| 3 | [assets/engineer-walk-clean.png](<assets/engineer-walk-clean.png>) | The actual character sheet loaded by the game: four directions and four walk frames per direction. Preserve this engineer's identity and clothing. |
| 4 | [B-atmospheric-journal.png](<reference/style/B-atmospheric-journal.png>) | Earlier concept for the atmosphere and future physical journal UI. The journal in this image is a concept, not an implemented feature. |
| 5 | [ASSET_PROMPTS.txt](<ASSET_PROMPTS.txt>) | Exact generation prompts for the room, engineer, and transparency cleanup. Use with the actual image references when preparing matching assets. |
| 6 | [main.py](<main.py>) | Current entry point. Movement/rendering now live in `game/world.py`; interaction, state, and panels live in `game/app.py`, `game/state.py`, and `game/ui.py`. |
| 7 | [requirements.txt](<requirements.txt>) and [Launch Lobby.command](<Launch Lobby.command>) | Current dependency and working Mac launcher. Keep launching straightforward throughout development. |

![Approved Python lobby screenshot](<preview.png>)

The earlier `assets/engineer-walk.png` is the uncleaned generation; use `engineer-walk-clean.png` at runtime. The earlier simple `lobby_sample.py`, `python-sample-preview.png`, Style A, and Style C are **not** the visual target for this remake.

### Story and gameplay references

| File | Use |
|---|---|
| [Original terminal main.py](<reference/terminal-game/main.py>) | Existing narrative text, state flags, puzzle calculations, dialogue conditions, FADE costs, and ending conditions. This is a different `main.py` from the graphical prototype. |
| [README_CHOICES_AND_ENDINGS.md](<reference/terminal-game/README_CHOICES_AND_ENDINGS.md>) | Detailed route and puzzle reference. Contains spoilers; use to check that the remake preserves the intended outcomes. |
| [Published repository](https://github.com/LyuxuanChen/the-way-home-adventure-game) | Public terminal-game reference and development history. |

Keep the terminal version available as a reference while developing the graphical version. The graphical work belongs in the new project, rather than replacing the original source during planning.

## 4. Visual rules for future development

### Environment

- Detailed atmospheric pixel art with visible, crisp pixel clusters.
- Desaturated teal, blue-green, and navy ruins, with restrained amber emergency lighting.
- Worn metal, cracked glass, damaged tiles, cables, papers, subtle reflections, and traces of ordinary life.
- Elevated orthographic or near-orthographic 2D viewpoint matching the existing lobby. Keep the same angle across rooms.
- Clear walking paths and readable objects. Decorative detail must not hide where the character can move.
- The living laboratory should reuse recognizable architecture from the ruins, with intact furnishings, operational equipment, and warmer human activity.

### Character and animation

- Elderly grey-haired engineer, brown coat, cross-body satchel, dark boots, and teal scanner.
- Preserve the proportions and detail of the approved runtime screenshot. The current target height is 140 pixels in a 1280 × 720 scene.
- Four facing directions; diagonal movement can choose one of those directions.
- Ground the character using a small foot collision area and a subtle shadow.
- Keep character size, foot baseline, and identity consistent between animation frames.
- Maintain crisp scaling and preserve aspect ratio when resizing the window.

### UI and story presentation

- Use the Style B paper journal as the reference for recovered clues and diary pages.
- Keep long passages comfortably readable. Body text may use a clear font that suits the art; avoid sacrificing readability to tiny decorative pixel lettering.
- Use restrained panels and contextual prompts, leaving the environment visible where useful.
- Animate story moments with a few strong images, layered movement, lighting, captions, and sound. Full animation for every line is unnecessary.
- Distinguish physical inventory items, the player's collected notes, and David's recovered diary pages.
- Preserve this approved direction unless the user asks to change it.

## 5. What is implemented now?

- [x] Detailed ruined lobby background.
- [x] Separate engineer sprite with four directional walk cycles.
- [x] WASD and arrow-key movement, including diagonals.
- [x] Foot collision against the room boundary and large furniture.
- [x] Ambient dust, subtle light variation, character shadow, and scanner glow.
- [x] Resizable window with preserved aspect ratio.
- [x] Mac launcher and dependency file.
- [x] Nearby breaker and door interaction; animated casing scan with cancellation.
- [x] Two recovered clues and a paper journal with keyboard/mouse selection.
- [x] Four-lever breaker puzzle, original rules and hints, power feedback, and a lobby completion interaction.
- [x] Session state preserved across panels; pause and confirmed restart.
- [x] Physical inventory for the staff badge and recovered diary pages.
- [x] Dialogue interfaces and atomic local JSON checkpoints with F5/F9 and continue.
- [x] Ruins corridor and control room with collision, backtracking, and fade transitions.
- [x] Badge recovery, legacy clearance, diary recovery, and the original calibration puzzle.
- [x] Twelve-shot prologue review player with captions, motion, and numbered screenshots.
- [x] Integrated animated prologue, arrival fade, and continuous play through all existing levels.
- [x] Crossing sequence, six living-base spaces, four NPCs, action-based FADE, and all five endings.
- [ ] Sound/music, extensive settings, native release packaging and broader manual playtesting.

The room is currently a finished background image with a separate character and effects. It is **not yet a tile-based level or a collection of independently editable furniture objects**. Full-room backgrounds are a reasonable approach for a small narrative game. Separate foreground layers and interactive object overlays can be added where necessary.

Automated checks include a complete collision-safe walking route from the initial lobby spawn through the ruins chapter to Rewinder calibration, plus the prologue timeline and review controls. Source artwork is preserved. Scripted full-story and all-ending route tests are implemented. Full native manual playtesting remains future work.

## 6. Development parts and their order

The sizes below describe relative effort, not fixed delivery dates. Artwork creation and integration are included where mentioned.

| Part | Deliverable | Size | Depends on |
|---|---|---|---|
| 1 | Reusable Python game structure and persistent game state | Medium | Current prototype |
| 2 | Object interaction and scanner | Medium | 1 |
| 3 | Journal and inventory UI | Medium | 2 |
| 4 | Playable lobby breaker puzzle | Medium | 2–3 |
| 5 | Ruins chapter: corridor, badge, control room, diary, calibration | Large | 1–4 |
| 6 | Save/load, pause screen, and settings | Medium | 1; complete before expanding the past |
| 7 | Prologue and crossing story sequences | Medium–large | 5 |
| 8 | Living laboratory, room travel, FADE, and NPC dialogue | Large | 3, 5–7 |
| 9 | Remaining puzzles, branching choices, and all five endings | Large | 8 |
| 10 | Sound, visual polish, accessibility, and release validation | Large | 1–9 |

### Part 1 — Prepare a reusable game structure

**Goal:** support more than one room and UI screen without turning `main.py` into another large combined script.

Tasks:

- Preserve the current lobby's appearance and controls while moving reusable code into small modules.
- Separate player movement, room rendering, collision data, asset loading, and story state.
- Introduce stable room and object IDs, such as `ruins_lobby` and `breaker_panel`.
- Put room boundaries, obstacles, entry positions, exits, and interaction areas in room data rather than scattering coordinates through code.
- Store persistent story and puzzle progress separately from temporary visual effects.
- Keep the existing loop running during dialogue and puzzles; avoid terminal-style `input()` calls or blocking `while` loops inside interactions.

**Done when:** the lobby looks and plays the same, and a second test room can be loaded through the same room code without duplicating the movement system.

### Part 2 — Add object interaction and the scanner

**Goal:** walk to an object, identify it, and inspect or scan it.

Tasks:

- Add a single `E` interaction key and a restrained nearby-object prompt.
- Choose one nearby object consistently when interaction areas overlap.
- Add descriptions and closeable text panels.
- Implement a short scanner animation and a recovered-clue result.
- Prevent held keys from repeatedly activating the same action.
- Freeze movement while a modal reading panel is open, while allowing ambient rendering to continue.
- Begin with the breaker casing and Zhou's maintenance warning.

**Done when:** the player can approach the breaker, scan it, read the warning, close the panel, and resume walking. Repeated inspection does not duplicate the clue.

### Part 3 — Build the journal and inventory

**Goal:** make discovered information and carried objects easy to inspect.

Tasks:

- `J` opens the journal; `I` opens inventory; `Esc` closes the current panel.
- Use the Style B journal concept for paper, tabs, headings, and recovered document presentation.
- Give entries stable IDs, titles, readable text, and discovery order.
- Add a small notification when new information is recorded.
- Represent physical items separately from knowledge and story flags.
- Plan item selection for later badge use and evidence presentation in dialogue.
- Support keyboard navigation and scrolling or pagination for long entries.

**Done when:** a scanned warning appears once in the journal; a collected item appears once in inventory; opening and closing either screen preserves progress and player position.

### Part 4 — Finish the playable lobby puzzle

**Goal:** turn the approved room into the first complete gameplay sequence.

Tasks:

- Add a close-up breaker interface with four levers and four clearly labelled relays.
- Preserve the original initial states, lever mappings, scan prerequisite, move counter, and hints.
- Store lever state persistently, so closing the panel does not reset the puzzle.
- Animate lever pulls, relay changes, and restoration of power.
- Prepare matching powered/unpowered overlays or an alternate background where appropriate. The approved image already shows some emergency lighting; distinguish restored main power from those existing lights.
- On success, record the result and enable the route into the ruins corridor.

**Done when:** the player scans the casing, solves the original puzzle, sees power restored, and can continue. Journal access and the room's visual quality remain intact.

### Part 5 — Build a complete ruins chapter

**Goal:** make the entire first chapter playable through reaching the Rewinder.

Tasks:

- Create matching artwork for the ruins corridor, control room, and core-console area. Some can be zones within shared backgrounds rather than separate full rooms.
- Add exits, arrival positions, collision, and consistent transition fades.
- Recover Dr. Lin's badge from the collapsed panel and use it for legacy clearance.
- Present the recognition message and badge photograph as a story moment.
- Scan David's ruined diary and recover the revised time and his private words.
- Implement the calibration interface, original calculation, failure hints, and fallback choices.
- Prevent repeated pickup and preserve the original progression prerequisites.
- Add a clear current objective without exposing puzzle answers.

**Done when:** a new player can complete the lobby, recover the badge, enter the control room, read the diary, calibrate the machine, and reach the crossing sequence.

**First major milestone:** this is a complete first chapter. Review the art, controls, reading experience, and puzzle pacing here before making every remaining room.

### Part 6 — Add save/load and basic game management

**Implemented for the current story build.** See the current status and README for delivered scope; the tasks below retain the original design intent.

**Goal:** make the growing game practical to play over more than one session.

Tasks:

- Add a pause screen with resume, save/load, settings, and return-to-title options.
- Save room, position, story flags, collected clues, inventory, puzzle progress, conversation progress, FADE, and unlocked doors.
- Use versioned JSON save data, with basic validation and safe replacement of the previous save.
- Store saves in a writable user-data location, rather than inside an application bundle or source directory.
- Use safe save points or save only after an action is fully committed, so a reload cannot replay a FADE cost or duplicate a reward.
- Handle missing or damaged saves with a clear message and a usable new-game option.
- Add music/effects volume controls when audio is introduced and a readable text-speed setting when dialogue is introduced.

**Done when:** saving, closing the game, and loading restores the same room, progress, puzzle state, and inventory. Restarting a new game resets them correctly.

### Part 7 — Add the prologue and crossing sequences

**Goal:** convey the background through images, motion, sound, and text.

**Prologue integrated:** `python main.py` and `Launch The Way Home.command` play
all 12 shots, then fade into the unsolved lobby. Editable typewriter captions,
camera drift, dust, water ripples, lamp variation, machine pulses, sparks, embers,
rain, David's disappearance, the photograph dissolve, and the final title bring
each shot to life. Escape skips into gameplay; Enter reveals/advances; P pauses.
Focus loss pauses playback, and confirmed New game replays the prologue.
The numbered review player remains at `Launch Prologue.command`, with screenshots
in `reference/storyboard/prologue/README.md`. Source artwork is preserved.
The crossing is implemented with its rules, will gate, and arrival in the renewed laboratory. The prologue and both eras have ambient tracks, with a dedicated cue for crossing.

Tasks:

- Adapt the existing prologue into short scenes: the energy crisis, David's interview, the accident, and the engineer's return forty years later.
- Keep the original factual sequence and David's motivation; do not introduce new plot claims simply to fill artwork.
- Use a small number of matching illustrations with subtle animation and readable captions.
- Let the player advance dialogue and skip longer presentation after the important information has been made available.
- Record essential story clues in the journal so skipping a scene does not remove information needed for a puzzle.
- Present the crossing rules and the original deliberate choice to proceed or step back.
- Transition into the living laboratory using recognizable room composition, lighting, and sound.

**Done when:** the player understands the catastrophe, the personal reason for returning, the danger of the younger self, and the rules of FADE before entering the past.

### Part 8 — Build the living laboratory and dialogue

**Implemented for the current story build.** See the current status and README for delivered scope; the tasks below retain the original design intent.

**Goal:** explore the same place before the disaster and speak with its people.

Tasks:

- Create intact versions of the lobby/corridor and the required destination areas: preparation room, coolant room, experiment hall, and canteen window.
- Reuse architecture so the connection to the ruins is visible.
- Add David, the technician, Dr. Lin, and the younger engineer where the existing story requires them.
- Build dialogue panels, choices, portraits where useful, and conditional evidence options.
- Preserve David's photo-versus-diary choice and its effect on co-signing the abort.
- Introduce a clear FADE display and explain the cost of a paid action before commitment where useful.
- Give the technician a visible patrol animation, while preserving the original free waiting choice. Do not silently turn it into a reflex challenge.

**Done when:** the player can travel between the required areas, speak to David, present the correct evidence, and see FADE change only for intended paid actions.

### Part 9 — Complete puzzles, branches, and endings

**Implemented for the current story build.** See the current status and README for delivered scope; the tasks below retain the original design intent.

**Goal:** make every original outcome reachable through the graphical game.

Tasks:

- Add the coolant maintenance keypad and coordinate diagrams. Preserve the reasoning task and the original hints; do not automatically draw the answer before the player solves it.
- Implement the technician's alarm outcome, waiting choice, and the three vent choices.
- Implement designer override access, answer normalization, failure hints, and fallback choices.
- Preserve the deliberate assault choice and the deliberate choice to approach the younger self. Ordinary movement near a window should not accidentally replace an explicit terminal decision with an irreversible ending.
- Create concise matching ending sequences and restart/title options.
- Verify FADE exhaustion before resolving any competing successful or fatal outcome, as in the original.

**Done when:** all five ending routes can be completed from a new game, with correct prerequisites, costs, dialogue evidence, and ending precedence.

### Part 10 — Polish and prepare a complete release

**Goal:** make the whole game coherent and reliable outside the development folder.

Tasks:

- Add restrained room ambience, footsteps, scanner sounds, relay clicks, machine effects, and music where it supports the story.
- Review every new asset against the approved references. Fix mismatched scale, perspective, lighting, or character identity.
- Add foreground layers or masks where the character must pass behind objects; review foot placement and collision against the actual art.
- Review long text, keyboard focus, font size, contrast, captions, and optional reduction of flashing or strong screen effects.
- Check transitions, pause/resume, save/load, and restart for stale input or repeated actions.
- Test the slowest rooms with animation and UI visible. Target a stable 60 FPS on the development Mac; measure actual windowed performance rather than assuming it from headless tests.
- Package a standalone Mac build when the game is complete. Treat Windows packaging as a separate tested deliverable if requested.
- Include dependencies, asset provenance/licences, controls, save locations, and run instructions.
- Test a fresh extracted package from another working directory, with no dependency on this computer's absolute paths.
- Complete manual start-to-ending playthroughs and targeted regression checks for all routes.

**Done when:** the packaged game launches reliably, all five routes work, saves survive restarts, and the full visual and audio presentation is consistent.

## 7. Rules that must survive the graphical conversion

### FADE

- FADE is driven by committed actions, **not elapsed real time or distance walked**.
- Exploring the ruins is free.
- Walking within a room, reading, opening the journal, inspecting clues, puzzle retries, and the existing free waiting choice remain free.
- In the past, destination travel costs 4 outward and 4 on return when a return actually occurs. Do not also charge merely for walking across the room or opening a door prompt.
- Preserve the original paid dialogue/action costs and the technician's combined 19-point alarm event.
- Apply each paid action exactly once. Centralize the cost decision rather than updating FADE from animation frames or collision triggers.
- Reaching 100 FADE produces ending E before another ending can succeed.

### Story and puzzle continuity — spoilers

- Keep the revised test time at **04:16**. Do not copy an obsolete draft time from other project versions.
- Preserve the relay logic and initial state; Beta then Delta is a valid shortest solution.
- Preserve the calibration transformation and its result, **2322**.
- Preserve the coolant code **1473** and the consequences of **VENT 2**.
- David's diary provides evidence for co-signing; the photograph alone gives permission without the co-sign.
- Preserve these five outcomes:

| Ending | Required outcome |
|---|---|
| A — The Way Home | Stop the experiment, return to Dr. Lin, and retain memories through the co-signed abort. |
| B — A Stranger's Kitchen | Stop the experiment and return, at the cost of the old timeline's memories. |
| C — Five Meters | Stop the experiment through the coolant route but lose the return channel. |
| D — Two Graves | The confirmed assault produces the sacrificial outcome, subject to the FADE check. |
| E — FADE | Dissolution through exhaustion, stepping back at the will gate, or deliberately approaching the younger self. |

## 8. Suggested project structure

This is a proposed layout to introduce gradually during Part 1, not a claim that these files already exist. Keep modules small and understandable; a general-purpose game engine or elaborate framework is unnecessary.

```text
python-atmospheric-lobby/
  main.py                    # Start the application
  game/
    app.py                   # Event loop and screen changes
    player.py                # Movement and walking animation
    rooms.py                 # Load room data, draw layers, manage exits
    collision.py             # Walkable floor and solid objects
    state.py                 # Story, inventory, puzzle and dialogue progress
    actions.py               # Commit actions and apply FADE once
    interactions.py          # Nearby objects, inspect and scan
    dialogue.py              # Conversations and evidence choices
    puzzles.py               # Puzzle rules, separate from their UI
    saves.py                 # Versioned save/load
    cutscenes.py              # Timed images, captions and transitions
    ui/
      panels.py
      journal.py
      inventory.py
      puzzle_panels.py
  data/
    rooms/                   # Room geometry, exits and object IDs
    dialogue/                # Text, options and prerequisites
    journal/                 # Discoverable entry content
  assets/
    backgrounds/
    characters/
    foregrounds/
    ui/
    cutscenes/
    audio/
  tests/                     # State, puzzle, route and save regressions
  requirements.txt
  Launch Lobby.command
  README.md
  GAME_DEVELOPMENT_PLAN.md
```

Reuse the terminal game's calculations and story conditions, but adapt them into functions that take state and return results. The old `choose()`, `show_message()`, and room loops cannot simply run inside the graphical frame loop because they wait for terminal input.

Persistent state should include the original flags plus information previously held in local variables: scanned objects, relay states, lever count, puzzle failure counts, unlocked doors, dialogue position where needed, and room entry state. Store IDs and plain values in save data, not pygame surfaces or sprite objects.

## 9. Room and asset checklist

These are gameplay areas, not a requirement to draw one independent full background for each line.

| Area | Needed visual work | Main gameplay |
|---|---|---|
| Ruined lobby | Approved background retained; power-state overlays and breaker close-up | Scan casing, solve relays |
| Ruins corridor | Matching environment; fallen panel and badge detail | Find badge, reach locked control room |
| Ruined control room | Desk, diary close-up, clearance feedback | Recover diary and revised time |
| Core-console area | Calibration panel and Rewinder transition imagery | Calibrate and cross |
| Living lobby/corridor | Intact version of recognizable architecture | Past navigation and FADE context |
| Preparation room | David sprite/portrait and conversation staging | Permission and co-sign |
| Coolant room | Keypad, diagram panels, tanks, vents, technician frames | Maintenance puzzle, waiting, sabotage |
| Experiment hall | Override console and confrontation staging | Override or assault |
| Canteen window | Dr. Lin and younger engineer scene | Emotional reveal and deliberate approach choice |
| Ending scenes | Reusable kitchen imagery and route-specific closing images | Resolve all five outcomes |

For each new room, prepare: background art, walkable floor, solid objects, entrance positions, exits, interaction areas, foreground occlusion where needed, ambient effects, and both relevant power/era states.

For each art-generation request, use the approved images as references, specify the same camera and character proportions, state whether characters/UI must be absent, and save the prompt with the result. Inspect sprite sheets for consistent poses, cell placement, transparency, and foot baselines before integrating them.

## 10. Verification checkpoints

- After movement or collision changes: check walls, furniture edges, diagonal speed, frame-rate independence, and arrival positions.
- After interaction/UI changes: check one activation per key press, movement suspension, keyboard navigation, long text, and closing the current panel.
- After puzzle changes: check the original solutions, wrong answers, hint thresholds, and state persistence when leaving/reopening the interface.
- After FADE/dialogue changes: check exact costs, free actions, the co-sign branch, repeated visits, and exhaustion at the final paid action.
- After save changes: save/load before and after major puzzles and room transitions; check missing/corrupt data and a clean new game.
- Before release: run all five routes, inspect actual windowed rendering, and launch a fresh package on the intended platform.

## 11. Implementation status and next milestone

Implemented on 2 December 2026:

- Part 1: reusable movement/rendering, shared state, room definitions, interaction flow, and UI. `game/rooms.py` now holds per-room geometry and targets.
- Part 2: nearby-object inspection and animated scanning of the breaker casing, collapsed debris, and diary. Scans can be cancelled and do not duplicate records.
- Part 3: journal with paginated selection, and physical inventory with inspectable badge and recovered diary pages.
- Part 4: the complete original breaker puzzle, original hints, restored-power feedback, and a working route into the next chapter.
- Part 5: two matching rooms, room transitions and backtracking, both badge-recovery choices, legacy clearance, diary/remark recovery, and the original calibration puzzle with failure hints and fallback choices.

The story now reaches **all five endings** after the crossing into the living laboratory. David's two evidence branches, coolant puzzle and sabotage, override, assault confirmation, younger-self contact, and FADE failure are implemented. The restored lobby, corridor and preparation room preserve the ruined architecture; coolant, hall and canteen complete the past chapter.

### Current launchers

- `Launch The Way Home.command`: complete story from prologue through all five endings; add `--continue` to load the full-story slot.
- `Launch Lobby.command`: skip the prologue and play both levels from the lobby.
- `Launch Ruins.command`: start Chapter 2 with the lobby solved, without giving the player the badge, diary, or calibration solution.
- `Launch Past.command`: direct preview of the restored living base with prior evidence collected and past choices untouched.
- `Launch Prologue.command`: watch or browse all 12 numbered cinematic prologue shots; separate from game progress.
- Equivalent direct Python command: `python main.py --chapter ruins`.

Controls remain WASD/arrows to move, E to interact, F to scan, J for journal, and I for inventory. The original source files and approved artwork are preserved.

### New reference files

- `assets/ruins-corridor.png`: approved-style second-level corridor.
- `assets/ruins-control-room.png`: matching control-room interior and David's desk.
- `assets/ruins-corridor-collected.png`: the after-pickup source used as a small local patch to remove the badge from the floor.
- `ASSET_PROMPTS_RUINS.txt`: exact generation prompts and reference provenance.
- `preview-ruins-corridor.png`, `preview-ruins-control-room.png`, `preview-diary.png`, `preview-inventory.png`, and `preview-calibration.png`: screenshots from an actual input-driven playthrough.
- `tests/test_ruins.py`: chapter progression, reachability, gates, input, and backtracking regression checks.

Progress now supports atomic local checkpoints. **Parts 6–9 are implemented for the original story**: F5/F9 and continue, animated prologue, crossing, restored living base, dialogue, remaining puzzles, action-based FADE and five endings. Direct chapter launchers use separate save slots. **Part 10** includes ambient music and interaction sounds with F8 mute. Additional animation and accessibility settings, native packaging, and broad manual testing remain. See `STORY_ROUTES.md` and `reference/review/complete-game/README.md` for branch validation and screenshots.
