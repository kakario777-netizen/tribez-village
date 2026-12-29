# 14·15장 그림 넣기: 별배, 안개 구멍, 상인 천막·집, 모래 채취장 1~4, 대리석 다듬는 집 1~4, 자원 아이콘, 찾는 물건 (얼굴은 import_faces.py)
import glob,json
from PIL import Image
S='godot/assets/sprites2d/';C=(384,570);G=768
def src(n): return Image.open(sorted(glob.glob(f'pixellab/out/{n}/*.png'))[-1]).convert('RGBA')
def box(a): return a.getchannel('A').point(lambda v:255*(v>30)).getbbox()
def tile(a): b=box(a);return a.crop((4,b[1],a.width-4,a.height*C[1]//G+(a.width-8)//4))      # 3x3칸 바닥 마름모 폭 그대로
def crop(a): return a.crop(box(a))
p=json.load(open('tools/big_place.json'))['star_ship'];a=src('y3_star_ship');W,H=512,600;o=Image.new('RGBA',(W,H))      # 5x5칸 판에 얹음
o.alpha_composite(a,(round(W/2+(p['b'][0]-C[0])*p['s']-p['ox']),round(H-W/4+(p['b'][1]-C[1])*p['s']-p['oy'])));t=o.getbbox()[1];o.crop((0,t,W,H)).save(S+'obstacles/star_ship.png')
crop(src('y1_mist_vent')).save(S+'obstacles/mist_vent.png')
for n in('merchant_tent','merchant_house','merchant_ruin'): tile(src('y1_'+n)).save(S+f'obstacles/{n}.png')
for l in(1,2,3,4):
    tile(src(f'y1_sand_pit_{l}')).save(S+f'buildings/sand_pit_{l}.png');tile(src(f'y{3 if l==4 else 1}_marble_shop_{l}')).save(S+f'buildings/marble_shop_{l}.png')
for n in('sand_pit','marble_shop'): tile(src(f'y1_{n}_1')).save(S+f'buildings/{n}.png')
for n,v in(('sand','y1_i_sand'),('cut_marble','y3_i_fine_marble')): i=crop(src(v));i.save(S+f'ui/icon_{n}.png');i.save(f'godot/assets/sprites/ui/icon_{n}.png')
for n,v in(('star_button','y1'),('star_cell','y1'),('bead','y1'),('rag_doll','y1'),('half_plan','y4')): crop(src(f'{v}_i_{n}')).save(S+f'items/find_{n}.png')
