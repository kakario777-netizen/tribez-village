"""고대인의 섬(1번 섬) — 원작 영토 좌표 그대로 섬 틀을 만들고, 시작 영토는 손으로 배치
 → godot/data/map_ancients.txt          지형 (문자: ~ 바다 . 모래 , 풀 * 꽃풀 f 숲바닥 ^ 바위 w 민물 = 흙길)
 → godot/data/territories_ancients.json 원작 위키 영토 표 (번호·이름·좌표·크기·비용)
 → godot/data/start_layout_ancients.json 시작 영토 건물·장애물·명소 자리 (godot_bake.py 가 읽음)

원작 좌표: 시작 영토 (0,0) 25x30, 영토 표는 위키 'Island of the Ancients' (x, y, 가로x세로).
잠긴 영토 속 지형은 위키 영토 지도를 칸별로 읽은 wiki/terr_tiles.txt 를 다듬어서 씀(없으면 노이즈).
python3 tools/make_island1.py
"""
import json, math, os, random
import numpy as np
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
DATA = os.path.join(ROOT, 'godot/data')
O = 14                      # 원작 (0,0) 이 지도에서 놓이는 자리
N = 85 + 2 * O
rnd = random.Random(2013)

# ---------------------------------------------------------------- 원작 영토 표
START = (0, 0, 25, 30)
TERR = [  # 번호, 이름, (x, y), (가로, 세로), 금, 일꾼, 시간, 보석
    (1, "비행기 지역", (25, 0), (14, 18), 10000, 3, "9:00:00", 100),   # 위키 표의 14x30 은 어두운 숲과 겹쳐서 14x18 로
    (2, "어두운 숲", (25, 18), (10, 12), 5500, 2, "3:00:00", 70),
    (3, "호랑이 지역", (6, 30), (10, 25), 10000, 5, "21:00:00", 90),
    (4, "머로드 숲", (35, 18), (10, 12), 7500, 2, "6:00:00", 80),
    (5, "신성한 숲", (16, 30), (9, 11), 30000, 4, "15:00:00", 120),
    (6, "은둔자의 오두막", (25, 30), (10, 11), 30000, 0, "0:00", 130),
    (7, "뗏목 지역", (35, 30), (15, 18), 15000, 0, "0:00", 110),
    (8, "사냥터", (16, 41), (9, 13), 45000, 5, "24:00:00", 130),
    (9, "머로드 지역", (25, 41), (10, 13), 50000, 5, "24:00:00", 150),
    (10, "외계 석상 지역", (39, 0), (13, 8), 1500000, 5, "24:00:00", 150),
    (11, "신비한 원 지역 2", (39, 8), (18, 10), 600000, 5, "24:00:00", 120),
    (12, "조종사 야영지", (45, 18), (16, 12), 400000, 5, "24:00:00", 120),
    (13, "서커스 지역", (50, 30), (10, 18), 500000, 5, "24:00:00", 120),
    (14, "신비한 원 지역 1", (60, 30), (12, 18), 600000, 0, "0:00", 140),
    (15, "연금술사 지역", (18, 54), (17, 20), 3500000, 5, "24:00:00", 160),
    (16, "폭포 지역", (35, 48), (15, 23), 1500000, 5, "24:00:00", 150),
    (18, "동쪽 벌판", (50, 48), (22, 15), 1200000, 5, "24:00:00", 100),
    (19, "옛 광산 지역", (52, 0), (16, 8), 8000000, 0, "0:00", 140),
    (20, "북동 고원", (57, 8), (16, 10), 4000000, 5, "24:00:00", 120),
    (21, "우상 지역", (61, 18), (17, 12), 5500000, 0, "0:00", 125),
    (22, "차원문 지역", (72, 30), (13, 21), 6500000, 0, "0:00", 135),
]
RECTS = [START] + [(x, y, x + w, y + h) for (_, _, (x, y), (w, h), *_r) in TERR]

# ---------------------------------------------------------------- 섬 모양
inside = np.zeros((N, N), bool)
for x0, y0, x1, y1 in RECTS:
    inside[y0 + O:y1 + O, x0 + O:x1 + O] = True
dist_out = ndimage.distance_transform_edt(~inside)          # 영토 밖 칸: 영토까지 거리
rng = np.random.default_rng(7)
nz = ndimage.gaussian_filter(rng.random((N, N)), 3.0)
nz = (nz - nz.min()) / (nz.max() - nz.min())
# 해안선을 네모 대신 구불구불하게: 영토 모양을 크게 뭉갠 뒤 노이즈로 만·곶을 만듦 (모서리는 둥글게)
nz2 = ndimage.gaussian_filter(np.random.default_rng(23).random((N, N)), 9.0)
nz2 = (nz2 - nz2.min()) / (nz2.max() - nz2.min())
soft = ndimage.gaussian_filter(inside.astype(float), 4.5)
shape = soft + (nz2 - 0.5) * 0.95 + (nz - 0.5) * 0.15 > 0.34
sx0, sy0, sx1, sy1 = START
shape[sy0 + O + 1:sy1 + O - 2, sx0 + O + 2:sx1 + O - 1] = True   # 시작 땅 안쪽은 그대로, 가장자리는 해안선 따라 들쭉날쭉
lab, n_ = ndimage.label(shape)
if n_ > 1:
    sz = ndimage.sum(shape, lab, range(1, n_ + 1))
    shape = lab == (1 + int(np.argmax(sz)))
land = ndimage.binary_fill_holes(shape)
inside = inside & land                                     # 영토 칸 중 바다가 된 곳은 물 (짓기 불가)
G = np.full((N, N), '~', dtype='<U1')
G[land] = ','
beach = land & (ndimage.distance_transform_edt(land) <= 1.6 + nz * 3.0)
G[beach] = '.'

# ---------------------------------------------------------------- 잠긴 땅 속 지형 (위키 지도 칸 읽기)
rows = open(os.path.join(ROOT, 'wiki/terr_tiles.txt')).read().split('\n')
src = np.full((N, N), '?', dtype='<U1')
for j, r in enumerate(rows):
    y = j - 5
    for i, c in enumerate(r):
        x = i - 5
        if 0 <= x + O < N and 0 <= y + O < N:
            src[y + O, x + O] = c
cat = {',': 0, 'f': 1, '^': 2, 'w': 3}
vote = np.zeros((4, N, N))
for c, k in cat.items():
    vote[k] = ndimage.uniform_filter((src == c).astype(float), 3)
known = (src != '?') & (src != 'C')
best = vote.argmax(0)
m1 = ndimage.gaussian_filter(np.random.default_rng(11).random((N, N)), 2.2)
m1 = (m1 - m1.min()) / (m1.max() - m1.min())
for y in range(N):
    for x in range(N):
        if not inside[y, x]:
            continue
        if known[y, x] or vote[:, y, x].sum() > 0.3:
            k = best[y, x]
            G[y, x] = ',f^w'[k]
        else:
            G[y, x] = 'f' if m1[y, x] > 0.55 else ','
# 민물 얼룩 정리: 작은 물 조각은 풀로
lab, n = ndimage.label(G == 'w')
for i in range(1, n + 1):
    if (lab == i).sum() < 6:
        G[lab == i] = ','
lab, n = ndimage.label(G == '^')
for i in range(1, n + 1):
    if (lab == i).sum() < 3:
        G[lab == i] = 'f'
for y in range(N):
    for x in range(N):
        if G[y, x] == ',' and m1[y, x] < 0.22:
            G[y, x] = '*'

# ---------------------------------------------------------------- 시작 영토 (원작 초반 화면을 보고 손으로)
# 왼쪽 위(북서) 바위 절벽에서 폭포가 떨어져 연못, 연못물은 서쪽 바다로.
# 북쪽 가장자리 바위 능선, 가운데 위 바위 언덕에 동굴, 동굴 오른쪽에 잠보아의 부서진 집.
# 가운데 아래 넓은 풀밭에 본관, 서쪽 연못 아래 창고, 그 사이 큰 나무.
S = [
    # 0         1         2
    # 0123456789012345678901234
    "^^^^^^^^^^^^^^^^^^^^^^^^^",  # 0
    "^^^^^^^^^^^^^^^^^^^^^^^^^",  # 1
    "^^^^^^^^^f^^^fff^^^^^f^^^",  # 2
    "^^^^^^^^fff,,ff,,f^,,ff,f",  # 3
    "^^^^^^^ff,,,,,,,,,,,,,,,,",  # 4
    "^^^^^^^f,,,,*,,,,,,,,,f,,",  # 5
    "^^^^w^^f,,,*,,,,,,,,,,,,f",  # 6
    "^^^^w^^,,,,,,,^^^^,,,,,,,",  # 7
    "^^^^w^^,,,,,,^^^^^^,,,,,,",  # 8
    "^^^^w^^,,,,,,^^^^^^^,,,,,",  # 9
    "^^^ww^^,,,,,,^^^^^^,,,,,,",  # 10
    "^^^ww^f,,,,,,^,,,^,,,,,,,",  # 11
    "^^^www^,,,,,,,,,,,,,,,,,,",  # 12
    "^^wwwww.,,,,,,,,,,,,,,,,,",  # 13
    "^.wwwwww.,,,,,,,,,,,,,,,,",  # 14
    "..wwwwww.,,,,,,,,,,,,,,,,",  # 15
    "wwwwwwww.,,,,,,,,,,,,,,,,",  # 16
    "wwwwwww.,,,,,,,,,,,,,,,,,",  # 17
    "..wwww.,,,,,,,,,,,,,,,,,,",  # 18
    "..,..,,,,,,,,,,,,,,,,,,,,",  # 19
    "..,,,,,,,,,,,,,,,,,,,,,,,",  # 20
    ".,,,,,,,,,,,,,,,,,,,,,,,,",  # 21
    ".,,,,,,,,,,,,,,,,,,,,,,,,",  # 22
    ".,,,,,,,,,,,,,,,,,,,,,,,,",  # 23
    ".,,,,,,,,,,,,,,,,,,,,,,,,",  # 24
    ".,,,,,,,,,,,,,,,,,,,,,,,,",  # 25
    ".,,*,,,,,,,,,,,,,,,,,,,,,",  # 26
    ".,,**,,,,,,,,,,,,,,,,,*,,",  # 27
    ".,,,,,,,,,,,,,,,,,,,,,**,",  # 28
    ".,,,,,,,,,,,,,,,,,,,,,,,,",  # 29
]
assert len(S) == 30 and all(len(r) == 25 for r in S)
for y, r in enumerate(S):
    for x, c in enumerate(r):
        if c == ',':
            v = m1[y + O, x + O]
            c = 'f' if v > 0.72 else ('*' if v < 0.2 else ',')
        G[y + O, x + O] = c
# 시작 영토 바깥 북·서쪽 해안: 절벽 바로 바깥은 바다
for x in range(-3, 26):
    for y in range(-3, 0):
        G[y + O, x + O] = '~' if y < -1 else '.'
for y in range(-3, 30):
    for x in range(-3, 0):
        G[y + O, x + O] = '~' if x < -1 or y < 13 else '.'
for y in range(13, 19):           # 연못 물이 바다로 흘러 나감
    if S[y][0] == 'w':
        G[y + O, O - 1] = 'w'; G[y + O, O - 2] = 'w'

# 북쪽은 바다가 아니라 본토 바위 고원(원작처럼 섬이 어딘가에 붙어 있는 느낌, 나중에 동굴 콘텐츠)
cols = np.where(land[O:, :].any(axis=0))[0]
cx0, cx1 = int(cols.min()), int(cols.max())
_wv = ndimage.gaussian_filter(np.random.default_rng(31).random(N), 3.0)
_wv = (_wv - _wv.min()) / (_wv.max() - _wv.min())
for x in range(cx0 - 2, cx1 + 3):
    edge_y = O + int(round((_wv[x] - 0.5) * 4))          # 바위 고원 아래 끝을 물결치게 (일자 경계 X)
    for y in range(0, edge_y):
        # 바다 쪽 양 끝도 둥글게 깎음 (네모로 툭 잘리지 않게)
        cut = (cx0 - 2 + (O - y) * 0.0 + _wv[y] * 5) if x < cx0 + 6 else None
        if x < cx0 + 4 and x < cx0 - 2 + int(_wv[y % N] * 6) + max(0, (y - O + 6) // 2):
            continue
        if x > cx1 - 2 and x > cx1 + 2 - int(_wv[(y * 7) % N] * 6) - max(0, (y - O + 6) // 2):
            continue
        if G[y, x] != '~' or y < O:
            G[y, x] = '^'
for y in range(O, O + 13):          # 시작 땅 서쪽 위(폭포 절벽 뒤)도 바위
    for x in range(cx0 - 2, O - 1 + int(round((_wv[y] - 0.5) * 3))):
        G[y, x] = '^'

# 흙길: 본관 앞 → 서쪽 창고 쪽, 남쪽 경계 쪽, 동쪽 비행기 지역 쪽 (원작 초반 흙길)
def road(pts):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for s in range(n + 1):
            x = round(ax + (bx - ax) * s / n); y = round(ay + (by - ay) * s / n)
            G[y + O, x + O] = '='


road([(16, 22), (11, 22), (11, 21)])
road([(12, 22), (12, 29)])
road([(20, 22), (24, 22)])
road([(16, 22), (21, 22)])

# ---------------------------------------------------------------- 시작 영토 물건 (원작 초반 자리)
B = [["main", 16, 18, 1], ["warehouse", 6, 21, 1]]
OB = []
uid = 1


NPC_ZONE = (0, 25, 5, 5)   # 오로라 집 자리 (시작 땅 남서쪽 해안 끝, 건축 불가)


def ob(t, x, y):
    global uid
    zx, zy, zw, zh = NPC_ZONE
    if zx <= x < zx + zw and zy <= y < zy + zh:
        return
    OB.append([t, x + O, y + O, uid]); uid += 1


ob('cave', 14, 11)            # 바위 언덕 앞 동굴 (나중에 '동굴 탐험' 퀘스트)
ob('jamboa_ruin', 20, 8)      # 잠보아의 부서진 집 (나중에 '잠보아의 집 고치기')
ob('big_tree', 10, 18)        # 마을 가운데 큰 나무 (퀘스트 '큰 나무 베기')
for x, y in [(12, 17), (13, 16), (14, 17)]:
    ob('berry_bush', x, y)    # 큰 나무 오른쪽 위 산딸기 덤불
for x, y in [(8, 18), (7, 20), (9, 16)]:
    ob('apple_tree', x, y)    # 연못가 사과나무
for x, y in [(2, 22), (3, 24), (2, 26)]:
    ob('stone', x, y)         # 창고 왼쪽 흰 돌무더기
ob('big_stone', 3, 20)
for x, y in [(11, 13), (12, 14), (10, 12), (17, 14), (19, 13), (22, 12), (23, 15)]:
    ob('stone', x, y)         # 동굴 둘레 돌무더기
ob('big_stone', 20, 14)
ob('big_stone', 4, 25)
ob('chest', 5, 23)          # 창고 옆 수수께끼 상자
ob('huge_stone', 20, 4)      # 잠보아의 집 옆 아주 큰 바위 ('땅 고르기')
for x, y in [(15, 15), (16, 14), (18, 16), (8, 12), (9, 10), (8, 8), (10, 5), (13, 4), (16, 5),
             (24, 4), (24, 7), (23, 10), (24, 17), (23, 19), (22, 25), (23, 27), (19, 28),
             (14, 28), (9, 28), (5, 28), (4, 27), (7, 26), (21, 17), (7, 10), (9, 14)]:
    ob('tree', x, y)
for x, y in [(17, 25), (15, 27), (8, 25), (20, 20), (13, 20)]:
    ob('stump', x, y)
for x, y in [(11, 8), (18, 4), (21, 3), (24, 12), (16, 26), (6, 27), (10, 26)]:
    ob('bush', x, y)
for x, y in [(12, 6), (15, 6), (18, 6), (22, 21), (24, 21), (18, 27), (11, 27), (13, 25), (9, 21), (6, 24),
             (9, 24), (15, 20), (21, 26), (24, 25), (4, 22), (19, 5), (19, 10), (12, 10)]:
    ob('grass', x, y)

EXTRA = []   # 시작 영토 밖(잠긴 땅)에 원작 자리대로 놓는 것: 비행기 지역
for t, x, y in [('airplane', 27, 5), ('murlod_hut', 34, 10), ('gold_vein', 36, 3), ('gold_vein', 31, 14), ('gold_vein', 37, 15)]:
    EXTRA.append([t, x + O, y + O, 3_000_000 + len(EXTRA)])
OB = [o for o in OB if G[o[2], o[1]] not in ('~', 'w')] if OB and isinstance(OB[0], list) else OB
json.dump({"_note": "make_island1.py — 시작 영토 손 배치 (지도 좌표)", "extra": EXTRA, "buildings": B and [[b[0], b[1] + O, b[2] + O, b[3]] for b in B],
           "obstacles": OB}, open(os.path.join(DATA, 'start_layout_ancients.json'), 'w'), ensure_ascii=False, indent=0)

# 지도 가장자리에서 땅이 칼로 자른 듯 끊기지 않게: 끝 몇 칸은 바다, 그 안쪽은 모래
for y in range(N):
    for x in range(N):
        e = min(x, N - 1 - x, N - 1 - y) + (_wv[(x * 3 + y) % N] - 0.5) * 3      # 위쪽(본토 바위)은 그대로
        if G[y, x] != '~' and G[y, x] != '^' and e < 5:
            G[y, x] = '~' if e < 3 else '.'

with open(os.path.join(DATA, 'map_ancients.txt'), 'w') as fp:
    fp.write('\n'.join(''.join(r) for r in G) + '\n')

# 탐험 시간: 원작(9~24시간)은 초반에 너무 길어서, 싼 영토부터 30분·1시간·2시간… 순으로 늘어나게
_LADDER = ["0:30:00", "1:00:00", "2:00:00", "3:00:00", "4:00:00", "6:00:00", "8:00:00", "10:00:00", "12:00:00",
           "14:00:00", "16:00:00", "18:00:00", "20:00:00", "22:00:00", "24:00:00"]
_timed = sorted([t for t in TERR if t[6] not in ("0:00", "0")], key=lambda t: t[4])
_RANK = {t[0]: i for i, t in enumerate(_timed)}
# 화면에서 반듯한 네모가 되는 영토 자리: (x-y, x+y) 좌표 [왼, 위, 오른, 아래] (원작 좌표 기준, 바깥쪽 것은 바다 끝까지)
FRAME = {"t1": [16, 6, 36, 54],
         "t10": [36, 6, 113, 54],
         "t3": [-113, 54, -22, 76],
         "t5": [-22, 54, -10, 76],
         "t6": [-10, 54, 1, 76],
         "t2": [1, 54, 16, 76],
         "t4": [16, 54, 27, 76],
         "t11": [27, 54, 43, 76],
         "t19": [43, 54, 113, 76],
         "t8": [-113, 76, -24, 98],
         "t9": [-24, 76, -11, 98],
         "t7": [-11, 76, 12, 98],
         "t12": [12, 76, 30, 98],
         "t20": [30, 76, 46, 98],
         "t21": [46, 76, 113, 98],
         "t15": [-113, 98, -22, 124],
         "t16": [-22, 98, 4, 124],
         "t13": [4, 98, 18, 124],
         "t14": [18, 98, 35, 124],
         "t22": [35, 98, 113, 124],
         "t18": [-113, 124, 113, 200]}
START_FRAME = (-42, 6, 16, 54)


def frame(r):
    return [r[0], r[1] + 2 * O, r[2], r[3] + 2 * O]


terr = []
for (i, name, (x, y), (w, h), gold, workers, time, gems) in TERR:
    if i in _RANK:
        time = _LADDER[min(_RANK[i], len(_LADDER) - 1)]
    terr.append({"id": f"t{i}", "no": i, "name": name, "size": f"{w}x{h}", "gold": gold, "workers": workers,
                 "time": time, "area": frame(FRAME[f"t{i}"]), "old": [x + O, y + O, x + w + O, y + h + O], "est": False,
                 "orig": [x, y]})
json.dump({"_note": "원작 위키 영토 표 (좌표 + %d 만큼 밀어서 지도에 놓음). 23번부터는 좌표가 없어 아직 안 넣음" % O,
           "offset": O, "startArea": [START[0] + O, START[1] + O, START[2] + O, START[3] + O], "startFrame": frame(START_FRAME), "territories": terr},
          open(os.path.join(DATA, 'territories_ancients.json'), 'w'), ensure_ascii=False, indent=1)
print('map', N, 'land', int(land.sum()), 'territories', len(terr), 'start objects', len(OB))
