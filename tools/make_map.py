"""고대인의 섬 지형 맵 생성기 → app/src/main/assets/data/map_ancients.txt

원작 섬 스크린샷 느낌:
 - 서쪽·북쪽 바다, 모래 해변
 - 북쪽 바위 능선과 폭포, 연못·호수
 - 섬을 굽이쳐 남쪽 바다로 흐르는 강 두 줄기
 - 땅을 나누는 갈색 바위 언덕 덩어리들
 - 바둑판처럼 깔린 돌길, 강을 건너는 나무다리

문자: ~ 바다  . 모래  , 풀  * 꽃풀  f 숲바닥  = 돌길  ^ 바위  w 민물  b 다리
python3 tools/make_map.py 로 다시 생성 (손으로 고쳐도 됨)
"""
import math
import random

N = 48
rnd = random.Random(11)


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


n1 = noise_field(1, 5.0)
n2 = noise_field(2, 3.0)
n3 = noise_field(3, 4.0)
G = [['~'] * N for _ in range(N)]


def inb(x, y):
    return 0 <= x < N and 0 <= y < N


# 1) 땅 (서쪽·북쪽 해안은 넓게, 동·남은 좁게)
for y in range(N):
    for x in range(N):
        west = 3 + (n1(0, y) - 0.5) * 3
        north = 3 + (n1(x, 0) - 0.5) * 3
        east = N - 2 + (n1(50, y) - 0.5) * 2
        south = N - 2 + (n1(x, 50) - 0.5) * 2
        if west < x < east and north < y < south:
            G[y][x] = ','
# 해변
for y in range(N):
    for x in range(N):
        if G[y][x] == ',':
            if any(inb(x + i, y + j) and G[y + j][x + i] == '~' for i in (-1, 0, 1) for j in (-1, 0, 1)):
                G[y][x] = '.'
for y in range(N):
    for x in range(N):
        if G[y][x] == ',' and any(inb(x + i, y + j) and G[y + j][x + i] == '.' and rnd.random() < 0.25
                                  for i in (-1, 0, 1) for j in (-1, 0, 1)):
            G[y][x] = '.'

# 2) 숲바닥·꽃풀 얼룩
for y in range(N):
    for x in range(N):
        if G[y][x] == ',':
            v = n2(x + 30, y + 30)
            if v > 0.7:
                G[y][x] = 'f'
            elif v < 0.24:
                G[y][x] = '*'


def blob(cx, cy, r, ch, rough=0.35, only=',*f.'):
    for y in range(N):
        for x in range(N):
            d = math.hypot(x - cx, (y - cy))
            if d <= r * (1 + (n3(x * 1.7, y * 1.7) - 0.5) * rough * 2) and G[y][x] in only:
                G[y][x] = ch


# 3) 북쪽 바위 능선
for x in range(4, N - 3):
    h = 4 + int(n2(x, 7) * 3)
    for y in range(3, h + 1):
        if G[y][x] in ',*f.':
            G[y][x] = '^'
# 땅을 나누는 바위 언덕
for cx, cy, r in [(26, 20, 1.8), (6.5, 30, 2.2), (17, 29, 1.6), (37, 21, 2.0), (41, 32, 2.4),
                  (22, 40, 1.9), (33, 41, 2.0), (5.5, 17, 1.8), (43, 12, 1.8), (28.5, 30, 1.4), (12, 37, 1.6)]:
    blob(cx, cy, r, '^')

# 4) 물: 시작 영토 북서쪽 폭포 연못, 북동쪽 호수
blob(10.5, 9.2, 1.9, 'w', 0.15, ',*f.^')
for y in range(3, 8):
    G[y][10] = 'w'
blob(31, 10, 3.0, 'w', 0.2, ',*f.^')
for y in range(3, 8):
    G[y][31] = 'w'


def river(points, width=1):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        steps = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for s in range(steps + 1):
            t = s / steps
            px = ax + (bx - ax) * t + (n1(ay + t * 9, 5) - 0.5) * 1.2
            py = ay + (by - ay) * t
            for k in range(width):
                xx, yy = int(round(px)) + k, int(round(py))
                if inb(xx, yy) and G[yy][xx] != '~':
                    G[yy][xx] = 'w'


# 강 두 줄기: 호수에서 남쪽 바다로
river([(30, 13), (28, 18), (29, 25), (27, 33), (28, 40), (27, 47)], 2)
river([(34, 11), (39, 15), (38, 24), (40, 30), (38, 38), (40, 47)], 1)
# 강가 모래 둔치
for y in range(N):
    for x in range(N):
        if G[y][x] in ',*f' and any(inb(x + i, y + j) and G[y + j][x + i] == 'w' for i in (-1, 0, 1) for j in (-1, 0, 1)):
            if rnd.random() < 0.6:
                G[y][x] = '.'


def road(ax, ay, bx, by):
    if ax == bx:
        rng = [(ax, y) for y in range(min(ay, by), max(ay, by) + 1)]
    else:
        rng = [(x, ay) for x in range(min(ax, bx), max(ax, bx) + 1)]
    for x, y in rng:
        if not inb(x, y):
            continue
        c = G[y][x]
        if c == 'w':
            G[y][x] = 'b'
        elif c in ',*f.^':
            G[y][x] = '='


# 5) 바둑판 돌길 (본관 18,18 4x4 / 창고 14,19 3x3 을 피함)
road(8, 16, 44, 16)
road(8, 23, 44, 23)
road(5, 30, 44, 30)
road(5, 37, 44, 37)
road(13, 8, 13, 44)
road(22, 8, 22, 44)
road(34, 13, 34, 44)
road(43, 16, 43, 37)
road(17, 23, 17, 16)   # 본관 앞 마당길

with open('app/src/main/assets/data/map_ancients.txt', 'w') as fp:
    fp.write('\n'.join(''.join(r) for r in G) + '\n')
print('\n'.join(''.join(r) for r in G))
