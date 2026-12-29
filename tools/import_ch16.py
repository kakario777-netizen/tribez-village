# 16·17장 그림 넣기: 돌지기 1~4, 큰 저택 1~4, 호텔 1~4, 우체국, 본관 6~8, 찾는 물건, 길 (얼굴은 import_faces.py)
import glob,json,os
import numpy as np
from PIL import Image
S='godot/assets/sprites2d/';C=(384,570);G=768
def src(n):      # 새로 다시 뽑은 것(y6_)이 있으면 그것
    PICK={'road3':'y10_','hotel_4':'y8b_','guardian_4':'y8_'}
    for v in([PICK[n]] if n in PICK else['y7_','y6_','y5_']):
        f=sorted(glob.glob(f'pixellab/out/{v}{n}/*.png'))
        if f: return Image.open(f[-1]).convert('RGBA')
    raise SystemExit('그림 없음 '+n)
def box(a): return a.getchannel('A').point(lambda v:255*(v>30)).getbbox()
def tile(a): b=box(a);return a.crop((4,b[1],a.width-4,a.height*C[1]//G+(a.width-8)//4))
def crop(a): return a.crop(box(a))
P=json.load(open('tools/big_place.json'));W,H=512,600
for i in(1,2,3,4):
    p=P[f'guardian_{i}'];o=Image.new('RGBA',(W,H));o.alpha_composite(src(f'guardian_{i}'),(round(W/2+(p['b'][0]-C[0])*p['s']-p['ox']),round(H-W/4+(p['b'][1]-C[1])*p['s']-p['oy'])));t=o.getbbox()[1];o.crop((0,t,W,H)).save(S+f'obstacles/guardian_{i}.png')
for n in('mansion','hotel'):
    for l in(1,2,3,4): tile(src(f'{n}_{l}')).save(S+f'buildings/{n}_{l}.png')
    tile(src(f'{n}_1')).save(S+f'buildings/{n}.png')
tile(src('post_office')).save(S+'buildings/post_office.png')
for l in(6,7,8): tile(src(f'main_{l}')).save(S+f'buildings/main_{l}.png')
for n in('envelope','parcel','pearl','water_orb'): crop(src('i_'+n)).save(S+f'items/find_{n}.png')
for n in('road','wide_road'):      # 길: 3x3칸으로 뽑은 바닥을 아홉 칸으로 잘라, 칸 자리(3으로 나눈 나머지)대로 쓰면 무늬가 이어짐
    a=src(n+'3');k=a.width/G;e=16 if n=='road' else 0;b=((6+2*e)*k,(C[1]-189+e)*k,(762-2*e)*k,(C[1]+189-e)*k);a=a.resize((768,384),0,b);q=np.array(a);bad=q[...,3]<200
    from scipy import ndimage as nd;j=nd.distance_transform_edt(bad,return_distances=False,return_indices=True);q=q[j[0],j[1]];q=np.pad(q,((4,4),(4,4),(0,0)),'edge')
    Y,X=np.mgrid[:132,:260];m=np.abs(X-129.5)/131+np.abs(Y-65.5)/66<=1
    for y in(0,1,2):
        for x in(0,1,2): X0=384+(x-y)*128-128+4-2;Y0=(x+y)*64+4-2;t=q[Y0:Y0+132,X0:X0+260].copy();t[...,3]=255*m;Image.fromarray(t).save(S+f'buildings/{n}_{1+x+3*y}.png')
