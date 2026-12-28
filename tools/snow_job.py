# 눈꽃 섬: 1섬 건물 그림에 눈 쌓일 자리만 칠한 밑그림 → 픽셀랩 주문서. python3 tools/snow_job.py 이름 ...
import sys,json,base64,io,os
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
S='godot/assets/sprites2d/';H=4;ROOF=.62
def src(n): return S+(n if '/' in n else 'buildings/'+n)+'.png'
def load(n):
    a=Image.open(src(n)).convert('RGBA');w=(a.width+3)//4*4;h=(a.height+H+3)//4*4
    c=Image.new('RGBA',(w,h));c.alpha_composite(a,((w-a.width)//2,h-a.height));return c,((w-a.width)//2,h-a.height),a.size
def guide(n):
    c,off,sz=load(n);A=np.array(c).astype(float);al=A[...,3]>60;h,w=al.shape;rng=np.random.default_rng(3)
    # 바닥(모래)과 몸통 구분
    fp=S+f'floor/{os.path.basename(n)}.png';fl=np.zeros((h,w),bool)
    if os.path.exists(fp):
        f=Image.open(fp).convert('RGBA');t=Image.new('RGBA',(w,h));t.alpha_composite(f.resize(sz,0) if f.size!=sz else f,off);fl=np.array(t)[...,3]>60
    bp=S+f'body/{os.path.basename(n)}.png';body=al&~fl
    if os.path.exists(bp):
        f=Image.open(bp).convert('RGBA')
        if f.size==sz: t=Image.new('RGBA',(w,h));t.alpha_composite(f,off);body=np.array(t)[...,3]>60
    if not fl.any() and '/' not in n:
        yy=np.arange(h)[:,None]/h;fl=al&(yy>.5)&(A[...,0]>A[...,2]+40)&(A[...,:3].mean(-1)>165);fl=nd.binary_opening(fl,iterations=2);body=al&~fl
    ys=np.where(body.any(1))[0];bh=ys.max()-ys.min()
    # 원작 방식: 지붕 색은 그대로 보이고, 짚·기와 줄마다 윗면에만 눈이 얹힘 + 용마루에 얇은 눈 줄 + 물건마다 작은 눈 모자
    top=ys.min();lum=A[...,:3].mean(-1);sat=A[...,:3].max(-1)-A[...,:3].min(-1)
    Y0=np.full(w,h)
    for c0 in range(w):
        col=np.where(body[:,c0])[0]
        if len(col): Y0[c0]=col.min()
    ycol=np.arange(h)[:,None]-Y0[None,:]                      # 그 줄 윗변에서 얼마나 내려왔나
    ny=(np.arange(h)[:,None]-top)/bh
    n1=nd.gaussian_filter(rng.normal(0,1,(h,w)),(5,9));n1/=n1.std()
    n2=nd.gaussian_filter(rng.normal(0,1,(h,w)),(1.2,2.2));n2/=n2.std()
    hp=lum-nd.gaussian_filter(lum,4);hp/=hp[body].std()      # 줄마다 밝은 윗면
    roof=body&(ny<ROOF)&(ycol>=0)
    dens=1.15-ny/ROOF*1.0                                  # 위로 갈수록 많이
    nat='/' in n;leafy='tree' in n or 'bush' in n
    if nat: roof=body&(ny<(.6 if 'tree' in n else .85));dens=(1.62-ny*1.5) if leafy else (1.6-ny*1.1)
    dust=roof&(hp*.75+n1*.55+n2*.35>.92-dens*.85)&(nd.gaussian_filter(lum,1.5)>112)
    dust&=nd.uniform_filter(dust.astype(float),3)>.42        # 점 하나짜리는 지움
    cap=body&(ycol<2+np.clip(n1*.8+2.2,1,5))&(ny<.8)          # 윗변 얇은 눈
    # 마당 물건 윗면: 바로 위가 바닥이거나 비어 있는 자리
    up=~np.roll(body,3,0)&body
    small=up&(ny>ROOF*.8)&(n1>-.3)
    ledge=body&(ny>.55)&(sat<34)&(lum>128)&(n1*.8+n2*.3>.15)   # 돌바닥 위
    stp=nd.gaussian_filter(lum,.7);step=body&(ny>.6)&(stp-np.roll(stp,4,0)>34)&(lum>95)&(n1>-.5)      # 상자·의자·항아리 윗면
    step=nd.binary_opening(step,np.ones((1,3)))
    if 'music_house' in n:                                   # 나팔은 금빛 그대로 (윗변에만 눈), 북 가죽은 덜 덮음
        horn=nd.binary_dilation((A[...,0]>150)&(A[...,2]<A[...,0]*.55)&(ny<.42),iterations=2);dust&=~horn&(n1>-.2);step&=~horn;ledge&=~horn;small&=~horn
    if 'zeppelin' in n: up_=ny<.38;dust&=~up_;step&=~up_;ledge&=~up_;small&=~up_;cap&=~up_|(ycol<2)      # 바람 자루·날개 간판은 색 그대로
    m=step|dust|cap&(nd.gaussian_filter(lum,1.5)>60)|small|ledge
    v=np.clip(.90+hp*.05+n2*.03,.72,1)[...,None]
    lo,hi=np.array([158,190,226.]),np.array([255,255,255.])
    A[m,:3]=(lo+(hi-lo)*((v-.72)/.28))[m]
    und=np.roll(m,1,0)&~m&body;A[und,:3]=A[und,:3]*.72+np.array([20,30,60])*.28    # 눈 밑 얇은 그늘
    g=fl&~body;r,b=A[...,0],A[...,2]
    sand=g&(r>b+18)&(n1*.8+n2*.3>-.75)                        # 바닥은 흙이 군데군데 비침
    q=np.clip(.9+n2*.06,.7,1)[...,None];A[sand,:3]=(np.array([188,210,236.])+(np.array([250,252,255.])-np.array([188,210,236.]))*((q-.7)/.3))[sand]
    if '/' in n:      # 잎은 차가운 청록, 바위는 차가운 회색
        lf=al&~m&~sand&(A[...,1]>A[...,0]+12);A[lf,:3]=A[lf,:3]*np.array([.62,.86,1.0])+np.array([18,14,34])
        if any(v in n for v in ('stone','boulder','crag','cave')): rk=al&~m&~lf&(sat<95);L=A[rk,:3].mean(-1,keepdims=True);A[rk,:3]=(A[rk,:3]*.35+L*np.array([.93,.99,1.1])*.65).clip(0,255)
    return Image.fromarray(A.clip(0,255).astype('uint8')),m|sand,c,off,sz
D={'main':'tribal chief main hall, big longhouse with golden thatched gable roofs and feathers','hut':'small round tribal hut with conical straw roof','nice_hut':'round tribal hut with conical straw roof','ancient_bar':'round tribal bar counter with conical thatched roof','trading_post':'tribal trading post stall with striped awning and gold coin sign',
 'forester':'forester tree house in a big tree trunk','warehouse':'storehouse shaped like one gigantic round orange clay jar','cafeteria':'tribal canteen house','quarry':'open stone quarry with stepped rock cliff','house':'L-shaped log house with red-brown shingle roofs','lumber_mill':'open lumber mill with slanted plank roof and huge round saw blade','stone_mill':'stonecutter workshop, square stone house with stone slab roof','pig_farm':'pig farm with barrel shaped shingle shelter and pink pigs in a pen','shaman_shop':'purple teepee shaman shop with skull and green cauldron','bathhouse':'bathhouse with turquoise dome roof and steaming hot spring pool','cozy_house':'purple mushroom house','school':'A-frame school with steep blue shingle roof','altar':'round stone wedding altar with flower arch and red heart','theater':'seashell shaped stage theater with totem poles','chicken_lair':'giant chicken nest with a big egg','cauldron':'stone age cooking cauldron'}
D['zeppelin_harbor']='airship harbor, tall wooden plank platform with a round red and cream landing ring, wooden stairs, tall mast with a red and white striped cloth windsock, big rope winch drum, wooden crates'
D['marble_pit']='marble quarry mine, craggy faceted white marble mountain with blue grey shading, timber framed dark tunnel entrance, rail track with a wooden cart of white marble blocks, wooden tripod pulley, stacked square white marble blocks'
D2=('musician house shaped like one gigantic tribal hand drum with orange body and cream lacing ropes, puffed cream leather drum skin roof with red and teal rings, shiny golden brass horn chimney, wooden harp, small red drum','burnt down ruined round wooden house with charred black broken jagged plank walls and fallen beams, ash')
D.update({'tree':'round leafy tree with a brown trunk','big_tree':'huge old leafy tree','bush':'round leafy bush','berry_bush':'leafy bush with red berries','berry_bush_empty':'leafy bush','stone':'pile of beige rocks','big_stone':'pile of big beige boulders','huge_stone':'huge pile of beige boulders','stump':'tree stump','cave':'rocky mountain cave entrance','boulder':'pile of beige rocks','crag':'big beige rocky crag','bench':'wooden bench','music_house':D2[0],'music_ruin':D2[1]})
def key(n):
    b=os.path.basename(n);return b.rsplit('_',1)[0] if b[-1].isdigit() else b
if __name__=='__main__':
    V=os.environ.get('VER','w5_');ST=[int(v) for v in os.environ.get('ST','330,380').split(',')];T=[]
    for n in sys.argv[1:]:
        g=guide(n)[0];b=io.BytesIO();g.save(b,'PNG');o=n.replace('/','-');g.save(f'/tmp/sn_{o}.png');iso='/' not in n or key(n) in('cave','music_house','music_ruin')
        for st in ST:
            T.append({'name':f'{V}{o}_{st}','path':'/map-objects','body':{'description':'cute cartoon pixel art, '+D.get(key(n),key(n))+' lightly dusted with snow, '+('thin patches of white snow lying on each row of straw and shingles while the original roof colors stay clearly visible, thin line of snow along the roof ridge, small snow caps on posts jars and bushes, ground tile with patchy snow and some sandy soil showing, warm glowing light, true isometric 2:1 view, ' if iso else 'patches of soft white snow resting on the upper sides, cool teal green leaves and original colors still visible below, no ground, ')+'detailed pixel shading, light from the top-left, thin dark brown outline, pale blue snow shadows, transparent background, no cast shadow, no text','image_size':{'width':g.width,'height':g.height},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()},'init_image_strength':st}})
    if os.environ.get('EXTRA'): T+=json.load(open(os.environ['EXTRA']))
    json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
