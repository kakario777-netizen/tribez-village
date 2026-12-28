# 6장 그림 넣기: 가락의 집(불탄/고친), 찾는 물건 3종. 눈 덮인 판은 import_snow.py
import glob
from PIL import Image
S='godot/assets/sprites2d/'
def src(n): return Image.open(glob.glob(f'pixellab/out/{n}/*.png')[0]).convert('RGBA')
for n in('music_house','music_ruin'):
    a=src(f't1_{n}_220');b=a.getbbox();a.crop((3,b[1],a.width-3,b[3])).save(S+f'obstacles/{n}.png')
for n,v in(('mitten',1),('music_sheet',1),('bone_flute',22)):
    a=src(f't1_i_{n}_{v}');a.crop(a.getbbox()).save(S+f'items/find_{n}.png')
