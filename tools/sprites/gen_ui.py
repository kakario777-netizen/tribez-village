"""원작풍 UI 그림 (9칸 늘이기용 테두리·버튼·알약·아이콘) → godot/assets/sprites/ui/
python3 tools/sprites/gen_ui.py
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '../../godot/assets/sprites/ui')
os.makedirs(OUT, exist_ok=True)
SS = 4


def grad(w, h, top, bot):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, np.float32)[None, None, :] * (1 - t) + np.array(bot, np.float32)[None, None, :] * t
    return np.repeat(a, w, axis=1)


def rrect_mask(w, h, r, inset=0):
    m = Image.new('L', (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle((inset * SS, inset * SS, (w - inset) * SS - 1, (h - inset) * SS - 1), r * SS, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def noise(w, h, seed, amt):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h, w)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 30 + 128).clip(0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)
    return (n - 128) / 128 * amt


def compose(layers, w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for rgb, mask in layers:
        lay = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
        lay.putalpha(mask)
        im.alpha_composite(lay)
    return im


def wood_grain(w, h, seed, base=(120, 74, 38)):
    rng = np.random.default_rng(seed)
    y = np.arange(h)[:, None]
    x = np.arange(w)[None, :]
    g = np.sin(y * 0.55 + np.sin(x * 0.05 + seed) * 2.0) * 0.5 + 0.5
    g = g * 0.18 + noise(w, h, seed, 0.12)
    arr = np.array(base, np.float32)[None, None, :] * (0.88 + g[..., None])
    return arr


def panel(name, inner_top, inner_bot, rim_base, rim_light, size=160, rim=16, radius=30, gold=False):
    w = h = size
    outer = rrect_mask(w, h, radius)
    inner = rrect_mask(w, h, radius - rim + 4, rim)
    rim_rgb = wood_grain(w, h, 3, rim_base)
    if gold:
        rim_rgb = grad(w, h, (250, 214, 120), (176, 116, 36)) * (0.92 + noise(w, h, 4, 0.06)[..., None])
    # 테두리 위쪽 밝게, 아래쪽 어둡게 (입체)
    rim_rgb = rim_rgb * grad(w, h, (1.18,) * 3, (0.78,) * 3) / 1.0
    inner_rgb = grad(w, h, inner_top, inner_bot) * (1 + noise(w, h, 7, 0.035)[..., None])
    # 안쪽 가장자리 그늘
    sh = np.asarray(inner.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    inner_rgb = inner_rgb * (0.82 + 0.18 * sh[..., None])
    hl = rrect_mask(w, h, radius - 3, 3)
    hl_line = Image.fromarray(np.clip(np.asarray(rrect_mask(w, h, radius - 2, 2)).astype(np.int16) - np.asarray(rrect_mask(w, h, radius - 4, 4)).astype(np.int16), 0, 255).astype(np.uint8))
    im = compose([(rim_rgb, outer), (inner_rgb, inner)], w, h)
    # 바깥 진한 선 + 안쪽 밝은 선
    d = ImageDraw.Draw(im)
    line = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    ld = ImageDraw.Draw(line)
    ld.rounded_rectangle((1 * SS, 1 * SS, (w - 1) * SS, (h - 1) * SS), radius * SS, outline=(40, 22, 8, 255), width=int(2.5 * SS))
    ld.rounded_rectangle(((rim - 1) * SS, (rim - 1) * SS, (w - rim + 1) * SS, (h - rim + 1) * SS), (radius - rim + 5) * SS,
                         outline=rim_light + (210,), width=int(2 * SS))
    im.alpha_composite(line.resize((w, h), Image.LANCZOS))
    # 모서리 못(장식)
    for cx, cy in [(rim * 0.6, rim * 0.6), (w - rim * 0.6, rim * 0.6), (rim * 0.6, h - rim * 0.6), (w - rim * 0.6, h - rim * 0.6)]:
        r = 4
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(230, 196, 110, 255), outline=(90, 56, 20, 255))
        d.ellipse((cx - r * 0.4 - 1, cy - r * 0.4 - 1, cx - r * 0.1, cy - r * 0.1), fill=(255, 245, 210, 255))
    im.save(os.path.join(OUT, name + '.png'))


def button(name, top, bot, edge, w=120, h=64, r=24):
    outer = rrect_mask(w, h, r)
    body = rrect_mask(w, h, r - 3, 3)
    rgb_edge = np.full((h, w, 3), edge, np.float32)
    rgb = grad(w, h, top, bot)
    im = compose([(rgb_edge, outer), (rgb, body)], w, h)
    # 윗부분 광택
    gl = Image.new('L', (w * SS, h * SS), 0)
    ImageDraw.Draw(gl).rounded_rectangle((8 * SS, 6 * SS, (w - 8) * SS, (h * 0.48) * SS), (r - 8) * SS, fill=120)
    gl = gl.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
    white = Image.new('RGBA', (w, h), (255, 255, 255, 0)); white.putalpha(gl)
    im.alpha_composite(white)
    # 아래쪽 진한 띠 (두께감)
    bt = Image.new('L', (w * SS, h * SS), 0)
    ImageDraw.Draw(bt).rounded_rectangle((3 * SS, (h - 14) * SS, (w - 3) * SS, (h - 3) * SS), (r - 6) * SS, fill=90)
    bt = bt.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    dark = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dark.putalpha(bt)
    im.alpha_composite(dark)
    im.save(os.path.join(OUT, name + '.png'))


def capsule(name, w=120, h=48, top=(92, 58, 32), bot=(58, 34, 16), edge=(32, 18, 6), alpha=235):
    r = h // 2
    outer = rrect_mask(w, h, r)
    body = rrect_mask(w, h, r - 3, 3)
    im = compose([(np.full((h, w, 3), edge, np.float32), outer), (grad(w, h, top, bot), body)], w, h)
    a = np.asarray(im.getchannel('A')).astype(np.float32) * alpha / 255
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    hl = Image.new('L', (w * SS, h * SS), 0)
    ImageDraw.Draw(hl).rounded_rectangle((r * SS * 0.6, 5 * SS, (w - r * 0.6) * SS, (h * 0.42) * SS), (r - 6) * SS, fill=50)
    hl = hl.resize((w, h), Image.LANCZOS)
    wl = Image.new('RGBA', (w, h), (255, 255, 255, 0)); wl.putalpha(hl)
    im.alpha_composite(wl)
    im.save(os.path.join(OUT, name + '.png'))


def slot(name, top, bot, rim=(214, 178, 96), size=96, r=20):
    outer = rrect_mask(size, size, r)
    body = rrect_mask(size, size, r - 5, 5)
    rim_rgb = grad(size, size, tuple(min(255, c + 30) for c in rim), tuple(int(c * 0.7) for c in rim))
    im = compose([(rim_rgb, outer), (grad(size, size, top, bot) * (1 + noise(size, size, 9, 0.04)[..., None]), body)], size, size)
    line = Image.new('RGBA', (size * SS, size * SS), (0, 0, 0, 0))
    ImageDraw.Draw(line).rounded_rectangle((1 * SS, 1 * SS, (size - 1) * SS, (size - 1) * SS), r * SS, outline=(50, 30, 10, 255), width=int(2.5 * SS))
    im.alpha_composite(line.resize((size, size), Image.LANCZOS))
    gl = Image.new('L', (size * SS, size * SS), 0)
    ImageDraw.Draw(gl).rounded_rectangle((9 * SS, 8 * SS, (size - 9) * SS, (size * 0.42) * SS), (r - 8) * SS, fill=70)
    gl = gl.resize((size, size), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2))
    w2 = Image.new('RGBA', (size, size), (255, 255, 255, 0)); w2.putalpha(gl)
    im.alpha_composite(w2)
    im.save(os.path.join(OUT, name + '.png'))


# ---------------- 자원 아이콘 (96px, 입체 명암)
def sphere_shade(d, cx, cy, r, base, hi=1.35, lo=0.55, steps=40):
    for i in range(steps):
        t = i / steps
        rr = r * (1 - t)
        ox, oy = -r * 0.35 * t, -r * 0.4 * t
        k = lo + (hi - lo) * t
        col = tuple(int(min(255, c * k)) for c in base)
        d.ellipse((cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr), fill=col)


def icon_coin():
    S = 96 * SS
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, (dx, dy) in enumerate([(-14, 10), (10, 14), (-2, -6)]):
        cx, cy = S / 2 + dx * SS, S / 2 + dy * SS
        rx, ry = 30 * SS, 30 * SS
        d.ellipse((cx - rx, cy - ry + 5 * SS, cx + rx, cy + ry + 5 * SS), fill=(150, 90, 10, 255))
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(240, 180, 40, 255), outline=(150, 92, 10, 255), width=3 * SS)
        d.ellipse((cx - rx * 0.72, cy - ry * 0.72, cx + rx * 0.72, cy + ry * 0.72), outline=(255, 226, 120, 255), width=3 * SS)
        d.ellipse((cx - rx * 0.6, cy - ry * 0.75, cx - rx * 0.1, cy - ry * 0.35), fill=(255, 246, 200, 200))
    return im.resize((96, 96), Image.LANCZOS)


def icon_gem():
    S = 96 * SS
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = S / 2
    top = [(c - 34 * SS, c - 8 * SS), (c - 20 * SS, c - 28 * SS), (c + 20 * SS, c - 28 * SS), (c + 34 * SS, c - 8 * SS)]
    bottom = (c, c + 38 * SS)
    d.polygon(top + [bottom], fill=(40, 150, 230, 255), outline=(16, 70, 140, 255))
    d.polygon([top[0], top[1], (c - 8 * SS, c - 8 * SS)], fill=(120, 210, 255, 255))
    d.polygon([top[1], top[2], (c + 8 * SS, c - 8 * SS), (c - 8 * SS, c - 8 * SS)], fill=(170, 235, 255, 255))
    d.polygon([top[2], top[3], (c + 8 * SS, c - 8 * SS)], fill=(80, 180, 245, 255))
    d.polygon([top[0], (c - 8 * SS, c - 8 * SS), bottom], fill=(30, 120, 210, 255))
    d.polygon([(c - 8 * SS, c - 8 * SS), (c + 8 * SS, c - 8 * SS), bottom], fill=(60, 170, 240, 255))
    d.polygon([(c + 8 * SS, c - 8 * SS), top[3], bottom], fill=(20, 100, 190, 255))
    d.line(top + [bottom, top[0]], fill=(12, 60, 120, 255), width=3 * SS)
    d.ellipse((c - 18 * SS, c - 24 * SS, c - 8 * SS, c - 16 * SS), fill=(255, 255, 255, 230))
    return im.resize((96, 96), Image.LANCZOS)


def icon_food():
    """수박 조각"""
    S = 96 * SS
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = S / 2
    box = (c - 40 * SS, c - 50 * SS, c + 40 * SS, c + 30 * SS)
    d.pieslice((box[0] - 2 * SS, box[1] - 2 * SS, box[2] + 2 * SS, box[3] + 2 * SS), 20, 160, fill=(40, 110, 30, 255))
    d.pieslice((box[0] + 3 * SS, box[1], box[2] - 3 * SS, box[3] - 3 * SS), 20, 160, fill=(150, 220, 110, 255))
    d.pieslice((box[0] + 9 * SS, box[1] + 4 * SS, box[2] - 9 * SS, box[3] - 9 * SS), 20, 160, fill=(232, 60, 60, 255))
    for (sx, sy) in [(-16, 6), (0, 12), (16, 6), (-8, 18), (8, 18)]:
        d.ellipse((c + sx * SS - 3 * SS, c + sy * SS - 4 * SS, c + sx * SS + 3 * SS, c + sy * SS + 4 * SS), fill=(40, 20, 16, 255))
    d.chord((box[0] + 12 * SS, box[1] + 6 * SS, box[2] - 30 * SS, box[3] - 30 * SS), 30, 120, fill=(255, 140, 130, 160))
    return im.resize((96, 96), Image.LANCZOS)


def icon_wood():
    S = 96 * SS
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (cx, cy) in [(30, 60), (64, 60), (47, 34)]:
        x, y = cx * SS, cy * SS
        L = 30 * SS
        d.rounded_rectangle((x - L, y - 12 * SS, x + L * 0.6, y + 12 * SS), 10 * SS, fill=(150, 92, 44, 255), outline=(80, 44, 16, 255), width=3 * SS)
        d.line((x - L + 8 * SS, y - 4 * SS, x + L * 0.4, y - 4 * SS), fill=(110, 64, 28, 255), width=2 * SS)
        d.ellipse((x + L * 0.6 - 12 * SS, y - 12 * SS, x + L * 0.6 + 12 * SS, y + 12 * SS), fill=(232, 190, 120, 255), outline=(80, 44, 16, 255), width=3 * SS)
        d.ellipse((x + L * 0.6 - 6 * SS, y - 6 * SS, x + L * 0.6 + 6 * SS, y + 6 * SS), outline=(170, 120, 60, 255), width=2 * SS)
    return im.resize((96, 96), Image.LANCZOS)


def icon_star():
    S = 96 * SS
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = S / 2
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = (44 if i % 2 == 0 else 20) * SS
        pts.append((c + math.cos(a) * r, c + 4 * SS + math.sin(a) * r))
    d.polygon(pts, fill=(255, 196, 30, 255), outline=(150, 90, 0, 255), width=3 * SS)
    inner = [(c + (x - c) * 0.6, c + 4 * SS + (y - c - 4 * SS) * 0.6 - 3 * SS) for x, y in pts]
    d.polygon(inner, fill=(255, 232, 120, 255))
    return im.resize((96, 96), Image.LANCZOS)


def icon_smile():
    S = 96 * SS
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = S / 2
    sphere_shade(d, c, c, 40 * SS, (255, 200, 50))
    d.ellipse((c - 40 * SS, c - 40 * SS, c + 40 * SS, c + 40 * SS), outline=(170, 100, 0, 255), width=3 * SS)
    for sx in (-14, 14):
        d.ellipse((c + sx * SS - 5 * SS, c - 14 * SS, c + sx * SS + 5 * SS, c - 2 * SS), fill=(80, 40, 10, 255))
    d.arc((c - 22 * SS, c - 14 * SS, c + 22 * SS, c + 24 * SS), 20, 160, fill=(80, 40, 10, 255), width=5 * SS)
    return im.resize((96, 96), Image.LANCZOS)


if __name__ == '__main__':
    panel('panel_parch', (250, 238, 204), (234, 212, 164), (124, 78, 40), (255, 220, 150))
    panel('panel_blue', (44, 96, 146), (22, 54, 92), (0, 0, 0), (255, 236, 170), gold=True)
    panel('panel_card', (255, 249, 230), (240, 222, 180), (170, 120, 70), (255, 236, 190), size=96, rim=7, radius=16)
    button('btn_green', (150, 222, 80), (54, 140, 30), (26, 76, 12))
    button('btn_teal', (90, 210, 200), (22, 122, 124), (10, 64, 66))
    button('btn_orange', (255, 206, 80), (220, 110, 18), (110, 50, 6))
    button('btn_gray', (200, 196, 186), (132, 126, 114), (70, 66, 58))
    button('btn_brown', (206, 150, 92), (120, 76, 38), (60, 34, 12))
    button('btn_red', (240, 110, 90), (170, 40, 30), (90, 16, 10))
    capsule('pill')
    slot('slot', (96, 160, 168), (40, 88, 98))
    slot('slot_gold', (255, 210, 100), (214, 132, 30), rim=(120, 60, 10))
    for name, fn in [('coin', icon_coin), ('gem', icon_gem), ('food', icon_food), ('wood', icon_wood), ('star', icon_star), ('smile', icon_smile)]:
        fn().save(os.path.join(OUT, f'icon_{name}.png'))
    print('ui done')
