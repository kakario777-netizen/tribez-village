# 8장 그림 넣기: 얼음에 갇힌 배, 찾는 물건, 털북숭이(걷기·가만히)
import glob,os,sys
from PIL import Image
S='godot/assets/sprites2d/'
def src(n): return Image.open(glob.glob(f'pixellab/out/v1_{n}/*.png')[0]).convert('RGBA')
def crop(a): return a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox())
import json   # 배는 5x5칸 자리에 맞춘 넓은 판에 얹음 (그림은 늘리지 않음). 밑그림 768px 의 바닥 가운데 = (384,570)
P=json.load(open('tools/ice_ship_place.json'));a=Image.open(glob.glob('pixellab/out/v2_ice_ship_290/*.png')[0]).convert('RGBA');W,H=512,560
o=Image.new('RGBA',(W,H));o.alpha_composite(a,(round(W/2+(P['b'][0]-384)*P['s']-P['ox']),round(H-W/4+(P['b'][1]-570)*P['s']-P['oy'])));t=o.getbbox()[1];o.crop((0,t,W,H)).save(S+'obstacles/ice_ship.png')
for n,v in dict(receiver=22,newspaper=22,cabin_key=22,warm_stone=22,logbook=22,note=22).items(): crop(src(f'i_{n}_{v}')).save(S+f'items/find_{n}.png')
if glob.glob('pixellab/out/a_yeti_*'):
    sys.path.insert(0,'tools');import import_pixellab_npc as N
    an={}
    for f in sorted(glob.glob('pixellab/out/a_yeti_*')): an.update(N.load_anims(os.path.basename(f)))
    print([ (k,len(v)) for k,v in an.items()])
    fm=N.Framer(N.find(an,'standing','south-east')[0],.9);fm.feet+=4;fm.h+=4;idle=N.find(an,'standing','south-east')
    for n in range(9): N.save(fm.cut(idle[n%len(idle)]),f'obstacles/yeti_{n}')
    N.save(fm.cut(idle[0]),'obstacles/yeti')
    for d,s in(('south-east',''),('north-east','_b')):
        w=N.find(an,'walking',d);w=w[-8:]
        for n in range(8): N.save(fm.cut(w[n%len(w)]),f'obstacles/yeti_walk{n}{s}')
