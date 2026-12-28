# 건물 그림을 바닥(마름모 땅)과 몸통으로 나눔. 바닥은 모든 물체 아래에 깔려 옆 나무를 가리지 않음
# 가림판: cd <폴더>; FLOORMASK=1 python3 tools/iso_guide/build.py <이름>  (고정 구조물은 fixed.py)
# 쓰기: python3 tools/split_floor.py <가림판 폴더>
import sys,os,glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
MD=sys.argv[1];D='godot/assets/sprites2d/'
ALIAS={'cave':'cave2','lumber_mill_1':'lumber_mill','trading_post_1':'trading_post','patch':'patch_empty'}
rep=[]
for p in sorted(glob.glob(D+'buildings/*.png'))*1+[D+f'obstacles/{n}.png' for n in('cave','jamboa_house','jamboa_ruin','airplane','murlod_hut','hermit_hut','stonehenge_ruin','stonehenge')]:
    n=os.path.basename(p)[:-4];m=next((f'{MD}/{q}.png' for q in(ALIAS.get(n,n),n+'_1',n+'_2') if os.path.exists(f'{MD}/{q}.png')),None)
    if m is None: rep.append(('없음',n));continue
    a=np.array(Image.open(p).convert('RGBA'));H,W=a.shape[:2];mi=Image.open(m).convert('RGBA')
    if n=='construction': continue
    k=400/512 if mi.width==512 else 320/384 if n in('warehouse_4','warehouse_5','warehouse_6','warehouse_7') else 1.   # 최대 400px 라 줄여 뽑은 그림
    if k!=1: mi=mi.resize((round(mi.width*k),round(mi.height*k)),Image.BOX)
    ma=np.array(mi);al=ma[...,3]>100;fl=(ma[...,0]>110)&al
    pad=200;MA=np.pad(al,pad);MF=np.pad(fl,pad);sa=a[...,3]>100;best=None
    x0=pad+(al.shape[1]-W)//2;y0=pad+al.shape[0]-H
    for dy in range(-14,15):
        for dx in range(-6,7):
            y,x=y0+dy,x0+dx
            if y<0 or x<0 or y+H>MA.shape[0] or x+W>MA.shape[1]: continue
            v=(MA[y:y+H,x:x+W]&sa).sum()/(MA[y:y+H,x:x+W]|sa).sum()
            if best is None or v>best[0]: best=(v,y,x)
    if best is None: rep.append(("없음",n));continue
    v,y,x=best;f=MF[y:y+H,x:x+W];yy,xx=np.mgrid[:H,:W]
    # 마름모 안쪽만 바닥. 몸통에 붙은 1~2px 는 몸통으로
    hw=W/2;dia=(abs(xx-W/2+.5)/hw+abs(yy-(H-hw/2-1))/(hw/2))<=1.05
    body0=nd.binary_dilation(~f&MA[y:y+H,x:x+W],iterations=2);fm=dia&~body0
    # 몸통 밖으로 나온 가장자리(반투명 포함)와 자잘한 섬은 바닥으로
    b=~fm&(a[...,3]>0);L,c=nd.label(b,np.ones((3,3)));sz=nd.sum(b,L,range(1,c+1)) if c else []
    for i,q in enumerate(sz):
        if q<14: fm|=L==i+1
    body=a.copy();body[fm]=0
    flo=a.copy();flo[~fm]=0;ins=(abs(xx-W/2+.5)/hw+abs(yy-(H-hw/2-1))/(hw/2))<=.93;hole=ins&(flo[...,3]<200)
    px=a[fm&(a[...,3]>200)][:,:3].astype(int);sand=px[(px[:,0]>px[:,2]+40)&(px[:,0]>205)&(px[:,0]>px[:,1]+15)];col=np.median(sand if len(sand)>50 else np.array([[222,184,118]]),0)
    flo[hole]=(*col.astype(int),255)
    Image.fromarray(body).save(f'{D}body/{n}.png');Image.fromarray(flo).save(f'{D}floor/{n}.png');rep.append((round(float(v),3),n,(y-y0,x-x0)))
print(*sorted(rep,key=str),sep='\n')
