# 8장 그림 넣기: 얼음에 갇힌 배, 찾는 물건, 털북숭이(걷기·가만히)
import glob,os,sys
from PIL import Image
S='godot/assets/sprites2d/'
def src(n): return Image.open(glob.glob(f'pixellab/out/v1_{n}/*.png')[0]).convert('RGBA')
def crop(a): return a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox())
a=src('ice_ship_270');a.crop((3,a.getbbox()[1],a.width-3,a.height-3)).save(S+'obstacles/ice_ship.png')   # 아래 끝은 바닥 앞 꼭짓점 자리라 그대로 둠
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
