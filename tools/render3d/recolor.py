"""KayKit 팔레트 텍스처(8x4 그라데이션 칸) 다시 칠하기 — 원본과 똑같지 않게 가공
recolor(src, dst, {(열,행): (r,g,b)}, skin=(r,g,b)|None)
칸의 밝기 변화(그라데이션)는 살리고 색만 바꿈
"""
from PIL import Image
import numpy as np


def recolor(src, dst, cells, cols=8, rows=4):
    im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
    H, W = im.shape[:2]
    cw, ch = W // cols, H // rows
    for (cx, cy), tgt in cells.items():
        blk = im[cy * ch:(cy + 1) * ch, cx * cw:(cx + 1) * cw, :3]
        lum = blk @ np.array([0.299, 0.587, 0.114], np.float32)
        rel = lum / max(lum.mean(), 1.0)
        out = np.clip(np.array(tgt, np.float32)[None, None, :] * rel[..., None], 0, 255)
        im[cy * ch:(cy + 1) * ch, cx * cw:(cx + 1) * cw, :3] = out
    Image.fromarray(im.astype(np.uint8)).save(dst)


def warm_atlas(src, dst, straw=(222, 188, 112), stone=(160, 136, 104)):
    """중세 건물 팔레트를 원시 마을 느낌으로: 주황 지붕 → 짚, 회색 돌 → 따뜻한 흙돌"""
    import colorsys
    im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
    rgb = im[..., :3] / 255.0
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue_orange = (r >= g) & (g > b) & (sat > 0.45) & ((g - b) > 0.12)
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    st = np.array(straw, np.float32) / 255.0
    out = rgb.copy()
    rel = lum / max(lum[hue_orange].mean() if hue_orange.any() else 0.6, 1e-3)
    out[hue_orange] = np.clip(st[None, :] * rel[hue_orange][:, None], 0, 1)
    im[..., :3] = out * 255
    Image.fromarray(im.astype(np.uint8)).save(dst)
    recolor(dst, dst, {(2, 0): stone})
