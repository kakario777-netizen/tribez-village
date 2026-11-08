"""art_in/*.png (GPT로 만든 그림) → 게임 스프라이트로 정리해 넣기.
알파 정리(반투명·빛번짐·잡티 제거), 여백 자르기, 기존 스프라이트 폭에 맞춰 축소."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
S = "godot/assets/sprites/"
IN = "art_in/"

def clean(im):
    im = im.convert("RGBA"); a = np.asarray(im).astype(np.float32)
    al = a[..., 3] / 255
    solid = al > 0.6
    lab, n = ndimage.label(solid)
    if n:
        sz = ndimage.sum(solid, lab, range(1, n + 1))
        solid = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s >= sz.max() * 0.002])
    solid = ndimage.binary_fill_holes(ndimage.binary_closing(solid, iterations=1)) if False else solid
    d = ndimage.distance_transform_edt(solid)
    na = np.clip((d - 0.5) / 1.5, 0, 1)
    a[..., 3] = na * 255
    out = Image.fromarray(a.astype(np.uint8), "RGBA")
    bb = out.getchannel("A").getbbox()
    return out.crop(bb)

def fit_w(im, w):
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)

def put(name, dests, width=None):
    p = IN + name + ".png"
    if not os.path.exists(p): print("없음", name); return
    im = clean(Image.open(p))
    for d in dests:
        old = S + d + ".png"
        w = width or (Image.open(old).width if os.path.exists(old) else 512)
        fit_w(im, w).save(old); print(name, "→", d, w)

def seamless(name, dest, size=1024):
    im = Image.open(IN + name + ".png").convert("RGB").resize((size, size), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    sh = np.roll(np.roll(a, size // 2, 0), size // 2, 1)
    y, x = np.mgrid[0:size, 0:size] / (size - 1)
    w = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * 2   # 가장자리 0 → 가운데 1
    w = np.clip(w / 0.35, 0, 1)[..., None]
    Image.fromarray((a * w + sh * (1 - w)).astype(np.uint8)).save(S + "terrain/" + dest + ".png"); print(name, "→ terrain/" + dest)

def fit_diamond(im, n):
    """바닥 마름모 맞추기: 좌우 꼭짓점(가장 왼쪽·오른쪽)과, 꼭짓점 가까운 쪽 아래 윤곽으로 그은 두 변의 교점(아래 꼭짓점)을 찾음.
    앞에 튀어나온 깔개·항아리는 가운데라 무시됨. 가로·세로를 따로 늘여 바닥이 정확히 n×n 칸(2:1)이 되게, 아래 꼭짓점을 그림 아래 가운데로."""
    a = np.asarray(im)[..., 3] > 128
    H, W = a.shape
    low = a.copy(); low[: int(H * 0.45)] = False
    cols = np.nonzero(low.any(0))[0]; L, R = cols.min(), cols.max(); w = R - L
    bot = {x: np.nonzero(a[:, x])[0].max() for x in range(L, R + 1) if a[:, x].any()}
    def edge(x0, x1):
        xs = np.array([x for x in range(x0, x1) if x in bot], float); ys = np.array([bot[int(x)] for x in xs], float)
        k, c = np.polyfit(xs, ys, 1)
        r = np.abs(ys - (k * xs + c)); m = r < np.percentile(r, 70)      # 튀는 것 빼고 다시
        return np.polyfit(xs[m], ys[m], 1)
    k1, c1 = edge(int(L + w * 0.06), int(L + w * 0.32))
    k2, c2 = edge(int(R - w * 0.32), int(R - w * 0.06))
    x0 = (c2 - c1) / (k1 - k2); y0 = k1 * x0 + c1
    Ly = k1 * L + c1; Ry = k2 * R + c2
    # 세 꼭짓점(왼쪽·오른쪽·아래)을 n×n 칸 마름모 꼭짓점에 정확히 옮기는 1차 변환 (조금 비스듬한 그림도 칸에 딱 맞게)
    hw = n * 128.0; hh = n * 64.0
    src = np.array([[L, Ly, 1], [R, Ry, 1], [x0, y0, 1]], float)
    # 결과 그림 좌표: 아래 꼭짓점 (cx, by)
    sxe = hw / max((R - L) / 2, 1)
    top = y0 - min(Ly, Ry)                  # 꼭짓점 위로 그림 높이 가늠
    by = int(round(np.nonzero(a.any(1))[0].min() * 0 + (y0 - np.nonzero(a.any(1))[0].min()) * sxe * 1.05 + hh * 0.2))
    half = int(np.ceil((max(x0 - np.nonzero(a.any(0))[0].min(), np.nonzero(a.any(0))[0].max() - x0)) * sxe * 1.15)) + 4
    cx = half
    dst = np.array([[cx - hw, by - hh], [cx + hw, by - hh], [cx, by]], float)
    # 결과 좌표 → 원본 좌표 (역변환) 를 구함
    M = np.linalg.solve(np.c_[dst, np.ones(3)], src[:, :2])     # 3x2
    data = (M[0, 0], M[1, 0], M[2, 0], M[0, 1], M[1, 1], M[2, 1])
    out = im.transform((half * 2, by), Image.AFFINE, data, resample=Image.BICUBIC)
    bb = out.getchannel("A").getbbox()
    if bb:   # 위쪽 빈 곳만 자름 (아래 꼭짓점 = 맨 아래 가운데 유지)
        out = out.crop((0, bb[1], half * 2, by))
    return out

def put_b(name, dests, n):
    p = IN + name + ".png"
    if not os.path.exists(p): print("없음", name); return
    im = fit_diamond(clean(Image.open(p)), n)
    for d in dests: im.save(S + d + ".png")
    print(name, "→", dests[0], im.size)

lv = lambda b, n: [f"buildings/{b}_{i}" for i in range(1, n + 1)]
put_b("hut", lv("hut", 4), 2)
put_b("nice_hut", lv("nice_hut", 4), 2)
put_b("house", ["buildings/house"], 2)
put_b("main", lv("main", 5), 4)
put_b("warehouse", lv("warehouse", 7), 3)
put_b("forester", lv("forester", 4), 2)
put_b("ancient_bar", lv("ancient_bar", 4), 2)
put_b("quarry", ["buildings/quarry"], 3)
put_b("cafeteria", ["buildings/cafeteria"], 2)
put_b("patch", ["buildings/patch_empty"], 2)
put("tree", [f"obstacles/tree_{i}" for i in range(1, 8)])
put("apple_tree", ["obstacles/apple_tree"])
put("bush", ["obstacles/bush"])
put("berry_bush", ["obstacles/berry_bush"])
put("big_tree", ["obstacles/big_tree"])
put("icon_food", ["ui/icon_food"]); put("icon_wood", ["ui/icon_wood"]); put("icon_gold", ["ui/icon_coin"])
put("icon_stone", ["ui/icon_stone"]); put("icon_xp", ["ui/icon_star"])
os.makedirs(S + "portraits", exist_ok=True)
put("p_girl", ["portraits/girl"], 512); put("p_explorer", ["portraits/explorer"], 512)
for n, d in [("grass", "grass"), ("grass_flower", "flower"), ("forest_floor", "forest"), ("sand", "sand"), ("water", "water")]:
    seamless(n, d)
# 아이템 아이콘 4x4
names = "shell feather key map rope pot hammer basket flower seeds torch egg fish coconut amulet treasure".split()
sheet = Image.open(IN + "icon_items.png").convert("RGBA"); cw = sheet.width // 4; ch = sheet.height // 4
os.makedirs(S + "items", exist_ok=True)
for i, nm in enumerate(names):
    c = sheet.crop(((i % 4) * cw, (i // 4) * ch, (i % 4 + 1) * cw, (i // 4 + 1) * ch))
    c = clean(c); c.thumbnail((96, 96), Image.LANCZOS); c.save(S + f"items/{nm}.png")
print("items ok")

# ---------------------------------------------------------------- 2차: 장식·연못·폭포·초상·길
def key_bg(im, tol=60):
    """투명 배경이 아닌 그림: 테두리 색과 이어진 배경 + 그 둘레 빛번짐 제거"""
    im = im.convert("RGBA"); a = np.asarray(im).astype(np.int16)
    rgb = a[..., :3]
    if (a[..., 3] < 250).mean() > 0.2:   # 이미 투명
        return im
    bd = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    ref = np.median(bd, 0)
    # 배경 = 테두리에서 이어지고, 어둡거나(검정 배경) 테두리색과 비슷한 칸
    lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
    near = (np.abs(rgb - ref).sum(-1) < tol) | ((lum < 70) & (sat < 60))
    lab, _ = ndimage.label(near)
    ids = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, ids[ids > 0])
    obj = ndimage.binary_fill_holes(~bg)
    obj = ndimage.binary_opening(obj, iterations=3)
    lab, n = ndimage.label(obj)
    if n:
        sz = ndimage.sum(obj, lab, range(1, n + 1)); obj = lab == (int(np.argmax(sz)) + 1)
    out = np.asarray(im).copy(); out[..., 3] = np.where(obj, 255, 0)
    return Image.fromarray(out, "RGBA")

def deco(name, dest, width):
    im = clean(key_bg(Image.open(IN + name + ".png")))
    fit_w(im, width).save(S + dest + ".png"); print(name, "→", dest)

put_b("chicken_lair", ["buildings/chicken_lair"], 2)
for n_ in ["bonfire", "flowerbed", "bench", "cauldron"]:
    deco(n_, "buildings/" + n_, 230)          # 1x1 칸: 바닥 폭 256px, 장식은 살짝 작게
os.makedirs(S + "deco", exist_ok=True)
put_b("pond", ["deco/pond"], 6)
put_b("waterfall", ["deco/waterfall"], 4)
put("p_shaman", ["portraits/shaman"], 512); put("p_strongman", ["portraits/jamboa"], 512)
seamless("path", "path")

# ---------------------------------------------------------------- UI
U = S + "ui/"
def cells(name, cols, rows, bg=False):
    im = Image.open(IN + name + ".png").convert("RGBA")
    if bg: im = key_bg(im, 80)
    a = np.asarray(im)[..., 3] > 40
    # 빈 줄(투명)로 칸 나누기
    def split(prof, k):
        idx = np.nonzero(prof)[0]; segs = []; s0 = idx[0]; prev = idx[0]
        for i in idx[1:]:
            if i - prev > 6: segs.append((s0, prev + 1)); s0 = i
            prev = i
        segs.append((s0, prev + 1))
        return segs if len(segs) == k else [(round(i * len(prof) / k), round((i + 1) * len(prof) / k)) for i in range(k)]
    out = []
    for (y0, y1) in split(a.any(1), rows):
        row = a[y0:y1]
        for (x0, x1) in split(row.any(0), cols):
            out.append(clean(im.crop((x0, y0, x1, y1))))
    return out

def fit_h(im, h): return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)
def fit_box(im, w, h): c = im.copy(); c.thumbnail((w, h), Image.LANCZOS); return c

b = cells("ui_buttons", 2, 3, bg=True)
for im, nm in zip(b, ["green", "orange", "brown", "red", "gray", "teal"]): fit_h(im, 72).save(U + f"btn_{nm}.png")
r = cells("ui_round_buttons", 2, 2)
for im, nm, sz in zip(r, ["ok", "no", "close", "plus"], [96, 96, 96, 64]): fit_box(im, sz, sz).save(U + f"btn_{nm}.png")
p = cells("ui_panels", 2, 2)
fit_box(p[1], 200, 200).save(U + "panel_dark.png")       # 큰 창: 나무판
fit_box(p[2], 160, 160).save(U + "panel_quest.png")      # 퀘스트 창: 청록
fit_box(p[0], 160, 160).save(U + "panel_parch.png")
fit_box(p[3], 120, 120).save(U + "panel_card.png")
fit_box(p[1], 120, 120).save(U + "card_dark.png")
fit_box(p[2], 120, 120).save(U + "card_green.png")
fit_box(p[2], 128, 128).save(U + "row_blue.png")
lv_ = cells("ui_level", 3, 1)
fit_box(lv_[0], 128, 128).save(U + "star_blue.png"); fit_box(lv_[1], 96, 96).save(U + "icon_gem.png"); fit_box(lv_[2], 96, 96).save(U + "icon_smile.png")
m = cells("ui_menu_icons", 4, 3)
order = ["scroll", "map", "people", "bag", "trophy", "magnifier", "hourglass", "tools", "gear", "hammer"]
flat = []
mi = Image.open(IN + "ui_menu_icons.png").convert("RGBA"); cw = mi.width / 4; ch = mi.height / 3
for i, nm in enumerate(order):
    c = clean(mi.crop((round((i % 4) * cw), round((i // 4) * ch), round((i % 4 + 1) * cw), round((i // 4 + 1) * ch))))
    fit_box(c, 160, 160).save(U + f"ic_{nm}.png")
bits = cells("ui_bits", 3, 3)
for im, (nm, w, h) in zip(bits, [("speech", 160, 140), ("nameplate", 160, 72), ("banner", 300, 90), ("tab_on", 150, 80), ("tab_off", 150, 80),
                                 ("slot", 128, 128), ("slot_gold", 112, 112), ("ring", 160, 160), ("sign_plus", 140, 140)]):
    fit_box(im, w, h).save(U + nm + ".png")
bar = clean(Image.open(IN + "ui_bar.png")); fit_h(bar, 64).save(U + "res_bar.png")
pg = cells("ui_progress", 1, 2); fit_h(pg[0], 48).save(U + "prog_bg.png"); fit_h(pg[1], 48).save(U + "prog_fill.png")
print("ui ok")

# ---------------------------------------------------------------- 9칸 늘이기용 정리: 가운데 테두리 띠의 장식(지그재그·꽃·잎)을 민무늬로
def nine(path, l, t, r, b):
    im = Image.open(path).convert("RGBA"); a = np.asarray(im).copy(); H, W = a.shape[:2]
    a[:t, l:W - r] = a[:t, l:l + 1]; a[H - b:, l:W - r] = a[H - b:, l:l + 1]
    a[t:H - b, :l] = a[t:t + 1, :l]; a[t:H - b, W - r:] = a[t:t + 1, W - r:]
    Image.fromarray(a, "RGBA").save(path)
for nm, m in [("panel_dark", (46,) * 4), ("panel_quest", (38,) * 4), ("panel_parch", (38,) * 4), ("card_dark", (30,) * 4), ("card_green", (30,) * 4),
              ("row_blue", (30,) * 4), ("nameplate", (30, 26, 30, 30)), ("banner", (46, 30, 46, 30)), 
              ("tab_on", (30, 30, 30, 6)), ("tab_off", (30, 30, 30, 6)), ("res_bar", (66, 20, 26, 20))] + [("btn_" + c, (28,) * 4) for c in ["green", "orange", "brown", "red", "gray", "teal"]]:
    nine(U + nm + ".png", *m)
print("nine ok")

for c in ["green", "orange", "brown", "red", "gray", "teal"]:
    im = Image.open(U + f"btn_{c}.png"); im.resize((round(im.width * 40 / im.height), 40), Image.LANCZOS).save(U + f"btn_{c}_s.png")

# 말풍선: 둥근 모양이라 왼쪽 30%·가운데 높이에 곧은 띠를 끼워 넣어 9칸 늘이기용으로 (꼬리·꽃은 모서리 칸에)
sp = fit_box(bits[0], 110, 100); a = np.asarray(sp.convert("RGBA")); H, W = a.shape[:2]
cx = int(W * 0.28); cy = int(H * 0.52); k = 8
a = np.concatenate([a[:, :cx], np.repeat(a[:, cx:cx + 1], k, 1), a[:, cx:]], 1)
a = np.concatenate([a[:cy], np.repeat(a[cy:cy + 1], k, 0), a[cy:]], 0)
Image.fromarray(a, "RGBA").save(U + "speech.png")
print("speech", a.shape[1], a.shape[0], "margins", cx, cy, a.shape[1] - cx - k, a.shape[0] - cy - k)
