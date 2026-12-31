# 왼쪽 위 상태판: 자원 칸(res_wood) 테두리를 1:1로 잘라 이어 붙인 한 장짜리 틀 (게임에서 늘리지 않음)
from PIL import Image
a=Image.open('godot/assets/sprites2d/ui2/res_wood.png').convert('RGBA')
W,H=316,110
o=Image.new('RGBA',(W,H))
T,Bt=28,44          # 윗줄 0~27, 아랫줄 41~63, 사이는 27번째 줄을 이어 채움
def col(src,x):
    hh=H-T-(64-Bt)
    c=Image.new('RGBA',(src.width,H));c.paste(src.crop((0,0,src.width,T)),(0,0))
    line=src.crop((0,T-1,src.width,T))
    for y in range(hh): c.paste(line,(0,T+y))
    c.paste(src.crop((0,Bt,src.width,64)),(0,T+hh));o.paste(c,(x,0))
# 속은 한 가지 색으로 고르게 (이어 붙인 세로줄이 안 보이게)
import numpy as np
n=np.array(a);sub=n[18:45,70:176];m=(abs(sub[...,:3].astype(int)-[91,49,36]).sum(-1)<26);sub[m]=[90,48,36,255];a=Image.fromarray(n)
R=a.crop((160,0,202,64));L=R.transpose(0)
mid=a.crop((156,0,157,64))
for x in range(42,W-42): col(mid,x)
z=a.crop((94,0,148,64));col(z,(W-54)//2+20)
col(L,0);col(R,W-42)
o.save('godot/assets/sprites2d/ui2/status_frame.png')
o.resize((W*3,H*3),0).save('/tmp/w/frame.png')
