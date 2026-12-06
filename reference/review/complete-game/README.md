# Complete story build — visual review

All six past-world rooms and all five endings are implemented.

Run `bash "./Launch The Way Home.command"` for the full story, or `bash "./Launch Past.command"` to preview the living base.

![Ruins and restored past](before-after.png)

Artwork: built-in image generation. Exact prompts: `ASSET_PROMPTS_PAST.json` at the project root.

The paired ruined rooms are reference renders. Past-room and ending captures follow
scripted keyboard/walking routes. This gallery is not a claim of a native manual playthrough.

Rebuild with `.venv/bin/python tools/capture_complete_game.py`.

## Rooms, dialogue and puzzles

### 01 / Restored lobby

![01 / Restored lobby](past-lobby.png)

### 02 / Living corridor

![02 / Living corridor](past-corridor.png)

### 03 / David's preparation room

![03 / David's preparation room](past-preparation.png)

### David / Identity

![David / Identity](david-identity.png)

### David / Two signatures

![David / Two signatures](david-cosign.png)

### 04 / Experiment hall

![04 / Experiment hall](past-hall.png)

### Coolant / Coordinate puzzle

![Coolant / Coordinate puzzle](coolant-diagrams.png)

### 05 / Coolant room

![05 / Coolant room](past-coolant.png)

### 06 / Lin and your younger self

![06 / Lin and your younger self](past-canteen.png)

### Ending A

![Ending A](ending-a.png)

### Ending B

![Ending B](ending-b.png)

### Ending C

![Ending C](ending-c.png)

### Ending D

![Ending D](ending-d.png)

### Ending E

![Ending E](ending-e.png)

## Route validation

| Ending | FADE on the direct route |
|---|---:|
| A | 28% |
| B | 28% |
| C | 8% |
| D | 8% |
| E | 4% |
