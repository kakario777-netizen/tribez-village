"""기본 건물 스프라이트 생성 → app/src/main/assets/sprites/buildings/
python3 tools/sprites/gen_buildings.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from painter import Iso, shade, OUTLINE, K  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), '../../app/src/main/assets/sprites/buildings')
os.makedirs(OUT, exist_ok=True)

DIRT = (190, 156, 104)
MUD = (198, 150, 96)
THATCH = (226, 184, 92)
WOOD = (176, 120, 70)
DARKWOOD = (120, 78, 42)
STONE = (162, 156, 142)


def door(c, xm, y1, half, h, z=0, col=(74, 46, 24)):
    c.gpoly([c.p(xm - half, y1, z), c.p(xm + half, y1, z), c.p(xm + half, y1, z + h), c.p(xm - half, y1, z + h)],
            shade(col, 1.1), shade(col, 0.8))


def window_r(c, x1, ym, half, z0, z1, glow=(250, 214, 110)):
    c.gpoly([c.p(x1, ym - half, z0), c.p(x1, ym + half, z0), c.p(x1, ym + half, z1), c.p(x1, ym - half, z1)],
            glow, shade(glow, 0.8))
    c.line([c.p(x1, ym, z0), c.p(x1, ym, z1)], (90, 60, 30), 0.9)


def fence_post(c, x, y, h=9, col=(130, 86, 44)):
    a = c.p(x, y, 0); b = c.p(x, y, h)
    c.line([a, b], OUTLINE[:3], 3.0)
    c.line([a, b], col, 2.0)


def pot(c, x, y, r=0.12, col=(180, 100, 60)):
    c.cylinder(x, y, r, 0, 6, col)


def flowers(c, x, y, cols=((236, 80, 120), (255, 220, 80), (250, 250, 250))):
    rr = random.Random(int(x * 100 + y))
    for i in range(6):
        px, py = c.p(x + rr.uniform(-0.15, 0.15), y + rr.uniform(-0.15, 0.15), rr.uniform(4, 8))
        col = cols[i % len(cols)]
        c.ellipse((px - 1.6 * K, py - 1.6 * K, px + 1.6 * K, py + 1.6 * K), col, outline=False)


def leaves(c, x, y, z, r=7, col=(92, 160, 52)):
    px, py = c.p(x, y, z)
    c.ellipse((px - r * K, py - r * 0.8 * K, px + r * K, py + r * 0.8 * K), shade(col, 0.85), ow=1)
    c.ellipse((px - r * 0.7 * K, py - r * 0.8 * K, px + r * 0.4 * K, py + r * 0.2 * K), col, outline=False)


# =====================================================
# 오두막 (둥근 흙벽 + 원뿔 초가) 1~4레벨
# =====================================================
def hut(level):
    c = Iso(2, 2, 110)
    c.shadow(0.3, 0.3, 1.8, 1.8, 40)
    c.ground(0.12, 0.12, 1.88, 1.88, DIRT)
    r = 0.6 + level * 0.03
    wall = 19 + level * 2
    if level >= 2:
        # 뒤쪽 울타리 말뚝
        for i in range(6):
            a = math.pi * (1.05 + i * 0.15)
            fence_post(c, 1 + math.cos(a) * 0.86, 1 + math.sin(a) * 0.86, 8)
    c.cylinder(1, 1, r, 0, wall, MUD)
    # 흙벽 무늬
    if level >= 3:
        for i in range(5):
            a = math.pi * (0.15 + i * 0.17)
            px, py = c.p(1 + math.cos(a) * r * 0.98, 1 + math.sin(a) * r * 0.98, wall * 0.55)
            c.ellipse((px - 2 * K, py - 2 * K, px + 2 * K, py + 2 * K), (170, 70, 50), outline=False)
    # 문 (앞쪽)
    px, py = c.p(1 + r * 0.55, 1 + r * 0.75, 0)
    c.poly([(px - 6 * K, py), (px + 6 * K, py), (px + 6 * K, py - wall * 0.75 * K), (px, py - wall * 0.95 * K), (px - 6 * K, py - wall * 0.75 * K)], (70, 42, 22))
    c.cone(1, 1, r * 1.2, wall, 34 + level * 3, THATCH)
    if level >= 2:
        for i in range(6):
            a = math.pi * (0.05 + i * 0.16)
            fence_post(c, 1 + math.cos(a) * 0.86, 1 + math.sin(a) * 0.86, 8)
        # 가죽 널어 둔 것
        a1 = c.p(1.85, 0.4, 9); a2 = c.p(1.85, 1.0, 9)
        c.line([a1, a2], (140, 96, 50), 1.2)
        c.poly([c.p(1.85, 0.55, 9), c.p(1.85, 0.8, 9), c.p(1.85, 0.78, 2), c.p(1.85, 0.57, 3)], (196, 160, 110))
    if level >= 3:
        pot(c, 0.35, 1.7, 0.14, (176, 96, 56))
        # 장작
        for i in range(3):
            a = c.p(1.55 + i * 0.07, 1.75, 1.5); b = c.p(1.55 + i * 0.07, 1.45, 1.5)
            c.line([a, b], OUTLINE[:3], 3.4); c.line([a, b], (150, 100, 56), 2.4)
    if level >= 4:
        top = c.p(1, 1, wall + 34 + level * 3)
        c.line([top, (top[0] + 5 * K, top[1] - 10 * K)], OUTLINE[:3], 3.0)
        c.line([top, (top[0] + 5 * K, top[1] - 10 * K)], (220, 60, 40), 2.0)
        c.line([top, (top[0] - 3 * K, top[1] - 11 * K)], (60, 150, 200), 2.0)
        flowers(c, 0.35, 0.5)
    return c


# =====================================================
# 멋진 오두막 (판자벽 + 사각 초가 + 굴뚝) 1~4레벨
# =====================================================
def nice_hut(level):
    c = Iso(2, 2, 120)
    c.shadow(0.3, 0.3, 1.8, 1.8, 50)
    c.ground(0.1, 0.1, 1.9, 1.9, DIRT)
    i0, i1 = 0.32, 1.68
    # 돌 기단
    c.box(i0 - 0.06, i0 - 0.06, i1 + 0.06, i1 + 0.06, 0, 4, STONE, top=STONE, ltex=c.stones(STONE), rtex=c.stones(shade(STONE, 0.8)))
    wall = 24
    wcol = (188, 128, 72) if level < 3 else (196, 140, 80)
    c.box(i0, i0, i1, i1, 4, 4 + wall, wcol, ltex=c.planks(wcol), rtex=c.planks(shade(wcol, 0.75)))
    # 모서리 기둥
    for (x, y) in [(i0, i1), (i1, i1), (i1, i0)]:
        c.line([c.p(x, y, 4), c.p(x, y, 4 + wall)], OUTLINE[:3], 3.2)
        c.line([c.p(x, y, 4), c.p(x, y, 4 + wall)], DARKWOOD, 2.2)
    door(c, 1.0, i1, 0.17, 16, 4)
    window_r(c, i1, 1.0, 0.16, 4 + wall * 0.4, 4 + wall * 0.8)
    roof_col = (214, 164, 70) if level < 4 else (200, 120, 70)
    c.pyramid(i0, i0, i1, i1, 4 + wall, 34, roof_col)
    # 굴뚝
    c.box(0.5, 0.5, 0.72, 0.72, 4 + wall + 10, 4 + wall + 30, STONE, top=(80, 70, 60), ltex=c.stones(STONE))
    if level >= 2:
        pot(c, 1.85, 1.2, 0.1, (190, 90, 60)); flowers(c, 1.85, 1.2)
        pot(c, 1.85, 1.6, 0.1, (190, 90, 60)); flowers(c, 1.85, 1.6, ((250, 250, 250), (255, 200, 60)))
    if level >= 3:
        # 앞 차양
        z = 4 + wall * 0.7
        c.gpoly([c.p(0.62, i1, z), c.p(1.38, i1, z), c.p(1.38, i1 + 0.3, z - 6), c.p(0.62, i1 + 0.3, z - 6)], (220, 90, 60), (180, 60, 40))
    if level >= 4:
        # 꼭대기 장식
        top = c.p(1, 1, 4 + wall + 34)
        c.ellipse((top[0] - 3 * K, top[1] - 6 * K, top[0] + 3 * K, top[1]), (240, 200, 60))
        leaves(c, 0.25, 1.75, 8, 8)
    return c


# =====================================================
# 본관 (돌 기단 + 큰 목조 회관 + 맞배 초가 + 토템)
# =====================================================
def main_building(level):
    c = Iso(4, 4, 190)
    c.shadow(0.4, 0.4, 3.7, 3.7, 90)
    c.ground(0.08, 0.08, 3.92, 3.92, DIRT)
    # 계단식 돌 기단
    c.box(0.35, 0.35, 3.65, 3.65, 0, 10, STONE, top=shade(STONE, 1.05), ltex=c.stones(STONE), rtex=c.stones(shade(STONE, 0.78)))
    wall = 40
    c.box(0.7, 0.7, 3.3, 3.3, 10, 10 + wall, WOOD, ltex=c.planks(WOOD, spacing=6), rtex=c.planks(shade(WOOD, 0.75), spacing=6))
    for (x, y) in [(0.7, 3.3), (2.0, 3.3), (3.3, 3.3), (3.3, 2.0), (3.3, 0.7)]:
        c.line([c.p(x, y, 10), c.p(x, y, 10 + wall)], OUTLINE[:3], 4.6)
        c.line([c.p(x, y, 10), c.p(x, y, 10 + wall)], DARKWOOD, 3.4)
    door(c, 2.0, 3.3, 0.38, 30, 10)
    # 문 위 해골 장식 대신 둥근 방패
    px, py = c.p(2.0, 3.3, 10 + 34)
    c.ellipse((px - 6 * K, py - 6 * K, px + 6 * K, py + 6 * K), (210, 70, 50))
    c.ellipse((px - 3 * K, py - 3 * K, px + 3 * K, py + 3 * K), (250, 220, 120), outline=False)
    window_r(c, 3.3, 1.4, 0.22, 10 + 16, 10 + 32)
    window_r(c, 3.3, 2.6, 0.22, 10 + 16, 10 + 32)
    c.gable(0.7, 0.7, 3.3, 3.3, 10 + wall, 52, THATCH, WOOD)
    # 지붕 위 뿔 장식
    for x in (0.55, 3.45):
        a = c.p(x, 2.0, 10 + wall + 52)
        c.line([a, (a[0] + (-6 if x < 1 else 6) * K, a[1] - 12 * K)], OUTLINE[:3], 4.0)
        c.line([a, (a[0] + (-6 if x < 1 else 6) * K, a[1] - 12 * K)], (240, 230, 200), 2.8)
    # 토템 기둥
    cols = [(206, 74, 52), (60, 146, 168), (236, 186, 64), (126, 84, 166)]
    for k in range(4):
        z0 = 2 + k * 13
        c.box(0.12, 3.55, 0.42, 3.85, z0, z0 + 13, cols[k], top=shade(cols[k], 1.1))
        ex, ey = c.p(0.27, 3.85, z0 + 8)
        for dx in (-3, 3):
            c.ellipse((ex + (dx - 1.4) * K, ey - 1.4 * K, ex + (dx + 1.4) * K, ey + 1.4 * K), (255, 255, 255), ow=0.6)
    # 횃불 두 개
    for (x, y) in [(3.75, 3.2), (3.2, 3.75)]:
        a = c.p(x, y, 0); b = c.p(x, y, 26)
        c.line([a, b], OUTLINE[:3], 3.8); c.line([a, b], (110, 72, 36), 2.6)
        c.ellipse((b[0] - 4 * K, b[1] - 9 * K, b[0] + 4 * K, b[1] + 1 * K), (255, 160, 40))
        c.ellipse((b[0] - 2 * K, b[1] - 6 * K, b[0] + 2 * K, b[1]), (255, 236, 140), outline=False)
    return c


# =====================================================
# 나무꾼의 오두막 (통나무집 + 이끼 지붕 + 장작더미)
# =====================================================
def forester(level):
    c = Iso(2, 2, 110)
    c.shadow(0.3, 0.3, 1.8, 1.8, 40)
    c.ground(0.1, 0.1, 1.9, 1.9, DIRT)
    i0, i1 = 0.3, 1.5
    log = (148, 96, 52)
    wall = 22
    c.box(i0, i0, i1, i1, 0, wall, log, ltex=c.planks(log, horizontal=True, spacing=4.5), rtex=c.planks(shade(log, 0.75), horizontal=True, spacing=4.5))
    # 통나무 끝 동그라미
    for k in range(5):
        z = 2.5 + k * 4.5
        px, py = c.p(i1 + 0.02, i1 + 0.02, z)
        c.ellipse((px - 2.2 * K, py - 2.2 * K, px + 2.2 * K, py + 2.2 * K), (222, 186, 132), ow=0.6)
    door(c, 0.9, i1, 0.15, 15)
    window_r(c, i1, 0.9, 0.13, 9, 17)
    c.gable(i0, i0, i1, i1, wall, 26, (108, 142, 66), log, plank=True)
    # 이끼
    for k in range(5):
        px, py = c.p(i0 + 0.2 + k * 0.25, i1 + 0.1, wall + 4)
        c.ellipse((px - 3 * K, py - 2 * K, px + 3 * K, py + 2 * K), (90, 150, 60), outline=False)
    # 장작더미
    for row in range(3):
        for j in range(4 - row):
            x = 1.62; y = 0.35 + j * 0.2 + row * 0.1
            px, py = c.p(x, y, 3 + row * 6)
            c.ellipse((px - 3.6 * K, py - 3.6 * K, px + 3.6 * K, py + 3.6 * K), (150, 100, 56), ow=0.8)
            c.ellipse((px - 2.1 * K, py - 2.1 * K, px + 2.1 * K, py + 2.1 * K), (226, 190, 136), outline=False)
    # 그루터기와 도끼
    c.cylinder(1.7, 1.7, 0.14, 0, 6, (130, 86, 46))
    a = c.p(1.7, 1.7, 6); b = (a[0] + 6 * K, a[1] - 10 * K)
    c.line([a, b], OUTLINE[:3], 3.0); c.line([a, b], (150, 100, 56), 2.0)
    c.poly([(b[0] - 1 * K, b[1] - 1 * K), (b[0] + 5 * K, b[1] - 3 * K), (b[0] + 4 * K, b[1] + 3 * K)], (190, 190, 196))
    if level >= 3:
        leaves(c, 0.2, 1.8, 6, 7)
    return c


# =====================================================
# 고대 주점 (줄무늬 차양 + 계산대 + 술통 + 횃불)
# =====================================================
def ancient_bar(level):
    c = Iso(2, 2, 110)
    c.shadow(0.3, 0.3, 1.8, 1.8, 40)
    c.ground(0.1, 0.1, 1.9, 1.9, (176, 150, 110))
    i0, i1 = 0.3, 1.7
    # 뒷벽
    c.box(i0, i0, i1, i0 + 0.12, 0, 26, WOOD, ltex=c.planks(WOOD))
    c.box(i0, i0, i0 + 0.12, i1, 0, 26, WOOD, ltex=c.planks(WOOD))
    # 술병 선반
    for k in range(4):
        px, py = c.p(i0 + 0.3 + k * 0.28, i0 + 0.13, 16)
        c.ellipse((px - 1.6 * K, py - 5 * K, px + 1.6 * K, py), [(80, 160, 90), (190, 80, 60), (90, 120, 200), (230, 190, 70)][k], ow=0.5)
    # 기둥
    for (x, y) in [(i0, i1), (i1, i1), (i1, i0)]:
        c.line([c.p(x, y, 0), c.p(x, y, 30)], OUTLINE[:3], 3.4)
        c.line([c.p(x, y, 0), c.p(x, y, 30)], DARKWOOD, 2.4)
    # 계산대
    c.box(i0 + 0.15, i1 - 0.38, i1 - 0.15, i1 - 0.15, 0, 11, (166, 108, 58), top=(196, 140, 84), ltex=c.planks((166, 108, 58)))
    # 잔
    px, py = c.p(1.1, i1 - 0.27, 11)
    c.ellipse((px - 2 * K, py - 5 * K, px + 2 * K, py), (240, 220, 160), ow=0.6)
    c.pyramid(i0, i0, i1, i1, 30, 26, (222, 70, 58), stripes=(250, 240, 220))
    # 술통
    for (x, y) in [(1.85, 0.6), (1.85, 1.0)]:
        c.cylinder(x, y, 0.13, 0, 11, (150, 96, 50))
        b = c.iso_ellipse_box(x, y, 0.135, 5.5)
        c.line([(b[0], (b[1] + b[3]) / 2), (b[2], (b[1] + b[3]) / 2)], (70, 70, 70), 1.0)
    # 티키 횃불
    a = c.p(0.15, 1.85, 0); b = c.p(0.15, 1.85, 28)
    c.line([a, b], OUTLINE[:3], 3.6); c.line([a, b], (110, 72, 36), 2.4)
    c.ellipse((b[0] - 3.5 * K, b[1] - 8 * K, b[0] + 3.5 * K, b[1] + 1 * K), (255, 160, 40))
    if level >= 3:
        # 의자
        c.cylinder(0.75, 1.88, 0.08, 0, 6, (150, 100, 56))
        c.cylinder(1.25, 1.88, 0.08, 0, 6, (150, 100, 56))
    return c


# =====================================================
# 창고 (큰 헛간 + 상자·자루)
# =====================================================
def warehouse(level):
    c = Iso(3, 3, 150)
    c.shadow(0.3, 0.3, 2.8, 2.8, 60)
    c.ground(0.08, 0.08, 2.92, 2.92, DIRT)
    i0, i1 = 0.32, 2.5
    wcol = (156, 104, 58)
    wall = 38 + min(level, 4) * 2
    c.box(i0, i0, i1, i1, 0, wall, wcol, ltex=c.planks(wcol, spacing=6), rtex=c.planks(shade(wcol, 0.75), spacing=6))
    for (x, y) in [(i0, i1), (i1, i1), (i1, i0)]:
        c.line([c.p(x, y, 0), c.p(x, y, wall)], OUTLINE[:3], 4.0)
        c.line([c.p(x, y, 0), c.p(x, y, wall)], DARKWOOD, 2.8)
    # 큰 문 (X 자 버팀목)
    xm = (i0 + i1) / 2
    door(c, xm, i1, 0.42, 28, 0, (100, 64, 34))
    c.line([c.p(xm - 0.42, i1, 0), c.p(xm + 0.42, i1, 28)], (200, 170, 120), 1.6)
    c.line([c.p(xm + 0.42, i1, 0), c.p(xm - 0.42, i1, 28)], (200, 170, 120), 1.6)
    window_r(c, i1, (i0 + i1) / 2, 0.2, wall * 0.55, wall * 0.85, (60, 40, 24))
    c.gable(i0, i0, i1, i1, wall, 40, (126, 80, 42), wcol, plank=True)
    # 상자
    c.box(2.55, 1.9, 2.9, 2.25, 0, 11, (200, 154, 92), top=(222, 180, 116), ltex=c.planks((200, 154, 92), spacing=3))
    c.box(2.6, 1.45, 2.9, 1.8, 0, 9, (186, 140, 84), top=(214, 170, 110))
    c.box(2.58, 1.95, 2.86, 2.22, 11, 19, (210, 166, 100), top=(230, 190, 126))
    # 자루
    for (x, y) in [(0.25, 2.75), (0.55, 2.82)]:
        px, py = c.p(x, y, 0)
        c.ellipse((px - 6 * K, py - 13 * K, px + 6 * K, py + 1 * K), (222, 202, 150), ow=1.0)
        c.line([(px - 2 * K, py - 12 * K), (px + 2 * K, py - 12 * K)], (150, 120, 70), 1.2)
    if level >= 3:
        # 통과 짚더미가 늘어남
        c.cylinder(2.7, 1.1, 0.14, 0, 12, (150, 96, 50))
        c.cylinder(2.7, 0.75, 0.14, 0, 12, (150, 96, 50))
    if level >= 5:
        px, py = c.p(0.3, 0.2, 0)
        c.ellipse((px - 10 * K, py - 14 * K, px + 10 * K, py + 2 * K), (226, 196, 100))
    return c


# =====================================================
# 가마솥 (돌 화덕 + 솥)
# =====================================================
def cauldron(level):
    c = Iso(1, 1, 60)
    c.soft_ellipse(c.iso_ellipse_box(0.55, 0.55, 0.42, 0), (20, 30, 10), 90, 2)
    for k in range(5):
        a = math.pi * 2 * k / 5 + 0.3
        c.cylinder(0.5 + math.cos(a) * 0.3, 0.5 + math.sin(a) * 0.3, 0.09, 0, 5, (140, 136, 128))
    # 불
    px, py = c.p(0.5, 0.5, 2)
    c.ellipse((px - 7 * K, py - 12 * K, px + 7 * K, py + 2 * K), (255, 130, 30))
    c.ellipse((px - 4 * K, py - 8 * K, px + 4 * K, py + 1 * K), (255, 226, 110), outline=False)
    # 솥
    c.cylinder(0.5, 0.5, 0.3, 7, 20, (56, 52, 50))
    b = c.iso_ellipse_box(0.5, 0.5, 0.26, 20)
    c.ellipse(b, (110, 160, 70))
    c.ellipse((b[0] + 4 * K, b[1] + 1 * K, b[0] + 9 * K, b[1] + 3 * K), (170, 210, 120), outline=False)
    # 국자
    a = c.p(0.6, 0.45, 20)
    c.line([a, (a[0] + 7 * K, a[1] - 12 * K)], OUTLINE[:3], 2.6)
    c.line([a, (a[0] + 7 * K, a[1] - 12 * K)], (150, 100, 56), 1.6)
    return c


# =====================================================
# 식당 (노란 천막 + 식탁)
# =====================================================
def cafeteria(level):
    c = Iso(2, 2, 110)
    c.shadow(0.3, 0.3, 1.8, 1.8, 30)
    c.ground(0.1, 0.1, 1.9, 1.9, (200, 170, 120))
    i0, i1 = 0.25, 1.75
    for (x, y) in [(i0, i0), (i0, i1), (i1, i0)]:
        c.line([c.p(x, y, 0), c.p(x, y, 28)], OUTLINE[:3], 3.4)
        c.line([c.p(x, y, 0), c.p(x, y, 28)], DARKWOOD, 2.4)
    c.box(0.65, 0.75, 1.35, 1.25, 0, 9, (176, 120, 66), top=(204, 150, 90))
    for (x, y) in [(0.55, 1.4), (1.0, 1.42), (1.45, 1.4), (1.45, 0.6)]:
        c.cylinder(x, y, 0.08, 0, 6, (150, 100, 56))
    for (x, y, col) in [(0.85, 0.95, (250, 250, 240)), (1.15, 1.05, (240, 120, 60))]:
        px, py = c.p(x, y, 9)
        c.ellipse((px - 3.5 * K, py - 2 * K, px + 3.5 * K, py + 2 * K), col, ow=0.6)
    c.line([c.p(i1, i1, 0), c.p(i1, i1, 28)], OUTLINE[:3], 3.4)
    c.line([c.p(i1, i1, 0), c.p(i1, i1, 28)], DARKWOOD, 2.4)
    c.pyramid(i0, i0, i1, i1, 28, 24, (244, 196, 56), stripes=(252, 240, 196))
    return c


# =====================================================
# 건설 중 (비계 + 반쯤 올라간 벽 + 목재)
# =====================================================
def construction(w, h):
    top = 70 + 20 * max(w, h)
    c = Iso(w, h, top)
    c.ground(0.08, 0.08, w - 0.08, h - 0.08, DIRT)
    i0x, i1x = 0.3, w - 0.3
    i0y, i1y = 0.3, h - 0.3
    c.box(i0x, i0y, i1x, i1y, 0, 12 + 4 * w, (210, 182, 132), top=(226, 200, 150), ltex=c.planks((210, 182, 132)))
    pole = 40 + 10 * w
    for (x, y) in [(i0x, i1y), (i1x, i1y), (i1x, i0y), ((i0x + i1x) / 2, i1y)]:
        c.line([c.p(x, y, 0), c.p(x, y, pole)], OUTLINE[:3], 3.4)
        c.line([c.p(x, y, 0), c.p(x, y, pole)], (150, 104, 56), 2.4)
    for z in (pole * 0.45, pole * 0.85):
        c.line([c.p(i0x, i1y, z), c.p(i1x, i1y, z), c.p(i1x, i0y, z)], OUTLINE[:3], 3.2)
        c.line([c.p(i0x, i1y, z), c.p(i1x, i1y, z), c.p(i1x, i0y, z)], (170, 120, 66), 2.2)
    c.line([c.p(i0x, i1y, 0), c.p(i1x, i1y, pole * 0.85)], (150, 104, 56), 1.8)
    # 목재 더미
    for k in range(3):
        a = c.p(0.12, h - 0.15 - k * 0.12, 2 + k * 3); b = c.p(0.75, h - 0.15 - k * 0.12, 2 + k * 3)
        c.line([a, b], OUTLINE[:3], 4.0); c.line([a, b], (210, 170, 110), 3.0)
    return c


if __name__ == '__main__':
    random.seed(3)
    jobs = []
    for lv in range(1, 5):
        jobs.append((f'hut_{lv}', hut(lv)))
        jobs.append((f'nice_hut_{lv}', nice_hut(lv)))
        jobs.append((f'forester_{lv}', forester(lv)))
        jobs.append((f'ancient_bar_{lv}', ancient_bar(lv)))
    for lv in range(1, 6):
        jobs.append((f'main_{lv}', main_building(lv)))
    for lv in range(1, 8):
        jobs.append((f'warehouse_{lv}', warehouse(lv)))
    jobs.append(('cauldron', cauldron(1)))
    jobs.append(('cafeteria', cafeteria(1)))
    for bid, (w, h) in {'hut': (2, 2), 'nice_hut': (2, 2), 'forester': (2, 2), 'ancient_bar': (2, 2),
                        'warehouse': (3, 3), 'main': (4, 4), 'cafeteria': (2, 2)}.items():
        jobs.append((f'{bid}_build', construction(w, h)))
    for name, cv in jobs:
        cv.save(os.path.join(OUT, name + '.png'))
        print('saved', name)


# =====================================================
# 텃밭: 빈 밭 + 작물별 3단계 (buildings/patch_empty, patch_<작물>_<1~3>)
# =====================================================
def patch(crop=None, stage=0):
    c = Iso(2, 2, 70)
    c.shadow(0.2, 0.2, 1.9, 1.9, 6)
    c.ground(0.06, 0.06, 1.94, 1.94, (150, 104, 60), edge=False)
    soil = (134, 90, 50)
    # 밭고랑 (두둑과 고랑)
    for k in range(6):
        y0 = 0.18 + k * 0.28
        c.gpoly([c.p(0.15, y0), c.p(1.85, y0), c.p(1.85, y0 + 0.16), c.p(0.15, y0 + 0.16)], shade(soil, 1.15), shade(soil, 0.95), outline=False)
        c.line([c.p(0.15, y0 + 0.17), c.p(1.85, y0 + 0.17)], shade(soil, 0.6), 1.0, 200)
    # 나무 울타리 (앞쪽 두 변)
    for (a, b) in [((0.04, 1.96), (1.96, 1.96)), ((1.96, 0.04), (1.96, 1.96))]:
        for t in range(0, 7):
            f = t / 6
            x = a[0] + (b[0] - a[0]) * f; y = a[1] + (b[1] - a[1]) * f
            c.line([c.p(x, y, 0), c.p(x, y, 8)], OUTLINE[:3], 2.6)
            c.line([c.p(x, y, 0), c.p(x, y, 8)], (156, 108, 62), 1.8)
        for z in (3.5, 7):
            c.line([c.p(a[0], a[1], z), c.p(b[0], b[1], z)], OUTLINE[:3], 2.2)
            c.line([c.p(a[0], a[1], z), c.p(b[0], b[1], z)], (176, 126, 74), 1.4)
    if crop:
        for k in range(6):
            for j in range(5):
                x = 0.3 + j * 0.35; y = 0.26 + k * 0.28
                px, py = c.p(x, y, 1)
                s_ = [0, 0.45, 0.75, 1.0][stage]
                if crop in ('corn', 'wheat'):
                    h = (10 if crop == 'corn' else 8) * s_ + 2
                    col = (96, 170, 56) if stage < 3 else ((214, 196, 90) if crop == 'wheat' else (110, 176, 60))
                    for dx in (-1.6, 0, 1.6):
                        c.line([(px + dx * K, py), (px + (dx * 1.4) * K, py - h * K)], OUTLINE[:3], 1.6)
                        c.line([(px + dx * K, py), (px + (dx * 1.4) * K, py - h * K)], col, 1.0)
                    if stage == 3 and crop == 'corn':
                        c.ellipse((px + 0.6 * K, py - h * 0.75 * K, px + 3.0 * K, py - h * 0.35 * K), (246, 206, 70), ow=0.5)
                    if stage == 3 and crop == 'wheat':
                        c.ellipse((px - 1.2 * K, py - (h + 2.5) * K, px + 1.2 * K, py - (h - 1) * K), (232, 200, 100), ow=0.4)
                else:
                    r = 2.2 + 3.0 * s_
                    c.ellipse((px - r * K, py - r * 0.7 * K, px + r * K, py + r * 0.25 * K), (74, 150, 48), ow=0.6)
                    if stage >= 2:
                        fr = 1.2 + 1.8 * (stage - 1)
                        col = (70, 140, 60) if crop == 'watermelon' else (238, 136, 32)
                        c.sphere((px - fr * K, py - fr * 1.3 * K, px + fr * K, py + fr * 0.5 * K), col, spec=0.25)
                        if crop == 'watermelon':
                            c.line([(px - fr * 0.6 * K, py - fr * 0.4 * K), (px + fr * 0.6 * K, py - fr * 0.4 * K)], (40, 90, 40), 0.7, 220)
    return c


def cloud(seed):
    """부드러운 뭉게구름 (흰 뭉치 + 아래 옅은 그늘, 가장자리 흐릿) — 알파 마스크로 만들어 테두리 얼룩 없음"""
    from painter import Free
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    import random as _r
    rr = _r.Random(seed)
    cv = Free(240, 120, 10)
    W, H = cv.img.size
    puffs = [(rr.uniform(-75, 75), rr.uniform(-55, -30), rr.uniform(22, 36)) for _ in range(16)]
    m_all = Image.new('L', (W, H), 0); m_top = Image.new('L', (W, H), 0)
    da, dt = ImageDraw.Draw(m_all), ImageDraw.Draw(m_top)
    for (x, y, r) in puffs:
        da.ellipse((cv.gx + (x - r) * K, cv.gy + (y - r * 0.6) * K, cv.gx + (x + r) * K, cv.gy + (y + r * 0.7) * K), fill=255)
        dt.ellipse((cv.gx + (x - r * 0.85) * K, cv.gy + (y - r * 0.85) * K, cv.gx + (x + r * 0.8) * K, cv.gy + (y + r * 0.3) * K), fill=255)
    a = np.asarray(m_all.filter(ImageFilter.GaussianBlur(5 * K))).astype(np.float32) / 255
    t = np.asarray(m_top.filter(ImageFilter.GaussianBlur(4 * K))).astype(np.float32) / 255
    shadow = np.array([200, 214, 230], np.float32); white = np.array([255, 255, 255], np.float32)
    rgbv = shadow[None, None, :] * (1 - t[..., None]) + white[None, None, :] * t[..., None]
    alpha = np.clip(np.maximum(a * 0.95, t), 0, 1) * 235
    cv.img = Image.fromarray(np.dstack([rgbv, alpha]).astype(np.uint8), 'RGBA')
    return cv


if __name__ == '__main__':
    patch().save(os.path.join(OUT, 'patch_empty.png'))
    for crop in ('watermelon', 'pumpkin', 'corn', 'wheat'):
        for st in (1, 2, 3):
            patch(crop, st).save(os.path.join(OUT, f'patch_{crop}_{st}.png'))
    for k in range(1, 4):
        cloud(k * 11).save(os.path.join(OUT, '..', f'cloud_{k}.png'), finish=False)
    print('patch & clouds done')
