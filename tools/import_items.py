# 소비 아이템 그림 넣기 (오늘의 부탁 보상): 여백만 잘라 냄
import glob
from PIL import Image
for n in('hourglass','food_pack','wood_pack','stone_pack','feast_drum','gift'):
    f=sorted(glob.glob(f'pixellab/out/y[0-9]_i_{n}/*.png'))
    if f: a=Image.open(f[-1]).convert('RGBA');a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox()).save(f'godot/assets/sprites2d/items/{n}.png');print(n,f[-1])
