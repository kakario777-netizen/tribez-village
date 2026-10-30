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
    """원작풍 잎 뭉치: 빛 받는 작은 공 여러 개를 뒤→앞으로 쌓음"""
    rnd = random.Random(seed)
    clumps = []
    for i in range(lobes * 3):
        a = rnd.uniform(0, math.pi * 2)
        dist = r * math.sqrt(rnd.uniform(0.05, 1.0)) * 0.62
        x = cx + math.cos(a) * dist
        y = cy + math.sin(a) * dist * 0.85
        rr = r * rnd.uniform(0.34, 0.5)
        clumps.append((y + (x - cx) * -0.15, x, y, rr))
    clumps.sort()
    # 울퉁불퉁한 실루엣 테두리 (덩어리마다 조금 크게 어둡게)
    for depth, x, y, rr in clumps:
        e = rr * 1.07 + 0.8
        c.ellipse((c.gx + (x - e) * K, c.gy + (y - e) * K, c.gx + (x + e) * K, c.gy + (y + e) * K), shade(col, 0.38), outline=False)
    # 아래쪽 그늘 덩어리
    c.ellipse((c.gx + (cx - r * 0.75) * K, c.gy + (cy - r * 0.2) * K, c.gx + (cx + r * 0.75) * K, c.gy + (cy + r * 0.75) * K), shade(col, 0.55), outline=False)
    for depth, x, y, rr in clumps:
        t = (y - (cy - r)) / (2 * r)
        cc = shade(col, 0.82 + (1 - t) * 0.28 + rnd.uniform(-0.05, 0.05))
        c.sphere((c.gx + (x - rr) * K, c.gy + (y - rr) * K, c.gx + (x + rr) * K, c.gy + (y + rr) * K), cc, amb=0.5, dif=0.7, spec=0.12)
    # 잎 결 (작은 밝은 잎 조각)
    lay = c.layer()
    d = ImageDraw.Draw(lay)
    for _ in range(int(r * 6)):
        a = rnd.uniform(0, math.pi * 2); dist = rnd.uniform(0, r * 0.85)
        x = c.gx + (cx + math.cos(a) * dist) * K; y = c.gy + (cy + math.sin(a) * dist * 0.85) * K
        up = math.sin(a) < 0.2
        cl = shade(col, 1.35 if up else 0.7)
        d.ellipse((x - 1.4 * K, y - 0.9 * K, x + 1.4 * K, y + 0.9 * K), fill=rgb(cl, 150))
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
            c.sphere((c.gx + (x - 3.2) * K, c.gy + (y - 3.2) * K, c.gx + (x + 3.2) * K, c.gy + (y + 3.2) * K), fruit, spec=0.4)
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
    crown(c, 0, -14, 17, col, 5, seed)
    if berries:
        rnd = random.Random(seed)
        for _ in range(12):
            x = rnd.uniform(-15, 15); y = rnd.uniform(-26, -5)
            c.sphere((c.gx + (x - 2.6) * K, c.gy + (y - 2.6) * K, c.gx + (x + 2.6) * K, c.gy + (y + 2.6) * K), berries, spec=0.45)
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
    box = (c.gx + (x - r) * K, c.gy + (y - r * 1.25) * K, c.gx + (x + r) * K, c.gy + (y + r * 0.2) * K)
    c.ellipse(box, shade(col, 0.5), outline=True, ow=0.9)
    inset = 0.6 * K
    c.sphere((box[0] + inset, box[1] + inset, box[2] - inset, box[3] - inset), col, amb=0.5, dif=0.7, spec=0.15)
    c.line([c.P(x - r * 0.25, y - r * 0.85), c.P(x + r * 0.05, y - r * 0.5), c.P(x - r * 0.1, y - r * 0.2)], shade(col, 0.5), 0.9, 200)
    c.line([c.P(x + r * 0.35, y - r * 0.4), c.P(x + r * 0.6, y - r * 0.25)], shade(col, 0.55), 0.7, 180)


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


def terrain_rock(idx, seed):
    """바위 언덕용 갈색 바위 (terrain/rock_N) — 지형에 박혀 있는 느낌"""
    c = Free(60, 54, 6)
    rnd = random.Random(seed)
    cols = [(178, 140, 96), (166, 132, 92), (186, 152, 106), (158, 140, 118)]
    ground_shadow(c, 26, 7, 2)
    parts = sorted([(rnd.uniform(-12, 12), rnd.uniform(-4, 3), rnd.uniform(9, 15)) for _ in range(3)], key=lambda t: t[1])
    for (x, y, r) in parts:
        boulder(c, x, y, r, cols[rnd.randrange(len(cols))])
    if rnd.random() < 0.45:
        # 바위틈 풀
        for k in range(5):
            x = rnd.uniform(-16, 16)
            c.poly([c.P(x - 1.5, 2), c.P(x + 1.5, 2), c.P(x + rnd.uniform(-2, 2), -rnd.uniform(5, 9))], (96, 166, 52), ow=0.4)
    c.save(os.path.join(os.path.dirname(OUT), 'terrain', f'rock_{idx}.png'))


def decal(name, kind, seed):
    """바닥 장식 (꽃무더기·자갈·풀포기·버섯·고사리·조개) → terrain/decal_*"""
    c = Free(34, 30, 4)
    rnd = random.Random(seed)
    if kind == 'flowers':
        cols = rnd.sample([(255, 250, 240), (255, 220, 80), (250, 120, 170), (190, 140, 250), (255, 150, 70)], 2)
        for _ in range(4):
            x = rnd.uniform(-9, 9)
            c.poly([c.P(x - 1.2, 0), c.P(x + 1.2, 0), c.P(x + rnd.uniform(-2, 2), -rnd.uniform(6, 10))], (80, 150, 50), ow=0.4)
        for _ in range(7):
            x, y = rnd.uniform(-10, 10), rnd.uniform(-12, -3)
            col = rnd.choice(cols)
            for k in range(5):
                a = k * 1.2566
                px, py = x + math.cos(a) * 1.6, y + math.sin(a) * 1.2
                c.ellipse((c.gx + (px - 1.3) * K, c.gy + (py - 1.0) * K, c.gx + (px + 1.3) * K, c.gy + (py + 1.0) * K), col, ow=0.3)
            c.ellipse((c.gx + (x - 0.8) * K, c.gy + (y - 0.7) * K, c.gx + (x + 0.8) * K, c.gy + (y + 0.7) * K), (250, 200, 60), outline=False)
    elif kind == 'pebbles':
        ground_shadow(c, 12, 3, 1)
        for _ in range(5):
            x, y, r = rnd.uniform(-10, 10), rnd.uniform(-2, 1.5), rnd.uniform(2, 4)
            col = rnd.choice([(184, 178, 168), (196, 180, 150), (168, 164, 158)])
            c.sphere((c.gx + (x - r) * K, c.gy + (y - r * 0.8) * K, c.gx + (x + r) * K, c.gy + (y + r * 0.4) * K), col, spec=0.2)
    elif kind == 'tuft':
        for _ in range(12):
            x = rnd.uniform(-8, 8); h = rnd.uniform(7, 14); lean = rnd.uniform(-4, 4)
            col = rnd.choice([(70, 140, 40), (96, 170, 52), (126, 196, 66)])
            c.poly([c.P(x - 1.6, 0), c.P(x + 1.6, 0), c.P(x + lean, -h)], col, outline=False)
            c.line([c.P(x, -1), c.P(x + lean * 0.85, -h * 0.85)], shade(col, 1.3), 0.5)
    elif kind == 'mushroom':
        for _ in range(3):
            x = rnd.uniform(-8, 8); h = rnd.uniform(4, 7); r = rnd.uniform(3, 4.5)
            c.gpoly([c.P(x - 1.0, 0), c.P(x + 1.0, 0), c.P(x + 0.8, -h), c.P(x - 0.8, -h)], (240, 230, 210), (210, 196, 170), ow=0.5)
            c.sphere((c.gx + (x - r) * K, c.gy + (-h - r * 0.8) * K, c.gx + (x + r) * K, c.gy + (-h + r * 0.4) * K), (210, 60, 40), spec=0.3)
            for _ in range(3):
                px, py = x + rnd.uniform(-r * 0.5, r * 0.5), -h - rnd.uniform(0, r * 0.5)
                c.ellipse((c.gx + (px - 0.6) * K, c.gy + (py - 0.5) * K, c.gx + (px + 0.6) * K, c.gy + (py + 0.5) * K), (255, 250, 240), outline=False)
    elif kind == 'fern':
        for k in range(6):
            a = math.pi * (0.15 + k * 0.14)
            ex, ey = math.cos(a) * -13 * (1 if k % 2 else -1) * 0.8, -math.sin(a) * 12
            c.line([c.P(0, 0), c.P(ex, ey)], (60, 120, 40), 1.0)
            for t in range(1, 6):
                f = t / 6
                px, py = ex * f, ey * f
                c.ellipse((c.gx + (px - 2.2) * K, c.gy + (py - 0.9) * K, c.gx + (px + 2.2) * K, c.gy + (py + 0.9) * K), (78, 150, 52), ow=0.3)
    elif kind == 'shell':
        for _ in range(3):
            x, y = rnd.uniform(-8, 8), rnd.uniform(-2, 1)
            c.gpoly([c.P(x - 2.5, y), c.P(x + 2.5, y), c.P(x, y - 3.5)], (250, 230, 220), (230, 190, 180), ow=0.5)
    c.save(os.path.join(os.path.dirname(OUT), 'terrain', f'decal_{name}.png'))


if __name__ == '__main__':
    for i, (nm, kind) in enumerate([('flowers_1', 'flowers'), ('flowers_2', 'flowers'), ('flowers_3', 'flowers'),
                                    ('pebbles_1', 'pebbles'), ('pebbles_2', 'pebbles'), ('tuft_1', 'tuft'), ('tuft_2', 'tuft'),
                                    ('mushroom_1', 'mushroom'), ('fern_1', 'fern'), ('fern_2', 'fern'), ('shell_1', 'shell')]):
        decal(nm, kind, 300 + i)
    for k in range(1, 7):
        terrain_rock(k, 100 + k)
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
