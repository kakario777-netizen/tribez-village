# 10·11장 그림 넣기: 잠든 우상 3단계, 선장의 천막, 길을 막은 바위, 고친 잎새호, 찾는 물건 (얼굴은 import_faces.py)
import glob,json,numpy as np
from PIL import Image
S='godot/assets/sprites2d/';P=json.load(open('tools/big_place.json'));G=768;C=(384,570)      # 밑그림에서 바닥 마름모 가운데
def src(n): return Image.open(glob.glob(f'pixellab/out/{n}/*.png')[0]).convert('RGBA')
def crop(a): return a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox())
for n in('idol_broken','idol_mended','idol_awake','leaf_ship'):      # 5x5칸 판(폭 512)에 얹음. 그림은 늘리지 않음
    p=P[n];a=src('y2_'+n);W,H=512,600;o=Image.new('RGBA',(W,H));o.alpha_composite(a,(round(W/2+(p['b'][0]-C[0])*p['s']-p['ox']),round(H-W/4+(p['b'][1]-C[1])*p['s']-p['oy'])));t=o.getbbox()[1];o.crop((0,t,W,H)).save(S+f'obstacles/{n}.png');print(n,o.getbbox())
a=src('y1_captain_tent');b=a.getbbox();a.crop((4,b[1],a.width-4,a.height*C[1]//G+ (a.width-8)//4)).save(S+'obstacles/captain_tent.png')
crop(src('y1_rockslide')).save(S+'obstacles/rockslide_1.png');crop(src('y1_rockslide_b')).save(S+'obstacles/rockslide_2.png')
for n in('idol_eye','blue_shard'): crop(src('y1_i_'+n)).save(S+f'items/find_{n}.png')
