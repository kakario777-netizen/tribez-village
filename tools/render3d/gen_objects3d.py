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


# ---------------- 건물 ----------------
# 오두막: 천막 → 작은 집 → 살림 늘어난 집
building('hut_1.png', 2, [P('building_home_A', 1.45, tex=HIDE), P('sack', 0.4, (0.7, 0.6))])
building('hut_2.png', 2, [P('building_home_A', 1.75)])
building('hut_3.png', 2, [P('building_home_A', 1.75), P('barrel', 0.32, (0.75, 0.55)), P('crate_A_small', 0.3, (0.55, 0.8))])
building('hut_4.png', 2, [P('building_home_B', 1.85), P('barrel', 0.3, (0.8, 0.6)), P('sack', 0.35, (-0.75, 0.75))])
for i, extra in enumerate([[], [P('barrel', 0.3, (0.8, 0.6))], [P('barrel', 0.3, (0.8, 0.6)), P('crate_open', 0.32, (-0.75, 0.75))],
                           [P('barrel', 0.3, (0.8, 0.6)), P('crate_open', 0.32, (-0.75, 0.75)), P('flag_red', 0.25, (0.8, -0.7))]]):
    building(f'nice_hut_{i + 1}.png', 2, [P('building_home_B', 1.8, tex=CLAY)] + extra)
building('forester_1.png', 2, [P('building_lumbermill', 1.7)])
building('forester_2.png', 2, [P('building_lumbermill', 1.7), P('resource_lumber', 0.5, (0.65, 0.65))])
building('forester_3.png', 2, [P('building_lumbermill', 1.7), P('resource_lumber', 0.5, (0.65, 0.65)), P('tree_single_A_cut', 0.25, (-0.8, 0.7))])
building('forester_4.png', 2, [P('building_lumbermill', 1.8), P('resource_lumber', 0.55, (0.65, 0.65)), P('resource_lumber', 0.5, (-0.65, 0.75), rot=1.57), P('tree_single_A_cut', 0.25, (0.85, -0.6))])
bar = [P('building_tavern', 1.7, tex=CLAY)]
building('ancient_bar_1.png', 2, bar)
building('ancient_bar_2.png', 2, bar + [P('barrel', 0.3, (0.8, 0.6))])
building('ancient_bar_3.png', 2, bar + [P('barrel', 0.3, (0.8, 0.6)), P('crate_long_C', 0.5, (-0.6, 0.8))])
building('ancient_bar_4.png', 2, bar + [P('barrel', 0.3, (0.8, 0.6)), P('crate_long_C', 0.5, (-0.6, 0.8)), P('flag_yellow', 0.25, (0.85, -0.75))])
props = [P('crate_A_big', 0.45, (1.2, 0.9)), P('barrel', 0.38, (-1.1, 1.15)), P('crate_long_A', 0.6, (0.4, 1.25)), P('sack', 0.45, (1.25, -0.2)),
         P('crate_B_small', 0.38, (-1.25, 0.3)), P('resource_stone', 0.5, (1.2, -1.0))]
for lv in range(1, 8):
    building(f'warehouse_{lv}.png', 3, [P('building_market', 2.6 if lv < 4 else 2.75)] + props[:lv - 1])
main = {1: [P('building_home_B', 3.0), P('tent', 0.9, (1.4, 1.2), tex=HIDE)],
        2: [P('building_barracks', 3.3, tex=CLAY)],
        3: [P('building_barracks', 3.3, tex=CLAY), P('flag_red', 0.35, (1.6, 1.5)), P('flag_red', 0.35, (-1.6, 1.5))],
        4: [P('building_church', 3.4, tex=CLAY), P('flag_red', 0.35, (1.7, 1.6))],
        5: [P('building_castle', 3.7, tex=CLAY)]}
for lv, parts in main.items():
    building(f'main_{lv}.png', 4, parts)
building('cauldron.png', 1, [P('bucket_water', 0.62, tint=[0.42, 0.42, 0.46])],
         [dict(type='box', size=[0.7, 0.08, 0.12], pos=[0, 0.04, 0.25], color=[0.45, 0.3, 0.18]),
          dict(type='box', size=[0.12, 0.08, 0.7], pos=[0.25, 0.04, 0], color=[0.42, 0.28, 0.16])])
building('cafeteria.png', 2, [P('tent', 1.4, tex=CLAY), P('crate_long_A', 0.55, (0.6, 0.7)), P('crate_long_B', 0.55, (-0.6, 0.75)), P('barrel', 0.3, (0.85, -0.3))])
for b in ['hut', 'nice_hut', 'forester', 'ancient_bar', 'cafeteria']:
    building(f'{b}_build.png', 2, [P('building_stage_B', 1.8)])
building('main_build.png', 4, [P('building_stage_C', 3.4)])
building('warehouse_build.png', 3, [P('building_scaffolding', 2.6)])
# 아직 구현 안 된 건물도 미리 그림
building('house.png', 2, [P('building_home_A', 1.8, tex=CLAY), P('barrel', 0.3, (0.8, 0.6))])
building('quarry.png', 2, [P('building_mine', 1.8)])
building('lumber_mill.png', 3, [P('building_lumbermill', 2.6), P('resource_lumber', 0.7, (1.0, 1.0))])
building('trading_post.png', 2, [P('building_market', 1.8, tex=CLAY)])
building('shaman_shop.png', 2, [P('building_tower_B', 1.3, tex=CLAY), P('sack', 0.35, (0.75, 0.75))])
building('theater.png', 3, [P('building_archeryrange', 2.6, tex=CLAY)])
building('pig_farm.png', 3, [P('building_windmill', 2.4), P('fence_wood_straight', 1.2, (0.6, 1.2))])
building('flowerbed.png', 1, [P('waterplant_C', 0.6)], [dict(sph(x, z, 0.06, c, 0.25), mat=9) for x, z, c in [(0.2, 0.1, [0.95, 0.4, 0.55]), (-0.15, 0.2, [1, 0.85, 0.3]), (0.05, -0.2, [0.9, 0.35, 0.3])]])
building('pretty_bush.png', 1, [], shrub(9, r=0.22, col=(0.3, 0.62, 0.3), berries=[1.0, 0.75, 0.85]))

# 텃밭: 흙밭 + 작물 3단계
GRID = [(x, z) for x in (-0.55, 0, 0.55) for z in (-0.55, 0, 0.55)]
building('patch_empty.png', 2, [dict(P('building_dirt', 1.9), mat=10)])
CROPS = {'watermelon': ([0.3, 0.6, 0.22], 0.14), 'pumpkin': ([0.96, 0.55, 0.12], 0.13), 'corn': ([0.98, 0.82, 0.25], 0), 'wheat': ([0.9, 0.75, 0.3], 0)}
for crop, (col, r) in CROPS.items():
    building(f'patch_{crop}_1.png', 2, [dict(P('building_dirt', 1.9), mat=10)], [sph(x, z, 0.07, [0.35, 0.7, 0.25], 0.12) for x, z in GRID])
    if crop == 'wheat':
        building(f'patch_{crop}_2.png', 2, [dict(P('building_dirt', 1.9), mat=10), P('building_grain', 1.6, tint=[0.6, 1.0, 0.5], scale=0.9)])
        building(f'patch_{crop}_3.png', 2, [dict(P('building_dirt', 1.9), mat=10), P('building_grain', 1.75)])
        continue
    if crop == 'corn':
        stalk = lambda h, top: [dict(type='box', size=[0.1, h, 0.1], pos=[x, 0.1 + h / 2, z], color=[0.35, 0.65, 0.25]) for x, z in GRID] + \
            ([dict(type='box', mat=7, size=[0.13, 0.22, 0.13], pos=[x + 0.07, 0.1 + h * 0.7, z], color=col) for x, z in GRID] if top else [])
        building(f'patch_{crop}_2.png', 2, [dict(P('building_dirt', 1.9), mat=10)], stalk(0.35, False))
        building(f'patch_{crop}_3.png', 2, [dict(P('building_dirt', 1.9), mat=10)], stalk(0.6, True))
        continue
    building(f'patch_{crop}_2.png', 2, [dict(P('building_dirt', 1.9), mat=10)], [sph(x, z, 0.12, [0.32, 0.62, 0.22], 0.16) for x, z in GRID])
    building(f'patch_{crop}_3.png', 2, [dict(P('building_dirt', 1.9), mat=10)], [sph(x, z, 0.12, [0.32, 0.62, 0.22], 0.14) for x, z in GRID] +
             [dict(sph(x + 0.1, z + 0.1, r, col, 0.1 + r), mat=6) for x, z in GRID])

# ---------------- 나무·돌 ----------------
obstacle('tree_1.png', 1, [P('tree_single_B', 0.75)])
obstacle('tree_2.png', 1, [P('tree_single_A', 0.6)])
obstacle('tree_3.png', 1, [P('trees_B_small', 1.0)])
obstacle('tree_4.png', 1, [P('tree_single_B', 0.72, tint=[1.15, 1.2, 0.75])])
obstacle('tree_5.png', 1, [P('tree_pine_yellow_medium', 0.7)])
obstacle('apple_tree.png', 1, [], leafy(11, fruit=[0.9, 0.15, 0.12]))
obstacle('tree_6.png', 1, [], leafy(21))
obstacle('tree_7.png', 1, [], leafy(33, h=0.6, r=0.36, col=(0.46, 0.66, 0.22)))
obstacle('big_tree.png', 2, [], leafy(44, h=1.0, r=0.62, col=(0.33, 0.58, 0.2)))
obstacle('stump.png', 1, [P('tree_single_B_cut', 0.45)])
obstacle('bush.png', 1, [], shrub(5))
obstacle('berry_bush.png', 1, [], shrub(7, berries=[0.72, 0.1, 0.3]))
obstacle('berry_bush_empty.png', 1, [], shrub(7, col=(0.4, 0.55, 0.24)))
obstacle('grass.png', 1, [P('waterplant_A', 0.45, (-0.1, 0)), P('waterplant_A', 0.35, (0.2, 0.15), rot=1.2)])
obstacle('stone.png', 1, [P('rock_single_C', 0.6, tint=[1.08, 0.98, 0.86])])
obstacle('big_stone.png', 2, [P('rock_single_E', 1.5, tint=[1.08, 0.98, 0.86])])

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
