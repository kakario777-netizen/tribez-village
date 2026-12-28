# 7장 그림 넣기: 선착장 1·2, 비행선, 머로드 얼음집, 찾는 물건
import glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
S='godot/assets/sprites2d/'
def src(n): return Image.open(glob.glob(f'pixellab/out/u1_{n}/*.png')[0]).convert('RGBA')
def crop(a): return a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox())
for l in(1,2):
    a=src(f'zeppelin_harbor_{l}_300');b=a.getbbox();a=a.crop((3,b[1],a.width-3,b[3]));a.save(S+f'buildings/zeppelin_harbor_{l}.png')
    if l==1:a.save(S+'buildings/zeppelin_harbor.png')
crop(src('airship_300')).save(S+'deco/airship.png')
q=np.array(Image.open(glob.glob('pixellab/out/u2_igloo_180/*.png')[0]).convert('RGBA'));c=q[...,:3].astype(int);dk=(q[...,3]>0)&(c.max(-1)<135)&(c.max(-1)-c.min(-1)<34)&(np.arange(q.shape[1])[None]>q.shape[1]*.6);q[dk]=0
L,k=nd.label(q[...,3]>0,np.ones((3,3)));z=nd.sum(q[...,3]>0,L,range(k+1));q[(L!=int(np.argmax(z)))]=0;crop(Image.fromarray(q)).save(S+'obstacles/igloo.png')   # 떨어진 눈덩이는 뺌
for n,v in(('sled',1),('pot',1)): crop(src(f'i_{n}_{v}')).save(S+f'items/find_{n}.png')
