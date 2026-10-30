"""주민 캐릭터 — KayKit Adventurers(CC0, Kay Lousberg) 3D 모델을 다시 칠하고 원작 시점으로 렌더
결과: app/src/main/assets/sprites/people/villager_<0~3>_<walk0~3|idle|work0~1>.png (112x144, 오른쪽 아래를 봄)
python3 tools/render3d/gen_people3d.py <KayKit 저장소들이 있는 폴더>
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from recolor import recolor
from post import finish

ROOT = os.path.abspath(sys.argv[1])            # 서버 루트 (assets/ 가 들어 있는 폴더)
OUT = os.path.join(HERE, '../../app/src/main/assets/sprites/people')
TMP = os.path.join(ROOT, 'render_tmp'); os.makedirs(TMP, exist_ok=True)
CH = '/assets/KayKit-Character-Pack-Adventures-1.0/addons/kaykit_character_pack_adventures/Characters/gltf'
SKIN = (246, 188, 146)

# 모습: 0 곰가죽 모자 사내, 1 대머리 털보, 2 표범가죽 여인, 3 검은 머리 여인
LOOKS = [
    dict(model='Barbarian', tex='barbarian', hide=['Shield', 'Mug', 'Cape', '2H_Axe', 'Offhand'],
         cells={(0, 1): (150, 112, 74), (1, 1): (128, 94, 60), (3, 2): (120, 80, 50), (0, 0): SKIN}, work='1H_Melee_Attack_Chop', tool='1H_Axe'),
    dict(model='Barbarian', tex='barbarian', hide=['Shield', 'Mug', 'Cape', '2H_Axe', 'Offhand', 'Hat'],
         cells={(0, 1): (110, 138, 62), (1, 1): (128, 156, 74), (1, 0): (62, 40, 28), (3, 2): (110, 74, 46), (0, 0): (226, 164, 120)}, work='1H_Melee_Attack_Chop', tool='1H_Axe'),
    dict(model='Rogue', tex='rogue', hide=['Knife', 'Crossbow', 'Throwable', 'Cape'],
         cells={(0, 1): (196, 140, 76), (1, 1): (236, 214, 170), (3, 2): (130, 88, 54), (6, 2): (226, 160, 116), (0, 0): SKIN}, work='PickUp'),
    dict(model='Rogue', tex='rogue', hide=['Knife', 'Crossbow', 'Throwable', 'Cape'],
         cells={(1, 0): (44, 32, 26), (0, 1): (168, 72, 58), (1, 1): (238, 228, 204), (3, 2): (120, 82, 50), (6, 2): (210, 146, 104), (0, 0): (232, 170, 126)}, work='PickUp'),
]
SS = 3                    # 슈퍼샘플 배율
W, H, GROUND = 112, 144, 12
PPU = 58                  # 1 모델 단위 = 58px (최종 크기 기준)
FRAMES = [('walk0', 'Walking_A', 0.0), ('walk1', 'Walking_A', 0.25), ('walk2', 'Walking_A', 0.5), ('walk3', 'Walking_A', 0.75),
          ('idle', 'Idle', 0.0), ('work0', None, 0.35), ('work1', None, 0.62)]

jobs = []
for i, L in enumerate(LOOKS):
    tex = f'/render_tmp/look{i}.png'
    recolor(ROOT + f'{CH}/{L["tex"]}_texture.png', ROOT + tex, L['cells'])
    for name, anim, t in FRAMES:
        hide = list(L['hide'])
        a = anim or L['work']
        if anim and L.get('tool'):
            hide.append(L['tool'])          # 걸을 때는 도끼를 넣어 둠
        part = dict(url=f'{CH}/{L["model"]}.glb', tex=tex, rotY=1.2, hide=hide, anim=a, t=t, mode=1, texScale=0.4, amp=0.8, bump=0.25, cells={'1,0': 5, '0,0': 6})
        spec = dict(w=W * SS, h=H * SS, ppu=PPU * SS, ax=W * SS // 2, ay=(H - GROUND) * SS, parts=[part],
                    shadowOpacity=0.42, shadowSize=3, light=dict(dir=[-3, 12, 0.6]))
        jobs.append(dict(out=f'{TMP}/v{i}_{name}.png', spec=spec, final=os.path.join(OUT, f'villager_{i}_{name}.png')))

jf = os.path.join(TMP, 'people_jobs.json')
json.dump([dict(out=j['out'], spec=j['spec']) for j in jobs], open(jf, 'w'))
subprocess.run(['node', os.path.join(HERE, 'render.js'), jf], check=True, env=dict(os.environ, ROOT=ROOT))
os.makedirs(OUT, exist_ok=True)
for j in jobs:
    finish(j['out'], (W, H), out=j['final'])
print('people3d done', len(jobs))
