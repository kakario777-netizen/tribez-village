#!/usr/bin/env python3
"""거대 닭 동작(b_chicken_*, 128px 캐릭터) → godot/assets/sprites2d/pets. east=앞쪽 오른쪽, north=뒤쪽 오른쪽(_b). 원래 크기 그대로(늘리지 않음)"""
import json, os, glob
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); F = R + '/pixellab/out/b_chicken_run/'; D = R + '/godot/assets/sprites2d/pets/'
A = {}
for i, a in enumerate(json.load(open(F + 'info.json'))['animations']):
    for k, d in enumerate(a['directions']):
        A[a['animation_type'], d['direction']] = [Image.open(f'{F}c_animations_{i}_directions_{k}_frames_{n}.png').convert('RGBA') for n in range(d['frame_count'])]
boxes = [im.getbbox() for v in A.values() for im in v]; stand = next(v for (t, d), v in A.items() if 'standing, blinki' in t and d == 'east')[0].getbbox()
l, t, r = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes); feet = stand[3]
for p in glob.glob(D + 'rooster_*.png*'): os.remove(p)
for key, w in (('idle', 'blinki'), ('walk', 'walking'), ('peck', 'pecking'), ('run', 'running')):
    for dn, s in (('east', ''), ('north', '_b')):
        fr = next(v for (tt, d), v in A.items() if w in tt and d == dn)
        cx = (fr[0].getbbox()[0] + fr[0].getbbox()[2]) // 2; h = max(cx - l, r - cx)
        for n, im in enumerate(fr): im.crop((cx - h, t, cx + h, feet + 2)).save(f'{D}rooster_{key}{n}{s}.png')
print('닭', 2 * h, feet + 2 - t, '서 있는 키', stand[3] - stand[1], len(glob.glob(D + '*.png')))
