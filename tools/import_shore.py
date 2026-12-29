# 안개 해안 땅·나무·바위 넣기 → godot/assets/sprites2d/shore (같은 이름의 1섬 그림 대신 쓰임). 다음: tools/pack_ground.py
import glob,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
D='godot/assets/sprites2d/shore/';os.makedirs(D,exist_ok=True)
def src(n): return Image.open(sorted(glob.glob(f'pixellab/out/sh[0-9]_{n}/*.png'))[-1])
for n in('sand','grass','flower','forest','rock','path'):      # 이어 붙일 때 가장자리 줄 안 보이게 (import_ground.py 와 같은 방법)
    a=np.asarray(src(f'g_{n}_'+('600' if n=='rock' else '450')).convert('RGB')).astype(float);k=a.shape[0]
    low=np.stack([nd.gaussian_filter(a[...,i],40,mode='reflect') for i in range(3)],-1);a=a-low+a.mean((0,1));b=np.roll(a,(k//2,k//2),(0,1));y,x=np.mgrid[:k,:k];e=np.minimum(np.minimum(x,k-1-x),np.minimum(y,k-1-y))
    z=nd.gaussian_filter(np.random.default_rng(1).normal(size=(k,k)),3,mode='wrap');m=e<9+z/z.std()*3;a[m]=b[m];Image.fromarray(np.clip(a,0,255).astype('uint8')).save(D+n+'.png')
Image.open('godot/assets/sprites2d/terrain/water.png').convert('RGB').crop((0,0,400,400)).save(D+'water.png')
def crop(a): a=a.convert('RGBA');return a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox())
for n in [f'tree_{i}' for i in range(1,8)]+['big_tree','apple_tree','bush','stump','stone','big_stone','huge_stone']+[f'boulder_{i}' for i in range(1,7)]+[f'crag_{i}' for i in range(1,5)]:
    a=src(n)
    if n=='tree_5':      # 발밑 풀밭 동그라미만 지움
        q=np.array(a.convert('RGBA'));h=q.shape[0];R,Gc=q[...,0].astype(int),q[...,1].astype(int);y=np.mgrid[:h,:q.shape[1]][0];q[(y>h*.72)&(Gc>R+6)]=0;a=Image.fromarray(q)
    crop(a).save(D+n+'.png')
