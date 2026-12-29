# 대사 + 감정 태그 → 뽑을 목록. python3 voice/lines.py 로 빠진 태그·글자 수 확인
import json,hashlib,os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J=lambda p:json.load(open(f'{R}/{p}',encoding='utf-8'))
def lines():
    Q=J('godot/data/quests.json');C=J('voice/cast.json');M=J('voice/mid.json');S=J('voice/say.json');T={};O=[];bad=[]
    for l in open(f'{R}/voice/tags.txt',encoding='utf-8'):
        if l.strip() and l[0]!='#':
            k,v=l.strip().split(':',1)
            if k in T: bad.append(f'태그 이름 겹침: {k}')
            T[k]=[x.strip() for x in v.split('|')]
    I=[q['id'] for q in Q['list']];bad+=[f'퀘스트 이름 겹침: {i}' for i in set(I) if I.count(i)>1]
    for q in Q['list']:
        L=[(f't{i}',*x) for i,x in enumerate(q.get('talk') or [])]+([('d',q['giver'],q['desc'])] if q.get('desc') else [])+[(f'e{i}',*x) for i,x in enumerate(q.get('talkDone') or [])]
        g=T.get(q['id'],[])
        if len(g)!=len(L): bad.append(f"{q['id']} 대사 {len(L)} 태그 {len(g)}")
        for i,(s,w,t) in enumerate(L):
            k=f"{q['id']}_{s}";c=C[w];tag=g[i] if i<len(g) else ''
            for a,b in S.items(): t=t.replace(a,b)
            if k in M:
                a,b=M[k]
                if a in t: t=t.replace(a,f'[{b}] {a}',1)
                else: bad.append(f'{k} 중간 태그 자리 없음: {a}')
            tx=f"[{', '.join(x for x in(c.get('base'),tag) if x)}] {t}" if (tag or c.get('base')) else t
            O.append(dict(key=k,who=w,voice=c['voice'],text=tx,h=hashlib.sha1(f"{C['model']}|{c['voice']}|{tx}".encode()).hexdigest()[:12]))
    return O,bad,C
if __name__=='__main__':
    O,bad,_=lines();print(len(O),'줄',sum(len(o['text']) for o in O),'자');print(*bad,sep='\n');print(*[o['key']+' '+o['text'] for o in O if o['text'].count('[')>1],sep='\n')
