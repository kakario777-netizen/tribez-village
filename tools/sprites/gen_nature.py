"""나무·덤불·돌 스프라이트 → app/src/main/assets/sprites/obstacles/
같은 종류 여러 장은 <id>_1, <id>_2 ... (게임이 섞어 씀)
python3 tools/sprites/gen_nature.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from painter import Free, shade, OUTLINE, K, rgb  # noqa: E402
from PIL import ImageDraw  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), '../../app/src/main/assets/sprites/obstacles')
os.makedirs(OUT, exist_ok=True)

W1 = 70     # 1x1 장애물 그림 폭 (게임: 타일폭 64 x 1.1)
W2 = 141    # 2x2


def ground_shadow(c, rx, ry, dx=4):
    c.soft_ellipse((c.gx + (dx - rx) * K, c.gy - ry * K, c.gx + (dx + rx) * K, c.gy + ry * K), (20, 40, 10), 95, 2)


def trunk(c, w, h, col=(124, 82, 44)):
    pts = [c.P(-w * 0.6, 0), c.P(w * 0.6, 0), c.P(w * 0.45, -h), c.P(-w * 0.45, -h)]
    c.gpoly(pts, shade(col, 1.15), shade(col, 0.8), vertical=False)
    # 뿌리
    c.poly([c.P(-w * 0.6, 0), c.P(-w * 1.3, 1), c.P(-w * 0.4, -2)], shade(col, 0.95))
    c.poly([c.P(w * 0.6, 0), c.P(w * 1.2, 1.2), c.P(w * 0.35, -2)], shade(col, 0.8))


def crown(c, cx, cy, r, col, lobes, seed, outline=True):
    rnd = random.Random(seed)
    # 아래·뒤 그늘 덩어리
    for i in range(lobes):
        a = math.pi * 2 * i / lobes + rnd.uniform(-0.3, 0.3)
        rr = r * rnd.uniform(0.5, 0.62)
        c.blob(cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.42 + r * 0.08, rr, shade(col, 0.72), light=False, outline=outline)
    c.blob(cx, cy, r * 0.82, col, light=True, outline=False)
    # 앞쪽 밝은 덩어리들
    for i in range(lobes // 2 + 1):
        a = math.pi * (0.9 + i * 0.35)
        rr = r * rnd.uniform(0.32, 0.42)
        c.blob(cx + math.cos(a) * r * 0.4, cy + math.sin(a) * r * 0.35, rr, shade(col, 1.08), light=True, outline=False)
    # 잎 결
    lay = c.layer()
    d = ImageDraw.Draw(lay)
    for _ in range(int(r * 4)):
        a = rnd.uniform(0, math.pi * 2); dist = rnd.uniform(0, r * 0.8)
        x = c.gx + (cx + math.cos(a) * dist) * K; y = c.gy + (cy + math.sin(a) * dist * 0.85) * K
        d.arc((x - 2.2 * K, y - 1.6 * K, x + 2.2 * K, y + 1.6 * K), 200, 340, fill=rgb(shade(col, rnd.choice([0.7, 1.25]))), width=int(0.7 * K))
    c.comp(lay)


def round_tree(name, col, s=1.0, fruit=None, seed=1):
    c = Free(W1, 108, 4)
    ground_shadow(c, 22 * s, 8 * s)
    trunk(c, 6 * s, 30 * s)
    crown(c, 0, -52 * s, 30 * s, col, 6, seed)
    if fruit:
        rnd = random.Random(seed + 5)
        for _ in range(9):
            a = rnd.uniform(0, math.pi * 2); dd = rnd.uniform(4, 22) * s
            x, y = math.cos(a) * dd, -52 * s + math.sin(a) * dd * 0.8
            c.ellipse((c.gx + (x - 3) * K, c.gy + (y - 3) * K, c.gx + (x + 3) * K, c.gy + (y + 3) * K), fruit, ow=0.7)
            c.ellipse((c.gx + (x - 1.6) * K, c.gy + (y - 2.2) * K, c.gx + (x - 0.2) * K, c.gy + (y - 0.8) * K), (255, 220, 220), outline=False)
    c.save(os.path.join(OUT, name + '.png'))


def pine(name, seed=1, s=1.0):
    c = Free(W1, 118, 4)
    ground_shadow(c, 18 * s, 7 * s)
    trunk(c, 5 * s, 16 * s, (110, 70, 40))
    rnd = random.Random(seed)
    layers = [(-12, 30, (30, 104, 66)), (-34, 25, (38, 120, 76)), (-54, 19, (48, 136, 86)), (-72, 13, (62, 152, 98))]
    for (y, half, col) in layers:
        top = y - half * 1.25
        # 톱니 모양 아래 가장자리
        pts = [c.P(0, top * s)]
        n = 7
        for i in range(n + 1):
            t = i / n
            x = (half - 2 * half * t) * s
            yy = (y + (3 if i % 2 == 0 else -1)) * s
            pts.append(c.P(x, yy))
        c.gpoly(pts[0:1] + pts[1:], shade(col, 0.9), shade(col, 0.75), vertical=False)
        c.poly([c.P(0, top * s), c.P(-half * 0.95 * s, (y + 1) * s), c.P(-half * 0.2 * s, (y + 2) * s)], shade(col, 1.18), outline=False)
        for _ in range(6):
            xx = rnd.uniform(-half * 0.6, half * 0.6) * s; yy = rnd.uniform(top + half * 0.5, y) * s
            c.line([c.P(xx, yy), c.P(xx + 2, yy + 2)], shade(col, 1.3), 0.7)
    c.save(os.path.join(OUT, name + '.png'))


def big_tree(name):
    c = Free(W2, 190, 6)
    ground_shadow(c, 52, 18, 8)
    trunk(c, 14, 62, (116, 76, 40))
    # 큰 가지
    c.line([c.P(-4, -50), c.P(-26, -78)], OUTLINE[:3], 7); c.line([c.P(-4, -50), c.P(-26, -78)], (116, 76, 40), 5)
    c.line([c.P(5, -54), c.P(28, -82)], OUTLINE[:3], 7); c.line([c.P(5, -54), c.P(28, -82)], (116, 76, 40), 5)
    crown(c, -26, -96, 36, (110, 172, 50), 7, 11)
    crown(c, 28, -100, 36, (104, 166, 46), 7, 12)
    crown(c, 0, -128, 42, (126, 188, 56), 8, 13)
    c.save(os.path.join(OUT, name + '.png'))


def stump(name):
    c = Free(W1, 40, 4)
    ground_shadow(c, 14, 5)
    col = (130, 86, 46)
    c.gpoly([c.P(-10, -2), c.P(10, -2), c.P(9, -12), c.P(-9, -12)], shade(col, 1.15), shade(col, 0.75), vertical=False)
    c.ellipse((c.gx - 10 * K, c.gy - 5 * K, c.gx + 10 * K, c.gy + 1 * K), shade(col, 0.85))
    c.ellipse((c.gx - 9.5 * K, c.gy - 15.5 * K, c.gx + 9.5 * K, c.gy - 8.5 * K), (226, 190, 136))
    for r in (6.5, 3.5):
        lay = c.layer()
        ImageDraw.Draw(lay).ellipse((c.gx - r * K, c.gy - (12 + r * 0.36) * K, c.gx + r * K, c.gy - (12 - r * 0.36) * K),
                                    outline=rgb((176, 128, 76)), width=int(0.8 * K))
        c.comp(lay)
    # 뿌리
    c.poly([c.P(-10, -2), c.P(-15, 1), c.P(-8, -5)], shade(col, 0.95))
    c.poly([c.P(9, -2), c.P(14, 1.5), c.P(8, -6)], shade(col, 0.8))
    c.save(os.path.join(OUT, name + '.png'))


def bush(name, berries=None, seed=3, col=(78, 150, 46)):
    c = Free(W1, 50, 4)
    ground_shadow(c, 18, 6)
    c.blob(-9, -10, 10, shade(col, 0.85))
    c.blob(9, -10, 10, shade(col, 0.82))
    c.blob(0, -18, 12, col)
    c.blob(-4, -9, 8, shade(col, 1.05))
    if berries:
        rnd = random.Random(seed)
        for _ in range(12):
            x = rnd.uniform(-15, 15); y = rnd.uniform(-26, -5)
            c.ellipse((c.gx + (x - 2.4) * K, c.gy + (y - 2.4) * K, c.gx + (x + 2.4) * K, c.gy + (y + 2.4) * K), berries, ow=0.6)
            c.ellipse((c.gx + (x - 1.2) * K, c.gy + (y - 1.8) * K, c.gx + (x - 0.2) * K, c.gy + (y - 0.8) * K), (230, 230, 255), outline=False)
    c.save(os.path.join(OUT, name + '.png'))


def grass(name, seed=4):
    c = Free(W1, 36, 4)
    rnd = random.Random(seed)
    ground_shadow(c, 13, 4, 2)
    for i in range(11):
        x = rnd.uniform(-11, 11)
        h = rnd.uniform(12, 24)
        lean = rnd.uniform(-6, 6)
        col = rnd.choice([(70, 140, 40), (96, 170, 52), (126, 196, 66)])
        c.poly([c.P(x - 3.5, 0), c.P(x + 3.5, 0), c.P(x + lean, -h)], col, ow=0.5)
        c.line([c.P(x, -1), c.P(x + lean * 0.8, -h * 0.85)], shade(col, 1.25), 0.6)
    c.save(os.path.join(OUT, name + '.png'))


def boulder(c, x, y, r, col=(150, 146, 138)):
    box = (c.gx + (x - r) * K, c.gy + (y - r * 1.2) * K, c.gx + (x + r) * K, c.gy + (y + r * 0.25) * K)
    c.ellipse(box, shade(col, 0.72), ow=1.1)
    c.ellipse((box[0] + r * 0.12 * K, box[1], box[2] - r * 0.22 * K, box[3] - r * 0.3 * K), col, outline=False)
    c.ellipse((box[0] + r * 0.32 * K, box[1] + r * 0.14 * K, box[0] + r * 1.0 * K, box[1] + r * 0.62 * K), shade(col, 1.2), outline=False)
    c.line([c.P(x - r * 0.2, y - r * 0.8), c.P(x + r * 0.1, y - r * 0.45), c.P(x - r * 0.05, y - r * 0.2)], shade(col, 0.55), 0.9)


def stone(name):
    c = Free(W1, 46, 4)
    ground_shadow(c, 18, 6)
    boulder(c, -3, 0, 15)
    boulder(c, 10, 1, 8, (140, 136, 128))
    c.save(os.path.join(OUT, name + '.png'))


def big_stone(name):
    c = Free(W2, 90, 6)
    ground_shadow(c, 50, 15, 6)
    boulder(c, -18, -6, 28)
    boulder(c, 22, -2, 24, (140, 136, 128))
    boulder(c, 2, 4, 18, (156, 150, 140))
    c.save(os.path.join(OUT, name + '.png'))


if __name__ == '__main__':
    round_tree('tree_1', (132, 196, 44), 1.0, seed=1)
    round_tree('tree_2', (104, 176, 50), 1.08, seed=2)
    pine('tree_3', seed=3)
    round_tree('tree_4', (150, 204, 60), 0.92, seed=4)
    pine('tree_5', seed=5, s=1.1)
    round_tree('apple_tree', (110, 180, 48), 1.0, fruit=(220, 40, 40), seed=6)
    big_tree('big_tree')
    stump('stump')
    bush('bush', seed=7)
    bush('berry_bush', berries=(84, 70, 200), seed=8, col=(70, 140, 44))
    bush('berry_bush_empty', seed=9, col=(70, 140, 44))
    grass('grass')
    stone('stone')
    big_stone('big_stone')
    print('nature done')
