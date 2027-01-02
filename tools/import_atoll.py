# 산호고리 섬 그림 넣기 → godot/assets/sprites2d/atoll. 다음: tools/pack_ground.py   (고른 씨앗은 PICK)
import glob,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
D='godot/assets/sprites2d/atoll/';os.makedirs(D,exist_ok=True);PICK={'apple_tree':2,'tree_1':2,'tree_3':2,'tree_4':2,'tree_6':2,'tree_7':2,'bridge_ok':1,'bridge_ruin':1}
def src(n): return Image.open(sorted(glob.glob(f'pixellab/out/at[0-9]_{n}_s{PICK.get(n,1)}/*.png'))[-1]).convert('RGBA')
a=np.asarray(Image.open(sorted(glob.glob('pixellab/out/at[0-9]_g_rock/*.png'))[-1]).convert('RGB')).astype(float);k=a.shape[0]      # 이어 붙일 때 줄 안 보이게
low=np.stack([nd.gaussian_filter(a[...,i],40,mode='reflect') for i in range(3)],-1);a=a-low+a.mean((0,1));b=np.roll(a,(k//2,k//2),(0,1));y,x=np.mgrid[:k,:k];e=np.minimum(np.minimum(x,k-1-x),np.minimum(y,k-1-y))
z=nd.gaussian_filter(np.random.default_rng(1).normal(size=(k,k)),3,mode='wrap');m=e<9+z/z.std()*3;a[m]=b[m];Image.fromarray(np.clip(a,0,255).astype('uint8')).save(D+'rock.png')
Image.open('godot/assets/sprites2d/terrain/water.png').convert('RGB').crop((0,0,400,400)).save(D+'water.png')
def crop(a): return a.crop(a.getchannel('A').point(lambda v:255*(v>30)).getbbox())
for n in [f'tree_{i}' for i in range(1,8)]+['big_tree','apple_tree','bush','stump','stone','big_stone','huge_stone']+[f'boulder_{i}' for i in range(1,7)]+[f'crag_{i}' for i in range(1,5)]: crop(src(n)).save(D+n+'.png')
for i in range(1,7): crop(src(f'co_{i}')).save(f'godot/assets/sprites2d/ground/co_{i}.png')
for s,o in(('ruin','reef_bridge'),('ok','reef_bridge_ok')):
    a=src('bridge_'+s);a.save(f'godot/assets/sprites2d/obstacles/{o}_x.png');a.transpose(0).save(f'godot/assets/sprites2d/obstacles/{o}_y.png')
