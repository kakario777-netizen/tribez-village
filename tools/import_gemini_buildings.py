# 제미나이 건물 그림 → 게임 그림(sprites2d/buildings)
# 정마름모 바닥: 그림 폭 = 바닥 마름모 폭(왼쪽~오른쪽 꼭짓점), 그림 아래 끝 = 바닥 아래 꼭짓점.
# 흰 배경은 가장자리에서 이어진 흰색만 지움. 오른쪽 아래 반짝이 표시 지움.
# 사용: python3 tools/import_gemini_buildings.py <그림 폴더> [미리보기.png]
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'godot', 'assets', 'sprites2d', 'buildings')

# 파일 이름 → (게임 그림 이름, 칸 수)
MAP = {
    'Gemini_Generated_Image_1mef11mef11mef11_1.png': None,
}
FOOT = {'main': 4, 'warehouse': 3, 'quarry': 3, 'lumber_mill': 3, 'pig_farm': 3, 'theater': 3, 'construction_3': 3,
        'construction_4': 4, 'construction_2': 2, 'cauldron': 1, 'flowerbed': 1, 'pretty_bush': 1, 'bench': 1, 'bonfire': 1, 'construction1': 1}


def foot(name):
    base = name.rsplit('_', 1)[0] if name[-1].isdigit() and '_' in name else name
    return FOOT.get(name, FOOT.get(base, 2))


def remove_white(a):
    rgb = a[..., :3].astype(int)
    white = (np.abs(rgb - 255).max(axis=2) < 28)
    lab, _ = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    alpha = a[..., 3].copy()
    alpha[bg] = 0
    # 가장자리 1~2px 부드럽게
    soft = ndimage.binary_dilation(bg, iterations=2) & ~bg
    alpha[soft] = (alpha[soft] * 0.6).astype(np.uint8)
    a[..., 3] = alpha
    return a


def process(path, name, n):
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    if a[..., 3].min() == 255:
        a = remove_white(a)
    h, w = a.shape[:2]
    m = a[..., 3] > 128
    # 반짝이 표시(오른쪽 아래 구석의 따로 떨어진 작은 덩어리) 지우기
    lab, k = ndimage.label(m)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl[0].start > h * 0.86 and sl[1].start > w * 0.86:
            a[..., 3][lab == i] = 0
            m[lab == i] = False
    ys, xs = np.nonzero(m)
    lx, rx = xs.min(), xs.max()
    ly = int(np.median(ys[xs <= lx + 3]))
    ry = int(np.median(ys[xs >= rx - 3]))
    vy = (ly + ry) / 2
    bottom = int(round(vy + (rx - lx) / 4))
    top = ys.min()
    # 바닥이 없는 건물(지붕·잎이 가장 넓음)·1칸 물건: 가장 낮은 앞 모서리를 아래 꼭짓점으로, 폭은 안내 그림 비율
    cx0 = (lx + rx) // 2
    band = m[:, max(0, cx0 - w // 25):cx0 + w // 25]
    low = np.nonzero(band.any(axis=1))[0].max()
    if n == 1 or low > bottom + 0.03 * h:
        ratio = 0.75 if n == 1 else 0.9375
        W = int(w * ratio) if h > w else int((rx - lx))
        if n == 1 and rx - lx > W:
            W = rx - lx            # 1칸 물건이 칸보다 넓으면 늘리지 않고 통째로 줄여 칸에 맞춤
        bx = cx0
        lx, rx = bx - W // 2, bx + W // 2
        bottom = low
    out = Image.fromarray(a).crop((int(lx), int(top), int(rx) + 1, int(bottom) + 1))
    tw = min(out.width, n * 2 * 32 * 3)
    out = out.resize((tw, round(out.height * tw / out.width)), Image.LANCZOS)
    out.save(os.path.join(OUT, name + '.png'))
    return out


# 1일차·2일차 합격 그림 (제미나이 파일 이름 → 게임 그림 이름)
PICK = {
    'dl1': {
        1: 'main_1', 37: 'main_2', 38: 'main_3', 39: 'main_4', 40: 'main_5',
        35: 'hut_1', 24: 'hut_2', 25: 'hut_3', 26: 'hut_4',
        16: 'nice_hut_1', 27: 'nice_hut_2', 20: 'nice_hut_3', 21: 'nice_hut_4',
        18: 'house_1', 22: 'house_2', 23: 'house_3', 12: 'house_4',
        17: 'forester_1', 13: 'forester_2', 14: 'forester_3', 15: 'forester_4',
        5: 'quarry', 6: 'pig_farm', 7: 'warehouse', 10: 'shaman_shop', 36: 'lumber_mill',
        2: 'cauldron', 3: 'flowerbed', 31: 'pretty_bush', 32: 'bench', 33: 'bonfire',
        29: 'construction_3',
    },
    'dl2': {1: 'patch_empty', 2: 'cafeteria', 3: 'trading_post', 4: 'chicken_lair', 7: 'construction_2', 8: 'construction_4'},
}

if __name__ == '__main__':
    src = sys.argv[1]
    lst = [l.split(' ', 1) for l in open(os.path.join(src, 'gem_idx.txt')).read().split('\n')]
    files = {int(i): os.path.join(src, f) for i, f in lst}
    done = []
    for i, name in PICK['dl1'].items():
        done.append((name, process(files[i], name, foot(name))))
    base = 41
    for i, name in PICK['dl2'].items():
        done.append((name, process(files[base + i], name, foot(name))))
    if len(sys.argv) > 2:   # 확인용: 마름모 바닥선 겹쳐 보기
        S = 220
        cols = 8
        sheet = Image.new('RGB', (cols * S, ((len(done) + cols - 1) // cols) * int(S * 1.6)), (90, 140, 90))
        d = ImageDraw.Draw(sheet)
        for k, (name, im) in enumerate(done):
            t = im.copy(); t.thumbnail((S - 10, int(S * 1.6) - 10))
            x0 = (k % cols) * S + (S - t.width) // 2; y0 = (k // cols) * int(S * 1.6) + int(S * 1.6) - 5 - t.height
            sheet.paste(t, (x0, y0), t)
            W = t.width; bx, by = x0 + W / 2, y0 + t.height
            d.line([(x0, by - W / 4), (bx, by), (x0 + W, by - W / 4), (bx, by - W / 2), (x0, by - W / 4)], fill=(0, 255, 255), width=1)
            d.text(((k % cols) * S + 4, (k // cols) * int(S * 1.6) + 4), name, fill='white')
        sheet.save(sys.argv[2])
    print(len(done), 'done')
