"""안개 해안(3번 섬) — 새로 설계한 사막 섬. 원작 지형 표가 없어 모양·영토 값은 직접 정함
 → godot/data/map_shore.txt, territories_shore.json, start_layout_shore.json
 다음: python3 tools/godot_bake.py shore
지형 문자는 1섬과 같음: ~ 바다 . 젖은 모래 , 사막 모래 * 마른 풀 난 모래 f 야자숲 ^ 붉은 바위 w 오아시스 = 다져진 길
좌표: 영토는 화면에서 반듯한 네모 = (u=x-y, v=x+y)
"""
import json, os, random
import numpy as np
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot/data')
N = 108
y, x = np.mgrid[:N, :N]; u = x - y; v = x + y
def noise(seed, s):
    a = nd.gaussian_filter(np.random.default_rng(seed).random((N, N)), s); return (a - a.min()) / (a.max() - a.min())
n1, n2, n3 = noise(71, 8.0), noise(72, 2.6), noise(73, 3.4)

START = [-30, 92, 28, 140]
# 번호, 이름, [왼, 위, 오른, 아래], 금, 일꾼, 시간 (이야기 순서: 1 호랑이, 2 묻힌 마을, 4 별배, 5 상인, 3 상인의 집, 6 오아시스)
TERR = [
    (1, "호랑이 풀숲", [28, 92, 56, 140], 30000, 4, "2:00:00"),
    (2, "모래에 묻힌 마을", [-58, 92, -30, 140], 45000, 4, "3:00:00"),
    (3, "상인의 집터", [-30, 64, 0, 92], 160000, 5, "8:00:00"),
    (4, "떨어진 별", [0, 64, 34, 92], 90000, 5, "6:00:00"),
    (5, "상인의 천막", [34, 64, 104, 92], 120000, 5, "6:00:00"),
    (6, "오아시스", [-104, 64, -30, 92], 260000, 5, "10:00:00"),
    (7, "붉은 협곡", [56, 92, 104, 140], 220000, 5, "8:00:00"),
    (8, "모래언덕", [-26, 36, 18, 64], 350000, 5, "12:00:00"),
    (9, "안개 절벽", [18, 36, 104, 64], 600000, 6, "14:00:00"),
    (10, "바람 새는 벌판", [-104, 36, -26, 64], 750000, 6, "16:00:00"),
    (11, "조개 모래밭", [-6, 140, 104, 208], 320000, 5, "10:00:00"),
    (12, "낙타 언덕", [-104, 92, -58, 140], 240000, 5, "8:00:00"),
    (13, "난파선 바닷가", [-104, 140, -6, 208], 480000, 6, "12:00:00"),
]
# 섬: 반달처럼 휜 덩어리. 남쪽 가운데로 물굽이(배 대는 곳), 동북쪽에 깊은 만
r = ((u + 2) / 88.) ** 2 + ((v - 104) / 66.) ** 2
h = 1.06 - r + (n1 - .5) * .8 + (n2 - .5) * .12
def inlet(cu, cv, du, dv, L, w):
    k = np.hypot(du, dv); du, dv = du / k, dv / k; a = (u - cu) * du + (v - cv) * dv; b = (u - cu) * -dv + (v - cv) * du + (n1 - .5) * 16
    return np.where((a > -20) & (a < L), np.clip(1 - np.abs(b) / (w * (1.1 - a / L * .75)), 0, 1), 0)
h -= 1.7 * inlet(82, 44, -1, .45, 44, 12); harbor = inlet(16, 190, -.05, -1, 66, 15); h -= 1.9 * harbor
cove = ((u - 17) / 9.) ** 2 + ((v - 133) / 9.) ** 2 + (n2 - .5) * .5 < 1      # 잎새호를 대는 동그란 만
st = ~cove & (u >= START[0]) & (u < START[2]) & (v >= START[1]) & (v < START[3] - 4) & (harbor < .2)
land = ((h > .2) & ~cove) | st
lab, k = nd.label(land); land = lab == 1 + int(np.argmax(nd.sum(land, lab, range(1, k + 1)))); land = nd.binary_fill_holes(land)
e = np.minimum(np.minimum(x, y), np.minimum(N - 1 - x, N - 1 - y)); land &= e >= 3
G = np.full((N, N), '~', '<U1'); G[land] = ','
G[land & (n2 > .60)] = '*'; G[land & (n3 > .70)] = 'f'
dl = nd.distance_transform_edt(land); G[land & (dl <= 1.4 + n2 * 2.4)] = '.'
# 붉은 바위산: 북서 모서리, 영토 사이 등성이
for cu, cv, a, b in [(-20, 46, 15, 6), (24, 60, 7, 6), (-14, 95, 9, 2.6), (42, 90, 7, 5), (66, 112, 7, 13), (82, 104, 6, 8), (-62, 96, 6, 9), (-46, 60, 8, 5), (-70, 124, 7, 5), (46, 128, 5, 5)]:
    G[land & (((u - cu) / a) ** 2 + ((v - cv) / b) ** 2 + (n1 - .5) * 1.5 + (n2 - .5) * 1.1 < 1)] = '^'
# 오아시스: 큰 물 + 둘레 풀밭과 야자숲
OA = (-48, 78)
q = ((u - OA[0]) / 14.) ** 2 + ((v - OA[1]) / 10.) ** 2 + (n1 - .5) * .7 + (n2 - .5) * .4
G[land & (q < 1.9)] = 'f'; G[land & (q < 1)] = 'w'
q2 = ((u - 40) / 5.) ** 2 + ((v - 104) / 5.) ** 2 + (n1 - .5) * .6; G[land & (q2 < 2.4)] = 'f'; G[land & (q2 < 1)] = 'w'      # 호랑이 물웅덩이
for ch, m in (('^', 6), ('w', 8), ('f', 5)):
    lab, k = nd.label(G == ch)
    for i in range(1, k + 1):
        if (lab == i).sum() < m: G[lab == i] = ','
mid = (np.abs(u + 1) < 22) & (v > 101) & (v < 131) & land; G[mid & (G != '~') & (G != '^')] = ','
def at(uu, vv): return (uu + vv) // 2, (vv - uu) // 2
def road(pts):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for s in range(n + 1):
            X, Y = round(ax + (bx - ax) * s / n), round(ay + (by - ay) * s / n)
            if G[Y, X] not in '~w': G[Y, X] = '='
def clear(X, Y, w, hh, m=1):      # 이야기 자리: 나무·바위가 안 서는 모래로 비워 둠. godot_bake.py 가 spots 를 보고 숲을 안 심음 (나중에 물건을 놓아도 숲이 안 흔들림)
    for b in range(Y - m, Y + hh + m):
        for a in range(X - m, X + w + m):
            if land[b, a]: G[b, a] = ','
# 이야기 자리 (이름, 칸, 크기) — 물건은 그 장을 만들 때 놓음
SPOT = {'ruin_house1': (*at(-46, 104), 3), 'ruin_house2': (*at(-40, 116), 3), 'ruin_school': (*at(-50, 126), 3), 'ruin_pig': (*at(-36, 128), 3), 'star_ship': (*at(16, 78), 5),
        'merchant_tent': (*at(52, 80), 3), 'merchant_house': (*at(-16, 78), 3), 'guardian': (*at(-46, 62 + 28), 5), 'cave': (*at(76, 118), 3)}
SPOT['mist_vent'] = (SPOT['star_ship'][0] - 1, SPOT['star_ship'][1] + 6, 2)
for X, Y, w in SPOT.values(): clear(X, Y, w, w)
mx, my = at(2, 114)
road([(mx - 8, my + 5), (mx + 9, my + 5)]); road([(mx + 1, my + 5), (mx + 1, my + 12)])
open(f'{D}/map_shore.txt', 'w').write('\n'.join(''.join(q) for q in G) + '\n')

sx, sy = mx - 14, my - 14
used = set(); OB = []
def block(X, Y, w, hh): used.update((X + i, Y + j) for i in range(w) for j in range(hh))
B = [['main', mx, my, 4], ['warehouse', mx - 6, my + 1, 3], ['hut', mx + 6, my + 1, 1]]
for (_, X, Y, _l), s in zip(B, (4, 3, 2)): block(X - 1, Y - 1, s + 2, s + 2)
SZ = {o['id']: o.get('size', [1, 1]) for o in json.load(open(f'{D}/obstacles.json'))['list']}
block(sx, sy + 25, 5, 5)
rnd = random.Random(12); uid = 6_000_001
infr = (u >= START[0]) & (u < START[2]) & (v >= START[1]) & (v < START[3])
cand = [(int(a), int(b)) for b, a in np.argwhere(infr)]
def put(t, cnt, ok=lambda X, Y: True, gap=0, on=',*f'):
    global uid
    w, hh = SZ[t]; c = 0
    for X, Y in cand:
        if c >= cnt: break
        cells = [(X + i, Y + j) for i in range(-gap, w + gap) for j in range(-gap, hh + gap)]
        if any(q in used or not (0 <= q[0] < N and 0 <= q[1] < N) for q in cells) or any(G[Y + j, X + i] not in on or not infr[Y + j, X + i] for i in range(w) for j in range(hh)) or not ok(X, Y): continue
        OB.append([t, X, Y, uid]); uid += 1; c += 1; used.update((X + i, Y + j) for i in range(w) for j in range(hh))
    if c < cnt: print('덜 놓임', t, c, cnt)
far = lambda X, Y: max(abs(X - mx - 1), abs(Y - my - 3)) > 8
cand.sort(key=lambda q: abs(q[0] - q[1] - 17) + abs(q[0] + q[1] - 129)); put('leaf_ship', 1, on='~')
for t, c, f, g in (('huge_stone', 1, far, 1), ('big_tree', 1, far, 1), ('big_stone', 3, far, 0), ('stone', 8, None, 0), ('tree', 20, far, 0), ('apple_tree', 4, far, 0), ('berry_bush', 4, None, 0), ('bush', 9, None, 0), ('stump', 3, None, 0), ('chest', 1, far, 0)):
    rnd.shuffle(cand); put(t, c, f or (lambda X, Y: True), g)
json.dump({'_note': 'make_island3.py', 'spots': SPOT, 'extra': [[f'sand_ruin_{i}', *SPOT[k][:2], 6100000 + i] for i, k in ((1, 'ruin_house1'), (2, 'ruin_house2'), (3, 'ruin_school'), (4, 'ruin_pig'))] + [['star_ship', *SPOT['star_ship'][:2], 6100005], ['mist_vent', *SPOT['mist_vent'][:2], 6100006], ['merchant_tent', *SPOT['merchant_tent'][:2], 6100007], ['merchant_ruin', *SPOT['merchant_house'][:2], 6100008], ['guardian_1', *SPOT['guardian'][:2], 6100009]], 'buildings': B, 'obstacles': OB}, open(f'{D}/start_layout_shore.json', 'w'), ensure_ascii=False, indent=0)
json.dump({'_note': '안개 해안 영토 (새로 설계)', 'startArea': [sx, sy, sx + 28, sy + 31], 'startFrame': START, 'territories': [
    {'id': f'm{i}', 'no': i, 'name': n, 'size': f'{(a[2]-a[0])//2}x{(a[3]-a[1])//2}', 'gold': g, 'workers': w, 'time': t, 'area': a, 'est': True} for i, n, a, g, w, t in TERR]},
    open(f'{D}/territories_shore.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter; print('땅', int(land.sum()), Counter(G.ravel()), '시작 땅 물건', len(OB))
from PIL import Image
C = {'~': (60, 170, 215), '.': (250, 232, 186), ',': (238, 198, 120), '*': (222, 190, 98), 'f': (120, 165, 74), '^': (170, 95, 60), 'w': (60, 205, 215), '=': (190, 135, 85)}
im = np.zeros((2 * N, 2 * N, 3), np.uint8) + 30
for b in range(N):
    for a in range(N):
        U = a - b + N; V = a + b; im[V, max(U - 1, 0):U + 1] = C[G[b, a]]
for t in [START] + [q[2] for q in TERR]:
    a0, b0, a1, b1 = [max(0, min(2 * N - 1, z)) for z in (t[0] + N, t[1], t[2] + N, t[3])]; im[b0, a0:a1] = im[b1, a0:a1] = (220, 40, 40); im[b0:b1, a0] = im[b0:b1, a1] = (220, 40, 40)
for t, X, Y, _ in OB: im[X + Y, X - Y + N] = (200, 90, 0)
Image.fromarray(im).resize((8 * N, 4 * N), 0).save('/tmp/map3.png')
