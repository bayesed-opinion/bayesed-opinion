"""Shared drawing helpers: colour themes, text drawn as outlines, and SVG wrappers.

Text is converted to paths so it looks the same on every device, whichever
fonts are installed.
"""

from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

THEMES = {
    "dark": {
        "bg": "#11161d", "edge": "#262e39", "ink": "#eef2f6", "mute": "#9aa7b5", "faint": "#2b3440",
        "red": "#e8603c", "teal": "#00a3a3", "gold": "#b98a1e", "violet": "#7c7fe0",
        "cells": ["#1b222c", "#5b2a1f", "#8f3d29", "#c65233", "#ff8a63"],
    },
    "light": {
        "bg": "#ffffff", "edge": "#d9dee4", "ink": "#18202a", "mute": "#59636e", "faint": "#e6eaee",
        "red": "#d9482b", "teal": "#008e9a", "gold": "#b07a00", "violet": "#5b5fc7",
        "cells": ["#eceff2", "#f9cdbf", "#f09a80", "#e06a49", "#a8301a"],
    },
}

FILES = {"serif": "SourceSerif4-SemiBold.ttf", "sans": "Inter-Regular.ttf", "bold": "Inter-SemiBold.ttf"}


@lru_cache
def _font(name):
    font = TTFont(HERE / "fonts" / FILES[name])
    return font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


@lru_cache(maxsize=None)
def _glyph(name, char):
    glyphs, cmap, _ = _font(name)
    if ord(char) not in cmap:
        raise ValueError(f"{FILES[name]} has no glyph for {char!r}")
    glyph = glyphs[cmap[ord(char)]]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.0f}")
    glyph.draw(pen)
    return pen.getCommands(), glyph.width


def width(string, size, font="sans", track=0.0):
    upm = _font(font)[2]
    return sum(_glyph(font, c)[1] for c in string) * size / upm + track * size * max(len(string) - 1, 0)


def text(x, y, string, size, fill, font="sans", anchor="start", track=0.0, extra=""):
    """One line of text with its baseline at y."""
    total = width(string, size, font, track)
    x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
    upm = _font(font)[2]
    scale, cursor, parts = size / upm, 0.0, []
    for char in string:
        path, advance = _glyph(font, char)
        if path:
            parts.append(f'<path transform="translate({cursor:.0f} 0)" d="{path}"/>')
        cursor += advance + track * upm
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.5f} {-scale:.5f})" '
            f'fill="{fill}" {extra}>{"".join(parts)}</g>')


def wrap(string, size, max_width, font="sans"):
    lines, line = [], ""
    for word in string.split():
        trial = f"{line} {word}".strip()
        if line and width(trial, size, font) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


def svg(w, h, body, title, desc="", css=""):
    # The page is complete without animation, so people who prefer reduced
    # motion see the finished picture.
    still = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{title}</title><desc>{desc}</desc><style>{css}{still}</style>{body}</svg>\n")


def save(name, theme, content):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / f"{name}-{theme}.svg").write_text(content, encoding="utf-8", newline="\n")
