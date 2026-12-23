"""Profile picture: a Clifford attractor.

Two short equations, repeated 72 million times. Each point is unpredictable,
yet together they always settle into this shape. Brightness is how often a
spot is visited, so the picture is a probability density.
Needs numpy and Pillow.
"""

import numpy as np
from PIL import Image, ImageFilter

from svgkit import ASSETS

SIZE = 2000  # drawn at double size
A, B, C, D = -1.7, 1.8, -1.9, -0.4
WALKERS, STEPS, WARM_UP = 120_000, 620, 20
BACKGROUND = np.array([7, 9, 14], float)
STOPS = np.array([(38, 34, 84), (110, 60, 160), (226, 78, 70), (255, 176, 92), (255, 244, 220)], float)


def visits():
    x, y = np.random.default_rng(0).uniform(-1, 1, (2, WALKERS))
    grid = np.zeros(SIZE * SIZE)
    for step in range(STEPS):
        x, y = np.sin(A * y) + C * np.cos(A * x), np.sin(B * x) + D * np.cos(B * y)
        if step >= WARM_UP:
            column = ((x / 6.2 + 0.5) * SIZE).astype(int)
            row = ((y / 6.2 * 1.75 + 0.507) * SIZE).astype(int)
            grid += np.bincount(row * SIZE + column, minlength=SIZE * SIZE)
    return grid.reshape(SIZE, SIZE)


def main():
    density = visits()
    level = np.clip(density / np.percentile(density[density > 0], 99.6), 0, 1) ** 0.36
    places = np.linspace(0, 1, len(STOPS))
    colour = np.stack([np.interp(level, places, STOPS[:, i]) for i in range(3)], -1)
    mix = np.clip(level * 3, 0, 1)[..., None]
    image = Image.fromarray((BACKGROUND * (1 - mix) + colour * mix).astype("uint8"))
    glow = np.asarray(image.filter(ImageFilter.GaussianBlur(SIZE / 70)), float)
    lit = 255 - (255 - np.asarray(image, float)) * (255 - 0.5 * glow) / 255
    Image.fromarray(np.clip(lit, 0, 255).astype("uint8")).resize((1000, 1000), Image.LANCZOS).save(
        ASSETS / "avatar.png", optimize=True)


if __name__ == "__main__":
    main()
