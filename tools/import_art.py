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

lv = lambda b, n: [f"buildings/{b}_{i}" for i in range(1, n + 1)]
put("hut", lv("hut", 4))
put("nice_hut", lv("nice_hut", 4))
put("house", ["buildings/house"])
put("main", lv("main", 5))
put("warehouse", lv("warehouse", 7))
put("forester", lv("forester", 4))
put("ancient_bar", lv("ancient_bar", 4))
put("quarry", ["buildings/quarry"])
put("cafeteria", ["buildings/cafeteria"])
put("patch", ["buildings/patch_empty"])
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
