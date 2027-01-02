# 18장 그림 넣기: 돌고래 누이 1~3, 두리의 집(무너진·고친). 얼굴은 import_faces.py, 아이콘은 cut_icons 방식
import glob,json,numpy as np
from PIL import Image
S='godot/assets/sprites2d/obstacles/';C=(384,570)
src=lambda n: Image.open(glob.glob(f'pixellab/out/b2_{n}/*.png')[0]).convert('RGBA')
def closed(a):      # 이끼 낀 석상: 떠 있던 눈을 감은 눈으로
    from PIL import ImageDraw
    q=np.array(a);r=q[234:252,134:157];l=r[...,:3].astype(int);m=(l.max(-1)<75)|(l.min(-1)>215);from scipy import ndimage as nd;m=nd.binary_dilation(m,iterations=1)
    j=nd.distance_transform_edt(m,return_distances=False,return_indices=True);r[m]=r[j[0][m],j[1][m]];a=Image.fromarray(q);d=ImageDraw.Draw(a)
    for x,y in((138,241),(139,243),(141,244),(143,245),(145,245),(147,244),(149,243),(151,241),(152,240)): d.rectangle((x,y,x+1,y+1),fill=(38,42,60,255))
    return a
P=json.load(open('tools/big_place.json'));W,H=512,600
for i in(1,2,3):
    p=P[f'sister_{i}'];o=Image.new('RGBA',(W,H));g=src(f'sister_{i}_100');g=closed(g) if i==1 else g;o.alpha_composite(g,(round(W/2+(p['b'][0]-C[0])*p['s']-p['ox']),round(H-W/4+(p['b'][1]-C[1])*p['s']-p['oy'])));t=o.getbbox()[1];o.crop((0,t,W,H)).save(S+f'sister_{i}.png')
for n in('duri_house','duri_ruin'):
    a=src(n+'_145');b=a.getchannel('A').point(lambda v:255*(v>30)).getbbox();a.crop((4,b[1],a.width-4,min(a.height,a.height*570//768+(a.width-8)//4))).save(S+n+'.png')
