# 받은 소리 다듬기: 앞뒤 빈 곳 자르고, 말하는 부분 크기를 고르게 맞춰 한 채널 ogg 로
import subprocess,numpy as np
SR=32000
def clean(src,dst):
    x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',src,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
    H=SR//100;n=len(x)//H;e=np.sqrt((x[:n*H].reshape(n,H)**2).mean(1)+1e-12);db=20*np.log10(e);pk=np.percentile(db,95)
    on=np.where(db>max(pk-38,-55))[0]
    if len(on): x=x[max(0,on[0]-5)*H:min(n,on[-1]+18)*H]
    v=db[db>pk-22];g=10**((-20-(10*np.log10((10**(v/10)).mean())))/20);x=x*g      # 말소리 평균 -20dB
    m=np.abs(x).max()
    if m>.85: x=np.where(np.abs(x)>.6,np.sign(x)*(.6+.3*np.tanh((np.abs(x)-.6)/.3)),x)   # 튀는 곳만 부드럽게 누름
    f=min(len(x)//4,SR//50);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a','2',dst],input=x.astype(np.float32).tobytes(),check=True)
    return len(x)/SR,float(g)
