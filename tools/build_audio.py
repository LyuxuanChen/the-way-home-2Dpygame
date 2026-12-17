"""Render the original score and effects offline with the Python standard library."""

from array import array
from math import exp, sin, tau
from pathlib import Path
from random import Random
import sys
import wave

RATE = 22050
LOOP_SECONDS = 24
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "audio"


def write_wave(name, samples, channels):
    pcm = array("h", (round(max(-1, min(1, sample)) * 32767) for sample in samples))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(OUTPUT / f"{name}.wav"), "wb") as file:
        file.setparams((channels, 2, RATE, 0, "NONE", "not compressed"))
        file.writeframes(pcm.tobytes())


def note(track, midi, start, duration, gain, pan, *, bell=False):
    frequency = 440 * 2 ** ((midi - 69) / 12)
    attack = 0.012 if bell else 1.45
    release = 0.35 if bell else 1.8
    length = len(track) // 2
    start_frame = round(start * RATE)
    for offset in range(round(duration * RATE)):
        time = offset / RATE
        envelope = min(1, time / attack, (duration - time) / release)
        phase = tau * frequency * time
        if bell:
            sample = (sin(phase) + 0.26 * sin(2.01 * phase) + 0.08 * sin(3.97 * phase))
            envelope *= exp(-2.3 * time)
        else:
            sample = (sin(phase) + 0.27 * sin(2 * phase) + 0.10 * sin(3 * phase))
            envelope *= 0.83 + 0.17 * sin(tau * 0.42 * time)
        index = ((start_frame + offset) % length) * 2
        track[index] += gain * envelope * sample * (1 - pan)
        track[index + 1] += gain * envelope * sample * pan


def bed(name, chords, melody, hum):
    frames = RATE * LOOP_SECONDS
    track = array("f", [0.0]) * (frames * 2)
    for frame in range(frames):
        # Integer cycles land on the same phase at the seam.
        phase = tau * frame / frames
        rumble = hum * (sin(phase * 1320) + 0.33 * sin(phase * 2641))
        swell = 0.74 + 0.26 * sin(phase * 3)
        track[2 * frame] = rumble * swell
        track[2 * frame + 1] = rumble * swell
    for bar, chord in enumerate(chords):
        for voice, pitch in enumerate(chord):
            note(track, pitch, bar * 6 - 0.5, 7.4, 0.14 / len(chord), 0.25 + voice * 0.17)
    for time, pitch in melody:
        note(track, pitch, time, 2.5, 0.085, 0.45, bell=True)
        note(track, pitch, time + 0.24, 2.5, 0.022, 0.73, bell=True)
    write_wave(name, track, 2)


def cue(name, duration, start, end, tone, noise, decay, seed):
    rng = Random(seed)
    filtered = phase = 0.0
    samples = []
    for frame in range(round(duration * RATE)):
        time = frame / RATE
        progress = time / duration
        phase += tau * (start + (end - start) * progress) / RATE
        filtered += 0.23 * (rng.uniform(-1, 1) - filtered)
        envelope = min(1, time / 0.012, (duration - time) / 0.04) * exp(-decay * progress)
        samples.append(envelope * (tone * (sin(phase) + 0.18 * sin(2.4 * phase)) + noise * filtered))
    write_wave(name, samples, 1)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    bed("prologue", [(38, 45, 53, 64), (34, 41, 50, 57), (41, 48, 57, 67), (33, 45, 50, 55)],
        [(1.2, 69), (2.9, 65), (5.1, 64), (9.5, 62), (13.4, 69), (15.0, 67), (18.1, 64), (21.6, 62)], 0.012)
    bed("ruins", [(38, 45, 48), (38, 43, 53), (36, 45, 51), (38, 45, 52)],
        [(3.7, 62), (11.2, 60), (18.1, 57)], 0.069)
    bed("past", [(38, 45, 54, 64), (43, 50, 57, 66), (35, 47, 54, 62), (33, 45, 52, 59)],
        [(0.9, 69), (2.4, 66), (4.8, 64), (7.1, 67), (11.3, 66), (14.6, 62), (18.9, 64), (21.3, 69)], 0.024)
    for parameters in (
        ("step_a", 0.16, 143, 69, 0.22, 0.59, 4, 31),
        ("step_b", 0.15, 121, 55, 0.20, 0.59, 4, 84),
        ("paper", 0.29, 252, 125, 0.02, 0.69, 2.5, 9),
        ("lever", 0.20, 238, 75, 0.38, 0.44, 3.9, 11),
        ("scan", 0.66, 306, 979, 0.42, 0.12, 2.2, 19),
        ("confirm", 0.43, 641, 790, 0.48, 0.04, 3.2, 70),
        ("reject", 0.32, 260, 130, 0.40, 0.05, 2.5, 29),
        ("door", 0.54, 96, 45, 0.36, 0.39, 1.6, 94),
        ("crossing", 1.95, 83, 331, 0.40, 0.35, 1.1, 25),
    ):
        cue(*parameters)


if __name__ == "__main__":
    main()
