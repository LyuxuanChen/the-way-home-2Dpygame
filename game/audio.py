"""Mix the soundtrack and interaction sounds without blocking the game loop."""

import pygame

from .world import ROOT

AUDIO_DIR = ROOT / "assets" / "audio"
AMBIENCE = ("prologue", "ruins", "past")
EFFECTS = ("step_a", "step_b", "paper", "lever", "scan", "confirm", "reject", "door", "crossing")


class GameAudio:
    def __init__(self, muted=False):
        self.muted = muted
        self.available = False
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.set_reserved(len(AMBIENCE))
            self.tracks = {name: pygame.mixer.Sound(AUDIO_DIR / f"{name}.wav") for name in AMBIENCE}
            self.effects = {name: pygame.mixer.Sound(AUDIO_DIR / f"{name}.wav") for name in EFFECTS}
        except (pygame.error, OSError):
            return
        self.channels = {name: pygame.mixer.Channel(i) for i, name in enumerate(AMBIENCE)}
        self.gains = dict.fromkeys(AMBIENCE, 0.0)
        for name, sound in self.effects.items():
            sound.set_volume(0.22 if name.startswith("step_") else 0.34)
        self.available = True

    def toggle(self):
        self.muted = not self.muted
        if self.available and self.muted:
            pygame.mixer.stop()
            self.gains = dict.fromkeys(AMBIENCE, 0.0)

    def focus(self, focused):
        if self.available:
            if focused:
                pygame.mixer.unpause()
            else:
                pygame.mixer.pause()

    def play(self, name):
        if self.available and not self.muted:
            self.effects[name].play()

    def update(self, scene, dt, quiet=False):
        if not self.available or self.muted:
            return
        for name, channel in self.channels.items():
            target = 0.2 if quiet else 0.58
            if name != scene:
                target = 0.0
            gain = self.gains[name]
            step = min(1.0, dt * 3.5)
            gain += (target - gain) * step
            if target == 0 and gain < 0.005:
                gain = 0.0
                if channel.get_busy():
                    channel.stop()
            elif gain > 0:
                if not channel.get_busy():
                    channel.play(self.tracks[name], loops=-1)
                channel.set_volume(gain)
            self.gains[name] = gain
