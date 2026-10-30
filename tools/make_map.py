"""고대인의 섬 큰 지도 생성기 (384x384 격자, 땅은 화면 기준 직사각형)
 → app/src/main/assets/data/map_ancients.txt
 → app/src/main/assets/data/territories_ancients.json  (확장 영토 목록)

원작처럼 화면(가로로 긴 직사각형)을 땅이 꽉 채우고, 바다는 가장자리에만 얇게.
아이소 격자는 마름모지만 땅은 화면 기준 직사각형 영역에만 만들어서 모서리까지 땅이 참.
내부는 개척 전 자연 상태: 숲·풀밭·꽃밭, 북쪽 바위 능선과 폭포, 호수 여러 개,
굽이치는 강, 바위 언덕 덩어리. 길·건물 없음.

문자: ~ 바다  . 모래  , 풀  * 꽃풀  f 숲바닥  ^ 바위  w 민물
python3 tools/make_map.py
"""
import json
import math
import random

N = 384
A = N // 2                         # 화면 직사각형 반폭 (d = x - y 범위 -A..A)
S0, S1 = N // 2, N * 3 // 2        # 화면 위·아래 (s = x + y 범위)
START = (65, 180, 89, 204)         # 시작 영토 x0,y0,x1,y1 (원작처럼 화면 왼쪽 위)


def uv_to_xy(u, v):
    """화면 기준 좌표 u(0=왼쪽..1=오른쪽), v(0=위..1=아래) → 타일 x, y"""
    d = u * 2 * A - A
    sv = S0 + v * (S1 - S0)
    return (sv + d) / 2, (sv - d) / 2


def xy_to_uv(x, y):
    return ((x - y) + A) / (2 * A), ((x + y) - S0) / (S1 - S0)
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


# 1) 땅: 화면 직사각형 안쪽 (가장자리 2~6칸만 바다, 만·곶 노이즈)
for y in range(N):
    for x in range(N):
        u, v = xy_to_uv(x, y)
        du = min(u, 1 - u) * 2 * A          # 왼·오른쪽 가장자리까지 타일 거리(대략)
        dv = min(v, 1 - v) * (S1 - S0) / 2   # 위·아래 가장자리까지
        edge = min(du * 0.7, dv)
        limit = 2 + fbm(n1, n2, n3, x, y) * 5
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


# 4) 화면 위쪽 가장자리 바위 능선 (원작처럼) + 왼쪽 위 일부 — 군데군데 끊김
for y in range(N):
    for x in range(N):
        if G[y][x] in '~.' or in_start(x, y, 1):
            continue
        u, v = xy_to_uv(x, y)
        top = v * (S1 - S0) / 2 - 2 - n2(x * 0.5, 0) * 7
        left = u * 2 * A * 0.7 - 2 - n2(0, y * 0.5) * 6
        if (top < 3 and n1(u * 60, 3) > 0.3) or (left < 3 and v < 0.55 and n1(3, v * 60) > 0.35):
            G[y][x] = '^'

# 5) 바위 언덕 덩어리 (땅을 자연스럽게 나눔)
for k in range(260):
    for _ in range(80):
        cx, cy = uv_to_xy(rnd.uniform(0.04, 0.96), rnd.uniform(0.06, 0.95))
        if inb(int(cx), int(cy)) and not in_start(int(cx), int(cy), 4) and G[int(cy)][int(cx)] in ',*f':
            break
    blob(cx, cy, rnd.uniform(1.6, 5.5), '^')

# 6) 물: 시작 영토 연못(위쪽 능선에서 떨어지는 폭포), 큰 호수들
pcx, pcy = START[0] + 4, START[1] + 3.5
blob(pcx, pcy, 2.2, 'w', 0.15, ',*f.^', keep_start=False)
fx, fy = pcx, pcy
for _ in range(30):        # 폭포 줄기를 화면 위쪽(x,y 둘 다 감소 방향)으로
    fx -= 0.5; fy -= 0.5
    if not inb(int(fx), int(fy)) or G[int(fy)][int(fx)] == '~':
        break
    G[int(fy)][int(fx)] = 'w'
lakes_uv = [(0.48, 0.42, 14.0), (0.78, 0.7, 11.0), (0.3, 0.78, 9.0), (0.72, 0.25, 9.0), (0.55, 0.88, 7.0), (0.12, 0.55, 6.5),
            (0.9, 0.45, 6.0), (0.25, 0.35, 5.0), (0.62, 0.62, 5.5), (0.4, 0.95, 5.0)]
lakes = []
for (u, v, r) in lakes_uv:
    cx, cy = uv_to_xy(u, v)
    lakes.append((cx, cy, r))
    blob(cx, cy, r, 'w', 0.25, ',*f.^')


def river(points, width=2):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        steps = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for s_ in range(steps + 1):
            t = s_ / steps
            px = ax + (bx - ax) * t + (n2(ay + t * 30, bx) - 0.5) * 6
            py = ay + (by - ay) * t + (n2(ax, by + t * 30) - 0.5) * 6
            for kx in range(width):
                for ky in range(width):
                    xx, yy = int(round(px)) + kx, int(round(py)) + ky
                    if inb(xx, yy) and G[yy][xx] != '~' and not in_start(xx, yy):
                        G[yy][xx] = 'w'


def rv(points, width=2):
    river([uv_to_xy(u, v) for (u, v) in points], width)


# 위쪽 능선 폭포 → 큰 호수 → 아래·오른쪽 바다, 호수끼리 연결 (화면 기준으로 설계)
rv([(0.5, 0.0), (0.47, 0.2), (0.48, 0.38)], 2)
rv([(0.5, 0.47), (0.42, 0.62), (0.31, 0.75)], 2)
rv([(0.3, 0.82), (0.26, 0.92), (0.22, 1.02)], 2)
rv([(0.53, 0.42), (0.63, 0.32), (0.71, 0.27)], 2)
rv([(0.75, 0.25), (0.9, 0.2), (1.02, 0.18)], 2)
rv([(0.52, 0.45), (0.66, 0.58), (0.77, 0.67)], 2)
rv([(0.8, 0.73), (0.88, 0.88), (0.93, 1.02)], 2)
rv([(0.55, 0.9), (0.6, 1.02)], 1)
rv([(0.12, 0.58), (0.1, 0.75), (-0.02, 0.85)], 1)
rv([(0.7, 0.0), (0.72, 0.14), (0.72, 0.22)], 1)
rv([(0.78, 0.7), (0.9, 0.5), (0.9, 0.45)], 1)
rv([(0.25, 0.35), (0.3, 0.2), (0.32, 0.0)], 1)
rv([(0.62, 0.62), (0.55, 0.75), (0.4, 0.95)], 1)
rv([(0.9, 0.45), (1.02, 0.4)], 2)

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
        name = rnd.choice(A) + " " + rnd.choice(B)
        k = 2
        base = name
        while name in used:          # 이름 조합이 모자라면 번호를 붙임
            name = f"{base} {k}"; k += 1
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
