# 잔잔한 파도(이어 붙는 24초): 잡음을 물결마다 '밀려옴 → 부서짐 → 빠짐' 으로 여닫음. 둥글게(순환) 계산해 끝과 처음이 이어짐
import numpy as np,subprocess,sys
SR=32000;T=24;n=SR*T;r=np.random.default_rng(7);f=np.fft.rfftfreq(n,1/SR);t=np.arange(n)/SR
def noise(lo,hi,tilt):
    S=np.fft.rfft(r.standard_normal(n))*(np.maximum(f,20)/500.)**(-tilt)/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);x=np.fft.irfft(S,n);return x/x.std()
low=noise(70,500,.8);mid=noise(250,1800,.6);foam=noise(1200,7000,.35);out=.22*low+.05*mid
for at,a in((1.5,.8),(7.4,1.),(12.6,.7),(18.7,.95)):
    u=(t-at)%T
    rise=np.where(u<2.2,(u/2.2)**2,np.exp(-(u-2.2)/1.5));fo=np.where(u<1.9,0,np.minimum(1,(u-1.9)/.35)*np.exp(-np.maximum(0,u-2.2)/2.1))
    out+=a*(.55*rise*low+.5*rise*mid+.32*fo*foam)
out*=.6/np.abs(out).max();subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','192k',sys.argv[1]],input=out.astype(np.float32).tobytes(),check=True)
