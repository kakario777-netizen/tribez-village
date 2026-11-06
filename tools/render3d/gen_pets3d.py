"""자이언트 닭(원작 디노 대신) 걷기·서 있기·쪼기 그림
수탉 모델: OpenGameArt 'Rooster (Animated)' by Čestmír Dammer (CC0) → assets/oga/rooster.glb (블렌더 파일을 bpy 로 변환)
결과: godot/assets/sprites/pets/rooster_<walk0~7|idle0~1|peck0~3>[_b].png  (오른쪽 아래 / 오른쪽 위를 봄)
python3 tools/render3d/gen_pets3d.py <assets/ 가 있는 폴더> [rot]
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from post import finish
ROOT = os.path.abspath(sys.argv[1])
ROT = float(sys.argv[2]) if len(sys.argv) > 2 else -0.37
OUT = os.path.join(HERE, '../../godot/assets/sprites/pets')
TMP = os.path.join(ROOT, 'render_tmp'); os.makedirs(TMP, exist_ok=True)
SS, W, H, GROUND = 3, 240, 260, 16
FRAMES = [(f'walk{k}', 'Walking', k / 8) for k in range(8)] + [('idle0', 'Idle', 0.0), ('idle1', 'Idle', 0.5)] + \
         [(f'peck{k}', 'Pecking.001', k / 4) for k in range(4)]
DIRS = [('', ROT), ('_b', ROT + 3.97)]
jobs = []
for dname, rot in DIRS:
    for name, anim, t in FRAMES:
        part = dict(url='/assets/oga/rooster.glb', rotY=rot, anim=anim, t=t, fitFoot=1.0, scale=1.0, tint=[1.35, 1.22, 1.1])
        spec = dict(w=W * SS, h=H * SS, ppu=225 * SS, ax=W * SS // 2, ay=(H - GROUND) * SS, parts=[part],
                    shadowOpacity=0.4, shadowSize=3, light=dict(dir=[-3, 12, 0.6]))
        jobs.append(dict(out=f'{TMP}/pet_{name}{dname}.png', spec=spec, final=os.path.join(OUT, f'rooster_{name}{dname}.png')))
if len(sys.argv) > 3:
    jobs = [j for j in jobs if sys.argv[3] in j['out']]
jf = os.path.join(TMP, 'pet_jobs.json')
json.dump([dict(out=j['out'], spec=j['spec']) for j in jobs], open(jf, 'w'))
subprocess.run(['node', os.path.join(HERE, 'render.js'), jf], check=True, env=dict(os.environ, ROOT=ROOT))
os.makedirs(OUT, exist_ok=True)
from PIL import Image, ImageOps
for j in jobs:
    finish(j['out'], (W, H), out=j['final'])
    ImageOps.mirror(Image.open(j['final'])).save(j['final'])     # 모델이 왼쪽을 봐서 좌우를 뒤집어 오른쪽을 보게
print('pets done', len(jobs))
