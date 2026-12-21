# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draw the default pixel landscape without downloading artwork."""
import math
import random
from itertools import pairwise

from PIL import Image, ImageDraw


def landscape():
    rng = random.Random(17)
    sky = Image.new("L", (640, 360))
    draw = ImageDraw.Draw(sky)
    moon_x, moon_y = 456, 109
    for y in range(360):
        for x in range(640):
            distance = math.hypot(x - moon_x, y - moon_y)
            glow = 46 * math.exp(-distance / 85)
            shade = 8 + 44 * (y / 240) ** 2 + glow
            sky.putpixel((x, y), round(shade + rng.random() * 1.5))
    for _ in range(420):
        x, y = rng.randrange(640), rng.randrange(195)
        draw.point((x, y), rng.randint(62, 162))
    for x, y in [(303, 75), (379, 121), (559, 48), (521, 156), (228, 42)]:
        draw.line((x - 1, y, x + 1, y), 170)
        draw.line((x, y - 2, x, y + 2), 170)
        draw.point((x, y), 255)
    draw.ellipse((414, 67, 498, 151), 231)
    for _ in range(18):
        x, y = rng.randrange(275, 630), rng.randrange(105, 175)
        for i in range(rng.randint(3, 7)):
            start = x + rng.randint(-25, 15)
            draw.line((start, y + i, start + rng.randint(20, 68), y + i), 67)

    def ridge(points, shade, trees):
        for (x0, y0), (x1, y1) in pairwise(points):
            noise = 0
            for x in range(x0, x1):
                noise = noise * 0.89 + rng.uniform(-1.8, 1.8)
                y = round(y0 + (y1 - y0) * (x - x0) / (x1 - x0) + noise)
                draw.line((x, y, x, 359), shade)
                if trees and rng.random() < 0.33:
                    h = rng.randint(4, trees)
                    for k in range(h):
                        w = int(k * rng.uniform(0.06, 0.2))
                        draw.line((x - w, y - h + k, x + w, y - h + k), shade)

    ridge([(0, 140), (220, 183), (328, 132), (420, 202), (505, 164),
           (534, 178), (596, 126), (640, 148)], 50, 0)
    ridge([(0, 136), (224, 171), (374, 218), (480, 199), (640, 166)], 33, 9)
    ridge([(0, 175), (270, 202), (457, 243), (640, 180)], 19, 14)
    draw.rectangle((0, 246, 639, 359), 39)
    for _ in range(1700):
        y = rng.randrange(246, 360)
        x = rng.randrange(640)
        light = abs(x - moon_x) < rng.uniform(5, 50 + (y - 246) / 2)
        draw.line((x, y, x + rng.randrange(1, 12), y),
                  rng.randrange(75, 175) if light else rng.randrange(18, 59))
    ridge([(0, 130), (180, 220), (355, 271), (464, 338), (640, 246)], 11, 20)
    ridge([(0, 205), (190, 279), (400, 341), (506, 345), (640, 217)], 5, 52)
    return sky.resize((3840, 2160), Image.Resampling.NEAREST)
