#!/usr/bin/env python3
"""화풍 통일: 픽셀랩으로 다시 그린 장애물·꽃·숲, 그리고 매끈하던 건물·장식을 같은 도트 크기로"""
import sys, os, glob, subprocess, io, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from pixelize import pixelize
from PIL import Image
D = 'godot/assets/sprites2d/'
BASE = 'eaba2c9'   # 매끈한 원본이 있는 커밋 (여러 번 돌려도 같은 결과)
def orig(p): return Image.open(io.BytesIO(subprocess.check_output(['git', 'show', f'{BASE}:{D}{p}.png']))).convert('RGBA')
PICK = {'obstacles/bush': 'bush_a', 'obstacles/berry_bush': 'berry_bush_b', 'obstacles/stump': 'stump_a', 'obstacles/grass': 'grass_b',
        'obstacles/chest': 'chest_a', 'obstacles/chest_jamboa': 'chest_jamboa_a', 'obstacles/jamboa_ruin': 'jamboa_ruin_a',
        'obstacles/airplane': 'airplane_a', 'obstacles/murlod_hut': 'murlod_hut_a', 'deco/flowers_1': 'flowers_1_b', 'deco/flowers_2': 'flowers_2_a',
        'deco/flowers_3': 'flowers_3_a', 'deco/forest_clump_1': 'forest_clump_1_a', 'deco/forest_clump_2': 'forest_clump_2_a', 'deco/forest_clump_3': 'forest_clump_3_a'}
for k, v in PICK.items():
    im = Image.open(glob.glob(f'pixellab/out/s1_{v}/*.png')[0]).convert('RGBA'); a = np.array(im); a[a[..., 3] < 128] = 0; a[a[..., 3] > 0, 3] = 255
    im = Image.fromarray(a); im.crop(im.getbbox()).save(D + k + '.png')
# 열매를 딴 덤불: 같은 덤불에서 빨간 점만 잎 색으로
a = np.array(Image.open(D + 'obstacles/berry_bush.png')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
leaf = (g > r + 12) & (a[..., 3] > 0); L = a[leaf][:, :3]; lum = L @ [.3, .59, .11]; o = np.argsort(lum); L, lum = L[o], lum[o]
red = (r > g + 35) & (a[..., 3] > 0); v = a[red][:, :3] @ [.3, .59, .11]; a[red, :3] = L[np.clip(np.searchsorted(lum, v * 1.15 + 15), 0, len(L) - 1)]
Image.fromarray(a.astype('uint8')).save(D + 'obstacles/berry_bush_empty.png')
W = {'main': 4, 'hut': 2, 'nice_hut': 2, 'house': 3, 'forester': 2}
for n, lv in (('main', 5), ('hut', 4), ('nice_hut', 4), ('house', 5), ('forester', 4)):
    for i in range(1, lv + 1): pixelize(orig(f'buildings/{n}_{i}'), int(sys.argv[1 + list(W).index(n)]) * 128, 64).save(f'{D}buildings/{n}_{i}.png')
for i in (2, 3, 4): pixelize(orig(f'buildings/construction_{i}'), i * 128).save(f'{D}buildings/construction_{i}.png')
for n in 'bench bonfire cauldron flowerbed pretty_bush'.split(): pixelize(orig(f'buildings/{n}'), 128, 48).save(f'{D}buildings/{n}.png')
pixelize(orig('deco/mushrooms'), 64, 24).save(D + 'deco/mushrooms.png')
for i in (1, 2): pixelize(orig(f'terrain/border_{i}'), 16, 16).save(f'{D}terrain/border_{i}.png')
