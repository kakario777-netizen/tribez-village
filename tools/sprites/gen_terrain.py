"""이음매 없는(타일링) 지형 질감 → app/src/main/assets/sprites/terrain/
grass, flower, forest, sand, water, sea, path
python3 tools/sprites/gen_terrain.py
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '../../app/src/main/assets/sprites/terrain')
os.makedirs(OUT, exist_ok=True)
S = 256


def tile_noise(cells, seed):
    """이음매 없는 부드러운 노이즈 (0..1)"""
    rng = np.random.default_rng(seed)
    g = rng.random((cells, cells)).astype(np.float32)
    big = np.tile(g, (3, 3))
    im = Image.fromarray((big * 255).astype(np.uint8)).resize((S * 3, S * 3), Image.BICUBIC)
    a = np.asarray(im).astype(np.float32)[S:2 * S, S:2 * S] / 255.0
    return a


def base(col, var, seed, octaves=((4, 1.0), (10, 0.5), (32, 0.25))):
    n = np.zeros((S, S), np.float32)
    tot = 0
    for i, (cells, w) in enumerate(octaves):
        n += tile_noise(cells, seed + i) * w
        tot += w
    n = n / tot - 0.5
    arr = np.stack([np.clip(col[i] * (1 + n * var), 0, 255) for i in range(3)], -1)
    return Image.fromarray(arr.astype(np.uint8), 'RGB')


def wrap_draw(img, fn):
    """가장자리에서 잘리는 무늬가 반대편에 이어지게 9번 그림"""
    d = ImageDraw.Draw(img)
    for ox in (-S, 0, S):
        for oy in (-S, 0, S):
            fn(d, ox, oy)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def grass(name, col, seed, flowers=0, blades=900, litter=0):
    img = base(col, 0.28, seed)
    rnd = random.Random(seed)
    items = []
    for _ in range(blades):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        l = rnd.uniform(3, 7)
        lean = rnd.uniform(-2, 2)
        c = shade(col, rnd.choice([0.72, 0.8, 1.18, 1.28]))
        items.append(('b', x, y, l, lean, c))
    for _ in range(litter):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        items.append(('l', x, y, rnd.uniform(1.5, 3), 0, rnd.choice([(150, 110, 60), (120, 90, 50), (170, 140, 70)])))
    for _ in range(flowers):
        x, y = rnd.uniform(0, S), rnd.uniform(0, S)
        items.append(('f', x, y, rnd.uniform(1.4, 2.4), 0,
                      rnd.choice([(255, 255, 245), (255, 236, 110), (255, 160, 200), (210, 170, 255)])))

    def fn(d, ox, oy):
        for kind, x, y, l, lean, c in items:
            x += ox; y += oy
            if kind == 'b':
                d.line([(x, y), (x + lean, y - l)], fill=c, width=1)
            elif kind == 'l':
                d.ellipse((x - l, y - l * 0.6, x + l, y + l * 0.6), fill=c)
            else:
                d.ellipse((x - l, y - l, x + l, y + l), fill=c)
                d.ellipse((x - l * 0.35, y - l * 0.35, x + l * 0.35, y + l * 0.35), fill=(250, 210, 80))
    wrap_draw(img, fn)
    img = img.filter(ImageFilter.SMOOTH)
    img.save(os.path.join(OUT, name + '.png'))


def sand(name, seed):
    img = base((232, 210, 150), 0.12, seed)
    rnd = random.Random(seed)
    pts = [(rnd.uniform(0, S), rnd.uniform(0, S), rnd.choice([(246, 232, 186), (206, 182, 122), (220, 196, 140)])) for _ in range(1600)]

    def fn(d, ox, oy):
        for x, y, c in pts:
            d.point((x + ox, y + oy), fill=c)
    wrap_draw(img, fn)
    img.save(os.path.join(OUT, name + '.png'))


def water(name, col, seed, strength=1.0):
    img = base(col, 0.12, seed, ((3, 1.0), (8, 0.5)))
    arr = np.asarray(img).astype(np.float32)
    # 물빛 무늬 (이음매 없는 사인파 합)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S * 2 * math.pi
    c = (np.sin(xx * 2 + np.sin(yy * 3) * 1.2) + np.sin(yy * 2 + np.sin(xx * 2) * 1.4) + np.sin((xx + yy) * 3) * 0.5)
    c = np.clip((c - 1.2) * 0.9, 0, 1) * strength
    arr = arr + c[..., None] * np.array([70, 70, 60], np.float32)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, name + '.png'))


def path(name, seed):
    img = base((160, 156, 140), 0.1, seed)
    rnd = random.Random(seed)
    stones = []
    for gy in range(0, S, 16):
        for gx in range(0, S, 22):
            x = gx + (8 if (gy // 16) % 2 else 0) + rnd.uniform(-2, 2)
            stones.append((x, gy + rnd.uniform(-1, 1), rnd.uniform(8, 10), shade((178, 174, 158), rnd.uniform(0.85, 1.12))))

    def fn(d, ox, oy):
        for x, y, w, c in stones:
            d.rounded_rectangle((x + ox, y + oy, x + ox + w * 2, y + oy + 13), radius=4, fill=c, outline=(116, 110, 96))
    wrap_draw(img, fn)
    img.save(os.path.join(OUT, name + '.png'))


if __name__ == '__main__':
    grass('grass', (116, 188, 60), 1, flowers=26)
    grass('flower', (124, 194, 66), 2, flowers=150)
    grass('forest', (86, 152, 52), 3, flowers=6, blades=700, litter=120)
    sand('sand', 4)
    water('water', (80, 184, 206), 5, 0.55)
    water('sea', (50, 160, 196), 6, 0.45)
    path('path', 7)
    print('terrain done')
