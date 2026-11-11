# 2차 UI·섬 그림 정리
import os, sys
sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image
from scipy import ndimage
import import_2d as I

def solid(im, fill=True):
    """가장 큰 덩어리만 남기고 구멍 메움 (창·버튼 바탕용)"""
    a = np.array(im)
    al = a[..., 3] > 60
    lab, n = ndimage.label(al)
    if n > 1:
        sz = ndimage.sum(al, lab, range(1, n + 1))
        al = lab == (1 + int(np.argmax(sz)))
    if fill:
        holes = ndimage.binary_fill_holes(al) & ~al
        if holes.any():
            # 구멍은 주변 바탕색(가장 흔한 색)으로 채움
            inner = a[al][:, :3]
            col = np.median(inner, axis=0).astype(np.uint8)
            a[holes, :3] = col
        al = ndimage.binary_fill_holes(al)
    a[..., 3] = al * 255
    return I.trim(Image.fromarray(a))

def white_bg(im):
    return I.key_gray(im)

def save(im, path, w):
    I.save(im, path, w)

UI = "ui2/"
for n, w, how in [
    ("ui_win_deal", 1180, "s"), ("ui_win_info", 680, "s"), ("ui_win_blue", 1040, "s"),
    ("ui_card_deal", 550, "s"), ("ui_card_info", 620, "s"), ("ui_reward_slot", 124, "s"),
    ("ui_band_upgrade", 1120, "w"), ("ui_btn_teal", 380, "w"), ("ui_btn_orange", 380, "w"),
    ("ui_btn_green", 380, "w"), ("ui_btn_gray", 380, "w"), ("ui_btn_close", 96, "s"),
    ("ui_btn_find", 104, "s"), ("ui_btn_info", 64, "w"), ("ui_portrait_ring", 300, "r"),
    ("ui_nameplate", 300, "w"), ("ui_speech", 1000, "w"), ("ui_quest_bar", 1360, "w"),
    ("ui_store_panel", 2340, "w"), ("ui_store_tab_on", 220, "s"), ("ui_store_tab_off", 200, "s"),
    ("ui_store_card", 440, "s"), ("ui_shield_cream", 110, "s"), ("ui_shield_red", 110, "s")]:
    im = I.load(n)
    if how == "w":
        im = solid(white_bg(im))
    elif how == "s":
        im = solid(im)
    else:
        im = I.trim(I.clean(im))
    im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
    p = "godot/assets/sprites2d/ui2/%s.png" % n[3:] if n.startswith("ui_") else ""
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)
    print(n, im.size)
for n in ["house", "production", "trade", "social", "storage", "decor"]:
    save(I.trim(I.clean(I.load("tab_ic_" + n))), "ui2/tab_" + n, 120)
save(I.trim(I.rembg_cut(I.load("tab_ic_special"))), "ui2/tab_special", 120)
# 섬
for k, f in [("grass", "tex_ground"), ("sea", "tex_sea2"), ("water", "tex_sea2"), ("sand", "tex_sand2")]:
    Image.open("art_in/incoming/%s.png" % f).convert("RGB").resize((512, 512), Image.LANCZOS).save("godot/assets/sprites2d/terrain/%s.png" % k)
save(I.trim(I.clean(I.load("rock_cluster_s"))), "obstacles/big_stone", 512)
save(I.trim(I.clean(I.load("rock_cluster_m"))), "obstacles/huge_stone", 512)
save(I.trim(I.clean(I.load("tree_pine"))), "obstacles/tree_6", 512)
save(I.trim(I.clean(I.load("fern"))), "obstacles/grass", 384)
save(I.trim(I.clean(I.load("mushrooms"))), "deco/mushrooms", 384)
for n in ["bridge_rope", "rock_ridge_h", "cliff_face_h", "cliff_waterfall"]:
    save(I.trim(I.rembg_cut(I.load(n))), "deco/" + n, 768)
save(I.trim(I.clean(I.load("cliff_cave"))), "deco/cliff_cave", 768)
print("ok")
