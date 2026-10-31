"""원시 부족 마을용 조각들 (초가 원형 오두막, 가죽 천막, 장대 창고, 통나무, 토템…)
gen_objects3d.py 의 extras 로 넘기는 dict 목록을 만든다. 1 단위 = 바닥 1칸.
재질 번호(render.html): 1 판자/말뚝, 2 초가, 3 돌, 6 단색, 13 가죽, 14 나무껍질, 15 회반죽
"""
import math, random

PI = math.pi
THATCH = [0.88, 0.71, 0.40]
THATCH_D = [0.70, 0.52, 0.27]
STAKE = [0.66, 0.46, 0.27]
WOOD = [0.52, 0.33, 0.18]
BARK = [0.44, 0.29, 0.17]
HIDE = [0.88, 0.74, 0.54]
HIDE_D = [0.68, 0.50, 0.32]
CLAY = [0.84, 0.60, 0.40]
STONE = [0.64, 0.60, 0.54]
DARK = [0.22, 0.14, 0.08]
RED = [0.78, 0.24, 0.16]
TEAL = [0.22, 0.62, 0.62]
YELLOW = [0.97, 0.78, 0.26]
WHITE = [0.95, 0.92, 0.84]


def _j(col, rnd, a=0.06):
    k = 1 + rnd.uniform(-a, a)
    return [min(1, c * k) for c in col]


def cyl(x, y, z, r1, r2, h, col, mat=1, seg=10, rot=None, **kw):
    d = dict(type='cyl', r1=r1, r2=r2, h=h, pos=[x, y, z], color=list(col), mat=mat, seg=seg)
    if rot: d['rot'] = list(rot)
    d.update(kw)
    return d


def box(x, y, z, sx, sy, sz, col, mat=1, yaw=0.0, **kw):
    d = dict(type='box', size=[sx, sy, sz], pos=[x, y, z], color=list(col), mat=mat)
    if yaw: d['rot'] = [0, yaw, 0]
    d.update(kw)
    return d


def ball(x, y, z, r, col, mat=6, sc=None, detail=2, flat=False):
    d = dict(type='sphere', r=r, pos=[x, y, z], color=list(col), mat=mat, detail=detail, flat=flat)
    if sc: d['sc'] = list(sc)
    return d


def ring(x, y, z, r, tube, col, mat=6):
    return dict(type='torus', r=r, tube=tube, pos=[x, y, z], color=list(col), mat=mat, rot=[PI / 2, 0, 0], seg=18)


def log(x, y, z, length, r, yaw=0.0, col=BARK, tilt=0.0):
    """누운 통나무 (yaw: 0 이면 x 축 방향)"""
    return cyl(x, y, z, r, r, length, col, mat=14, seg=8, rot=[tilt, yaw, PI / 2])


def pole(x0, y0, z0, x1, y1, z1, r=0.035, col=WOOD, mat=14):
    """두 점을 잇는 장대"""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    yaw = math.atan2(dx, dz)                      # 수평 방향
    tilt = math.acos(max(-1, min(1, dy / L)))     # 위에서 기운 정도
    return cyl((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, r, r * 1.1, L, col, mat=mat, seg=6, rot=[tilt, yaw, 0])


# ---------------------------------------------------------------- 지붕
def cone_roof(x, z, y0, r, h, seed=1, col=THATCH, tip=True, fringe=True):
    rnd = random.Random(seed)
    ex = [cyl(x, y0 + h / 2, z, 0.04, r, h, col, mat=2, seg=16)]
    # 처마 끝 짚 다발 (들쭉날쭉한 가장자리)
    if fringe:
        n = int(r * 48)
        for i in range(n):
            a = 2 * PI * i / n + rnd.uniform(-0.03, 0.03)
            L = rnd.uniform(0.07, 0.12)
            ex.append(cyl(x + math.cos(a) * r * 0.98, y0 - L * 0.25, z + math.sin(a) * r * 0.98, 0.0, 0.05, L,
                          _j(THATCH_D, rnd), mat=2, seg=4, rot=[0, -a, 0]))
        ex.append(cyl(x, y0 + 0.02, z, r * 0.96, r * 1.0, 0.06, THATCH_D, mat=2, seg=16))
    # 꼭대기 묶음
    if tip:
        ex.append(cyl(x, y0 + h + 0.02, z, 0.02, 0.09, 0.14, THATCH_D, mat=2, seg=8))
        ex.append(cyl(x, y0 + h - 0.06, z, 0.10, 0.11, 0.05, WOOD, mat=14, seg=8))
        for k in range(3):
            a = k * 2.1 + 0.4
            ex.append(pole(x, y0 + h - 0.15, z, x + math.cos(a) * 0.16, y0 + h + 0.28, z + math.sin(a) * 0.16, r=0.022))
    return ex


def gable_roof(x, z, y0, w, length, h, yaw=0.0, col=THATCH, crossed=True, seed=3):
    """삼각 지붕 (길이 방향 = yaw 0 이면 z 축). crossed: 박공 끝에 X 자 장대"""
    rnd = random.Random(seed)
    ex = [dict(type='cyl', r1=1, r2=1, h=1, seg=3, pos=[x, y0 + h / 3, z], color=list(col), mat=2,
               rot=[-PI / 2, yaw, 0], sc=[w / 1.732, length, h / 1.5])]
    ca, sa = math.cos(yaw), math.sin(yaw)
    # 처마 짚 다발
    n = int(length * 14)
    for side in (-1, 1):
        for i in range(n):
            t = (i + 0.5) / n - 0.5
            lx, lz = side * w / 2 * 0.98, t * length
            px, pz = x + lx * ca + lz * sa, z - lx * sa + lz * ca
            L = rnd.uniform(0.09, 0.15)
            ex.append(cyl(px, y0 - L * 0.25, pz, 0.0, 0.055, L, _j(THATCH_D, rnd), mat=2, seg=4))
    if crossed:
        for e in (-1, 1):
            lz = e * length / 2 * 0.97
            for s in (-1, 1):
                ax, az = s * 0.05, lz
                bx, bz = -s * 0.32, lz
                p0 = (x + ax * ca + az * sa, z - ax * sa + az * ca)
                p1 = (x + bx * ca + bz * sa, z - bx * sa + bz * ca)
                ex.append(pole(p0[0], y0 + h - 0.12, p0[1], p1[0], y0 + h + 0.32, p1[1], r=0.03))
    return ex


# ---------------------------------------------------------------- 오두막
def door(x, z, r, y0, a, h=0.36, w=0.24):
    cx, cz = x + math.cos(a) * r, z + math.sin(a) * r
    yaw = -a
    ex = [box(cx, y0 + h / 2, cz, 0.05, h, w, DARK, mat=6, yaw=yaw)]
    # 문틀 (기둥 둘 + 위)
    tx, tz = -math.sin(a), math.cos(a)
    for s in (-1, 1):
        ex.append(cyl(cx + tx * s * (w / 2 + 0.02) + math.cos(a) * 0.02, y0 + h / 2 + 0.02, cz + tz * s * (w / 2 + 0.02) + math.sin(a) * 0.02,
                      0.028, 0.032, h + 0.06, WOOD, mat=14, seg=6))
    ex.append(log(cx + math.cos(a) * 0.03, y0 + h + 0.04, cz + math.sin(a) * 0.03, w + 0.14, 0.03, yaw=-a + PI / 2))
    return ex


def round_hut(x, z, r, wall_h, roof_r, roof_h, wall='stake', seed=1, door_a=PI / 4 + 0.35, base=False, roof_col=THATCH):
    rnd = random.Random(seed)
    ex = []
    y0 = 0.0
    if base:
        ex.append(cyl(x, 0.06, z, r + 0.08, r + 0.12, 0.12, STONE, mat=3, seg=14))
        y0 = 0.12
    if wall == 'stake':
        ex.append(cyl(x, y0 + wall_h / 2, z, r, r, wall_h, STAKE, mat=1, seg=18))
        # 말뚝 끝을 묶은 띠
        ex.append(cyl(x, y0 + wall_h * 0.72, z, r + 0.012, r + 0.012, 0.035, WOOD, mat=14, seg=18))
    elif wall == 'clay':
        ex.append(cyl(x, y0 + wall_h / 2, z, r, r * 1.04, wall_h, CLAY, mat=15, seg=18))
        ex.append(cyl(x, y0 + wall_h * 0.62, z, r * 1.025, r * 1.025, 0.05, RED, mat=6, seg=18))
        ex.append(cyl(x, y0 + wall_h * 0.48, z, r * 1.03, r * 1.03, 0.025, WHITE, mat=6, seg=18))
    else:  # hide
        ex.append(cyl(x, y0 + wall_h / 2, z, r, r * 1.05, wall_h, HIDE, mat=13, seg=14))
    ex += door(x, z, r if wall != 'clay' else r * 1.02, y0, door_a)
    ex += cone_roof(x, z, y0 + wall_h, roof_r, roof_h, seed=seed)
    return ex


def tepee(x, z, r, h, seed=1, col=HIDE, band=RED):
    rnd = random.Random(seed)
    ex = [cyl(x, h / 2, z, 0.03, r, h, col, mat=13, seg=9)]
    # 위로 삐져나온 장대
    for k in range(6):
        a = k * PI / 3 + 0.3
        ex.append(pole(x + math.cos(a) * r * 0.92, 0.02, z + math.sin(a) * r * 0.92, x - math.cos(a) * 0.12, h + 0.3, z - math.sin(a) * 0.12, r=0.022))
    # 그림 띠
    for t, c in ((0.30, band), (0.36, WHITE)):
        rr = r * (1 - t) + 0.008
        ex.append(cyl(x, h * t, z, rr - 0.012, rr + 0.004, 0.04, c, mat=6, seg=9))
    a = PI / 4 + 0.2
    ex.append(box(x + math.cos(a) * r * 0.62, 0.2, z + math.sin(a) * r * 0.62, 0.03, 0.38, 0.22, DARK, mat=6, yaw=-a, rot=[0.0, -a, 0.42]))
    return ex


def stilt_house(x, z, w, d, post_h, wall_h, yaw=0.0, seed=5, roof_col=THATCH):
    """장대 위 창고 (원시 마을 곳간)"""
    ex = []
    ca, sa = math.cos(yaw), math.sin(yaw)
    def P(lx, lz):
        return x + lx * ca + lz * sa, z - lx * sa + lz * ca
    for lx in (-w / 2 + 0.06, w / 2 - 0.06):
        for lz in (-d / 2 + 0.06, 0, d / 2 - 0.06):
            px, pz = P(lx, lz)
            ex.append(cyl(px, post_h / 2, pz, 0.05, 0.06, post_h, BARK, mat=14, seg=7))
    px, pz = P(0, 0)
    ex.append(box(px, post_h + 0.04, pz, w + 0.12, 0.08, d + 0.12, WOOD, mat=1, yaw=yaw))
    ex.append(box(px, post_h + 0.08 + wall_h / 2, pz, w, wall_h, d, STAKE, mat=1, yaw=yaw))
    # 문
    fx, fz = P(w / 2 + 0.005, d * 0.15)
    ex.append(box(fx, post_h + 0.08 + wall_h * 0.42, fz, 0.03, wall_h * 0.7, 0.26, DARK, mat=6, yaw=yaw))
    # 사다리
    lx0, lz0 = P(w / 2 + 0.38, d * 0.15)
    for s in (-1, 1):
        a0 = P(w / 2 + 0.42, d * 0.15 + s * 0.1); a1 = P(w / 2 + 0.06, d * 0.15 + s * 0.1)
        ex.append(pole(a0[0], 0.0, a0[1], a1[0], post_h + 0.1, a1[1], r=0.022))
    for k in range(1, 4):
        t = k / 4
        cx = w / 2 + 0.42 - 0.36 * t
        q = P(cx, d * 0.15)
        ex.append(cyl(q[0], post_h * t + 0.05, q[1], 0.015, 0.015, 0.22, WOOD, mat=14, seg=5, rot=[PI / 2, yaw, 0]))
    ex += gable_roof(px, pz, post_h + 0.08 + wall_h, w + 0.42, d + 0.36, 0.75 * (w + 0.4) * 0.8, yaw=yaw, col=roof_col, seed=seed)
    return ex


def longhouse(x, z, w, d, wall_h, roof_h, yaw=0.0, seed=7, base=True, roof_col=THATCH):
    ex = []
    y0 = 0.0
    ca, sa = math.cos(yaw), math.sin(yaw)
    if base:
        ex.append(box(x, 0.07, z, w + 0.2, 0.14, d + 0.2, STONE, mat=3, yaw=yaw))
        y0 = 0.14
    ex.append(box(x, y0 + wall_h / 2, z, w, wall_h, d, STAKE, mat=1, yaw=yaw))
    # 모서리 기둥
    for lx in (-w / 2, w / 2):
        for lz in (-d / 2, d / 2):
            ex.append(cyl(x + lx * ca + lz * sa, y0 + wall_h / 2 + 0.03, z - lx * sa + lz * ca, 0.06, 0.07, wall_h + 0.06, BARK, mat=14, seg=7))
    # 정면(앞쪽 = +x 쪽 긴 벽) 문 + 그림 띠
    fx, fz = x + (w / 2 + 0.01) * ca, z - (w / 2 + 0.01) * sa
    ex.append(box(fx, y0 + 0.24, fz, 0.04, 0.48, 0.36, DARK, mat=6, yaw=yaw))
    for s in (-1, 1):
        ex.append(cyl(fx + s * 0.22 * sa, y0 + 0.27, fz + s * 0.22 * ca, 0.035, 0.04, 0.56, WOOD, mat=14, seg=6))
    ex.append(box(x + (w / 2 + 0.012) * ca, y0 + wall_h * 0.82, z - (w / 2 + 0.012) * sa, 0.02, 0.06, d * 0.96, RED, mat=6, yaw=yaw))
    ex += gable_roof(x, z, y0 + wall_h, w + 0.5, d + 0.4, roof_h, yaw=yaw, col=roof_col, seed=seed)
    return ex


# ---------------------------------------------------------------- 소품
def totem(x, z, h=1.0, seed=1, wings=True):
    rnd = random.Random(seed)
    ex = []
    cols = [WOOD, RED, TEAL, YELLOW, WOOD]
    n = 4
    seg_h = h / n
    for i in range(n):
        y = seg_h * (i + 0.5)
        c = cols[(i + seed) % len(cols)]
        ex.append(cyl(x, y, z, 0.11, 0.12, seg_h * 0.96, c, mat=1 if c == WOOD else 6, seg=8))
        # 얼굴: 눈 두 개 + 코
        a = PI / 4 + 0.15
        fx, fz = x + math.cos(a) * 0.115, z + math.sin(a) * 0.115
        tx, tz = -math.sin(a), math.cos(a)
        for s in (-1, 1):
            ex.append(ball(fx + tx * s * 0.045, y + seg_h * 0.12, fz + tz * s * 0.045, 0.022, WHITE))
            ex.append(ball(fx + tx * s * 0.045 + math.cos(a) * 0.012, y + seg_h * 0.12, fz + tz * s * 0.045 + math.sin(a) * 0.012, 0.011, DARK))
        ex.append(box(fx, y - seg_h * 0.12, fz, 0.03, 0.03, 0.09, DARK, mat=6, yaw=-a))
    if wings:
        ex.append(box(x, h * 0.84, z, 0.05, 0.1, 0.7, RED, mat=6, rot=[0, -PI / 4, 0]))
        ex.append(box(x, h * 0.9, z, 0.05, 0.07, 0.5, TEAL, mat=6, rot=[0, -PI / 4, 0]))
        ex.append(cyl(x, h + 0.04, z, 0.0, 0.08, 0.12, YELLOW, mat=6, seg=6))
    return ex


def stakes(x, z, r, a0, a1, n, h=0.32, seed=1):
    """원을 따라 뾰족한 울타리"""
    rnd = random.Random(seed)
    ex = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / max(1, n - 1)
        hh = h * rnd.uniform(0.85, 1.1)
        px, pz = x + math.cos(a) * r, z + math.sin(a) * r
        ex.append(cyl(px, hh / 2, pz, 0.032, 0.036, hh, _j(STAKE, rnd), mat=14, seg=6))
        ex.append(cyl(px, hh + 0.04, pz, 0.0, 0.032, 0.08, _j(STAKE, rnd), mat=14, seg=6))
    # 가로대
    for t in (0.35, 0.7):
        for i in range(n - 1):
            a = a0 + (a1 - a0) * (i + 0.5) / max(1, n - 1)
            L = 2 * r * math.sin(abs(a1 - a0) / max(1, n - 1) / 2) + 0.04
            ex.append(log(x + math.cos(a) * (r + 0.03), h * t, z + math.sin(a) * (r + 0.03), L, 0.014, yaw=-a + PI / 2 - PI / 2 + PI / 2, col=WOOD))
    return ex


def log_pile(x, z, yaw=0.0, rows=3, length=0.7, r=0.07, seed=1):
    rnd = random.Random(seed)
    ex = []
    ca, sa = math.cos(yaw), math.sin(yaw)
    for row in range(rows):
        n = rows - row + 1
        for i in range(n):
            off = (i - (n - 1) / 2) * r * 2.05
            lx, lz = 0, off
            ex.append(log(x + lx * ca + lz * sa + rnd.uniform(-0.03, 0.03), r + row * r * 1.75, z - lx * sa + lz * ca,
                          length * rnd.uniform(0.9, 1.05), r * rnd.uniform(0.9, 1.05), yaw=yaw))
    return ex


def campfire(x, z, r=0.16, fire=True):
    ex = []
    for i in range(8):
        a = i * PI / 4
        ex.append(ball(x + math.cos(a) * r, 0.035, z + math.sin(a) * r, 0.05, STONE, mat=3, detail=0, flat=True))
    ex.append(log(x, 0.05, z, r * 1.6, 0.03, yaw=0.5, tilt=0.25))
    ex.append(log(x, 0.05, z, r * 1.6, 0.03, yaw=2.1, tilt=-0.25))
    if fire:
        ex.append(cyl(x, 0.14, z, 0.0, 0.09, 0.22, [1.0, 0.55, 0.12], mat=6, seg=6))
        ex.append(cyl(x + 0.02, 0.13, z, 0.0, 0.05, 0.16, [1.0, 0.86, 0.3], mat=6, seg=6))
    return ex


def barrel(x, z, r=0.13, h=0.3, y=0.0, col=STAKE):
    return [cyl(x, y + h / 2, z, r * 0.92, r * 0.92, h, col, mat=1, seg=12),
            cyl(x, y + h / 2, z, r, r, h * 0.55, col, mat=1, seg=12),
            cyl(x, y + h * 0.2, z, r * 0.99, r * 0.99, 0.03, DARK, mat=6, seg=12),
            cyl(x, y + h * 0.8, z, r * 0.99, r * 0.99, 0.03, DARK, mat=6, seg=12)]


def pot(x, z, r=0.1, col=CLAY, y=0.0):
    return [ball(x, y + r * 0.85, z, r, col, mat=15, sc=[1, 0.85, 1]),
            cyl(x, y + r * 1.6, z, r * 0.55, r * 0.5, r * 0.25, col, mat=15, seg=10),
            cyl(x, y + r * 0.95, z, r * 1.01, r * 1.01, 0.025, RED, mat=6, seg=12)]


def sack(x, z, r=0.11, col=HIDE, y=0.0):
    return [ball(x, y + r * 0.8, z, r, col, mat=13, sc=[1, 0.9, 1]), cyl(x, y + r * 1.7, z, 0.03, 0.045, 0.08, col, mat=13, seg=6)]


def basket(x, z, r=0.12, fill=None):
    ex = [cyl(x, r * 0.5, z, r, r * 0.75, r, [0.80, 0.62, 0.34], mat=2, seg=12)]
    if fill:
        for k in range(5):
            a = k * 1.3
            ex.append(ball(x + math.cos(a) * r * 0.45, r * 1.0, z + math.sin(a) * r * 0.45, r * 0.32, fill, mat=6))
    return ex


def drum(x, z, r=0.14, h=0.24):
    return [cyl(x, h / 2, z, r, r * 0.8, h, WOOD, mat=1, seg=12),
            cyl(x, h + 0.01, z, r * 1.02, r * 1.02, 0.02, HIDE, mat=13, seg=12),
            cyl(x, h * 0.5, z, r * 0.92, r * 0.92, 0.03, RED, mat=6, seg=12)]


def drying_rack(x, z, yaw=0.0, w=0.5, h=0.45):
    ca, sa = math.cos(yaw), math.sin(yaw)
    ex = []
    for s in (-1, 1):
        px, pz = x + s * w / 2 * sa, z + s * w / 2 * ca
        ex.append(pole(px, 0, pz, px, h, pz, r=0.022))
    ex.append(log(x, h, z, w + 0.08, 0.018, yaw=yaw + PI / 2, col=WOOD))
    ex.append(box(x + 0.01 * ca, h * 0.62, z, 0.02, h * 0.62, w * 0.75, HIDE_D, mat=13, yaw=yaw))
    return ex


def stump_axe(x, z):
    return [cyl(x, 0.08, z, 0.11, 0.13, 0.16, BARK, mat=14, seg=8),
            cyl(x, 0.165, z, 0.105, 0.105, 0.01, [0.86, 0.68, 0.44], mat=6, seg=8),
            cyl(x + 0.02, 0.28, z, 0.016, 0.016, 0.26, WOOD, mat=14, seg=5, rot=[0.4, 0.6, 0]),
            box(x - 0.01, 0.2, z - 0.02, 0.13, 0.07, 0.025, [0.55, 0.55, 0.58], mat=3, yaw=0.6)]


def bench(x, z, yaw=0.0, L=0.6):
    return [log(x, 0.09, z, L, 0.075, yaw=yaw)]


def scaffold(x, z, s, h):
    """짓는 중: 장대 뼈대 + 통나무 더미"""
    ex = []
    pts = [(-s, -s), (s, -s), (s, s), (-s, s)]
    for px, pz in pts:
        ex.append(pole(x + px, 0, z + pz, x + px * 0.85, h, z + pz * 0.85, r=0.035))
    for i in range(4):
        a, b = pts[i], pts[(i + 1) % 4]
        for t in (0.45, 0.9):
            ex.append(pole(x + a[0] * (1 - 0.15 * t), h * t, z + a[1] * (1 - 0.15 * t), x + b[0] * (1 - 0.15 * t), h * t, z + b[1] * (1 - 0.15 * t), r=0.025))
    for px, pz in pts[:2]:
        ex.append(pole(x + px * 0.85, h, z + pz * 0.85, x, h + s * 0.7, z, r=0.025))
    ex.append(cyl(x, 0.05, z, s * 0.9, s * 0.95, 0.1, [0.62, 0.48, 0.32], mat=3, seg=14))
    return ex
