# Prologue samples — shots 1 and 2

Two cinematic pixel-art samples for the opening story. The artwork uses the
approved lobby as its style reference, with a cinematic camera instead of the
gameplay room's elevated view. Generated with the built-in image generation tool.

## Shot 1 — a city losing its light

**Caption:** Forty years ago, the world was running out of power.

Extreme wide riverfront establishing shot, with an 18–24mm-equivalent feel.
The city and dark sky establish the scale of the energy crisis; a small cluster
of warm windows suggests the lives affected by it.

![Shot 1, with caption](shot-01-city-preview.png)

## Shot 2 — homes left behind

**Caption:** Pumps stopped. Hospitals closed. Families left homes they might never see again.

A closer, doorway-framed domestic shot, with a 50mm-equivalent feel. The empty
chair, packed bags, unlit lamp, and family outside bring the crisis down to a
personal scale. The focal-length labels are art-direction references for the
drawn perspective, not a simulated 3D lens.

![Shot 2, with caption](shot-02-home-preview.png)

## Watch the preview

From the project root, double-click **Launch Story Samples.command**, or run:

```bash
bash "./Launch Story Samples.command"
```

The standalone player includes a gentle camera push, an editable caption band,
and letter-by-letter text at 30 characters per second. Shot 1 advances after
8 seconds; shot 2 holds after its 9-second presentation.

- Enter / Space: reveal the caption; press again to advance.
- Left / Right: browse the samples.
- R: restart from shot 1.
- Esc: exit.

These are sample compositions and timing, not the complete twelve-shot intro.
Window blackouts, curtain movement, sound, and the remaining shots are future
animation work. The preview is separate from the playable game's startup.

## Tracked source files

- `assets/cutscenes/samples/shot-01-city.png`: clean full-resolution city artwork.
- `assets/cutscenes/samples/shot-02-home.png`: clean full-resolution home artwork.
- `assets/cutscenes/samples/shots.json`: captions, lens references, and timings.
- `reference/storyboard/SAMPLE_SHOT_PROMPTS.txt`: exact generation prompts.
- `game/intro_samples.py`: Python preview player and captioned still renderer.
- `reference/storyboard/shot-01-city-preview.png` and
  `reference/storyboard/shot-02-home-preview.png`: rendered captioned samples.

Captions are not baked into the clean artwork, so text and timing can change
without regenerating the images. Keep each authored asset, prompt, and code
revision in the project's Git history; environments and caches remain ignored.
