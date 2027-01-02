# 스토리 2~5장 건물·구조물 밑그림: python3 story.py <이름>  (build.py 와 같은 틀)
import sys;ARG=sys.argv[1:];sys.argv=['x','x'];import build as B
from build import *
PAL.update(slate=(.50,.60,.70),slate2=(.40,.49,.60),slate3=(.60,.70,.78),aqua=(.22,.62,.66),aqua2=(.16,.50,.56),aqua3=(.36,.74,.76),plum=(.60,.34,.44),plum2=(.48,.25,.35),plum3=(.70,.43,.50),
 indigo=(.34,.44,.72),indigo2=(.26,.34,.60),indigo3=(.45,.55,.80),water=(.20,.74,.82),water2=(.45,.88,.90),block=(.90,.87,.80),block2=(.80,.77,.72),bark=(.50,.33,.20),bark2=(.40,.25,.15),bamboo=(.66,.76,.30),rune=(.35,.85,.95))
def blk(x,y,z,s=.17,h=.15,m='block'): obox(m,(x,y,z+h),(s,.01,0),(-.01,s,0),(0,0,h))
def walls(x0,x1,y0,y1,zt,d0,d1,stone=False,r=.08):   # 왼쪽 앞에 문(d0~d1), 오른쪽 앞은 막힘
    w=(lambda p,q,a,b:wallstone(p,q,a,b)) if stone else (lambda p,q,a,b:logwall(p,q,a,b,r))
    w((x0,y0,0),(x0,d0,0),0,zt);w((x0,d1,0),(x0,y1,0),0,zt);w((x0,y0,0),(x1,y0,0),0,zt)
    poly('dark',[(x0+.08,d0,0),(x0+.08,d1,0),(x0+.08,d1,zt),(x0+.08,d0,zt)],[(0,1,2,3)])
    for y in(d0,d1): cyl('log',(x0-.1,y,0),(x0-.1,y,zt-.08),.07,cap='end')
    cyl('log',(x0-.1,d0-.1,zt-.08),(x0-.1,d1+.1,zt-.08),.07,cap='end')
def roof(x0,x1,y0,y1,zt,h,mats,tiers=6,over=.18,band=1,c=None):
    ROOF[:]=mats;SAG.update(c=(y0+y1)/2,h=(y1-y0)/2,z=zt,amp=.13);XM=(x0+x1)/2
    poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+h-.02)],[(0,1,2)]);gable(x0,x1,y0,y1,zt,h,over=over,tiers=tiers,band=band);return XM
def lamp(x,y,h=.62): cyl('log',(x,y,0),(x,y,h),.04);ball('glow',(x,y,h+.08),.09,1.4,6)
def plume(x,y,z,n=7,s=.42):
    for i in range(n): Face((x,y,z),(-1,-1,0)).feather(0,0,-1.2+2.4*i/(n-1),s,('white','red','teal')[i%3],('red','yellow','cream')[i%3],.02)
def ring(c,r0,z0,r1,z1,mats,m,th=.03,sd=0):   # 둥근 지붕의 기와 한 줄
    for i in range(m):
        a=(i+.5*(sd%2))*6.283/m;b=a+6.283/m*.96;P=lambda q,r,z:(c[0]+r*math.cos(q),c[1]+r*math.sin(q),z)
        poly(mats[(i*7+sd*3)%len(mats)],[P(a,r0,z0),P(b,r0,z0),P(b,r1,z1),P(a,r1,z1),P(a,r0-th,z0-th),P(b,r0-th,z0-th)],[(0,1,2,3),(0,4,5,1)])
def dome(c,R,z0,H,mats,rows=8,n=26,zig=True):
    f=lambda t:(R*math.cos(t),z0+H*math.sin(t))
    for j in range(rows):
        t0,t1=1.5*j/rows,1.5*(j+1.35)/rows;r0,q0=f(t0);r1,q1=f(min(1.56,t1));ring(c,r0+.045,q0,max(.02,r1),q1,mats,max(7,int(n*math.cos(t0)+3)),sd=j)
    if zig:   # 처마 빨간 지그재그 띠
        r,q=f(.2);k=30
        for i in range(k):
            a,b=i*6.283/k,(i+1)*6.283/k;P=lambda t,z,e=.07:(c[0]+(r+e)*math.cos(t),c[1]+(r+e)*math.sin(t),z)
            poly('red',[P(a,q-.06),P(b,q-.06),P(b,q+.07,.05),P(a,q+.07,.05)],[(0,1,2,3)]);m=(a+b)/2;poly('cream',[P(a,q-.05,.085),P(m,q+.05,.075),P(b,q-.05,.085),P(m,q+.0,.085)],[(0,1,2,3)])
def arch(c,R,D,w,h,frame='stone3',inn='dark',k=.06):   # 둥근 벽에 난 아치문
    f=Face((c[0]+(R+k)*math.cos(D),c[1]+(R+k)*math.sin(D),0),(math.cos(D),math.sin(D),0),1)
    pts=[(-w,0),(w,0),(w,h*.6)]+[(w*math.cos(a),h*.6+w*math.sin(a)) for a in(.5,1.05,1.57,2.09,2.64)]+[(-w,h*.6)]
    f.plate(inn,pts,-.1,.02)
    for q in range(9):
        a=math.pi*q/8;p=f.p((w+.05)*math.cos(a),h*.6+(w+.05)*math.sin(a),.02);ell(frame,p,(.075,0,0),(0,.075,0),(0,0,.075),4)
    for s in(-1,1):
        for z in(.06,.2,.34):
            if z<h*.6: ell(frame,f.p(s*(w+.05),z,.02),(.08,0,0),(0,.08,0),(0,0,.08),4)
    return f
def stone_mill(lv):   # 석재 작업장: 맞배지붕 없음. 큰 돌판을 얹은 네모 돌집 + 가죽 천막 작업장
    x0,x1,y0,y1=1.4,2.75,.55,2.65;zt=1.12
    walls(x0,x1,y0,y1,zt,1.0,1.6,True)
    for s in(.88,1.72): obox('stone3',(x0-.1,s,.42),(.12,0,0),(0,.12,0),(0,0,.42))
    obox('stone3',(x0-.1,1.3,.93),(.15,0,0),(0,.6,0),(0,0,.1))
    for i in range(4):   # 처마 돌판 (조금씩 어긋남)
        a=y0-.2+(y1-y0+.35)*i/4;b=a+(y1-y0+.35)/4-.015;box(('slate','slate3','slate','slate2')[i],x0-.24+.03*(i%2),a,zt,x1+.1,b,zt+.13+.015*(i%2))
    for i in range(3):
        a=y0+.12+(y1-y0-.24)*i/3;box(('slate3','slate','slate3')[i],x0+.08,a,zt+.13,x1-.08,a+(y1-y0-.24)/3-.015,zt+.27)
    XM,YM=2.08,1.6;zr=zt+.27
    if lv<3:   # 지붕 위 큰 돌망치 간판
        cyl('log',(XM-.05,YM,zr),(XM-.05,YM,zr+.62),.06,cap='end');obox('block',(XM-.05,YM,zr+.7),(.13,0,0),(0,.3,0),(0,0,.14));cyl('rope',(XM-.05,YM,zr+.5),(XM-.05,YM,zr+.6),.08)
    for y in(.6,1.0,1.4): cyl('log',(.3,y,.07),(1.0,y,.07),.07,cap='end')
    obox('block',(.65,1.0,.36),(.3,0,0),(0,.42,0),(0,0,.22));cyl('plank',(.57,.9,.6),(.45,.75,.84),.025);obox('stone',(.43,.73,.86),(.05,.02,0),(-.04,.09,0),(0,0,.045))
    for x,y,h in((.22,1.85,.8),(.22,2.82,.8),(1.3,2.82,1.15)): cyl('log',(x,y,0),(x,y,h),.05,cap='end')   # 가죽 천막
    for i in range(6):
        a,b=1.8+.18*i,1.8+.18*(i+1);poly(('hide','cream')[i%2],[(.12,a,.76),(.12,b,.76),(.7,b,.9),(1.42,b,1.12),(1.42,a,1.12),(.7,a,.9)],[(0,1,2,5),(5,2,3,4)]);poly('red',[(.115,a,.76),(.115,b,.76),(.115,(a+b)/2,.62)],[(0,1,2)])
    for x,y,z in((.5,2.1,0),(.5,2.5,0),(.9,2.3,0),(.52,2.3,.3)): blk(x,y,z,.17,.15,('block','block2')[int(y*10)%2])
    for i in range(2): blk(1.5+.4*i,.2,0,.17,.14,('block','block2')[i%2])
    boulder(.25,.25,.7,sd=4);boulder(2.75,.2,.55,sd=6);bush(.1,1.5,.5);tuft(1.15,.1);tuft(2.9,.35)
    if lv>=2:   # 돌 가는 커다란 바퀴
        w=(2.35,.24,.5)
        for i in range(16):
            a,b=i*.3927,(i+1)*.3927;P=lambda t,r,y:(w[0]+r*math.cos(t),y,w[2]+r*math.sin(t))
            for y in(.12,.36): cyl('log',P(a,.44,y),P(b,.44,y),.045,n=6)
            cyl('plank',P(a,.4,.12),P(a,.4,.36),.045,n=5)
        for i in range(4): a=i*.785;cyl('log2',(w[0]+.42*math.cos(a),.12,w[2]+.42*math.sin(a)),(w[0]-.42*math.cos(a),.12,w[2]-.42*math.sin(a)),.03)
        cyl('end',(w[0],.04,w[2]),(w[0],.16,w[2]),.09);blk(1.5,.2,.28,.17,.14)
    if lv>=3:   # 이층 돌탑
        a,b,c,d=1.75,2.6,1.15,2.1;wallstone((a,c,0),(a,d,0),zr,zr+.62);wallstone((a,c,0),(b,c,0),zr,zr+.62,seed=9)
        box('dark',a-.09,1.5,zr+.12,a-.05,1.78,zr+.46);box('slate',a-.18,c-.18,zr+.62,b+.1,d+.12,zr+.76);box('slate3',a-.02,c-.02,zr+.76,b-.05,d-.03,zr+.88)
        cyl('log',(2.1,1.6,zr+.88),(2.1,1.6,zr+1.3),.055,cap='end');obox('block' if lv<4 else 'yellow',(2.1,1.6,zr+1.38),(.11,0,0),(0,.26,0),(0,0,.12))
    if lv>=4:
        totem(1.08,.16,1.15,.12);lamp(.13,.62);plume(1.95,1.05,zr+.95,7,.36);f=Face((2.1,y0-.12,.75),(0,-1,0),1)
def pig_farm(lv):   # 돼지 농장: 통을 반 가른 모양의 둥근 헛간 + 진흙 우리
    SAG['amp']=0;y0,y1=.45,2.65;cx,zc,R=2.12,.42,.74
    poly('mud',[(.35,.4,.02),(1.0,.3,.02),(1.5,.5,.02),(1.6,1.4,.02),(1.5,2.3,.02),(.9,2.65,.02),(.4,2.2,.02),(.28,1.3,.02)],[tuple(range(8))]);ell('mud2',(.85,1.8,.0),(.42,0,0),(0,.36,0),(0,0,.05),6)
    random.seed(7);N=11;K=9
    for j in range(N):   # 통 지붕: 나무껍질 널
        t0,t1=math.pi*(j-.18)/N,math.pi*(j+1.1)/N
        for k in range(K):
            a=y0-.1+(y1-y0+.2)*(k+.5*(j%2)*.6)/K;b=min(y1+.12,a+(y1-y0+.2)/K-.012);r=R+random.uniform(-.01,.03)
            q=[(cx-r*math.cos(t0)-.02,a,zc+r*math.sin(t0)),(cx-r*math.cos(t0)-.02,b,zc+r*math.sin(t0)),(cx-(r-.03)*math.cos(t1),b,zc+(r-.03)*math.sin(t1)),(cx-(r-.03)*math.cos(t1),a,zc+(r-.03)*math.sin(t1))]
            poly(('shing','shing','shing2','twig')[(k*3+j)%4],q,[(0,1,2,3)])
    for y in(y0-.06,(y0+y1)/2,y1+.06):   # 휜 통나무 테
        for i in range(12): a,b=math.pi*i/12,math.pi*(i+1)/12;cyl('log',(cx-(R+.05)*math.cos(a),y,zc+(R+.05)*math.sin(a)),(cx-(R+.05)*math.cos(b),y,zc+(R+.05)*math.sin(b)),.055,n=8)
    poly('dark',[(cx-.35,y0,0),(cx-.35,y1,0),(cx-.35,y1,1.0),(cx-.35,y0,1.0)],[(0,1,2,3)])
    for y in(y0,1.18,1.92,y1): post(cx-R,y,0,zc+.05,.07)
    for i in range(7):   # 오른쪽 앞 반달 벽
        x=cx-R+.06+(2*R-.12)*(i+.5)/7;h=zc+math.sqrt(max(0,(R-.03)**2-(x-cx)**2));obox(('plank','plank2')[i%2],(x,y0-.02,h/2),(.1,0,0),(0,.03,0),(0,0,h/2))
    f=Face((cx,y0-.08,.72),(0,-1,0),1.05);f.disc('pig',0,0,.27,.24,0,.1);f.disc('pig2',0,-.04,.12,.09,.1,.16);[f.disc('black',q*.12,.08,.03,.035,.1,.12) for q in(-1,1)];[f.plate('pig2',[(q*.12,.16),(q*.26,.32),(q*.26,.12)],.02,.1) for q in(-1,1)]
    if lv>=4: [f.plate('yellow',[(.3*math.cos(a-.2),.3*math.sin(a-.2)),(.42*math.cos(a),.42*math.sin(a)),(.3*math.cos(a+.2),.3*math.sin(a+.2))],0,.05) for a in[i*.785+.39 for i in range(8)]]
    pig(.8,.9,1.15,3.7);pig(1.1,1.95,1.2,4.2);pig(.7,2.2,.75,3.3);pig(1.25,1.3,.7,4.8)
    fence([(.12,.12),(2.88,.12)],.32);fence([(.12,.12),(.12,1.25)],.32);fence([(.12,1.85),(.12,2.88)],.32)
    box('log2',.35,1.35,.02,.6,2.0,.16);box('yellow',.38,1.38,.15,.57,1.97,.18);tuft(.05,1.4);tuft(1.4,.05)
    if lv>=2:
        for x,z in((1.4,0),(1.68,0),(1.54,.23)): cyl('straw',(x-.13,.22,z+.13),(x+.13,.22,z+.13),.125,cap='straw3')
        basket(.3,2.55,1.0,'orange');jar(.55,2.68,.8)
    if lv>=3:   # 원두막 사일로
        c=(1.0,2.62);cyl('plank',(*c,0),(*c,.75),.25,n=12);[cyl('rope',(*c,z),(*c,z+.05),.265,n=12) for z in(.15,.5)];dome(c,.33,.75,.36,['shing','shing2','twig'],5,14,False);ball('yellow',(*c,1.14),.06)
    if lv>=4:
        lamp(.12,1.25,.7);lamp(.12,1.85,.7);totem(2.78,.14,1.15,.11);plume(cx,y0-.05,zc+R+.1,7,.36)
def pool(cx,cy,rx,ry,n=15,z=.16):
    poly('water',[(cx+rx*math.cos(a*6.283/28),cy+ry*math.sin(a*6.283/28),z-.05) for a in range(28)],[tuple(range(28))])
    poly('water2',[(cx-.05+rx*.45*math.cos(a*6.283/20),cy+.05+ry*.3*math.sin(a*6.283/20),z-.04) for a in range(20)],[tuple(range(20))])
    for i in range(n): a=i*6.283/n;srock(cx+(rx+.05)*math.cos(a),cy+(ry+.05)*math.sin(a),.07,.12+.02*(i%3),.85,('rk3','rk')[i%2],i)
AQ=['aqua','aqua3','aqua','aqua2']
def bathhouse(lv):   # 목욕탕: 둥근 돌벽 + 청록 기와 돔, 앞마당 온천
    c=(1.9,1.75);R=.86;D=math.pi*1.06;SAG['amp']=0
    lathe('cream',(*c,0),[(R+.02,0),(R,.3),(R-.02,.72)],30)
    for i in range(24): a=i*.2618;srock(c[0]+(R+.02)*math.cos(a),c[1]+(R+.02)*math.sin(a),.08,.13,.9,('rk3','rk')[i%2],i)
    dome(c,R+.12,.66,.92,AQ,9,30);lathe('cream',(*c,1.55),[(.2,0),(.2,.12),(.24,.14)],12);dome(c,.27,1.68,.22,AQ,3,10,False);ball('yellow',(*c,1.94),.07)
    f=arch(c,R,D,.24,.72)
    for i in range(4): poly(('cream','aqua')[i%2],[f.p(-.22+.11*i,.6,.05),f.p(-.11+.11*i,.6,.05),f.p(-.11+.11*i,.32,.05),f.p(-.22+.11*i,.32,.05)],[(0,1,2,3)])
    for a in(4.55,5.1): g=Face((c[0]+(R+.03)*math.cos(a),c[1]+(R+.03)*math.sin(a),.46),(math.cos(a),math.sin(a),0),1);g.disc('log',0,0,.12,.12,-.03,.04);g.disc('glow',0,0,.08,.08,.04,.05)
    pool(.68,.98,.44,.62,14);cyl('bamboo',(1.35,.55,.58),(.92,.72,.38),.045,cap='leaf2');cyl('bamboo',(1.3,.56,0),(1.3,.56,.58),.04,cap='leaf2');cyl('water2',(.9,.73,.36),(.88,.74,.12),.03,.045,8)
    for y in(2.35,2.85): cyl('log',(.3,y,0),(.3,y,.72),.035,cap='end')
    cyl('rope',(.3,2.35,.68),(.3,2.85,.68),.015);poly('cream',[(.29,2.41,.68),(.29,2.58,.68),(.29,2.58,.3),(.29,2.41,.3)],[(0,1,2,3)]);poly('red',[(.29,2.63,.68),(.29,2.79,.68),(.29,2.79,.38),(.29,2.63,.38)],[(0,1,2,3)])
    basket(.75,2.6,1,'cream');jar(1.05,2.75,.8,'teal');bush(.14,.14,.6);tuft(1.2,.1);rock(.12,1.9,.7);bush(2.85,.5,.5)
    if lv>=2: cyl('plank',(1.75,.24,0),(1.75,.24,.32),.2,.22,12);cyl('water',(1.75,.24,.32),(1.75,.24,.325),.18);[cyl('rope',(1.75,.24,z),(1.75,.24,z+.04),.215+.04*z) for z in(.1,.22)];jar(2.12,.18,.7,'teal')
    if lv>=3:   # 작은 돔 별채 + 돌 폭포
        q=(2.5,.55);lathe('cream',(*q,0),[(.37,0),(.36,.42)],20);dome(q,.44,.4,.5,AQ,6,16);ball('yellow',(*q,.92),.05);arch(q,.36,math.pi*1.3,.12,.42,k=.03)
        for x,y,z,r in((.3,1.85,.18,.22),(.55,1.95,.4,.21),(.72,2.05,.2,.2)): srock(x,y,z,r,.95,'rk3' if z>.3 else 'rk',int(z*50))
        cyl('water2',(.55,1.8,.5),(.56,1.62,.13),.06,.09,8)
    if lv>=4:
        g=Face((c[0]-R-.1,c[1]-.18,1.12),(-1,-.18,.75),1.05)
        for i in range(7): a=.35+i*.41;g.plate(('yellow','cream')[i%2],[(0,-.2),(.36*math.cos(a-.2),-.2+.48*math.sin(a-.2)),(.36*math.cos(a+.2),-.2+.48*math.sin(a+.2))],0,.08)
        lamp(.12,.42,.7);lamp(1.1,.14,.7);totem(1.42,2.84,1.1,.1);plume(q[0],q[1],.98,5,.26)
SW=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))
def school():   # 학교: 지붕이 땅까지 내려오는 큰 삼각집. 삼각 정면이 왼쪽 앞
    SAG['amp']=0;XF.append(SW);u0,u1,v0,v1=.52,2.66,1.0,2.8;zt=.14;h=1.8;um=(u0+u1)/2;ROOF[:]=['indigo','indigo','indigo3','indigo2']
    poly('dark',[(u0+.1,v0+.3,0),(u1-.1,v0+.3,0),(um,v0+.3,zt+h-.12)],[(0,1,2)])
    for s,u in((-1,u0),(1,u1)):   # 정면 널벽 (가운데는 열림)
        for i in range(4):
            a=.52+.16*i;x=um+s*a;zz=(zt+h)*(1-a/((u1-u0)/2+.02));zz>.1 and obox(('plank','plank2')[i%2],(x,v0+.1,zz/2),(.078,0,0),(0,.03,0),(0,0,zz/2))
    cyl('log',(um-.48,v0+.06,1.02),(um+.48,v0+.06,1.02),.07,cap='end')
    for s in(-1,1): cyl('log',(um+s*.45,v0+.06,0),(um+s*.45,v0+.06,1.05),.07,cap='end')
    poly('plank2',[(um-.46,v0+.08,1.05),(um+.46,v0+.08,1.05),(um,v0+.08,zt+h-.1)],[(0,1,2)])
    gable(u0,u1,v0,v1,zt,h,over=.14,tiers=12)
    for u in(u0-.1,u1+.1): cyl('log',(u,v0-.1,zt-.12),(um,v0-.1,zt+h+.08),.065,cap='end')
    for t in(.3,.62): cyl('rope',V((u0-.1,v0-.1,zt-.12)).lerp(V((um,v0-.1,zt+h+.08)),t),V((u0-.1,v0-.1,zt-.12)).lerp(V((um,v0-.1,zt+h+.08)),t+.05),.085);cyl('rope',V((u1+.1,v0-.1,zt-.12)).lerp(V((um,v0-.1,zt+h+.08)),t),V((u1+.1,v0-.1,zt-.12)).lerp(V((um,v0-.1,zt+h+.08)),t+.05),.085)
    XF.pop()
    f=Face((v0+.02,um,1.36),(-1,0,0),1);f.disc('yellow',0,0,.19,.19,0,.05);f.disc('indigo',0,0,.13,.13,.05,.07);f.plate('cream',[(-.08,-.05),(0,-.02),(.08,-.05),(.08,.06),(0,.09),(-.08,.06)],.07,.09)   # 책 간판
    for y in(2.05,2.6): cyl('log',(.62,y,0),(.55,y,.9),.04,cap='end')
    f=Face((.54,2.32,.6),(-1,0,.12),1);f.plate('log2',[(-.36,-.25),(.36,-.25),(.36,.25),(-.36,.25)],0,.04);f.plate('slate2',[(-.3,-.19),(.3,-.19),(.3,.19),(-.3,.19)],.04,.055);f.disc('cream',-.15,.02,.075,.075,.055,.06);f.disc('slate2',-.15,.02,.05,.05,.06,.065);f.plate('cream',[(.05,-.09),(.22,-.09),(.135,.09)],.055,.06)
    for x in(.28,.66):
        for a,b in((.35,.95),(1.1,1.7)): cyl('log',(x,a,.17),(x,b,.17),.09,cap='end');[cyl('log2',(x,y,0),(x,y,.1),.07) for y in(a+.12,b-.12)]
    for x in(1.35,1.75): cyl('log',(x,.14,0),(x,.14,1.0),.05,cap='end')      # 종 걸이
    cyl('log',(1.25,.14,.98),(1.85,.14,.98),.05,cap='end');lathe('yellow',(1.55,.14,.62),[(.15,0),(.11,.08),(.09,.2),(.02,.25)]);cyl('rope',(1.55,.14,.85),(1.55,.14,.98),.015)
    basket(2.3,.12,.8,'red');bush(2.75,.12,.6,'yellow');bush(.12,2.8,.6);tuft(.12,.12);tuft(1.05,.1)
def shroom(c,s,z=0,cap=('plum',),seed=1,H=1.0):
    q=lambda L:[(r*s,h*s*H) for r,h in L];x,y=c
    lathe('cream',(x,y,z),q([(.62,0),(.6,.12),(.5,.45),(.47,.8)]),26);lathe('straw3',(x,y,z),q([(.47,.74),(.92,.82)]),30)
    lathe('plum',(x,y,z),q([(.92,.8),(1.0,.86),(1.0,.96),(.9,1.18),(.68,1.4),(.38,1.54),(0,1.6)]),30);lathe('plum2',(x,y,z),q([(.92,.79),(1.01,.84),(1.01,.89)]),30)
    random.seed(seed)
    for a,r,h,k in((3.4,.86,1.22,.15),(4.1,.93,1.08,.12),(4.75,.8,1.3,.14),(3.75,.55,1.47,.16),(2.85,.93,1.08,.11),(5.35,.94,1.06,.1),(4.6,.4,1.54,.1),(3.0,.62,1.43,.1)):
        n=V((math.cos(a)*r,math.sin(a)*r,(h-.7)*.9)).normalized();u=V((-math.sin(a),math.cos(a),0));w=n.cross(u);p=V((x,y,z))+V((math.cos(a)*r*s,math.sin(a)*r*s,h*s*H));ell('cream',p,u*k*s,w*k*s,n*.035*s,7)
def cozy_house(lv):   # 아늑한 집: 버섯집
    c=(1.08,1.08);D=math.pi*1.12;S=.88
    shroom(c,S)
    for k in range(6): cyl('stone' if k%2 else 'stone3',(1.42,1.0,1.02+.11*k),(1.42,1.0,1.14+.11*k),.13-.005*k,n=8)
    for i in range(16): a=i*.3927;srock(c[0]+.56*math.cos(a),c[1]+.56*math.sin(a),.05,.09,.85,('rk3','rk')[i%2],i)
    f=arch(c,.48,D,.17,.56,'log','plank',.05);f.disc('yellow',.09,.26,.025,.025,.02,.05);f.disc('glow',0,.42,.06,.06,.02,.035)
    g=Face((c[0]+.5*math.cos(4.55),c[1]+.5*math.sin(4.55),.42),(math.cos(4.55),math.sin(4.55),0),1);g.disc('log',0,0,.15,.15,-.03,.04);g.disc('glow',0,0,.105,.105,.04,.055);g.plate('log',[(-.012,-.1),(.012,-.1),(.012,.1),(-.012,.1)],.055,.065);g.plate('log',[(-.1,-.012),(.1,-.012),(.1,.012),(-.1,.012)],.055,.065)
    for i in range(4): ball(('pink','yellow','red')[i%3],g.p(-.12+.08*i,-.2,.1),.045,n=5)
    for i in range(3): cyl('stone',(.4-.17*i,.85-.06*i,0),(.4-.17*i,.85-.06*i,.04),.1,n=9)
    jar(.3,.42,.7);bush(1.7,.14,.6,'yellow');bush(.14,1.35,.6);tuft(.85,.1);tuft(1.88,.6)
    if lv>=2: shroom((.42,1.68),.36,0,seed=3,H=1.05);cyl('log',(.72,.2,.17),(1.15,.2,.17),.07,cap='end');[cyl('log2',(x,.2,0),(x,.2,.12),.05) for x in(.82,1.06)]
    if lv>=3:   # 갓에 난 다락창
        h=Face((c[0]-.68*S,c[1]-.52*S,1.17*S),(-.8,-.6,.12),1);h.disc('cream',0,0,.19,.19,-.18,.05);h.disc('log',0,0,.165,.165,.05,.07);h.disc('glow',0,0,.12,.12,.07,.085);h.plate('log',[(-.012,-.12),(.012,-.12),(.012,.12),(-.012,.12)],.085,.095);h.plate('log',[(-.12,-.012),(.12,-.012),(.12,.012),(-.12,.012)],.085,.095)
        for i in range(9): a=math.pi*i/8;ell('plum2',h.p(.21*math.cos(a),.02+.2*math.sin(a),.05),(.06,0,0),(0,.06,0),(0,0,.05),4)
        lamp(.13,.62,.55)
    if lv>=4:   # 꼭대기에 작은 버섯 한 층 더
        shroom((c[0]+.05,c[1]+.05),.42,1.33,seed=5,H=1.0);k=Face((c[0]+.05-.2,c[1]+.05-.1,1.5),(-1,-.35,0),1);k.disc('glow',0,0,.06,.07,0,.03)
        f.disc('red',-.05,.78,.07,.07,.1,.14);f.disc('red',.05,.78,.07,.07,.1,.14);f.plate('red',[(-.115,.76),(.115,.76),(0,.63)],.1,.14);shroom((1.78,.42),.22,0,seed=7)
def bigjar(c,R,z0,H,m='clay',band='cream'):   # 사람보다 큰 저장 항아리: 불룩한 몸통, 색 띠, 나무 뚜껑
    if z0>.12:
        for i in range(max(5,int(R*9))):
            a=6.283*(i+.5)/max(5,int(R*9));x,y=c[0]+R*.62*math.cos(a),c[1]+R*.62*math.sin(a);cyl('stone',(x,y,0),(x,y,.09),.12,.1,8);cyl('log2',(x,y,.08),(x,y,z0),.07)
        cyl('plank',(*c,z0-.02),(*c,z0+.06),R*.95,n=26)
    pf=lambda t:R*(.62+.38*math.sin(min(1,t/.62)*1.5708)) if t<.62 else R*(1-.5*((t-.62)/.38)**2)
    lathe(m,(*c,z0+.05),[(pf(k/16),H*k/16) for k in range(17)],30)
    z=z0+.05
    for t,b in((.36,band),(.7,band)): lathe(b,(*c,z),[(pf(t-.035)+.006,H*(t-.035)),(pf(t)+.02,H*t),(pf(t+.035)+.006,H*(t+.035))],30)
    n=20
    for i in range(n):   # 지그재그 무늬 띠
        a,b=i*6.283/n,(i+1)*6.283/n;P=lambda a,t:(c[0]+(pf(t)+.018)*math.cos(a),c[1]+(pf(t)+.018)*math.sin(a),z+H*t);poly('red' if m!='red' else 'teal',[P(a,.42),P(b,.42),P((a+b)/2,.64)],[(0,1,2)])
    lathe('clay2',(*c,z),[(pf(1),H-.01),(pf(1)+.07,H+.03),(pf(1)+.07,H+.1),(pf(1),H+.1)],26)
    zz=z+H+.1;cyl('plank',(*c,zz),(*c,zz+.07),pf(1)+.12,n=24);cyl('plank2',(*c,zz+.07),(*c,zz+.13),pf(1)-.02,n=22);cyl('rope',(*c,zz+.13),(*c,zz+.2),.1,n=10);ball('red',(*c,zz+.26),.09,n=6)
    return zz+.3
def warehouse(lv):   # 창고: 거대한 항아리 저장고 무리
    SAG['amp']=0;c=(1.85,1.85);R=.74 if lv<3 else .8;H=1.25 if lv<4 else 1.5;z0=.3;D=math.pi*1.12
    t=bigjar(c,R,z0,H)
    f=Face((c[0]+R*.93*math.cos(D),c[1]+R*.93*math.sin(D),z0+.42),(math.cos(D),math.sin(D),0),1);f.plate('log',[(-.24,-.34),(.24,-.34),(.24,.12),(.14,.28),(-.14,.28),(-.24,.12)],-.1,.07);f.plate('dark',[(-.17,-.34),(.17,-.34),(.17,.09),(.1,.2),(-.1,.2),(-.17,.09)],.07,.08)
    XF.append(Matrix.Translation(f.p(0,-.36,.04)));basket(0,0,.95,'yellow');XF.pop()
    for i in range(4): u=i/4;box('plank',.42+.36*u,1.36,z0*u*.9,.42+.36*(u+.3),1.78,z0*(u*.9+.22))
    for k in range(9): z=.35+(t-.75)*k/9;x=c[0]+.02*k
    for s_ in(-1,1): cyl('log',(1.42+s_*.13,.62,0),(1.62+s_*.13,1.36,t-.42),.035,cap='end')     # 옆에 기댄 사다리
    for k in range(8): a=V((1.42,.62,0)).lerp(V((1.62,1.36,t-.42)),(k+.6)/8);cyl('log2',a+V((-.15,0,0)),a+V((.15,0,0)),.025)
    for x,y,q in((.3,.35,1.1),(.62,.5,.9),(.28,.75,.75)): jar(x,y,q)
    for x,z in((2.0,0),(2.37,0),(2.18,.32)): box('plank',x-.17,.05,z+.01,x+.17,.33,z+.31);box('log2',x-.18,.04,z+.24,x+.18,.34,z+.3);box('log2',x-.18,.04,z+.02,x+.18,.34,z+.08)
    basket(2.78,.2,.9,'red');basket(.24,1.55,.9,'orange');bush(.12,1.15,.5);tuft(1.15,.1);rock(2.88,2.0,.6)
    if lv>=2: bigjar((.6,2.42),.36,.1,.72,'cream','teal')
    if lv>=3: bigjar((2.5,.78),.32,.1,.62,'teal','cream')
    if lv>=4:   # 항아리 위 짚 고깔 갓
        for i in range(6): a=i*1.047+.3;cyl('log',(c[0]+.42*math.cos(a),c[1]+.42*math.sin(a),t-.32),(c[0]+.42*math.cos(a),c[1]+.42*math.sin(a),t+.12),.04)
        cone(c,.72,t+.08,.42,4,1,seed=9);tuftop(c,t+.46,.7)
    if lv>=5:
        for y in(.98,1.66): cyl('log',(.1,y,0),(.1,y,.6),.045,cap='end')
        awning(.04,.56,.92,1.72,.6,.82,['teal','cream'],7);basket(.3,1.16,.8,'mel2')
    if lv>=6: totem(2.86,.14,1.2,.12);totem(.14,2.88,1.15,.12);lamp(.1,.1,.7);lamp(1.2,.12,.7)
    if lv>=7:
        g=Face((c[0]-R*.93,c[1]-R*.45,z0+H*.86),(-1,-.5,.25),1.05);g.disc('yellow',0,0,.24,.24,0,.08);g.disc('orange',0,0,.15,.15,.08,.11);[g.plate('yellow',[(.24*math.cos(a-.15),.24*math.sin(a-.15)),(.38*math.cos(a),.38*math.sin(a)),(.24*math.cos(a+.15),.24*math.sin(a+.15))],0,.07) for a in[i*.628 for i in range(10)]]
        plume(c[0]-.05,c[1]-.05,t+.55,7,.38);plume(.56,2.38,1.2,5,.24)
def quarry(lv):   # 채석장: 집이 아니라 계단처럼 깎인 돌벼랑
    SAG['amp']=0;random.seed(11);n=7;q=3/n
    HT=[[0,0,0,0,0,1,2],[0,0,0,0,0,1,3],[0,0,0,0,1,2,3],[0,0,0,0,1,3,4],[0,0,0,1,2,3,4],[0,1,1,2,3,4,5],[0,2,2,3,4,5,5]]   # [gx][gy] 돌단 높이
    for i in range(n):
        for j in range(n):
            h=HT[i][j]
            if not h: continue
            cx,cy=(i+.5)*q*.965+.04,(j+.5)*q*.965+.04
            for k in range(h):
                e=random.uniform(-.015,.015);m=('stone','stone3','stone2','stone')[(i*3+j*5+k*2)%4];obox(m,(cx+e,cy-e,.145+.29*k),(q*.49,.006,0),(-.006,q*.49,0),(0,0,.143))
            if random.random()<.35 and h>1: srock(cx,cy,.29*h+.03,.14,.7,'rk3',i*9+j)
    poly('sand2',[(.35,.3,.012),(1.3,.25,.012),(1.7,.9,.012),(1.2,1.7,.012),(.4,1.8,.012),(.2,1.0,.012)],[tuple(range(6))])
    for s in(-1,1): cyl('log',(1.42,1.62+s*.13,0),(1.98,1.95+s*.13,1.0),.035,cap='end')      # 사다리
    for k in range(6): a=V((1.42,1.62,0)).lerp(V((1.98,1.95,1.0)),(k+.6)/6);cyl('log2',a+V((0,-.15,0)),a+V((0,.15,0)),.025)
    box('plank',.28,.42,.14,.72,1.0,.2);[box('plank2',.28,y,.2,.72,y+.05,.38) for y in(.42,.95)];box('plank2',.28,.42,.2,.33,1.0,.38);box('plank2',.67,.42,.2,.72,1.0,.38)   # 돌수레
    for x,y,z in((.42,.6,.36),(.58,.78,.38),(.5,.7,.5)): srock(x,y,z,.13,.9,'rk3',int(x*99))
    for y in(.5,.92): cyl('log2',(.24,y,.13),(.3,y,.13),.14,n=12);cyl('log2',(.7,y,.13),(.76,y,.13),.14,n=12)
    cyl('log',(.5,.42,.2),(.5,.08,.42),.03)
    for x,y,z in((1.55,.3,0),(1.92,.3,0),(1.73,.32,.3)): blk(x,y,z,.16,.15,('stone3','stone')[int(x*10)%2])
    basket(.3,1.9,1,'stone');cyl('plank',(1.05,.32,0),(1.2,.24,.62),.03);obox('stone2',(1.21,.235,.64),(.03,.0,.01),(0,.17,.02),(0,0,.035))
    boulder(2.75,.25,.55,sd=6);tuft(.1,1.4);bush(.14,.14,.55);tuft(2.4,.1);tuft(.2,2.3)
    if lv>=2:   # 큰 나무 기중기
        cyl('log',(1.5,1.05,0),(1.5,1.05,1.95),.085,cap='end');cyl('log',(1.78,.72,1.72),(.72,1.98,2.2),.065,cap='end');cyl('log2',(1.5,1.05,1.2),(1.08,1.55,2.0),.045);cyl('rope',(1.5,1.05,1.76),(1.5,1.05,1.96),.12)
        cyl('rope',(.78,1.9,2.16),(.78,1.9,1.22),.02);blk(.78,1.9,.9,.18,.15,'stone3');cyl('rope',(.78,1.9,.9),(.78,1.9,1.22),.035);blk(1.78,.72,1.42,.12,.11,'stone2')
    if lv>=3:   # 벼랑에 걸친 나무 발판
        for y in(.35,1.05): cyl('log',(2.3,y,0),(2.3,y,1.25),.055,cap='end');cyl('log',(2.85,y,0),(2.85,y,1.25),.055,cap='end')
        [box(('plank','plank2')[k%2],2.22,.28+.14*k,1.18,2.92,.41+.14*k,1.25) for k in range(6)]
        for y in(.3,1.1): cyl('log2',(2.24,y,1.25),(2.24,y,1.5),.03)
        cyl('rope',(2.24,.3,1.46),(2.24,1.1,1.46),.018);jar(2.55,.55,.7);totem(.2,2.8,1.2,.12)
    if lv>=4:
        g=Face((1.5,2.2,1.45),(-1,-.3,.25),1.15);cyl('log',g.p(0,-.4,.05),g.p(0,.36,.05),.045);g.plate('yellow',[(-.42,.12),(-.2,.36),(0,.42),(.2,.36),(.42,.12),(.18,.24),(0,.27),(-.18,.24)],.05,.14)
        lamp(.12,1.15,.7);lamp(1.3,.12,.7);totem(2.86,.14,1.15,.11);plume(1.5,1.05,2.0,7,.38)
def lumber_mill(lv):   # 제재소: 벽 없이 한쪽으로 기운 널지붕 + 커다란 둥근 돌톱
    SAG['amp']=0;x0,x1,y0,y1=1.35,2.82,.3,2.8;Z=lambda y:.82+(y-y0)*.36
    for x in(x0,x1):
        for y in(y0,(y0+y1)/2,y1): post(x,y,0,Z(y)-.02,.085,x==x0)
        cyl('log',(x,y0-.18,Z(y0-.18)),(x,y1+.18,Z(y1+.18)),.07,cap='end')
    for j in range(9):   # 널지붕: 굵은 판자를 엇갈려
        a=y0-.25+(y1-y0+.5)*j/9;b=a+(y1-y0+.5)/9+.07;e=random.uniform(-.05,.05);poly(('plank','end','plank','twig')[(j*3)%4],[(x0-.24+e,a,Z(a)+.1),(x1+.14+e,a,Z(a)+.1),(x1+.14+e,b,Z(b)+.13),(x0-.24+e,b,Z(b)+.13),(x0-.24+e,a,Z(a)+.02),(x1+.14+e,a,Z(a)+.02),(x0-.24+e,b,Z(b)+.02)],[(0,1,2,3),(4,5,1,0),(4,0,3,6)])
    for y in(.8,2.3): cyl('log',(x0-.2,y,Z(y)+.17),(x1+.1,y,Z(y)+.17),.045,cap='end')
    for y in(1.15,1.75): srock(2.1,y,Z(y)+.17,.12,.8,'rk3',int(y*20))
    logwall((x0+.15,y0,0),(x1,y0,0),0,.5,.075)
    # 톱질대: 통나무와 큰 둥근 톱
    for y in(.75,1.95): [cyl('log2',(.72+s*.17,y,0),(.72-s*.1,y,.46),.045) for s in(-1,1)]
    cyl('log',(.72,.5,.52),(.72,2.2,.52),.15,cap='end')
    def saw(c,R,m,n=16):
        g=Face(c,(0,-1,0),1);g.plate(m,[((R if i%2 else R*.84)*math.cos(i*3.1416/n),(R if i%2 else R*.84)*math.sin(i*3.1416/n)) for i in range(2*n)],-.03,.03);g.disc('stone2',0,0,R*.32,R*.32,.03,.05);g.disc('log',0,0,R*.14,R*.14,.05,.09)
    saw((.74,1.3,.86),.5,'slate3')
    cyl('log',(1.2,1.3,0),(1.2,1.3,1.0),.05);cyl('log',(1.24,1.3,.88),(.7,1.3,.88),.04)
    for r,row in enumerate((4,3,2)):
        for i in range(row): x=1.75+.22*(i+r*.5);cyl('log',(x,.02,.1+.18*r),(x,.18,.1+.18*r),.1,cap='end')
    for i,(x,z) in enumerate(((.16,.11),(.4,.11),(.28,.3))): cyl('log',(x,2.32,z),(x,2.95,z),.11,cap='end')
    for i in range(4+2*(lv>1)): box('plank' if i%2 else 'end',.14,.12,.02+.055*i,.42,.95,.065+.055*i)
    bush(2.78,.1,.6,'yellow');bush(.12,1.55,.55);tuft(1.2,.08);rock(1.5,.12,.6)
    if lv>=2:   # 통나무 드는 기중기
        cyl('log',(1.0,2.62,0),(1.0,2.62,1.95),.08,cap='end');cyl('log',(1.2,2.82,1.85),(.3,1.95,2.1),.055,cap='end');cyl('log2',(1.0,2.62,1.3),(.62,2.25,2.0),.04);cyl('rope',(.36,2.0,2.08),(.36,2.0,1.3),.018);cyl('log',(.36,1.6,1.2),(.36,2.4,1.2),.12,cap='end');cyl('rope',(.36,1.92,1.2),(.36,2.08,1.2),.135)
    if lv>=3:   # 지붕 위 작은 다락 + 장승
        a,b=1.75,2.35;zz=Z(b)+.1;box('log2',1.7,1.95,Z(1.95)+.05,2.5,2.55,zz+.5);box('dark',1.66,2.1,zz+.1,1.71,2.4,zz+.38)
        poly('plank',[(1.52,1.8,zz+.42),(2.66,1.8,zz+.42),(2.66,2.72,zz+.72),(1.52,2.72,zz+.72)],[(0,1,2,3)]);poly('end',[(1.52,1.8,zz+.36),(2.66,1.8,zz+.36),(2.66,1.8,zz+.43),(1.52,1.8,zz+.43)],[(0,1,2,3)]);totem(2.86,2.0,1.0,.1) if 0 else totem(1.12,.14,1.15,.11)
    if lv>=4:
        saw((2.1,1.0,Z(1.0)+.6),.42,'yellow',12);cyl('log',(2.1,1.04,Z(1.0)),(2.1,1.04,Z(1.0)+.55),.05);lamp(.6,.12,.7);plume(1.32,.1,Z(.1)+.2,7,.38)
def house(lv):   # 집: ㄱ자로 붙은 두 채. 앞채의 삼각 정면이 왼쪽 앞을 봄
    ROOF[:]=['terra','shing','terra2','shing'];BAND[0]='red';SAG['amp']=0;zt=.8
    # 뒤채: 용마루가 왼쪽 뒤로
    x0,x1,y0,y1=1.0,1.84,.26,1.78
    logwall((x0,y0,0),(x1,y0,0),0,zt,.07);logwall((x0,y0,0),(x0,y1,0),0,zt,.07);stones((x0,y0-.05,0),(x1,y0-.05,0),.09)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+.6)],[(0,1,2)]);gable(x0,x1,y0,y1,zt,.62,over=.15,tiers=6)
    # 앞채: 직각으로 붙음 (삼각 정면 = 왼쪽 앞)
    up=.38 if lv>=4 else 0;XF.append(SW);u0,u1,v0,v1=.82,1.6,.36,1.25;zz=zt-.06+up
    logwall((u0,v0,0),(u1,v0,0),0,zz,.07);logwall((u0,v0,0),(u0,v1,0),0,zz,.07);UM=(u0+u1)/2
    poly('plank2',[(u0,v0,zz),(u1,v0,zz),(UM,v0,zz+.6)],[(0,1,2)]);gable(u0,u1,v0,v1+.25,zz,.62,over=.15,tiers=6,band=None)
    for u in(u0,u1): post(u,v0-.01,0,zz,.075)
    XF.pop()
    f=Face((v0-.1,UM,0),(-1,0,0),1);f.plate('log',[(-.2,0),(.2,0),(.2,.62),(-.2,.62)],0,.04);f.plate('plank',[(-.14,0),(.14,0),(.14,.55),(-.14,.55)],.04,.06);f.disc('yellow',.08,.28,.025,.025,.06,.09)
    g=Face((v0-.06,UM,zz+.2),(-1,0,0),1);g.disc('log',0,0,.14,.14,0,.05);g.disc('glow',0,0,.095,.095,.05,.065)
    f=Face((1.45,y0-.1,.46),(0,-1,0),1);f.plate('plank',[(-.18,-.15),(.18,-.15),(.18,.15),(-.18,.15)],0,.04);f.plate('glow',[(-.12,-.1),(.12,-.1),(.12,.1),(-.12,.1)],.04,.05);f.plate('plank',[(-.013,-.1),(.013,-.1),(.013,.1),(-.013,.1)],.05,.06);[f.plate('red',[(q*.19,-.14),(q*.3,-.14),(q*.3,.14),(q*.19,.14)],0,.05) for q in(-1,1)]
    for k in range(6): cyl('stone' if k%2 else 'stone3',(1.5,.72,zt+.3+.11*k),(1.5,.72,zt+.42+.11*k),.12-.005*k,n=8)
    for i in range(2): cyl('stone',(.16-.0*i,1.21-.0*i,0),(.16,1.21,.04),.12,n=9)
    jar(.72,.3,.8);bush(.55,.62,.55,'yellow');bush(.14,1.75,.6);tuft(.9,.1);tuft(1.9,.1)
    if lv>=2: [cyl('log',(x,.02,z),(x,.16,z),.065,cap='end') for x,z in((1.12,.07),(1.26,.07),(1.4,.07),(1.19,.18),(1.33,.18))];jar(.45,.35,.6,'clay2')
    if lv>=3:   # 마당 울타리와 텃밭
        fence([(.1,.1),(.98,.1)],.26);fence([(.1,.1),(.1,.8)],.26);[ball(('orange','mel2')[i%2],(.28+.18*(i%3),.42+.16*(i//3),.06),.07,n=6) for i in range(5)]
        slope((.12,1.62,.6),(.12,.8,.6),(v0-.02,1.62,.76),(v0-.02,.8,.76),2,band=None,seed=6);[cyl('log',(.14,y,0),(.14,y,.62),.04,cap='end') for y in(.84,1.58)]
    if lv>=4: box('plank',v0-.2,.86,.86,v0-.02,1.56,.92);[cyl('log2',(v0-.18,y,.92),(v0-.18,y,1.1),.025) for y in(.88,1.04,1.21,1.38,1.54)];cyl('log',(v0-.18,.84,1.1),(v0-.18,1.58,1.1),.03);lamp(.12,.95,.0) if 0 else None;totem(1.88,.16,.95,.09)
    if lv>=5:
        plume(v0-.1,UM,zz+.72,7,.32);plume(XM,y0-.1,zt+.72,5,.3);[ball(('pink','yellow')[i%2],(v0-.2,.9+.12*i,.98),.05,n=5) for i in range(6)];lamp(.92,.14,.55)
def theater():   # 극장: 조개처럼 펼쳐진 둥근 무대 지붕
    SAG['amp']=0;zs=.3;xf,Y,R,L=1.2,1.5,1.2,1.5;K=11;M=6
    P=lambda t,q,o=0:(xf+(L+o)*math.sin(q*1.5708),Y+(R+o)*math.cos(t)*math.cos(q*1.5708),zs+(R+.12+o)*math.sin(t)*math.cos(q*1.5708))
    for i in range(K):
        a,b=math.pi*i/K,math.pi*(i+1)/K
        for j in range(M):
            u,v=j/M,(j+1)/M;poly(('curtain','cream')[i%2],[P(a,u,.07),P(b,u,.07),P(b,v,.07),P(a,v,.07)],[(0,1,2,3)]);poly('curtain2',[P(a,u),P(b,u),P(b,v),P(a,v)],[(0,1,2,3)])
        cyl('log',V(P(a,0,.05)),V(P(b,0,.05)),.09,n=8)
        for j in range(M): cyl('yellow',V(P(a,j/M,.08)),V(P(a,(j+1)/M,.08)),.028,n=5)
        ell(('yellow','teal')[i%2],V(P((a+b)/2,0,.1))+V((-.08,0,0)),(.03,0,0),(0,.08,0),(0,0,.08),5)
    pts=[(xf-.05,Y-R,0),(xf-.05,Y+R,0)]+[(xf+L*math.sin(k*math.pi/10),Y+R*math.cos(k*math.pi/10),0) for k in range(1,10)]
    poly('plank',[(x,y,zs) for x,y,_ in pts],[tuple(range(len(pts)))]);n=len(pts);poly('log2',[(x,y,0) for x,y,_ in pts]+[(x,y,zs) for x,y,_ in pts],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    for i in range(12): y=Y-R+2*R*(i+.5)/12;box(('plank','plank2')[i%2],xf-.1,y-.095,zs-.02,xf+.55,y+.095,zs+.015)
    cyl('log',(xf-.08,Y-R-.05,zs*.6),(xf-.08,Y+R+.05,zs*.6),.13,cap='end')
    for i in range(2): box('plank',xf-.36-.17*i,1.15,0,xf-.2-.17*i,1.85,.22-.11*i)
    mask((xf-.22,Y,zs+R+.12),(-1,0,.15),.85);cyl('log2',(xf+.45,Y,zs),(xf+.45,Y,zs+.3),.2,.24,14,cap='cream');jar(xf+.3,.75,.8,'yellow');jar(xf+.3,2.25,.8,'teal')
    for x in(.24,.62):
        for a,b in((.35,1.05),(1.95,2.65)): cyl('log',(x,a,.17),(x,b,.17),.09,cap='end');[cyl('log2',(x,y,0),(x,y,.1),.07) for y in(a+.12,b-.12)]
    totem(.98,.14,1.15,.12);totem(.98,2.86,1.15,.12);bush(2.5,.12,.6);tuft(2.0,.08);rock(1.5,.1,.6);bush(.12,1.5,.5)
def gem(x,y,z,s=.1,m='purp'): lathe(m,(x,y,z),[(0,0),(s*.6,s*.5),(s,s*1.4),(s*.75,s*2.4),(0,s*3.4)],6)
def shaman_shop(lv):   # 주술사 상점: 1레벨 천막(build.py) 그대로 두고 덧붙임
    B.shaman()
    if lv>=2:   # 보라 수정 무더기
        for x,y,q in((1.42,.14,.11),(1.56,.2,.08),(1.3,.1,.07),(.16,1.2,.09)): gem(x,y,0,q,('purp','aqua3','purp2')[int(x*10)%3])
        cyl('log',(.62,1.72,0),(.62,1.72,.9),.04,cap='end');cyl('log',(.62,1.5,.86),(.62,1.94,.86),.035,cap='end')
        for y,m in((1.56,'teal'),(1.72,'yellow'),(1.88,'pink')): cyl('rope',(.62,y,.86),(.62,y,.72),.012);lathe(m,(.62,y,.56),[(0,0),(.05,.03),(.055,.1),(.02,.15)])
    if lv>=3:   # 작은 천막 하나 더
        tent((1.62,.66),.36,0,.95,['plum','plum2','plum','plum2'],10,.05,.07);cyl('yellow',(1.62,.66,.86),(1.62,.66,.93),.07)
        for x,y in((.12,.75),(1.12,.12)): cyl('bone',(x,y,0),(x,y,.55),.035);skull((x,y,.62),(-1,-1,.2),.5)
    if lv>=4:   # 천막 꼭대기에 떠 있는 큰 수정과 뿔
        c=(1.05,1.05);gem(c[0],c[1],2.0,.15,'aqua3')
        for q in(-1,1): cyl('bone',(c[0]+q*.08,c[1]-q*.08,1.72),(c[0]+q*.34,c[1]-q*.34,1.95),.06,.045,8);cyl('bone',(c[0]+q*.34,c[1]-q*.34,1.95),(c[0]+q*.32,c[1]-q*.32,2.28),.045,.012,8)
        plume(.5,1.0,1.18,5,.24);lamp(.1,1.62,.6)
def altar():   # 사랑의 제단: 둥근 돌단 + 꽃 아치
    c=(1.0,1.0)
    for r,z in((.86,0),(.68,.12),(.5,.24)): cyl('stone' if z!=.12 else 'stone3',(*c,z),(*c,z+.12),r,n=22)
    q=V((.707,-.707,0));P=[V((1.12,1.12,.34))+q*(.46*math.cos(a))+V((0,0,.55+.62*math.sin(a))) for a in[math.pi*i/14 for i in range(15)]]
    for s in(-1,1): e=V((1.12,1.12,.34))+q*.46*s;cyl('log',e,e+V((0,0,.56)),.055)
    for a,b in zip(P,P[1:]): cyl('leaf2',a,b,.075)
    random.seed(3)
    for i,p in enumerate(P+[V((1.12,1.12,.4+.12*k))+q*.46*s for s in(-1,1) for k in range(5)]):
        for k in range(2): ball(('pink','white','red','pink')[(i+k)%4],p+V((-.06+random.uniform(-.05,.05),-.06+random.uniform(-.05,.05),random.uniform(-.05,.05))),.07,n=5)
    cyl('block',(.85,.85,.36),(.85,.85,.62),.15,.12,12);cyl('block2',(.85,.85,.62),(.85,.85,.68),.2,n=12);f=Face((.7,.7,.92),(-1,-1,0),1.1);[f.disc('red',s*.07,.04,.09,.09,0,.07) for s in(-1,1)];f.plate('red',[(-.155,.02),(.155,.02),(0,-.17)],0,.07)
    for x,y in((.2,.75),(.75,.2)): lamp(x,y,.5)
    for x,y in((.16,1.5),(1.5,.16),(.3,.3)): bush(x,y,.65,('pink','red','yellow')[int(x*3)%3])
def hermit():   # 은둔자의 집: 속 빈 큰 나무 밑동 + 이끼 지붕 + 부엉이
    c=(1.05,1.05);R=.6;D=math.pi*1.13
    vs=[];n=30
    for z,r in((0,R+.2),(.12,R+.08),(.5,R),(1.05,R-.03)): vs.append([(c[0]+(r+.05*math.sin(5*a)+.03*math.sin(11*a))*math.cos(a),c[1]+(r+.05*math.sin(5*a)+.03*math.sin(11*a))*math.sin(a),z) for a in[6.283*i/n for i in range(n)]])
    for j in range(3): poly('bark',vs[j]+vs[j+1],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    for i in range(0,n,2): cyl('bark2',vs[0][i],vs[1][i],.05,.035,6);cyl('bark2',vs[1][i],vs[3][i],.035,.03,6)
    f=Face((c[0]+(R+.06)*math.cos(D),c[1]+(R+.06)*math.sin(D),.38),(math.cos(D),math.sin(D),0),1);f.plate('log',[(-.3,-.38),(.3,-.38),(.3,.06),(.16,.34),(-.16,.34),(-.3,.06)],-.06,.05);f.plate('dark',[(-.22,-.38),(.22,-.38),(.22,.04),(.11,.25),(-.11,.25),(-.22,.04)],.05,.07)
    f=Face((c[0]+.68*math.cos(4.6),c[1]+.68*math.sin(4.6),.62),(math.cos(4.6),math.sin(4.6),0),1);f.disc('log',0,0,.16,.16,-.04,.04);f.disc('glow',0,0,.11,.11,.04,.055)
    ROOF[:]=['palm','palm','palm3','palm2'];cone(c,.84,.98,.5,5,None,r1=.36);cone(c,.52,1.38,.55,4,None,seed=5);tuftop(c,1.9,.8)
    cyl('log',(.28,1.62,0),(.28,1.62,.95),.04);cyl('log',(.28,1.4,.93),(.28,1.84,.93),.035,cap='end');ell('hide2',(.28,1.58,1.12),(.1,0,0),(0,.11,0),(0,0,.17),7);ell('hide',(.2,1.58,1.09),(.04,0,0),(0,.07,0),(0,0,.1),6)
    f=Face((.17,1.58,1.2),(-1,-.3,0),1);[f.disc('white',s*.05,0,.045,.045,0,.02) or f.disc('black',s*.05,0,.02,.02,.02,.03) for s in(-1,1)];f.plate('yellow',[(-.02,-.03),(.02,-.03),(0,-.08)],.02,.05)
    pot(.38,.35,.7,.04,'leaf');jar(1.5,.16,.7,'teal');jar(1.72,.2,.55);bush(1.86,.6,.6);bush(.12,1.1,.5,'yellow');tuft(1.2,.1);[cyl('cream',(x,y,0),(x,y,.1),.03) or ball('red',(x,y,.12),.07,.7,6) for x,y in((.75,.12),(.88,.18))]
def henge(done):   # 스톤헨지: 3x3 칸, 둥글게 선 돌문 다섯
    C=V((1.5,1.5,0))
    def st(p,t,w,d,h,m,tilt=0): obox(m,V(p)+V((tilt*.2,0,h/2)),t*w,V((-t.y,t.x,0))*d,V((tilt,0,1)).normalized()*h/2)
    for k,a in enumerate((.785,2.05,-.47,3.1,-1.53)):
        o=V((math.cos(a),math.sin(a),0));t=V((-o.y,o.x,0));p=C+o*(1.02 if k<3 else .98);h=1.35 if k<3 else .95
        ok=done or k in(0,2)
        for s in(-1,1):
            q=p+t*.27*s
            if ok or (s>0 and k!=4): st(q,t,.13,.11,h,('rk3','rk')[(k+(s>0))%2],0 if done else .06*s)
            else: st(q,t,.14,.12,.38,'rk')
        if ok: obox('rk3',p+V((0,0,h+.1)),t*.46,o*.13,V((0,0,.1)))
        else: obox('rk3',p-o*.3+V((0,0,.12)),t*.4+o*.12,o*.12,V((0,0,.1)))
        if done: f=Face(p-o*.12+t*.27+V((0,0,h*.55)),-o,1);f.disc('rune',0,.1,.05,.05,0,.02);f.plate('rune',[(-.02,-.2),(.02,-.2),(.02,.02),(-.02,.02)],0,.02)
    if done:
        for r,z,m in((.42,0,'stone3'),(.3,.1,'block')): cyl(m,C+V((0,0,z)),C+V((0,0,z+.1)),r,n=18)
        cyl('rune',C+V((0,0,.2)),C+V((0,0,.215)),.2,n=18);lathe('rune',(1.5,1.5,.24),[(0,0),(.13,.16),(.09,.4),(0,.52)],6)
        for x,y in((.35,1.05),(1.05,.35)): lamp(x,y,.55)
        bush(.2,2.5,.6);bush(2.5,.2,.6,'yellow')
    else:
        for i,(x,y) in enumerate(((1.4,1.5),(.7,.6),(.3,1.6),(2.2,.35),(1.7,1.1),(1.1,2.0))): bush(x,y,.6+.1*(i%3),('leaf','leaf','pink')[i%3]);tuft(x+.25,y-.15,1.3)
        boulder(.5,.35,.7,sd=3);boulder(1.15,.95,.5,sd=5);boulder(.2,2.6,.5,sd=8)
    tuft(.3,.4);tuft(2.8,.5);tuft(.15,2.1);rock(1.5,.15,.7)
def raft(done):   # 뗏목: 바닥 없음(물 위). 길이 방향 y
    SAG['z']=9;L=9 if done else 5
    for i in range(L): x=.5+.24*i+(0 if done else .06*(i%2));e=.07*math.sin(i*2.3);cyl(('log','plank')[i%2],(x,.25+e,.13),(x,2.75+e if done or i%2 else 1.9,.13),.125,cap='end')
    if done:
        for y in(.6,1.5,2.4): cyl('log2',(.36,y,.28),(2.56,y,.28),.055,cap='end');[cyl('rope',(.5+.48*i,y-.06,.27),(.5+.48*i,y+.06,.27),.075) for i in range(5)]
        cyl('log',(1.46,1.6,.2),(1.46,1.6,2.35),.07,cap='end');cyl('log',(1.42,.75,2.1),(1.42,2.45,2.1),.05,cap='end');cyl('log',(1.42,.85,.85),(1.42,2.35,.85),.045,cap='end')
        for j in range(6):
            z0,z1=2.08-.2*j,2.08-.2*(j+1);b=lambda k:.22*math.sin(math.pi*k/6);y=lambda k:(.82+.02*k,2.38-.02*k)
            poly(('cream','cream','red','cream','cream','cream')[j],[(1.38-b(j),y(j)[0],z0),(1.38-b(j),y(j)[1],z0),(1.38-b(j+1),y(j+1)[1],z1),(1.38-b(j+1),y(j+1)[0],z1)],[(0,1,2,3)])
        f=Face((1.13,1.6,1.35),(-1,0,0),1);f.disc('orange',0,0,.26,.26,.0,.02);f.disc('yellow',0,0,.17,.17,.02,.04)
        ROOF[:]=['straw','straw','straw3','straw2'];box('log2',1.85,1.0,.3,2.45,2.0,.75);slope((1.7,2.12,.72),(1.7,.88,.72),(2.2,2.12,1.12),(2.2,.88,1.12),3,band=None);slope((2.62,.88,.72),(2.62,2.12,.72),(2.2,.88,1.12),(2.2,2.12,1.12),3,band=None)
        for x,y in((.8,.5),(1.15,.45)): box('plank',x-.15,y-.15,.27,x+.15,y+.15,.55)
        jar(.75,2.45,1.0);basket(1.05,2.5,1,'orange');cyl('rope',(.75,1.0,.27),(.75,1.0,.36),.16,n=12);cyl('plank',(.42,.3,.4),(.42,2.0,.62),.03);lamp(2.45,.42,.85)
    else:
        for p,q in(((1.9,.5,.12),(2.75,1.2,.12)),((1.8,1.7,.12),(2.5,2.6,.12)),((.3,2.3,.12),(1.2,2.75,.12))): cyl('log',p,q,.12,cap='end')
        cyl('log2',(.4,.7,.28),(1.75,.7,.28),.05,cap='end');cyl('log',(1.0,1.2,.2),(1.35,1.45,1.05),.065,cap='end');poly('cream',[(.6,1.3,.27),(1.3,1.15,.29),(1.45,1.8,.28),(.95,1.65,.3),(.7,1.95,.27)],[(0,1,2,3,4)]);cyl('rope',(1.55,.45,.24),(1.55,.45,.32),.17,n=12);basket(2.2,.45,.9,'grass')
def column():
    C=.5;cyl('block2',(C,C,0),(C,C,.1),.36,n=20);cyl('block',(C,C,.1),(C,C,.2),.28,n=20);cyl('block',(C,C,.2),(C,C,1.0),.2,.175,16)
    for i in range(9): a=i*.698;cyl('block2',(C+.195*math.cos(a),C+.195*math.sin(a),.2),(C+.172*math.cos(a),C+.172*math.sin(a),1.0),.018,n=5)
    cyl('red',(C,C,.55),(C,C,.64),.225,n=18);cyl('teal',(C,C,.64),(C,C,.68),.225,n=18);cyl('block',(C,C,1.0),(C,C,1.08),.25,n=20);obox('block2',(C,C,1.14),(.28,0,0),(0,.28,0),(0,0,.06));tuft(.12,.6,.7);tuft(.75,.1,.7)
def idol():
    C=.5;cyl('stone2',(C,C,0),(C,C,.12),.34,n=10);cyl('stone',(C,C,.12),(C,C,.95),.27,.22,12);cyl('stone2',(C,C,.95),(C,C,1.05),.28,n=10)
    f=Face((.33,.33,.6),(-1,-1,0),1);f.plate('stone3',[(-.22,.2),(.22,.2),(.2,.1),(-.2,.1)],.0,.1);[f.disc('glow',s*.1,.04,.055,.045,.02,.06) for s in(-1,1)];f.plate('stone3',[(-.05,.1),(.05,.1),(.075,-.12),(-.075,-.12)],0,.12);f.plate('dark',[(-.13,-.2),(.13,-.2),(.13,-.27),(-.13,-.27)],0,.06)
    for s in(-1,1): f.plate('teal',[(s*.24,.1),(s*.3,.1),(s*.3,-.1),(s*.24,-.1)],-.1,.03)
    plume(.45,.45,1.05,5,.26);ball('pink',(.2,.62,.1),.05,n=5);tuft(.7,.1,.7)
def brazier():
    C=.5
    for a in(3.9,1.8,6.0): cyl('log',(C+.3*math.cos(a),C+.3*math.sin(a),0),(C+.12*math.cos(a),C+.12*math.sin(a),.55),.045,cap='end')
    lathe('stone2',(C,C,.48),[(.05,0),(.22,.06),(.32,.2),(.33,.26),(.27,.26),(.2,.18)],18);cyl('red',(C,C,.66),(C,C,.71),.335,n=18)
    for i in range(6): a=i*1.05;ball('dark',(C+.14*math.cos(a),C+.14*math.sin(a),.7),.07,n=5)
    for i,(dx,dy,h,r,m) in enumerate(((0,0,.5,.15,'orange'),(-.12,.05,.34,.1,'orange'),(.1,-.08,.36,.1,'orange'),(-.05,-.07,.34,.08,'yellow'))): lathe(m,(C+dx,C+dy,.72),[(0,0),(r,.08),(r*.7,h*.5),(0,h)],8)
def bloom():
    C=.625;cyl('log2',(C,C,0),(C+.02,C,.5),.1,.07,9)
    for a in(.5,2.6,4.6): cyl('log2',(C,C,.4),(C+.22*math.cos(a),C+.22*math.sin(a),.72),.05,.03,7)
    for x,y,z,r in((0,0,1.0,.36),(-.2,.05,.82,.27),(.12,-.2,.84,.27)): leafy((C+x,C+y,z),r,.85,150,('pink','pink','white','plum3'),int(z*20),None,0)
def drumhouse(done):   # 음악가의 집: 커다란 북 모양 몸통 + 둥글게 부푼 가죽 지붕 + 소라 나팔 굴뚝. done=0 은 불탄 모습
    SAG['amp']=0;c=(1.75,1.75);R=.98;H=1.12;z0=.14;D=math.pi*1.13;PAL_=('clay','red','cream') if done else ('bark2','black','bark')
    for i in range(12): a=6.283*i/12;ell('stone' if i%2 else 'stone3',(c[0]+(R+.04)*math.cos(a),c[1]+(R+.04)*math.sin(a),.07),(.2,0,0),(0,.2,0),(0,0,.11),5)
    def P(a,z,e=0):
        t=(z-z0)/H;r=R*(1-.13*math.sin(math.pi*t))+e;return (c[0]+r*math.cos(a),c[1]+r*math.sin(a),z)
    n=48;rng=random.Random(4)
    top=[z0+H if done else z0+H*(.42+.5*abs(math.sin(i*6.283/n*1.5+.9))+.12*rng.random()) for i in range(n)]
    for i in range(n):
        a,b=i*6.283/n,(i+1)*6.283/n
        for k in range(6):
            t0,t1=k/6,(k+1)/6;za=z0+(top[i]-z0)*t0;zb=z0+(top[i]-z0)*t1;m=PAL_[0] if (i//2)%2 else ('clay2' if done else 'black')
            poly(m,[P(a,za),P(b,za),P(b,zb),P(a,zb),P(a,za,-.08),P(a,zb,-.08)],[(0,1,2,3),(0,3,5,4)])
    if done:
        for q0,q1,m in((.0,.15,'red'),(.85,1,'red')):
            for i in range(n): a,b=i*6.283/n,(i+1)*6.283/n;poly(m,[P(a,z0+H*q0,.05),P(b,z0+H*q0,.05),P(b,z0+H*q1,.05),P(a,z0+H*q1,.05)],[(0,1,2,3)])
        for i in range(14):   # 북 줄: V 자로 당긴 밧줄
            a=i*6.283/14;cyl('cream',P(a,z0+H*.15,.06),P(a+.224,z0+H*.86,.06),.026);cyl('cream',P(a+.224,z0+H*.86,.06),P(a+.449,z0+H*.15,.06),.026)
        lathe('hide2',(*c,z0+H),[(R+.03,-.06),(R+.13,0),(R+.13,.09),(R+.02,.13)],40)
        lathe('cream',(*c,z0+H+.1),[((R+.04)*math.cos(t),.44*math.sin(t)) for t in[k*1.5708/8 for k in range(9)]],36)
        lathe('red',(*c,z0+H+.1),[((R+.05)*math.cos(t),.45*math.sin(t)+.01) for t in(.55,.66)],36);lathe('teal',(*c,z0+H+.1),[((R+.05)*math.cos(t),.45*math.sin(t)+.01) for t in(.78,.85)],36)
        pts=[(2.0,1.75,1.55),(2.03,1.72,2.0),(1.96,1.8,2.26),(1.78,1.98,2.4)];rs=(.09,.1,.13,.19,.33)   # 나팔 굴뚝
        for i in range(3): cyl('yellow',pts[i],pts[i+1],rs[i],rs[i+1],12);ball('yellow',pts[i+1],rs[i+1],1,8)
        cyl('yellow',pts[3],(1.38,2.2,2.5),rs[3],rs[4],14);cyl('dark',(1.40,2.19,2.495),(1.36,2.21,2.505),.27,.27,14)
    else:
        for a,l in((.4,1.0),(1.5,.8),(2.6,.9),(5.5,.7)): q=P(a,z0+.3,-.2);cyl('black',q,(c[0]+.1*math.cos(a+1),c[1]+.1*math.sin(a+1),z0+H*l+.35),.06,cap='dark')
        poly('hide2',[(1.3,1.5,.75),(2.2,1.2,.95),(2.55,1.9,.7),(1.9,2.4,.9),(1.75,1.8,.5)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
        for x,y,a in((.45,.75,.5),(.7,.42,2.2),(2.55,.35,.2)): cyl('black',(x,y,.07),(x+.55*math.cos(a),y+.55*math.sin(a),.09),.065,cap='dark')
    f=Face((c[0]+(R-.02)*math.cos(D),c[1]+(R-.02)*math.sin(D),.5),(math.cos(D),math.sin(D),0),1)
    f.plate('log' if done else 'black',[(-.33,-.42),(.33,-.42),(.33,.12),(.19,.36),(-.19,.36),(-.33,.12)],-.08,.09);f.plate('dark',[(-.24,-.42),(.24,-.42),(.24,.08),(.13,.26),(-.13,.26),(-.24,.08)],.09,.11)
    if done:
        f=Face((c[0]+(R-.05)*math.cos(4.55),c[1]+(R-.05)*math.sin(4.55),.74),(math.cos(4.55),math.sin(4.55),0),1);f.disc('log',0,0,.2,.2,-.04,.07);f.disc('glow',0,0,.14,.14,.07,.09)
        # 마당의 하프와 작은 북
        cyl('log2',(.28,1.05,.05),(.28,1.62,.05),.05,cap='end');cyl('log2',(.28,1.05,.05),(.28,1.0,.95),.05);cyl('log2',(.28,1.0,.95),(.28,1.42,.8),.045);cyl('log2',(.28,1.42,.8),(.28,1.68,.95),.045);cyl('log2',(.28,1.62,.05),(.28,1.68,.95),.035)
        for k in range(5): cyl('cream',(.28,1.14+.1*k,.09),(.28,1.12+.1*k,.88-.02*k),.013)
        cyl('red',(.72,.45,0),(.72,.45,.3),.2,.2,14);cyl('cream',(.72,.45,.3),(.72,.45,.34),.21,.21,14)
        for i in range(3): cyl('log',(1.5+.02*i,.22+.14*(i%2),.07+.12*(i//2)),(2.2,.22+.14*(i%2),.07+.12*(i//2)),.07,cap='end')
        lamp(1.1,.18);jar(2.62,.42,.8,'teal');bush(.2,2.5,.7)
    else: jar(.35,1.5,.7);rock(2.7,.7,.9);rock(.3,2.3,1.0);tuft(1.2,.15)
def harbor(lv):   # 비행선 선착장: 높은 나무 승강장 + 계류 기둥 + 큰 밧줄 도르래 + 돛천 지붕 매표소 (비행선은 따로 그림)
    SAG['amp']=0;x0,x1,y0,y1,zt=1.15,2.8,1.15,2.8,.62
    for x in(x0+.08,(x0+x1)/2,x1-.08):
        for y in(y0+.08,(y0+y1)/2,y1-.08): cyl('log',(x,y,0),(x,y,zt),.07)
    for a,b in((x0,(x0+x1)/2),((x0+x1)/2,x1)): cyl('log2',(a+.08,y0+.03,.08),(b-.08,y0+.03,zt-.08),.035);cyl('log2',(x0+.03,a+.08,.08),(x0+.03,b-.08,zt-.08),.035)
    for i in range(9): a=y0-.06+(y1-y0+.12)*i/9;box(('plank','plank2','plank')[i%3],x0-.1,a,zt,x1+.1,a+(y1-y0+.12)/9-.012,zt+.08)
    z=zt+.08
    for i in range(20): a=6.283*i/20;b=a+.314;poly('red' if i%2 else 'cream',[(1.98+r*math.cos(q),1.98+r*math.sin(q),z+.035) for r,q in((.42,a),(.42,b),(.54,b),(.54,a))],[(0,1,2,3)])   # 착륙 표시 고리
    for i in range(5): u=i/5;box('plank',.42+.66*u,1.62,zt*u,.42+.66*(u+.24),2.28,zt*(u+.16)+.03)     # 계단
    cyl('log',(.4,1.6,.0),(1.08,1.6,zt+.02),.045);cyl('log',(.4,2.3,.0),(1.08,2.3,zt+.02),.045)
    cyl('log',(2.62,2.62,0),(2.62,2.62,2.15),.085,.06,cap='end')     # 계류 기둥
    cyl('log2',(2.62,2.62,1.92),(2.05,2.05,2.02),.045,cap='end');cyl('rope',(2.05,2.05,2.0),(2.05,2.05,1.62),.018);ball('yellow',(2.05,2.05,1.58),.06,1,6)
    for k in range(5): cyl(('red','cream')[k%2],(2.62+.13*k,2.62-.13*k,2.1-.02*k),(2.62+.13*(k+1),2.62-.13*(k+1),2.08-.02*k),.12-.015*k,.105-.015*k,10)     # 바람 자루
    for x,y in((x0,y0),(x1,y0),(x0,y1)): cyl('log',(x,y,z),(x,y,z+.34),.04);ball('red',(x,y,z+.36),.05,1,6)
    cyl('rope',(x0,y0,z+.28),(x1,y0,z+.28),.018)
    c=(.62,.62)     # 큰 밧줄 도르래
    for s_ in(-1,1): obox('log',(c[0]+s_*.24,c[1],.3),(.04,0,0),(0,.05,0),(0,0,.3))
    cyl('plank2',(c[0]-.2,c[1],.42),(c[0]-.15,c[1],.42),.36,.36,18);cyl('plank2',(c[0]+.15,c[1],.42),(c[0]+.2,c[1],.42),.36,.36,18);cyl('rope',(c[0]-.15,c[1],.42),(c[0]+.15,c[1],.42),.25,.25,16);cyl('log2',(c[0]-.32,c[1],.42),(c[0]+.32,c[1],.42),.045,cap='end')
    cyl('rope',(c[0],c[1]+.2,.6),(1.98,1.6,z+.05),.02)
    for x,y,h in((1.75,.25,0),(2.12,.25,0),(1.93,.27,.32)): box('plank',x-.17,y-.14,h+.01,x+.17,y+.16,h+.31);box('log2',x-.18,y-.15,h+.25,x+.18,y+.17,h+.31)
    basket(1.35,.28,.9,'orange');lamp(1.1,.95,.7);bush(.18,2.75,.6);tuft(2.75,.6);rock(2.9,.95,.7)
    if lv>=2:   # 둘째 승강장 + 날개 간판 + 토템
        for x,y in((.25,2.5),(.85,2.5),(.25,2.95),(.85,2.95)): cyl('log',(x,y,0),(x,y,.38),.055)
        for i in range(4): box(('plank','plank2')[i%2],.17,2.42+.15*i,.38,.93,2.42+.15*i+.138,.45)
        cyl('log',(.8,2.9,.4),(.8,2.9,1.1),.05,cap='end');ball('glow',(.8,2.9,1.2),.11,1.3,6)
        f=Face((2.5,2.5,2.32),(-1,-1,0),1);f.disc('yellow',0,0,.17,.17,0,.05)
        for s_ in(-1,1):
            for q in range(3): f.plate(('cream','white','teal')[q],[(s_*.14,.05-.07*q),(s_*(.62-.12*q),.2-.12*q),(s_*(.55-.12*q),.08-.12*q),(s_*.14,-.03-.07*q)],0,.03)
        totem(2.62,.42,1.0,.13)
def airship():   # 비행선: 통통한 물고기 모양 줄무늬 풍선 + 나무 배 + 꼬리 날개 (화면 왼쪽 아래를 봄)
    SAG['amp']=0;c=V((1.5,1.5,1.55));L=1.12;R=.52;n=28;m=16
    P=lambda t,a:(c[0]-L*math.cos(t),c[1]+R*math.sin(t)**.8*math.cos(a)*(1 if t<2 else 1-.25*(t-2)),c[2]+R*math.sin(t)**.8*math.sin(a)*(1 if t<2 else 1-.25*(t-2)))
    for j in range(m):
        t0,t1=max(.001,math.pi*j/m),min(3.14,math.pi*(j+1)/m)
        for i in range(n):
            a,b=6.283*i/n,6.283*(i+1)/n;poly('red' if j in(0,1,14,15) else ('teal' if (i//2)%7 in(0,3) else 'cream'),[P(t0,a),P(t0,b),P(t1,b),P(t1,a)],[(0,1,2,3)])
    for t in(.75,1.5,2.2):
        for i in range(n): a,b=6.283*i/n,6.283*(i+1)/n;q=lambda g:tuple(c[k]+(P(t,g)[k]-c[k])*1.02 if k else P(t,g)[k] for k in range(3));cyl('rope',q(a),q(b),.022,n=5)
    for s_,ax in((1,(0,0,1)),(-1,(0,0,1)),(1,(0,1,0)),(-1,(0,1,0))):
        A_=V(ax)*s_;b=c+V((.82,0,0));poly('red',[b+A_*.2,b+A_*.62+V((.3,0,0)),b+A_*.58+V((.52,0,0)),b+A_*.12+V((.3,0,0))]+[b+A_*.2+V((.0,.03,.03)),b+A_*.62+V((.3,.03,.03)),b+A_*.58+V((.52,.03,.03)),b+A_*.12+V((.3,.03,.03))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5)])
    z=.62     # 나무 배
    for i in range(6):
        x=.98+.19*i;w=.17+.09*math.sin(math.pi*(i+.5)/6);box('plank' if i%2 else 'plank2',x,1.5-w,z-.02,x+.18,1.5+w,z+.24);box('log2',x,1.5-w-.02,z+.22,x+.19,1.5+w+.02,z+.28)
    poly('plank2',[(.98,1.3,z),(.98,1.7,z),(.72,1.5,z+.3),(.98,1.3,z+.26),(.98,1.7,z+.26)],[(0,1,2),(0,2,3),(1,4,2),(3,2,4)])
    for x in(1.05,2.05):
        for y in(1.28,1.72): cyl('rope',(x,y,z+.25),(x+(.05 if x<1.5 else -.05),1.5+(y-1.5)*1.5,1.2),.02)
    for x in(1.25,1.6): ball('orange',(x,1.5,z+.3),.12,1,7)
    cyl('log2',(2.12,1.5,z+.12),(2.3,1.5,z+.12),.03);[obox('yellow',(2.3,1.5,z+.12),(.015,0,0),V((0,math.cos(a),math.sin(a)))*.24,V((0,-math.sin(a),math.cos(a)))*.05) for a in(.6,.6+1.571)]
    lampz=(.74,1.5,z+.42);ball('glow',lampz,.07,1.2,6)
def igloo():   # 머로드 얼음집: 얼음 벽돌 돔 + 굴 입구 + 초록 깃발과 뼈
    SAG['amp']=0;c=(1.12,1.12);R=.76;D=math.pi*1.25;PAL.update(ice=(.80,.91,.98),ice2=(.68,.84,.95),ice3=(.92,.97,1.0))
    rows=6
    for j in range(rows):
        t0,t1=1.5*j/rows,1.5*(j+1)/rows;k=max(5,int(15*math.cos(t0)))
        for i in range(k):
            a=(i+.5*(j%2))*6.283/k;b=a+6.283/k*.95;t2=t1-.03;Q=lambda q,t,r=R:(c[0]+r*math.cos(t)*math.cos(q),c[1]+r*math.cos(t)*math.sin(q),r*math.sin(t)*.98)
            r2=R-.05;poly(('ice','ice3','ice2')[(i*5+j)%3],[Q(a,t0),Q(b,t0),Q(b,t2),Q(a,t2),Q(a,t0,r2),Q(b,t0,r2),Q(b,t2,r2),Q(a,t2,r2)],[(0,1,2,3),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)])
    lathe('ice2',(*c,0),[((R-.04)*math.cos(q*.19),(R-.04)*math.sin(q*.19)) for q in range(9)],24)
    d=V((math.cos(D),math.sin(D),0));t=V((-d.y,d.x,0))
    for u in range(3):
        o=V((*c,0))+d*(R-.12+.19*u)
        for q in range(7):
            a=math.pi*(q+.5)/7;p=o+t*(.36*math.cos(a))+V((0,0,.42*math.sin(a)));obox(('ice3','ice','ice2')[(q+u)%3],p,d*.092,(t*-math.sin(a)+V((0,0,math.cos(a))))*.085,(t*math.cos(a)+V((0,0,math.sin(a))))*.07)
    f=Face(tuple(V((*c,0))+d*(R+.3)),tuple(d),1);f.plate('black',[(.29*math.cos(math.pi*q/8),.35*math.sin(math.pi*q/8)) for q in range(9)],-.1,-.02)
    cyl('log',(1.5,1.35,.5),(1.5,1.35,1.42),.035);poly('leaf',[(1.5,1.35,1.4),(1.8,1.05,1.28),(1.5,1.35,1.06)],[(0,1,2)]);ball('white',(1.56,1.25,1.25),.055,1,6)
    for x,y in((.18,1.2),(1.25,.14)): cyl('cream',(x,y,0),(x+.03,y,.42),.03);ball('cream',(x+.03,y,.44),.07,.8,6)
    for x,y,q in((.12,.7,.13),(1.75,.2,.16),(.75,.1,.1)): ball('ice3',(x,y,.03),q,.7,6)
def iceship(done=0):   # 얼음에 갇힌 배 (4x4칸): 기운 나무 배, 뱃머리 초록 잎 문장, 부러진 앞 돛대, 얼음 조각
    SAG['amp']=0;PAL.update(ice=(.72,.88,.97),ice2=(.58,.79,.93),ice3=(.90,.97,1.0),snow=(.95,.97,1.0));import mathutils
    C=V((2.05,2.0,.1));RO=mathutils.Matrix.Rotation(math.radians(0 if done else 7),3,'X')@mathutils.Matrix.Rotation(math.radians(0 if done else -4),3,'Y')
    T=lambda x,y,z:tuple(C+RO@V((x,y,z)))
    n=18;m=7;L=1.72     # x: -L(뱃머리) ~ L(고물)
    hw=lambda t:.66*(math.sin(min(1,(t+.02)/.42)*1.5708)**.8 if t<.42 else 1-.28*((t-.42)/.58)**2)
    top=lambda t:.98+.34*(1-t)**3+.30*t**3
    ST=[]
    for i in range(n+1):
        t=i/n;x=-L+2*L*t-.0;w=hw(t);z1=top(t);ST.append([(x-(.22*(k/m) if t<.15 else 0)*(1-t/.15 if t<.15 else 0),w*(.30+.70*math.sin(k/m*1.5708)),-.12+(z1+.12)*k/m) for k in range(m+1)])
    for s_ in(-1,1):
        for i in range(n):
            for k in range(m):
                a,b,c,d=ST[i][k],ST[i+1][k],ST[i+1][k+1],ST[i][k+1];q=lambda p,o=0:T(p[0],s_*(p[1]-o),p[2]-(.012 if o else 0))
                mt='red' if k==m-2 else ('teal' if k==m-1 else ('plank','plank2','log2')[(k+i//5)%3]);poly(mt,[q(a),q(b),q(c),q(d),q(a,.05),q(b,.05),q(c,.05),q(d,.05)],[(0,1,2,3),(0,4,5,1),(3,2,6,7)])
            a,b=ST[i][m],ST[i+1][m];cyl('log',T(a[0],s_*a[1],a[2]+.02),T(b[0],s_*b[1],b[2]+.02),.045)
    for i in range(1,n):     # 갑판
        t=i/n;a,b=ST[i],ST[i+1] if i<n else ST[i];z=.72
        poly(('plank','plank2')[i%2],[T(a[0][0],-hw(t)*.93,z),T(b[0][0],-hw((i+1)/n)*.93,z),T(b[0][0],hw((i+1)/n)*.93,z),T(a[0][0],hw(t)*.93,z)],[(0,1,2,3)])
    def bx(mt,x0,y0,z0,x1,y1,z1): poly(mt,[T(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    bx('plank2',.78,-.47,.7,1.62,.47,1.42);bx('log2',.74,-.51,1.40,1.68,.51,1.48);bx('teal' if done else 'snow',.80,-.46,1.48,1.62,.46,1.54)     # 고물 선실
    for y in(-.26,.26): bx('log',.74,y-.13,.95,.785,y+.13,1.26);bx('glow',.725,y-.09,.99,.77,y+.09,1.22)
    for x in(1.0,1.36): bx('log',x-.12,-.5,.98,x+.12,-.465,1.28);bx('glow',x-.08,-.515,1.02,x+.08,-.48,1.24)
    for y in(-.48,0,.48): cyl('log',T(1.64,y,1.48),T(1.64,y,1.72),.03)
    cyl('log',T(1.64,-.48,1.72),T(1.64,.48,1.72),.03);ball('glow',T(1.68,0,1.86),.09,1.2,6)
    cyl('log',T(.32,0,.6),T(.32,0,2.75),.085,.06,cap='end');cyl('log2',T(.32,-.86,2.22),T(.32,.86,2.22),.05,cap='end')     # 큰 돛대와 찢어진 돛
    lathe('plank',T(.32,0,2.42),[(.06,0),(.2,.02),(.24,.2),(.2,.2),(.17,.05)],12)
    if done:     # 새 돛 두 장: 빨간 띠, 큰 돛에 초록 잎
        def sail(x,w,zt,zb,bow):
            cyl('log2',T(x-.02,-w-.08,zb),T(x-.02,w+.08,zb),.04,cap='end');k=10
            for j in range(k):
                u0,u1=j/k,(j+1)/k;f=lambda u:x-.06-bow*math.sin(math.pi*u);z=lambda u:zt+(zb-zt)*u
                poly('red' if j in(1,8) else 'cream',[T(f(u0),-w,z(u0)),T(f(u0),w,z(u0)),T(f(u1),w,z(u1)),T(f(u1),-w,z(u1))],[(0,1,2,3)])
            zc=(zt+zb)/2;P=[(0,-.34),(.15,-.18),(.2,.02),(.13,.22),(0,.4),(-.13,.22),(-.2,.02),(-.15,-.18)];q=w/.8
            poly('leaf',[T(x-.12-bow,q*a,zc+q*c) for a,c in P],[tuple(range(8))]);poly('cream',[T(x-.14-bow,a,zc+c) for a,c in((-.015,-.4*q),(.015,-.4*q),(.015,.3*q),(-.015,.3*q))],[(0,1,2,3)])
        sail(.32,.80,2.2,1.22,.2)
        cyl('log',T(-.75,0,.6),T(-.75,0,2.15),.07,.05,cap='end');cyl('log2',T(-.75,-.6,1.85),T(-.75,.6,1.85),.045,cap='end');sail(-.75,.54,1.83,1.12,.15)
        ball('teal',T(.32,0,2.82),.06);poly('red',[T(.32,0,3.05),T(.32,0,2.82),T(.75,.0,2.94)],[(0,1,2)])
    else:
        for j in range(6):
            y0,y1=-.78+.26*j,-.78+.26*(j+1);zb=(1.25,1.05,1.5,1.12,1.62,1.35)[j];ze=(1.05,1.5,1.12,1.62,1.35,1.5)[j]
            poly(('cream','hide')[j%2],[T(.26,y0,2.2),T(.26,y1,2.2),T(.10,y1,(ze+2.2)/2),T(.22,y1,ze),T(.22,y0,zb),T(.10,y0,(zb+2.2)/2)],[(0,1,2,5),(5,2,3,4)])
        cyl('log',T(-.75,0,.6),T(-.75,0,1.5),.075,cap='end');cyl('log',T(-.72,.02,1.5),T(-1.2,.75,.95),.06,.045,cap='end')     # 부러진 앞 돛대
    cyl('log',T(-1.75,0,1.22),T(-2.3,0,1.62),.055,.035,cap='end')
    for a,b in((T(.32,0,2.7),T(-2.28,0,1.6)),(T(.32,0,2.7),T(1.62,.0,1.74))): cyl('rope',a,b,.014)
    for s_ in(-1,1): cyl('rope',T(.32,0,2.4),T(.05,s_*.66,1.0),.012);cyl('rope',T(.32,0,2.4),T(.6,s_*.66,1.0),.012)
    # 뱃머리 잎 문장 (왼쪽 앞 뱃전과 코 양쪽)
    def leaf(o,u,w_,nrm,s):
        o,u,w_,nrm=[V(q) for q in(o,u,w_,nrm)];P=[(0,-.5),(.2,-.28),(.3,0),(.2,.3),(0,.58),(-.2,.3),(-.3,0),(-.2,-.28)]
        poly('yellow',[tuple(o+u*(1.28*s*p[0])+w_*(1.2*s*p[1])+nrm*.03) for p in P],[tuple(range(8))]);poly('leaf',[tuple(o+u*(s*p[0])+w_*(s*p[1])+nrm*.05) for p in P],[tuple(range(8))]);cyl('cream',tuple(o-w_*s*.62+nrm*.06),tuple(o+w_*s*.42+nrm*.06),.018)
    leaf(T(-1.18,-.60,.78),RO@V((.93,-.36,0)),RO@V((0,0,1)),RO@V((-.36,-.93,0)),.66)
    if done:
        for x in(-1.2,-.4,1.1): ball('glow',T(x,-hw((x+L)/(2*L))-.08,top((x+L)/(2*L))-.02),.08,1.2,6)
        for x,c in((-1.0,'red'),(-.2,'yellow'),(.7,'pink')): ell(c,T(x,-hw((x+L)/(2*L))-.03,top((x+L)/(2*L))-.2),(.12,0,0),(0,.05,0),(0,0,.07),6)
    # 눈과 고드름
    for x,y,z,r in() if done else ((-1.3,0,.76,.26),(-.35,.28,.74,.24),(.0,-.3,.74,.2),(1.2,.0,1.52,.3)): ell('snow',T(x,y,z),(r*1.3,0,0),(0,r,0),(0,0,.1),7)
    for i in range(0 if done else 9): x=-1.1+.28*i;t=(x+L)/(2*L);y=-hw(t)-.04;z=top(t);cyl('ice3',T(x,y,z),T(x,y-.01,z-.16-.09*(i%3)),.035,.004,5)
    # 솟은 얼음 조각과 얼음판
    rng=random.Random(5)
    for k in range(m): a,b=ST[0][k],ST[0][k+1];poly('plank2',[T(a[0],-a[1],a[2]),T(a[0],a[1],a[2]),T(b[0],b[1],b[2]),T(b[0],-b[1],b[2])],[(0,1,2,3)])
    if done:     # 녹은 물 웅덩이와 떠다니는 얼음
        for m_,q,z in(('ice3',1.0,.0),('water',.9,.02)):
            SL=[(2.0+1.95*q*math.cos(a)*(1+.05*math.sin(5*a+1)),1.98+1.2*q*math.sin(a)*(1+.08*math.sin(7*a)),z) for a in[6.283*i/36 for i in range(36)]];poly(m_,SL,[tuple(range(36))])
        for x,y,q in((.5,1.5,.2),(1.3,1.0,.16),(2.7,1.05,.2),(3.4,1.5,.15)): ell('ice3',(x,y,.05),(q*1.3,0,0),(0,q,0),(0,0,.05),6)
        return
    SL=[(2.0+1.98*math.cos(a)*(1+.05*math.sin(5*a+1)),1.95+1.16*math.sin(a)*(1+.09*math.sin(7*a)),.03) for a in[6.283*i/36 for i in range(36)]];poly('ice3',SL+[(x,y,-.06) for x,y,_ in SL],[tuple(range(36))]+[(i,(i+1)%36,36+(i+1)%36,36+i) for i in range(36)])
    for a,b in(((.3,1.6),(.9,1.1)),((.9,1.1),(1.6,1.05)),((2.6,1.0),(3.3,1.25)),((1.9,.95),(2.2,.85))): cyl('ice2',(*a,.035),(*b,.035),.018,n=4)
    for x,y,h,r in((.42,1.45,.75,.24),(.62,1.12,.4,.22),(1.02,1.02,.62,.2),(1.9,1.08,.34,.2),(2.5,1.14,.6,.22),(2.75,1.05,.35,.2),(3.45,1.3,.7,.24),(3.75,1.75,.45,.22),(.3,2.2,.5,.22),(.7,2.75,.4,.24),(3.7,2.4,.5,.24)):
        a0=rng.random()*6;P=[(x+r*math.cos(a0+k*1.2566)*(1+.25*rng.random()),y+r*math.sin(a0+k*1.2566)*(1+.25*rng.random()),0) for k in range(5)];tp=(x+.1*(rng.random()-.5),y+.12*(rng.random()-.3),h);tq=(x+.12,y+.08,h*.72)
        poly('ice2',P+[tp,tq],[(0,1,5),(1,2,5)]);poly('ice3',P+[tp,tq],[(2,3,6,5)]);poly('ice',P+[tp,tq],[(3,4,6),(4,0,5,6)])
PAL.update(rkw=(.80,.84,.91),rkw2=(.66,.72,.83),rkw3=(.93,.94,.96),rkw4=(.52,.59,.72),vein=(.55,.60,.70),mar=(.90,.91,.95),mar2=(.76,.80,.88))
def mblk(x,y,z,s=.17,h=.14,a=0):   # 네모나게 다듬은 대리석 덩이 (회색 결 한 줄)
    c,q=math.cos(a),math.sin(a);obox('mar' if int(x*37+y*51)%2 else 'mar2',(x,y,z+h),(s*c,s*q,0),(-s*q,s*c,0),(0,0,h));obox('vein',(x,y,z+h*1.1),(s*1.01*c+.03*q,s*1.01*q,.0),(-s*1.012*q,s*1.012*c,0),(0,0,.012))
def fac(x,y,z,r,h,sd,pre='rkw'):   # 각진 하얀 바위: 면마다 밝기가 다른 큰 조각
    R_=random.Random(sd);L=[(0,1.0),(.38,1.02),(.74,.80),(1.0,.42)];k=7;P=[]
    for j,(u,w) in enumerate(L):
        for i in range(k): a=6.283*(i+.5*(j%2))/k+R_.uniform(-.16,.16);q=r*w*R_.uniform(.86,1.1);P.append((x+q*math.cos(a),y+q*math.sin(a),z+h*(u+(R_.uniform(-.07,.07) if j else 0))))
    for j in range(3):
        for i in range(k):
            a,b,c,d=j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i;T_=((a,b,d),(b,c,d)) if j%2 else ((a,b,c),(a,c,d));ang=6.283*(i+.5)/k
            for q,t_ in enumerate(T_): li=math.cos(ang-2.6)+R_.uniform(-.45,.45);poly(pre+('3' if li>.45 else '' if li>-.35 else '2' if li>-.85 else '4'),[P[v] for v in t_],[(0,1,2)])
    c=(x,y,z+h*1.03);[poly(pre+('3','')[i%2],[P[3*k+i],P[3*k+(i+1)%k],c],[(0,1,2)]) for i in range(k)]
def marble_pit(lv):   # 대리석 채굴장: 하얀 바위산에 뚫은 갱도 + 레일과 수레 + 세모 도르래 (채석장의 돌벼랑과 다른 윤곽)
    SAG['amp']=0
    for x,y,z,r,h,m,sd in((2.2,2.15,.2,.9,1.55,'rkw',3),(1.45,2.5,.1,.62,1.25,'rkw2',7),(2.62,1.4,.1,.6,1.2,'rkw3',9),(2.55,2.6,.3,.6,2.0,'rkw3',12),(1.7,1.75,.05,.55,1.35,'rkw3',15),(.95,2.7,.0,.36,.8,'rkw',18),(2.75,.85,.0,.33,.75,'rkw2',21)): fac(x,y,0,r,h*.98+z,sd)
    for a,b in(((2.3,1.35,.5),(2.62,.98,1.0)),((1.35,2.0,.4),(1.15,2.2,1.0)),((1.7,1.3,1.25),(2.1,1.25,1.5))): cyl('vein',a,b,.02,n=5)
    D=V((-1,-1,0)).normalized();t=V((-D.y,D.x,0));o=V((1.42,1.42,0))     # 갱도 입구 (앞쪽을 봄)
    f=Face(tuple(o+D*.1+V((0,0,.45))),tuple(D),1);f.plate('black',[(-.3,-.45),(.3,-.45),(.3,.2),(.17,.36),(-.17,.36),(-.3,.2)],-.12,.03)
    for s_ in(-1,1): q=o+D*.16+t*.36*s_;cyl('log',q,q+V((-.0,0,.92)),.075,cap='end')
    q=o+D*.16;cyl('log',q-t*.52+V((0,0,.93)),q+t*.52+V((0,0,.93)),.085,cap='end');cyl('log2',q-t*.36+V((0,0,.62)),q-t*.12+V((0,0,.9)),.04);cyl('log2',q+t*.36+V((0,0,.62)),q+t*.12+V((0,0,.9)),.04)
    ball('glow',q-t*.46+D*.08+V((0,0,.74)),.075,1.3,6)
    for i in range(7): c=o+D*(.02+.27*i);cyl('log2',c-t*.27+V((0,0,.03)),c+t*.27+V((0,0,.03)),.04)     # 레일
    for s_ in(-1,1): cyl('stone2',o+t*.17*s_+V((0,0,.085)),o+D*1.72+t*.17*s_+V((0,0,.085)),.024)
    def cart(c,full=1):
        c=V(c);R=[D*.25,t*.2]
        for sx in(-1,1):
            for sy in(-1,1): w=c+R[0]*.6*sx+R[1]*1.05*sy+V((0,0,.14));cyl('stone2',w-t*.02,w+t*.02,.075,n=10)
        obox('plank2',c+V((0,0,.29)),R[0],R[1],V((0,0,.11)));obox('dark',c+V((0,0,.395)),R[0]*.86,R[1]*.84,V((0,0,.01)))
        if full: a=math.atan2(D.y,D.x);[mblk(*(c+D*dx+t*dy).xy,z,.085,.075,a+.3*dx) for dx,dy,z in((-.11,-.07,.38),(.1,.06,.38),(-.02,.03,.5))]
    cart(o+D*.98)
    for x,y in((.95,.28),(1.5,.28),(1.22,.62)): cyl('log',(x,y,0),(1.24,.4,1.3),.045)     # 세모 도르래
    cyl('rope',(1.24,.4,1.22),(1.24,.4,.62),.018);mblk(1.24,.4,.34,.16,.14,.3)
    for x,y,z in((1.75,.3,0),(2.12,.3,0),(1.93,.32,.28)): mblk(x,y,z)
    rock(.25,2.2,.8);tuft(.3,1.7);tuft(2.4,.2);bush(.2,2.6,.5)
    if lv>=2:   # 옆 선로와 둘째 수레, 등불 기둥
        for x,y,z in((.3,1.05,0),(.3,1.42,0),(.32,1.23,.28)): mblk(x,y,z,.16,.14,.1)
        lamp(.62,1.75,.7);lamp(1.72,.72,.7)
    if lv>=3:   # 바위산 위 망루
        for x,y in((1.95,1.95),(2.4,1.95),(1.95,2.4),(2.4,2.4)): cyl('log',(x,y,1.2),(x,y,2.12),.05)
        box('plank',1.85,1.85,1.72,2.5,2.5,1.79);roof(1.82,2.52,1.82,2.52,2.1,.38,['straw','straw3','straw','straw2'],tiers=3,over=.08);SAG['amp']=0
    if lv>=4:   # 황금 곡괭이 간판과 토템
        f=Face(tuple(o+D*.3+V((0,0,1.16))),tuple(D),1);f.disc('teal',0,0,.23,.23,-.03,.02)
        for s_ in(-1,1): f.plate('log2',[(-.25*s_-.025,-.22),(-.25*s_+.025,-.24),(.2*s_+.025,.2),(.2*s_-.025,.22)],.02,.045);f.plate('yellow',[(.02*s_,.27),(.2*s_,.26),(.32*s_,.08),(.2*s_,.17)],.045,.07)
        totem(2.55,.42,1.0,.12);plume(2.17,2.17,2.5,7,.32)
def marble_rock():   # 하얀 돌더미 (2x2)
    for x,y,z,r,h,m,sd in((1.2,1.25,.12,.52,1.0,'rkw',4),(.72,1.35,.05,.4,.8,'rkw2',8),(1.2,.7,.05,.4,.72,'rkw3',11),(.78,.72,.0,.34,.55,'rkw',14),(.35,.95,.0,.2,.6,'rkw2',17)): fac(x,y,0,r,h*.85,sd)
    for a,b in(((.75,.95,.3),(1.05,.8,.62)),((.95,.3,.25),(1.1,.42,.5)),((.45,1.05,.3),(.6,1.0,.6))): cyl('vein',a,b,.018,n=5)
def marble_rock_b():   # 하얀 돌더미 다른 모양: 넓적하고 낮은 것 + 쪼개진 덩이
    for x,y,r,h,m,sd in((.75,1.4,.5,.72,'rkw',23),(1.4,1.1,.52,.95,'rkw',29),(1.1,.55,.38,.5,'rkw',31),(.45,.75,.26,.36,'rkw',37),(1.72,.6,.18,.3,'rkw',41)): fac(x,y,0,r,h,sd)
def henge2():   # 스톤헨지 2단계: 하얀 대리석 문과 금띠, 큰 수정, 둥근 돌바닥
    C=V((1.5,1.5,0));cyl('mar2',C,C+V((0,0,.07)),1.28,n=36);cyl('mar',C+V((0,0,.07)),C+V((0,0,.1)),1.12,n=36);lathe('rune',(1.5,1.5,.105),[(.8,0),(.86,0)],36)
    for k,a in enumerate((.785,2.05,-.47,3.1,-1.53)):
        o=V((math.cos(a),math.sin(a),0));t=V((-o.y,o.x,0));p=C+o*(1.04 if k<3 else 1.0)+V((0,0,.07));h=1.5 if k<3 else 1.0
        for s in(-1,1):
            q=p+t*.27*s;obox(('mar','mar2')[(k+(s>0))%2],q+V((0,0,h/2)),t*.13,o*.12,V((0,0,h/2)));obox('yellow',q+V((0,0,h*.82)),t*.14,o*.13,V((0,0,.045)));obox('mar2',q+V((0,0,.05)),t*.17,o*.16,V((0,0,.05)))
            f=Face(q-o*.125+V((0,0,h*.45)),-o,1);f.disc('rune',0,.1,.05,.05,0,.02);f.plate('rune',[(-.02,-.2),(.02,-.2),(.02,.02),(-.02,.02)],0,.02)
        obox('mar',p+V((0,0,h+.1)),t*.48,o*.15,V((0,0,.1)));obox('yellow',p+V((0,0,h+.21)),t*.42,o*.1,V((0,0,.02)))
        if k<3: gem(*(p+V((0,0,h+.22))),.075,'rune')
    for r,z,m in((.46,.1,'mar2'),(.34,.2,'mar')): cyl(m,C+V((0,0,z)),C+V((0,0,z+.1)),r,n=20)
    lathe('yellow',(1.5,1.5,.3),[(.3,0),(.34,.03),(.3,.05)],20);lathe('rune',(1.5,1.5,.34),[(0,0),(.17,.2),(.12,.55),(0,.75)],6)
    for x,y in((.3,1.0),(1.0,.3)): lamp(x,y,.6)
    bush(.2,2.5,.6);bush(2.5,.2,.6,'yellow');tuft(.3,.4);tuft(2.8,.5)
def theaterx(lv):   # 극장 2~4: 대리석 기둥과 금장식을 덧붙임
    theater()
    for y in(.12,2.88) if lv<3 else(.12,2.88,): cyl('mar2',(.72,y,0),(.72,y,.1),.17,n=14);cyl('mar',(.72,y,.1),(.72,y,.95),.1,n=12);cyl('mar2',(.72,y,.95),(.72,y,1.03),.16,n=14);ball('glow',(.72,y,1.15),.12,1.1,7)
    box('mar',.86,.95,0,1.02,2.05,.2);box('mar2',.7,1.05,0,.86,1.95,.1)
    if lv>=3:   # 무대 양옆 소라 나팔과 깃발 줄
        for y in(.42,2.58): cyl('yellow',(1.15,y,.35),(1.0,y,.8),.05,.08,10);cyl('yellow',(1.0,y,.8),(.72,y,1.0),.08,.2,12);cyl('dark',(.73,y,.995),(.715,y,1.005),.16,.16,12)
        for i in range(9): y=.3+.27*i;z=1.98-.16*math.sin(math.pi*i/8)-.55*abs(i-4)/4;poly(('red','teal','yellow')[i%3],[(.9,y-.07,z),(.9,y+.07,z),(.9,y,z-.17)],[(0,1,2)])
    if lv>=4:   # 꼭대기 황금 소라와 별
        lathe('yellow',(1.7,1.5,1.72),[(.0,0),(.2,.06),(.24,.18),(.17,.3),(.19,.36),(.11,.48),(.12,.53),(0,.72)],12);plume(1.62,1.5,2.02,9,.4)
        for y in(.12,2.88): plume(.72,y,1.2,5,.25)
def harbor3():   # 선착장 3: 2레벨 + 대리석 계류대와 황금 풍향계, 비행선 창고 지붕
    harbor(2)
    for x,y in((1.15,1.15),(2.8,1.15),(1.15,2.8)): cyl('mar2',(x,y,0),(x,y,.1),.2,n=12);cyl('mar',(x,y,.1),(x,y,1.06),.12,n=12);ball('yellow',(x,y,1.16),.11,1,7)
    x0,x1,y0,y1=2.0,2.84,1.95,2.84
    for i in range(7):
        a,b=math.pi*i/7,math.pi*(i+1)/7;P=lambda t,y:(2.42+.46*math.cos(t),y,.7+.62*math.sin(t));poly(('teal','cream')[i%2],[P(a,y0),P(b,y0),P(b,y1),P(a,y1)],[(0,1,2,3)])
    for y in(y0,): [cyl('log',(2.42+.46*math.cos(math.pi*i/8),y,.7+.62*math.sin(math.pi*i/8)),(2.42+.46*math.cos(math.pi*(i+1)/8),y,.7+.62*math.sin(math.pi*(i+1)/8)),.045) for i in range(8)]
PAL.update(rkg=(.58,.61,.67),rkg2=(.46,.49,.57),rkg3=(.70,.73,.78),rkg4=(.36,.39,.48));PAL.update(ido=(.62,.64,.68),ido2=(.50,.53,.59),ido3=(.74,.76,.79),snw=(.95,.97,1.0),eye=(.30,.92,1.0),hole=(.13,.14,.20),mossy=(.47,.60,.32))
def _blob(m,c,s,n=9,sq=.62,ry=0,rx=0):   # 모서리가 둥근 돌덩이 (네모와 공 사이)
    import mathutils;R_=mathutils.Matrix.Rotation(rx,3,'X')@mathutils.Matrix.Rotation(ry,3,'Y');P=[];f=lambda v:math.copysign(abs(v)**sq,v)
    for j in range(n+1):
        t=-math.pi/2+math.pi*j/n
        for i in range(2*n): a=math.pi*i/n;v=R_@V((s[0]*f(math.cos(t))*f(math.cos(a)),s[1]*f(math.cos(t))*f(math.sin(a)),s[2]*f(math.sin(t))));P.append((c[0]+v.x,c[1]+v.y,c[2]+v.z))
    k=2*n;poly(m,P,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(n) for i in range(k)])
def giant(st):   # 잠든 우상 (4x4칸): 0=무너져 누운 몸, 1=대리석으로 이어 맞춘 몸(눈 빈 채), 2=눈을 뜬 몸. 얼굴은 왼쪽 앞
    SAG['amp']=0;rng=random.Random(4)
    def head(cx,cy,cz,k,eye,ry=0):
        _blob('ido',(cx,cy,cz),(.62*k,.74*k,.80*k),10,.6,ry);F=lambda y,z,e=0:(cx-(.63+e)*k*math.cos(ry)+z*k*math.sin(ry)*-1,cy+y*k,cz+z*k*math.cos(ry)-.63*k*math.sin(ry)*-1)
        _blob('ido3',F(0,.42,.0),(.11*k,.66*k,.08*k),6,.6)                                  # 눈썹 뼈
        _blob('ido3',F(0,-.02,.10),(.17*k,.13*k,.27*k),6,.7)                                # 코
        _blob('ido2',F(0,-.44,.02),(.09*k,.34*k,.06*k),6,.6);_blob('hole',F(0,-.44,.08),(.06*k,.26*k,.025*k),5,.6)     # 입
        for q in(-1,1):
            ball('hole',F(q*.36,.12,-.02),.21*k,1.0,8)
            if eye: ball('eye',F(q*.36,.12,.05),.19*k,1.0,8);ball('snw',F(q*.36+.05,.20,.22),.05*k,1.0,5)
            _blob('ido2',(cx+.02,cy+q*.78*k,cz-.02),(.16*k,.10*k,.36*k),6,.6)                    # 귀
        _blob('yellow' if eye else 'ido2',(cx,cy,cz+.62*k),(.63*k,.75*k,.07*k),7,.5)             # 머리띠
        if eye: ell('leaf',(cx-.55*k,cy-.2*k,cz+.86*k),(.06,0,.05),(0,.13*k,0),(0,-.04,.24*k),6);ell('leaf2' if 'leaf2' in PAL else 'leaf',(cx-.55*k,cy+.2*k,cz+.86*k),(.06,0,.05),(0,.13*k,0),(0,.04,.24*k),6)
        else: _blob('snw',(cx+.04,cy,cz+.82*k),(.52*k,.62*k,.12*k),7,.8)
    if st==0:
        for x,y,r,h,sd in((3.1,2.9,.62,.7,1),(3.35,1.6,.5,.5,2),(2.2,3.3,.5,.45,3)): fac_g(x,y,0,r,h,sd)
        _blob('ido2',(2.65,2.35,.42),(.95,1.0,.52),9,.6,.12)                 # 반쯤 묻힌 가슴
        head(1.45,1.75,.80,1.0,0,.42)                                        # 뒤로 기운 머리
        _blob('ido',(2.75,.85,.26),(.62,.24,.24),7,.6,0,.1)                  # 떨어진 팔과 손
        for i in range(4): _blob('ido3',(1.92,.62+.15*i,.22),(.2,.065,.10),5,.6)
        for x,y,r in((.75,2.75,.26),(3.4,.85,.24),(2.0,.35,.18)): fac_g(x,y,0,r,r*1.1,int(x*9))
        for x,y,z,a,b in((2.7,2.4,.9,.75,.75),(2.75,.85,.48,.5,.2),(3.2,2.9,.66,.4,.4)): ell('snw',(x,y,z),(a,0,0),(0,b,0),(0,0,.12),8)
    else:
        _blob('ido',(2.35,2.0,.95),(.78,.98,.95),10,.6)                      # 앉은 몸
        for q in(-1,1):
            _blob('ido2',(1.35,2.0+q*.62,.32),(.78,.34,.32),8,.6)             # 다리
            _blob('ido3',(.68,2.0+q*.62,.34),(.18,.34,.34),6,.6)              # 발
            _blob('ido',(1.95,2.0+q*1.08,.98),(.32,.24,.62),7,.6,-.35)         # 팔
            _blob('ido3',(1.42,2.0+q*.80,.66),(.30,.24,.14),6,.6)             # 무릎에 얹은 손
        head(1.98,2.0,2.35,.98,st==2)
        for x,y,z,a,b,c in((1.56,1.62,1.25,.05,.26,.16),(1.56,2.38,.98,.05,.22,.20),(1.70,1.06,1.42,.20,.05,.16),(2.4,1.0,1.1,.26,.05,.22)): _blob('mar',(x,y,z),(a+.02,b,c),5,.5)     # 대리석으로 때운 곳
        if st==2:
            for z,y in((1.35,2.0),(1.05,2.0)): ell('eye',(1.54,y,z),(.03,0,0),(0,.11,0),(0,0,.09),6)
            for q in(-1,1): ell('eye',(1.62,2.0+q*1.33,1.0),(.12,0,0),(0,.03,0),(0,0,.12),6)
            for x,y,c in((.5,1.0,'pink'),(.4,2.9,'yellow'),(1.2,.6,'red'),(1.0,3.3,'pink'),(2.4,.5,'yellow')): tuft(x,y);ball(c,(x,y,.2),.08,1,6)
        else:
            for x,y,z,a,b in((2.5,2.0,1.86,.6,.85),(1.4,1.38,.62,.6,.22),(1.4,2.62,.62,.6,.22)): ell('snw',(x,y,z),(a,0,0),(0,b,0),(0,0,.09),8)
def fac_g(x,y,z,r,h,sd):   # 각진 회색 바위
    fac(x,y,z,r,h,sd,'rkg')
def captent():   # 선장의 천막 (3x3칸): 배의 돛으로 만든 뾰족 천막. 초록 잎 문장, 등불, 모닥불, 장비
    SAG['amp']=0;x0,x1,y0,y1=.95,2.75,.45,2.55;zt=1.75;ym=(y0+y1)/2;k=9
    for q in(0,1):
        for i in range(k):
            a,b=i/k,(i+1)/k;Y=lambda t:(y0 if q==0 else y1)+(ym-(y0 if q==0 else y1))*t;Z=lambda t:.02+zt*t-.16*math.sin(math.pi*t)
            poly('red' if i in(1,6) else ('cream','hide')[i%2 and i>2],[(x0,Y(a),Z(a)),(x1,Y(a),Z(a)),(x1,Y(b),Z(b)),(x0,Y(b),Z(b))],[(0,1,2,3)])
    poly('dark',[(x0+.12,y0+.1,0),(x0+.12,y1-.1,0),(x0+.12,ym,zt-.12)],[(0,1,2)]);poly('glow',[(x0+.10,ym-.42,.02),(x0+.10,ym+.42,.02),(x0+.10,ym+.2,.78),(x0+.10,ym-.2,.78)],[(0,1,2,3)])
    for q in(-1,1): poly('cream',[(x0,ym+q*.98,.02),(x0,ym+q*.40,.02),(x0,ym+q*.10,1.05),(x0,ym,zt-.05)],[(0,1,2,3)])
    for x in(x0,x1): cyl('log',(x,y0-.1,0),(x,ym+.12,zt+.16),.05,cap='end');cyl('log',(x,y1+.1,0),(x,ym-.12,zt+.16),.05,cap='end')
    cyl('log',(x0-.1,ym,zt),(x1+.1,ym,zt),.05,cap='end')
    P=[(0,-.34),(.17,-.18),(.24,.02),(.16,.22),(0,.42),(-.16,.22),(-.24,.02),(-.17,-.18)];n_=V((0,-zt,ym-y0)).normalized();U=V((1,0,0));W=V((0,ym-y0,zt)).normalized();o=V((1.9,y0+.44,.68))+n_*.10
    poly('yellow',[tuple(o+U*(1.2*a)+W*(1.15*b)) for a,b in P],[tuple(range(8))]);poly('leaf',[tuple(o+n_*.03+U*a+W*b) for a,b in P],[tuple(range(8))])
    ell('snw',(1.85,ym,zt+.03),(.85,0,0),(0,.16,0),(0,0,.09),8)
    lamp(.55,2.75,.9)
    for i in range(3): a=i*1.047;cyl('log2',(.42-.24*math.cos(a),1.15-.24*math.sin(a),.05),(.42+.24*math.cos(a),1.15+.24*math.sin(a),.10),.05,cap='end')
    lathe('orange' if 'orange' in PAL else 'red',(.42,1.15,.08),[(.15,0),(.17,.1),(.08,.28),(0,.42)],8);lathe('glow',(.40,1.13,.1),[(.09,0),(.1,.08),(.04,.2),(0,.28)],8)
    box('plank',2.0,.02,0,2.42,.32,.32);box('plank2',2.08,.06,.32,2.36,.28,.54);cyl('cream',(1.35,.08,.09),(1.75,.08,.09),.085,cap='red')
    cyl('log',(2.62,.12,0),(2.74,.3,.85),.03);obox('stone',(2.73,.29,.85),(.2,.08,0),(-.02,.04,0),(0,0,.04))
    for x,y,r in((.2,2.2,.2),(2.85,.6,.2),(1.0,.12,.16)): ell('snw',(x,y,0),(r*1.3,0,0),(0,r,0),(0,0,.14),7)
def slide(v=0):   # 바람에 쌓인 바윗길 (3x3칸): 큰 바위와 쓰러진 나무, 눈
    L=((1.0,2.0,.62,.85,3),(2.0,1.55,.72,1.15,5),(1.7,2.5,.45,.6,8),(1.0,1.05,.42,.5,2),(2.35,.8,.4,.42,9)) if not v else ((1.9,1.9,.80,1.0,12),(.95,1.45,.52,.7,14),(1.35,2.5,.42,.5,6),(2.2,.85,.5,.62,7),(1.3,.7,.3,.34,4))
    for x,y,r,h,sd in L: fac_g(x,y,0,r,h,sd)
    a,b=((.35,1.5,.25),(2.6,.55,.72)) if not v else ((.5,.55,.2),(1.1,2.7,.75));cyl('log2',a,b,.13,.09,cap='end')
    for x,y,r,h,_ in L: ell('snw',(x+.05,y+.05,h*.98),(r*.55,0,0),(0,r*.5,0),(0,0,.12),7)
    for x,y,r in((.6,2.5,.3),(2.7,1.6,.3),(1.6,.45,.28)): ell('snw',(x,y,0),(r*1.4,0,0),(0,r,0),(0,0,.16),7)
def gourd(c,s,z=0,H=1.0,mat=('yellow','straw3')):   # 조롱박 몸통: 아래 큰 배, 잘록한 허리, 위 작은 배, 꼭지
    q=lambda L:[(r*s,h*s*H) for r,h in L];x,y=c
    lathe('yellow',(x,y,z),q([(.7,0),(.95,.18),(1.04,.5),(.98,.85),(.74,1.12),(.5,1.27)]),28);lathe('straw3',(x,y,z),q([(.5,1.27),(.46,1.36),(.56,1.52),(.64,1.75),(.58,1.98),(.38,2.14),(.14,2.22)]),24)
    lathe('leaf',(x,y,z),q([(.34,2.14),(.16,2.26),(.09,2.4)]),10);cyl('log2',(x,y,z+2.36*s*H),(x+.16*s,y+.1*s,z+2.74*s*H),.075*s,.05*s)
    for k in range(9):      # 세로 골무늬
        a=k*.698+.2
        for h,r in((.14,.93),(.32,1.02),(.5,1.05),(.68,1.03),(.86,.98),(1.0,.87)): ell('orange',(x+r*s*math.cos(a),y+r*s*math.sin(a),z+h*s*H),(.045*s,0,0),(0,.045*s,0),(0,0,.11*s),4)
def cottage(lv):   # 시골집 (3x3칸): 사람이 들어가 사는 커다란 조롱박. 버섯집·항아리 창고와 다른 잘록한 윤곽
    c=(1.62,1.62);D=math.pi*1.12;S=1.0;gourd(c,S)
    for i in range(18): a=i*.349;srock(c[0]+.86*math.cos(a),c[1]+.86*math.sin(a),.05,.11,.8,('rk3','rk')[i%2],i)
    f=arch(c,.98,D,.21,.66,'log','plank',.05);f.disc('yellow',.11,.3,.028,.028,.02,.05)
    g=Face((c[0]+1.03*math.cos(4.5),c[1]+1.03*math.sin(4.5),.56),(math.cos(4.5),math.sin(4.5),0),1);g.disc('log',0,0,.2,.2,-.03,.04);g.disc('glow',0,0,.145,.145,.04,.055);g.plate('log',[(-.014,-.14),(.014,-.14),(.014,.14),(-.014,.14)],.055,.07);g.plate('log',[(-.14,-.014),(.14,-.014),(.14,.014),(-.14,.014)],.055,.07)
    h=Face((c[0]-.52,c[1]-.36,1.74),(-.82,-.57,0),1);h.disc('log',0,0,.15,.15,-.05,.05);h.disc('glow',0,0,.1,.1,.05,.065)
    for i in range(3): cyl('stone',(.52-.2*i,1.24-.07*i,0),(.52-.2*i,1.24-.07*i,.045),.13,n=9)
    jar(.5,.55,.8);bush(2.65,.4,.7,'yellow');bush(.3,2.3,.7);tuft(1.3,.2);tuft(2.8,1.4)
    if lv>=2: fence([(.2,.2),(1.35,.2)],.28);[ball(('orange','mel2')[i%2],(.75+.2*(i%3),.42+.17*(i//3),.07),.08,n=6) for i in range(5)]
    if lv>=3: gourd((.62,2.5),.36,0);[cyl('log2',(1.05,1.0+.0*k,1.05),(1.05,1.0,1.05),.02) for k in range(1)];cyl('log',(2.5,.7,.1),(2.95,.7,.1),.09,cap='end');lamp(.24,1.75,.6)
    if lv>=4: gourd((2.62,.55),.3,0);totem(.32,.32,1.0,.09);plume(c[0]-.42,c[1]-.3,2.05,7,.34);[ball(('pink','yellow','red')[i%3],g.p(-.18+.09*i,-.26,.12),.055,n=5) for i in range(5)]
def adobe(v,ruin=0):   # 모래 마을 흙벽 집 (3x3칸): 1 둥근 지붕 집, 2 계단 지붕 집, 3 종탑 학교, 4 가축우리. ruin=1 은 모래에 절반 넘게 묻힌 모습
    from mathutils import Matrix
    if ruin: XF.append(Matrix.Translation((0,0,-(.62 if v!=4 else .4))))
    def cube(x0,y0,x1,y1,z0,z1,m='cream'):
        box(m,x0,y0,z0,x1,y1,z1);k=.05
        for a,b in(((x0,y0),(x1,y0)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1)),((x0,y1),(x1,y1))): cyl('straw3',(*a,z1+.03),(*b,z1+.03),.075)
        [cyl('log',(x0-.14,y0+(y1-y0)*(i+.5)/4,z1-.17),(x0+.05,y0+(y1-y0)*(i+.5)/4,z1-.17),.045,cap='end') for i in range(4)];[cyl('log',(x0+(x1-x0)*(i+.5)/4,y0-.14,z1-.17),(x0+(x1-x0)*(i+.5)/4,y0+.05,z1-.17),.045,cap='end') for i in range(4)]
    def door(x,y,w=.2,h=.62):      # 왼쪽 앞을 봄
        f=Face((x-.02,y,0),(-1,0,0),1);P=[(-w,0),(w,0),(w,h*.7)]+[(w*math.cos(a),h*.7+w*math.sin(a)) for a in(.5,1.05,1.57,2.09,2.64)]+[(-w,h*.7)];f.plate('terra',[(a*1.3,b*1.12) for a,b in P],0,.03);f.plate('plank',P,.03,.05)
    def win(x,y,z,left=0):
        f=Face((x,y,z),(-1,0,0) if left else (0,-1,0),1);f.plate('terra',[(-.17,-.17),(.17,-.17),(.17,.17),(-.17,.17)],0,.04);f.plate('glow',[(-.11,-.11),(.11,-.11),(.11,.11),(-.11,.11)],.04,.055);f.plate('log',[(-.012,-.11),(.012,-.11),(.012,.11),(-.012,.11)],.055,.065)
    if v==1:
        cube(.75,.75,2.45,2.4,0,1.15);dome((1.6,1.6),.72,1.15,.75,['teal','teal'],7,24,zig=False);ball('yellow',(1.6,1.6,1.98),.1);door(.75,1.6);win(1.6,.75,.65);win(2.15,.75,.65)
        for y in(1.0,2.2): cyl('log',(.35,y,0),(.35,y,.95),.045)
        slope((.25,2.3,.92),(.25,.9,.92),(.75,2.3,1.08),(.75,.9,1.08),2,band=None,seed=4)
    elif v==2:
        cube(.6,.9,2.6,2.6,0,.95);cube(1.35,1.45,2.55,2.55,.95,1.75);door(.6,1.4);win(1.2,.9,.55);win(2.1,.9,.55);win(1.35,2.0,1.4,1);win(1.95,1.45,1.4)
        for i in range(6): box('straw3',2.05-.24*i+.2,.55,0,2.3-.24*i+.2,.9,.92-.15*i)
        [ball(('red','orange')[i%2],(.8+.16*i,1.2,1.05),.07) for i in range(3)];jar(.95,2.2,.8)
    elif v==3:
        cube(.95,.9,2.65,2.5,0,1.05);cube(.5,1.55,1.25,2.3,0,1.95);dome((.87,1.92),.36,2.2,.4,['teal','teal'],5,16,zig=False)
        for a,b in((.55,1.6),(1.2,1.6),(.55,2.25),(1.2,2.25)): cyl('cream',(a,b,1.95),(a,b,2.25),.06)
        ball('yellow',(.87,1.92,2.1),.13);door(.95,1.2);win(1.5,.9,.6);win(2.15,.9,.6);f=Face((.45,.55,.35),(-.6,-1,0),1);f.plate('log',[(-.3,-.2),(.3,-.2),(.3,.22),(-.3,.22)],0,.04);f.plate('dark',[(-.25,-.15),(.25,-.15),(.25,.17),(-.25,.17)],.04,.05)
        for i in range(2): cyl('log',(1.3,.25+.3*i,.1),(2.3,.25+.3*i,.1),.09,cap='end')
    else:
        c=(1.95,1.95);lathe('cream',(*c,0),[(.82,0),(.82,.5),(.74,.75),(.5,1.0),(.2,1.12),(0,1.15)],26);arch(c,.8,math.pi*1.12,.24,.62,'terra','dark',.05);lathe('terra',(*c,1.1),[(.16,0),(.16,.12),(0,.2)],10)
        fence([(.3,.3),(2.7,.3)],.32);fence([(.3,.3),(.3,2.6)],.32);box('log',.55,.7,0,1.2,.95,.14);[ball('yellow',(.65+.12*i,.82,.16),.07,n=5) for i in range(5)]
    if ruin:
        XF.pop();random.seed(v);ell('straw3',(1.55,1.55,0),(1.5,0,0),(0,1.5,0),(0,0,.03),20)
        for x,y,r,h in((1.6,1.0,.95,.42),(.8,1.7,.8,.45),(2.3,1.7,.8,.5),(1.6,2.4,.95,.4),(.5,.8,.42,.22),(2.55,.6,.42,.2)): ell('straw3',(x,y,0),(r,0,0),(0,r*.8,0),(0,0,h),12)
        for x,y,a in((.5,.5,.4),(2.4,.35,2.2)): cyl('log',(x,y,.12),(x+.55*math.cos(a),y+.55*math.sin(a),.3),.06,cap='end')
        for i in range(5): srock(.5+.5*i,.45+.15*(i%2),.06,.1,.8,'rk3',i)
    else: jar(.35,.6,.7) if v!=4 else None;tuft(2.8,.5);tuft(.3,2.7)
def starship():   # 떨어진 별배 (4x4칸): 모래에 비스듬히 박힌 둥근 접시배. 유리 지붕, 금빛 테, 둥근 등, 깨진 옆구리
    from mathutils import Matrix
    PAL.update(hull=(.93,.88,.76),hull2=(.80,.72,.58),glass=(.62,.86,.93));c=(2.05,2.0)
    lathe('straw3',(c[0],c[1],-.02),[(1.95,0),(1.6,.16),(1.1,.34),(.2,.4)],30)
    XF.append(Matrix.Translation((c[0],c[1],.62))@Matrix.Rotation(-.20,4,(1,-1,0))@Matrix.Rotation(.06,4,(1,1,0)))
    lathe('aqua',(0,0,0),[(.2,-.45),(.8,-.36),(1.35,-.12),(1.62,.05)],36);lathe('yellow',(0,0,0),[(1.6,.0),(1.74,.08),(1.74,.2),(1.6,.27)],36);lathe('hull',(0,0,0),[(1.62,.26),(1.3,.5),(.95,.66),(.72,.72)],36);lathe('aqua2',(0,0,0),[(.74,.68),(.8,.76),(.74,.86),(.66,.86)],30)
    lathe('glass',(0,0,.84),[(.68,0),(.66,.22),(.5,.46),(.26,.6),(0,.64)],24)
    for i in range(14):
        a=i*6.283/14;ball('glow' if i%2 else 'red',(1.75*math.cos(a),1.75*math.sin(a),.14),.085,1,6)
    for i in range(10):
        a=i*.6283+.2;cyl('hull2',(1.58*math.cos(a),1.58*math.sin(a),.31),(.78*math.cos(a),.78*math.sin(a),.72),.025,n=5)
    for i in range(6):
        a=i*1.047;cyl('aqua2',(.68*math.cos(a),.68*math.sin(a),.86),(.24*math.cos(a),.24*math.sin(a),1.45),.028,n=5)
    ball('yellow',(0,0,1.52),.09);cyl('log',(0,0,1.5),(.05,0,1.85),.022);ball('red',(.05,0,1.9),.07)
    for a,r in((3.75,1.22),(4.15,1.12)):      # 깨진 틈
        P=[(r*math.cos(a+t)*k,r*math.sin(a+t)*k,.62-.27*(k*r-.95)/.35+.03) for t,k in((-.10,.92),(.02,.84),(.11,.95),(.07,1.08),(.0,1.2),(-.08,1.08))];poly('dark',P,[tuple(range(6))])
    XF.pop()
    for x,y,r in((.35,2.9,.3),(3.5,.7,.28),(1.2,.35,.2)): ell('straw3',(x,y,0),(r*1.6,0,0),(0,r*1.2,0),(0,0,.2),8)
    boulder(.5,.8,.7);boulder(3.4,3.2,.7);obox('aqua',(.75,1.9,.16),(.24,.05,.05),(-.03,.2,.0),(0,0,.03));obox('yellow',(1.75,.45,.12),(.2,.02,.03),(0,.05,.0),(0,0,.03))
def ventmist():   # 안개가 새는 구멍 (2x2칸): 모래 밖으로 나온 휜 금속관과 흰 안개
    PAL.update(mist=(.93,.97,1.0),hull=(.93,.88,.76));c=(1.0,1.0);lathe('straw3',(*c,-.01),[(.85,0),(.6,.12),(.2,.2)],20);cyl('aqua',(1.15,1.15,0),(.95,.95,.62),.27,.27,18,'aqua2');lathe('yellow',(.95,.95,.55),[(.29,0),(.33,.05),(.33,.13),(.27,.16)],18);cyl('dark',(.95,.95,.7),(.95,.95,.715),.24,n=18)
    for x,y,z,r in((.95,.95,.86,.24),(.78,.92,1.05,.22),(1.12,1.0,1.1,.26),(.9,.8,1.28,.22),(1.05,.9,1.42,.18)): ball('mist',(x,y,z),r,.85,8)
    for x,y in((.35,.7),(1.55,.5)): ball('mist',(x,y,.12),.16,.6,7)
    obox('hull',(.4,1.35,.1),(.2,.05,.05),(-.03,.14,0),(0,0,.025));rock(1.6,1.4,1.1);rock(.55,.35,.8)
def merch_tent():   # 상인의 천막 (3x3칸): 보라·주황 줄무늬 둥근 천막 + 양탄자와 물건
    c=(1.75,1.75);tent(c,1.12,.72,2.05,['plum','cream','orange','cream'],16,.05,.10);D=math.pi*1.25
    for i in range(24):
        a=i*.2618;d=abs((a-D+math.pi)%6.283-math.pi)
        if d>.42: P=lambda q,z:(c[0]+1.0*math.cos(q),c[1]+1.0*math.sin(q),z);poly('cream' if i%2 else 'plum3',[P(a,0),P(a+.2618,0),P(a+.2618,.8),P(a,.8)],[(0,1,2,3)])
    lathe('yellow',(*c,2.0),[(.09,0),(.12,.08),(.04,.2),(0,.34)],10);lathe('dark',(*c,0),[(.93,0),(.93,.75)],24)
    for q in(-.5,.5): cyl('log',(c[0]+1.1*math.cos(D+q),c[1]+1.1*math.sin(D+q),0),(c[0]+1.1*math.cos(D+q),c[1]+1.1*math.sin(D+q),.8),.05)
    obox('red',(.72,.72,.02),(.42,.42,0),(-.26,.26,0),(0,0,.015));obox('yellow',(.72,.72,.03),(.34,.34,0),(-.18,.18,0),(0,0,.015));obox('plum',(.72,.72,.04),(.26,.26,0),(-.10,.10,0),(0,0,.015))
    jar(.3,1.55,1.0,'aqua');jar(.5,1.85,.8);box('plank',1.6,.2,0,2.05,.6,.32);box('plank2',1.68,.26,.32,1.98,.54,.5);basket(2.3,.42,1,'orange');cyl('red',(.25,2.3,.1),(.75,2.5,.1),.1,cap='yellow');cyl('aqua',(.3,2.2,.27),(.75,2.4,.27),.09,cap='yellow');lamp(2.7,.6,.8);gem(1.2,.38,.02,.07,'aqua')
def _cube(x0,y0,x1,y1,z0,z1,m='cream',trim='straw3'):
    box(m,x0,y0,z0,x1,y1,z1)
    for a,b in(((x0,y0),(x1,y0)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1)),((x0,y1),(x1,y1))): cyl(trim,(*a,z1+.03),(*b,z1+.03),.075)
def _arch(x,y,z,w,h,left=1,inn='dark',fr='terra'):
    f=Face((x,y,z),(-1,0,0) if left else (0,-1,0),1);P=[(-w,0),(w,0),(w,h*.65)]+[(w*math.cos(a),h*.65+w*1.1*math.sin(a)) for a in(.5,1.05,1.57,2.09,2.64)]+[(-w,h*.65)];f.plate(fr,[(a*1.3,b*1.12) for a,b in P],0,.04);f.plate(inn,P,.04,.055)
def merch_house(ruin=0):   # 상인의 집 (3x3칸): 금빛 양파 지붕 + 줄무늬 가게 차양. ruin=1 은 지붕이 꺼지고 벽이 무너진 모습
    if not ruin:
        _cube(.95,.85,2.65,2.6,0,1.15);_cube(1.45,1.35,2.55,2.5,1.15,1.75);lathe('plum',(2.0,1.93,1.78),[(.42,0),(.56,.18),(.52,.42),(.3,.66),(.1,.84),(.03,1.0)],22);lathe('yellow',(2.0,1.93,1.76),[(.46,0),(.5,.05),(.46,.1)],22);ball('yellow',(2.0,1.93,2.82),.08)
        for i in range(8): a=i*.785;cyl('yellow',(2.0+.56*math.cos(a),1.93+.56*math.sin(a),1.96),(2.0+.3*math.cos(a),1.93+.3*math.sin(a),2.44),.022,n=5)
        _arch(.94,2.15,0,.2,.7,1,'plank');awning(.38,.95,.95,1.85,.74,1.0,['plum','cream','orange','cream'],8)
        for y in(1.0,1.8): cyl('log',(.42,y,0),(.42,y,.74),.04)
        box('plank',.5,1.05,0,.82,1.75,.34);[ball(('red','orange','yellow','leaf')[i%4],(.6+.12*(i%2),1.14+.13*(i//2),.4),.065,n=5) for i in range(9)]
        for x in(1.45,2.15): _arch(x,.84,.42,.14,.42,0,'glow')
        _arch(1.44,1.95,1.28,.11,.3,1,'glow');obox('red',(1.2,1.05,1.12),(.2,0,0),(0,.02,0),(0,0,.0));f=Face((1.8,.83,1.0),(0,-1,0),1);f.disc('yellow',0,0,.14,.14,0,.04);f.disc('red',0,0,.08,.08,.04,.055)
        jar(2.75,.6,.9,'aqua');basket(.35,.6,1,'orange');lamp(.3,2.55,.8);bush(2.5,.35,.6);cyl('red',(.55,.3,.09),(1.05,.3,.09),.09,cap='yellow')
    else:
        import random;r=random.Random(4)
        for x0,y0,x1,y1,z in((.95,.85,1.35,1.0,.85),(1.35,.85,1.8,1.0,.55),(1.8,.85,2.25,1.0,.3),(2.25,.85,2.65,1.0,.72),(.95,1.0,1.1,1.45,.7),(.95,1.45,1.1,1.75,.3),(.95,2.3,1.1,2.6,.95),(2.5,1.0,2.65,2.6,1.05),(1.1,2.45,2.5,2.6,1.2)): box('cream',x0,y0,0,x1,y1,z);box('terra',x0,y0,z,x1,y1,z+.04)
        lathe('plum',(1.75,1.7,.1),[(.42,0),(.56,.18),(.52,.42),(.3,.66)],16);ell('straw3',(1.75,1.75,0),(.8,0,0),(0,.7,0),(0,0,.32),8)
        for a,b in(((1.0,1.3,.1),(2.2,1.9,.95)),((2.3,1.1,.1),(1.5,2.3,.8)),((.4,1.9,.06),(1.1,2.1,.5))): cyl('log2',a,b,.06,cap='end')
        poly('plum3',[(.35,1.0,.05),(.4,1.75,.04),(.98,1.7,.55),(.95,1.05,.6)],[(0,1,2,3)])
        for i in range(10): blk(.3+r.random()*2.4,.25+r.random()*.5,0,.09,.06,('cream','terra')[i%2])
        jar(2.75,.55,.8);ell('straw3',(.5,2.6,0),(.5,0,0),(0,.35,0),(0,0,.24),8)
def sand_pit(lv):   # 모래 채취장: 커다란 모래 더미 + 비스듬한 나무 체 + 물레 두레박
    lathe('straw',(2.0,2.0,0),[(.95,0),(.8,.2),(.55,.62),(.28,1.0),(.08,1.16),(0,1.18)],22);lathe('straw3',(1.1,2.35,0),[(.5,0),(.32,.26),(0,.5)],16)
    obox('plank',(.98,1.15,.62),(.42,0,-.30),(0,.36,0),(.02,0,.03))      # 체
    for i in range(5): cyl('log2',(.6,.85+.15*i,.94),(1.36,.85+.15*i,.38),.018,n=5)
    for y in(.78,1.52): cyl('log',(.56,y,0),(.56,y,.98),.05);cyl('log',(1.4,y,0),(1.4,y,.42),.05);cyl('log',(.52,y,.95),(1.44,y,.33),.045)
    lathe('straw',(.72,1.15,0),[(.3,0),(.16,.2),(0,.3)],12)
    for a in(.6,2.7,4.8): cyl('log',(2.1+.75*math.cos(a),1.1+.55*math.sin(a),0),(2.1,1.1,1.75),.05)
    cyl('rope',(2.1,1.1,1.7),(2.1,1.1,.95),.02);lathe('plank',(2.1,1.1,.68),[(.12,0),(.18,.26)],12);ball('yellow',(2.1,1.1,.95),.14,.6,7);cyl('log2',(2.1,1.0,1.62),(2.1,1.2,1.62),.12,n=12)
    for x,y in((.4,.4),(.68,.34),(.52,.6)): lathe('hide',(x,y,0),[(.12,0),(.16,.1),(.13,.24),(.05,.3),(.09,.36)],10)
    obox('log',(1.5,.45,.3),(.3,.12,.2),(-.015,.03,0),(0,0,.02));tuft(2.8,.4)
    if lv>=2: lathe('straw',(2.6,2.6,0),[(.45,0),(.28,.35),(0,.62)],14);box('plank',1.55,.15,0,2.1,.5,.2);lathe('straw',(1.82,.32,.18),[(.22,0),(.1,.14),(0,.2)],8);[cyl('log2',(x,.12,.1),(x,.18,.1),.1,n=12) for x in(1.65,2.0)]
    if lv>=3:      # 큰 물레바퀴
        for i in range(12): a=i*.5236;b=a+.5236;w=lambda q,k=.62:(1.35+k*math.cos(q),2.62,.72+k*math.sin(q));cyl('log',w(a),w(b),.045);cyl('log2',w(a,.05),w(a),.025,n=5);obox('plank2',w(a),(.07,0,0),(0,.1,0),(0,0,.07))
        lamp(.25,1.9,.75)
    if lv>=4: totem(2.75,.75,1.15,.11);f=Face((2.1,1.1,1.86),(-1,-1,0),1);f.disc('red',0,0,.24,.24,0,.04);f.plate('yellow',[(-.13,.16),(.13,.16),(.02,0),(.13,-.16),(-.13,-.16),(-.02,0)],.04,.07);plume(2.1,1.1,2.02,7,.34)
def marble_shop(lv):   # 대리석 다듬는 집: 하얀 기둥이 두른 둥근 정자 + 청록 고깔 지붕 + 커다란 둥근 숫돌
    c=(1.75,1.75);lathe('block',(*c,0),[(1.2,0),(1.2,.12),(1.08,.12),(1.08,.2),(0,.2)],30)
    for i in range(8): a=i*.7854+.39;x,y=c[0]+.95*math.cos(a),c[1]+.95*math.sin(a);cyl('white' if 'white' in PAL else 'cream',(x,y,.2),(x,y,1.12),.085);cyl('yellow',(x,y,1.08),(x,y,1.16),.12);cyl('block',(x,y,.2),(x,y,.27),.12)
    BAND[0]='cream';ring_=[(1.22,1.14,.98,1.38),(1.02,1.36,.76,1.58),(.8,1.56,.52,1.78),(.56,1.76,.28,1.96),(.32,1.94,.05,2.14)]
    for j,(r0,z0,r1,z1) in enumerate(ring_): ring(c,r0,z0,r1,z1,['aqua','aqua3','aqua2'] if j%2==0 else ['aqua3','aqua'],max(8,24-j*4),.05,j)
    lathe('yellow',(*c,2.1),[(.1,0),(.13,.08),(.04,.2),(0,.3)],10)
    cyl('stone',(1.5,1.35,.62),(1.5,1.55,.62),.36,n=22,cap='stone3');cyl('log',(1.5,1.2,.62),(1.5,1.72,.62),.05);[cyl('log',(1.5+q,y,.2),(1.5,y,.62),.04) for q in(-.22,.22) for y in(1.25,1.66)]
    mblk(.42,.72,0,.2,.15);mblk(.75,.45,0,.19,.14,.3);mblk(.55,.6,.29,.17,.12);obox('snw' if 'snw' in PAL else 'cream',(.3,1.5,.36),(.04,0,.0),(0,.3,0),(.03,0,.32));obox('yellow',(.27,1.5,.03),(.1,0,0),(0,.36,0),(0,0,.03))
    lathe('log',(1.35,.35,0),[(.2,0),(.24,.24),(.2,.24)],14);cyl('water',(1.35,.35,.19),(1.35,.35,.2),.2,n=14);lathe('yellow',(2.55,.5,0),[(.28,0),(.14,.18),(0,.27)],12)
    if lv>=2: mblk(2.72,1.3,0,.18,.14);mblk(2.72,1.75,0,.18,.14,.2);mblk(2.72,1.5,.28,.16,.12);lamp(.3,2.35,.8)
    if lv>=3:      # 다듬어 세운 하얀 소 대신 대리석 병과 금 띠
        lathe('snw' if 'snw' in PAL else 'cream',(.5,2.65,0),[(.2,0),(.12,.12),(.26,.4),(.24,.6),(.1,.74),(.16,.86)],16);lathe('yellow',(.5,2.65,.44),[(.265,0),(.27,.05),(.26,.1)],16)
        for i in range(8): a=i*.7854;x,y=c[0]+1.1*math.cos(a),c[1]+1.1*math.sin(a);poly('red' if i%2 else 'yellow',[(x-.07*math.sin(a),y+.07*math.cos(a),1.12),(x+.07*math.sin(a),y-.07*math.cos(a),1.12),(x+.05*math.cos(a),y+.05*math.sin(a),.9)],[(0,1,2)])
    if lv>=4: totem(2.75,.35,1.1,.1);f=Face((c[0]-.75,c[1]-.75,1.62),(-1,-1,.5),1);f.disc('yellow',0,0,.27,.27,0,.05);f.disc('red',0,0,.2,.2,.05,.065);f.plate('snw' if 'snw' in PAL else 'cream',[(0,.15),(.13,.03),(0,-.15),(-.13,.03)],.065,.1);plume(c[0]-.6,c[1]-.6,1.9,7,.34)
def elephant(st):   # 오아시스의 돌지기 (4x4칸): 0=모래에 묻혀 머리와 코만, 1=누워 자는 금 간 몸, 2=대리석으로 때우고 이마가 빈 몸, 3=깨어나 코를 든 몸. 얼굴은 왼쪽 앞
    SAG['amp']=0;PAL.update(ele=(.86,.64,.42),ele2=(.70,.49,.31),ele3=(.95,.77,.54),tusk=(.97,.94,.85))
    def head(cx,cy,cz,k,eye,up):
        _blob('ele',(cx,cy,cz),(.62*k,.70*k,.68*k),10,.8);_blob('ele3',(cx-.18*k,cy,cz+.42*k),(.46*k,.52*k,.26*k),8,.8)
        for q in(-1,1):
            ell('ele2',(cx+.22*k,cy+q*.98*k,cz-.02*k),(.10*k,q*.06,0),(0,.58*k,.10*k),(0,0,.66*k),9);ell('aqua3',(cx+.14*k,cy+q*.99*k,cz-.05*k),(.10*k,q*.06,0),(0,.40*k,.08*k),(0,0,.46*k),8)
            if eye: ball('hole',(cx-.50*k,cy+q*.37*k,cz+.05*k),.135*k,1.2,12);ball('snw',(cx-.615*k,cy+q*.37*k+.035,cz+.115*k),.045*k,1,8);ball('eye',(cx-.60*k,cy+q*.37*k-.035,cz-.01*k),.035*k,1,8)
            else: _blob('hole',(cx-.56*k,cy+q*.36*k,cz+.06*k),(.05*k,.15*k,.03*k),5,.8)
            cyl('tusk',(cx-.42*k,cy+q*.34*k,cz-.34*k),(cx-.92*k,cy+q*.40*k,cz-.26*k),.085*k,.03*k,9)
        z0=cz-.10*k;P=[(cx-.52*k,cz-.14*k),(cx-.80*k,cz-.42*k),(cx-1.02*k,cz-.58*k),(cx-1.26*k,cz-.42*k),(cx-1.34*k,cz-.05*k),(cx-1.26*k,cz+.36*k),(cx-1.36*k,cz+.62*k)] if up else [(cx-.52*k,cz-.14*k),(cx-.74*k,cz-.42*k),(cx-.86*k,cz-.62*k),(cx-1.10*k,cz-.70*k),(cx-1.36*k,cz-.68*k),(cx-1.52*k,cz-.50*k)]
        for i,(a,b) in enumerate(zip(P,P[1:])):
            r=.23*k*(1-i*.075);cyl('ele' if i%2 else 'ele3',(a[0],cy,a[1]),(b[0],cy,b[1]),r,r*.93,12);ball('ele2',(b[0],cy,b[1]),r*.95,1,8)
        f=Face((cx-.60*k,cy,cz+.40*k),(-1,0,.45),1);f.disc('yellow',0,0,.20*k,.20*k,-.04,.05);f.disc('rune' if eye else 'hole',0,0,.13*k,.13*k,.05,.10)
        if eye: ball('rune',(cx-.66*k,cy,cz+.43*k),.13*k,1,8)
        for q in(-1,1): ell('yellow',(cx-.36*k,cy+q*.42*k,cz+.44*k),(.10*k,.0,.03),(0,.22*k,-.10*k*q*q),(0,0,.045),6)
    if st==0:
        lathe('straw3',(2.35,2.1,0),[(1.75,0),(1.45,.22),(1.0,.62),(.5,.86),(0,.92)],30);lathe('straw',(1.0,2.0,0),[(.95,0),(.6,.2),(0,.3)],20)
        head(1.85,2.0,.78,1.0,0,0);ell('straw3',(2.05,2.0,1.42),(.55,0,0),(0,.62,0),(0,0,.14),8);ell('straw3',(1.95,2.95,.42),(.55,0,0),(0,.42,0),(0,0,.36),8);ell('straw3',(.95,2.55,.10),(.5,0,0),(0,.36,0),(0,0,.26),8)
        _blob('ele2',(2.95,2.1,.75),(.55,.62,.42),8,.8);fac_g(3.4,1.0,0,.28,.3,3);tuft(.5,1.0)
    else:
        up=st==3
        if up:      # 앉은 몸, 앞발 세움
            _blob('ele',(2.65,2.0,1.0),(.92,.95,.98),11,.85)
            for q in(-1,1): _blob('ele2',(1.85,2+q*.48,.55),(.27,.27,.58),8,.7);_blob('ele3',(1.78,2+q*.48,.12),(.34,.32,.13),7,.7);_blob('ele2',(2.5,2+q*.92,.38),(.62,.34,.38),8,.7);_blob('ele3',(1.98,2+q*1.0,.2),(.2,.28,.2),6,.7)
            head(1.75,2.0,2.05,.98,1,1);bz=1.86
        else:       # 엎드려 자는 몸
            _blob('ele',(2.55,2.0,.72),(1.12,.98,.74),11,.8)
            for q in(-1,1): _blob('ele2',(1.45,2+q*.72,.24),(.62,.26,.24),8,.7);_blob('ele3',(.90,2+q*.72,.22),(.16,.25,.22),6,.7);_blob('ele2',(3.0,2+q*.88,.34),(.55,.30,.34),8,.7)
            head(1.45,2.0,1.06,.98,0,0);bz=1.42
        yy=.97 if up else 1.0;ell('aqua',(2.65,2.0,bz-.44),(.46,0,0),(0,yy,0),(0,0,.50),10);[ell('yellow',(2.65+d,2.0,bz-.44),(.06,0,0),(0,yy*.97,0),(0,0,.49),10) for d in(-.42,.42)];[ell('yellow',(2.65,2.0+q*.0,bz-.0),(.12,0,0),(0,.12,0),(0,0,.09),6) for q in(0,)]      # 등 덮개
        if st==1:
            def crack(P):
                for a,b in zip(P,P[1:]): cyl('ele2',a,b,.034,n=6);cyl('hole',a,b,.022,n=5)
            on=lambda a,z,r=1.0:(2.55+1.13*r*math.cos(a)*math.sqrt(max(0,1-((z-.72)/.76)**2)),2.0+.995*r*math.sin(a)*math.sqrt(max(0,1-((z-.72)/.76)**2)),z)      # 몸통 겉면
            for a0,z0,d in((-1.95,1.25,.16),(-1.25,1.05,-.14),(-.75,1.2,.12)): crack([on(a0+d*q*(1 if q%2 else .4),z0-.17*q) for q in range(5)])
            crack([(1.62,1.46,1.52),(1.44,1.40,1.40),(1.50,1.31,1.26),(1.34,1.36,1.10)]);crack([(1.50,1.02,.46),(1.36,1.0,.38),(1.42,.98,.24)])
            lathe('straw3',(3.3,3.0,0),[(.7,0),(.4,.3),(0,.42)],14);lathe('straw3',(3.3,.75,0),[(.45,0),(.2,.18),(0,.24)],12);srock(2.0,.42,.05,.15,.8,'rk',5);srock(.6,3.05,.05,.17,.8,'rk3',6);srock(2.3,.36,.03,.09,.8,'rk3',8)
        else:
            PT=[((2.65,2.0,1.0),(.92,.95,.98),A) for A in((-1.95,1.05,.22),(-1.35,.62,.20),(-.8,1.15,.17))]+[((1.75,2.0,2.05),(.62*.98,.70*.98,.68*.98),(-2.05,2.42,.13))] if up else [((2.55,2.0,.72),(1.12,.98,.74),A) for A in((-1.95,.92,.22),(-1.3,.62,.20),(-.8,.98,.17))]+[((1.45,2.0,1.06),(.62*.98,.70*.98,.68*.98),(-2.05,1.42,.13))]
            for C,E,(a,z,r) in PT:      # 겉면에 딱 붙은 납작한 대리석 조각
                w=math.sqrt(max(.05,1-((z-C[2])/E[2])**2));q=V((C[0]+E[0]*1.0*w*math.cos(a),C[1]+E[1]*w*math.sin(a),z));nn=V(((q.x-C[0])/E[0]**2,(q.y-C[1])/E[1]**2,(q.z-C[2])/E[2]**2)).normalized();f=Face(q,nn,1)
                pts=[(r*(1+.22*math.sin(5*t+a*3))*math.cos(t),r*(.85+.2*math.cos(3*t))*math.sin(t)) for t in[i*.785 for i in range(8)]];f.plate('mar2',[(x*1.12,y*1.12) for x,y in pts],-.12,.03);f.plate('mar',pts,.0,.05)
            for x,y,c in((.45,1.0,'pink'),(.5,3.1,'yellow'),(2.0,.45,'red'),(3.3,.6,'pink')): tuft(x,y);ball(c,(x,y,.2),.08,1,6)
        if up:
            for i,(x,y) in enumerate(((2.45,1.7),(2.8,2.2),(2.6,2.45),(2.9,1.6),(2.4,2.1))): tuft(x,y,.1);ball(('pink','yellow','red')[i%3],(x,y,bz+.12),.10,.8,6)
def mansion(lv):   # 큰 저택 (3x3칸): 사람이 사는 커다란 찻주전자. 주둥이는 왼쪽, 손잡이는 오른쪽, 뚜껑은 다락방
    PAL.update(pot1=(.95,.90,.78),pot2=(.90,.42,.34),pot3=(.98,.66,.52));c=(1.7,1.7)
    lathe('stone',(*c,0),[(1.12,0),(1.12,.12),(1.0,.16)],26);lathe('pot1',(*c,.10),[(.98,0),(1.06,.16),(1.14,.45),(1.12,.78),(.94,1.10),(.62,1.30)],72);lathe('pot2',(*c,.14),[(1.13,.38),(1.17,.45),(1.17,.60),(1.14,.66)],72)
    lathe('pot2',(*c,1.42),[(.66,0),(.70,.08),(.60,.26),(.40,.44),(.16,.54),(0,.56)],64);lathe('yellow',(*c,1.40),[(.68,0),(.73,.04),(.68,.09)],26);lathe('yellow',(*c,1.96),[(.07,0),(.15,.09),(.15,.17),(.06,.25),(0,.27)],12)
    for i in range(16):      # 몸통 위쪽에 두른 파란 꽃무늬
        a=i*.3927+.2;w=V((math.cos(a),math.sin(a),.42)).normalized();f=Face((c[0]+1.075*math.cos(a),c[1]+1.075*math.sin(a),1.06),w,1)
        if i%2: [f.disc('indigo',.055*math.cos(t),.055*math.sin(t),.036,.036,.0,.03) for t in(0,1.257,2.513,3.77,5.03)];f.disc('yellow',0,0,.03,.03,.03,.045)
        else: f.disc('leaf',-.05,0,.05,.022,0,.03,.6);f.disc('leaf',.05,0,.05,.022,0,.03,-.6)
    u=(-.707,.707);S=[(1.05,.62),(1.38,.76),(1.55,1.05),(1.72,1.32)]      # 주둥이 = 굴뚝
    for i,(a,b) in enumerate(zip(S,S[1:])): cyl('pot1',(c[0]+u[0]*a[0],c[1]+u[1]*a[0],a[1]),(c[0]+u[0]*b[0],c[1]+u[1]*b[0],b[1]),(.27,.2,.15)[i],(.2,.15,.13)[i],14)
    a=S[-1];cyl('yellow',(c[0]+u[0]*(a[0]-.03),c[1]+u[1]*(a[0]-.03),a[1]-.05),(c[0]+u[0]*(a[0]+.03),c[1]+u[1]*(a[0]+.03),a[1]+.05),.16,n=14)
    H=[(1.0,1.12),(1.35,1.22),(1.6,1.0),(1.6,.72),(1.38,.5),(1.08,.5)]
    for p,q in zip(H,H[1:]): cyl('pot2',(c[0]-u[0]*p[0],c[1]-u[1]*p[0],p[1]),(c[0]-u[0]*q[0],c[1]-u[1]*q[0],q[1]),.085,n=10);ball('pot2',(c[0]-u[0]*q[0],c[1]-u[1]*q[0],q[1]),.085,1,6)
    f=arch(c,1.12,math.pi*1.25,.25,.72,'log','plank',.05);f.disc('yellow',.13,.32,.03,.03,.02,.05)
    for an in(math.pi*1.02,math.pi*1.48):
        g=Face((c[0]+1.12*math.cos(an),c[1]+1.12*math.sin(an),.98),(math.cos(an),math.sin(an),.25),1);g.disc('log',0,0,.19,.19,-.03,.05);g.disc('glow',0,0,.14,.14,.05,.065);g.plate('log',[(-.014,-.14),(.014,-.14),(.014,.14),(-.014,.14)],.065,.08);g.plate('log',[(-.14,-.014),(.14,-.014),(.14,.014),(-.14,.014)],.065,.08)
    h=Face((c[0]-.42,c[1]-.42,1.62),(-.7,-.7,.35),1);h.disc('yellow',0,0,.15,.15,-.05,.05);h.disc('glow',0,0,.11,.11,.05,.065)
    for i in range(3): cyl('stone',(.68-.2*i,.68-.2*i,0),(.68-.2*i,.68-.2*i,.05),.15,n=9)
    lv<4 and bush(.3,1.35,.7);bush(1.4,.28,.7,'yellow');lv<3 and jar(2.55,.4,.8,'aqua');tuft(.3,2.6)
    if lv>=2: fence([(.2,2.9),(.2,2.05)],.28);[ball(('orange','mel2')[i%2],(.45+.2*(i%2),2.3+.2*(i//2),.08),.09,n=6) for i in range(4)];lamp(.9,.25,.6)
    if lv>=3: lathe('pot3',(2.55,.6,0),[(.0,0),(.26,0),(.32,.2),(.26,.36),(.3,.4)],16);lathe('pot1',(2.55,.6,.36),[(.2,0),(.2,.02),(0,.02)],16);lathe('pot2',(2.72,1.12,0),[(.16,0),(.22,.16),(.18,.3)],14);[ball(('pink','yellow','red')[i%3],(2.72+.1*math.cos(i*1.3),1.12+.1*math.sin(i*1.3),.34),.075,1,6) for i in range(5)]
    if lv>=4: totem(.32,1.42,1.05,.1);plume(c[0]-.35,c[1]-.35,1.95,7,.36);[ball(('pink','yellow','red')[i%3],(c[0]+1.2*math.cos(math.pi*1.25+q),c[1]+1.2*math.sin(math.pi*1.25+q),.98),.085,1,6) for i,q in enumerate((-.34,-.2,-.06,.08,.22,.36))]
def post_office():   # 우체국 (3x3칸): 새들이 드나드는 둥근 비둘기 탑 + 편지 창구
    c=(1.95,1.95);PAL.update(tw=(.96,.91,.80))
    lathe('stone',(*c,0),[(.98,0),(.98,.14),(.88,.2)],24);lathe('tw',(*c,.16),[(.86,0),(.78,.6),(.72,1.3),(.74,1.72)],26);lathe('log',(*c,1.02),[(.77,0),(.86,.03),(.86,.1),(.77,.12)],24);lathe('log',(*c,1.80),[(.74,0),(.88,.04),(.88,.1),(.74,.12)],24)
    BAND[0]='cream'
    for j,(r0,z0,r1,z1) in enumerate([(1.02,1.84,.80,2.10),(.84,2.06,.60,2.32),(.62,2.28,.36,2.56),(.38,2.52,.06,2.86)]): ring(c,r0,z0,r1,z1,['indigo','indigo3','indigo2'] if j%2==0 else ['indigo3','indigo'],max(8,20-j*4),.05,j)
    ball('yellow',(*c,2.92),.09)
    for z,A0 in((1.24,(3.35,3.75,4.15,4.55)),(1.52,(3.15,3.55,3.95,4.35,4.75))):
        for a in A0: f=Face((c[0]+.73*math.cos(a),c[1]+.73*math.sin(a),z),(math.cos(a),math.sin(a),0),1);f.disc('terra',0,0,.105,.115,-.02,.04);f.disc('dark',0,0,.07,.08,.04,.055);cyl('log',f.p(0,-.13,0),f.p(0,-.13,.13),.018,n=5)
    def bird(x,y,z,k=1): ell('snw',(x,y,z),(-.11*k,-.02,.02),(.02,.075*k,0),(0,0,.075*k),7);ball('snw',(x-.09*k,y-.03*k,z+.09*k),.055*k,1,6);cyl('orange',(x-.14*k,y-.04*k,z+.085*k),(x-.19*k,y-.055*k,z+.075*k),.016*k,.003,5);ball('black',(x-.125*k,y-.075*k,z+.105*k),.012*k,1,4);cyl('snw',(x+.09*k,y+.02,z),(x+.21*k,y+.05,z+.03),.045*k,.02,6)
    bird(1.28,1.55,1.30,1.25);bird(1.7,1.12,1.60,1.25);bird(1.35,1.8,2.16,1.2);bird(.42,1.15,.62,1.3)
    arch(c,.84,math.pi*1.12,.21,.62,'log','plank',.05)
    box('plank',.95,.38,0,2.15,.62,.5);box('plank2',.88,.32,.5,2.22,.68,.57)      # 편지 창구
    for i in range(6): obox('cream' if i%2 else 'snw',(1.1+.17*i,.5,.60+.012*(i%3)),(.08,.02,0),(-.01,.05,0),(0,0,.012));ball('red',(1.1+.17*i,.48,.62+.012*(i%3)),.02,1,5)
    for x in(.92,2.18): cyl('log',(x,.34,0),(x,.34,1.02),.045)
    slope((2.3,.16,1.0),(.8,.16,1.0),(2.3,.80,1.22),(.8,.80,1.22),3,band=None,seed=5)
    cyl('log',(.42,1.15,0),(.42,1.15,.52),.05);box('red',.22,.98,.32,.62,1.32,.56)      # 우체통
    f=Face((1.55,.28,.27),(0,-1,0),1);f.plate('snw',[(-.2,-.13),(.2,-.13),(.2,.13),(-.2,.13)],0,.03);f.plate('red',[(-.2,.13),(.2,.13),(0,-.03)],.03,.04)
    box('plank',2.4,.35,0,2.75,.7,.28);box('plank2',2.45,.4,.28,2.7,.65,.46);basket(.45,2.0,1.1,'cream');bush(.35,2.6,.7,'yellow');tuft(2.8,1.1)
def hotel(lv):   # 호텔 (4x4칸): 테라스가 층층이 물러나는 사막 숙소 + 물놀이 연못 + 줄무늬 파라솔
    def umb(x,y,z,k=1,col=('red','cream')): cyl('log',(x,y,z),(x,y,z+.55*k),.025,n=6);tent((x,y),.34*k,z+.46*k,z+.68*k,list(col),10,.02,.03)
    def palm_(x,y,z,h):
        for i in range(5): cyl('bark' if i%2 else 'log2',(x+.02*i,y,z+h*i/5),(x+.02*i+.02,y,z+h*(i+1)/5),.06-.005*i,n=8)
        for i in range(8): a=i*.785;t=V((x+.1,y,z+h));e=t+V((.45*math.cos(a),.45*math.sin(a),-.10));m_=(t+e)/2+V((0,0,.12));w=V((-math.sin(a),math.cos(a),0))*.09;poly('palm' if i%2 else 'palm2',[t,m_+w,e,m_-w],[(0,1,2,3)])
    x0=1.25;_cube(x0,.75,3.75,3.75,.0,1.0);_cube(1.85,1.35,3.7,3.7,1.0,1.85)
    for y in(1.15,2.95,3.42): _arch(x0,y,.18,.15,.55,1,'glow')
    _arch(x0,2.05,0,.30,.86,1,'plank');awning(.55,x0,1.55,2.55,.90,1.12,['aqua','cream'],8);[cyl('log',(.6,y,0),(.6,y,.88),.04) for y in(1.58,2.52)]
    for x in(1.7,2.35,3.0,3.5): _arch(x,.75,.18,.15,.55,0,'glow')
    for y in(1.75,2.4,3.05): _arch(1.85,y,1.06,.14,.52,1,'glow')
    for x in(2.3,2.9,3.4): _arch(x,1.35,1.06,.14,.52,0,'glow')
    for (P,nrm) in(((x0,3.18,.78),(-1,0,0)),((x0,1.32,.22),(-1,0,0)),((2.05,.75,.80),(0,-1,0)),((3.28,.75,.2),(0,-1,0)),((1.85,2.75,1.70),(-1,0,0)),((3.15,1.35,1.70),(0,-1,0))):
        f=Face(P,nrm,1)
        for i,(a,b) in enumerate(((-.12,.05),(.02,.05),(.13,.05),(-.05,-.03),(.08,-.03),(-.0,-.10))): f.plate('terra' if i%3 else 'sand2',[(a-.055,b-.028),(a+.055,b-.028),(a+.055,b+.028),(a-.055,b+.028)],-.02,.02)
    f=Face((1.2,2.05,1.38),(-1,0,0),1)      # 불가사리 간판
    f.disc('aqua2',0,0,.36,.36,0,.05);f.plate('orange',[((.32 if i%2==0 else .13)*math.sin(i*.628),(.32 if i%2==0 else .13)*math.cos(i*.628)) for i in range(10)],.05,.12)
    lathe('block',(.66,.62,0),[(.56,0),(.56,.12),(.45,.12),(.45,.06)],40);cyl('water',(.66,.62,.05),(.66,.62,.08),.46,n=40)
    umb(1.5,3.3,1.0,1.0);palm_(3.3,.35,0,1.05);jar(2.5,.45,.9,'aqua');bush(.35,3.4,.9);tuft(.3,2.9);obox('terra',(2.75,2.52,1.855 if lv<3 else 1.0),(.84,0,0),(0,1.08,0),(0,0,.012));obox('terra',(2.5,.98 if 0 else 1.05,1.012),(1.18,0,0),(0,.22,0),(0,0,.012));obox('terra',(1.55,2.25,1.012),(.22,0,0),(0,1.42,0),(0,0,.012))
    if lv<3:      # 옥상 쉼터
        obox('red',(2.6,2.3,1.885),(.42,0,0),(0,.62,0),(0,0,.012));obox('yellow',(2.6,2.3,1.895),(.32,0,0),(0,.50,0),(0,0,.012));obox('plum',(2.6,2.3,1.905),(.20,0,0),(0,.36,0),(0,0,.012))
        for x,y,q in((2.35,2.75,'aqua'),(2.85,2.75,'orange'),(2.3,1.85,'yellow')): ell(q,(x,y,1.96),(.13,0,0),(0,.12,0),(0,0,.07),7)
        for x,y in((3.45,1.6),(3.45,3.4),(2.1,3.45)): lathe('clay',(x,y,1.86),[(.09,0),(.14,.16),(.12,.2)],14);ball('leaf',(x,y,2.16),.17,.95,7);ball('mel2',(x-.05,y-.06,2.22),.1,.9,6)
    for x in(3.45,): lathe('clay',(x,1.08,1.0),[(.08,0),(.12,.14),(.1,.18)],14);ball('leaf',(x,1.08,1.28),.15,.95,7)
    obox('plank',(1.75,.42,.16),(.20,.02,.0),(0,.11,0),(0,0,.03));obox('red',(1.75,.42,.20),(.18,.02,0),(0,.10,0),(0,0,.02))
    if lv>=2: umb(2.1,.98,1.0,.95,('aqua','cream'));umb(.32,1.42,0,.9,('yellow','cream'));lamp(.3,2.6,.7)
    if lv>=3: _cube(2.45,1.95,3.65,3.65,1.85,2.55);[_arch(2.45,y,1.9,.13,.48,1,'glow') for y in(2.35,2.8,3.25)];[_arch(x,1.95,1.9,.13,.48,0,'glow') for x in(2.8,3.25)];lathe('aqua',(3.05,2.8,2.55),[(.5,0),(.48,.18),(.34,.38),(.12,.5),(0,.52)],22);lathe('yellow',(3.05,2.8,3.05),[(.05,0),(.09,.07),(.03,.16),(0,.24)],10)
    if lv>=4: totem(.3,2.95,1.2,.12);palm_(3.35,1.62,1.85,.75);[Face((x0-.02,y,1.02),(-1,0,0),1).plate(('red','yellow')[i%2],[(-.07,0),(.07,0),(0,-.18)],0,.03) for i,y in enumerate((.9,1.12,1.34,2.76,2.98,3.2,3.42,3.6))];plume(1.18,2.05,1.72,7,.36);umb(2.3,1.62,1.85,.8,('orange','cream'))
def hqx(lv):   # 본관 6~8: 5레벨 본관에 하얀 돌기둥, 청록 지붕 탑, 황금 장식을 덧붙임
    B.hq(5)
    PAL.update(wh=(.94,.93,.95))
    for y in(1.28,2.72): cyl('wh',(.80,y,.3),(.80,y,1.3),.13,n=14);cyl('yellow',(.80,y,1.2),(.80,y,1.3),.17,n=14);cyl('yellow',(.80,y,.3),(.80,y,.38),.17,n=14)
    def turret(x,y,r,z0,z1):
        cyl('wh',(x,y,z0),(x,y,z1),r,n=18);cyl('yellow',(x,y,z1-.08),(x,y,z1+.02),r+.06,n=18);BAND[0]='cream'
        for j in range(4): a=1-j/4;b=1-(j+1)/4;ring((x,y),(r+.18)*a+.02,z1+.16*j*1.5,(r+.18)*b+.02,z1+.16*(j+1)*1.5+.03,['aqua','aqua3'] if j%2 else ['aqua3','aqua2'],max(7,16-3*j),.04,j)
        ball('yellow',(x,y,z1+1.0),.08);[ (lambda f:(f.disc('yellow',0,0,.13,.16,-.03,.04),f.disc('glow',0,0,.09,.12,.04,.055)))(Face((x+r*math.cos(a),y+r*math.sin(a),z1-.42),(math.cos(a),math.sin(a),0),1)) for a in(math.pi*1.08,math.pi*1.42)]
    turret(3.35,.62,.40,0,2.05);[box('cream' if i%2 else 'red',.0+.0*i,1.72,.0,.42,2.28,.0+.02) for i in range(1)]
    if lv>=7: turret(1.45,3.42,.40,0,2.05);[blk(x,y,0,.17,.14,'wh') for x,y in((2.2,.16),(2.62,.14))]
    if lv>=8:
        f=Face((1.02,2.0,2.35),(-1,0,.6),1);f.disc('yellow',0,0,.42,.42,.02,.10);f.disc('rune',0,0,.24,.24,.10,.16);[f.plate('yellow',[(.4*math.cos(a-.16),.4*math.sin(a-.16)),(.66*math.cos(a),.66*math.sin(a)),(.4*math.cos(a+.16),.4*math.sin(a+.16))],0,.06) for a in[i*.785 for i in range(8)]]
        for y in(1.0,3.0): cyl('yellow',(.3,y,.0),(.3,y,.55),.05);ball('rune',(.3,y,.64),.13,1.3,8)
G={'altar':(altar,2,1,1.0),'school':(school,3,1,1.0),'hermit_hut':(hermit,2,1,1.1875),'stonehenge_ruin':(lambda:henge(0),3,1,1.0),'stonehenge':(lambda:henge(1),3,1,1.0),'raft_ruin':(lambda:raft(0),3,0,1.0),'raft':(lambda:raft(1),3,0,1.0),
 'column':(column,1,0,1.5),'idol':(idol,1,0,1.5),'brazier':(brazier,1,0,1.5),'bloom_tree':(bloom,1.25,0,1.25)}
for l in(1,2,3,4): G[f'stone_mill_{l}']=(lambda l=l:stone_mill(l),3,1,1.0);G[f'pig_farm_{l}']=(lambda l=l:pig_farm(l),3,1,1.0);G[f'bathhouse_{l}']=(lambda l=l:bathhouse(l),3,1,1.0);G[f'cozy_house_{l}']=(lambda l=l:cozy_house(l),2,1,1.1875)
for l in range(1,8): G[f'warehouse_{l}']=(lambda l=l:warehouse(l),3,1,1.0)
for l in(1,2,3,4): G[f'quarry_{l}']=(lambda l=l:quarry(l),3,1,1.0);G[f'lumber_mill_{l}']=(lambda l=l:lumber_mill(l),3,1,1.0)
for l in(1,2,3,4,5): G[f'house_{l}']=(lambda l=l:house(l),2,1,1.1875)
G['music_house']=(lambda:drumhouse(1),3,1,1.0);G['music_ruin']=(lambda:drumhouse(0),3,1,1.0)
for l in(1,2): G[f'zeppelin_harbor_{l}']=(lambda l=l:harbor(l),3,1,1.0)
for l in(1,2,3,4): G[f'marble_pit_{l}']=(lambda l=l:marble_pit(l),3,1,1.0)
for l in(2,3,4): G[f'theater_{l}']=(lambda l=l:theaterx(l),3,1,1.0)
G['marble_rock']=(marble_rock,2,0,1.0);G['marble_rock_b']=(marble_rock_b,2,0,1.0);G['stonehenge2']=(henge2,3,1,1.0);G['zeppelin_harbor_3']=(harbor3,3,1,1.0)
G['ice_ship']=(iceship,4,0,1.0);G['airship']=(airship,3,0,1.0);G['igloo']=(igloo,2,0,1.0)
for i,n in enumerate(('idol_broken','idol_mended','idol_awake')): G[n]=(lambda i=i:giant(i),4,0,1.0)
G['captain_tent']=(captent,3,0,1.0);G['rockslide']=(slide,3,0,1.0);G['rockslide_b']=(lambda:slide(1),3,0,1.0);G['leaf_ship']=(lambda:iceship(1),4,0,1.0)
G['theater']=(theater,3,1,1.0)
for v in(1,2,3,4): G[f'sand_house_{v}']=(lambda v=v:adobe(v),3,1,1.0);G[f'sand_ruin_{v}']=(lambda v=v:adobe(v,1),3,0,1.0)
for l in(1,2,3,4): G[f'cottage_{l}']=(lambda l=l:cottage(l),3,1,1.0)
for l in(1,2,3,4): G[f'shaman_shop_{l}']=(lambda l=l:shaman_shop(l),2,1,1.1875)
G['star_ship']=(starship,4,0,1.0);G['mist_vent']=(ventmist,2,0,1.0);G['merchant_tent']=(merch_tent,3,1,1.0);G['merchant_house']=(merch_house,3,1,1.0);G['merchant_ruin']=(lambda:merch_house(1),3,0,1.0)
for l in(1,2,3,4): G[f'sand_pit_{l}']=(lambda l=l:sand_pit(l),3,1,1.0);G[f'marble_shop_{l}']=(lambda l=l:marble_shop(l),3,1,1.0)
for i in range(4): G[f'guardian_{i+1}']=(lambda i=i:elephant(i),4,0,1.0)
for l in(1,2,3,4): G[f'mansion_{l}']=(lambda l=l:mansion(l),3,1,1.0);G[f'hotel_{l}']=(lambda l=l:hotel(l),4,1,1.0)
G['post_office']=(post_office,3,1,1.0)
for l in(6,7,8): G[f'main_{l}']=(lambda l=l:hqx(l),4,1,1.0)
def roadtile(k,v):   # 길 한 칸: 가장자리까지 꽉 찬 납작한 바닥이라 이어 놓으면 이어짐. k=0 조약돌 흙길, 1 넓적한 돌길
    import random;r=random.Random(10*k+v);poly('mud' if k==0 else 'block2',[(0,0,0),(1,0,0),(1,1,0),(0,1,0)],[(0,1,2,3)])
    n=5 if k==0 else 3
    for i in range(n):
        for j_ in range(n):
            q=.5/n;x=(i+.5)/n;y=(j_+.5)/n
            if k==0: a=r.random()*3;ell(('sand','sand2','stone3')[r.randrange(3)],(x+(r.random()-.5)*.04,y+(r.random()-.5)*.04,.0),(q*(.78+.12*r.random()),0,0),(0,q*(.7+.16*r.random()),0),(0,0,.022),7)
            else: obox(('block','stone3','block')[r.randrange(3)],(x,y,.012),(q*.90,.006*(r.random()-.5),0),(0,q*.90,0),(0,0,.014))
def road3(k):   # 3x3칸 길바닥: 한 번에 뽑아 아홉 칸으로 잘라 쓰면 어디를 이어도 무늬가 맞음
    import random;r=random.Random(k);poly('mud' if k==0 else 'stone2',[(0,0,0),(3,0,0),(3,3,0),(0,3,0)],[(0,1,2,3)])
    if k==0:      # 다져진 흙길: 옅은 흙 얼룩 + 드문드문 박힌 잔돌
        PAL.update(so=(.70,.50,.33),so2=(.76,.56,.38),so3=(.64,.45,.30),peb=(.74,.66,.56),peb2=(.62,.55,.48));poly('so',[(0,0,.001),(3,0,.001),(3,3,.001),(0,3,.001)],[(0,1,2,3)])
        for i in range(260): x,y=.05+r.random()*2.9,.05+r.random()*2.9;a=.02+.03*r.random();ell(('so2','so3')[i%2],(x,y,.0),(a,0,0),(0,a,0),(0,0,.006),5)
        for i in range(60): x,y=.06+r.random()*2.88,.06+r.random()*2.88;a=.028+.045*r.random();ell(('peb','peb2','so2')[i%3],(x,y,.0),(a,.01,0),(0,a*.8,0),(0,0,a*.45),7)
        return
    n=6;q=1.5/n
    for i in range(n):
        for j_ in range(n):
            x=(i+.5)*3/n;y=(j_+.5)*3/n;obox(('block','stone3','block2')[r.randrange(3)],(x,y,.012),(q*.93,.008*(r.random()-.5),0),(0,q*.93,0),(0,0,.014))
G['road3']=(lambda:road3(0),3,0,1.0);G['wide_road3']=(lambda:road3(1),3,0,1.0)
def dolphin(st):   # 산호고리 섬의 누이 돌지기 (4x4칸): 0=이끼와 해초에 덮여 잠든 돌고래, 1=닦아 낸 몸(눈 감음, 둘레 산호는 하얗게 질림), 2=깨어나 고개 든 몸(산호에 색이 돌아옴). 얼굴은 왼쪽 앞
    SAG['amp']=0;PAL.update(dol=(.46,.70,.80),dol2=(.33,.55,.68),dol3=(.62,.83,.90),bel=(.95,.93,.88),cor=(.95,.45,.52),cor2=(1,.66,.35),cor3=(.70,.42,.80),wh=(.95,.93,.90),pk=(.93,.76,.70),pk2=(.82,.62,.57),pk3=(.98,.85,.79),moss=(.40,.58,.24),moss2=(.30,.47,.20))
    lathe('pk',(2,2,0),[(1.78,0),(1.72,.16),(1.50,.30),(0,.34)],26);lathe('pk3',(2.05,2,.30),[(1.40,0),(1.28,.12),(0,.14)],24)
    for i in range(13): a=i*.483;_blob(('pk2','pk','pk3')[i%3],(2+1.66*math.cos(a),2+1.66*math.sin(a),.12),(.24,.24,.17),6,.75)
    up=st==2;B=[(3.15,2.0,.95,.30),(2.75,2.0,.95,.52),(2.25,2.0,1.02,.68),(1.75,2.0,1.10 if not up else 1.35,.70),(1.28,2.0,1.10 if not up else 1.80,.62)]
    for i,(a,b) in enumerate(zip(B,B[1:])):
        for q in range(5):
            t=q/4;c=[a[k]+(b[k]-a[k])*t for k in range(4)];ell('dol',(c[0],c[1],c[2]),(.34,0,0),(0,c[3],0),(0,0,c[3]*.86),12);ell('bel',(c[0]-.03,c[1],c[2]-c[3]*.22),(.33,0,0),(0,c[3]*.90,0),(0,0,c[3]*.70),10)
    hx,hz=B[-1][0],B[-1][2];_blob('dol',(hx-.12,2,hz+.08),(.60,.64,.60),12,.9);ell('dol3',(hx-.42,2,hz+.24),(.30,0,.05),(0,.42,0),(0,0,.24),10)
    cyl('dol',(hx-.52,2,hz-.10),(hx-1.06,2,hz-.16),.25,.13,12);ball('dol3',(hx-1.06,2,hz-.16),.135,1,8);cyl('bel',(hx-.50,2,hz-.24),(hx-.98,2,hz-.27),.19,.10,12)
    for q in(-1,1):
        if up: ball('hole',(hx-.50,2+q*.44,hz+.06),.115,1.2,12);ball('snw',(hx-.59,2+q*.44+.03,hz+.12),.04,1,8)
        else: _blob('hole',(hx-.54,2+q*.43,hz+.04),(.05,.12,.025),5,.8)
        ell('cor',(hx-.50,2+q*.50,hz-.12),(.05,0,0),(0,.09,0),(0,0,.05),6)
        poly('dol2',[(1.75,2+q*.55,.85),(2.15,2+q*.60,.85),(2.35,2+q*1.25,.40),(1.95,2+q*1.15,.44)],[(0,1,2,3),(3,2,1,0)]);ell('dol2',(2.02,2+q*.88,.62),(.24,0,0),(0,.34,-.18),(0,0,.07),8)
    ell('dol2',(2.35,2,1.78),(.30,0,.10),(0,.07,0),(.14,0,.34),9)                                            # 등지느러미
    P=[(3.15,.95),(3.42,1.12),(3.56,1.42),(3.52,1.72)]
    for a,b in zip(P,P[1:]): cyl('dol',(a[0],2,a[1]),(b[0],2,b[1]),.27,.18,12);ball('dol',(b[0],2,b[1]),.19,1,8)
    for q in(-1,1): ell('dol2',(3.46,2+q*.34,1.92),(.16,0,.03),(.02,.40,.10),(0,0,.07),9)
    f=Face((hx-.44,2,hz+.50),(-1,0,1.0),1);f.disc('yellow',0,0,.19,.19,-.06,.04);f.disc('rune' if up else 'hole',0,0,.12,.12,.04,.08)
    if up: ball('rune',(hx-.50,2,hz+.55),.11,1,8)
    def coral(x,y,s,m):
        for dx,dy,h in((0,0,.55),(-.13,.05,.38),(.12,-.06,.42),(.02,.14,.34)): cyl(m,(x,y,.1),(x+dx*1.5*s,y+dy*1.5*s,.12+h*s),.055*s,.045*s,7);ball(m,(x+dx*1.5*s,y+dy*1.5*s,.12+h*s),.065*s,1,6)
    for i,(x,y,k) in enumerate(((.55,1.2,1.0),(.62,2.9,1.1),(1.5,.42,1.0),(2.7,.40,1.15),(3.3,3.2,1.0),(1.6,3.55,1.0))): coral(x,y,k,('cor','cor2','cor3')[i%3] if up else 'wh')
    if st==0:
        for x,y,z,a,b,c in((2.2,1.75,1.66,.5,.42,.16),(1.35,2.2,1.70,.36,.34,.14),(2.85,2.1,1.42,.34,.36,.12),(1.9,1.35,1.3,.34,.16,.26),(1.2,1.42,1.2,.26,.14,.28),(2.6,1.50,1.1,.26,.12,.26)): _blob('moss' if x<2.3 else 'moss2',(x,y,z),(a,b,c),8,.75)
        for x,y in((2.0,1.28),(1.5,1.3),(2.5,1.4),(1.0,1.55)): cyl('moss2',(x,y,1.25),(x-.06,y-.10,.55),.05,.02,6)
        for x,y in((.8,2.0),(1.2,.75),(2.2,.55),(3.2,1.0),(.9,3.0)): tuft(x,y,1.5)
def boathouse(ruin=0):   # 두리의 집 (3x3칸): 커다란 나무배를 뒤집어 지붕으로 얹은 돌집. ruin=1 은 배가 쪼개져 내려앉은 모습
    SAG['amp']=0;PAL.update(hul=(.72,.40,.24),hul2=(.60,.31,.18),hul3=(.82,.50,.30),hst=(.30,.62,.64))
    def hull(cx,y0,y1,z0,R,H,skip=()):
        n=12;m=9;g=lambda t:max(.05,(1-abs(2*t-1)**2.6))**.55
        for j in range(n):
            for i in range(m):
                if (j,i) in skip: continue
                P=[]
                for jj,ii in((j,i),(j+1,i),(j+1,i+1),(j,i+1)):
                    t=jj/n;a=math.pi*ii/m;w=R*g(t);P.append((cx-w*math.cos(a),y0+(y1-y0)*t,z0+H*g(t)**.5*math.sin(a)+.10*(2*t-1)**2))
                poly('hst' if i in(0,m-1) else ('hul','hul2','hul3')[i%3],P,[(0,1,2,3),(3,2,1,0)])
        if not skip:
            for j in range(n): t=j/n;u=(j+1)/n;cyl('log2',(cx,y0+(y1-y0)*t,z0+H*g(t)**.5+.10*(2*t-1)**2),(cx,y0+(y1-y0)*u,z0+H*g(u)**.5+.10*(2*u-1)**2),.07,n=6)
    if not ruin:
        walls(.75,2.35,.7,2.5,.95,1.3,1.9,stone=True);hull(1.55,.25,2.95,.86,1.22,1.05)
        cyl('log',(2.0,1.9,1.6),(2.0,1.9,2.35),.12);lathe('stone3',(2.0,1.9,2.30),[(.17,0),(.19,.1),(.12,.14)],10)
        f=Face((.62,1.6,1.12),(-1,0,.1),1);f.disc('yellow',0,0,.17,.17,0,.05);f.disc('red',0,0,.10,.10,.05,.07)
        arr=((.40,.55),(.35,2.45));jar(.40,.55,1.1,'aqua');basket(.35,2.5,1.1,'orange');lamp(.28,1.05,.8)
        box('plank',1.1,.25,0,1.9,.6,.30);[ball(('red','yellow','aqua','orange')[i%4],(1.2+.2*i,.40,.37),.075,n=6) for i in range(4)];bush(2.6,.45,.7);cyl('log',(2.75,1.2,0),(2.55,.95,1.25),.04);ell('plank',(2.53,.93,1.32),(.10,0,0),(0,.05,0),(0,0,.22),7)
    else:
        for x0,y0,x1,y1,z in((.75,.7,.95,1.25,.55),(.75,1.9,.95,2.5,.35),(.95,.7,2.3,.9,.40),(2.15,.9,2.35,2.5,.62)): box('stone3',x0,y0,0,x1,y1,z)
        XF.append(Matrix.Translation((1.5,1.6,.12))@Matrix.Rotation(.30,4,'Y')@Matrix.Rotation(.16,4,'X')@Matrix.Translation((-1.5,-1.6,0)))
        hull(1.55,.35,2.85,.0,1.15,1.0,{(4,3),(4,4),(5,3),(5,4),(5,5),(6,4),(6,5),(8,2),(8,3),(2,6)});XF.pop()
        for a,b in(((.3,.5,.06),(1.2,.35,.08)),((.25,1.5,.06),(.6,2.3,.06)),((2.5,.4,.06),(2.8,1.3,.06))): cyl('hul2',a,b,.06,cap='end')
        import random;r=random.Random(7)
        for i in range(9): srock(.3+r.random()*2.4,.2+r.random()*.35,.04,.09+.05*r.random(),.8,('rk','rk3')[i%2],i)
        jar(.35,2.7,.9);tuft(2.7,2.6,1.3);tuft(.3,1.0,1.2)
for i in range(3): G[f'sister_{i+1}']=(lambda i=i:dolphin(i),4,0,1.0)
G['duri_house']=(boathouse,3,1,1.0);G['duri_ruin']=(lambda:boathouse(1),3,0,1.0)
if __name__=='__main__':
    for n in ARG:
        A.clear();f,N,fl,tall=G[n];SAG.update(c=1.5,h=1.5,z=9.,amp=0.);BAND[0]='red';ROOF[:]=['straw','straw','straw3','straw2'];fl and floor(N);f();render(n,N,768,tall)
