# 초상화 → 금테 원 안에 들어갈 둥근 얼굴 그림 (얼굴이 원 가운데 오게 잘라서 원 밖은 투명)
import numpy as np
from PIL import Image, ImageDraw
SRC = {"girl": "godot/assets/sprites2d/portraits/girl.png", "explorer": "godot/assets/sprites/portraits/explorer.png",
       "jamboa": "godot/assets/sprites/portraits/jamboa.png", "shaman": "godot/assets/sprites/portraits/shaman.png"}
OUT = "godot/assets/sprites2d/faces/%s.png"
import os; os.makedirs("godot/assets/sprites2d/faces", exist_ok=True)
D = 256
for k, p in SRC.items():
    im = Image.open(p).convert("RGBA")
    a = np.array(im)[..., 3] > 40
    ys, xs = np.where(a)
    top, bot, l, r = ys.min(), ys.max(), xs.min(), xs.max()
    h = bot - top
    band = a[top:top + int(h * 0.35)]
    cx = np.where(band)[1].mean()
    side = (r - l) * 0.66
    y0 = top - side * 0.06
    if k == "girl":   # 상반신 크게 그린 그림: 얼굴(눈·입)이 원 가운데 오게
        cx, side = im.width * 0.5, im.width * 0.86
        y0 = im.height * 0.40 - side * 0.52
    crop = im.crop((int(cx - side / 2), int(y0), int(cx + side / 2), int(y0 + side))).resize((D, D), Image.LANCZOS)
    bg = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    ImageDraw.Draw(bg).ellipse((0, 0, D - 1, D - 1), fill=(110, 176, 200, 255))
    bg.alpha_composite(crop)
    m = Image.new("L", (D, D), 0)
    ImageDraw.Draw(m).ellipse((0, 0, D - 1, D - 1), fill=255)
    bg.putalpha(Image.fromarray(np.minimum(np.array(bg)[..., 3], np.array(m))))
    bg.save(OUT % k)
print("ok")
