# 9장 그림 넣기: 대리석 채굴장 1~4, 하얀 돌더미, 스톤헨지 2단계, 극장 2~4, 선착장 3, 아이콘·물건
import glob
from PIL import Image
S='godot/assets/sprites2d/'
def src(n): return Image.open(glob.glob(f'pixellab/out/{n}/*.png')[0]).convert('RGBA')
def crop(a): return a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox())
def bld(n,dst):
    a=src(n);b=a.getbbox();x=(a.width-378)//2;assert a.width>=378;a.crop((x,b[1],x+378,b[3])).save(S+dst+'.png')
for l in(1,2,3): bld(f'x1_marble_pit_{l}_250',f'buildings/marble_pit_{l}')
bld('x2_marble_pit_4_250','buildings/marble_pit_4');bld('x1_marble_pit_1_250','buildings/marble_pit')
for l in(2,3,4): bld(f'x1_theater_{l}_230',f'buildings/theater_{l}')
bld('x1_zeppelin_harbor_3_230','buildings/zeppelin_harbor_3');bld('x1_stonehenge2_250','obstacles/stonehenge2')
crop(src('x1_marble_rock_250')).save(S+'obstacles/marble_rock.png');crop(src('x1_marble_rock_190')).transpose(0).save(S+'obstacles/marble_rock_2.png')
m=crop(src('x1_i_marble_22'));m.save(S+'ui/icon_marble.png');m.save('godot/assets/sprites/ui/icon_marble.png')
crop(src('x1_i_pickaxe_22')).save(S+'items/find_pickaxe.png');crop(src('x2_i_idol_plan_7')).save(S+'items/find_little_idol.png')
