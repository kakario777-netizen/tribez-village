# 일레븐랩스 효과음 다듬어 넣기: python3 sfx/import.py <받은 mp3 폴더>  (폴더 안 이름 = list.json 의 take 값)
#  앞뒤 빈 곳 자르고, 가장 큰 순간의 크기를 맞춘 뒤 한 채널 ogg 로. 환경음(amb_)은 자르지 않음(이어 붙는 소리라서)
import sys,os,json,subprocess,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));L=json.load(open(R+'/sfx/list.json'));SR=32000
for k,o in L.items():
    p=f"{sys.argv[1]}/{o.get('take')}.mp3"
    if not o.get('take') or not os.path.exists(p): print('없음',k);continue
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
    e=np.sqrt(np.convolve(x**2,np.ones(1600)/1600,'same')+1e-12);amb=k.startswith('amb_')
    if not amb:
        on=np.where(e>e.max()*.04)[0];x=x[max(0,on[0]-160):on[-1]+1200];f=min(len(x)//3,SR//12);x[-f:]*=np.linspace(1,0,f);x[:64]*=np.linspace(0,1,64)
    x*=10**(o.get('db',-13)/20)/(np.sqrt((x**2).mean()) if amb else e.max())
    a=np.abs(x);x=np.where(a>.7,np.sign(x)*(.7+.25*np.tanh((a-.7)/.25)),x)
    d=f'{R}/godot/assets/audio/'+('music' if amb else 'sfx')+f'/{k}.ogg'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a','3',d],input=x.astype(np.float32).tobytes(),check=True);print(k,round(len(x)/SR,2))
