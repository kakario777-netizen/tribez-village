# 인물 얼굴 13명: 픽셀랩 128px 애니풍 그림 → 같은 하늘색 배경의 동그란 얼굴 (정수배 384px)
# 값: (그림 폴더, 가로 가운데, 세로 가운데, 한 변)
import glob,sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
BG=np.array([110,176,204])
L={'girl':('z2_girl_31',64,64,128),'explorer':('z2_explorer_7',64,64,128),'jamboa':('z2_jamboa_500',64,64,128),'shaman':('z4_shaman_100_77',64,64,128),
'hermit':('z3_hermit_77',64,64,128),'singer':('z2_singer_7',64,64,128),'child':('z3_child_500',64,64,128),'father':('z2_father_7',64,64,128),'mother':('z2_mother_77',64,64,128),
'merchant':('z3_merchant_77',64,64,128),'danbi':('z2_danbi_77',64,64,128),'robot':('z2_robot_500',64,56,96),'guardian':('z2_guardian_77',64,64,128),'duri':('b1_duri_500',64,64,128)}
for n,(v,cx,cy,C) in L.items():
    g=glob.glob(f'pixellab/out/{v}/*.png')
    if not g: print('없음',v); continue
    a=np.array(Image.open(g[0]).convert('RGB')).astype(int)
    edge=np.r_[a[0],a[:60,0],a[:60,-1]];b0=np.median(edge,axis=0)
    m=abs(a-b0).sum(-1)<(30 if n=='singer' else 60);lb,_=nd.label(m);keep=np.unique(np.r_[lb[0],lb[:,0],lb[:,-1]]);bg=np.isin(lb,keep[keep>0])
    for i,sz in enumerate(nd.sum(m,lb,range(1,lb.max()+1))):      # 땋은 머리 사이처럼 갇힌 배경도
        if sz>=6 and abs(a[lb==i+1].mean(0)-b0).sum()<14: bg|=lb==i+1
    a[bg]=BG
    im=Image.new('RGB',(C,C),tuple(int(x) for x in BG));im.paste(Image.fromarray(a.astype('uint8')),(C//2-cx,C//2-cy))
    W=384;im=im.resize((W,W),0).convert('RGBA')
    c=Image.new('L',(W*4,W*4));ImageDraw.Draw(c).ellipse((4,4,W*4-4,W*4-4),fill=255);im.putalpha(c.resize((W,W),1));im.save(f'godot/assets/sprites2d/faces/{n}.png')
