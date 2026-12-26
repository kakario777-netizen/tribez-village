#!/usr/bin/env python3
"""화풍 통일: 픽셀랩으로 다시 그린 장애물·꽃·숲, 그리고 매끈하던 건물·장식을 같은 도트 크기로"""
import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
D = 'godot/assets/sprites2d/'
PICK = {'obstacles/bush': 'bush_a', 'obstacles/berry_bush': 'berry_bush_b', 'obstacles/berry_bush_empty': 'bush_b', 'obstacles/stump': 'stump_a', 'obstacles/grass': 'grass_b',
        'obstacles/chest': 'chest_a', 'obstacles/chest_jamboa': 'chest_jamboa_a', 'obstacles/jamboa_ruin': 'jamboa_ruin_a',
        'obstacles/airplane': 'airplane_a', 'obstacles/murlod_hut': 'murlod_hut_a', 'deco/flowers_1': 'flowers_1_b', 'deco/flowers_2': 'flowers_2_a',
        'deco/flowers_3': 'flowers_3_a', 'deco/forest_clump_1': 'forest_clump_1_a', 'deco/forest_clump_2': 'forest_clump_2_a', 'deco/forest_clump_3': 'forest_clump_3_a'}
PICK2 = {'obstacles/tree_1': 's4_tree_1_a', 'obstacles/tree_2': 's4_tree_2_a', 'obstacles/tree_3': 's4_tree_3_a', 'obstacles/tree_4': 's4_tree_3_b',
         'obstacles/tree_5': 's4_tree_5_a', 'obstacles/tree_6': 's2_tree_6_b', 'obstacles/apple_tree': 's4_apple_tree_a', 
         'deco/lily_1': 's3_lily_1b', 'deco/lily_2': 's3_lily_2a', 'deco/lily_3': 's3_lily_1a', 'deco/reed_1': 's3_reed_a', 'deco/reed_2': 's3_reed_b'}
PICK = {k: 's1_' + v for k, v in PICK.items()} | PICK2
def calm(a, s=.97, top=212):
    """형광 연두를 눌러 풀밭·건물과 어울리게: 초록 점만 채도와 가장 밝은 값을 낮춤"""
    c = a[..., :3].astype(float); g = (c[..., 1] >= c[..., 0] - 6) & (c[..., 1] > c[..., 2] + 14)
    c[..., 0] *= .84; c[..., 1] *= .95; l = c.mean(-1, keepdims=True); n = l + (c - l) * s     # 노란 기를 빼서 잎다운 초록으로
    mx = n.max(-1, keepdims=True); n *= np.where(mx > 150, (150 + (mx - 150) * (top - 150) / 105) / np.maximum(mx, 1), 1)
    a[g, :3] = np.clip(n, 0, 255)[g].astype('uint8')
for k, v in PICK.items():
    im = Image.open(glob.glob(f'pixellab/out/{v}/*.png')[0]).convert('RGBA'); a = np.array(im); a[a[..., 3] < 128] = 0; a[a[..., 3] > 0, 3] = 255
    if any(q in k for q in ('tree', 'bush', 'grass', 'clump')): calm(a)
    im = Image.fromarray(a); im.crop(im.getbbox()).save(D + k + '.png')
# 본부·집·나무집·공사장·장식: 입체 밑그림(tools/iso_guide)을 고정하고 픽셀랩으로 새로 뽑은 그림 (코드로 줄인 그림 안 씀)
from scipy import ndimage
def clean(n, keep=.02):
    """투명/불투명만 남기고, 떨어져 있는 자잘한 점·글자 자국 제거. 모양은 그대로"""
    a = np.array(Image.open(glob.glob(f'pixellab/out/{n}/*.png')[0]).convert('RGBA')); a[a[..., 3] < 128] = 0; a[a[..., 3] > 0, 3] = 255
    lb, k = ndimage.label(a[..., 3] > 0, np.ones((3, 3))); c = np.bincount(lb.ravel()); c[0] = 0
    a[(c < c.max() * keep)[lb]] = 0
    return Image.fromarray(a)
for n, lv in (('main', 5), ('hut', 4), ('nice_hut', 4), ('house', 5), ('forester', 4)):
    for i in range(1, lv + 1):
        im = clean(f'v_{n}_{i}_a'); m = round(im.width * 4 / 512); b = im.getbbox(); im = im.crop((m, b[1], im.width - m, b[3])); im.save(f'{D}buildings/{n}_{i}.png')
        if i == 1: im.save(f'{D}buildings/{n}.png')
for i in (2, 3, 4):
    im = clean(f'v_construction_{i}_a'); m = round(im.width * 4 / 512); b = im.getbbox(); im.crop((m, b[1], im.width - m, b[3])).save(f'{D}buildings/construction_{i}.png')
for n, v in (('bench', 's2_bench_a'), ('bonfire', 's2_bonfire_b'), ('cauldron', 's2_cauldron_b'), ('flowerbed', 'u_flowerbed_b'), ('pretty_bush', 'u_pretty_bush_a')):
    im = clean(v); x0, y0, x1, y1 = im.getbbox(); r = max(64 - x0, x1 - 64, 56); im.crop((64 - r, y0, 64 + r, y1)).save(f'{D}buildings/{n}.png')
for n, v in (('deco/mushrooms', 'u_mushrooms_a'), ('terrain/border_1', 'u_border_1_b'), ('terrain/border_2', 'u_border_2_a'), ('obstacles/big_tree', 'u_big_tree_a')):
    im = clean(v); im.crop(im.getbbox()).save(f'{D}{n}.png')
# 바위: 큰 면의 자연석 + 군데군데 풀 낀 바위 (선 적게, 네모반듯하지 않게)
def leafgreen(im, skip=None):
    """형광 연두 잎을 마을 나무 잎 색으로 (돌은 그대로)"""
    a = np.array(im); c = a[..., :3].astype(float); g = (c[..., 1] - c[..., 2] > .5 * c[..., 1] + 12) & (c[..., 1] >= c[..., 0] - 12) & (a[..., 3] > 0)   # 잎처럼 진한 초록만 (크림색 돌·모래 제외)
    if skip: g[skip[1]:skip[3], skip[0]:skip[2]] = False
    y = c[..., 1:2] / 215.; n = np.concatenate([y ** 1.35 * 128, y ** 1.05 * 178, y ** 1.3 * 58], -1); a[g, :3] = np.clip(n, 0, 255)[g].astype('uint8'); return Image.fromarray(a)
for n, v in (('obstacles/big_stone', 'v2_big_stone_a'), ('obstacles/huge_stone', 'v3_huge_stone_a'), ('obstacles/stone', 'w_stone_a'), ('obstacles/gold_vein', 'v9_gold_vein_a'),
             ('deco/boulder_1', 'v7_boulder_1_a'), ('deco/boulder_2', 'v6_boulder_4_a'), ('deco/boulder_3', 'v7_boulder_3_a'),
             ('deco/boulder_4', 'v7_boulder_2_a'), ('deco/boulder_5', 'w_stone_a'), ('deco/boulder_6', 'v7_boulder_6_a'),
             ('deco/crag_1', 'v2_crag_1_a'), ('deco/crag_2', 'v6_crag_2_b'), ('deco/crag_3', 'v3_crag_3_a'), ('deco/crag_4', 'v6_crag_3_b')):
    im = clean(v); im = im if v[:3] in ('v6_', 'v7_', 'v9_') else leafgreen(im); im.crop(im.getbbox()).save(f'{D}{n}.png')
def tile(v, dst, fix=lambda q: q):   # 마름모 바닥까지 있는 그림: 바닥 폭에 맞춰 좌우 여백만 자름
    im = fix(clean(v)); m = round(im.width * 4 / 512); b = im.getbbox(); im.crop((m, b[1], im.width - m, b[3])).save(dst)
tile('v2_cave_a', f'{D}obstacles/cave.png', lambda q: leafgreen(q, (132, 268, 166, 308)))   # 횃불은 빼고
for i in (2, 3, 4): tile(f'c_quarry_{i}_a', f'{D}buildings/quarry_{i}.png')
for i in (4, 5, 6, 7): tile(f'c_warehouse_{i}_a', f'{D}buildings/warehouse_{i}.png')
Image.open(f'{D}buildings/quarry.png').save(f'{D}buildings/quarry_1.png')

# 퀘스트 수집품 그림 (i1_*) → items/find_*
for f in glob.glob('pixellab/out/i1_*'):
    im = clean(os.path.basename(f)); im.crop(im.getbbox()).save(f'{D}items/find_{os.path.basename(f)[3:]}.png')
im = clean('i2_pick_a'); im.crop(im.getbbox()).save(f'{D}items/find_pick.png')

# 제재소·교역소 2~4레벨, 목재 아이콘, 톱·계산기·조각상
for n in ('lumber_mill', 'trading_post'):
    for i in (2, 3, 4): tile(f'y1_{n}_{i}', f'{D}buildings/{n}_{i}.png')
    Image.open(f'{D}buildings/{n}.png').save(f'{D}buildings/{n}_1.png')
for n, v in (('saw', 'y3_saw_a'), ('calculator', 'y1_calculator'), ('statuette', 'y1_statuette')):
    im = clean(v); im.crop(im.getbbox()).save(f'{D}items/find_{n}.png')
im = clean('y3_res_lumber_b'); im = im.crop(im.getbbox())
for d in (D, 'godot/assets/sprites/'): im.save(f'{d}ui/icon_lumber.png')

# 땅에 고정된 구조물: 건물과 같은 칸 틀 (밑그림 tools/iso_guide/fixed.py)
for n in ('airplane', 'jamboa_ruin', 'murlod_hut'): tile(f'f1_{n}', f'{D}obstacles/{n}.png')
for n, d in (('chest', 'obstacles/chest'), ('chest_jamboa', 'obstacles/chest_jamboa'), ('sign_plus', 'ui/sign_plus'), ('sign_explore', 'ui/sign_explore')):
    im = clean(f'f1_{n}'); im.crop(im.getbbox()).save(f'{D}{d}.png')
for n in (2, 3):   # 다리: 다리 한가운데(200, 295)가 그림 한가운데가 되게 자름
    im = clean(f'f1_bridge_{n}'); x0, y0, x1, y1 = im.getbbox(); w = max(200 - x0, x1 - 200); h = max(295 - y0, y1 - 295); im.crop((200 - w, 295 - h, 200 + w, 295 + h)).save(f'{D}deco/bridge_{n}.png')

# 나무·덤불 한 벌 (밑그림 tools/iso_guide/trees.py): 건물과 같은 도트(그림 2px = 화면 1px)
for n in ('tree_1', 'tree_2', 'tree_3', 'tree_4', 'tree_5', 'tree_6', 'apple_tree', 'big_tree', 'bush', 'berry_bush', 'stump'):
    im = clean({'tree_1': 't3_tree_1_a', 'tree_4': 't3_tree_4_b'}.get(n, ('t2_' if n[:5] in ('tree_', 'apple') else 't1_') + n)); im.crop(im.getbbox()).save(f'{D}obstacles/{n}.png')
for a, b in (('bush', 'berry_bush_empty'), ('tree_1', 'tree')): Image.open(f'{D}obstacles/{a}.png').save(f'{D}obstacles/{b}.png')
