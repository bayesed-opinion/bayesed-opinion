"""Profile picture: level curves of a mixture of three Gaussians.

Two peaks and a shoulder, the shape of a belief that has not settled yet.
Needs numpy and Pillow.
"""

import numpy as np
from PIL import Image, ImageFilter

from svgkit import ASSETS

SIZE = 2000  # drawn at double size
BACKGROUND = np.array([7, 9, 14], float)
PEAK = np.array([255, 246, 226], float)
STOPS = np.array([(20, 18, 46), (70, 44, 130), (168, 62, 140), (240, 96, 72), (255, 186, 104), (255, 246, 226)])
# weight, mean x, mean y, spread x, spread y, correlation
GAUSSIANS = ((1, -0.75, 0.55, 0.62, 0.95, 0.6), (0.95, 0.85, -0.45, 0.85, 0.55, -0.45), (0.5, 0.75, 1.15, 0.45, 0.4, 0.1))


def main():
    axis = np.linspace(-2.5, 2.5, SIZE)
    x, y = np.meshgrid(axis, axis)
    density = 0
    for w, mx, my, sx, sy, r in GAUSSIANS:
        u, v = (x - mx) / sx, (y - my) / sy
        density = density + w * np.exp(-(u * u - 2 * r * u * v + v * v) / (2 * (1 - r * r)))

    # The square root of the log keeps the rings evenly spaced out to the edge.
    level = np.sqrt(np.clip(np.log(density.max()) - np.log(density + 1e-300), 0, None)) * 5.65
    gy, gx = np.gradient(level)
    distance = np.abs(level - np.round(level)) / (np.hypot(gx, gy) + 1e-9)
    far = np.clip(level / 16.8, 0, 1)
    line = np.clip(7.5 - 3.5 * far - distance, 0, 1) * (np.round(level) >= 1)
    places = np.linspace(0, 1, len(STOPS))
    colour = np.stack([np.interp(1 - far, places, STOPS[:, i]) for i in range(3)], -1)

    core = np.exp(-(level / 0.55) ** 2)[..., None]
    pixels = (BACKGROUND + (colour - BACKGROUND) * line[..., None]) * (1 - core) + PEAK * core
    image = Image.fromarray(np.clip(pixels, 0, 255).astype("uint8"))
    glow = np.asarray(image.filter(ImageFilter.GaussianBlur(SIZE / 70)), float)
    lit = 255 - (255 - np.asarray(image, float)) * (255 - 0.7 * glow) / 255
    Image.fromarray(np.clip(lit, 0, 255).astype("uint8")).resize((1000, 1000), Image.LANCZOS).save(
        ASSETS / "avatar.png", optimize=True)


if __name__ == "__main__":
    main()
