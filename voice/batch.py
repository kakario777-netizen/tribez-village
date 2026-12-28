# 뽑기 (일레븐랩스 커넥터의 '목록' 방식, 열쇠 필요 없음): 목록 노드(대사) → 목소리 노드(eleven_v4)를 돌리면 줄마다 따로 나옴
#  목록 하나에 19줄까지만: 한꺼번에 50줄 넘게 못 돌리고, 내려받기 주소도 실행 하나에 20개까지만 옴
#  python3 voice/batch.py plan          → 아직 안 뽑은 줄을 인물별로 보여 줌 (목록 노드에 그대로 넣음)
#  python3 voice/batch.py get 답.json … → creative_get_flow_run_status 답을 파일로 저장한 것. 글을 맞춰 내려받고 다듬어 게임에 넣음
import sys,os,json,re,subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lines import lines,R;from clean import clean
OUT=f'{R}/godot/assets/audio/voice';MF=f'{R}/voice/done.json';O,bad,C=lines();D=json.load(open(MF)) if os.path.exists(MF) else {}
if bad: print(*bad,sep='\n')
todo=lambda o:D.get(o['key'])!=o['h'] or not os.path.exists(f"{OUT}/{o['key']}.ogg")
if sys.argv[1]=='plan':
    for w in dict.fromkeys(o['who'] for o in O):
        L=[o['text'] for o in O if o['who']==w and todo(o)]
        for i in range(0,len(L),19): print(w,C[w]['voice'],len(L[i:i+19]));print(json.dumps([{'text':t} for t in L[i:i+19]],ensure_ascii=False))
else:
    os.makedirs(OUT,exist_ok=True);T={};key=lambda t:re.sub(r'\s+','',t)
    for o in O: T.setdefault(key(o['text']),[]).append(o)
    J=[];F=[json.load(open(f)) for f in sys.argv[2:]];U={}
    for d in F:      # 주소는 진행 답(실행 하나에 20개까지)이나 creative_get_generations 답(번호로 4개씩) 어느 쪽에서든 가져옴
        U.update({g['generation_id']:g['download_url'] for g in d.get('generation_links',[])});U.update({g['generation_id']:g['preview_url'] for g in d.get('generations',[]) if g.get('preview_url')})
    for d in F:
        if 'status_counts' in d: print(d['status_counts'])
        for m in d.get('generations',[]):
            if not m.get('prompt') or m['status']!='completed': continue
            k=key(m['prompt'])
            if m['id'] not in U: print('주소 없음',m['prompt'][:50])
            elif k in T: J+=[(o,U[m['id']],m['id']) for o in T[k] if todo(o)]
            else: print('짝 없음',m['prompt'][:50])
    def one(j):
        o,u,g=j;a=f'/tmp/v_{g}.mp3';f=f"{OUT}/{o['key']}.ogg";subprocess.run(['curl','-sSfL','--retry','3','-o',a,u],check=True)
        r,_=clean(a,f);n=len(re.sub(r'\[[^\]]*\]|[\s.,!?…"\']','',o['text']))
        return o,r,n
    W=[];tot=0
    with ThreadPoolExecutor(4) as ex:
        for o,r,n in ex.map(one,J):
            D[o['key']]=o['h'];tot+=r
            if r<.4 or r/n>.40 or r/n<.08: W.append(f"{o['key']} {o['who']} {r:.1f}초/{n}자 {o['text'][:60]}")
    json.dump(D,open(MF,'w'),indent=0,sort_keys=True);print('넣음',len(J),'줄',round(tot),'초 · 남음',sum(map(todo,O)));print('길이 이상',len(W),*W,sep='\n')
