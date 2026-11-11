"""2D 개편 1단계용 임시 그림(나중에 GPT 그림으로 전부 교체). godot/assets/sprites2d/ 에 만듦.
건물: 가로 = 칸수 x 128px (게임 1단위 = 2px), 아래 변 = 바닥 아래 변."""
import json, os
from PIL import Image, ImageDraw, ImageFont
R = "godot/assets/sprites2d/"
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
OL = (60, 40, 25, 255)
def save(im, p):
    os.makedirs(os.path.dirname(R + p), exist_ok=True); im.save(R + p + ".png")
def label(d, w, y, t):
    tw = d.textlength(t, font=F); d.text(((w - tw) / 2, y), t, font=F, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=OL)

for b in json.load(open("godot/data/buildings.json")):
    w, h = b["size"]; W = w * 128; base = h * 128; roof = int(W * 0.55); H = base + roof
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    c = tuple(int(b.get("color", "#c8a060").lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) if str(b.get("color", "")).startswith("#") else (200, 160, 96)
    d.rectangle([4, H - base * 0.55, W - 5, H - 5], fill=(150, 105, 60, 255), outline=OL, width=5)       # 앞 벽
    d.rectangle([W * 0.4, H - base * 0.4, W * 0.6, H - 5], fill=(70, 45, 25, 255), outline=OL, width=4)  # 문
    d.polygon([(0, H - base * 0.5), (W / 2, 6), (W - 1, H - base * 0.5)], fill=c + (255,), outline=OL)  # 지붕
    d.line([(0, H - base * 0.5), (W / 2, 6), (W - 1, H - base * 0.5)], fill=OL, width=5)
    label(d, W, H - base * 0.55 - 30, b["id"])
    save(im, "buildings/" + b["id"])

o = json.load(open("godot/data/obstacles.json"))["list"]
for x in o:
    i = x["id"]; w, h = x.get("size", [1, 1]); W = max(1, w) * 128; d0 = None
    if i in ("tree", "apple_tree", "big_tree"):
        H = int(W * 1.6); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
        d.rectangle([W * 0.42, H * 0.55, W * 0.58, H - 4], fill=(120, 80, 45, 255), outline=OL, width=4)
        d.ellipse([6, 6, W - 6, H * 0.72], fill=(90, 160, 70, 255), outline=OL, width=5)
        if i == "apple_tree":
            for (ax, ay) in [(.3, .3), (.6, .25), (.45, .5), (.7, .45)]: d.ellipse([W * ax - 9, H * ay - 9, W * ax + 9, H * ay + 9], fill=(220, 50, 40, 255), outline=OL, width=2)
    elif i in ("bush", "berry_bush", "grass"):
        H = int(W * 0.8); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
        d.ellipse([8, 8, W - 8, H - 4], fill=(100, 170, 70, 255), outline=OL, width=5)
        if i == "berry_bush":
            for k in range(7): d.ellipse([20 + k * 13, 25 + (k % 3) * 18, 34 + k * 13, 39 + (k % 3) * 18], fill=(220, 40, 60, 255), outline=OL, width=2)
    elif i in ("stone", "big_stone", "huge_stone", "gold_vein", "stump", "chest", "chest_jamboa", "murlod"):
        H = int(W * 0.8); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
        col = {"stump": (130, 85, 45), "chest": (160, 110, 50), "chest_jamboa": (160, 110, 50), "murlod": (110, 170, 90), "gold_vein": (150, 145, 140)}.get(i, (160, 155, 150))
        d.ellipse([8, H * 0.2, W - 8, H - 4], fill=col + (255,), outline=OL, width=5)
        if i == "gold_vein": d.line([(W * .3, H * .5), (W * .7, H * .7)], fill=(240, 200, 40, 255), width=8)
        if i == "murlod":
            d.ellipse([W * .3, H * .4, W * .42, H * .52], fill=(255, 255, 255, 255)); d.ellipse([W * .58, H * .4, W * .7, H * .52], fill=(255, 255, 255, 255))
    else:
        H = int(W * 0.9); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
        d.rectangle([6, H * 0.15, W - 6, H - 4], fill=(150, 130, 110, 255), outline=OL, width=5)
    label(d, W, H * 0.45, i)
    save(im, "obstacles/" + i)
    if i == "berry_bush":
        im2 = Image.new("RGBA", (W, H)); d2 = ImageDraw.Draw(im2); d2.ellipse([8, 8, W - 8, H - 4], fill=(100, 170, 70, 255), outline=OL, width=5); save(im2, "obstacles/berry_bush_empty")

def person(col, back, bob, step):
    im = Image.new("RGBA", (48, 80)); d = ImageDraw.Draw(im); y = 4 - bob
    d.ellipse([10, 44 + y, 38, 76], fill=col + (255,), outline=OL, width=3)                 # 몸
    d.ellipse([8, 10 + y, 40, 44 + y], fill=(240, 200, 160, 255) if not back else (60, 40, 30, 255), outline=OL, width=3)  # 머리
    if not back: d.ellipse([28, 24 + y, 32, 28 + y], fill=OL)
    d.line([(18, 74), (18 - step, 79)], fill=OL, width=4); d.line([(30, 74), (30 + step, 79)], fill=OL, width=4)
    return im
cols = [(200, 80, 60), (70, 130, 200), (220, 170, 40), (120, 170, 90)]
for v, c in enumerate(cols):
    for back in (False, True):
        sfx = "_b" if back else ""
        for f in range(2): save(person(c, back, f, 0), f"people/villager_{v}_idle{f}{sfx}")
        for f in range(8): save(person(c, back, f % 2 * 3, [-4, 0, 4, 0][f % 4]), f"people/villager_{v}_walk{f}{sfx}")
        for f in range(4): save(person(c, back, f % 2 * 4, 0), f"people/villager_{v}_work{f}{sfx}")
for back in (False, True):
    sfx = "_b" if back else ""
    for nm, n in [("idle", 2), ("walk", 8), ("peck", 4)]:
        for f in range(n): save(person((240, 240, 230), back, f % 2 * 3, [-4, 0, 4, 0][f % 4]).resize((96, 160)), f"pets/rooster_{nm}{f}{sfx}")
print("ok")
