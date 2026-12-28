#!/usr/bin/env python3
"""스토리 2~5장 그림 넣기: python3 tools/import_story.py  (고른 결과는 PICK, 나머지는 s1_)
건물: 폭의 504/512 로 자르고 아래 맞춤, 늘리지 않음. 이어서 split_floor.py 로 바닥을 나눔"""
import glob, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = R + '/pixellab/out/'; S = R + '/godot/assets/sprites2d/'
PICK = {n: 's2a_' for n in ('raft', 'raft_ruin', 'stonehenge', 'column', 'bloom_tree', 'bathhouse_3', 'i_juicy_fruit', 'i_propeller', 'i_shaman_mask', 'i_flashlight')}
PICK.update({n: 's2b_' for n in ('stonehenge_ruin', 'pig_farm_2', 'cozy_house_3', 'cozy_house_4', 'stone_mill_1', 'i_clay_tablet')})
PICK.update({n: 's3a_' for n in ('stone_mill_1', 'stone_mill_2', 'stone_mill_3', 'pig_farm_1', 'bathhouse_1', 'bathhouse_2', 'bathhouse_3', 'bathhouse_4', 'school', 'cozy_house_1', 'cozy_house_2', 'cozy_house_3')})   # 윤곽을 저마다 다르게 다시 뽑은 것
PICK.update({n: 's3b_' for n in ('stone_mill_4', 'pig_farm_2', 'pig_farm_3', 'pig_farm_4', 'cozy_house_4')})
C1 = [f'warehouse_{i}' for i in range(1, 8)] + [f'quarry_{i}' for i in range(1, 5)] + [f'lumber_mill_{i}' for i in range(1, 5)] + [f'house_{i}' for i in range(1, 6)] + ['theater']   # 1장 건물도 저마다 다른 모양
PICK.update({n: 's4a_' for n in C1}); PICK.update({f'warehouse_{i}': 's5b_' if i in (1, 3, 4) else 's5a_' for i in range(1, 8)}); PICK.update({f'quarry_{i}': 's4c_' for i in (2, 3, 4)})
PICK.update({'shaman_shop_2': 's6a_', 'shaman_shop_3': 's6a_', 'shaman_shop_4': 's6a_', 'i_cut_stone': 's6b_'})
def src(n): return Image.open(sorted(glob.glob(OUT + PICK.get(n, 's1_') + n + '/*.png'))[0]).convert('RGBA')
B = [f'{k}_{l}' for k in ('stone_mill', 'bathhouse', 'cozy_house') for l in (1, 2, 3, 4)] + ['pig_farm_1', 'pig_farm_2', 'pig_farm_3', 'pig_farm_4', 'school', 'altar'] + C1 + ['shaman_shop_2', 'shaman_shop_3', 'shaman_shop_4']
O = ['hermit_hut', 'stonehenge_ruin', 'stonehenge']; F = ['raft_ruin', 'raft']; D = ['column', 'idol', 'brazier', 'bloom_tree']
I = 'hammer juicy_fruit bamboo_pipe clay_tablet guitar maraca drum starfish herb medicine coal shaman_mask glass_ball blueprint transmitter compass backpack propeller canister flashlight spanner'.split()
def floor(n, dst):
    im = src(n); w = im.width; m = round(w * 4 / 512); b = im.getbbox(); im.crop((m, b[1], w - m, b[3])).save(dst)
for n in B: floor(n, S + f'buildings/{n}.png')
for a, b in (('stone_mill', 'stone_mill_1'), ('bathhouse', 'bathhouse_1'), ('cozy_house', 'cozy_house_1'), ('pig_farm', 'pig_farm_1'), ('warehouse', 'warehouse_1'), ('quarry', 'quarry_1'), ('lumber_mill', 'lumber_mill_1'), ('house', 'house_1')): Image.open(S + f'buildings/{b}.png').save(S + f'buildings/{a}.png')
for n in O + F: floor(n, S + f'obstacles/{n}.png')
for n in D:   # 장식: 좌우 폭은 그대로(칸 가운데 맞춤), 위아래 빈 곳만 자름
    im = src(n); b = im.getbbox(); im.crop((0, b[1], im.width, b[3])).save(S + f'buildings/{n}.png')
for n in I: im = src('i_' + n); im.crop(im.getbbox()).save(S + f'items/find_{n}.png')
im = src('i_cut_stone'); im.crop(im.getbbox()).save(S + 'items/cut_stone.png'); im.crop(im.getbbox()).save(S + 'ui/icon_cut_stone.png'); im.crop(im.getbbox()).save(S + '../sprites/ui/icon_cut_stone.png')
print('넣음', len(B) + len(O) + len(F) + len(D) + len(I) + 1)
