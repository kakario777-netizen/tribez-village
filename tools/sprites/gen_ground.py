"""그림 붓터치 느낌의 바닥 질감 + 촘촘한 풀포기 장식 (원작처럼 풀잎이 겹겹이 깔린 바닥)
결과: terrain/grass.png, flower.png, forest.png (1024 이음매 없음), terrain/decal_tuft_1~6, decal_clover_1~2, decal_fern_1~2
python3 tools/sprites/gen_ground.py
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '../../app/src/main/assets/sprites/terrain')
S = 1024


def tile_noise(cells, seed, size=S):
    rng = np.random.default_rng(seed)
    g = rng.random((cells, cells)).astype(np.float32)
    big = np.tile(g, (3, 3))
    im = Image.fromarray((big * 255).astype(np.uint8)).resize((size * 3, size * 3), Image.BICUBIC)
    return np.asarray(im).astype(np.float32)[size:2 * size, size:2 * size] / 255.0


def fbm(seed, octs=((3, 1.0), (7, 0.55), (16, 0.3), (40, 0.15))):
    n = sum(tile_noise(c, seed + i) * w for i, (c, w) in enumerate(octs))
    n /= sum(w for _, w in octs)
    return (n - n.min()) / (n.max() - n.min() + 1e-6)


def lerp(a, b, t):
    return a + (b - a) * t


def palette_map(t, stops):
    """t(0..1) → 여러 색 사이 보간"""
    out = np.zeros(t.shape + (3,), np.float32)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        m = (t >= t0) & (t <= t1)
        k = ((t - t0) / max(t1 - t0, 1e-6))[m][:, None]
        out[m] = np.array(c0) * (1 - k) + np.array(c1) * k
    return out


def blades(img, n, seed, base_cols, light, dark, lmin=7, lmax=16, wmin=1.6, wmax=3.2, sway=0.55, k=2):
    """풀잎 붓터치 n개 (2배로 그리고 줄임). base_cols: 위치별 바탕색 배열(S,S,3)"""
    rnd = random.Random(seed)
    lay = Image.new('RGBA', (S * k, S * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    items = []
    for _ in range(n):
        x, y = rnd.random() * S, rnd.random() * S
        items.append((rnd.random(), x, y))
    items.sort()               # 어두운 잎 먼저, 밝은 잎을 위에
    for v, x, y in items:
        bc = base_cols[int(y) % S, int(x) % S]
        col = np.array(dark) * (1 - v) + np.array(light) * v
        col = (bc * 0.45 + col * 0.55) * rnd.uniform(0.92, 1.08)
        L = rnd.uniform(lmin, lmax) * k; w = rnd.uniform(wmin, wmax) * k
        a = -math.pi / 2 + rnd.uniform(-sway, sway)
        bend = rnd.uniform(-0.35, 0.35)
        for ox in (-S * k, 0, S * k):
            for oy in (-S * k, 0, S * k):
                px, py = x * k + ox, y * k + oy
                if px < -40 or py < -40 or px > S * k + 40 or py > S * k + 40:
                    continue
                pts_l, pts_r = [], []
                for i in range(5):
                    t = i / 4
                    aa = a + bend * t
                    cx = px + math.cos(a) * L * t + math.cos(aa) * L * t * 0.0
                    cy = py + math.sin(a) * L * t
                    cx += bend * L * t * t * 0.6
                    ww = w * (1 - t) * 0.5 + 0.3
                    nx, ny = -math.sin(a), math.cos(a)
                    pts_l.append((cx + nx * ww, cy + ny * ww)); pts_r.append((cx - nx * ww, cy - ny * ww))
                tip = tuple(int(min(255, c * 1.12)) for c in col)
                d.polygon(pts_l + pts_r[::-1], fill=tuple(int(c) for c in col) + (255,))
                d.line([pts_l[2], pts_l[4]], fill=tip + (200,), width=max(1, int(k * 0.7)))
    lay = lay.resize((S, S), Image.LANCZOS)
    img.alpha_composite(lay)


def ground(seed, stops, n_blades, light, dark, extra=None, name='grass'):
    t = fbm(seed)
    # 큰 얼룩(밝은 풀밭·짙은 풀밭)과 잔얼룩을 섞음
    t = np.clip(t * 0.8 + fbm(seed + 50, ((20, 1.0), (60, 0.5))) * 0.35 - 0.08, 0, 1)
    cols = palette_map(t, stops)
    img = Image.fromarray(cols.astype(np.uint8), 'RGB').convert('RGBA')
    # 바닥 그늘 얼룩 (풀 사이 틈)
    gaps = fbm(seed + 9, ((24, 1.0), (70, 0.6)))
    sh = np.clip((gaps - 0.55) * 2.5, 0, 1)[..., None]
    arr = np.asarray(img).astype(np.float32)
    arr[..., :3] *= (1 - sh * 0.35)
    img = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    blades(img, n_blades, seed + 1, cols, light, dark)
    if extra:
        extra(img, cols)
    img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    img.convert('RGB').save(os.path.join(OUT, name + '.png'))


def flowers(img, cols, n=420, seed=5, palette=((250, 240, 140), (250, 250, 250), (240, 140, 170), (190, 160, 240))):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = rnd.random() * S, rnd.random() * S
        c = rnd.choice(palette); r = rnd.uniform(1.6, 2.8)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                px, py = x + ox, y + oy
                if -5 < px < S + 5 and -5 < py < S + 5:
                    for a in range(5):
                        aa = a * 2 * math.pi / 5
                        d.ellipse((px + math.cos(aa) * r - r * 0.8, py + math.sin(aa) * r * 0.6 - r * 0.6, px + math.cos(aa) * r + r * 0.8, py + math.sin(aa) * r * 0.6 + r * 0.6), fill=c)
                    d.ellipse((px - 1, py - 1, px + 1, py + 1), fill=(250, 200, 60))


def leaves(img, cols, n=900, seed=8):
    """숲 바닥: 떨어진 잎·잔가지"""
    rnd = random.Random(seed)
    lay = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y = rnd.random() * S, rnd.random() * S
        c = rnd.choice([(120, 96, 40), (96, 70, 30), (140, 120, 50), (70, 90, 30)])
        a = rnd.uniform(0, math.pi); L = rnd.uniform(3, 6)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                px, py = x + ox, y + oy
                if -8 < px < S + 8 and -8 < py < S + 8:
                    d.polygon([(px - math.cos(a) * L, py - math.sin(a) * L * 0.6), (px + math.sin(a) * 1.6, py - math.cos(a) * 1.0),
                               (px + math.cos(a) * L, py + math.sin(a) * L * 0.6), (px - math.sin(a) * 1.6, py + math.cos(a) * 1.0)], fill=c + (220,))
    img.alpha_composite(lay)


# ---------------- 풀포기·클로버·고사리 장식 ----------------
DK = 3   # 장식 그림 해상도 배율


def tuft(seed, w=64, h=46, n=26, dark=(30, 66, 22), light=(128, 172, 56), spread=0.9, lmin=0.55):
    rnd = random.Random(seed)
    W, H = w * DK, h * DK
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gx, gy = W / 2, H - 6 * DK
    d.ellipse((gx - W * 0.36, gy - 5 * DK, gx + W * 0.36, gy + 5 * DK), fill=(20, 40, 10, 70))
    items = sorted(rnd.random() for _ in range(n))
    for v in items:
        a = -math.pi / 2 + rnd.uniform(-spread, spread)
        L = (H - 10 * DK) * rnd.uniform(lmin, 1.0)
        bx = gx + rnd.uniform(-W * 0.18, W * 0.18)
        bend = rnd.uniform(-0.5, 0.5) + (a + math.pi / 2) * 0.6
        col = tuple(int(lerp(dark[i], light[i], v * rnd.uniform(0.85, 1.0))) for i in range(3))
        wb = rnd.uniform(2.2, 3.6) * DK
        pl, pr = [], []
        for i in range(7):
            t = i / 6
            aa = a + bend * t
            x = bx + math.cos(a) * L * t + bend * L * t * t * 0.5
            y = gy + math.sin(a) * L * t
            ww = wb * (1 - t) * 0.5 + 0.4
            nx, ny = -math.sin(aa), math.cos(aa)
            pl.append((x + nx * ww, y + ny * ww)); pr.append((x - nx * ww, y - ny * ww))
        d.polygon(pl + pr[::-1], fill=col + (255,))
        hi = tuple(min(255, int(c * 1.18)) for c in col)
        d.line(pl[2:], fill=hi + (230,), width=max(1, DK // 2))
    return im.resize((w * 4, h * 4), Image.LANCZOS)


def clover(seed, w=60, h=36):
    rnd = random.Random(seed)
    W, H = w * DK, h * DK
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((W * 0.1, H * 0.35, W * 0.9, H * 0.95), fill=(20, 40, 10, 60))
    for _ in range(14):
        x = W / 2 + rnd.uniform(-W * 0.32, W * 0.32); y = H * 0.62 + rnd.uniform(-H * 0.22, H * 0.2)
        col = rnd.choice([(70, 130, 40), (90, 150, 48), (110, 168, 56)])
        r = rnd.uniform(4.5, 6.5) * DK
        for a in range(3):
            aa = a * 2 * math.pi / 3 + rnd.uniform(0, 1)
            cx, cy = x + math.cos(aa) * r * 0.7, y + math.sin(aa) * r * 0.42
            d.ellipse((cx - r * 0.62, cy - r * 0.4, cx + r * 0.62, cy + r * 0.4), fill=col + (255,), outline=tuple(int(c * 0.7) for c in col) + (255,))
    if seed % 2 == 0:
        for _ in range(3):
            x = W / 2 + rnd.uniform(-W * 0.25, W * 0.25); y = H * 0.45 + rnd.uniform(-H * 0.1, H * 0.1)
            d.ellipse((x - 3 * DK, y - 3 * DK, x + 3 * DK, y + 3 * DK), fill=(250, 250, 245, 255))
    return im.resize((w * 4, h * 4), Image.LANCZOS)


def fern(seed, w=70, h=54):
    rnd = random.Random(seed)
    W, H = w * DK, h * DK
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gx, gy = W / 2, H - 6 * DK
    d.ellipse((gx - W * 0.4, gy - 6 * DK, gx + W * 0.4, gy + 5 * DK), fill=(20, 40, 10, 70))
    for f in range(7):
        a = -math.pi / 2 + (f - 3) * 0.42 + rnd.uniform(-0.1, 0.1)
        L = H * rnd.uniform(0.6, 0.85)
        col = rnd.choice([(52, 110, 36), (66, 128, 42), (84, 146, 50)])
        prev = (gx, gy)
        for i in range(1, 10):
            t = i / 9
            aa = a + (a + math.pi / 2) * t * 0.8
            x = gx + math.cos(a) * L * t + (a + math.pi / 2) * L * t * t * 0.35
            y = gy + math.sin(a) * L * t + L * t * t * 0.25
            d.line([prev, (x, y)], fill=(40, 80, 26, 255), width=DK)
            lw = (1 - t) * 9 * DK + 2 * DK
            nx, ny = -math.sin(aa), math.cos(aa)
            for sgn in (1, -1):
                d.polygon([(x, y), (x + nx * lw * sgn + math.cos(aa) * lw * 0.4, y + ny * lw * sgn * 0.7 + math.sin(aa) * lw * 0.4), (x + math.cos(aa) * 3 * DK, y + math.sin(aa) * 3 * DK)],
                          fill=tuple(int(c * (1.1 if sgn > 0 else 0.9)) for c in col) + (255,))
            prev = (x, y)
    return im.resize((w * 4, h * 4), Image.LANCZOS)


if __name__ == '__main__':
    G = [(0.0, (34, 74, 28)), (0.35, (58, 110, 38)), (0.7, (92, 146, 46)), (1.0, (150, 176, 62))]
    ground(11, G, 26000, light=(170, 200, 70), dark=(36, 80, 28), name='grass')
    ground(12, G, 24000, light=(170, 200, 70), dark=(36, 80, 28), extra=flowers, name='flower')
    F = [(0.0, (26, 52, 22), ), (0.5, (44, 82, 30)), (1.0, (80, 112, 40))]
    ground(13, F, 18000, light=(110, 150, 54), dark=(28, 60, 22), extra=leaves, name='forest')
    tuft(1).save(os.path.join(OUT, 'decal_tuft_1.png'))
    tuft(2, n=18, light=(120, 166, 52)).save(os.path.join(OUT, 'decal_tuft_2.png'))
    tuft(3, w=80, h=58, n=40).save(os.path.join(OUT, 'decal_tuft_3.png'))
    tuft(4, w=50, h=40, n=16, dark=(34, 70, 24), light=(120, 160, 56)).save(os.path.join(OUT, 'decal_tuft_4.png'))
    tuft(5, w=90, h=70, n=50, spread=0.7, lmin=0.4).save(os.path.join(OUT, 'decal_tuft_5.png'))
    tuft(6, w=70, h=50, n=30, dark=(40, 76, 26), light=(150, 178, 70)).save(os.path.join(OUT, 'decal_tuft_6.png'))
    clover(1).save(os.path.join(OUT, 'decal_clover_1.png'))
    clover(2).save(os.path.join(OUT, 'decal_clover_2.png'))
    fern(1).save(os.path.join(OUT, 'decal_fern_1.png'))
    fern(2).save(os.path.join(OUT, 'decal_fern_2.png'))
    print('ground done')
