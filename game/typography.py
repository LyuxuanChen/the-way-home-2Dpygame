"""Shared fonts and word wrapping for the game and prologue."""

from pathlib import Path

import pygame

FONT_DIR = Path(__file__).resolve().parents[1] / "assets" / "fonts"


def ui_font(size, *, bold=False):
    weight = "Bold" if bold else "Regular"
    # Match the visible size of the old default font so existing panels still fit.
    return pygame.font.Font(FONT_DIR / f"AtkinsonHyperlegible-{weight}.ttf", round(size * 0.8))


def wrap_lines(text, font, width):
    lines = []
    for paragraph in text.split("\n"):
        current = []
        paragraph_lines = []
        for word in paragraph.split():
            if current and font.size(" ".join([*current, word]))[0] > width:
                paragraph_lines.append(current)
                current = []
            current.append(word)
        # Keep a short final word with some context when the line has room.
        if len(current) == 1 and paragraph_lines and len(paragraph_lines[-1]) >= 3:
            preceding = paragraph_lines[-1]
            if font.size(" ".join([preceding[-1], *current]))[0] <= width:
                current.insert(0, preceding.pop())
        paragraph_lines.append(current)
        lines.extend(" ".join(words) for words in paragraph_lines)
    return lines
