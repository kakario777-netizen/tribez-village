# 눈꽃 섬: 1섬 건물 그림에 눈 쌓일 자리만 칠한 밑그림 → 픽셀랩 주문서. python3 tools/snow_job.py 이름 ...
import sys,json,base64,io,os
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
S='godot/assets/sprites2d/';H=16
def load(n):
    a=Image.open(S+f'buildings/{n}.png').convert('RGBA');w=(a.width+15)//8*8;h=(a.height+H+15)//8*8
    c=Image.new('RGBA',(w,h));c.alpha_composite(a,((w-a.width)//2,h-a.height));return c,((w-a.width)//2,h-a.height),a.size
def guide(n):
    c,off,sz=load(n);A=np.array(c).astype(float);al=A[...,3]>60;h,w=al.shape;rng=np.random.default_rng(3)
    # 바닥(모래)과 몸통 구분
    fp=S+f'floor/{n}.png';fl=np.zeros((h,w),bool)
    if os.path.exists(fp):
        f=Image.open(fp).convert('RGBA');t=Image.new('RGBA',(w,h));t.alpha_composite(f.resize(sz,0) if f.size!=sz else f,off);fl=np.array(t)[...,3]>60
    bp=S+f'body/{n}.png';body=al&~fl
    if os.path.exists(bp):
        f=Image.open(bp).convert('RGBA')
        if f.size==sz: t=Image.new('RGBA',(w,h));t.alpha_composite(f,off);body=np.array(t)[...,3]>60
    ys=np.where(body.any(1))[0];bh=ys.max()-ys.min()
    # 위에서 내려온 눈: 물체 윗변마다 두껍게
    dep=np.convolve(rng.normal(0,1,w+40),np.ones(9)/9,'same')[20:20+w]*9+bh*.15
    m=np.zeros((h,w),bool)
    for x in range(w):
        col=np.where(body[:,x])[0]
        if len(col):
            y0=col.min()
            if y0<ys.min()+bh*.62: m[y0:y0+max(5,int(dep[x])),x]=True
    m&=body;edge=m&~nd.binary_erosion(m,iterations=2)
    low=m&~np.roll(m,-4,0)
    A[m,:3]=[246,250,255];A[low,:3]=[176,206,236]
    lum=A[...,:3].mean(-1);g=fl&~body
    r,gg,b=A[...,0],A[...,1],A[...,2];sand=g&(r>b+18)
    A[sand,:3]=np.stack([226+.1*lum[sand],236+.08*lum[sand],248+0*lum[sand]],-1).clip(0,255)
    return Image.fromarray(A.clip(0,255).astype('uint8')),m|sand,c,off,sz
D={'main':'tribal chief main hall, big longhouse with golden thatched gable roofs and feathers','hut':'small round tribal hut with conical straw roof','ancient_bar':'round tribal bar counter with conical thatched roof','trading_post':'tribal trading post stall'}
if __name__=='__main__':
    T=[]
    for n in sys.argv[1:]:
        g,_,_,_,_=guide(n);b=io.BytesIO();g.save(b,'PNG');k=n.rsplit('_',1)[0]
        g.save(f'/tmp/sn_{n}.png')
        for st in (300,450):
            T.append({'name':f'w1_{n}_{st}','path':'/map-objects','body':{'description':'cute cartoon pixel art, '+D.get(k,k)+' in snowy winter, thick soft fluffy white snow piled on the roof and on every top edge, small icicles hanging from the eaves, snow covered ground tile, warm glowing light, true isometric 2:1 view, detailed pixel shading, light from the top-left, thin dark brown outline, pale blue snow shadows, transparent background, no cast shadow, no text','image_size':{'width':g.width,'height':g.height},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()},'init_image_strength':st}})
    json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
