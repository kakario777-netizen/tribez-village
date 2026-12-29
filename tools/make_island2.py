"""눈꽃 섬(2번 섬) — 새로 설계한 지형. 원작 지형 표가 없어 모양은 직접 정함 (영토 값 일부만 원작 확인: 20,000 / 80,000 / 120,000)
 → godot/data/map_snow.txt, territories_snow.json, start_layout_snow.json
 다음: python3 tools/godot_bake.py snow
지형 문자는 1섬과 같음: ~ 바다 . 바닷가 얼음모래 , 눈밭 * 포근한 눈 f 숲 ^ 바위 w 언 호수 = 다져진 눈길
좌표: 영토는 화면에서 반듯한 네모 = (u=x-y, v=x+y)
"""
import json, os, random
import numpy as np
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot/data')
N = 104
y, x = np.mgrid[:N, :N]; u = x - y; v = x + y
def noise(seed, s):
    a = nd.gaussian_filter(np.random.default_rng(seed).random((N, N)), s); return (a - a.min()) / (a.max() - a.min())
n1, n2, n3 = noise(41, 7.5), noise(42, 2.6), noise(43, 2.4)

START = [-30, 92, 28, 140]
# 번호, 이름, [왼, 위, 오른, 아래], 금, 일꾼, 시간
TERR = [
    (1, "눈사람 언덕", [28, 92, 54, 140], 12000, 3, "0:30:00"),
    (2, "얼음 호숫가", [-56, 92, -30, 140], 15000, 3, "1:00:00"),
    (3, "불탄 집터", [-30, 66, 0, 92], 20000, 3, "2:00:00"),
    (4, "솔숲", [0, 66, 28, 92], 35000, 4, "3:00:00"),
    (5, "이글루 마을", [28, 66, 100, 92], 55000, 4, "4:00:00"),
    (6, "서리 골짜기", [-100, 66, -30, 92], 80000, 5, "6:00:00"),
    (7, "얼음에 갇힌 배", [54, 92, 100, 140], 120000, 5, "8:00:00"),
    (8, "하얀 돌산", [-26, 40, 14, 66], 150000, 5, "10:00:00"),
    (9, "바람 고개", [14, 40, 100, 66], 300000, 5, "12:00:00"),
    (10, "잠든 우상의 땅", [-100, 40, -26, 66], 250000, 5, "14:00:00"),
    (11, "물개 바닷가", [-6, 140, 100, 200], 250000, 5, "10:00:00"),
    (12, "조개 바닷가", [-100, 92, -56, 140], 160000, 5, "8:00:00"),
    (13, "고요한 물굽이", [-100, 140, -6, 200], 280000, 5, "12:00:00"),
]
# 섬: 옆으로 넓은 덩어리 + 서쪽·동남쪽에서 파고드는 물굽이
r = ((u - 2) / 80.) ** 2 + ((v - 100) / 66.) ** 2
h = 1.08 - r + (n1 - .5) * .75 + (n2 - .5) * .12
def inlet(cu, cv, du, dv, L, w):      # (cu,cv) 바다 쪽 입구에서 (du,dv) 방향으로 L 만큼 파고듦
    k = np.hypot(du, dv); du, dv = du / k, dv / k; a = (u - cu) * du + (v - cv) * dv; b = (u - cu) * -dv + (v - cv) * du + (n1 - .5) * 16
    return np.where((a > -20) & (a < L), np.clip(1 - np.abs(b) / (w * (1.1 - a / L * .75)), 0, 1), 0)
h -= 1.6 * inlet(-84, 84, 1, .1, 40, 9); harbor = inlet(4, 176, .12, -1, 52, 11); h -= 1.8 * harbor
st = (u >= START[0]) & (u < START[2]) & (v >= START[1]) & (v < START[3] - 4) & (harbor < .2)
land = (h > .2) | st
lab, k = nd.label(land); land = lab == 1 + int(np.argmax(nd.sum(land, lab, range(1, k + 1)))); land = nd.binary_fill_holes(land)
e = np.minimum(np.minimum(x, y), np.minimum(N - 1 - x, N - 1 - y)); land &= e >= 3
G = np.full((N, N), '~', '<U1'); G[land] = ','
G[land & (n3 > .61)] = 'f'; G[land & (n3 < .24)] = '*'
dl = nd.distance_transform_edt(land); G[land & (dl <= 1.4 + n2 * 2)] = '.'
# 북쪽 산줄기, 영토 사이 바위 등성이
north = land & (v < 46 + (n1 - .5) * 26); G[north] = '^'
for cu, cv, a, b in [(-14, 97, 13, 3.4), (12, 58, 6, 6), (-44, 74, 5, 8), (40, 108, 5, 5), (62, 84, 8, 4), (-10, 52, 10, 4), (-62, 112, 5, 7)]:
    G[land & (((u - cu) / a) ** 2 + ((v - cv) / b) ** 2 + (n1 - .5) * 1.5 + (n2 - .5) * 1.1 < 1)] = '^'
# 언 호수
for cu, cv, a, b in [(-42, 108, 8, 9), (44, 78, 8, 6), (16, 78, 4, 3)]:
    G[land & (((u - cu) / a) ** 2 + ((v - cv) / b) ** 2 + (n1 - .5) * .9 < 1)] = 'w'
for ch, m in (('^', 5), ('w', 8)):
    lab, k = nd.label(G == ch)
    for i in range(1, k + 1):
        if (lab == i).sum() < m: G[lab == i] = ','
# 시작 땅: 가운데는 짓기 좋게 비움, 나무는 가장자리만
mid = (np.abs(u + 1) < 21) & (v > 103) & (v < 132); G[mid & ((G == 'f') | (G == '.'))] = ','
def at(uu, vv): return (uu + vv) // 2, (vv - uu) // 2
def road(pts):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for s in range(n + 1): G[round(ay + (by - ay) * s / n), round(ax + (bx - ax) * s / n)] = '='
HX, HY = 29, 45                             # 불탄 집 (3x3), 둘레를 비움
for b in range(HY - 3, HY + 6):
    for a in range(HX - 3, HX + 6): G[b, a] = ','
IG = [(75, 26), (83, 41)]                    # 머로드 얼음집 (눈사람 언덕)
for X, Y in IG:
    for b in range(Y - 1, Y + 3):
        for a in range(X - 1, X + 3): G[b, a] = ','
SX, SY = 90, 16                             # 얼음에 갇힌 배 (5x5): 언 호수 한가운데
G[land & (((u - 74) / 11) ** 2 + ((v - 109) / 10) ** 2 + (n2 - .5) * .5 < 1)] = 'w'
CX, CY = 93, 34                             # 김이 나는 동굴
for b in range(CY - 2, CY + 5):
    for a in range(CX - 2, CX + 5):
        if land[b, a]: G[b, a] = ','
MR = [at(-10, 58), at(-16, 62), at(2, 60), at(6, 50)]     # 하얀 돌산: 대리석 돌더미 (2x2)
for X, Y in MR:
    for b in range(Y - 1, Y + 3):
        for a in range(X - 1, X + 3):
            if land[b, a]: G[b, a] = ','
IDOL = (9, 44); TENT = (11, 40); RS = [(15, 44), (14, 47), (11, 50)]      # 잠든 우상의 땅: 우상 5x5, 선장의 천막 3x3, 길을 막은 바위 3x3 (지형은 안 바꿈: 바꾸면 숲 배치가 통째로 달라져 예전 저장이 흔들림)
mx, my = at(2, 114)                       # 본관 왼쪽 위 칸
road([(mx - 7, my + 5), (mx + 9, my + 5)]); road([(mx + 1, my + 5), (mx + 1, my + 13)])
open(f'{D}/map_snow.txt', 'w').write('\n'.join(''.join(q) for q in G) + '\n')

sx, sy = mx - 14, my - 14                 # 물건 배치 기준 네모 (오로라 자리 = 왼쪽 아래 +25)
used = set(); OB = []
def block(X, Y, w, hh): used.update((X + i, Y + j) for i in range(w) for j in range(hh))
B = [['main', mx, my, 1], ['warehouse', mx - 6, my + 1, 1], ['hut', mx + 6, my + 1, 1]]
for (_, X, Y, _l), s in zip(B, (4, 3, 2)): block(X - 1, Y - 1, s + 2, s + 2)
SZ = {o['id']: o.get('size', [1, 1]) for o in json.load(open(f'{D}/obstacles.json'))['list']}
block(sx, sy + 25, 5, 5)                  # 오로라 자리
rnd = random.Random(8); uid = 5_000_001
infr = (u >= START[0]) & (u < START[2]) & (v >= START[1]) & (v < START[3])
cand = [(int(a), int(b)) for b, a in np.argwhere(infr)]
def put(t, cnt, ok=lambda X, Y: True, gap=0):
    global uid
    w, hh = SZ[t]; c = 0; rnd.shuffle(cand)
    for X, Y in cand:
        if c >= cnt: break
        cells = [(X + i, Y + j) for i in range(-gap, w + gap) for j in range(-gap, hh + gap)]
        if any(q in used or not (0 <= q[0] < N and 0 <= q[1] < N) for q in cells) or any(G[Y + j, X + i] not in ('~' if t == 'raft' else ',*f') or not infr[Y + j, X + i] for i in range(w) for j in range(hh)) or not ok(X, Y): continue
        OB.append([t, X, Y, uid]); uid += 1; c += 1; used.update((X + i, Y + j) for i in range(w) for j in range(hh))
    if c < cnt: print('덜 놓임', t, c, cnt)
far = lambda X, Y: max(abs(X - mx - 1), abs(Y - my - 3)) > 8
hu, hv = 12, 130      # 뗏목: 물굽이 안쪽 물 위
cand.sort(key=lambda q: abs(q[0] - q[1] - hu) + abs(q[0] + q[1] - hv)); _sh = rnd.shuffle; rnd.shuffle = lambda q: None; put('raft', 1); rnd.shuffle = _sh
put('huge_stone', 1, far, 1); put('big_tree', 1, far, 1); put('big_snowdrift', 6, lambda X, Y: True, 1); put('snowdrift', 16, lambda X, Y: True, 1)
put('big_stone', 3, far); put('stone', 7); put('tree', 26, far); put('apple_tree', 3, far); put('berry_bush', 4); put('bush', 6); put('stump', 4); put('chest', 1, far)
json.dump({'_note': 'make_island2.py', 'extra': [['idol_broken', *IDOL, 5100041], ['captain_tent', *TENT, 5100042], *[['rockslide', X, Y, 5100043 + i] for i, (X, Y) in enumerate(RS)], *[['marble_rock', X, Y, 5100031 + i] for i, (X, Y) in enumerate(MR)], ['ice_ship', SX, SY, 5100021], ['cave', CX, CY, 5100022], ['igloo', *IG[0], 5100011], ['igloo', *IG[1], 5100012], ['music_ruin', HX, HY, 5100001], ['big_snowdrift', HX + 4, HY + 1, 5100002], ['snowdrift', HX - 2, HY + 4, 5100003], ['snowdrift', HX + 1, HY + 5, 5100004], ['snowdrift', HX - 2, HY - 1, 5100005], ['stump', HX + 4, HY - 2, 5100006]], 'buildings': B, 'obstacles': OB}, open(f'{D}/start_layout_snow.json', 'w'), ensure_ascii=False, indent=0)
json.dump({'_note': '눈꽃 섬 영토 (새로 설계)', 'startArea': [sx, sy, sx + 28, sy + 31], 'startFrame': START, 'territories': [
    {'id': f's{i}', 'no': i, 'name': n, 'size': f'{(a[2]-a[0])//2}x{(a[3]-a[1])//2}', 'gold': g, 'workers': w, 'time': t, 'area': a, 'est': i not in (3, 6, 7)} for i, n, a, g, w, t in TERR]},
    open(f'{D}/territories_snow.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter; print('땅', int(land.sum()), Counter(G.ravel()), '시작 땅 물건', len(OB))
from PIL import Image
C = {'~': (150, 200, 225), '.': (200, 214, 226), ',': (238, 244, 252), '*': (252, 252, 255), 'f': (150, 185, 180), '^': (120, 125, 140), 'w': (120, 190, 230), '=': (170, 150, 130)}
im = np.zeros((2 * N, 2 * N, 3), np.uint8) + 30
for b in range(N):
    for a in range(N):
        U = a - b + N; V = a + b; im[V, max(U - 1, 0):U + 1] = C[G[b, a]]
for t in [START] + [q[2] for q in TERR]:
    a0, b0, a1, b1 = [max(0, min(2 * N - 1, z)) for z in (t[0] + N, t[1], t[2] + N, t[3])]; im[b0, a0:a1] = im[b1, a0:a1] = (220, 40, 40); im[b0:b1, a0] = im[b0:b1, a1] = (220, 40, 40)
for t, X, Y, _ in OB: im[X + Y, X - Y + N] = (200, 90, 0)
Image.fromarray(im).resize((8 * N, 4 * N), 0).save('/tmp/map2.png')
