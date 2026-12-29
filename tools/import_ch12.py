# 12·13장 그림 넣기: 시골집, 묻힌 마을, 찾는 물건, 호랑이 (상인 얼굴은 import_faces.py)
import glob,os,sys
from PIL import Image
S='godot/assets/sprites2d/';C=570;G=768
def src(*N):
    for n in N:
        f=glob.glob(f'pixellab/out/{n}/*.png')
        if f: return Image.open(sorted(f)[-1]).convert('RGBA')
def box(a): return a.getchannel('A').point(lambda v:255*(v>30)).getbbox()
def tile(a):      # 3x3칸 바닥 마름모 폭 그대로 (선장의 천막과 같은 자리)
    b=box(a);return a.crop((4,b[1],a.width-4,a.height*C//G+(a.width-8)//4))
for i in range(1,5):
    tile(src(f'z2_cottage_{i}')).save(S+f'buildings/cottage_{i}.png');tile(src(f'z2_sand_house_{i}')).save(S+f'obstacles/sand_house_{i}.png');tile(src(f'z2_sand_ruin_{i}')).save(S+f'obstacles/sand_ruin_{i}.png')
tile(src('z2_cottage_1')).save(S+'buildings/cottage.png')
for n in('paw_print','old_bell','shovel','slate'): a=src(f'z2_i_{n}',f'z1_i_{n}');a.crop(box(a)).save(S+f'items/find_{n}.png')
sys.path.insert(0,'tools');import import_pixellab_npc as N
an={}
for f in sorted(glob.glob('pixellab/out/a_tiger_*')): an.update(N.load_anims(os.path.basename(f)))
print([(k,len(v)) for k,v in an.items()]);idle=N.find(an,'standing','south-east');fm=N.Framer(idle[0],.9);fm.feet+=4;fm.h+=4
for n in range(9): N.save(fm.cut(idle[n%len(idle)]),f'obstacles/tiger_{n}')
N.save(fm.cut(idle[0]),'obstacles/tiger')
for d,s in(('south-east',''),('north-east','_b')):
    w=N.find(an,'walking',d)[-8:]
    for n in range(8): N.save(fm.cut(w[n%len(w)]),f'obstacles/tiger_walk{n}{s}')
