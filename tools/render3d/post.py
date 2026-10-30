"""렌더 결과 후가공: 축소(슈퍼샘플), 채도·대비 조정, 원작 느낌의 짙은 테두리"""
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np


def finish(path_in, size, outline=(52, 34, 20), ow=1, sat=1.0, contrast=1.04, out=None):
    im = Image.open(path_in).convert('RGBA')
    im = im.resize(size, Image.LANCZOS)
    rgb = im.convert('RGB')
    rgb = ImageEnhance.Color(rgb).enhance(sat)
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    a = im.getchannel('A')
    im = Image.merge('RGBA', (*rgb.split(), a))
    if ow:
        # 그림자(반투명) 말고 몸체 실루엣만 테두리
        solid = a.point(lambda v: 255 if v > 200 else 0)
        grown = solid.filter(ImageFilter.MaxFilter(ow * 2 + 1)).filter(ImageFilter.GaussianBlur(0.6))
        ol = Image.new('RGBA', im.size, outline + (0,))
        ol.putalpha(grown.point(lambda v: int(v * 0.85)))
        base = Image.new('RGBA', im.size, (0, 0, 0, 0))
        base.alpha_composite(im.copy().convert('RGBA'))
        # 테두리를 그림자 위, 몸체 아래에 둠
        shadow_only = Image.fromarray(np.where((np.asarray(a) <= 200)[..., None], np.asarray(im), 0).astype(np.uint8))
        body = Image.fromarray(np.where((np.asarray(a) > 200)[..., None], np.asarray(im), 0).astype(np.uint8))
        res = Image.new('RGBA', im.size, (0, 0, 0, 0))
        res.alpha_composite(shadow_only)
        res.alpha_composite(ol)
        res.alpha_composite(body)
        im = res
    im.save(out or path_in)
    return im
