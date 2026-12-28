# 눈꽃 섬 건물: 픽셀랩 결과에서 고른 것 → 1섬 그림과 같은 크기·자리로 잘라 sprites2d/snow 에
import glob,os,sys
from PIL import Image
sys.path.insert(0,'tools');from snow_job import load
PICK={'hut_1':330}   # 나머지는 380 (330: 채석장 수레가 뭉개짐, 380: 오두막 가죽에 글씨 같은 무늬)
SKIP={'cauldron'}    # 둘레 돌이 사라져 다시 뽑아야 함
D='godot/assets/sprites2d/snow/';os.makedirs(D,exist_ok=True)
for p in sorted(glob.glob('pixellab/out/w4_*_380')):
    n=os.path.basename(p)[3:-4]
    if n in SKIP: continue
    _,off,sz=load(n);a=Image.open(glob.glob(f'pixellab/out/w4_{n}_{PICK.get(n,380)}/*.png')[0]).convert('RGBA')
    a.crop((off[0],off[1],off[0]+sz[0],off[1]+sz[1])).save(D+n+'.png')
