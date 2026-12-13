# 외곽선 없는 밝은 효과선(휘두름 호) 지우기: 밝은 픽셀 덩어리 중 어두운 외곽선에 거의 안 닿는 것 제거
import sys
from PIL import Image
def clean(im):
    im=im.convert('RGBA'); w,h=im.size; px=im.load()
    pale=lambda p:p[3]>0 and min(p[:3])>190 and max(p[:3])-min(p[:3])<60
    dark=lambda p:p[3]>0 and sum(p[:3])<240
    seen=set()
    for y in range(h):
        for x in range(w):
            if (x,y) in seen or not pale(px[x,y]): continue
            comp=[];st=[(x,y)];seen.add((x,y))
            while st:
                a,b=st.pop();comp.append((a,b))
                for c,d in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                    if 0<=c<w and 0<=d<h and (c,d) not in seen and pale(px[c,d]):seen.add((c,d));st.append((c,d))
            edge=touch=0
            for a,b in comp:
                for c,d in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                    if 0<=c<w and 0<=d<h and not pale(px[c,d]):
                        edge+=1; touch+=dark(px[c,d])
            if len(comp)>=6 and touch<0.25*max(edge,1):
                for a,b in comp: px[a,b]=(0,0,0,0)
    return im
if __name__=='__main__':
    for f in sys.argv[1:]: clean(Image.open(f)).save(f)
