# 인물 얼굴 5명: 픽셀랩 64px 그림(글 설명만으로 뽑음, 바탕 그림 없음) → 같은 하늘색 배경의 동그란 얼굴 (64px 그대로 정확히 5배)
import glob,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
BG=np.array([110,176,204]);C=64
for n,(v,cy) in {'girl':('y6_a_girl_77',32),'explorer':('y6_a_explorer_150',32),'jamboa':('q2_jamboa_2',32),'shaman':('q2_shaman_0',32),'hermit':('q2_hermit_5',32),'singer':('t1_f_singer1_77',32),'child':('u1_f_child0_500',32),'merchant':('z1_f_merchant_500',32),'robot':('y3_f_robot_500',32),'danbi':('y1_f_danbi_500',32),'guardian':('y6_f_guardian_77',28),'father':('y1_f_father_77',32),'mother':('y1_f_mother_31',32)}.items():
    a=np.array(Image.open(glob.glob(f'pixellab/out/{v}/*.png')[0]).convert('RGB')).astype(int)
    m=abs(a-a[1,1]).sum(-1)<48;L,k=nd.label(m);keep=np.unique(np.r_[L[0],L[:,0],L[:,-1]]);bg=np.isin(L,keep[keep>0])|((abs(a-a[1,1]).sum(-1)<90) if v=='q5_girl_01' else False);a[bg]=BG
    x=np.where((~bg)[:24].any(0))[0];cx=32
    y0=min(max(cy-C//2,0),64-C)
    im=Image.fromarray(a.astype('uint8')).crop((cx-C//2,y0,cx+C//2,y0+C)).resize((C*5,C*5),0).convert('RGBA');W=C*5
    c=Image.new('L',(W*4,W*4));ImageDraw.Draw(c).ellipse((4,4,W*4-4,W*4-4),fill=255);im.putalpha(c.resize((W,W),1));im.save(f'godot/assets/sprites2d/faces/{n}.png')
