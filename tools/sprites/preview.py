"""생성된 스프라이트를 풀밭 위에 늘어놓은 확인용 시트"""
import os
import sys
from PIL import Image

SP = os.path.join(os.path.dirname(__file__), '../../app/src/main/assets/sprites')


def sheet(names, out, cols=6, cell=420, bg=(124, 190, 70)):
    imgs = [Image.open(os.path.join(SP, n + '.png')).convert('RGBA') for n in names]
    rows = (len(imgs) + cols - 1) // cols
    S = Image.new('RGBA', (cols * cell, rows * cell), bg + (255,))
    for i, im in enumerate(imgs):
        s = min(1.0, (cell - 10) / max(im.size))
        im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        x = (i % cols) * cell + (cell - im2.width) // 2
        y = (i // cols) * cell + cell - im2.height - 10
        S.alpha_composite(im2, (x, y))
    S.convert('RGB').save(out)


if __name__ == '__main__':
    sheet(sys.argv[2:], sys.argv[1])
