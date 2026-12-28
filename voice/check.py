# 뽑은 소리를 받아쓰기로 들어 보고 대사와 다른 줄부터 보여 줌: python3 voice/check.py [줄이름…]
#  준비: pip install sherpa-onnx, github.com/k2-fsa/sherpa-onnx 릴리스 asr-models 의 sense-voice(int8) 묶음을 /tmp/asr 에 풀기
import sherpa_onnx,sys,subprocess,numpy as np,re,difflib,unicodedata,glob
sys.path.insert(0,'/home/claude/tribez-village/voice');from lines import lines
d=glob.glob('/tmp/asr/sherpa-onnx-sense*/')[0]
r=sherpa_onnx.OfflineRecognizer.from_sense_voice(model=d+'model.int8.onnx',tokens=d+'tokens.txt',language='ko',use_itn=False,num_threads=2)
O,_,_=lines();O=[o for o in O if len(sys.argv)<2 or o["key"] in sys.argv[1:]];J=lambda t:unicodedata.normalize('NFD',re.sub(r'\[[^\]]*\]|[^가-힣]','',t));R=[]
for o in O:
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f"/home/claude/tribez-village/godot/assets/audio/voice/{o['key']}.ogg",'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s=r.create_stream();s.accept_waveform(16000,np.concatenate([np.zeros(4800,np.float32),x,np.zeros(4800,np.float32)]));r.decode_stream(s);t=s.result.text
    R.append((difflib.SequenceMatcher(None,J(o['text']),J(t),autojunk=False).ratio(),len(x)/16000,o['key'],o['who'],re.sub(r'\[[^\]]*\]\s*','',o['text']),t))
R.sort();print('평균',sum(a[0] for a in R)/len(R))
for a in R[:45]: print(f"{a[0]:.2f} {a[1]:.1f}s {a[2]} {a[3]}\n   글: {a[4]}\n   들림: {a[5]}")
