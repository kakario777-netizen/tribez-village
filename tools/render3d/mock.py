"""게임 화면 비율 그대로 새 그림들을 배치해 본 확인용 장면"""
import os, sys
from PIL import Image, ImageDraw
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
ImageDraw.Draw(mask).polygon([(sx(0, 0), sy(0, 0)), (sx(N, 0), sy(N, 0)), (sx(N, N), sy(N, N)), (sx(0, N), sy(0, N))], fill=255)
im.paste(tex, (0, 0), mask)
# 게임과 같은 넓은 풀밭 얼룩 + 촘촘한 풀포기
import random, math
rnd = random.Random(3)
def vn(x, y, s):
    import math
    i, j = math.floor(x), math.floor(y); fx, fy = x - i, y - j
    h = lambda a, b: random.Random(a * 73856093 ^ b * 19349663 ^ s * 83492791).random()
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = h(i, j) + (h(i + 1, j) - h(i, j)) * ux; b = h(i, j + 1) + (h(i + 1, j + 1) - h(i, j + 1)) * ux
    return a + (b - a) * uy
import numpy as np
mac = np.asarray(Image.open(SPR + 'terrain/grass_macro.png').convert('RGBA'))
sc = 3.7 * K / 2          # 게임: 질감 1px = 지형 0.5 기본px
ang = math.radians(23)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u = (np.cos(ang) * xx + np.sin(ang) * yy) / sc; v = (-np.sin(ang) * xx + np.cos(ang) * yy) / sc
mi = mac[(v.astype(int)) % mac.shape[0], (u.astype(int)) % mac.shape[1]]
mm = Image.fromarray(mi, 'RGBA').filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(2))
m2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m2.paste(mm, (0, 0), mask); im.alpha_composite(m2)
DEC = SPR + 'terrain/decal_'
for ty in range(N):
    for tx in range(N):
        lz = vn(tx * 0.17 + 3.3, ty * 0.17, 21) * 0.7 + vn(tx * 0.5, ty * 0.5, 22) * 0.3
        if lz > 0.64:
            for k in range(4):
                if rnd.random() > 0.38 + (lz - 0.64) * 3: continue
                sp = Image.open(DEC + 'lush_%d.png' % (1 + rnd.randrange(6)))
                w = sp.width / 4 * (0.42 + rnd.random() * 0.22) * K; h = w * sp.height / sp.width
                ox, oy = 0.1 + rnd.random() * 0.8, 0.1 + rnd.random() * 0.8
                gx, gy = sx(tx + ox, ty + oy), sy(tx + ox, ty + oy)
                im.alpha_composite(sp.resize((int(w), int(h)), Image.LANCZOS), (int(gx - w / 2), int(gy + 3.5 * K - h)))
            continue
        if rnd.random() > 0.075: continue
        pk = rnd.random()
        name = ('tuft_%d' % (1 + int(pk * 97) % 6)) if pk < 0.38 else ('stone_%d' % (1 + int(pk * 53) % 4)) if pk < 0.62 else ('flowers_%d' % (1 + int(pk * 30) % 3)) if pk < 0.86 else ('clover_%d' % (1 + int(pk * 31) % 2))
        sp = Image.open(DEC + name + '.png')
        w = (sp.width / 4 * (0.45 + rnd.random() * 0.25) if name[:4] in ('tuft', 'clov') else (18 + rnd.random() * 12) if name.startswith('stone') else 30) * K
        h = w * sp.height / sp.width
        ox, oy = 0.15 + rnd.random() * 0.7, 0.15 + rnd.random() * 0.7
        gx, gy = sx(tx + ox, ty + oy), sy(tx + ox, ty + oy)
        im.alpha_composite(sp.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS), (int(gx - w / 2), int(gy + 3.5 * K - h)))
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
