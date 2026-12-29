# 16·17장 그림 넣기: 돌지기 1~4, 큰 저택 1~4, 호텔 1~4, 우체국, 본관 6~8, 찾는 물건, 길 (얼굴은 import_faces.py)
import glob,json,os
import numpy as np
from PIL import Image
S='godot/assets/sprites2d/';C=(384,570);G=768
def src(n):      # 새로 다시 뽑은 것(y6_)이 있으면 그것
    for v in('y7_','y6_','y5_'):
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
for n in('road','wide_road'):      # 길 한 칸: 마름모 모양으로 반듯하게 잘라 이어 붙였을 때 틈이 없게
    for v in(1,2):
        a=src(f'{n}_{v}');q=np.array(a);Y,X=np.mgrid[:a.height,:a.width];cy=a.height*C[1]/G-.5;m=np.abs(X-(a.width-1)/2)/(a.width/2)+np.abs(Y-cy)/(a.width/4)<=1.0;print(n,v,'빈 곳',int((m&(q[...,3]<200)).sum()))
        solid=q[...,3]>=200;from scipy import ndimage as nd;j=nd.distance_transform_edt(~(solid&m),return_distances=False,return_indices=True);q=q[j[0],j[1]];q[...,3]=255*m;o=Image.fromarray(q.astype('uint8'));o.crop(o.getbbox()).save(S+f'buildings/{n}_{v}.png')
