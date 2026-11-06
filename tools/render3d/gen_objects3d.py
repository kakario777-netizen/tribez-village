"""건물·나무·돌·바위·구름 — KayKit(CC0, Kay Lousberg) 3D 모델을 조합·재채색해서 원작 시점으로 렌더
python3 tools/render3d/gen_objects3d.py <KayKit 저장소들이 들어 있는 assets/ 의 부모 폴더>
결과는 godot/assets/sprites/ (buildings/, obstacles/, terrain/rock_N, cloud_N)
"""
import glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from recolor import warm_atlas
from post import finish

ROOT = os.path.abspath(sys.argv[1])
ONLY = sys.argv[2] if len(sys.argv) > 2 else ''
SPR = os.path.join(HERE, '../../godot/assets/sprites')
TMP = os.path.join(ROOT, 'render_tmp'); os.makedirs(TMP, exist_ok=True)

INDEX = {}
for f in glob.glob(ROOT + '/assets/KayKit-*/**/gltf/**/*.gltf', recursive=True):
    n = os.path.basename(f)[:-5]
    if 'neutral' in f or n not in INDEX or 'yellow' in f:
        INDEX.setdefault(n, f[len(ROOT):])


def M(n):
    if n.startswith('rts:'):             # Quaternius Ultimate Fantasy RTS (CC0)
        return '/assets/rts/%s.gltf' % n[4:]
    if n.startswith('qm:'):              # Quaternius Cute Animated Monsters (CC0)
        return '/assets/qm/%s.gltf' % n[3:]
    if n.startswith('oga:'):             # OpenGameArt CC0 (블렌더 파일을 glb 로 바꿈)
        return '/assets/oga/%s.glb' % n[4:]
    if n.startswith('kn:'):              # Kenney Nature Kit (CC0)
        return '/assets/kn/%s.glb' % n[3:]
    if n.startswith('ks:'):              # Kenney Survival Kit (CC0)
        return '/assets/ks/%s.glb' % n[3:]
    if n.startswith('market:'):          # pmndrs market (Kenney 등 CC0) 모델
        return '/assets/market/%s/model.gltf' % n[7:]
    return INDEX[n] if n in INDEX else INDEX[n + '_yellow']


# 재채색 팔레트 (원본 그대로 쓰지 않음)
SRC_ATLAS = ROOT + M('building_home_A').rsplit('/', 1)[0] + '/hexagons_medieval.png'
warm_atlas(SRC_ATLAS, TMP + '/straw.png')
warm_atlas(SRC_ATLAS, TMP + '/clay.png', straw=(196, 116, 78), stone=(150, 132, 112))
warm_atlas(SRC_ATLAS, TMP + '/hide.png', straw=(206, 170, 120), stone=(140, 124, 100))
STRAW, CLAY, HIDE = '/render_tmp/straw.png', '/render_tmp/clay.png', '/render_tmp/hide.png'

R = 4
PPU = 64 / 2 ** 0.5 * R          # 한 칸 = 기본 64px 폭
SS = 2
LIGHT = dict(dir=[-3.2, 12, 0.6])


def P(name, foot=None, pos=(0, 0), y=0, tex=STRAW, rot=0, scale=1, tint=None, hide=None):
    d = dict(url=M(name), pos=[pos[0], y, pos[1]], rotY=rot, scale=scale)
    if name.startswith('tree') or name.startswith('trees'): d['wood'] = 14
    if foot: d['fitFoot'] = foot
    if tex and 'Medieval' in d['url']: d['tex'] = tex
    if 'Medieval' in d['url']:
        roof = 12 if tex == CLAY else 2
        d['cells'] = {'2,3': roof, '7,0': roof, '4,3': roof, '6,0': 1, '5,0': 1, '2,0': 3, '3,0': 3, '4,0': 3, '2,1': 10}
    if tint: d['tint'] = tint
    if hide: d['hide'] = hide
    return d


def sph(x, z, r, col, y=None):
    return dict(type='sphere', pos=[x, r if y is None else y, z], r=r, color=col)


JOBS = []
import random


def leafy(seed, h=0.55, r=0.32, col=(0.36, 0.62, 0.22), fruit=None, x0=0.0, z0=0.0):
    """KayKit 느낌의 각진 활엽수 (줄기 + 잎 덩어리) — 원작의 둥근 나무 대신"""
    rnd = random.Random(seed)
    ex = [dict(type='cyl', mat=14, r1=0.05, r2=0.08, h=h, pos=[x0, h / 2, z0], color=[0.45, 0.28, 0.16])]
    blobs = [(0, h + r * 0.7, 0, r)] + [(rnd.uniform(-1, 1) * r * 0.7, h + r * rnd.uniform(0.3, 0.9), rnd.uniform(-1, 1) * r * 0.7, r * rnd.uniform(0.6, 0.8)) for _ in range(4)]
    for bx, by, bz, br in blobs:
        k = rnd.uniform(0.9, 1.1)
        ex.append(dict(type='sphere', r=br, detail=1, flat=True, pos=[x0 + bx, by, z0 + bz], color=[col[0] * k, col[1] * k, col[2] * k]))
    if fruit:
        for _ in range(8):
            bx, by, bz, br = rnd.choice(blobs)
            v = [rnd.uniform(-1, 1) for _ in range(3)]
            n = sum(t * t for t in v) ** 0.5 or 1
            ex.append(dict(type='sphere', mat=9, r=0.045, pos=[x0 + bx + v[0] / n * br, by + abs(v[1]) / n * br * 0.8, z0 + bz + abs(v[2]) / n * br], color=fruit))
    return ex


def shrub(seed, r=0.2, col=(0.32, 0.58, 0.2), berries=None):
    rnd = random.Random(seed)
    ex = []
    pts = [(0, 0)] + [(rnd.uniform(-0.18, 0.18), rnd.uniform(-0.18, 0.18)) for _ in range(4)]
    for x, z in pts:
        br = r * rnd.uniform(0.75, 1.05); k = rnd.uniform(0.9, 1.1)
        ex.append(dict(type='sphere', r=br, detail=1, flat=True, pos=[x, br * 0.8, z], color=[col[0] * k, col[1] * k, col[2] * k]))
    if berries:
        for _ in range(9):
            x, z = rnd.choice(pts); a = rnd.uniform(-1.2, 2.2)
            import math
            ex.append(dict(type='sphere', mat=9, r=0.038, pos=[x + math.cos(a) * r * 0.85, r * rnd.uniform(0.5, 1.3), z + math.sin(a) * r * 0.85], color=berries))
    return ex




def building(fname, n, parts, extras=()):
    """n x n 칸 건물: 그림 폭 = 바닥 마름모 폭, 바닥 아래 꼭짓점이 그림 아래 가운데"""
    W = 2 * n * 32 * R
    H = int(W * 1.5)
    spec = dict(w=W * SS, h=H * SS, ppu=PPU * SS, ax=W * SS // 2, ay=(H - n * 16 * R) * SS,
                parts=parts, extras=list(extras), shadowSize=n * 1.6, light=LIGHT, shadowOpacity=0.46)
    JOBS.append(dict(spec=spec, size=(W, H), out='buildings/' + fname, crop=True))


def obstacle(fname, n, parts, extras=()):
    W = int((70 if n == 1 else 141) * R)
    H = int(W * 1.6)
    spec = dict(w=W * SS, h=H * SS, ppu=W / (1.1 * n) / 2 ** 0.5 * SS, ax=W * SS // 2, ay=(H - 4 * R) * SS,
                parts=parts, extras=list(extras), shadowSize=n * 1.5, light=LIGHT, shadowOpacity=0.44)
    JOBS.append(dict(spec=spec, size=(W, H), out='obstacles/' + fname, crop=True))


def free(fname, size, parts, shadow=True, light=LIGHT, extras=()):
    W, H = size
    spec = dict(w=W * SS, h=H * SS, fit=True, parts=parts, shadowGround=shadow, light=light, shadowSize=4, extras=list(extras))
    JOBS.append(dict(spec=spec, size=(W, H), out=fname, crop=True, trim=True))


# ---------------- 건물 (원작처럼 원시 부족 마을: 초가 원형 오두막·가죽 천막·장대 곳간·토템) ----------------
from prim import *

Q = PI / 4     # 카메라 쪽(앞)
# 오두막: 가죽 천막 → 말뚝 오두막 → 울타리·살림 → 돌 받침 큰 오두막
building('hut_1.png', 2, [], tepee(0, 0, 0.66, 1.25, seed=1) + sack(0.7, 0.45) + drying_rack(-0.55, 0.62, yaw=0.3))
building('hut_2.png', 2, [], round_hut(-0.05, -0.05, 0.6, 0.5, 0.9, 0.78, seed=2) + sack(0.72, 0.5))
building('hut_3.png', 2, [], round_hut(-0.08, -0.08, 0.6, 0.52, 0.92, 0.8, seed=3) + pot(0.72, 0.42) + sack(0.45, 0.78)
         + stakes(-0.08, -0.08, 0.95, PI * 0.95, PI * 1.55, 6, seed=3))
building('hut_4.png', 2, [], round_hut(-0.08, -0.08, 0.64, 0.56, 0.98, 0.86, seed=4, base=True) + pot(0.78, 0.38) + sack(0.42, 0.82)
         + drying_rack(0.82, -0.35, yaw=1.2) + stakes(-0.08, -0.08, 0.98, PI * 0.9, PI * 1.6, 7, seed=4))
# 멋진 오두막: 흙벽에 그림 띠, 단계마다 꾸밈
nh = lambda sd: round_hut(-0.06, -0.06, 0.62, 0.55, 0.95, 0.85, wall='clay', seed=sd, base=True)
building('nice_hut_1.png', 2, [], nh(11))
building('nice_hut_2.png', 2, [], nh(12) + pot(0.76, 0.4, col=[0.9, 0.7, 0.45]))
building('nice_hut_3.png', 2, [], nh(13) + pot(0.76, 0.4, col=[0.9, 0.7, 0.45]) + drum(0.42, 0.8))
building('nice_hut_4.png', 2, [], nh(14) + pot(0.76, 0.4, col=[0.9, 0.7, 0.45]) + drum(0.42, 0.8) + totem(-0.78, 0.62, 0.8, seed=14))
# 나무꾼의 오두막: 오두막 + 통나무 더미 + 도끼 꽂힌 그루터기
fo = lambda sd: round_hut(-0.25, -0.2, 0.52, 0.48, 0.8, 0.72, seed=sd)
building('forester_1.png', 2, [], fo(21) + stump_axe(0.62, 0.55))
building('forester_2.png', 2, [], fo(22) + stump_axe(0.62, 0.55) + log_pile(0.7, -0.35, yaw=0, rows=2, seed=22))
building('forester_3.png', 2, [], fo(23) + stump_axe(0.62, 0.6) + log_pile(0.72, -0.35, yaw=0, rows=3, seed=23) + log_pile(-0.35, 0.75, yaw=PI / 2, rows=2, length=0.6, seed=24))
building('forester_4.png', 2, [], round_hut(-0.25, -0.2, 0.55, 0.5, 0.84, 0.76, seed=25, base=True) + stump_axe(0.62, 0.6)
         + log_pile(0.72, -0.35, yaw=0, rows=3, seed=25) + log_pile(-0.35, 0.78, yaw=PI / 2, rows=3, length=0.6, seed=26))
# 고대 주점: 넓은 오두막 + 큰 술통 + 통나무 의자
ba = lambda sd: round_hut(-0.2, -0.2, 0.6, 0.5, 0.92, 0.7, wall='hide', seed=sd)
building('ancient_bar_1.png', 2, [], ba(31) + barrel(0.62, 0.15, r=0.17, h=0.36))
building('ancient_bar_2.png', 2, [], ba(32) + barrel(0.62, 0.15, r=0.17, h=0.36) + bench(0.35, 0.78, yaw=0.0))
building('ancient_bar_3.png', 2, [], ba(33) + barrel(0.62, 0.15, r=0.17, h=0.36) + bench(0.35, 0.8) + drum(0.82, 0.62) + pot(-0.75, 0.6))
building('ancient_bar_4.png', 2, [], ba(34) + barrel(0.62, 0.1, r=0.17, h=0.36) + barrel(0.84, -0.3, r=0.13, h=0.28) + bench(0.35, 0.8)
         + drum(0.82, 0.62) + pot(-0.75, 0.6) + totem(-0.8, -0.75, 0.75, seed=34))
# 창고: 장대 위 곳간, 단계마다 짐(자루·바구니·항아리) 늘어남
props = sack(1.05, 0.95) + basket(1.25, 0.35, fill=[0.9, 0.3, 0.2]) + pot(0.45, 1.25) + log_pile(-0.9, 1.1, yaw=PI / 2, rows=2, length=0.6) \
    + sack(1.25, -0.35, col=HIDE_D) + basket(-0.2, 1.3, fill=[0.95, 0.75, 0.2])
pieces = [sack(1.05, 0.95), basket(1.25, 0.35, fill=[0.9, 0.3, 0.2]), pot(0.45, 1.25), log_pile(-0.9, 1.1, yaw=PI / 2, rows=2, length=0.6),
          sack(1.25, -0.35, col=HIDE_D), basket(-0.2, 1.3, fill=[0.95, 0.75, 0.2])]
for lv in range(1, 8):
    big = lv >= 4
    ex = stilt_house(-0.1, -0.1, 1.3 if big else 1.15, 1.6 if big else 1.4, 0.5, 0.7 if big else 0.62, seed=40 + lv)
    for p in pieces[:lv - 1]:
        ex += p
    building(f'warehouse_{lv}.png', 3, [], ex)
# 본관: 족장의 큰 집 (긴 초가집) — 단계마다 커지고 토템·곁채·돌 받침이 붙음
main = {
    1: longhouse(-0.2, -0.2, 1.5, 2.2, 0.62, 1.15, base=False, seed=51) + campfire(1.25, 1.15) + totem(1.4, -1.2, 1.0, seed=1),
    2: longhouse(-0.2, -0.2, 1.7, 2.5, 0.7, 1.3, base=True, seed=52) + campfire(1.35, 1.25) + totem(1.45, -1.3, 1.2, seed=2) + totem(-1.4, 1.45, 1.0, seed=3),
    3: longhouse(-0.35, -0.35, 1.7, 2.5, 0.72, 1.32, base=True, seed=53) + round_hut(1.1, 1.1, 0.45, 0.42, 0.7, 0.62, seed=53, wall='clay')
       + totem(1.55, -1.3, 1.25, seed=4) + totem(-1.4, 1.55, 1.25, seed=5) + campfire(0.4, 1.55),
    4: longhouse(-0.35, -0.35, 1.8, 2.6, 0.78, 1.42, base=True, seed=54, roof_col=[0.92, 0.75, 0.42]) + round_hut(1.15, 1.1, 0.48, 0.45, 0.74, 0.66, seed=54, wall='clay', base=True)
       + totem(1.6, -1.35, 1.4, seed=6) + totem(-1.4, 1.6, 1.4, seed=7) + campfire(0.4, 1.6) + drum(1.6, 0.25),
    5: longhouse(-0.35, -0.35, 1.9, 2.7, 0.85, 1.55, base=True, seed=55, roof_col=[0.94, 0.78, 0.45]) + round_hut(1.2, 1.15, 0.5, 0.48, 0.78, 0.7, seed=55, wall='clay', base=True)
       + round_hut(-1.25, 1.35, 0.38, 0.38, 0.6, 0.55, seed=56, wall='clay') + totem(1.65, -1.4, 1.6, seed=8) + totem(-1.55, -1.5, 1.3, seed=9)
       + campfire(0.35, 1.62) + drum(1.65, 0.25) + drum(1.65, -0.2, r=0.11),
}
for lv, ex in main.items():
    building(f'main_{lv}.png', 4, [], ex)
building('cauldron.png', 1, [], campfire(0, 0, r=0.24, fire=True) + pot(0, 0, r=0.15, col=[0.38, 0.36, 0.36], y=0.1)
         + [pole(-0.32, 0, -0.32, 0, 0.66, 0), pole(0.38, 0, -0.18, 0, 0.66, 0), pole(-0.18, 0, 0.38, 0, 0.66, 0)])
# 식당: 네 기둥 초가 차양 + 긴 탁자 + 솥
canopy = [cyl(px, 0.42, pz, 0.045, 0.05, 0.84, BARK, mat=14, seg=7) for px, pz in [(-0.7, -0.7), (0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)]] \
    + [cyl(0, 0.84 + 0.36, 0, 0.03, 1.12, 0.72, THATCH, mat=2, seg=4, rot=[0, PI / 4, 0])]
building('cafeteria.png', 2, [], canopy + [box(0, 0.24, 0, 0.5, 0.06, 1.0, STAKE, mat=1)] + bench(0.42, 0, yaw=PI / 2, L=0.9) + bench(-0.42, 0, yaw=PI / 2, L=0.9)
         + pot(0, 0.2, r=0.08, y=0.27) + campfire(0.85, 0.75, r=0.12) + barrel(-0.85, 0.8, r=0.12, h=0.26))
# 짓는 중
for b in ['hut', 'nice_hut', 'forester', 'ancient_bar', 'cafeteria']:
    building(f'{b}_build.png', 2, [], scaffold(-0.05, -0.05, 0.6, 0.9) + log_pile(0.72, 0.55, yaw=PI / 2, rows=2, length=0.5))
building('main_build.png', 4, [], scaffold(-0.2, -0.2, 1.2, 1.6) + log_pile(1.4, 1.2, yaw=PI / 2, rows=3, length=0.9) + log_pile(1.4, -0.3, rows=2, length=0.8))
building('warehouse_build.png', 3, [], scaffold(-0.1, -0.1, 0.8, 1.2) + log_pile(1.1, 0.9, yaw=PI / 2, rows=2, length=0.7))
# 아직 구현 안 된 건물도 미리 그림
building('house.png', 2, [], round_hut(-0.05, -0.05, 0.62, 0.55, 0.95, 0.85, wall='clay', seed=61) + pot(0.75, 0.42))
building('quarry.png', 2, [P('rock_single_E', 1.2, (-0.25, -0.25), tint=[1.08, 0.98, 0.86])], [ball(0.55, 0.08, 0.6, 0.12, STONE, mat=3, detail=0, flat=True),
         ball(0.75, 0.07, 0.35, 0.1, STONE, mat=3, detail=0, flat=True)] + basket(0.35, 0.82) + stump_axe(0.85, -0.2))
building('lumber_mill.png', 3, [], canopy_ := ([cyl(px, 0.5, pz, 0.05, 0.06, 1.0, BARK, mat=14, seg=7) for px, pz in [(-0.8, -1.0), (0.8, -1.0), (0.8, 1.0), (-0.8, 1.0)]]
         + gable_roof(0, 0, 1.0, 2.0, 2.4, 0.9, seed=62) + log_pile(0, 0, yaw=0, rows=3, length=1.1) + stump_axe(1.15, 1.0) + log_pile(1.2, -0.6, yaw=PI / 2, rows=2, length=0.6)))
building('trading_post.png', 2, [], [cyl(px, 0.4, pz, 0.04, 0.045, 0.8, BARK, mat=14, seg=6) for px, pz in [(-0.6, -0.6), (0.6, -0.6), (0.6, 0.6), (-0.6, 0.6)]]
         + [box(0, 0.82, 0, 1.35, 0.04, 1.35, HIDE, mat=13), box(0.0, 0.3, 0.45, 1.0, 0.06, 0.35, STAKE, mat=1)]
         + basket(-0.3, 0.45, fill=[0.9, 0.3, 0.2]) + basket(0.25, 0.45, fill=[0.95, 0.75, 0.2]) + pot(0.75, -0.3) + sack(-0.75, 0.75))
building('shaman_shop.png', 2, [], tepee(-0.1, -0.1, 0.62, 1.3, seed=71, col=[0.62, 0.48, 0.66], band=YELLOW) + pot(0.72, 0.45, col=[0.5, 0.7, 0.55])
         + totem(0.72, -0.62, 0.7, seed=71) + campfire(0.25, 0.8, r=0.11))
building('theater.png', 3, [], [box(-0.5, 0.12, -0.5, 1.3, 0.24, 1.3, STAKE, mat=1)] + totem(-1.15, -0.2, 1.1, seed=81) + totem(-0.2, -1.15, 1.1, seed=82)
         + bench(0.55, 0.9, yaw=PI / 4) + bench(0.95, 0.4, yaw=PI / 4) + bench(1.15, 1.15, yaw=PI / 4) + drum(-0.5, -0.5, r=0.18, h=0.3))
building('pig_farm.png', 3, [], round_hut(-0.6, -0.6, 0.45, 0.4, 0.7, 0.6, seed=91) + stakes(0, 0, 1.3, -0.3, PI * 0.8, 10, seed=91)
         + [cyl(0.45, 0.01, 0.45, 0.5, 0.5, 0.02, [0.42, 0.3, 0.2], mat=3, seg=14)] + basket(0.9, -0.5))
building('flowerbed.png', 1, [P('waterplant_C', 0.6)], [dict(sph(x, z, 0.06, c, 0.25), mat=9) for x, z, c in [(0.2, 0.1, [0.95, 0.4, 0.55]), (-0.15, 0.2, [1, 0.85, 0.3]), (0.05, -0.2, [0.9, 0.35, 0.3])]])
building('pretty_bush.png', 1, [], shrub(9, r=0.22, col=(0.3, 0.62, 0.3), berries=[1.0, 0.75, 0.85]))

# 텃밭: 흙밭 + 작물 3단계
GRID = [(x, z) for x in (-0.55, 0, 0.55) for z in (-0.55, 0, 0.55)]
building('patch_empty.png', 2, [dict(P('building_dirt', 1.9), mat=10)])
# 작물: Kenney Nature Kit (CC0) 작물 모델을 3x3 으로 심음 (단계마다 다른 모델)
DIRT = [dict(P('building_dirt', 1.9), mat=10)]
def crops(stage_models):
    out = []
    for i, (x, z) in enumerate(GRID):
        name, size = stage_models[i % len(stage_models)][:2]
        tint = stage_models[i % len(stage_models)][2] if len(stage_models[i % len(stage_models)]) > 2 else [1.1, 1.0, 0.45]
        out.append(P('kn:' + name, size, (x, z), rot=(i * 1.3) % 6.28, tint=tint))
    return out
STAGES = {
    'watermelon': [[('crops_leafsStageA', 0.32)], [('crops_leafsStageB', 0.42)], [('crop_melon', 0.46, [0.75, 1.05, 0.4])]],
    'pumpkin':    [[('crops_leafsStageA', 0.32)], [('crops_leafsStageB', 0.42)], [('crop_pumpkin', 0.46, [1.05, 0.95, 0.7])]],
    'corn':       [[('crops_cornStageA', 0.4)], [('crops_cornStageB', 0.45)], [('crops_cornStageD', 0.48)]],
    'wheat':      [[('crops_wheatStageA', 0.42, [1.0, 1.1, 0.5])], [('crops_wheatStageA', 0.52, [1.3, 1.15, 0.45])], [('crops_wheatStageB', 0.55, [1.6, 1.25, 0.45])]],
}
for crop, st in STAGES.items():
    for k in range(3):
        building(f'patch_{crop}_{k + 1}.png', 2, DIRT + crops(st[k]))

# ---------------- 나무·돌 ----------------
obstacle('tree_1.png', 1, [P('tree_single_B', 0.75)])
obstacle('tree_2.png', 1, [P('tree_single_A', 0.6)])
obstacle('tree_3.png', 1, [P('trees_B_small', 1.0)])
obstacle('tree_4.png', 1, [P('tree_single_B', 0.72, tint=[1.15, 1.2, 0.75])])
obstacle('tree_5.png', 1, [P('tree_pine_yellow_medium', 0.7)])
# 나무·덤불: Kenney Nature Kit (CC0) 모델 + 열매만 조금 얹음
def fruits(seed, n, r, h, col, rad=0.045):
    rnd = random.Random(seed); ex = []
    for _ in range(n):
        a = rnd.uniform(-0.6, 2.4); rr = r * rnd.uniform(0.75, 1.0)
        ex.append(dict(type='sphere', mat=9, r=rad, pos=[math.cos(a) * rr, h + rnd.uniform(-0.12, 0.12), math.sin(a) * rr], color=col))
    return ex
obstacle('apple_tree.png', 1, [P('kn:tree_oak', 0.85, rot=0.4, tint=[1.12, 1.0, 0.42])], fruits(11, 9, 0.3, 0.62, [0.9, 0.15, 0.12]))
obstacle('tree_6.png', 1, [P('kn:tree_default', 0.8, rot=1.1, tint=[1.05, 1.0, 0.45])])
obstacle('tree_7.png', 1, [P('kn:tree_detailed', 0.85, rot=2.0, tint=[1.2, 1.05, 0.4])])
obstacle('big_tree.png', 2, [P('kn:tree_oak', 1.8, rot=2.5, tint=[1.0, 0.95, 0.42]), P('kn:grass_large', 0.5, (0.6, 0.5), tint=[1.0, 1.0, 0.5])])
obstacle('stump.png', 1, [P('tree_single_B_cut', 0.45)])
obstacle('bush.png', 1, [P('kn:plant_bushLarge', 0.85, rot=0.5, tint=[1.05, 1.0, 0.45])])
obstacle('berry_bush.png', 1, [P('kn:plant_bushLarge', 0.9, rot=1.7, tint=[0.95, 0.95, 0.45])], fruits(7, 14, 0.36, 0.26, [0.78, 0.08, 0.28], rad=0.04))
obstacle('berry_bush_empty.png', 1, [P('kn:plant_bushLarge', 0.9, rot=1.7, tint=[1.0, 0.92, 0.42])])
obstacle('grass.png', 1, [P('waterplant_A', 0.45, (-0.1, 0)), P('waterplant_A', 0.35, (0.2, 0.15), rot=1.2)])
# 치워야 하는 '풀숲': 바닥 풀 장식과 확실히 구분되게 키 크고 빽빽한 풀 다발 + 노란 이삭 (6종)
def tall_grass(seed):
    """둥근 덤불처럼 빽빽한 키 큰 풀잎(끝이 뾰족하고 휘어짐) + 드문드문 흰·노란 꽃"""
    rnd = random.Random(seed)
    ex = [dict(type='sphere', r=0.27, pos=[0, 0.05, 0], color=[0.20, 0.40, 0.10], mat=4, detail=1, flat=True, sc=[1.15, 0.45, 1.15])]
    for k in range(rnd.randint(44, 56)):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0, 1) ** 0.6 * 0.26
        x, z = math.cos(a) * r, math.sin(a) * r
        h = rnd.uniform(0.30, 0.48) * (1.05 - r * 1.2)
        lean = rnd.uniform(0.25, 0.6) * (0.4 + r * 2.2)
        g = rnd.uniform(0.85, 1.15)
        base = [0.22 * g, 0.48 * g, 0.10 * g]
        tip = [0.52 * g, 0.80 * g, 0.24 * g] if rnd.random() < 0.8 else [0.80 * g, 0.80 * g, 0.30 * g]
        mx, mz = x + math.cos(a) * lean * h * 0.35, z + math.sin(a) * lean * h * 0.35
        tx, tz = x + math.cos(a) * lean * h, z + math.sin(a) * lean * h
        # 아래 마디 (굵고 진함) + 위 마디 (가늘어지며 밝고 더 휨)
        L1 = ((mx - x) ** 2 + (h * 0.55) ** 2 + (mz - z) ** 2) ** 0.5
        ex.append(pole(x, 0.0, z, mx, h * 0.55, mz, r=0.03, col=base, mat=6))
        d = pole(mx, h * 0.55, mz, tx, h, tz, r=0.03, col=tip, mat=6)
        d['r1'] = 0.0; d['r2'] = 0.03
        ex.append(d)
    for k in range(rnd.randint(2, 4)):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0.05, 0.2)
        col = rnd.choice([[1.0, 0.96, 0.86], [1.0, 0.86, 0.3], [0.95, 0.6, 0.8]])
        ex.append(dict(type='sphere', r=0.04, pos=[math.cos(a) * r, rnd.uniform(0.26, 0.36), math.sin(a) * r], color=col, mat=6, detail=1))
    return ex
# 치울 풀숲: Kenney 풀·꽃 모델(CC0)을 빽빽하게 모음 (바닥 풀 장식과 구분되게 키 크게)
def grass_clump(seed):
    rnd = random.Random(seed); parts = []
    for k in range(7):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0, 0.22)
        parts.append(P(rnd.choice(['kn:grass_large', 'kn:grass_leafsLarge', 'kn:grass_large']), rnd.uniform(0.5, 0.62),
                       (math.cos(a) * r, math.sin(a) * r), rot=rnd.uniform(0, 6.28), tint=[1.08, 1.0, 0.42]))
    for k in range(rnd.randint(1, 2)):
        a = rnd.uniform(0, 6.283)
        parts.append(P(rnd.choice(['kn:flower_yellowA', 'kn:flower_redA', 'kn:flower_purpleA']), 0.18, (math.cos(a) * 0.15, math.sin(a) * 0.15), rot=rnd.uniform(0, 6.28)))
    return parts
for i in range(1, 7):
    obstacle(f'grass_{i}.png', 1, grass_clump(700 + i))
obstacle('stone.png', 1, [P('rock_single_C', 0.6, tint=[1.08, 0.98, 0.86])])
obstacle('big_stone.png', 2, [P('rock_single_E', 1.5, tint=[1.08, 0.98, 0.86])])

# 시작 영토 명소: 동굴(바위 언덕에 어두운 입구), 잠보아의 부서진 집
def cave_mound():
    ex = [ball(0, 0.05, 0, 1.15, STONE, mat=3, detail=1, flat=True, sc=[1.05, 0.62, 1.0])]
    rnd = random.Random(31)
    for k in range(14):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0.45, 1.05)
        ex.append(ball(math.cos(a) * r, rnd.uniform(0.15, 0.55), math.sin(a) * r, rnd.uniform(0.22, 0.42),
                       [0.60 * rnd.uniform(0.9, 1.08), 0.55, 0.47], mat=3, detail=0, flat=True))
    # 이끼·풀
    for k in range(7):
        a = rnd.uniform(-2.6, 0.6); r = rnd.uniform(0.3, 0.9)
        ex.append(ball(math.cos(a) * r, 0.72 + rnd.uniform(-0.1, 0.05), math.sin(a) * r, rnd.uniform(0.12, 0.22), [0.30, 0.55, 0.18], mat=4, detail=1, flat=True, sc=[1.3, 0.5, 1.3]))
    # 입구 (카메라 쪽 앞면에 파인 검은 굴)
    ex.append(ball(0.62, 0.32, 0.62, 0.36, [0.05, 0.04, 0.04], mat=6, detail=2, sc=[1.0, 1.15, 0.55]))
    ex.append(ball(0.64, 0.30, 0.64, 0.30, [0.0, 0.0, 0.0], mat=6, detail=2, sc=[1.0, 1.1, 0.5]))
    for k in range(6):   # 입구 테두리 돌
        a = -0.2 + k * 0.62
        ex.append(ball(0.62 + math.cos(a) * 0.05 * (k % 2), 0.08 + math.sin(a * 0.8) * 0.55, 0.62, 0.11, STONE, mat=3, detail=0, flat=True))
    ex += campfire(1.15, 0.85, r=0.12, fire=False)
    return ex
building('cave.png', 3, [], cave_mound())
def ruin_hut():
    rnd = random.Random(77)
    ex = [cyl(0, 0.06, 0, 0.78, 0.84, 0.12, STONE, mat=3, seg=14)]
    # 부서진 말뚝 벽 (높이 들쭉날쭉, 군데군데 빔)
    for k in range(26):
        a = k / 26 * 6.283
        if 0.4 < a < 1.3: continue
        h = rnd.uniform(0.12, 0.55)
        ex.append(cyl(math.cos(a) * 0.66, 0.12 + h / 2, math.sin(a) * 0.66, 0.045, 0.05, h, STAKE, mat=1, seg=6))
    # 무너진 지붕 조각 (기울어진 초가)
    ex.append(cyl(-0.2, 0.38, -0.25, 0.04, 0.72, 0.55, THATCH_D, mat=2, seg=16, rot=[0.95, 0.4, 0.45]))
    ex += [log(0.55, 0.06, 0.25, 0.9, 0.06, yaw=0.8), log(0.2, 0.06, 0.7, 0.7, 0.05, yaw=2.1), log(-0.5, 0.18, 0.45, 0.8, 0.05, yaw=1.4, tilt=0.35)]
    ex += pot(0.95, -0.1) + sack(-0.85, 0.55)
    for k in range(5):
        a = rnd.uniform(0, 6.283)
        ex.append(ball(math.cos(a) * 0.95, 0.04, math.sin(a) * 0.95, rnd.uniform(0.06, 0.1), STONE, mat=3, detail=0, flat=True))
    return ex
building('jamboa_ruin.png', 3, [], ruin_hut())

# ---- 퀘스트 물건: 상자·머로드·잠보아의 집·아주 큰 바위·비행기·금맥·머로드 오두막·닭 둥지·벤치·모닥불
def chest_obj():
    ex = [box(0, 0.11, 0, 0.42, 0.22, 0.3, STAKE, mat=1, yaw=0.3),
          cyl(0, 0.22, 0, 0.15, 0.15, 0.42, [0.58, 0.38, 0.2], mat=1, seg=12, rot=[0, 0.3, PI / 2], sc=[1, 1, 0.68]),
          box(0, 0.16, 0, 0.44, 0.04, 0.32, [0.55, 0.5, 0.42], mat=6, yaw=0.3),
          box(0.0, 0.12, 0.0, 0.05, 0.25, 0.33, [0.55, 0.5, 0.42], mat=6, yaw=0.3),
          box(0.06, 0.16, 0.16, 0.07, 0.08, 0.03, YELLOW, mat=6, yaw=0.3)]
    ex.append(ball(-0.2, 0.03, 0.18, 0.09, [0.3, 0.55, 0.18], mat=4, detail=1, flat=True, sc=[1.4, 0.6, 1]))
    return ex
# 상자: Kenney 해적 키트 상자 (CC0)
obstacle('chest.png', 1, [P('market:chest', 0.62, rot=0.5, tint=[1.05, 0.95, 0.85])], [ball(-0.25, 0.03, 0.2, 0.09, [0.3, 0.55, 0.18], mat=4, detail=1, flat=True, sc=[1.4, 0.6, 1])])
obstacle('chest_jamboa.png', 1, [P('market:chest', 0.62, rot=-0.3, tint=[0.95, 0.88, 0.8])], [])
def murlod():
    FUR = [0.30, 0.30, 0.40]; SK = [0.55, 0.62, 0.55]
    ex = [ball(0, 0.2, 0, 0.16, FUR, mat=4, detail=1, flat=True, sc=[1, 1.15, 0.9]),
          ball(0.03, 0.42, 0.03, 0.12, SK, mat=6, detail=2),
          cyl(-0.1, 0.5, -0.04, 0.0, 0.05, 0.16, SK, mat=6, seg=6, rot=[0, 0, 1.0]),
          cyl(0.13, 0.5, 0.1, 0.0, 0.05, 0.16, SK, mat=6, seg=6, rot=[0, 0, -1.0]),
          ball(0.1, 0.45, 0.12, 0.03, [0.95, 0.2, 0.1], mat=6), ball(0.13, 0.45, 0.07, 0.03, [0.95, 0.2, 0.1], mat=6),
          ball(0.12, 0.38, 0.13, 0.04, [0.2, 0.15, 0.12], mat=6, sc=[1, 0.6, 1]),
          cyl(-0.07, 0.06, 0.02, 0.05, 0.05, 0.12, FUR, mat=4), cyl(0.07, 0.06, 0.04, 0.05, 0.05, 0.12, FUR, mat=4),
          pole(0.2, 0.15, 0.05, 0.3, 0.45, 0.1, r=0.03, col=WOOD), ball(0.31, 0.48, 0.1, 0.06, WOOD, mat=14, detail=1, flat=True)]
    return ex
# 머로드: Quaternius Cute Animated Monsters 'GreenDemon' (CC0)
obstacle('murlod.png', 1, [dict(P('qm:GreenDemon', 0.62, rot=PI / 2), anim='Idle', t=0.2)])
building('../obstacles/jamboa_house.png', 3, [], round_hut(-0.1, -0.1, 0.78, 0.6, 1.15, 1.0, wall='clay', seed=41, base=True)
         + pot(0.95, 0.2) + sack(0.3, 1.0) + drying_rack(1.0, -0.5, yaw=1.0) + totem(-1.0, 0.75, 0.9, seed=41))
building('../obstacles/huge_stone.png', 3, [P('rock_single_E', 2.4, tint=[1.08, 0.98, 0.86]), P('rock_single_C', 1.0, (0.9, 0.7), tint=[1.08, 0.98, 0.86], rot=1.3),
                                         P('rock_single_A', 0.8, (-0.8, 0.85), tint=[1.08, 0.98, 0.86])])
def airplane():
    MET = [0.72, 0.72, 0.68]; RUST = [0.66, 0.40, 0.25]; GRN = [0.42, 0.52, 0.32]
    ex = [cyl(0, 0.35, 0, 0.26, 0.16, 1.9, GRN, mat=6, seg=14, rot=[0.12, 0.6, PI / 2 - 0.18]),
          box(0.05, 0.38, 0.1, 0.6, 0.06, 2.4, MET, mat=6, yaw=0.6),
          box(-0.75, 0.62, -0.45, 0.06, 0.45, 0.32, GRN, mat=6, yaw=0.6),
          box(-0.75, 0.55, -0.45, 0.5, 0.05, 0.75, MET, mat=6, yaw=0.6),
          cyl(0.8, 0.28, 0.55, 0.1, 0.18, 0.2, RUST, mat=6, seg=10, rot=[0, 0.6, PI / 2]),
          box(0.88, 0.3, 0.62, 0.05, 0.75, 0.07, [0.3, 0.25, 0.2], mat=6, yaw=0.6, rot=[0.5, 0.6, 0.3]),
          ball(0.35, 0.58, 0.22, 0.15, [0.6, 0.8, 0.9], mat=6, sc=[1.4, 0.7, 1.0])]
    rnd = random.Random(5)
    for k in range(9):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0.6, 1.2)
        ex.append(ball(math.cos(a) * r, 0.05, math.sin(a) * r, rnd.uniform(0.1, 0.2), [0.30, 0.55, 0.18], mat=4, detail=1, flat=True, sc=[1.3, 0.6, 1.3]))
    ex.append(log(-0.6, 0.06, 0.8, 0.9, 0.05, yaw=2.4))
    return ex
building('../obstacles/airplane.png', 3, [], airplane())
def gold_vein():
    ex = [ball(0, 0.15, 0, 0.3, STONE, mat=3, detail=1, flat=True, sc=[1.1, 0.75, 1.0]),
          ball(-0.18, 0.1, 0.15, 0.17, [0.58, 0.54, 0.48], mat=3, detail=0, flat=True)]
    rnd = random.Random(9)
    for k in range(9):
        a = rnd.uniform(-0.4, 2.2); h = rnd.uniform(0.08, 0.36)
        ex.append(ball(math.cos(a) * 0.28, h, math.sin(a) * 0.28, rnd.uniform(0.035, 0.06), [1.0, 0.8, 0.2], mat=6, detail=1, flat=True))
    return ex
obstacle('gold_vein.png', 1, [P('kn:rock_tallA', 0.7, rot=0.6, tint=[1.15, 1.08, 0.95])], [e for e in gold_vein()[2:]])
building('../obstacles/murlod_hut.png', 2, [P('ks:tent-canvas', 1.5, rot=PI / 4 + 0.3, tint=[0.62, 0.55, 0.75]), P('ks:campfire-pit', 0.5, (0.75, 0.6)), P('kn:log_stack', 0.55, (-0.75, 0.6), rot=0.7)])
def chicken_lair_parts():
    # 수탉: OpenGameArt 'Rooster (Animated)' by Čestmír Dammer (CC0), 둥지 주변은 Kenney 통나무·풀 (CC0)
    return [dict(P('oga:rooster', 1.35, (-0.05, -0.05), rot=PI / 2, tint=[1.4, 1.25, 1.1]), anim='Idle', t=0.3),
            P('kn:log_large', 0.9, (-0.75, 0.35), rot=0.4), P('kn:log', 0.7, (0.4, -0.8), rot=1.9),
            P('kn:grass_large', 0.45, (0.75, 0.55), tint=[1.05, 1.0, 0.45]), P('kn:grass_leafsLarge', 0.4, (-0.6, -0.7), tint=[1.05, 1.0, 0.45])]
def chicken_nest():
    return [cyl(0, 0.07, 0, 0.78, 0.85, 0.14, THATCH_D, mat=2, seg=18), ring(0, 0.16, 0, 0.66, 0.12, THATCH, mat=2)]
building('chicken_lair.png', 2, chicken_lair_parts(), chicken_nest())
building('bench.png', 1, [], [cyl(0.18, 0.06, -0.18, 0.07, 0.08, 0.12, BARK, mat=14), cyl(-0.18, 0.06, 0.18, 0.07, 0.08, 0.12, BARK, mat=14), box(0, 0.15, 0, 0.18, 0.05, 0.7, STAKE, mat=1, yaw=-PI / 4)])
building('bonfire.png', 1, [P('kn:campfire_logs', 0.6)], [dict(type='sphere', mat=6, r=0.09, pos=[0, 0.2, 0], color=[1.0, 0.6, 0.15], sc=[1, 1.8, 1]), dict(type='sphere', mat=6, r=0.05, pos=[0, 0.3, 0], color=[1.0, 0.9, 0.4], sc=[1, 1.8, 1])])

# 열린 땅 경계 표시 (세틀러처럼 작은 말뚝 + 돌) — KayKit post / fence_seperate / rock
def border_post(seed, band):
    rnd = random.Random(seed)
    ex = [cyl(0, 0.22, 0, 0.045, 0.055, 0.44, STAKE, mat=14, seg=7),
          cyl(0, 0.48, 0, 0.0, 0.048, 0.1, STAKE, mat=14, seg=7),
          cyl(0, 0.33, 0, 0.058, 0.058, 0.05, band, mat=6, seg=10),
          cyl(0, 0.27, 0, 0.058, 0.058, 0.025, WHITE, mat=6, seg=10)]
    for k in range(5):
        a = k * 1.26 + rnd.uniform(-0.3, 0.3)
        ex.append(ball(math.cos(a) * 0.1, 0.03, math.sin(a) * 0.1, rnd.uniform(0.035, 0.055), STONE, mat=3, detail=0, flat=True))
    ex.append(ball(0.04, 0.02, 0.09, 0.05, [0.32, 0.56, 0.18], mat=4, detail=1, flat=True, sc=[1.4, 0.5, 1.0]))
    return ex
free('terrain/border_1.png', (200, 330), [], extras=border_post(1, RED))
free('terrain/border_2.png', (200, 330), [], extras=border_post(2, YELLOW))
# 바위 언덕용 바위 (갈색으로)
for i, n in enumerate(['rock_single_A', 'rock_single_B', 'rock_single_C', 'rock_single_D', 'rock_single_E', 'mountain_A'], 1):
    free(f'terrain/rock_{i}.png', (320, 320), [P(n, 1.0, tint=[1.12, 0.95, 0.78])])
# 바닥 장식 돌멩이 (상호작용 없음)
W_ = [1.3, 1.22, 1.08]
for i, parts in enumerate([[P('rock_single_A', 0.5, tint=W_)],
                           [P('rock_single_A', 0.42, tint=W_, rot=1.3), P('rock_single_B', 0.24, (0.32, 0.18), tint=W_)],
                           [P('rock_single_B', 0.4, tint=W_), P('rock_single_A', 0.22, (-0.3, 0.2), tint=W_, rot=2.0)],
                           [P('rock_single_E', 0.55, tint=W_, scale=1.0)]], 1):
    free(f'terrain/decal_stone_{i}.png', (220, 170), parts)
# 잠긴 땅을 덮는 뭉게구름 (구 여러 개를 뭉쳐 3D로 렌더 — 위는 밝고 아래는 푸른 그늘)
CLOUD_LIGHT = dict(dir=[-2.5, 8, 3.5], sky=0xffffff, ground=0x6f86bc, hemi=1.55, sunI=2.2, sun=0xfff3e2, fill=0.2)
for i in range(1, 9):
    rnd_ = random.Random(500 + i)
    blobs = []
    base = []
    for k in range(rnd_.randint(4, 6)):
        a_ = rnd_.uniform(0, 6.283); rr = rnd_.uniform(0, 0.75)
        r = rnd_.uniform(0.34, 0.5) * (1.1 - rr * 0.3)
        base.append((math.cos(a_) * rr * 1.15, r * 0.45 + rnd_.uniform(0, 0.15), math.sin(a_) * rr * 0.75, r))
    for (x, y, z, r) in base:
        blobs.append(dict(type='sphere', mat=9, detail=4, r=r, pos=[x, y, z], color=[0.96, 0.97, 1.0]))
    # 겉에 작은 뭉게 덩어리를 잔뜩 (꽃양배추처럼)
    for k in range(rnd_.randint(34, 50)):
        x, y, z, r = rnd_.choice(base)
        th = rnd_.uniform(0, 6.283); ph = rnd_.uniform(-0.15, 1.35)
        d = (math.cos(th) * math.cos(ph), math.sin(ph), math.sin(th) * math.cos(ph))
        rs = r * rnd_.uniform(0.28, 0.55)
        blobs.append(dict(type='sphere', mat=9, detail=3, r=rs, pos=[x + d[0] * r * 0.92, y + d[1] * r * 0.92, z + d[2] * r * 0.92], color=[0.97, 0.98, 1.0]))
    free(f'fog/puff_{i}.png', (420, 300), [], shadow=False, light=CLOUD_LIGHT, extras=blobs)
# 구름
for i, (n, rot) in enumerate([('cloud_big', 0), ('cloud_small', 0), ('cloud_big', 2.2)], 1):
    free(f'cloud_{i}.png', (512, 340), [P(n, 1.0, rot=rot)], shadow=False, light=dict(dir=[-2, 10, 4], hemi=1.6))

# ===== 건물: Quaternius Ultimate Fantasy RTS (CC0) '첫 시대' 나무 건물로 교체 (단계별 모델이 있어 레벨에 맞춤)
def RT(name, foot, pos=(0, 0), rot=PI / 4, **kw):
    return P('rts:' + name, foot, pos, rot=rot, **kw)
for lv, nm in enumerate(['Houses_FirstAge_1_Level1', 'Houses_FirstAge_1_Level2', 'Houses_FirstAge_1_Level3', 'Houses_FirstAge_1_Level3'], 1):
    building(f'hut_{lv}.png', 2, [RT(nm, 1.75)], ([] if lv < 4 else pot(0.8, 0.55) + sack(0.55, 0.85)))
for lv, nm in enumerate(['Houses_FirstAge_2_Level1', 'Houses_FirstAge_2_Level2', 'Houses_FirstAge_2_Level3', 'Houses_FirstAge_2_Level3'], 1):
    building(f'nice_hut_{lv}.png', 2, [RT(nm, 1.8)], ([] if lv < 4 else [] + drum(0.8, 0.6)))
building('house.png', 2, [RT('Houses_FirstAge_3_Level3', 1.85)])
# 본관: 큰 집 + 둘레 장식이 레벨마다 늘어남 (마을 한가운데 족장 집)
MAIN = ['Houses_FirstAge_2_Level1', 'Houses_FirstAge_2_Level2', 'Houses_FirstAge_2_Level3', 'Houses_FirstAge_2_Level3', 'Houses_FirstAge_2_Level3']
for lv, nm in enumerate(MAIN, 1):
    parts = [RT(nm, 3.0, (-0.25, -0.25))]
    if lv >= 2: parts.append(RT('Logs', 0.9, (1.3, 1.2), rot=0.3))
    if lv >= 3: parts.append(RT('Barrel', 0.35, (-1.45, 1.3)))
    if lv >= 4: parts.append(RT('Crate_Stack2', 0.6, (1.45, -1.2)))
    if lv >= 5: parts.append(RT('Houses_FirstAge_1_Level3', 1.4, (-1.3, 1.0), rot=PI / 4 + PI / 2))
    building(f'main_{lv}.png', 4, parts, totem(1.5, -0.2, 1.0 + lv * 0.08, seed=lv) + (campfire(0.9, 1.6) if lv >= 3 else []))
for lv, nm in enumerate(['Storage_FirstAge_Level1', 'Storage_FirstAge_Level2', 'Storage_FirstAge_Leve3', 'Storage_FirstAge_Leve3', 'Storage_FirstAge_Leve3', 'Storage_FirstAge_Leve3', 'Storage_FirstAge_Leve3'], 1):
    extra = [RT('Crate_Stack2', 0.6, (1.1, 1.1))] if lv >= 4 else []
    extra += [RT('Barrel', 0.35, (-1.15, 1.15))] if lv >= 5 else []
    extra += [RT('Crate_Big_Stack2', 0.7, (1.15, -1.1))] if lv >= 6 else []
    building(f'warehouse_{lv}.png', 3, [RT(nm, 2.6)] + extra)
for lv, nm in enumerate(['Market_FirstAge_Level1', 'Market_FirstAge_Level2', 'Market_FirstAge_Level3', 'Market_FirstAge_Level3'], 1):
    building(f'ancient_bar_{lv}.png', 2, [RT(nm, 1.85)] + ([RT('Barrel', 0.3, (0.8, 0.8))] if lv == 4 else []))
for lv in range(1, 5):
    building(f'forester_{lv}.png', 2, [RT('Houses_FirstAge_3_Level1', 1.3, (-0.25, -0.25)), RT('Logs', 0.8 + lv * 0.08, (0.55, 0.6), rot=0.2)]
             + ([RT('Logs', 0.7, (0.75, -0.25), rot=1.4)] if lv >= 3 else []), stump_axe(-0.7, 0.7))
building('quarry.png', 3, [RT('Mine', 2.6)])
building('cafeteria.png', 2, [RT('Market_FirstAge_Level2', 1.85, rot=PI / 4 + PI / 2)])
obstacle('gold_vein.png', 1, [RT('Resource_Gold_1', 0.85, rot=0.5)])

# 같은 그림을 두 번 정의하면 나중 것만
_seen = {}
for _j in JOBS:
    _seen[_j['out']] = _j
JOBS[:] = list(_seen.values())
if ONLY:
    JOBS[:] = [j for j in JOBS if ONLY in j['out']]
for k, j in enumerate(JOBS):
    j['tmp'] = f'{TMP}/o{k}.png'
jf = TMP + '/obj_jobs.json'
json.dump([dict(out=j['tmp'], spec=j['spec']) for j in JOBS], open(jf, 'w'))
subprocess.run(['node', os.path.join(HERE, 'render.js'), jf], check=True, env=dict(os.environ, ROOT=ROOT))
for j in JOBS:
    dst = os.path.join(SPR, j['out'])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = finish(j['tmp'], j['size'], out=dst, ow=0 if ('cloud' in dst or '/fog/' in dst) else 1)
    a = np.asarray(im.getchannel('A'))
    rows = np.where(a.max(1) > 8)[0]
    if j.get('trim'):
        cols = np.where(a.max(0) > 8)[0]
        im = im.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1))
    elif len(rows):
        im = im.crop((0, max(0, rows[0] - 4), im.width, im.height))   # 위쪽 빈칸만 잘라냄 (아래 기준점 유지)
    if '/fog/' in dst:
        # 구름은 경계가 칼같지 않게 부드럽게 (구 이음매를 흐리게)
        from PIL import ImageFilter
        rgb = im.convert('RGB').filter(ImageFilter.GaussianBlur(2.6))
        al = im.getchannel('A').filter(ImageFilter.GaussianBlur(1.4))
        im = Image.merge('RGBA', (*rgb.split(), al))
    im.save(dst)
print('objects3d done', len(JOBS))
