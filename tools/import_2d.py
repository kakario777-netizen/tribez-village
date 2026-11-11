# 사용자가 만든 2D 그림(art_in/incoming) → godot/assets/sprites2d 로 정리
# - 투명 여백 잘라내기, 크기 줄이기
# - 검은 배경+빛 번짐 그림은 rembg 로 물체만 남김(반투명 없이 0/255)
# - 여러 개가 한 장에 있는 그림은 투명 구멍 기준으로 조각내기
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

SRC = "art_in/incoming"
DST = "godot/assets/sprites2d"
_sess = None


def load(n):
    return Image.open(os.path.join(SRC, n + ".png")).convert("RGBA")


def rembg_cut(im):
    global _sess
    from rembg import remove, new_session
    if _sess is None:
        _sess = new_session("isnet-general-use")
    m = remove(im.convert("RGB"), session=_sess, only_mask=True)
    a = (np.array(m) > 128).astype(np.uint8)
    a = ndimage.binary_opening(a, iterations=1)
    a = ndimage.binary_fill_holes(a)
    arr = np.array(im)
    arr[..., 3] = a * 255
    return Image.fromarray(arr)


def key_gray(im):
    """흰·회색 바탕(가짜 체크무늬 포함) 지우기: 채도 낮고 밝은 픽셀을 투명으로"""
    arr = np.array(im).astype(int)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
    bg = (mx - mn < 22) & (mx > 175)
    lab, _ = ndimage.label(bg)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(edge))
    out = np.array(im); out[..., 3] = np.where(m, 0, out[..., 3])
    return Image.fromarray(out)


def clean(im):
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] < 40, 0, 255)   # 반투명 없이
    return Image.fromarray(a)


def trim(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def fit(im, maxw):
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    return im


def pieces(im, n, axis="x"):
    """투명 기준으로 덩어리를 찾아 큰 것부터 n 개, 왼→오(또는 위→아래) 순서"""
    a = np.array(im)[..., 3] > 0
    a2 = ndimage.binary_dilation(a, iterations=6)
    lab, k = ndimage.label(a2)
    objs = ndimage.find_objects(lab)
    sizes = [(int((lab[o] == i + 1).sum()), o) for i, o in enumerate(objs)]
    sizes.sort(key=lambda s: -s[0])
    sel = [o for _, o in sizes[:n]]
    sel.sort(key=lambda o: (o[1].start if axis == "x" else o[0].start))
    return [trim(im.crop((o[1].start, o[0].start, o[1].stop, o[0].stop))) for o in sel]


def grid(im, cols, rows):
    """칸 나누기 → 칸마다 물체만"""
    out = []
    cw, ch = im.width / cols, im.height / rows
    for r in range(rows):
        for c in range(cols):
            out.append(trim(im.crop((int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)))))
    return out


def save(im, path, maxw=512):
    p = os.path.join(DST, path + ".png")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fit(im, maxw).save(p, optimize=True)


def sheet_cells(im, n):
    """가로 n칸 시트(1536 폭) → 칸별 그림 (칸 크기 동일하게, 발 기준 아래 맞춤)"""
    cw = im.width / 4
    cells = []
    for i in range(n):
        c = im.crop((int(i * cw), 0, int((i + 1) * cw), im.height))
        cells.append(c)
    # 모든 칸의 물체를 감싸는 공통 상자로 자름 (칸끼리 위치·크기 유지)
    boxes = [c.getbbox() for c in cells if c.getbbox()]
    l = min(b[0] for b in boxes); t = min(b[1] for b in boxes)
    r = max(b[2] for b in boxes); btm = max(b[3] for b in boxes)
    return [c.crop((l, t, r, btm)) for c in cells]


def main():
    # ---- 건물 (그대로)
    B = ["main", "hut", "nice_hut", "house", "warehouse", "forester", "quarry", "ancient_bar", "cafeteria",
         "chicken_lair", "cauldron", "flowerbed", "pretty_bush", "bonfire", "bench", "patch_empty"]
    for n in B:
        save(trim(clean(load(n))), "buildings/" + n)
    save(trim(clean(load("patch_empty"))), "buildings/patch")
    for lv in (2, 3, 4, 5):
        save(trim(clean(load("house_fancy"))), "buildings/house_%d" % lv)
    save(trim(clean(load("construction"))), "buildings/construction")
    crops = {"watermelon": ["patch_vine_s1", "patch_watermelon_s2", "patch_watermelon_s3"],
             "pumpkin": ["patch_vine_s1b", "patch_pumpkin_s2", "patch_pumpkin_s3"],
             "corn": ["patch_corn_s1", "patch_corn_s2", "patch_corn_s3"],
             "wheat": ["patch_wheat_s1", "patch_wheat_s2", "patch_wheat_s3"]}
    for c, fs in crops.items():
        for i, f in enumerate(fs):
            save(trim(clean(load(f))), "buildings/patch_%s_%d" % (c, i + 1))

    # ---- 자연물·장애물
    O = ["apple_tree", "big_tree", "bush", "berry_bush", "chest", "chest_jamboa", "grass", "stump", "stone",
         "big_stone", "huge_stone", "gold_vein", "cave", "airplane", "jamboa_ruin", "murlod_hut"]
    for n in O:
        save(trim(clean(load(n))), "obstacles/" + n)
    save(trim(clean(load("bush"))), "obstacles/berry_bush_empty")
    for i, p in enumerate(pieces(clean(load("tree_x3")), 3)):
        save(p, "obstacles/tree_%d" % (i + 1))
    for i, p in enumerate(pieces(clean(load("palm_x2")), 2)):
        save(p, "obstacles/tree_%d" % (i + 4))
    for i, p in enumerate(pieces(key_gray(load("flowers_x3")), 3)):
        save(clean(p), "deco/flowers_%d" % (i + 1), 256)
    for i, p in enumerate(pieces(clean(load("clouds_x3")), 3)):
        save(p, "cloud_%d" % (i + 1))
        save(p, "fog/puff_%d" % (i + 1))
    st = pieces(clean(load("stake_x2")), 2)
    save(st[0], "terrain/border_1", 128); save(st[1], "terrain/border_2", 128)
    save(trim(clean(load("sign_territory"))), "ui/sign_plus", 256)
    save(trim(clean(load("sign_explore"))), "ui/sign_explore", 256)
    # 바위벽·폭포·연못 (다음 단계에서 배치)
    for n in ["rockwall_block", "rockwall_corner", "rockwall_corner_r", "rockwall_curve_l", "rockwall_curve_r",
              "rockwall_end_l", "rockwall_h", "rockwall_top", "waterfall_f1", "waterfall_f2", "waterfall_f3",
              "pond_f1", "pond_f2", "edge_grass_strip", "edge_foam_strip"]:
        save(trim(clean(load(n))), "deco/" + n, 768)
    save(trim(rembg_cut(load("rockwall_end_r"))), "deco/rockwall_end_r", 768)

    # ---- 바닥 질감 (이어 붙는 그림)
    T = {"grass": "tex_grass_tuft", "flower": "tex_flower", "forest": "tex_forest", "sand": "tex_sand",
         "sea": "tex_sea", "water": "tex_sea", "path": "tex_path", "rock": "tex_rock"}
    for k, f in T.items():
        Image.open(os.path.join(SRC, f + ".png")).convert("RGB").resize((512, 512), Image.LANCZOS).save(
            os.path.join(DST, "terrain", k + ".png"), optimize=True)
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(os.path.join(DST, "terrain", "grass_macro.png"))

    # ---- 오로라 (검은 배경 → 물체만)
    for n, cnt in [("npc_aurora_walk_front", 4), ("npc_aurora_walk_back", 4), ("npc_aurora_walk_side", 4),
                   ("npc_aurora_idle", 2), ("npc_aurora_wave", 2), ("npc_aurora_work", 4), ("npc_aurora_front", 1)]:
        cells = sheet_cells(rembg_cut(load(n)), cnt)
        for i, c in enumerate(cells):
            save(c, "npc/%s_%d" % (n[4:], i), 256)
    for n in ["npc_aurora_portrait", "npc_aurora_portrait_happy", "npc_aurora_portrait_worry"]:
        save(trim(clean(load(n))), "npc/" + n[4:], 512)
    save(trim(clean(load("npc_aurora_portrait"))), "portraits/girl", 512)

    # ---- UI
    res = grid(clean(load("ui_res_icons_x8")), 4, 2)
    for nm, im in zip(["icon_coin", "icon_food", "icon_wood", "icon_stone", "icon_gem", "icon_star", "icon_smile", "icon_worker"], res):
        save(im, "ui/" + nm, 128)
    men = grid(clean(load("ui_menu_icons_x12")), 4, 3)
    for nm, im in zip(["ic_scroll", "ic_map", "ic_people", "ic_bag", "ic_trophy", "ic_magnifier", "ic_hourglass", "ic_tools", "ic_gear", "ic_hammer"], men):
        save(im, "ui/" + nm, 160)
    rnd = grid(clean(load("ui_round_x4")), 2, 2)
    for nm, im in zip(["btn_ok", "btn_no", "btn_close", "btn_plus"], rnd):
        save(im, "ui/" + nm, 160)
    sm = grid(clean(load("ui_small_icons_x8")), 4, 2)
    for nm, im in zip(["s_hourglass", "s_check", "s_cross", "s_lock", "s_alert", "s_magnifier", "s_axe", "s_up"], sm):
        save(im, "ui/" + nm, 96)
    it = grid(clean(load("ui_item_icons_x16")), 4, 4)
    for nm, im in zip(["shell", "feather", "key", "map", "rope", "pot", "stone_axe", "basket", "flower", "seeds",
                       "torch", "egg", "fish", "coconut", "necklace", "pouch"], it):
        save(im, "items/" + nm, 128)
    cr = pieces(key_gray(load("ui_crop_icons_x4b")), 4)
    for nm, im in zip(["watermelon", "pumpkin", "corn", "wheat"], cr):
        save(clean(im), "items/crop_" + nm, 128)
    tabs = pieces(clean(load("ui_tabs_x2")), 2)
    save(tabs[0], "ui/tab_on", 256); save(tabs[1], "ui/tab_off", 256)
    print("ok")


if __name__ == "__main__":
    main()
