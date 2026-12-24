import glob,random,numpy as np,sys
from PIL import Image
R='/home/claude/tribez-village/pixellab/out/'
def load(n,tgt=(140,122,108)):
    im=Image.open(glob.glob(R+n+'/*.png')[0]).convert('RGBA');a=np.array(im).astype(float);r,g,b,al=a.transpose(2,0,1)
    green=(g>r+4)&(g>b+15);m=(al>0)&~green&((r+g+b)>150)
    for c in range(3): a[...,c][m]=a[...,c][m]*(1+.75*(tgt[c]/a[...,c][m].mean()-1))
    a[...,3]=np.where(al>127,255,0);im=Image.fromarray(np.clip(a,0,255).astype('uint8'));return im.crop(im.getbbox())
B={'A':load('r1_boulder_1_b'),'B':load('r1_boulder_5_a'),'C':load('r1_boulder_6_b'),'D':load('r1_boulder_4_b',(168,152,132)),'E':load('r1_stone_b'),'F':load('r1_boulder_1_a')}
def put(c,k,x,y,s=1.0,f=0,v=1.0):
    im=B[k]
    if s!=1: im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS if s<1 else 0);a=np.array(im);a[...,3]=np.where(a[...,3]>120,255,0);im=Image.fromarray(a)
    if f: im=im.transpose(0)
    if v!=1: a=np.array(im).astype(float);a[...,:3]*=v;im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    X,Y=int(x-im.width/2),int(y-im.height);t=Image.new('RGBA',c.size);t.paste(im,(X,Y));c.alpha_composite(t)
def new(w,h): return Image.new('RGBA',(w,h))
O={}
c=new(256,240)
for q in [('B',150,128,.85,1,1.04),('A',84,150,.8,0,1),('F',190,170,.75,1,1.02),('A',120,205,.72,1,1.03),('E',210,212,.7,0,1),('E',38,208,.62,1,1),('D',165,218,.7,0,1)]: put(c,*q)
O['big_stone']=c
c=new(384,370)
for q in [('B',200,160,1.0,0,1.06),('F',120,185,.95,1,1.03),('A',262,200,.95,0,1.03),('B',70,250,.8,1,1),('A',180,250,1.0,1,1.05),('F',300,265,.95,0,1),('A',110,320,.95,0,1),('B',215,325,.85,1,1.03),('C',320,335,.75,0,1),('C',40,335,.55,1,1),('D',165,346,.9,0,1)]: put(c,*q)
O['huge_stone']=c
from PIL import ImageDraw
Z=384;src=Image.open(glob.glob(R+'r1_cave_b/*.png')[0]).convert('RGBA');a=np.array(src).astype(int);r,g,b,al=a.transpose(2,0,1)
dm=Image.new('L',(Z,Z),0);dd=ImageDraw.Draw(dm);dd.polygon([(5,284),(192,190),(378,284),(192,378)],fill=255);dm=np.array(dm)>0
rng=np.random.default_rng(1);fl=np.zeros((Z,Z,4));sand=(al>0)&(r>205)&(g>180)&(b<195)&(r>b+45)&(np.add.outer(np.arange(Z),np.zeros(Z))>262)
fl[dm]=(240,208,140,255);sp=dm&(rng.random((Z,Z))<.006);fl[sp]=(214,172,110,255);fl[dm&(rng.random((Z,Z))<.004)]=(250,226,166,255)
def poly(P): m=Image.new('L',(Z,Z),0);ImageDraw.Draw(m).polygon(P,fill=255);return np.array(m)>0
gate=poly([(96,210),(106,207),(107,203),(118,204),(122,211),(140,212),(148,224),(148,231),(165,237),(175,240),(179,237),(190,241),(190,250),(197,254),(196,268),(184,269),(183,300),(179,329),(164,329),(166,318),(160,309),(156,307),(156,345),(145,345),(146,301),(139,300),(120,289),(112,289),(111,294),(97,294),(99,268),(103,229),(95,222)])&(al>0)
flame=(al>0)&(r>200)&(g>120)&(b<120)&poly([(133,265),(158,265),(158,300),(133,300)])
stones=poly([(84,318),(112,304),(143,306),(143,322),(112,342),(84,328)])&(al>0)&~((r>225)&(g>205))
tuft=(al>0)&(g>r+25)&(np.add.outer(np.arange(Z),np.zeros(Z))>285)&~gate
for m in(stones,tuft): fl[m]=a[m]
c=Image.fromarray(fl.astype('uint8'))
P=lambda x,y,z=0:(192+(x-y)*63,378-(x+y)*31.3-z*77)
L=[(2.55,2.5,0,'A',.8),(2.62,1.5,0,'F',.85),(2.5,.55,0,'A',.8),(2.1,2.35,.35,'F',.8),(2.25,1.75,.7,'B',.8),(2.2,1.0,.45,'F',.8),(1.95,1.5,1.0,'A',.78),(1.9,2.1,.7,'A',.7),(1.95,.85,.55,'B',.66),
   (1.5,2.55,0,'F',.72),(1.85,.42,0,'A',.8),(1.35,1.62,.85,'F',.82),(1.45,.95,.3,'B',.72),(1.15,2.55,0,'A',.55),(1.3,.45,0,'F',.66)]
for i,(x,y,z,k,s) in enumerate(L): px,py=P(x,y,z);put(c,k,px,py+8,s,i%2,.96+.06*z)
gt=np.array(c);G=gate|flame;gt[G]=a[G];c=Image.fromarray(gt.astype('uint8'))
for x,y,k,s in((.95,.55,'E',.62),(1.0,2.72,'E',.6),(.45,.35,'D',.5),(2.55,.2,'D',.5)): px,py=P(x,y);put(c,k,px,py+6,s)
O['cave']=c
for k in O: O[k]=O[k] if k=='cave' else O[k].crop(O[k].getbbox())
s=Image.new('RGB',(1500,820),(110,150,85));x=0
for k,v in O.items(): v.save(f'k_{k}.png');s.paste(v,(x,0),v);x+=v.width+8
x=0
for k,v in B.items(): v.save(f'b_{k}.png');s.paste(v,(x,400),v);x+=v.width+8
random.seed(3)   # 산 느낌 미리보기
m=new(700,400)
for j in range(9):
    for i in range(9):
        k=random.choice('AABBFFC');put(m,k,40+i*80+random.uniform(-25,25)+(j%2)*40,110+j*36+random.uniform(-10,10),random.uniform(.7,.95),random.random()<.5,random.uniform(.92,1.05))
s.paste(m,(790,410),m);s.save('k_sheet.png')
