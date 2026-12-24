#!/usr/bin/env python3
"""매끈한 그림을 다른 픽셀 그림과 같은 도트 크기(게임 1 = 2점)의 픽셀로: 줄이고 → 색 수 제한 → 가장자리 또렷하게. 모양·디자인은 그대로"""
import sys, numpy as np
from PIL import Image, ImageFilter
def pixelize(im, w, colors=56, sharp=70):
    im = im.convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:]; h = round(im.height * w / im.width)
    ch = [np.asarray(Image.fromarray(a[..., i], 'F').resize((w, h), Image.BOX if im.width > w * 1.6 else Image.LANCZOS)) for i in range(4)]
    al = ch[3]; rgb = np.stack([c / np.maximum(al, 1e-3) for c in ch[:3]], -1)
    o = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('uint8')).filter(ImageFilter.UnsharpMask(1.0, sharp, 2))
    m = al > .5; v = np.asarray(o)[m]                       # 보이는 점만으로 색표를 만듦
    pal = Image.fromarray(v[None]).quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=3)
    q = np.asarray(o.quantize(palette=pal, dither=Image.Dither.NONE).convert('RGB'))
    out = np.zeros((h, w, 4), 'uint8'); out[..., :3] = q; out[..., 3] = m * 255; out[~m] = 0
    return Image.fromarray(out)
