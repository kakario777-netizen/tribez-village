# 눈꽃 섬 그림: 픽셀랩 결과에서 고른 것 → 1섬 그림과 같은 크기·자리로 잘라 sprites2d/snow 에. 바닥은 이어 붙일 때 가장자리 줄만 안 보이게
# 몸통·바닥 나누기는 1섬 그림의 가림판(sprites2d/floor)을 그대로 씀 (자리가 같으므로)
import glob,os,sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,'tools');from snow_job import load
PICK={'hut_1':330}   # 나머지는 380 (330: 채석장 수레가 뭉개짐, 380: 오두막 가죽에 글씨 같은 무늬)
GROUND={}; DRIFT={}
if os.path.exists('tools/snow_pick.py'): exec(open('tools/snow_pick.py').read())
A='godot/assets/sprites2d/';D=A+'snow/'
for q in ('','body/','floor/'): os.makedirs(D+q,exist_ok=True)
def one(p): return Image.open(sorted(glob.glob(f'pixellab/out/{p}/*.png'))[0]).convert('RGBA')
def clean(a):      # 떨어져 나온 점 지움
    q=np.array(a);L,k=nd.label(q[...,3]>0,np.ones((3,3)));z=nd.sum(q[...,3]>0,L,range(k+1));q[np.isin(L,np.where(z<60)[0])&(L>0)]=0;return Image.fromarray(q)
for p in sorted(glob.glob('pixellab/out/w4_*_380')+glob.glob('pixellab/out/w5_*_380')+glob.glob('pixellab/out/w8_*_380')+glob.glob('pixellab/out/wb_*_300')+glob.glob('pixellab/out/wd_*_380')+glob.glob('pixellab/out/x3_*_380')):
    ver,n=os.path.basename(p)[:3],os.path.basename(p)[3:-4]
    if ver=='w4_' and n=='cauldron': continue
    key=n.replace('-','/');b=n.split('-')[-1];st=300 if ver=='wb_' else PICK.get(b,380)
    if st==0: continue
    _,off,sz=load(key);a=one(f'{ver}{n}_{st}');a=a.crop((off[0],off[1],off[0]+sz[0],off[1]+sz[1]));a=clean(a);a.save(D+b+'.png')
    fp=A+f'floor/{b}.png'
    if os.path.exists(fp):
        fl=np.asarray(Image.open(fp).convert('RGBA'))[...,3]>0;bd=np.asarray(Image.open(A+f'body/{b}.png').convert('RGBA'))[...,3]>0
        x=np.asarray(a);body=x.copy();body[fl&~bd]=0;f=x.copy();f[~fl|bd]=0
        yy,xx=np.mgrid[:a.height,:a.width];hw=a.width/2;ins=(abs(xx-hw+.5)/hw+abs(yy-(a.height-hw/2-1))/(hw/2))<=.93
        px=x[fl&~bd&(x[...,3]>200)][:,:3];col=np.median(px,0) if len(px) else [225,232,244]
        f[ins&(f[...,3]<200)]=(*[int(v) for v in col],255)      # 몸통 밑은 눈바닥 색으로 채움
        Image.fromarray(body).save(D+f'body/{b}.png');Image.fromarray(f).save(D+f'floor/{b}.png')
for dst,src in DRIFT.items():
    a=one(src);a.crop(a.getchannel('A').point(lambda v:255*(v>40)).getbbox()).save(D+dst+'.png')
def seam(a):
    a=a.astype(float);n=a.shape[0];low=np.stack([nd.gaussian_filter(a[...,i],40,mode='reflect') for i in range(3)],-1);a=a-low+a.mean((0,1))
    b=np.roll(a,(n//2,n//2),(0,1));y,x=np.mgrid[:n,:n];e=np.minimum(np.minimum(x,n-1-x),np.minimum(y,n-1-y))
    z=nd.gaussian_filter(np.random.default_rng(1).normal(size=(n,n)),3,mode='wrap');m=e<9+z/z.std()*3;a[m]=b[m];return Image.fromarray(np.clip(a,0,255).astype('uint8'))
for dst,src in GROUND.items(): seam(np.asarray(one(src).convert('RGB'))).save(D+dst+'.png')
