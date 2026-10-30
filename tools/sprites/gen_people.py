"""주민 캐릭터 프레임 → app/src/main/assets/sprites/people/
villager_<모습>_walk<0~3>.png, _idle.png, _work<0~1>.png  (오른쪽을 보는 그림, 왼쪽은 게임에서 뒤집음)
모습: 0 수염 사내, 1 머리띠 사내, 2 긴머리 여인, 3 꽁지머리 여인
python3 tools/sprites/gen_people.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from painter import Free, shade, OUTLINE, K, rgb  # noqa: E402
from PIL import ImageDraw  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), '../../app/src/main/assets/sprites/people')
os.makedirs(OUT, exist_ok=True)

LOOKS = [
    dict(skin=(200, 142, 96), cloth=(196, 112, 44), spots=True, hair=(58, 34, 20), style='beard'),
    dict(skin=(178, 120, 80), cloth=(92, 146, 58), spots=False, hair=(30, 20, 14), style='band'),
    dict(skin=(214, 160, 116), cloth=(184, 70, 60), spots=False, hair=(80, 44, 22), style='long'),
    dict(skin=(196, 140, 98), cloth=(70, 120, 170), spots=True, hair=(40, 26, 16), style='tail'),
]


def limb(c, x0, y0, x1, y1, w, col):
    """둥근 끝 팔다리 (외곽선 + 색)"""
    c.line([c.P(x0, y0), c.P(x1, y1)], OUTLINE[:3], w + 1.0)
    c.line([c.P(x0, y0), c.P(x1, y1)], col, w)
    c.line([c.P(x0 - 0.4, y0), c.P(x1 - 0.4, y1)], shade(col, 1.15), w * 0.35)


def person(look, pose, phase):
    L = LOOKS[look]
    skin, cloth, hair = L['skin'], L['cloth'], L['hair']
    c = Free(28, 36, 3)
    c.soft_ellipse((c.gx - 7 * K, c.gy - 2.2 * K, c.gx + 7 * K, c.gy + 2.2 * K), (20, 30, 10), 110, 1)
    bob = 0.0
    if pose == 'walk':
        sw = math.sin(phase * math.pi / 2) * 2.4
        bob = abs(math.sin(phase * math.pi / 2)) * 0.9
    else:
        sw = 0.0
    hip_y = -8.5 - bob
    # 뒤쪽 다리·팔
    limb(c, -1.4, hip_y, -1.4 - sw, -0.6, 2.4, shade(skin, 0.85))
    if pose != 'work':
        limb(c, -4.2, hip_y - 8.5, -4.8 + sw * 0.7, hip_y - 3.0, 2.0, shade(skin, 0.82))
    # 몸통 (구 명암)
    c.ellipse((c.gx - 5.4 * K, c.gy + (hip_y - 11.5) * K, c.gx + 5.4 * K, c.gy + (hip_y + 1.8) * K), shade(skin, 0.6), ow=0.8)
    c.sphere((c.gx - 5.0 * K, c.gy + (hip_y - 11.1) * K, c.gx + 5.0 * K, c.gy + (hip_y + 1.4) * K), skin, amb=0.6, dif=0.55, spec=0.05)
    # 허리옷 (털가죽)
    pts = [c.P(-5, hip_y - 2.5), c.P(5, hip_y - 2.5), c.P(5.6, hip_y + 3.5), c.P(2.5, hip_y + 2.2), c.P(0, hip_y + 4.2), c.P(-2.8, hip_y + 2.4), c.P(-5.6, hip_y + 3.6)]
    c.gpoly(pts, shade(cloth, 1.15), shade(cloth, 0.8), ow=0.8)
    if L['spots']:
        for (dx, dy) in [(-2.5, 0.2), (1.5, -0.8), (3.5, 1.2), (-0.5, 1.8)]:
            px, py = c.P(dx, hip_y + dy)
            c.ellipse((px - 0.8 * K, py - 0.6 * K, px + 0.8 * K, py + 0.6 * K), shade(cloth, 0.55), outline=False)
    if look >= 2:   # 여인: 가슴 덮개
        c.gpoly([c.P(-4.2, hip_y - 10), c.P(4.2, hip_y - 10), c.P(4.4, hip_y - 7), c.P(-4.4, hip_y - 7)], shade(cloth, 1.1), shade(cloth, 0.85), ow=0.6)
    # 이빨 목걸이
    for i in range(5):
        px, py = c.P(-2.4 + i * 1.2, hip_y - 10.8 + abs(i - 2) * -0.25)
        c.ellipse((px - 0.45 * K, py - 0.2 * K, px + 0.45 * K, py + 1.1 * K), (245, 240, 220), ow=0.3)
    # 앞쪽 다리
    limb(c, 1.6, hip_y, 1.6 + sw, -0.6, 2.5, skin)
    # 앞쪽 팔 (일할 때는 도구를 듦)
    sh_x, sh_y = 4.3, hip_y - 8.5
    if pose == 'work':
        ang = math.radians(-120 if phase == 0 else -10)
        hx, hy = sh_x + math.cos(ang) * 5.5, sh_y + math.sin(ang) * 5.5
        limb(c, sh_x, sh_y, hx, hy, 2.1, skin)
        # 돌도끼
        tx, ty = hx + math.cos(ang - 0.3) * 7, hy + math.sin(ang - 0.3) * 7
        c.line([c.P(hx, hy), c.P(tx, ty)], OUTLINE[:3], 2.4)
        c.line([c.P(hx, hy), c.P(tx, ty)], (150, 100, 56), 1.5)
        nx, ny = -math.sin(ang), math.cos(ang)
        head = [c.P(tx + nx * 3, ty + ny * 3), c.P(tx - nx * 1.5, ty - ny * 1.5), c.P(tx + math.cos(ang) * 2.5 + nx * 1.2, ty + math.sin(ang) * 2.5 + ny * 1.2)]
        c.gpoly(head, (196, 196, 202), (130, 130, 140), ow=0.7)
    else:
        limb(c, sh_x, sh_y, sh_x + 1.0 - sw * 0.7, hip_y - 3.0, 2.1, skin)
    # 머리
    hx0, hy0 = 0.6, hip_y - 16.5
    c.sphere((c.gx + (hx0 - 5.6) * K, c.gy + (hy0 - 5.8) * K, c.gx + (hx0 + 5.6) * K, c.gy + (hy0 + 5.4) * K), skin, amb=0.62, dif=0.55, spec=0.1)
    c.ellipse((c.gx + (hx0 - 5.6) * K, c.gy + (hy0 - 5.8) * K, c.gx + (hx0 + 5.6) * K, c.gy + (hy0 + 5.4) * K), skin, outline=True, ow=0.8, a=0)
    # 머리카락
    style = L['style']
    lay = c.layer()
    d = ImageDraw.Draw(lay)
    hb = (c.gx + (hx0 - 6.0) * K, c.gy + (hy0 - 6.6) * K, c.gx + (hx0 + 5.8) * K, c.gy + (hy0 + 1.4) * K)
    d.pieslice(hb, 160, 360, fill=rgb(hair))
    d.polygon([c.P(hx0 - 5, hy0 - 1), c.P(hx0 - 3.2, hy0 - 1), c.P(hx0 - 3.6, hy0 + 3.5), c.P(hx0 - 5.2, hy0 + 2.5)], fill=rgb(hair))
    if style == 'long':
        d.polygon([c.P(hx0 - 5.2, hy0 - 1), c.P(hx0 - 2.5, hy0), c.P(hx0 - 2.8, hy0 + 9), c.P(hx0 - 5.8, hy0 + 8)], fill=rgb(hair))
    if style == 'tail':
        d.ellipse((c.gx + (hx0 - 8.5) * K, c.gy + (hy0 - 4) * K, c.gx + (hx0 - 4) * K, c.gy + (hy0 + 1) * K), fill=rgb(hair))
    c.comp(lay)
    if style == 'band':
        c.line([c.P(hx0 - 4.8, hy0 - 2.2), c.P(hx0 + 4.6, hy0 - 2.6)], (210, 60, 50), 1.4)
        c.line([c.P(hx0 - 4.5, hy0 - 2.2), c.P(hx0 - 6.5, hy0 - 6.5)], (240, 220, 120), 1.0)
    if style == 'long':
        px, py = c.P(hx0 - 1.5, hy0 - 4.2)
        c.ellipse((px - 1.4 * K, py - 1.4 * K, px + 1.4 * K, py + 1.4 * K), (250, 120, 160), ow=0.4)
    if style == 'beard':
        c.gpoly([c.P(hx0 + 0.5, hy0 + 1.5), c.P(hx0 + 4.4, hy0 + 1.0), c.P(hx0 + 3.0, hy0 + 5.2), c.P(hx0 + 0.8, hy0 + 4.6)], shade(hair, 1.2), hair, ow=0.5)
    # 눈·코
    ex, ey = c.P(hx0 + 3.0, hy0 - 0.4)
    c.ellipse((ex - 0.9 * K, ey - 1.0 * K, ex + 0.9 * K, ey + 1.0 * K), (255, 255, 255), outline=False)
    c.ellipse((ex - 0.2 * K, ey - 0.55 * K, ex + 0.75 * K, ey + 0.55 * K), (40, 26, 14), outline=False)
    nx_, ny_ = c.P(hx0 + 5.3, hy0 + 0.9)
    c.ellipse((nx_ - 0.8 * K, ny_ - 0.7 * K, nx_ + 0.6 * K, ny_ + 0.7 * K), shade(skin, 0.85), outline=False)
    if look >= 2:
        mx, my = c.P(hx0 + 3.0, hy0 + 2.6)
        c.line([(mx - 0.8 * K, my), (mx + 0.8 * K, my)], (170, 70, 60), 0.6)
    return c


if __name__ == '__main__':
    for look in range(4):
        for f in range(4):
            person(look, 'walk', f).save(os.path.join(OUT, f'villager_{look}_walk{f}.png'))
        person(look, 'idle', 0).save(os.path.join(OUT, f'villager_{look}_idle.png'))
        for f in range(2):
            person(look, 'work', f).save(os.path.join(OUT, f'villager_{look}_work{f}.png'))
    print('people done')
