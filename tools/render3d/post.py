"""렌더 결과 후가공: 축소(슈퍼샘플), 채도·대비 조정, 원작 느낌의 짙은 테두리"""
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np


def finish(path_in, size, outline=(52, 34, 20), ow=1, sat=1.0, contrast=1.04, out=None, shadow_blur=None):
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
        grown = solid.filter(ImageFilter.MaxFilter(ow * 2 + 1)).filter(ImageFilter.GaussianBlur(1.0))
        ol = Image.new('RGBA', im.size, outline + (0,))
        ol.putalpha(grown.point(lambda v: int(v * 0.4)))
        base = Image.new('RGBA', im.size, (0, 0, 0, 0))
        base.alpha_composite(im.copy().convert('RGBA'))
        # 테두리를 그림자 위, 몸체 아래에 둠
        shadow_only = Image.fromarray(np.where((np.asarray(a) <= 200)[..., None], np.asarray(im), 0).astype(np.uint8))
        # 바닥 그림자는 번지듯 부드럽게 + 물체가 땅에 닿는 곳은 살짝 짙게(접지 그늘)
        sb = shadow_blur if shadow_blur is not None else max(2.0, im.width / 90)
        sa = np.asarray(shadow_only.getchannel('A')).astype(np.float32)
        body_m = (np.asarray(a) > 200)
        rows = np.where(body_m.any(1))[0]
        contact = np.zeros_like(sa)
        if len(rows):
            y0, y1 = rows[0], rows[-1]
            band = np.zeros_like(body_m); band[int(y1 - (y1 - y0) * 0.16):y1 + 1] = True
            contact = (body_m & band).astype(np.float32) * 95
        blur_s = np.asarray(Image.fromarray(sa.astype(np.uint8)).filter(ImageFilter.GaussianBlur(sb))).astype(np.float32)
        blur_c = np.asarray(Image.fromarray(contact.astype(np.uint8)).filter(ImageFilter.GaussianBlur(sb * 1.2))).astype(np.float32)
        comb = np.maximum(blur_s * 1.15, blur_c)
        # 그림 가장자리에서 그림자가 칼같이 잘리지 않게 서서히 사라지게
        hh, ww = comb.shape
        ex = np.minimum(np.arange(ww), np.arange(ww)[::-1]).astype(np.float32) / max(1.0, ww * 0.1)
        ey = np.minimum(np.arange(hh), np.arange(hh)[::-1]).astype(np.float32) / max(1.0, hh * 0.06)
        comb *= np.clip(ex, 0, 1)[None, :] * np.clip(ey, 0, 1)[:, None]
        sh_img = Image.fromarray(np.clip(comb, 0, 255).astype(np.uint8))
        shadow_only = Image.new('RGBA', im.size, (18, 26, 8, 0)); shadow_only.putalpha(sh_img)
        body = Image.fromarray(np.where((np.asarray(a) > 200)[..., None], np.asarray(im), 0).astype(np.uint8))
        res = Image.new('RGBA', im.size, (0, 0, 0, 0))
        res.alpha_composite(shadow_only)
        res.alpha_composite(ol)
        res.alpha_composite(body)
        im = res
    im.save(out or path_in)
    return im
