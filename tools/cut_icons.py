# 다시 그린 5x5 아이콘 판을 낱개로 잘라 넣음: python3 tools/cut_icons.py <판 번호> <그림>
import sys,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
k=int(sys.argv[1]);im=Image.open(sys.argv[2]).convert('RGBA');B=len(sys.argv)>3      # 셋째 인자 b = 7x8 판 (윗줄은 본보기)
N=json.load(open('pixellab/iconref/sheets_b.json' if B else 'pixellab/iconref/sheets.json'))[k-1]
COL=7 if B else 5
a=np.array(im);H,W=a.shape[:2];C=W/COL
lb,n=nd.label(nd.binary_dilation(a[...,3]>40,iterations=3))
own={}
for i,sl in enumerate(nd.find_objects(lb),1):      # 덩어리마다 가운데가 든 칸에 줌 (칸을 조금 넘어간 것도 잘리지 않게)
    cy=(sl[0].start+sl[0].stop)/2;cx=(sl[1].start+sl[1].stop)/2;own.setdefault(int(cy//C)*COL+int(cx//C)-(7 if B else 0),[]).append(i)
for i,name in enumerate(N):
    m=np.isin(lb,own.get(i,[]));o=a.copy();o[~m]=0;c=Image.fromarray(o);b=c.getbbox()
    if not b: print('빈 칸',name);continue
    c=c.crop(b);s=184/max(c.size);c=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS)
    f=Image.new('RGBA',(192,192));f.paste(c,((192-c.width)//2,(192-c.height)//2))
    if name.startswith('icon_'):
        for p in(f'godot/assets/sprites/ui/{name}.png',f'godot/assets/sprites2d/ui/{name}.png'): f.save(p)
        if name=='icon_cut_stone': f.save('godot/assets/sprites2d/items/cut_stone.png')
    elif name.startswith(('q_','set_')):
        import os;os.makedirs('godot/assets/sprites2d/qicon',exist_ok=True);f.save(f'godot/assets/sprites2d/qicon/{name[2:] if name[0]=="q" else name}.png')
    else: f.save(f'godot/assets/sprites2d/items/{name}.png')
print(k,len(N))
