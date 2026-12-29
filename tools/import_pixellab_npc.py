# 픽셀랩 캐릭터 동작 → 게임 그림(sprites2d) 넣기
# 앞쪽 대각선(south-east) = 앞모습, 뒤쪽 대각선(north-east) = 뒷모습(_b). 왼쪽은 게임에서 좌우 뒤집기.
# 발끝을 그림 아래쪽에 맞추고, 예전 그림과 같은 키 비율이 되게 위 여백을 둠. 4배 확대(픽셀 그대로).
import json, os, sys
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pixellab', 'tools'))
from dearc import clean

ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'pixellab', 'out')
SPR = os.path.join(ROOT, 'godot', 'assets', 'sprites2d')
UP = 4

def load_anims(folder):
    d = json.load(open(os.path.join(OUT, folder, 'info.json')))
    res = {}
    for i, a in enumerate(d['animations']):
        for k, dd in enumerate(a['directions']):
            fr = []
            for n in range(dd['frame_count']):
                p = os.path.join(OUT, folder, f'c_animations_{i}_directions_{k}_frames_{n}.png')
                if os.path.exists(p):
                    fr.append(Image.open(p).convert('RGBA'))
            # 같은 동작을 다시 뽑았으면 뒤에 나온 것(한 방향짜리 다시 뽑기)이 이김
            key = (a['animation_type'], dd['direction'])
            if key not in res or len(a['directions']) == 1:
                res[key] = fr
    return res

def find(anims, word, direction):
    # 낱말 여러 개('|')면 앞의 것부터 찾음
    for w in word.split('|'):
        for (t, dn), fr in anims.items():
            if dn == direction and w in t:
                return fr
    raise KeyError(f'{word} {direction}')

class Framer:
    """캐릭터마다 같은 자르기 상자 (서 있는 앞모습 기준)"""
    def __init__(self, ref, body_ratio):
        l, t, r, b = ref.getbbox()
        self.cx = (l + r) // 2
        self.feet = b
        body = b - t
        self.h = int(round(body / body_ratio))
        self.w = ref.width
    def cut(self, im):
        out = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        out.alpha_composite(im, (self.w // 2 - self.cx, self.h - self.feet))
        return out.resize((self.w * UP, self.h * UP), Image.NEAREST)

def save(im, rel):
    p = os.path.join(SPR, rel + '.png')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p)

def last_folder(who, pre='a'):
    j = json.load(open(os.path.join(ROOT, 'pixellab', 'job.json')))
    names = sorted(n for n in os.listdir(OUT) if n.startswith(f'{pre}_{who}_'))
    # 동작은 캐릭터에 쌓이므로 동작이 가장 많이 든 폴더가 전부 가짐
    return max(names, key=lambda n: len(json.load(open(os.path.join(OUT, n, 'info.json')))['animations']))

WORK = {  # 게임 동작 이름: 픽셀랩 동작 설명에 들어 있는 낱말
    'chop': 'chopping wood|chopping', 'pick': 'breaking a rock', 'hammer': 'building, holding',
    'weed': 'pulling up weeds', 'hoe': 'hoeing', 'water': 'watering', 'pour': 'bartender',
    'feed': 'feeding chickens', 'dig': 'digging', 'shoo': 'shooing',
}

def villagers():
    for idx, who in enumerate(['m1', 'm2', 'f1', 'f2']):
        a = load_anims(last_folder(who, 'b'))
        fm = Framer(find(a, 'standing still', 'south-east')[0], 0.825)
        for dn, suf in (('south-east', ''), ('north-east', '_b')):
            for n, im in enumerate(find(a, 'standing still', dn)):
                save(fm.cut(im), f'people/villager_{idx}_idle{n}{suf}')
            for n, im in enumerate(find(a, 'v3:walking', dn)):
                save(fm.cut(im), f'people/villager_{idx}_walk{n}{suf}')
            for name, word in WORK.items():
                fr = find(a, word, dn)[1:]   # 첫 장은 연장 없는 기본 자세라 뺌
                for n, im in enumerate(fr):
                    save(fm.cut(clean(im.copy())), f'people/villager_{idx}_{name}{n}{suf}')
            # 한 방향만 있는 동작 (haul 은 3~7번만 쓰고, 떠 있는 점은 손으로 지움. m2 는 바구니가 안 그려져 haul 없음): 박수(정면), 마시기·돌 바구니 나르기(앞쪽 대각선)
        for name, word, dn in (('clap', 'clapping', 'south'), ('drink', 'drinking from', 'south-east'), ('haul', 'while carrying', 'south-east')):
            for n, im in enumerate(find(a, word, dn)[1 if name != 'clap' else 0:][:8]):
                save(fm.cut(clean(im.copy())), f'people/villager_{idx}_{name}{n}')
        print('villager', idx, who)

def rooster():
    a = load_anims(last_folder('chicken'))
    fm = Framer(find(a, 'standing', 'south-east')[0], 0.83)
    for dn, suf in (('south-east', ''), ('north-east', '_b')):
        for key, word in (('idle', 'standing'), ('walk', 'walking'), ('peck', 'pecking'), ('run', 'running')):
            fr = find(a, word, dn)
            if key == 'peck':
                fr = fr[1:]
            for n, im in enumerate(fr):
                save(fm.cut(im), f'pets/rooster_{key}{n}{suf}')
    print('rooster')

def people2():
    # 오로라·교수: 서기·걷기·손 흔들기(wave)·이야기(work)
    for who in ('aurora', 'professor'):
        a = load_anims(last_folder(who, 'b'))
        fm = Framer(find(a, 'standing still', 'south-east')[0], 0.95)
        se = lambda w: find(a, w, 'south-east')
        for n, im in enumerate(se('standing still')):
            save(fm.cut(im), f'npc/{who}_idle_{n}')
        for n, im in enumerate(se('walking')):
            save(fm.cut(im), f'npc/{who}_walk_side_{n}')
            save(fm.cut(im), f'npc/{who}_walk_front_{n}')
        for n, im in enumerate(find(a, 'walking', 'north-east')):
            save(fm.cut(im), f'npc/{who}_walk_back_{n}')
        for n, im in enumerate(se('waving hello|talking')[1:]):
            save(fm.cut(im), f'npc/{who}_wave_{n}')
        for n, im in enumerate(se('talking')[1:]):
            save(fm.cut(im), f'npc/{who}_work_{n}')
        save(fm.cut(se('standing still')[0]), f'npc/{who}_front_0')
        print(who)

def murlod():
    a = load_anims(last_folder('murlod'))
    fm = Framer(find(a, 'bouncing', 'south-east')[0], 0.9)
    for n, im in enumerate(find(a, 'bouncing', 'south-east')):
        save(fm.cut(im), f'obstacles/murlod_{n}')
    save(fm.cut(find(a, 'bouncing', 'south-east')[0]), 'obstacles/murlod')
    for dn, suf in (('south-east', ''), ('north-east', '_b')):
        for n, im in enumerate(find(a, 'walking', dn)[:8]):
            save(fm.cut(im), f'obstacles/murlod_walk{n}{suf}')
    print('murlod')

if __name__ == '__main__':
    villagers(); people2()      # 닭·머로드는 그대로: rooster(); murlod()
