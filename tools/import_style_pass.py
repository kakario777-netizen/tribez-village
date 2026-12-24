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
# 큰 나무: 잎이 좋은 나무들의 잎 덩어리를 같은 도트 크기로 겹쳐 쌓고, 굵은 줄기를 붙임
def crown(n, cut, v=1.0, flip=False):
    a = np.array(Image.open(f'{D}obstacles/{n}.png')); r, g = a[..., 0].astype(int), a[..., 1].astype(int); yy = np.arange(a.shape[0])[:, None]
    a[(yy > cut) & (r >= g - 4)] = 0; a[yy[:, 0] > cut + 26] = 0; a[..., :3] = (a[..., :3] * v).astype('uint8')
    im = Image.fromarray(a); im = im.crop(im.getbbox()); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
tr = np.array(Image.open('pixellab/out/s5_big_tree_b/job_storage_url.png').convert('RGBA')); r, g, b = [tr[..., i].astype(int) for i in range(3)]
tr[(tr[..., 3] < 128) | (g > r)] = 0; tr[:268] = 0; tr[tr[..., 3] > 0, 3] = 255; from scipy import ndimage
lb, _ = ndimage.label(tr[..., 3] > 0); tr[lb != np.bincount(lb.ravel())[1:].argmax() + 1] = 0; tk = Image.fromarray(tr); tk = tk.crop(tk.getbbox())
big = Image.new('RGBA', (470, 440)); big.paste(tk, (235 - tk.width // 2, 398 - tk.height), tk)
for n, cx, cy, v, f in (('tree_5', 235, 175, .62, 0), ('tree_1', 120, 150, .74, 1), ('tree_1', 350, 150, .74, 0), ('tree_2', 160, 95, .88, 0), ('tree_2', 312, 95, .84, 1),
                        ('tree_5', 90, 232, .86, 1), ('tree_5', 380, 232, .84, 0), ('tree_1', 235, 85, 1.0, 0), ('tree_2', 168, 235, .95, 1), ('tree_1', 292, 245, .95, 1), ('tree_5', 225, 175, 1.0, 0)):
    c = crown(n, 150, v, bool(f)); big.alpha_composite(c, (max(0, min(470 - c.width, cx - c.width // 2)), max(0, cy - c.height // 2)))
big.crop(big.getbbox()).save(D + 'obstacles/big_tree.png')
# 열매를 딴 덤불: 같은 덤불에서 빨간 점만 잎 색으로
a = np.array(Image.open(D + 'obstacles/berry_bush.png')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
leaf = (g > r + 12) & (a[..., 3] > 0); L = a[leaf][:, :3]; lum = L @ [.3, .59, .11]; o = np.argsort(lum); L, lum = L[o], lum[o]
red = (r > g + 35) & (a[..., 3] > 0); v = a[red][:, :3] @ [.3, .59, .11]; a[red, :3] = L[np.clip(np.searchsorted(lum, v * 1.15 + 15), 0, len(L) - 1)]
Image.fromarray(a.astype('uint8')).save(D + 'obstacles/berry_bush_empty.png')
W = {'main': 4, 'hut': 2, 'nice_hut': 2, 'house': 3, 'forester': 2}
for n, lv in (('main', 5), ('hut', 4), ('nice_hut', 4), ('house', 5), ('forester', 4)):
    for i in range(1, lv + 1): pixelize(orig(f'buildings/{n}_{i}'), int(sys.argv[1 + list(W).index(n)]) * 128, 64).save(f'{D}buildings/{n}_{i}.png')
for i in (2, 3, 4): pixelize(orig(f'buildings/construction_{i}'), i * 128).save(f'{D}buildings/construction_{i}.png')
for n, v in (('bench', 'a'), ('bonfire', 'b'), ('cauldron', 'b')):
    a = np.array(Image.open(f'pixellab/out/s2_{n}_{v}/job_storage_url.png').convert('RGBA')); a[a[..., 3] < 128] = 0; a[a[..., 3] > 0, 3] = 255
    im = Image.fromarray(a); x0, y0, x1, y1 = im.getbbox(); r = max(64 - x0, x1 - 64, 56)      # 가로 가운데 유지, 아래 여백 없이
    im.crop((64 - r, y0, 64 + r, y1)).save(f'{D}buildings/{n}.png')
for n in 'flowerbed pretty_bush'.split(): pixelize(orig(f'buildings/{n}'), 128, 48).save(f'{D}buildings/{n}.png')
pixelize(orig('deco/mushrooms'), 64, 24).save(D + 'deco/mushrooms.png')
for i in (1, 2): pixelize(orig(f'terrain/border_{i}'), 16, 16).save(f'{D}terrain/border_{i}.png')
