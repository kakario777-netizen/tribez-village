# 눈꽃 섬: 1섬 건물 그림에 눈 쌓일 자리만 칠한 밑그림 → 픽셀랩 주문서. python3 tools/snow_job.py 이름 ...
import sys,json,base64,io,os
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
S='godot/assets/sprites2d/';H=16
def load(n):
    a=Image.open(S+f'buildings/{n}.png').convert('RGBA');w=(a.width+5)//2*2;h=(a.height+H+5)//2*2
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
    # 위에서 내려온 눈: 두껍게 덮고 아래로 둥글둥글 흘러내림
    top=ys.min();x=np.arange(w);k=2*np.pi/w
    wave=np.abs(np.sin(x*np.pi/17+rng.uniform(0,3)))*.6+np.abs(np.sin(x*np.pi/29+1))*.4   # 둥근 고드름 모양 자락
    m=np.zeros((h,w),bool);Y0=np.full(w,h)
    for c0 in range(w):
        col=np.where(body[:,c0])[0]
        if len(col): Y0[c0]=col.min()
    Y=nd.median_filter(Y0,7)
    for c0 in range(w):
        if Y0[c0]<top+bh*.62:
            t=(1-(Y0[c0]-top)/(bh*.62))
            m[Y0[c0]:int(Y[c0]+bh*(.13+.12*t)+wave[c0]*bh*.13)+2,c0]=True
    m&=body;m=nd.binary_opening(m,iterations=2)
    d=nd.distance_transform_edt(m);yy,xx=np.mgrid[:h,:w]
    gy,gx=np.gradient(nd.gaussian_filter(np.minimum(d,9),2.2));shade=(gx*.7+gy*.9)      # 왼쪽 위에서 빛
    v=np.clip(.80+shade*.42,0,1)
    lo,hi=np.array([150,186,228.]),np.array([255,255,255.])
    A[m,:3]=(lo+(hi-lo)*v[...,None])[m]
    rim=m&~nd.binary_erosion(m,iterations=1)&np.roll(~m&body,-1,0);A[rim,:3]=[92,120,170]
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
        for st in (170,240,320):
            T.append({'name':f'w2_{n}_{st}','path':'/map-objects','body':{'description':'cute cartoon pixel art, '+D.get(k,k)+' in snowy winter, very thick puffy rounded soft white snow blanket piled on the roof with rounded drips and pale blue shading, small snow caps on barrels crates jars and bushes, tiny icicles, snowy ground tile, warm glowing light, true isometric 2:1 view, detailed pixel shading, light from the top-left, thin dark brown outline, pale blue snow shadows, transparent background, no cast shadow, no text','image_size':{'width':g.width,'height':g.height},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()},'init_image_strength':st}})
    json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
