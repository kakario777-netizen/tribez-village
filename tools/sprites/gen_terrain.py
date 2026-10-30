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
S = 512      # 게임 지형 2배 해상도 기준: 질감 1px = 지형 그림 1px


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


def ss_layer():
    """2배로 그려서 줄이는 덧그림 층 (가장자리 부드럽게)"""
    return Image.new('RGBA', (S * 2, S * 2), (0, 0, 0, 0))


def wrap_draw2(lay, fn):
    d = ImageDraw.Draw(lay)
    for ox in (-2 * S, 0, 2 * S):
        for oy in (-2 * S, 0, 2 * S):
            fn(d, ox, oy)


def merge(img, lay):
    small = lay.resize((S, S), Image.LANCZOS)
    out = img.convert('RGBA')
    out.alpha_composite(small)
    return out.convert('RGB')


def grass(name, col, seed, flowers=0, blades=7000, litter=0, clumps=60):
    img = base(col, 0.3, seed)
    rnd = random.Random(seed)
    lay = ss_layer()
    items = []
    # 풀잎: 밑동 어둡고 끝이 밝은 가는 잎, 덩어리로 모여 남
    centers = [(rnd.uniform(0, 2 * S), rnd.uniform(0, 2 * S)) for _ in range(clumps)]
    for _ in range(blades):
        if rnd.random() < 0.55:
            cx, cy = rnd.choice(centers)
            x, y = cx + rnd.gauss(0, 18), cy + rnd.gauss(0, 12)
        else:
            x, y = rnd.uniform(0, 2 * S), rnd.uniform(0, 2 * S)
        l = rnd.uniform(6, 14); lean = rnd.uniform(-4, 4); w = rnd.uniform(1.6, 2.8)
        items.append(('b', x % (2 * S), y % (2 * S), l, lean, w, shade(col, rnd.uniform(0.62, 0.95)), shade(col, rnd.uniform(1.15, 1.4))))
    for _ in range(litter):
        x, y = rnd.uniform(0, 2 * S), rnd.uniform(0, 2 * S)
        items.append(('l', x, y, rnd.uniform(3, 6), rnd.uniform(0, 3.14), 0, rnd.choice([(150, 110, 60), (126, 92, 50), (176, 140, 70), (110, 130, 50)]), None))
    for _ in range(flowers):
        x, y = rnd.uniform(0, 2 * S), rnd.uniform(0, 2 * S)
        items.append(('f', x, y, rnd.uniform(2.6, 4.2), 0, 0, rnd.choice([(255, 255, 245), (255, 236, 110), (255, 160, 200), (210, 170, 255), (255, 200, 120)]), None))
    items.sort(key=lambda t: t[2])

    def fn(d, ox, oy):
        for kind, x, y, l, lean, w, c1, c2 in items:
            x += ox; y += oy
            if kind == 'b':
                d.polygon([(x - w, y), (x + w, y), (x + lean, y - l)], fill=c1 + (255,))
                d.line([(x + lean * 0.3, y - l * 0.3), (x + lean, y - l)], fill=c2 + (255,), width=1)
            elif kind == 'l':
                d.ellipse((x - l, y - l * 0.5, x + l, y + l * 0.5), fill=c1 + (255,))
                d.line([(x - l * 0.7, y), (x + l * 0.7, y)], fill=shade(c1, 0.7) + (255,), width=1)
            else:
                for k in range(5):
                    a = k * 1.2566
                    px, py = x + math.cos(a) * l * 0.8, y + math.sin(a) * l * 0.55
                    d.ellipse((px - l * 0.55, py - l * 0.42, px + l * 0.55, py + l * 0.42), fill=c1 + (255,))
                d.ellipse((x - l * 0.35, y - l * 0.3, x + l * 0.35, y + l * 0.3), fill=(250, 200, 70, 255))
    wrap_draw2(lay, fn)
    img = merge(img, lay)
    img.save(os.path.join(OUT, name + '.png'))


def sand(name, seed):
    img = base((232, 210, 150), 0.12, seed)
    arr = np.asarray(img).astype(np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S * 2 * math.pi
    rip = np.sin(xx * 6 + np.sin(yy * 4) * 1.5 + yy * 2) * 0.5 + 0.5      # 이음매 없는 잔물결 무늬
    arr *= (0.94 + rip[..., None] * 0.08)
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    rnd = random.Random(seed)
    lay = ss_layer()
    pts = [(rnd.uniform(0, 2 * S), rnd.uniform(0, 2 * S), rnd.uniform(0.8, 2.2),
            rnd.choice([(248, 236, 194), (200, 176, 118), (222, 198, 142), (180, 160, 130)])) for _ in range(5000)]

    def fn(d, ox, oy):
        for x, y, r, c in pts:
            d.ellipse((x + ox - r, y + oy - r * 0.7, x + ox + r, y + oy + r * 0.7), fill=c + (255,))
    wrap_draw2(lay, fn)
    merge(img, lay).save(os.path.join(OUT, name + '.png'))


def water(name, col, seed, strength=1.0):
    img = base(col, 0.12, seed, ((3, 1.0), (8, 0.5)))
    arr = np.asarray(img).astype(np.float32)
    # 물빛 무늬 (이음매 없는 사인파 합)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S * 2 * math.pi
    c = (np.sin(xx * 3 + np.sin(yy * 4) * 1.4) + np.sin(yy * 3 + np.sin(xx * 3) * 1.6) + np.sin((xx + yy) * 5) * 0.4
         + np.sin((xx - yy) * 4 + np.sin(xx * 2)) * 0.4)
    c = np.clip((c - 1.3) * 0.8, 0, 1) * strength
    arr = arr + c[..., None] * np.array([70, 70, 60], np.float32)
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, name + '.png'))


def path(name, seed):
    img = base((160, 156, 140), 0.1, seed)
    rnd = random.Random(seed)
    stones = []
    for gy in range(0, S, 16):
        for gx in range(0, S, 22):  # (돌길: 512 질감에 맞춰 그대로 두 배 촘촘)
            x = gx + (8 if (gy // 16) % 2 else 0) + rnd.uniform(-2, 2)
            stones.append((x, gy + rnd.uniform(-1, 1), rnd.uniform(8, 10), shade((178, 174, 158), rnd.uniform(0.85, 1.12))))

    def fn(d, ox, oy):
        for x, y, w, c in stones:
            d.rounded_rectangle((x + ox, y + oy, x + ox + w * 2, y + oy + 13), radius=4, fill=c, outline=(116, 110, 96))
    wrap_draw(img, fn)
    img.save(os.path.join(OUT, name + '.png'))


if __name__ == '__main__':
    grass('grass', (116, 188, 60), 1, flowers=40)
    grass('flower', (124, 194, 66), 2, flowers=420)
    grass('forest', (86, 152, 52), 3, flowers=10, blades=5000, litter=500)
    sand('sand', 4)
    water('water', (80, 184, 206), 5, 0.55)
    water('sea', (50, 160, 196), 6, 0.45)
    path('path', 7)
    print('terrain done')
