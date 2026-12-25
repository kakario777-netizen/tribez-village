#!/usr/bin/env python3
"""자연석 밑그림: 크기·면이 제각각인 돌(평면 열댓 개로 깎은 덩이)을 겹쳐 놓고 위에서 비스듬히 본 그림.
면은 크게, 선은 없이 명암 네 단계로만. 픽셀랩 init_image 용"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
V = np.array([-1, -1, -np.sqrt(2 / 3)]) * -1; V /= np.linalg.norm(V)     # 보는 쪽 (2:1 마름모)
RT = np.array([1, -1, 0]) / np.sqrt(2); UP = np.cross(V, RT); UP = UP if UP[2] > 0 else -UP
V = np.array([1, 1, np.sqrt(2 / 3)]); V /= np.linalg.norm(V)
RT = np.array([1, -1, 0]) / np.sqrt(2); UP = np.array([0, 0, 1.]) - V * V[2]; UP /= np.linalg.norm(UP)
L = -RT * .55 + UP * .75 + V * .35; L /= np.linalg.norm(L)                # 왼쪽 위 빛
C = np.array([(82, 68, 70), (122, 102, 98), (170, 146, 128), (204, 178, 146), (240, 214, 168)], float)
def rock(rng, r, h):
    """깎은 평면들 (법선, 거리)"""
    N = []
    for _ in range(400):
        n = rng.normal(size=3); n /= np.linalg.norm(n)
        if all(n @ m < .72 for m, _ in N): N.append((n, r * rng.uniform(.8, 1.0)))
    S = np.array([rng.uniform(.95, 1.25), rng.uniform(.85, 1.05), h]); N += [(np.array([.12, -.1, .98]), r * .86)]
    return [((n / S) / np.linalg.norm(n / S), d / np.linalg.norm(n / S)) for n, d in N]
def draw(w, h, rocks, scale, seed, cx=.5, base=.93):
    """rocks: (x, y, 반지름, 납작함) — 화면 오른쪽 x, 앞쪽 y. 땅에 박힌 채로"""
    k = 3; rng = np.random.default_rng(seed); X, Y = np.meshgrid(np.arange(w * k), np.arange(h * k))
    O = ((X / k - w * cx) / scale)[..., None] * RT + ((h * base - Y / k) / scale)[..., None] * UP
    Z = np.full(X.shape, -1e9); col = np.zeros(X.shape + (3,)); ID = np.zeros(X.shape, int); G = V * [1, 1, 0]; G /= np.linalg.norm(G)
    for i, (x, y, r, sq) in enumerate(rocks):
        c = RT * x + G * y + np.array([0, 0, r * sq * .62]); out = np.full(X.shape, 1e9); inn = np.full(X.shape, -1e9); f = np.zeros(X.shape, int); P = rock(rng, r, sq)
        for j, (n, d) in enumerate(P):
            den = n @ V; q = (d - (O - c) @ n) / den
            if den > 0: m = q < out; out[m] = q[m]; f[m] = j
            else: inn = np.maximum(inn, q)
        hit = (out > inn) & (out > Z) & ((O + out[..., None] * V)[..., 2] > 0)
        sh = np.array([max(0, n @ L) * .8 + max(0, n[2]) * .35 for n, _ in P]); sh = sh + rng.uniform(-.05, .05, len(P)); t = sh[f] - .1 * np.clip(-(O + out[..., None] * V)[..., 2] / r + .45, 0, 1)
        g = np.clip(t / .95, 0, 1) * 4; c4 = np.stack([np.interp(g, range(5), C[:, a]) for a in range(3)], -1); Z[hit] = out[hit]; col[hit] = c4[hit]; ID[hit] = i + 1
    e = np.zeros(X.shape, bool)
    for a in (0, 1): e |= np.roll(ID, 1, a) != ID
    ao = nd.gaussian_filter((nd.binary_dilation(e, iterations=k)).astype(float), k * 1.6); col *= (1 - .55 * np.clip(ao * 1.4, 0, 1))[..., None] * 1.0
    a = np.dstack([np.clip(col, 0, 255), (ID > 0) * 255.]).astype('uint8'); return Image.fromarray(a).resize((w, h), Image.LANCZOS)
SETS = {  # 이름: 크기, 배율, 씨앗, 돌들
 'crag_1': (320, 280, 58, 3, [(.2, -2.0, 1.75, 1.15), (-1.5, -1.0, 1.15, .95), (1.75, -.8, 1.05, .95), (.35, .5, 1.25, .85), (-1.35, .9, .75, .8), (1.75, 1.0, .7, .75), (-.35, 1.75, .45, .75)]),
 'crag_2': (320, 268, 58, 8, [(-.8, -1.6, 1.7, 1.05), (1.35, -1.1, 1.3, 1.0), (-1.75, .4, .85, .8), (.55, .6, 1.2, .8), (2.05, .7, .6, .7), (-.75, 1.4, .55, .75)]),
 'crag_3': (320, 256, 58, 14, [(.9, -1.5, 1.6, 1.0), (-1.0, -.9, 1.4, .95), (-2.0, .7, .6, .75), (1.75, .5, .95, .8), (.0, 1.0, 1.0, .75), (1.0, 1.7, .4, .7)]),
 'boulder_1': (164, 132, 58, 21, [(-.1, -.4, .98, .95), (-.85, .4, .5, .75), (.75, .45, .55, .75)]),
 'boulder_2': (164, 120, 58, 25, [(.35, -.2, .85, .85), (-.6, .0, .68, .85), (.1, 1.0, .34, .7)]),
 'boulder_3': (152, 124, 58, 33, [(0, 0, 1.0, .85), (.85, .6, .36, .7)]),
 'stone': (100, 76, 58, 41, [(-.05, 0, .55, .85), (.5, .3, .28, .7)]),
 'big_stone': (248, 216, 58, 52, [(.1, -.9, 1.45, 1.1), (-1.05, .15, .85, .85), (1.1, .2, .9, .85), (.1, .95, .62, .75)]),
 'huge_stone': (372, 328, 58, 61, [(.4, -2.2, 2.0, 1.2), (-1.6, -1.2, 1.4, 1.0), (2.0, -.8, 1.3, .95), (.1, .5, 1.45, .85), (-1.9, .9, .8, .8), (1.75, 1.2, .8, .75), (-.3, 2.0, .45, .7)])}
def make(n):   # 넉넉히 그린 뒤 그림 크기에 맞춰 앉힘 (잘림 없음)
    w, h, s, sd, R = SETS[n]; im = draw(w + 160, h + 200, R, s, sd, base=.72); im = im.crop(im.getbbox()); k = min((w - 8) / im.width, (h - 8) / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); c = Image.new('RGBA', (w, h)); c.paste(im, ((w - im.width) // 2, h - im.height - 4)); return c
