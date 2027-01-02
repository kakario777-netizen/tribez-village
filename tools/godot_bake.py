"""지도(map_ancients.txt) → 고도에서 바로 쓰는 미리 계산한 자료
- godot/assets/bake/splat_a/b/c.png  a: R 모래 G 바다 B 민물 / b: R 숲바닥 G 꽃풀 B 돌길 / c: R 바위 G 바다 깊이  (칸 1개 = 1텍셀, 고도에서 부드럽게 보간)
- godot/assets/bake/noise.png    가장자리를 불규칙하게 만드는 이음매 없는 노이즈
- godot/data/objects_ancients.json  시작 건물·시작 영토 장애물·잠긴 땅 숲 (항상 같은 씨앗)
- godot/data/decals_ancients.json   바닥 장식(풀포기·돌멩이·꽃·풀무더기·바위언덕 바위) 위치
- godot/data/clouds_ancients.json   섬 바깥 바다 위 구름 자리
- godot/assets/bake/overview_trees.png  멀리 볼 때 쓰는 숲 전체 미니 그림 (1/8)
python3 tools/godot_bake.py
"""
import json, math, os, random, sys
from collections import deque
import numpy as np
from PIL import Image
from scipy import ndimage

SUF = sys.argv[1] if len(sys.argv) > 1 else 'ancients'      # 섬 (ancients | snow | shore)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
G = os.path.join(ROOT, 'godot')
SPR = os.path.join(G, 'assets/sprites')
SPR2 = os.path.join(G, 'assets/sprites2d', SUF)
BAKE = os.path.join(G, 'assets/bake' + ('' if SUF == 'ancients' else '/' + SUF)); os.makedirs(BAKE, exist_ok=True)
DATA = os.path.join(G, 'data')

MAP = [l.rstrip('\n') for l in open(os.path.join(DATA, f'map_{SUF}.txt'), encoding='utf-8') if l.strip()]
N = len(MAP)
TW, TH, OX, OY = 64, 32, N * 32, 70
T = np.array([list(r.ljust(N, '~')[:N]) for r in MAP])


def bx(x, y): return (x - y) * 32 + OX
def by(x, y): return (x + y) * 16 + OY


# ---------------- 지형 섞임 질감 ----------------
sea = (T == '~')
dist = ndimage.distance_transform_edt(sea)          # 바다 칸: 가장 가까운 땅까지 거리
depth = np.clip((dist - 1) / 6.0, 0, 1)
# 알파 없는 RGB 3장 (고도 가져오기의 알파 가장자리 보정이 값을 바꾸지 않게)
A = np.zeros((N, N, 3), np.uint8); B = np.zeros((N, N, 3), np.uint8); C = np.zeros((N, N, 3), np.uint8)
A[..., 0] = (T == '.') * 255; A[..., 1] = sea * 255; A[..., 2] = ((T == 'w') | (T == 'b')) * 255
B[..., 0] = (T == 'f') * 255; B[..., 1] = (T == '*') * 255; B[..., 2] = (T == '=') * 255
C[..., 0] = (T == '^') * 255; C[..., 1] = (depth * 255).astype(np.uint8)
# 칸 1개 = 4텍셀로 키우고 부드럽게 → 경계가 계단(격자)이 아니라 둥근 곡선으로
UP = 4


def _smooth_up(img):
    out = np.zeros((N * UP, N * UP, 3), np.uint8)
    for ch in range(3):
        f = ndimage.zoom(img[..., ch].astype(np.float32) / 255.0, UP, order=1)
        f = ndimage.gaussian_filter(f, UP * 0.55)
        out[..., ch] = np.clip(f * 255, 0, 255).astype(np.uint8)
    return out


Image.fromarray(_smooth_up(A), 'RGB').save(os.path.join(BAKE, 'splat_a.png'))
Image.fromarray(_smooth_up(B), 'RGB').save(os.path.join(BAKE, 'splat_b.png'))
Image.fromarray(_smooth_up(C), 'RGB').save(os.path.join(BAKE, 'splat_c.png'))

rng = np.random.default_rng(5)
nz = sum(ndimage.gaussian_filter(rng.random((256, 256)), s, mode='wrap') * w for s, w in ((14, 1.0), (5, 0.5), (2, 0.25)))
nz = (nz - nz.min()) / (nz.max() - nz.min())
Image.fromarray((nz * 255).astype(np.uint8), 'L').save(os.path.join(BAKE, 'noise.png'))

# ---------------- 시작 건물·장애물·숲 ----------------
islands = json.load(open(os.path.join(DATA, 'islands.json'), encoding='utf-8'))
TERR = json.load(open(os.path.join(DATA, f'territories_{SUF}.json'), encoding='utf-8'))
sa = TERR['startArea']
if isinstance(sa, dict):
    X0, Y0, X1, Y1 = sa['x0'], sa['y0'], sa['x1'], sa['y1']
else:
    X0, Y0, X1, Y1 = sa
OBS = json.load(open(os.path.join(DATA, 'obstacles.json'), encoding='utf-8'))
OBS = OBS if isinstance(OBS, list) else OBS.get('list', OBS.get('items', []))
OSIZE = {o['id']: tuple(o.get('size', [1, 1])) for o in OBS}


def buildable(c): return c in ',*f'
SF = TERR['startFrame']
def in_start(x, y): return X0 <= x < X1 and Y0 <= y < Y1 if SUF == 'ancients' else SF[0] <= x - y < SF[2] and SF[1] <= x + y < SF[3]


used = np.zeros((N, N), bool)
obstacles = []
uid = 1
LAYOUT = os.path.join(DATA, f'start_layout_{SUF}.json')
BSIZE = {b['id']: b.get('size', [2, 2])[0] for b in json.load(open(os.path.join(DATA, 'buildings.json'), encoding='utf-8'))}


def try_place(t, x, y, inside):
    w, h = OSIZE.get(t, (1, 1))
    if x < 0 or y < 0 or x + w > N or y + h > N: return False
    for j in range(y, y + h):
        for i in range(x, x + w):
            if used[j, i] or not (buildable(T[j, i]) or t in ('raft', 'leaf_ship', 'ice_ship', 'idol_broken', 'captain_tent', 'rockslide', 'reef_bridge_x', 'reef_bridge_y')) or in_start(i, j) != inside: return False
    used[y:y + h, x:x + w] = True
    return True


if os.path.exists(LAYOUT):
    # 시작 영토는 make_island1.py 가 원작 자리대로 손으로 놓은 것을 그대로 씀
    L = json.load(open(LAYOUT, encoding='utf-8'))
    buildings = [[b[0], b[1], b[2], b[3], BSIZE.get(b[0], 2)] for b in L['buildings']]
    for _, bx_, by_, _, s in buildings:
        used[by_:by_ + s, bx_:bx_ + s] = True
    for t, x, y, u in L['obstacles']:
        if try_place(t, x, y, True):
            obstacles.append([t, x, y, u]); uid = max(uid, u + 1) if SUF == 'ancients' else uid
        else:
            print('WARN 시작 물건 자리 겹침/못 지음:', t, x, y)
    for t, x, y, u in L.get('extra', []):
        if try_place(t, x, y, False):
            obstacles.append([t, x, y, u])
        else:
            print('WARN 영토 물건 자리 겹침/못 지음:', t, x, y)
    r = random.Random(20121)
else:
    mx, my = X0 + 10, Y0 + 10
    buildings = [['main', mx, my, 1, 4], ['warehouse', mx - 4, my + 1, 1, 3]]
    for _, bx_, by_, _, s in buildings:
        used[max(0, by_ - 1):by_ + s + 1, max(0, bx_ - 1):bx_ + s + 1] = True
    r = random.Random(20121)
    for t, cnt in [('big_tree', 2), ('tree', 34), ('apple_tree', 5), ('stump', 7), ('berry_bush', 5), ('bush', 9), ('grass', 10), ('stone', 6), ('big_stone', 2)]:
        placed = tries = 0
        while placed < cnt and tries < 3000:
            tries += 1
            x, y = r.randrange(X0, X1), r.randrange(Y0, Y1)
            if try_place(t, x, y, True):
                obstacles.append([t, x, y, uid]); uid += 1; placed += 1

for X, Y, w_ in (json.load(open(LAYOUT, encoding='utf-8')).get('spots', {}) if os.path.exists(LAYOUT) else {}).values(): used[Y - 1:Y + w_ + 1, X - 1:X + w_ + 1] = True      # 나중에 이야기 물건이 설 자리
r = random.Random(777)
k = 0
for y in range(N):
    for x in range(N):
        c = T[y, x]
        p = {'f': 0.55, ',': 0.13, '*': 0.05}.get(c, 0)
        if p <= 0: continue
        roll, rr = r.random(), r.random()
        u = 1_000_000 + k; k += 1
        if roll >= p: continue
        t = 'big_tree' if rr < 0.03 else 'stone' if rr < 0.06 else 'bush' if rr < 0.12 else 'berry_bush' if rr < 0.14 else 'apple_tree' if rr < 0.17 else 'tree'
        if SUF == 'snow' and rr > 0.17: t = 'big_snowdrift' if rr < 0.2 else 'snowdrift' if rr < 0.27 else t
        if try_place(t, x, y, False):
            obstacles.append([t, x, y, u])

# ---------------- 바닥 장식 ----------------
def h01(x, y, s):
    v = (x * 374761393 + y * 668265263 + s * 982451653) & 0xffffffff
    v = ((v ^ (v >> 13)) * 1274126177) & 0xffffffff
    return ((v ^ (v >> 16)) & 0xffff) / 65535.0


def vnoise(x, y, s):
    i, j = math.floor(x), math.floor(y); fx, fy = x - i, y - j
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = h01(i, j, s) + (h01(i + 1, j, s) - h01(i, j, s)) * ux
    b = h01(i, j + 1, s) + (h01(i + 1, j + 1, s) - h01(i, j + 1, s)) * ux
    return a + (b - a) * uy


# ---------------- 풀(치워야 하는 장애물): 원작처럼 군데군데 수북한 풀밭 — 풀을 뽑아야 그 자리에 지을 수 있음
gk = 0
for y in range(N):
    for x in range(N):
        c = T[y, x]
        if SUF != 'ancients' or c not in ',*' or used[y, x]:
            continue
        lz = vnoise(x * 0.17 + 3.3, y * 0.17, 21) * 0.7 + vnoise(x * 0.5, y * 0.5, 22) * 0.3
        inside = in_start(x, y)
        p_ = 0.0
        if lz > 0.6:
            p_ = 0.35 + (lz - 0.6) * 2.5
        if inside:
            p_ = min(p_, 0.04) if os.path.exists(LAYOUT) else max(p_, 0.07)   # 시작 영토는 손 배치 + 드문드문
        if h01(x, y, 91) < min(0.8, p_):
            used[y, x] = True
            if inside:
                obstacles.append(['grass', x, y, uid]); uid += 1
            else:
                obstacles.append(['grass', x, y, 2_000_000 + gk]); gk += 1
json.dump({'buildings': [b[:4] for b in buildings], 'obstacles': obstacles, 'start': [X0, Y0, X1, Y1]},
          open(os.path.join(DATA, f'objects_{SUF}.json'), 'w'), separators=(',', ':'))
print('objects', len(obstacles), 'grass', gk)

SIZES = {}
def size(name):
    if name not in SIZES:
        SIZES[name] = Image.open(os.path.join(SPR, 'terrain', name + '.png')).size
    return SIZES[name]


decals = {}
def add(name, gx, gy, w):
    tw, th = size(name)
    decals.setdefault(name, []).append([round(gx, 1), round(gy, 1), round(w, 1), round(w * th / tw, 1)])


for y in range(N):
    for x in range(N):
        c = T[y, x]
        if c == '^':           # 바위 언덕: 칸마다 바위 2~3개
            for kk in range(2 + int(h01(x, y, 4) * 2)):
                ox, oy = 0.2 + h01(x, y, 20 + kk) * 0.6, 0.2 + h01(x, y, 40 + kk) * 0.6
                sz = 15 + h01(x, y, 60 + kk) * 13
                v = 1 + int(h01(x, y, 80 + kk) * 5.99)
                w = sz * 2.6
                add(f'rock_{v}', bx(x + ox, y + oy), by(x + ox, y + oy) + sz * 0.35, w)
            continue
        if used[y, x]:
            continue
        lz = vnoise(x * 0.17 + 3.3, y * 0.17, 21) * 0.7 + vnoise(x * 0.5, y * 0.5, 22) * 0.3
        dense = lz > 0.64
        for kk in range(4 if dense else 1):
            roll, pick = h01(x, y, 31 + kk * 7), h01(x, y, 32 + kk * 7)
            name = None
            if dense and c in ',*':
                name = None             # 수북한 풀은 이제 치울 수 있는 장애물(grass)로 따로 배치
            elif c == ',':
                if kk == 0 and roll < 0.075:
                    name = (f'decal_tuft_{1 + int(pick * 97) % 6}' if pick < 0.38 else f'decal_stone_{1 + int(pick * 53) % 4}' if pick < 0.62
                            else f'decal_flowers_{1 + int(pick * 30) % 3}' if pick < 0.86 else f'decal_clover_{1 + int(pick * 31) % 2}')
            elif c == '*':
                if roll < 0.3: name = f'decal_flowers_{1 + int(pick * 30) % 3}' if pick < 0.7 else f'decal_tuft_{1 + int(pick * 97) % 6}'
            elif c == 'f':
                if roll < 0.3: name = (f'decal_fern_{1 + int(pick * 20) % 2}' if pick < 0.35 else 'decal_mushroom_1' if pick < 0.45
                                       else f'decal_stone_{1 + int(pick * 53) % 4}' if pick < 0.55 else f'decal_lush_{1 + int(pick * 61) % 6}')
            elif c == '.':
                if kk == 0 and roll < 0.1: name = f'decal_pebbles_{1 + int(pick * 10) % 2}' if pick < 0.6 else 'decal_shell_1'
            if not name or not os.path.exists(os.path.join(SPR, 'terrain', name + '.png')):
                continue
            ox, oy = 0.15 + h01(x, y, 33 + kk * 7) * 0.7, 0.15 + h01(x, y, 34 + kk * 7) * 0.7
            tw, th = size(name)
            if 'lush' in name: w = tw / 4 * (0.42 + h01(x, y, 37 + kk) * 0.22)
            elif any(s in name for s in ('tuft', 'clover', 'fern')): w = tw / 4 * (0.45 + h01(x, y, 35 + kk * 7) * 0.25)
            elif 'stone' in name: w = 18 + h01(x, y, 36) * 12
            else: w = 30
            add(name, bx(x + ox, y + oy), by(x + ox, y + oy) + 3.5, w)
for v in decals.values():
    v.sort(key=lambda e: e[1])
if SUF != 'ancients': decals = {}      # 옛 바닥 장식은 안 씀
json.dump(decals, open(os.path.join(DATA, f'decals_{SUF}.json'), 'w'), separators=(',', ':'))
print('decals', sum(len(v) for v in decals.values()))

# ---------------- 구름 ----------------
cand = np.argwhere(sea & (dist >= 4) & (dist <= 9))
cr = random.Random(5)
clouds = []
for _ in range(min(70, len(cand))):
    yy, xx = cand[cr.randrange(len(cand))]
    clouds.append([float(xx) + 0.5, float(yy) + 0.5, round(1.2 + cr.random() * 1.6, 2)])
json.dump(clouds, open(os.path.join(DATA, f'clouds_{SUF}.json'), 'w'))

# ---------------- 멀리보기 숲 그림 (1/8) ----------------
OVS = 0.125
W, H = int(N * TW * OVS), int((N * TH + OY + 30) * OVS)
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
def _op(n):
    p = os.path.join(SPR2, n + '.png')
    if SUF != 'ancients':
        if os.path.exists(p): return p
        p = os.path.join(G, 'assets/sprites2d/obstacles', n + '.png')
        if os.path.exists(p): return p
    return os.path.join(SPR, 'obstacles', n + '.png')
cache = {}
vars_ = {}
def obstacle_sprite(t, u):
    if t not in vars_:
        vars_[t] = [f'{t}_{i}' for i in range(1, 21) if os.path.exists(_op(f'{t}_{i}'))]
    vs = vars_[t]
    return vs[(u * 7 + 3) % len(vs)] if vs else t
for t, x, y, u in sorted(obstacles, key=lambda o: o[1] + o[2]):
    w_, h_ = OSIZE.get(t, (1, 1))
    name = obstacle_sprite(t, u)
    fw = (w_ + h_) * 32 * 1.1
    if name not in cache:
        im = Image.open(_op(name)).convert('RGBA')
        tw = max(1, int(round(fw * OVS))); th = max(1, int(round(fw * OVS * im.height / im.width)))
        cache[name] = im.resize((tw, th), Image.LANCZOS)
    sp = cache[name]
    gx, gy = bx(x + w_ / 2, y + h_ / 2), by(x + w_ / 2, y + h_ / 2) + 4
    ov.alpha_composite(sp, (int(gx * OVS - sp.width / 2), int(gy * OVS - sp.height)))
ov.save(os.path.join(BAKE, 'overview_trees.png'))
print('overview', ov.size)
