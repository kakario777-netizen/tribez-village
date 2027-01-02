"""산호고리 섬(4번 섬) — 새로 설계한 고리 모양 섬. 원작 지형 표가 없어 모양·영토 값은 직접 정함 (원작에서 가져온 것: 물길로 나뉜 땅, 다리 놓기)
 → godot/data/map_atoll.txt, territories_atoll.json, start_layout_atoll.json   다음: python3 tools/godot_bake.py atoll
지형 문자는 1섬과 같음: ~ 바다(석호 포함) . 젖은 모래 , 풀밭 * 꽃풀 f 야자숲 ^ 산호 바위 w 샘 = 모랫길
좌표: 영토는 화면에서 반듯한 네모 = (u=x-y, v=x+y). 고리는 물길 4개로 남·동·북·서로 나뉨
"""
import json, os, random
import numpy as np
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot/data')
N = 108
y, x = np.mgrid[:N, :N]; u = x - y; v = x + y
def noise(seed, s):
    a = nd.gaussian_filter(np.random.default_rng(seed).random((N, N)), s); return (a - a.min()) / (a.max() - a.min())
n1, n2, n3 = noise(171, 7.0), noise(172, 2.4), noise(173, 3.2)
START = [-28, 128, 28, 172]
# 번호, 이름, [왼, 위, 오른, 아래], 금, 일꾼, 시간
TERR = [
    (1, "조개다리 건너", [28, 116, 104, 176], 200000, 5, "4:00:00"),
    (2, "바람 야자숲", [30, 84, 104, 116], 300000, 5, "6:00:00"),
    (3, "잠수정 갯벌", [44, 36, 104, 84], 450000, 5, "8:00:00"),
    (4, "꺼진 등대", [0, 20, 44, 84], 600000, 6, "10:00:00"),
    (5, "이끼 목욕탕 터", [-44, 20, 0, 84], 800000, 6, "10:00:00"),
    (6, "산호 정원", [-104, 116, -28, 176], 1200000, 6, "12:00:00"),
    (7, "머로드 늪가", [-104, 84, -30, 116], 1500000, 6, "12:00:00"),
    (8, "돌문 언덕", [-104, 36, -44, 84], 2000000, 7, "14:00:00"),
    (9, "노래하는 석호", [-30, 84, 30, 128], 150000, 5, "3:00:00"),
]
CV = 101
R = np.hypot(u / 77., (v - CV) / 72.) + (n1 - .5) * .22 + (n2 - .5) * .05      # 바깥 둘레
Q = np.hypot(u / 31., (v - CV) / 25.) + (n1 - .5) * .30 + (n2 - .5) * .10      # 석호
st = (u >= START[0]) & (u < START[2]) & (v >= START[1] + 1) & (v < START[3] - 4)
cove = ((u - 16) / 9.) ** 2 + ((v - 164) / 9.) ** 2 + (n2 - .5) * .5 < 1      # 잎새호를 대는 만
land = ((R < 1) & (Q > 1)) | st
isle = np.hypot(u / 9.5, (v - CV) / 8.5) + (n2 - .5) * .35 < 1      # 석호 가운데 작은 섬
land |= isle; land &= ~cove
land &= ~((v >= START[3] - 2 + (n2 - .5) * 5) & (np.abs(u) < 40))
# 물길: 칸 축을 따라 반듯하게 나야 다리가 딱 맞음 (폭 4칸). 바깥으로 갈수록 조금 넓어짐
ring = Q > .6
wob = np.round((n1 - .5) * 7 + (n2 - .5) * 4).astype(int)
def band(a_, t, lo, hi, at_):      # a_: 물길을 가로지르는 축, t: 물길을 따라가는 축. 다리(at_) 둘레만 반듯하고 멀수록 구불구불
    k = np.clip((np.abs(t - at_) - 3) / 6., 0, 1); return (a_ >= lo + np.round(wob * k)) & (a_ < hi + np.round(np.roll(wob, 9, (0, 1)) * k))
CH = [('e', band(y, x, 46, 50, 85) & (x > 62)), ('w', band(x, y, 46, 50, 85) & (y > 62)), ('ne', band(x, y, 54, 58, 14) & (y < 44)), ('nw', band(y, x, 54, 58, 14) & (x < 44))]
for _, c in CH: land &= ~(c & ring)
e_, w_, n_ = (y < 48) & (x >= 56), (x < 48) & (y >= 56), (x < 56) & (y < 56)
s_ = (x >= 48) & (y >= 48)
land &= e_ | w_ | n_ | s_ | isle
# 영토 밖으로 삐져나온 조각은 바다로
land &= ~(n_ & ~isle & ((u >= 44) | (u < -44))); land &= ~(s_ & ~isle & ((u >= 46) | (u < -46) | ((np.abs(u) >= 28) & (v > 152))))
lab, k = nd.label(land)
for i in range(1, k + 1):
    if (lab == i).sum() < 60: land[lab == i] = False
e = np.minimum(np.minimum(x, y), np.minimum(N - 1 - x, N - 1 - y)); land &= e >= 3
G = np.full((N, N), '~', '<U1'); G[land] = ','
G[land & (n2 > .58)] = '*'; G[land & (n3 > .66)] = 'f'
dl = nd.distance_transform_edt(land); G[land & (dl <= 1.3 + n2 * 2.2)] = '.'
# 산호 바위: 바깥 둘레를 따라 군데군데
for cu, cv, a, b in [(66, 128, 5, 7), (74, 104, 5, 8), (58, 62, 7, 4), (22, 38, 9, 4), (-24, 40, 8, 4), (-60, 60, 7, 5), (-72, 104, 5, 9), (-62, 138, 6, 6), (44, 92, 4, 4), (-46, 96, 4, 5)]:
    G[land & (dl > 1) & (((u - cu) / a) ** 2 + ((v - cv) / b) ** 2 + (n1 - .5) * 1.3 + (n2 - .5) * 1.1 < 1)] = '^'
q = ((u + 52) / 5.) ** 2 + ((v - 106) / 5.) ** 2 + (n1 - .5) * .6; G[land & (q < 2.6)] = 'f'; G[land & (q < 1)] = 'w'      # 머로드 늪
for ch, m in (('^', 6), ('w', 8), ('f', 5)):
    lab, k = nd.label(G == ch)
    for i in range(1, k + 1):
        if (lab == i).sum() < m: G[lab == i] = ','
mid = (np.abs(u) < 21) & (v > 134) & (v < 162) & land; G[mid & (G != '.')] = ','
G[isle & (G != '~') & (G != '.')] = ','
def at(uu, vv): return (uu + vv) // 2, (vv - uu) // 2
def road(pts):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for s in range(n + 1):
            X, Y = round(ax + (bx - ax) * s / n), round(ay + (by - ay) * s / n)
            if G[Y, X] not in '~w': G[Y, X] = '='
def clear(X, Y, ww, hh, m=1):
    for b in range(Y - m, Y + hh + m):
        for a in range(X - m, X + ww + m):
            if land[b, a]: G[b, a] = ','
# 이야기 자리 (이름, 칸, 크기)
SPOT = {'cave': (*at(60, 130), 3), 'shaman_hut': (*at(64, 104), 3), 'bathyscaphe': (*at(54, 72), 4), 'lighthouse': (*at(22, 54), 3), 'big_bath': (*at(-22, 54), 4),
        'dzu_hut': (*at(50, 118), 3), 'coral_bed': (*at(-62, 130), 3), 'murlod_camp': (*at(-68, 94), 3), 'portal': (*at(-54, 72), 4), 'sister': (*at(0, 95), 5)}
for k_, (X, Y, ww) in SPOT.items():
    bad = sum(not land[b, a] for b in range(Y, Y + ww) for a in range(X, X + ww))
    if bad: print('이야기 자리가 물에 걸림', k_, bad)
    clear(X, Y, ww, ww)
# 다리: 물길 4칸 + 양쪽 1칸 = 6칸, 폭 2칸 (이름, 칸, 가로, 세로)
BR = {'bridge_e': (84, 45, 2, 6), 'bridge_w': (45, 84, 6, 2), 'bridge_ne': (53, 13, 6, 2), 'bridge_nw': (13, 53, 2, 6)}
for k_, (X, Y, ww, hh) in BR.items():
    ends = [land[Y, X], land[Y + hh - 1, X + ww - 1]]
    if not all(ends): print('다리 끝이 물', k_, ends, 'u,v', X - Y, X + Y)
    for b in range(Y - (ww > 2), Y + hh + (ww > 2)):
        for a in range(X - (hh > 2), X + ww + (hh > 2)):
            if G[b, a] in '^f*w': G[b, a] = ','
mx, my = at(0, 144)
road([(mx - 8, my + 5), (mx + 9, my + 5)]); road([(mx + 1, my + 5), (mx + 1, my + 11)])
open(f'{D}/map_atoll.txt', 'w').write('\n'.join(''.join(q) for q in G) + '\n')
sx, sy = mx - 14, my - 14
used = set(); OB = []
def block(X, Y, ww, hh): used.update((X + i, Y + j) for i in range(ww) for j in range(hh))
B = [['main', mx, my, 4], ['warehouse', mx - 6, my + 1, 3], ['hut', mx + 6, my + 1, 1]]
for (_, X, Y, _l), s in zip(B, (4, 3, 2)): block(X - 1, Y - 1, s + 2, s + 2)
SZ = {o['id']: o.get('size', [1, 1]) for o in json.load(open(f'{D}/obstacles.json'))['list']}
rnd = random.Random(21); uid = 7_000_001
infr = (u >= START[0]) & (u < START[2]) & (v >= START[1]) & (v < START[3])
cand = [(int(a), int(b)) for b, a in np.argwhere(infr)]
def put(t, cnt, ok=lambda X, Y: True, gap=0, on=',*f'):
    global uid
    ww, hh = SZ[t]; c = 0
    for X, Y in cand:
        if c >= cnt: break
        cells = [(X + i, Y + j) for i in range(-gap, ww + gap) for j in range(-gap, hh + gap)]
        if any(q in used or not (0 <= q[0] < N and 0 <= q[1] < N) for q in cells) or any(G[Y + j, X + i] not in on or not infr[Y + j, X + i] for i in range(ww) for j in range(hh)) or not ok(X, Y): continue
        OB.append([t, X, Y, uid]); uid += 1; c += 1; used.update((X + i, Y + j) for i in range(ww) for j in range(hh))
    if c < cnt: print('덜 놓임', t, c, cnt)
far = lambda X, Y: max(abs(X - mx - 1), abs(Y - my - 3)) > 8
cand.sort(key=lambda q: abs(q[0] - q[1] - 16) + abs(q[0] + q[1] - 160)); put('leaf_ship', 1, on='~')
for t, c, f, g in (('huge_stone', 1, far, 1), ('big_tree', 1, far, 1), ('big_stone', 3, far, 0), ('stone', 8, None, 0), ('tree', 20, far, 0), ('apple_tree', 5, far, 0), ('berry_bush', 4, None, 0), ('bush', 9, None, 0), ('stump', 3, None, 0), ('chest', 1, far, 0)):
    rnd.shuffle(cand); put(t, c, f or (lambda X, Y: True), g)
EX = [[('reef_bridge_x' if ww > 2 else 'reef_bridge_y'), X, Y, 7100001 + i] for i, (X, Y, ww, hh) in enumerate(BR.values())] + [['sister_1', *SPOT['sister'][:2], 7100011], ['duri_ruin', *SPOT['dzu_hut'][:2], 7100012]]
json.dump({'_note': 'make_island4.py', 'spots': SPOT, 'extra': EX, 'buildings': B, 'obstacles': OB}, open(f'{D}/start_layout_atoll.json', 'w'), ensure_ascii=False, indent=0)
json.dump({'_note': '산호고리 섬 영토 (새로 설계)', 'startArea': [sx, sy, sx + 28, sy + 31], 'startFrame': START, 'territories': [
    {'id': f'a{i}', 'no': i, 'name': n, 'size': f'{(a[2]-a[0])//2}x{(a[3]-a[1])//2}', 'gold': g, 'workers': ww, 'time': t, 'area': a, 'est': True} for i, n, a, g, ww, t in TERR]},
    open(f'{D}/territories_atoll.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter; print('땅', int(land.sum()), Counter(G.ravel()), '시작 땅 물건', len(OB))
for i, n, a, *_ in TERR: print(i, n, int((land & (u >= a[0]) & (u < a[2]) & (v >= a[1]) & (v < a[3])).sum()), end=' / ')
from PIL import Image
C = {'~': (60, 170, 215), '.': (252, 236, 222), ',': (126, 206, 150), '*': (150, 220, 150), 'f': (70, 160, 110), '^': (226, 130, 140), 'w': (60, 205, 215), '=': (226, 190, 160)}
im = np.zeros((2 * N, 2 * N, 3), np.uint8) + 30
for b in range(N):
    for a in range(N):
        U = a - b + N; V = a + b; im[V, max(U - 1, 0):U + 1] = C[G[b, a]]
for t in [START] + [q[2] for q in TERR]:
    a0, b0, a1, b1 = [max(0, min(2 * N - 1, z)) for z in (t[0] + N, t[1], t[2] + N, t[3])]; im[b0, a0:a1] = im[b1, a0:a1] = (220, 40, 40); im[b0:b1, a0] = im[b0:b1, a1] = (220, 40, 40)
for t, X, Y, _ in OB: im[X + Y, X - Y + N] = (200, 90, 0)
for X, Y, ww, hh in BR.values():
    for b in range(hh):
        for a in range(ww): im[X + a + Y + b, X + a - Y - b + N - 1:X + a - Y - b + N + 1] = (120, 60, 20)
for X, Y, ww in SPOT.values():
    for b in range(ww):
        for a in range(ww): im[X + a + Y + b, X + a - Y - b + N] = (90, 40, 160)
Image.fromarray(im).resize((8 * N, 4 * N), 0).save('/tmp/map4.png')
