#!/usr/bin/env python3
"""픽셀랩 건물·밭·소품 결과를 게임 폴더로: python3 tools/import_pixellab_buildings.py
건물: 바닥 마름모 폭(그림 폭의 504/512)에 맞춰 좌우를 자르고 아래 꼭짓점에 맞춤. 늘리지 않음."""
import glob, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = R + '/pixellab/out/'; S = R + '/godot/assets/sprites2d/'
B = {'lumber_mill': 't3_lumber_mill_a', 'theater': 't3_theater_a', 'warehouse_1': 't3_warehouse_1_a', 'warehouse_2': 't3_warehouse_2_a', 'warehouse_3': 't4_warehouse_3_a', 'warehouse': 't4_warehouse_3_a',
     'quarry': 't4_quarry_1_a', 'cafeteria': 't4_cafeteria_a', 'shaman_shop': 't4_shaman_shop_a', 'trading_post': 't4_trading_post_a', 'pig_farm': 't4_pig_farm_b', 'patch_empty': 't4_patch_empty_a'}
for i in range(1, 5): B[f'ancient_bar_{i}'] = f't4_ancient_bar_{i}_a'; B[f'chicken_lair_{i}'] = f't4_chicken_lair_{i}_a'
B['ancient_bar'] = B['ancient_bar_1']; B['chicken_lair'] = B['chicken_lair_1']
for c in ('watermelon', 'pumpkin', 'corn', 'wheat'):
    for i in (1, 2, 3): B[f'patch_{c}_{i}'] = f't4_patch_{c}_{i}_a'
if glob.glob(OUT + 't5_patch_watermelon_3_c/*.png'): B['patch_watermelon_3'] = 't5_patch_watermelon_3_c'
O = {'jamboa_house': 't4_jamboa_house_b'}
P = ['banner', 'butterfly', 'butterfly_blue', 'garden_1', 'garden_2', 'lamp', 'seat', 'fence']
def src(n): return Image.open(sorted(glob.glob(OUT + n + '/*.png'))[0]).convert('RGBA')
def floor(n, dst):
    im = src(n); w = im.width; m = round(w * 4 / 512); b = im.getbbox(); im.crop((m, b[1], w - m, b[3])).save(dst)
for k, n in B.items(): floor(n, S + f'buildings/{k}.png')
for k, n in O.items(): floor(n, S + f'obstacles/{k}.png')
# 동굴·바위는 tools/iso_guide/rock_stack.py 로 바위 조각을 쌓아 만듦
for k in P: im = src('t4p_' + k); im.crop(im.getbbox()).save(S + f'deco/{k}.png')
if glob.glob(OUT + 't4p_bird2/*.png'): im = src('t4p_bird2'); im.crop(im.getbbox()).save(S + 'deco/bird.png')
print('넣음', len(B) + len(O) + len(P))
