"""게임 화면 비율 그대로 새 그림들을 배치해 본 확인용 장면"""
import os, sys
from PIL import Image
SPR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../app/src/main/assets/sprites/')
OUT = sys.argv[1]
K = 2.0
N = 16
W, H = int(N * 64 * K), int(N * 32 * K + 260 * K)
OX, OY = W / 2, 200 * K
sx = lambda x, y: OX + (x - y) * 32 * K
sy = lambda x, y: OY + (x + y) * 16 * K
im = Image.new('RGBA', (W, H), (40, 150, 190, 255))
grass = Image.open(SPR + 'terrain/grass.png').convert('RGBA')
tex = Image.new('RGBA', (W, H))
for yy in range(0, H, grass.height):
    for xx in range(0, W, grass.width):
        tex.paste(grass, (xx, yy))
mask = Image.new('L', (W, H), 0)
from PIL import ImageDraw
ImageDraw.Draw(mask).polygon([(sx(0, 0), sy(0, 0)), (sx(N, 0), sy(N, 0)), (sx(N, N), sy(N, N)), (sx(0, N), sy(0, N))], fill=255)
im.paste(tex, (0, 0), mask)
items = []
def bld(name, x, y, n):
    items.append((x + y + 2 * n, 'b', name, x, y, n))
def obs(name, x, y, n=1):
    items.append((x + y + n, 'o', name, x, y, n))
def ppl(name, x, y):
    items.append((x + y, 'p', name, x, y, 1))
bld('main_3', 6, 1, 4); bld('hut_2', 2, 6, 2); bld('hut_4', 4, 9, 2); bld('nice_hut_2', 11, 6, 2); bld('forester_3', 12, 10, 2)
bld('warehouse_4', 7, 8, 3); bld('ancient_bar_2', 1, 10, 2); bld('patch_pumpkin_3', 9, 12, 2); bld('patch_wheat_3', 11, 13, 2); bld('cauldron', 6, 6, 1)
for i, (x, y) in enumerate([(1, 1), (2, 2), (0, 3), (14, 1), (13, 3), (15, 4), (1, 14), (3, 14), (14, 15), (0, 6), (15, 8), (5, 14)]):
    obs(['tree_6', 'tree_7', 'tree_1', 'apple_tree', 'tree_5', 'tree_3', 'tree_2'][i % 7], x, y)
obs('big_tree', 12, 0, 2); obs('bush', 4, 4); obs('berry_bush', 10, 4); obs('stone', 3, 12); obs('big_stone', 14, 11, 2); obs('stump', 8, 5); obs('grass', 5, 6)
ppl('villager_0_walk1', 5.5, 6.5); ppl('villager_2_idle', 6.3, 7.7); ppl('villager_1_work0', 11.6, 9.4); ppl('villager_3_walk2', 9.6, 11.2)
for _, kind, name, x, y, n in sorted(items):
    if kind == 'b':
        sp = Image.open(SPR + 'buildings/' + name + '.png'); fw = 2 * n * 32 * K
        h = fw * sp.height / sp.width; cx = (sx(x, y + n) + sx(x + n, y)) / 2; by = sy(x + n, y + n)
        sp = sp.resize((int(fw), int(h)), Image.LANCZOS); im.alpha_composite(sp, (int(cx - fw / 2), int(by - h)))
    elif kind == 'o':
        sp = Image.open(SPR + 'obstacles/' + name + '.png'); fw = n * 64 * 1.1 * K
        h = fw * sp.height / sp.width; gx, gy = sx(x + n / 2, y + n / 2), sy(x + n / 2, y + n / 2)
        sp = sp.resize((int(fw), int(h)), Image.LANCZOS); im.alpha_composite(sp, (int(gx - fw / 2), int(gy + 4 * K - h)))
    else:
        sp = Image.open(SPR + 'people/' + name + '.png'); hh = 36 * K; ww = hh * sp.width / sp.height
        gx, gy = sx(x, y), sy(x, y)
        sp = sp.resize((int(ww), int(hh)), Image.LANCZOS); im.alpha_composite(sp, (int(gx - ww / 2), int(gy + 3 * K - hh)))
im.convert('RGB').save(OUT)
