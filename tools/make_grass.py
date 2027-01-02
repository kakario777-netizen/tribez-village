# 픽셀랩으로 뽑은 풀 그림들을 촘촘히 심어 이음매 없는 풀밭 바닥(800px = 세계 400)을 만들고, 바닥 장식 그림도 다듬어 넣음
import glob,numpy as np,random
from PIL import Image
from scipy import ndimage as nd
O='pixellab/out/'
def get(n,plant=True):
    a=np.array(Image.open(glob.glob(f'{O}{n}/*.png')[0]).convert('RGBA')).astype(int)
    r,g,b,al=[a[...,i] for i in range(4)]
    if plant:      # 흙받침·그림자(풀색이 아닌 점)는 지움. 꽃잎(흰·노랑)은 남김
        ok=(g>=r*0.93)&(g>b*1.12)|((r>200)&(g>170))
        ok&=~((r>g)&(b>r*0.5)&(r<225))
        a[~ok]=0
    a[al<128]=0;a[...,3]=np.where(a[...,3]>0,255,0)
    lb,k=nd.label(a[...,3]>0,np.ones((3,3)))
    for i in range(1,k+1):
        if (lb==i).sum()<5:a[lb==i]=0
    im=Image.fromarray(a.astype('uint8'));return im.crop(im.getbbox())
P={n:get(n) for n in['g2_tuft_1','g2_tuft_2','g2_tuft_3','g2_tuft_5','g2_wide_1','g2_wide_2','g2_wide_3','g2_wide_4','g2_wide_5','g2_clover_1','g2_clover_2','g1_clover_1','g1_tuft_1','g1_tuft_4','g2_weed_4','g2_weed_2']}
def tone(im,base,mix,con=1.0):
    # 바닥색 쪽으로 끌어당겨 은은하게 (mix 1 = 원래 그림, 0 = 바닥색)
    a=np.array(im).astype(float);l=a[...,:3]@[.3,.59,.11];m=l[a[...,3]>0].mean()
    t=np.array(base)*(1+(l-m)[...,None]/m*con);a[...,:3]=np.clip(t*(1-mix)+a[...,:3]*mix,0,255);return Image.fromarray(a.astype('uint8'))
N=800
def field(name,base,kinds,cnt,mix,con,seed,wob=0.06,extra=(),out='terrain'):      # extra: (그림들, 개수, mix) 더 또렷한 것을 드문드문
    rn=random.Random(seed);rs=np.random.RandomState(seed)
    def blob(s):
        f=nd.gaussian_filter(rs.rand(N//4,N//4),s/4,mode='wrap');f=(f-f.mean())/f.std();return np.kron(f,np.ones((4,4)))
    f=np.clip(blob(60)*0.5+blob(20)*0.5,-1.6,1.6);f=np.round(f*3)/3
    c=np.array(base)*(1+f[...,None]*wob*np.array([1.25,1,0.8]))
    im=Image.fromarray(np.clip(c,0,255).astype('uint8')).convert('RGBA')
    pts=[]
    for i in range(cnt):      # 서로 너무 붙지 않게 후보 중 가장 먼 자리
        best=None
        for _ in range(8):
            q=(rn.random()*N,rn.random()*N);d=min([min(abs(q[0]-p[0]),N-abs(q[0]-p[0]))**2+4*min(abs(q[1]-p[1]),N-abs(q[1]-p[1]))**2 for p in pts[-400:]] or [1e9])
            if best is None or d>best[0]:best=(d,q)
        pts.append(best[1])
    pts=[(x,y,rn.choice(kinds),mix) for x,y in pts]
    for ks,c2,m2 in extra: pts+=[(rn.random()*N,rn.random()*N,rn.choice(ks),m2) for _ in range(c2)]
    pts.sort(key=lambda p:p[1])
    for x,y,kn,mix in pts:
        s=P[kn]
        if rn.random()<.5:s=s.transpose(0)
        loc=c[int(y)%N,int(x)%N];s=tone(s,loc,mix*rn.uniform(.7,1.3),con)
        for dx in(-N,0,N):
            for dy in(-N,0,N):
                X,Y=int(x)+dx,int(y)+dy-s.height//2
                if -s.width<X<N and -s.height<Y<N: im.paste(s,(X,Y),s)
    im.convert('RGB').save(f'godot/assets/sprites2d/{out}/{name}.png')
T=['g2_tuft_1','g2_tuft_2','g2_tuft_3','g2_tuft_5','g1_tuft_1'];W=['g2_wide_1','g2_wide_2','g2_wide_3','g2_wide_4','g2_wide_5']
field('grass',(130,172,60),T+W,500,.12,.4,3)
field('flower',(110,162,54),T+W+['g2_clover_2','g1_clover_1']*2,600,.15,.48,5)
field('forest',(92,134,52),T+W+['g1_clover_1','g2_weed_4','g2_clover_2'],640,.16,.5,7)
field('dry',(150,184,66),T+['g2_wide_1','g2_wide_4','g2_wide_5']*2,460,.12,.38,9)
# ---- 눈 섬·안개 해안: 눈결·모래 물결 모양을 바닥색으로 은은하게 깔아 무늬를 만듦
for n in ['sn_drift_1','sn_drift_3','sn_drift_4','sn_lump_1','sn_lump_4','sa_ripple_1','sa_ripple_3','sa_ripple_4','sa_dune_1','sa_stone_1','sa_stone_2','sn_stone_1','sn_stone_2']: P[n]=get('g3_'+n,False)
P['peb1']=get('g2_stones_3',False);P['peb2']=get('g2_stones_4',False)
P.update({k:P[k].resize((P[k].width//2,P[k].height//2),0) for k in()})
SN=['sn_drift_1','sn_drift_3','sn_drift_4','sa_ripple_1','sa_ripple_4'];SA=['sa_ripple_1','sa_ripple_1','sa_ripple_4','sa_ripple_4','sa_dune_1','sn_drift_4']
field('grass',(222,232,242),SN,230,.0,.55,21,.022,out='snow')
field('flower',(240,246,252),SN+['sn_lump_1'],170,.0,.32,23,.012,out='snow')
field('forest',(205,218,233),SN+T,300,.0,.5,25,.03,out='snow')
field('dry',(206,221,238),SN,250,.0,.5,27,.025,out='snow')
field('grass',(236,198,126),SA,260,.0,.42,31,.03,out='shore')
field('flower',(222,180,102),SA,280,.0,.42,33,.035,out='shore')
field('forest',(134,170,66),T+W+['g2_clover_2'],560,.14,.45,35,out='shore')
field('dry',(243,212,148),SA,220,.0,.36,37,.025,out='shore')
# 산호고리 섬: 민트빛 풀밭, 분홍빛 산호 모래
import os;os.makedirs('godot/assets/sprites2d/atoll',exist_ok=True)
field('grass',(126,196,140),T+W,480,.0,.4,61,.05,out='atoll')
field('flower',(112,186,124),T+W+['g2_clover_2','g1_clover_1']*2,580,.03,.46,63,out='atoll')
field('forest',(82,156,116),T+W+['g1_clover_1','g2_weed_4','g2_clover_2'],620,.03,.5,65,out='atoll')
field('dry',(160,210,152),T+['g2_wide_1','g2_wide_4','g2_wide_5']*2,440,.0,.36,67,out='atoll')
field('path',(240,206,178),SA,300,.0,.45,69,.04,extra=((('sa_stone_1','sa_stone_2'),36,.4),),out='atoll')
field('sand',(253,236,220),SA,200,.0,.3,71,.02,out='atoll')
# 흙길: 밟혀 다져진 결 + 드문드문 잔돌
field('path',(200,150,102),SA,300,.0,.5,41,.05,extra=((('peb1','peb2'),46,.45),))
field('path',(193,182,180),SN,260,.0,.45,43,.04,extra=((('sn_stone_1','sn_stone_2'),36,.4),),out='snow')
field('path',(204,150,94),SA,300,.0,.5,45,.05,extra=((('sa_stone_1','sa_stone_2'),40,.45),),out='shore')
# 바닥 장식 (원래 색에 가깝게)
D={'tuft_1':'g2_tuft_1','tuft_2':'g2_tuft_2','tuft_3':'g2_tuft_5','tuft_4':'g1_tuft_1','wide_1':'g2_wide_2','wide_2':'g2_wide_3','wide_3':'g2_wide_5','clover_1':'g2_clover_2','clover_2':'g1_clover_1','weed_1':'g2_weed_4','weed_2':'g2_weed_2','daisy_1':'g2_daisy_3','daisy_2':'g2_daisy_2'}
for n,s in D.items():
    im=P.get(s) or get(s)
    if n[:2]!='da': im=tone(im,(122,164,58),.62,1.0)
    im.save(f'godot/assets/sprites2d/ground/{n}.png')
for n,s in {'stones_1':'g2_stones_3','stones_2':'g2_stones_4'}.items(): get(s,False).save(f'godot/assets/sprites2d/ground/{n}.png')
G3={'sn':['drift_1','drift_3','drift_4','lump_1','lump_3','lump_4','ice_1','ice_3','grass_2','grass_4','grass_1','stone_1','stone_2','twig_1','twig_2'],
'sa':['shell_1','shell_2','shell_4','star_1','star_2','stone_1','stone_2','stone_3','wood_1','dune_1','dune_3','cact_2']}
for k,L in G3.items():
    for n in L: get(f'g3_{k}_{n}',False).save(f'godot/assets/sprites2d/ground/{k}_{n}.png')
for i in (1,2,3,4): get(f'g3_sa_grass_{i}').save(f'godot/assets/sprites2d/ground/sa_grass_{i}.png')
tone(P['sa_ripple_1'],(236,198,126),.25,.8).save('godot/assets/sprites2d/ground/sa_ripple_1.png');tone(P['sa_ripple_4'],(236,198,126),.25,.8).save('godot/assets/sprites2d/ground/sa_ripple_4.png')
