# 인물 얼굴 4명: 픽셀랩 128px 그림 → 같은 하늘색 배경의 동그란 얼굴(256px, 정확히 2배)
import glob,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
BG=np.array([110,176,204])
for n,v in (('girl','p3_girl_a'),('explorer','p3_explorer_a'),('jamboa','p3_jamboa_a'),('shaman','p3_shaman_b')):
    a=np.array(Image.open(glob.glob(f'pixellab/out/{v}/*.png')[0]).convert('RGB')).astype(int)
    m=abs(a-np.median(np.r_[a[:6,:30].reshape(-1,3),a[:6,-30:].reshape(-1,3)],0)).sum(-1)<42;L,k=nd.label(m);keep=np.unique(np.r_[L[0],L[:,0],L[:,-1]]);a[np.isin(L,keep[keep>0])]=BG
    im=Image.fromarray(a.astype('uint8')).resize((256,256),0).convert('RGBA')
    c=Image.new('L',(1024,1024));ImageDraw.Draw(c).ellipse((4,4,1020,1020),fill=255);im.putalpha(c.resize((256,256),1));im.save(f'godot/assets/sprites2d/faces/{n}.png')
