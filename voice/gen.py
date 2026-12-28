# 바뀐 대사만 일레븐랩스 v4 로 뽑아 게임 소리 파일로 (GitHub 작업에서 돎). 열쇠는 ELEVENLABS_API_KEY
import os,json,time,subprocess,urllib.request,urllib.error,urllib.parse,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lines import lines,R
K=os.environ.get('ELEVENLABS_API_KEY','').strip();A='https://api.elevenlabs.io';OUT=f'{R}/godot/assets/audio/voice';MF=f'{R}/voice/done.json'
if not K: sys.exit('ELEVENLABS_API_KEY 가 등록되지 않았어요')
def call(p,body=None,tries=5):
    for n in range(tries):
        r=urllib.request.Request(A+p,data=json.dumps(body).encode() if body is not None else None,headers={'xi-api-key':K,'Content-Type':'application/json'})
        try: return urllib.request.urlopen(r,timeout=120).read()
        except urllib.error.HTTPError as e:
            m=e.read().decode('utf8','ignore')[:400]
            if e.code in(429,500,502,503) and n<tries-1: time.sleep(4*(n+1));continue
            raise RuntimeError(f'{e.code} {m}')
        except (urllib.error.URLError,TimeoutError):
            if n==tries-1: raise
            time.sleep(4*(n+1))
def ensure(v,name):      # 라이브러리 목소리를 내 목소리에 더함
    try: call(f'/v1/voices/{v}');return
    except RuntimeError as e: print('내 목소리에 없음',name,e)
    for page in range(4):
        d=json.loads(call('/v1/shared-voices?'+urllib.parse.urlencode(dict(page_size=100,page=page,language='ko',search=name.split()[0]))))
        for x in d['voices']:
            if x['voice_id']==v: call(f"/v1/voices/add/{x['public_owner_id']}/{v}",{'new_name':name});print('더함',name);return
        if not d.get('has_more'): break
    print('라이브러리에서 못 찾음',name)
O,bad,C=lines()
if bad: print(*bad,sep='\n')
D=json.load(open(MF)) if os.path.exists(MF) else {};os.makedirs(OUT,exist_ok=True)
only=set(os.environ.get('ONLY','').split());lim=int(os.environ.get('LIMIT') or 0)
todo=[o for o in O if (o['key'] in only if only else D.get(o['key'])!=o['h'] or not os.path.exists(f"{OUT}/{o['key']}.ogg"))]
if lim: todo=todo[:lim]
print('뽑을 줄',len(todo),'/',len(O),'·',sum(len(o['text']) for o in todo),'자')
for w in {o['who'] for o in todo}: ensure(C[w]['voice'],C[w]['name'])
fail=0
for o in todo:
    try: b=call(f"/v1/text-to-speech/{o['voice']}?output_format=mp3_44100_128",{'text':o['text'],'model_id':C['model'],'language_code':'ko'})
    except Exception as e:
        fail+=1;print('실패',o['key'],e)
        if fail>=5 and fail>len(D)//4: break
        continue
    open('/tmp/v.mp3','wb').write(b);f=f"{OUT}/{o['key']}.ogg"
    # 앞뒤 빈 소리 자르고, 크기를 고르게, 한 채널 ogg 로
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/v.mp3','-af','silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.15,areverse,loudnorm=I=-18:TP=-2:LRA=11','-ar','32000','-ac','1','-c:a','libvorbis','-q:a','2',f],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0);n=len(o['text'].split(']')[-1])
    if d<.35 or d>4+n*.42: print('길이 이상',o['key'],round(d,1),'초',n,'자')
    D[o['key']]=o['h'];json.dump(D,open(MF,'w'),indent=0,sort_keys=True)
keep={o['key'] for o in O}
for f in os.listdir(OUT):      # 없어진 대사 정리
    if f.split('.')[0] not in keep: os.remove(f'{OUT}/{f}')
for k in [k for k in D if k not in keep]: D.pop(k)
json.dump(D,open(MF,'w'),indent=0,sort_keys=True);print('끝. 실패',fail);sys.exit(1 if fail else 0)
