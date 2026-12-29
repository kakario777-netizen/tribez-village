# 퀘스트 점검: 이름 겹침, 없는 건물·물체·물건, 거래 없는 건물, 이어지지 않는 앞 퀘스트. 퀘스트를 고치면 꼭 돌릴 것
import json,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=lambda f:json.load(open(f'{R}/godot/data/{f}.json'))
L=lambda d:d if isinstance(d,list) else d['list']
D=J('quests');Q=D['list'];B={b['id']:b for b in L(J('buildings')) if 'id' in b};O={o['id'] for o in L(J('obstacles'))};bad=[]
ids=[q['id'] for q in Q];bad+=[f'이름 겹침 {i}' for i in {i for i in ids if ids.count(i)>1}]
for q in Q:
    for a in q['after']:
        if a not in ids: bad.append(f"{q['id']} 앞 퀘스트 없음 {a}")
    for w in [q['giver']]+[x[0] for k in('talk','talkDone') for x in q.get(k) or []]:
        if w not in D['givers']: bad.append(f"{q['id']} 인물 없음 {w}")
    for s in q['steps']:
        y=s['type'];G=str(s.get('target','')).split('|')
        for g in G:
            if y in('build','upgrade','wish','deal') and g and g not in B: bad.append(f"{q['id']} 건물 없음 {g}")
            elif y=='deal' and g:
                ds=[x['id'] for x in B[g].get('deals') or []]
                if not ds or (s.get('deal') and s['deal'] not in ds): bad.append(f"{q['id']} {g} 에 거래 없음 {s.get('deal','')}")
            elif y in('clear','gather') and g not in O and g not in('murlod','yeti'): bad.append(f"{q['id']} 물체 없음 {g}")
            elif y=='find' and g not in D['items']: bad.append(f"{q['id']} 물건 없음 {g}")
# 다 치우면 더는 못 구하는 물건: 돌아다니는 녀석이나 다시 자라는 것, 건물 일이 하나는 있어야 함
for q in Q:
    for s in q['steps']:
        if s['type']!='find': continue
        F=[x.split(':')[:2] for x in s['from'].split('|')]
        if all(k=='clear' and t not in('murlod','yeti','tiger') for k,t in F) and s['chance']<1: bad.append(f"{q['id']} {s['target']} 다 치우면 못 구함")
print(len(Q),'개','문제',len(bad),*bad,sep='\n');sys.exit(bool(bad))
