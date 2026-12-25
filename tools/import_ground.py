#!/usr/bin/env python3
"""픽셀랩 바닥 그림(n_*_a) → godot/assets/sprites2d/terrain. 그림은 그대로, 이어 붙일 때 가장자리 줄만 안 보이게 처리"""
import os, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
for src, dst in (('grass', 'grass'), ('lush', 'flower'), ('forest', 'forest'), ('path', 'path')):
    a = np.asarray(Image.open(glob.glob(f'{R}/pixellab/out/n_{src}_a/*.png')[0]).convert('RGB')).astype(float); n = a.shape[0]
    low = np.stack([nd.gaussian_filter(a[..., i], 40, mode='reflect') for i in range(3)], -1); a = a - low + a.mean((0, 1))   # 구석마다 다른 밝기만 고르게
    b = np.roll(a, (n // 2, n // 2), (0, 1)); y, x = np.mgrid[:n, :n]; e = np.minimum(np.minimum(x, n - 1 - x), np.minimum(y, n - 1 - y))
    z = nd.gaussian_filter(np.random.default_rng(1).normal(size=(n, n)), 3, mode='wrap'); m = e < 9 + z / z.std() * 3     # 가장자리를 삐뚤빼뚤하게 가운데 부분으로 대체
    a[m] = b[m]; Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(f'{R}/godot/assets/sprites2d/terrain/{dst}.png')
