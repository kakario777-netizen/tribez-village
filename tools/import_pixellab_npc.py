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
# 다시 뽑은 동작(설명이 '이름, ' 으로 시작)이 있으면 그것을 씀
REDO = {'pick': 'breaking a rock, ', 'water': 'watering, ', 'dig': 'digging, ', 'shoo': 'shooing away, ', 'haul': 'while carrying walking'}

# 동작마다 쓸 장면 순서 8칸 (게임에서 5번째 칸 = 내려치는 순간에 소리). 연장이 안 보이거나 흰 줄이 생긴 장면은 빼고 다시 엮음.
# 없는 동작은 뽑힌 그대로 0~7. 뒤에 _b = 뒷모습
SEQ = {
    'm1': {'chop': '34536776', 'chop_b': '23457771', 'pick': '12216776', 'pick_b': '12327771', 'hammer': '11143341', 'hammer_b': '33332223',
           'hoe': '23321112', 'hoe_b': '33335674', 'water': '23456765', 'water_b': '12345676', 'pour': '12345676', 'pour_b': '12345675',
           'feed': '23456763', 'feed_b': '12345676', 'dig': '00223320', 'dig_b': '11223451', 'shoo': '03456543', 'shoo_b': '01103446',
           'drink': '12345676', 'haul': '34567654'},
    'm2': {'chop': '46667714', 'chop_b': '12347761', 'pick': '23347771', 'pick_b': '11114676', 'hammer': '46465756', 'hammer_b': '36367713',
           'hoe': '23324567', 'hoe_b': '33334774', 'water_b': '12345673', 'pour': '12345675', 'pour_b': '12345676', 'feed': '34567654',
           'feed_b': '12345672', 'dig_b': '11234561', 'shoo': '12671672', 'haul': '23456765', 'water': '12345676', 'dig': '22334432', 'shoo_b': '12345654'},
    'f1': {'chop': '45657712', 'chop_b': '12346775', 'pick_b': '22224574', 'hammer': '44443737', 'hammer_b': '77763456', 'hoe': '12314567',
           'hoe_b': '32337743', 'water': '23456754', 'water_b': '12345672', 'pour': '23456765', 'pour_b': '23456763', 'feed_b': '12345671',
           'dig': '12345672', 'dig_b': '01234560', 'haul': '45674567', 'pick': '11114567', 'feed': '12345671', 'shoo': '24532453', 'shoo_b': '12367126'},
    'f2': {'chop': '44441122', 'chop_b': '12347771', 'pick': '01237760', 'pick_b': '00003567', 'hammer': '04542321', 'hammer_b': '46462334',
           'hoe': '33334567', 'hoe_b': '22324567', 'water': '12345672', 'water_b': '12345677', 'pour': '12345675', 'pour_b': '12345675',
           'feed': '12345671', 'feed_b': '22345673', 'dig': '11234431', 'dig_b': '11234542', 'shoo_b': '01234560', 'haul': '56765676'},
}

def tidy(im):
    # 몸에서 떨어진 작은 점·밝은 줄 지우기 (땅에 놓인 풀·물·흙은 색이 있어 남음)
    import numpy as np
    from scipy import ndimage as nd
    im = clean(im.copy()); a = np.array(im); lb, n = nd.label(a[..., 3] > 0, np.ones((3, 3)))
    if n > 1:
        sz = nd.sum(a[..., 3] > 0, lb, range(1, n + 1)); big = int(np.argmax(sz)) + 1
        for k in range(1, n + 1):
            c = a[lb == k][:, :3].astype(int)
            pale = c.mean() > 185 and (c.max(1) - c.min(1)).mean() < 60
            left = lb[:, :40].max() and np.where(lb == k)[1].max() < 30 and (c[:, 1] > c[:, 0]).mean() > 0.6     # 등 뒤에 뜬 풀잎
            if k != big and (sz[k - 1] < 5 or pale or left):
                a[lb == k] = 0
    return Image.fromarray(a)

def villagers():
    for idx, who in enumerate(['m1', 'm2', 'f1', 'f2']):
        a = load_anims(last_folder(who, 'b'))
        fm = Framer(find(a, 'standing still', 'south-east')[0], 0.825)
        def put(name, fr, suf):
            seq = SEQ[who].get(name + suf, '01234567')
            for n, c in enumerate(seq):
                save(fm.cut(tidy(fr[min(int(c), len(fr) - 1)])), f'people/villager_{idx}_{name}{n}{suf}')
        for dn, suf in (('south-east', ''), ('north-east', '_b')):
            for n, im in enumerate(find(a, 'standing still', dn)):
                save(fm.cut(im), f'people/villager_{idx}_idle{n}{suf}')
            for n, im in enumerate(find(a, 'v3:walking', dn)):
                save(fm.cut(im), f'people/villager_{idx}_walk{n}{suf}')
            for name, word in WORK.items():
                put(name, find(a, (REDO[name] + '|' if name in REDO else '') + word, dn)[1:], suf)   # 첫 장은 연장 없는 기본 자세라 뺌
        put('clap', find(a, 'clapping', 'south'), '')
        put('drink', find(a, 'drinking from', 'south-east')[1:], '')
        put('haul', find(a, REDO['haul'] + '|while carrying', 'south-east')[1:], '')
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
        tk = se('talking')[1:]      # 교수는 하얗게 번쩍인 장면 셋을 빼고 엮음
        for n, c in enumerate('01233217' if who == 'professor' else '01234567'):
            save(fm.cut(tk[int(c)]), f'npc/{who}_work_{n}')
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
