# GPT로 뽑은 UI 부품 판(out_ui.png)을 잘라 게임 UI로. 모두 2배 크기로 저장하고 게임에서 절반 크기로 씀(폰에서 또렷하게) → sprites.gd 의 HD 목록
import numpy as np
from PIL import Image
from scipy import ndimage as nd
O='godot/assets/sprites2d/ui2/'
im=Image.open('pixellab/iconref/out_ui.png').convert('RGBA');a=np.array(im);lb,n=nd.label(a[...,3]>60)
P=[]
for i,s in enumerate(nd.find_objects(lb),1):
    h=s[0].stop-s[0].start;w=s[1].stop-s[1].start
    if w*h<8000: continue
    c=a[s].copy();c[lb[s]!=i]=0
    # 가장자리 반투명도 살림
    m=nd.binary_dilation(lb[s]==i,iterations=3);c=a[s].copy();c[~m]=0
    P.append((s[0].start,s[1].start,Image.fromarray(c)))
P.sort(key=lambda p:(round(p[0]/150),p[1]));names=['green','orange','teal','gray','groove','knob','badge','tog_on','tog_off','plate','plate_dark','window','wood','cream']
R=[]
rows={}
for y,x,c in P: rows.setdefault(round((y+c.height/2)/120),[]).append((x,c))
for k in sorted(rows): R+=[c for x,c in sorted(rows[k],key=lambda t:t[0])]
print(len(R),[c.size for c in R]);assert len(R)==14
D=dict(zip(names,R))
def sc(c,h): return c.resize((round(c.width*h/c.height),h),Image.LANCZOS)
def nine(src,m,W,H):      # 모서리는 그대로, 가운데만 늘림
    l,t,r,b=m;w,h=src.size;o=Image.new('RGBA',(W,H))
    X=[(0,l,0,l),(l,w-r,l,W-r),(w-r,w,W-r,W)];Y=[(0,t,0,t),(t,h-b,t,H-b),(h-b,h,H-b,H)]
    for a0,a1,d0,d1 in X:
        for b0,b1,e0,e1 in Y: o.paste(src.crop((a0,b0,a1,b1)).resize((d1-d0,e1-e0),Image.LANCZOS),(d0,e0))
    return o
for k in('green','orange','teal','gray'): sc(D[k],108).save(f'{O}btn_{k}.png')
sc(D['groove'],52).save(O+'groove.png');sc(D['knob'],84).save(O+'knob.png');sc(D['badge'],68).save(O+'badge.png')
w=max(D['tog_on'].width,D['tog_off'].width)
for k in('tog_on','tog_off'): D[k].resize((200,round(D[k].height*200/D[k].width)),Image.LANCZOS).save(f'{O}{k}.png')
pl=sc(D['plate'],76);pd=sc(D['plate_dark'],76);pl.save(O+'plate.png');pd.save(O+'plate_dark.png')
win=sc(D['window'],420);wood=sc(D['wood'],380);cream=sc(D['cream'],380)
win.save(O+'win_info.png');cream.save(O+'card_cream.png');wood.save(O+'card_wood.png')
# 예전 칸 배치(가로줄·가격 자리)는 그대로 두고 나무·종이 바탕과 테두리만 새 것으로
def relay(name,base,m,out=None):
    old=Image.open(f'pixellab/iconref/old_{name}.png').convert('RGBA');W,H=old.width*2,old.height*2
    b=np.array(nine(base,m,W,H)).astype(float);g=np.array(old.resize((W,H),Image.LANCZOS)).astype(float)[...,:3].mean(-1)
    k=np.clip(g/np.median(g),0.62,1.25);k[:18]=1;k[-18:]=1;k[:,:18]=1;k[:,-18:]=1
    b[...,:3]=np.clip(b[...,:3]*k[...,None],0,255);Image.fromarray(b.astype('uint8')).save(f'{O}{out or name}.png')
relay('card_deal',wood,(48,48,48,48));relay('card_info',wood,(48,48,48,48))
relay('store_card',cream,(48,48,48,48))
for n in('tab_on','tab_off'): pass
# 낮은 칸(탭·설정 줄)용: 가운데를 잘라 낸 작은 판. 큰 판을 눌러 쓰면 테두리에 얼룩이 생김
for n in('cream','wood'):
    a=Image.open(f'{O}card_{n}.png');c=44;W,H=160,120;o=Image.new('RGBA',(W,H))
    for sx,dx,w in((0,0,W//2),(a.width-W//2,W//2,W//2)):
        for sy,dy,h in((0,0,H//2),(a.height-H//2,H//2,H//2)): o.paste(a.crop((sx,sy,sx+w,sy+h)),(dx,dy))
    o.save(f'{O}card_{n}_s.png')
