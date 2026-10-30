"""고대인의 섬 지형 맵 생성기 → app/src/main/assets/data/map_ancients.txt

원작 영토 지도의 큰 구조를 흉내낸다:
 - 북쪽 가장자리 바위 절벽, 시작 영토 북서쪽의 폭포 연못
 - 가운데 남쪽 호수, 호수에서 동쪽 바다로 흐르는 강
 - 섬 둘레 모래사장과 바다
 - 본관에서 뻗어 나가는 흙길

문자: ~ 바다  . 모래  , 풀  * 꽃풀  f 숲바닥  = 흙길  ^ 바위  w 민물
손으로 고쳐도 되고, 다시 생성해도 된다 (python3 tools/make_map.py)
"""
import math
import random

N = 48
rnd = random.Random(7)


def noise_field(seed, scale):
    r = random.Random(seed)
    g = {}
    def lattice(i, j):
        if (i, j) not in g:
            g[(i, j)] = r.random()
        return g[(i, j)]
    def f(x, y):
        x /= scale; y /= scale
        i, j = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - i, y - j
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = lattice(i, j) + (lattice(i + 1, j) - lattice(i, j)) * sx
        b = lattice(i, j + 1) + (lattice(i + 1, j + 1) - lattice(i, j + 1)) * sx
        return a + (b - a) * sy
    return f


n1 = noise_field(1, 6.0)
n2 = noise_field(2, 3.0)
grid = [[',' for _ in range(N)] for _ in range(N)]

# 섬 모양 (가장자리 노이즈)
for y in range(N):
    for x in range(N):
        dx, dy = (x - N / 2 + 0.5) / (N / 2), (y - N / 2 + 0.5) / (N / 2)
        d = max(abs(dx), abs(dy)) * 0.75 + math.hypot(dx, dy) * 0.25
        edge = 0.86 + (n1(x, y) - 0.5) * 0.12
        if d > edge:
            grid[y][x] = '~'
        elif d > edge - 0.06:
            grid[y][x] = '.'

# 북쪽·서쪽 절벽
for y in range(N):
    for x in range(N):
        if grid[y][x] == '~':
            continue
        if y < 7 + int((n2(x, 0) - 0.5) * 4) and x > 3:
            grid[y][x] = '^'
        if x < 6 + int((n2(0, y) - 0.5) * 3) and 10 < y < 22:
            grid[y][x] = '^'

# 숲바닥/꽃풀 얼룩
for y in range(N):
    for x in range(N):
        if grid[y][x] == ',':
            v = n2(x + 50, y + 50)
            if v > 0.68:
                grid[y][x] = 'f'
            elif v < 0.22:
                grid[y][x] = '*'


def disk(cx, cy, rx, ry, ch):
    for y in range(N):
        for x in range(N):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0 and grid[y][x] != '~':
                grid[y][x] = ch


# 시작 영토 북서쪽 폭포 연못 (절벽에서 떨어짐)
disk(10.5, 9.0, 2.2, 1.8, 'w')
for y in range(4, 8):
    grid[y][10] = 'w'
# 남쪽 큰 호수
disk(30.0, 30.0, 5.0, 3.6, 'w')
# 호수 → 동쪽 바다로 흐르는 강
x, y = 34.0, 30.0
while 0 <= int(x) < N and grid[int(y)][int(x)] != '~':
    for k in (0, 1):
        yy = int(y) + k
        if 0 <= yy < N and grid[yy][int(x)] != '~':
            grid[yy][int(x)] = 'w'
    x += 1
    y += (n1(x, 99) - 0.5) * 0.9
# 강 모래 둔치
for yy in range(N):
    for xx in range(N):
        if grid[yy][xx] in ',*f':
            near = any(0 <= yy + j < N and 0 <= xx + i < N and grid[yy + j][xx + i] == 'w'
                       for i in (-1, 0, 1) for j in (-1, 0, 1))
            if near and rnd.random() < 0.55:
                grid[yy][xx] = '.'


def path(points):
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        steps = max(abs(bx - ax), abs(by - ay)) * 2 + 1
        for s in range(steps + 1):
            t = s / steps
            px = round(ax + (bx - ax) * t)
            py = round(ay + (by - ay) * t)
            if grid[py][px] in ',*f.':
                grid[py][px] = '='


# 본관(18,18 · 4x4) 앞에서 뻗는 흙길
path([(20, 22), (20, 25), (23, 27), (26, 27)])
path([(22, 20), (26, 20), (30, 17), (34, 16)])
path([(17, 22), (14, 26), (12, 31)])
path([(20, 25), (19, 30), (21, 36)])

with open('app/src/main/assets/data/map_ancients.txt', 'w') as fp:
    fp.write('\n'.join(''.join(r) for r in grid) + '\n')
print('\n'.join(''.join(r) for r in grid))
