"""고대인의 섬 큰 지도 생성기 (160x160)
 → app/src/main/assets/data/map_ancients.txt
 → app/src/main/assets/data/territories_ancients.json  (확장 영토 목록)

원작처럼 마름모 화면을 땅이 거의 다 채우고, 바다는 가장자리에만 얇게.
내부는 개척 전 자연 상태: 숲·풀밭·꽃밭, 북쪽 바위 능선과 폭포, 호수 여러 개,
굽이치는 강, 바위 언덕 덩어리. 길·건물 없음.

문자: ~ 바다  . 모래  , 풀  * 꽃풀  f 숲바닥  ^ 바위  w 민물
python3 tools/make_map.py
"""
import json
import math
import random

N = 160
START = (14, 30, 38, 54)          # 시작 영토 x0,y0,x1,y1 (원작처럼 화면 왼쪽 위)
rnd = random.Random(2012)


def noise_field(seed, scale):
    r = random.Random(seed)
    g = {}
    def lat(i, j):
        if (i, j) not in g:
            g[(i, j)] = r.random()
        return g[(i, j)]
    def f(x, y):
        x /= scale; y /= scale
        i, j = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - i, y - j
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = lat(i, j) + (lat(i + 1, j) - lat(i, j)) * sx
        b = lat(i, j + 1) + (lat(i + 1, j + 1) - lat(i, j + 1)) * sx
        return a + (b - a) * sy
    return f


def fbm(f1, f2, f3, x, y):
    return f1(x, y) * 0.6 + f2(x, y) * 0.3 + f3(x, y) * 0.1


n1, n2, n3 = noise_field(1, 14.0), noise_field(2, 6.0), noise_field(3, 2.5)
m1, m2 = noise_field(11, 9.0), noise_field(12, 4.0)
G = [['~'] * N for _ in range(N)]


def inb(x, y):
    return 0 <= x < N and 0 <= y < N


def in_start(x, y, pad=0):
    return START[0] - pad <= x < START[2] + pad and START[1] - pad <= y < START[3] + pad


# 1) 땅: 가장자리 3~9칸만 바다 (만·곶이 생기게 노이즈)
for y in range(N):
    for x in range(N):
        edge = min(x, y, N - 1 - x, N - 1 - y)
        limit = 4 + fbm(n1, n2, n3, x, y) * 7
        if edge > limit:
            G[y][x] = ','

# 2) 해변
def ring(ch_from, ch_to, prob=1.0, near='~'):
    out = []
    for y in range(N):
        for x in range(N):
            if G[y][x] in ch_from and any(inb(x + i, y + j) and G[y + j][x + i] == near
                                          for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if rnd.random() < prob:
                    out.append((x, y))
    for x, y in out:
        G[y][x] = ch_to


ring(',', '.')
ring(',', '.', 0.5, '.')

# 3) 숲바닥·꽃밭 얼룩
for y in range(N):
    for x in range(N):
        if G[y][x] == ',':
            v = m1(x, y) * 0.7 + m2(x, y) * 0.3
            if v > 0.63:
                G[y][x] = 'f'
            elif v < 0.27:
                G[y][x] = '*'


def blob(cx, cy, r, ch, rough=0.35, only=',*f.', keep_start=True):
    for y in range(int(cy - r * 1.8) - 1, int(cy + r * 1.8) + 2):
        for x in range(int(cx - r * 1.8) - 1, int(cx + r * 1.8) + 2):
            if not inb(x, y) or (keep_start and in_start(x, y)):
                continue
            d = math.hypot(x - cx, y - cy)
            if d <= r * (1 + (n3(x * 1.7, y * 1.7) - 0.5) * rough * 2) and G[y][x] in only:
                G[y][x] = ch


# 4) 북쪽(위 두 가장자리) 바위 능선 — 군데군데 끊김
for i in range(N):
    for (x, y) in ((i, 0), (0, i)):
        pass
for y in range(N):
    for x in range(N):
        if G[y][x] == '~' or in_start(x, y, 1):
            continue
        dx = x - 6 - n2(0, y) * 6
        dy = y - 6 - n2(x, 0) * 6
        if (dy < 3 and x > 8 and n1(x * 0.7, 3) > 0.32) or (dx < 3 and y > 8 and n1(3, y * 0.7) > 0.32):
            G[y][x] = '^'

# 5) 바위 언덕 덩어리 (땅을 자연스럽게 나눔)
for k in range(70):
    for _ in range(50):
        cx, cy = rnd.uniform(12, N - 12), rnd.uniform(12, N - 12)
        if not in_start(int(cx), int(cy), 4) and G[int(cy)][int(cx)] in ',*f':
            break
    blob(cx, cy, rnd.uniform(1.4, 4.2), '^')

# 6) 물: 시작 영토 연못(폭포), 큰 호수들
blob(START[0] + 4, START[1] + 3.5, 2.2, 'w', 0.15, ',*f.^', keep_start=False)
for x in range(0, START[0] + 2):
    if G[START[1] + 3][x] in '^,*f.':
        G[START[1] + 3][x] = 'w'
lakes = [(78, 70, 8.5), (122, 116, 6.5), (56, 122, 5.0), (118, 46, 5.5), (92, 136, 4.0)]
for (cx, cy, r) in lakes:
    blob(cx, cy, r, 'w', 0.25, ',*f.^')


def river(points, width=2):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        steps = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for s in range(steps + 1):
            t = s / steps
            px = ax + (bx - ax) * t + (n2(ay + t * 30, bx) - 0.5) * 6
            py = ay + (by - ay) * t + (n2(ax, by + t * 30) - 0.5) * 6
            for kx in range(width):
                for ky in range(width):
                    xx, yy = int(round(px)) + kx, int(round(py)) + ky
                    if inb(xx, yy) and G[yy][xx] != '~' and not in_start(xx, yy):
                        G[yy][xx] = 'w'


# 북쪽 능선 폭포 → 큰 호수, 큰 호수 → 남쪽·동쪽 바다, 호수끼리 연결
river([(66, 4), (70, 30), (74, 50), (78, 64)], 2)
river([(80, 78), (74, 100), (62, 116), (56, 122)], 2)
river([(56, 126), (52, 145), (50, N)], 2)
river([(86, 70), (104, 64), (118, 50)], 2)
river([(122, 52), (140, 60), (N, 66)], 2)
river([(84, 76), (104, 98), (122, 112)], 2)
river([(126, 120), (138, 140), (150, N)], 2)
river([(94, 134), (100, 150), (104, N)], 1)
river([(20, 70), (30, 92), (26, 120), (8, 140)], 1)

# 강가 모래 둔치
out = []
for y in range(N):
    for x in range(N):
        if G[y][x] in ',*f' and any(inb(x + i, y + j) and G[y + j][x + i] == 'w' for i in (-1, 0, 1) for j in (-1, 0, 1)):
            if rnd.random() < 0.45 and not in_start(x, y):
                out.append((x, y))
for x, y in out:
    G[y][x] = '.'

# 시작 영토 가운데(본관·창고 자리)는 풀밭으로 보장
for y in range(START[1] + 8, START[1] + 18):
    for x in range(START[0] + 6, START[0] + 17):
        if G[y][x] not in ',*f':
            G[y][x] = ','

with open('app/src/main/assets/data/map_ancients.txt', 'w') as fp:
    fp.write('\n'.join(''.join(r) for r in G) + '\n')

# =====================================================
# 확장 영토: 원작처럼 크고 작은 직사각형으로 섬 전체를 나눔
# =====================================================
def land_frac(r):
    x0, y0, x1, y1 = r
    tot = (x1 - x0) * (y1 - y0)
    land = sum(1 for y in range(y0, y1) for x in range(x0, x1) if G[y][x] != '~')
    return land / max(1, tot)


def split(r, out):
    x0, y0, x1, y1 = r
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0:
        return
    if w <= 18 and h <= 18 and (w * h <= 220 or rnd.random() < 0.4):
        out.append(r)
        return
    if (w >= h and w > 9) or h <= 9:
        c = x0 + int(w * rnd.uniform(0.35, 0.65))
        split((x0, y0, c, y1), out); split((c, y0, x1, y1), out)
    else:
        c = y0 + int(h * rnd.uniform(0.35, 0.65))
        split((x0, y0, x1, c), out); split((x0, c, x1, y1), out)


sx0, sy0, sx1, sy1 = START
regions = [(0, 0, sx0, sy0), (sx0, 0, sx1, sy0), (sx1, 0, N, sy0),
           (0, sy0, sx0, sy1), (sx1, sy0, N, sy1),
           (0, sy1, sx0, N), (sx0, sy1, sx1, N), (sx1, sy1, N, N)]
rects = []
for r in regions:
    split(r, rects)
rects = [r for r in rects if land_frac(r) >= 0.35]
scx, scy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
rects.sort(key=lambda r: math.hypot((r[0] + r[2]) / 2 - scx, (r[1] + r[3]) / 2 - scy))

# 원작 고대인의 섬 영토 (위키 비용) — 시작 영토와 가까운 곳부터 배정
orig = [
    ("비행기 지역", 10000, 3, "9:00:00", 100), ("어두운 숲", 5500, 2, "3:00:00", 70),
    ("호랑이 지역", 10000, 5, "21:00:00", 90), ("머로드 숲", 7500, 2, "6:00:00", 80),
    ("신성한 숲", 30000, 4, "15:00:00", 120), ("은둔자의 오두막", 30000, 0, "0:00", 130),
    ("뗏목 지역", 15000, 0, "0:00", 110), ("사냥터", 45000, 5, "24:00:00", 130),
]
A = ["고요한", "바람의", "안개", "햇살", "이끼", "버섯", "고사리", "늑대", "사슴", "부엉이", "거북", "독수리",
     "붉은", "푸른", "황금", "은빛", "오래된", "잊힌", "깊은", "높은", "작은", "큰", "젖은", "마른"]
B = ["숲", "언덕", "골짜기", "벌판", "개울가", "덤불", "바위밭", "물가", "초원", "고개", "동굴 앞", "샘터"]
terr = []
used = set()
for i, r in enumerate(rects):
    x0, y0, x1, y1 = r
    d = math.hypot((x0 + x1) / 2 - scx, (y0 + y1) / 2 - scy)
    if i < len(orig):
        name, gold, workers, time, gems = orig[i]
        est = False
    else:
        while True:
            name = rnd.choice(A) + " " + rnd.choice(B)
            if name not in used:
                break
        f = (d / 20.0)
        gold = int(round(5000 * (1 + f) ** 1.9 / 500.0)) * 500
        workers = min(9, 2 + int(f * 1.3))
        hours = min(48, 3 + int(f * 5))
        time = f"{hours}:00:00"
        gems = min(600, 70 + int(f * 45))
        est = True
    used.add(name)
    terr.append({"id": f"t{i + 1}", "name": name, "size": f"{x1 - x0}x{y1 - y0}", "gold": gold, "workers": workers,
                 "time": time, "gems": gems, "area": [x0, y0, x1, y1], "est": est})

json.dump({"_note": "make_map.py 가 만든 확장 영토. est=true 는 비용 추정값(원작 수치로 교체 예정)",
           "startArea": list(START), "territories": terr},
          open('app/src/main/assets/data/territories_ancients.json', 'w'), ensure_ascii=False, indent=1)
land = sum(1 for y in range(N) for x in range(N) if G[y][x] != '~')
print(f"map {N}x{N}, land {land} tiles ({land / (N * N):.0%}), territories {len(terr)}")
