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
def stone_mill(lv):   # 석재 작업장: 돌벽 + 청회색 돌판 지붕, 마당에서 네모 돌을 다듬음
    x0,x1,y0,y1=1.4,2.8,.6,2.8;zt=1.02
    walls(x0,x1,y0,y1,zt,1.35,2.1,True);XM=roof(x0,x1,y0,y1,zt,.86,['slate','slate','slate3','slate2'],7)
    f=Face((x0-.12,1.72,zt+.44),(-1,0,.6),1);obox('block',f.p(0,0,.08),(.0,.24,0),(-.12,0,.2),(-.06,0,-.03))
    for s in(-1,1): cyl('log2',f.p(-.3*s,-.26,.16),f.p(.3*s,.26,.16),.035)
    for y in(.75,1.05,1.35): cyl('log',(.35,y,.07),(1.05,y,.07),.07,cap='end')
    obox('block',(.7,1.05,.36),(.3,0,0),(0,.42,0),(0,0,.22));obox('block2',(.7,1.05,.585),(.26,0,0),(0,.38,0),(0,0,.01))      # 굴림대 위 큰 돌
    cyl('plank',(.62,.95,.62),(.5,.8,.86),.025);obox('stone',(.48,.78,.88),(.05,.02,0),(-.04,.09,0),(0,0,.045));obox('stone2',(.8,1.2,.64),(.11,.06,0),(-.012,.02,0),(0,0,.02))
    for i,(x,y,z) in enumerate(((.42,2.12,0),(.42,2.5,0),(.8,2.12,0),(.8,2.5,0),(.6,2.3,.3))): blk(x,y,z,.17,.15,('block','block2')[i%2])
    for i in range(3): blk(1.6+.4*i,.22,0,.17,.14,('block','block2')[i%2])
    boulder(.3,.3,.8,sd=4);boulder(2.75,.2,.55,sd=6);bush(.12,1.75,.6);tuft(1.2,.1);tuft(2.9,.35);rock(.95,.35,.6)
    if lv>=2:
        for p in((1.0,.35),(.2,1.5)): cyl('log',(*p,0),(.62,.95,1.55),.055,cap='end')
        cyl('log',(1.15,1.45,0),(.62,.95,1.55),.055,cap='end');cyl('rope',(.62,.95,1.55),(.62,.95,.98),.02);cyl('rope',(.62,.95,1.4),(.62,.95,1.52),.09)
        blk(.62,.95,.74,.15,.12);blk(1.8,.22,.28,.17,.14)
    if lv>=3:
        for x,y in((.24,2.82),(2.42,.2)):
            if lv<4 or x<1: cyl('block2',(x,y,0),(x,y,.12),.19);cyl('block',(x,y,.12),(x,y,.95),.13,.115,14);cyl('block2',(x,y,.95),(x,y,1.07),.18);cyl('red',(x,y,.5),(x,y,.57),.135,n=14)
        blk(2.2,.22,.28,.17,.14,'block2');blk(.8,2.12,.3)
    if lv>=4:
        totem(2.74,.12,1.15,.12);f=Face((XM,y0-.12,zt+.35),(0,-1,0),1);f.disc('yellow',0,0,.23,.23,0,.05);f.disc('orange',0,0,.14,.14,.05,.07)
        plume(XM,y0-.1,zt+.98);lamp(.14,.62)
def pig_farm(lv):
    B.pigs()
    if lv>=2:
        for x,y,z in((1.95,.14,0),(2.3,.14,0),(2.12,.14,.24)): cyl('straw',(x-.15,y,z+.13),(x+.15,y,z+.13),.13,cap='straw3')      # 짚단
        basket(.3,2.55,1.0,'orange');jar(.3,2.2,.8)
    if lv>=3:
        cyl('stone',(1.35,2.62,0),(1.35,2.62,.34),.22,n=10);cyl('water',(1.35,2.62,.34),(1.35,2.62,.35),.18)
        for s in(-1,1): cyl('log',(1.35,2.62+s*.24,0),(1.35,2.62+s*.24,.85),.04)
        cone((1.35,2.62),.36,.82,.3,3,None);pig(.5,.75,.6,4.0);totem(2.72,.14,1.1,.11)
    if lv>=4:
        lamp(.12,1.25,.7);lamp(.12,1.85,.7);plume(2.275,.3,1.6)
        f=Face((1.55,1.5,1.2),(-1,0,.4),1);[f.plate('yellow',[(.3*math.cos(a-.2),.3*math.sin(a-.2)),(.4*math.cos(a),.4*math.sin(a)),(.3*math.cos(a+.2),.3*math.sin(a+.2))],0,.06) for a in[i*.785 for i in range(8)]]
def pool(cx,cy,rx,ry,n=15,z=.16):
    poly('water',[(cx+rx*math.cos(a*6.283/28),cy+ry*math.sin(a*6.283/28),z-.05) for a in range(28)],[tuple(range(28))])
    poly('water2',[(cx-.05+rx*.45*math.cos(a*6.283/20),cy+.05+ry*.3*math.sin(a*6.283/20),z-.04) for a in range(20)],[tuple(range(20))])
    for i in range(n): a=i*6.283/n;srock(cx+(rx+.05)*math.cos(a),cy+(ry+.05)*math.sin(a),.07,.12+.02*(i%3),.85,('rk3','rk')[i%2],i)
def bathhouse(lv):   # 목욕탕: 앞마당 돌 온천 + 청록 지붕 통나무집
    x0,x1,y0,y1=1.6,2.8,.35,2.75;zt=1.0
    walls(x0,x1,y0,y1,zt,1.15,1.85);XM=roof(x0,x1,y0,y1,zt,.8,['aqua','aqua','aqua3','aqua2'],7)
    for i in range(6): poly(('cream','aqua')[i%2],[(x0-.16,1.15+.117*i,zt-.1),(x0-.16,1.15+.117*(i+1),zt-.1),(x0-.16,1.15+.117*(i+1),zt-.42),(x0-.16,1.15+.117*i,zt-.42)],[(0,1,2,3)])   # 문 천
    pool(.8,1.25,.5,.8);cyl('bamboo',(1.55,.75,.62),(1.02,.85,.4),.05,cap='leaf2');cyl('bamboo',(1.5,.76,0),(1.5,.76,.62),.045,cap='leaf2');cyl('water2',(1.0,.86,.38),(.98,.87,.12),.035,.05,8)
    f=Face((XM,y0-.12,zt+.3),(0,-1,0),1);f.disc('cream',0,0,.2,.17,0,.05);f.disc('pink',0,0,.12,.1,.05,.07)
    for y in(2.3,2.8): cyl('log',(.4,y,0),(.4,y,.72),.035,cap='end')       # 수건 널기
    cyl('rope',(.4,2.3,.68),(.4,2.8,.68),.015);poly('cream',[(.39,2.36,.68),(.39,2.53,.68),(.39,2.53,.3),(.39,2.36,.3)],[(0,1,2,3)]);poly('red',[(.39,2.58,.68),(.39,2.74,.68),(.39,2.74,.38),(.39,2.58,.38)],[(0,1,2,3)])
    basket(.95,2.45,1,'cream');jar(1.3,2.5,.9,'teal');bush(.16,.2,.7);bush(2.5,.1,.7,'yellow');tuft(1.5,.12);rock(.12,2.1,.7)
    if lv>=2:   # 나무 욕조
        c=(1.95,.17);cyl('plank',(1.75,.2,0),(1.75,.2,.32),.2,.22,12);cyl('water',(1.75,.2,.32),(1.75,.2,.325),.18);cyl('rope',(1.75,.2,.1),(1.75,.2,.14),.215);cyl('rope',(1.75,.2,.22),(1.75,.2,.26),.225);jar(2.15,.16,.7,'teal')
    if lv>=3:   # 돌 폭포
        for x,y,z,r in((.35,2.0,.2,.26),(.6,2.12,.42,.24),(.85,2.12,.25,.24),(.6,2.15,.72,.2)): srock(x,y,z,r,.9,'rk3' if z>.3 else 'rk',int(z*50))
        cyl('water2',(.62,1.95,.8),(.64,1.86,.14),.07,.1,8);totem(2.72,.13,1.1,.11)
    if lv>=4:
        lamp(.13,.62,.7);lamp(.95,.18,.7);plume(XM,y0-.1,zt+.92);f=Face((x0-.2,1.5,zt+.42),(-1,0,.6),1)
        for i in range(7): a=.35+i*.41;f.plate(('yellow','cream')[i%2],[(0,-.2),(.38*math.cos(a-.2),-.2+.5*math.sin(a-.2)),(.38*math.cos(a+.2),-.2+.5*math.sin(a+.2))],0,.07)
def school():
    x0,x1,y0,y1=1.35,2.75,.35,2.7;zt=1.05
    walls(x0,x1,y0,y1,zt,1.25,1.85);XM=roof(x0,x1,y0,y1,zt,.85,['indigo','indigo','indigo3','indigo2'],7)
    for x in(1.88,2.22):
        for y in(1.33,1.67): cyl('log',(x,y,zt+.5),(x,y,zt+1.35),.04)
    ROOF[:]=['indigo','indigo3','indigo2'];cone((2.05,1.5),.4,zt+1.3,.36,3,None);lathe('yellow',(2.05,1.5,zt+.95),[(.18,0),(.13,.08),(.1,.22),(.02,.26)])      # 종
    box('plank',1.75,y0-.2,.34,2.35,y0-.1,.78);box('dark',1.82,y0-.215,.4,2.28,y0-.19,.72);box('plank',2.02,y0-.23,.4,2.08,y0-.2,.72)
    for y in(2.0,2.62): cyl('log',(.98,y,0),(.86,y,1.0),.04,cap='end')     # 칠판
    f=Face((.86,2.31,.68),(-1,0,.12),1);f.plate('log2',[(-.4,-.27),(.4,-.27),(.4,.27),(-.4,.27)],0,.04);f.plate('slate2',[(-.34,-.21),(.34,-.21),(.34,.21),(-.34,.21)],.04,.055)
    f.disc('cream',-.17,.03,.08,.08,.055,.06);f.disc('slate2',-.17,.03,.055,.055,.06,.065);f.plate('cream',[(.05,-.1),(.25,-.1),(.15,.1)],.055,.06)
    for x in(.3,.68):
        for y0_,y1_ in((.45,1.1),(1.3,1.95)):
            cyl('log',(x,y0_,.17),(x,y1_,.17),.09,cap='end')
            for y in(y0_+.12,y1_-.12): cyl('log2',(x,y,0),(x,y,.1),.07)
    totem(1.15,.2,1.1,.11);basket(2.3,.17,.9,'red');jar(2.65,.17,.8);bush(1.65,.1,.7,'yellow');bush(.14,2.75,.7);tuft(.12,.15);rock(.14,2.2,.6)
def cozy_house(lv):   # 아늑한 집: 둥근 돌밑단 + 자두색 지붕, 큰 굴뚝, 꽃 창가
    x0,x1,y0,y1=.6,1.8,.28,1.74;zt=.86
    for i in range(7): srock(x0-.02,y0+.24*i,.08,.13,.8,('rk3','rk')[i%2],i)
    for i in range(6): srock(x0+.24*i,y0-.02,.08,.13,.8,('rk','rk3')[i%2],i+9)
    walls(x0,x1,y0,y1,zt,.8,1.2,r=.07);box('plank',x0-.06,.82,.02,x0-.01,1.18,.7);ball('yellow',(x0-.08,.9,.36),.03,n=5)
    XM=roof(x0,x1,y0,y1,zt,.78,['plum','plum','plum3','plum2'],7,.2)
    for k in range(7): cyl('stone' if k%2 else 'stone3',(1.5,1.3,zt+.2+.12*k),(1.5,1.3,zt+.33+.12*k),.17-.006*k,n=8)
    f=Face((1.2,y0-.1,.5),(0,-1,0),1);f.disc('cream',0,0,.21,.21,0,.03);f.disc('glow',0,0,.15,.15,.03,.045);f.plate('plank',[(-.015,-.15),(.015,-.15),(.015,.15),(-.015,.15)],.045,.06);f.plate('plank',[(-.15,-.015),(.15,-.015),(.15,.015),(-.15,.015)],.045,.06)
    box('plank',.98,.06,.2,1.42,.18,.3)
    for i in range(5): ball(('pink','yellow','red')[i%3],(1.02+.09*i,.11,.34),.05,n=5)
    for i in range(2): cyl('stone',(.36-.2*i,1.0,0),(.36-.2*i,1.0,.04),.13,n=9)
    bush(.2,1.5,.75);bush(1.75,.08,.6,'yellow');tuft(.12,.6);jar(.3,.42,.75)
    if lv>=2: cyl('log',(.2,1.32,.2),(.2,1.8,.2),.07,cap='end');[cyl('log2',(.2,y,0),(.2,y,.14),.05) for y in(1.42,1.7)];jar(.5,.16,.6,'clay2');[cyl('log',(1.62+.14*i,.03,.07),(1.62+.14*i,.17,.07),.065,cap='end') for i in range(2)]
    if lv>=3:
        XF.append(Matrix.Translation((-.2,0,.1)))
        box('log2',.70,.72,1.02,1.12,1.28,1.46)
        f=Face((.69,1.0,1.26),(-1,0,0),1);f.plate('cream',[(-.17,-.16),(.17,-.16),(.17,.16),(-.17,.16)],0,.03);f.plate('glow',[(-.12,-.11),(.12,-.11),(.12,.11),(-.12,.11)],.03,.045);f.plate('log2',[(-.015,-.11),(.015,-.11),(.015,.11),(-.015,.11)],.045,.06)
        gx=[(.56,.6,1.42),(.56,1.0,1.74),(.56,1.4,1.42)]
        for a,b in((gx[0],gx[1]),(gx[2],gx[1])):
            for k in range(5): u=V(a).lerp(V(b),k/5);w=V(a).lerp(V(b),(k+1.25)/5);poly(('plum','plum3','plum2')[k%3],[u,w,w+V((.75,0,.02)),u+V((.75,0,.02))],[(0,1,2,3)]);cyl('plum2',u,w,.035,n=6)
        poly('log',[(.6,.68,1.44),(.6,1.32,1.44),(.6,1.0,1.7)],[(0,1,2)])
        XF.pop()
    if lv>=4:
        lamp(.12,.3,.6);totem(1.84,.2,.95,.09);f=Face((XM,y0-.14,zt+.32),(0,-1,0),1);[f.disc('red',q*.07,.04,.09,.09,.02,.06) for q in(-1,1)];f.plate('red',[(-.155,.02),(.155,.02),(0,-.17)],.02,.06);plume(XM,y0-.08,zt+.82,5,.34)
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
G={'altar':(altar,2,1,1.0),'school':(school,3,1,1.0),'hermit_hut':(hermit,2,1,1.1875),'stonehenge_ruin':(lambda:henge(0),3,1,1.0),'stonehenge':(lambda:henge(1),3,1,1.0),'raft_ruin':(lambda:raft(0),3,0,1.0),'raft':(lambda:raft(1),3,0,1.0),
 'column':(column,1,0,1.5),'idol':(idol,1,0,1.5),'brazier':(brazier,1,0,1.5),'bloom_tree':(bloom,1.25,0,1.25)}
for l in(1,2,3,4): G[f'stone_mill_{l}']=(lambda l=l:stone_mill(l),3,1,1.0);G[f'pig_farm_{l}']=(lambda l=l:pig_farm(l),3,1,1.0);G[f'bathhouse_{l}']=(lambda l=l:bathhouse(l),3,1,1.0);G[f'cozy_house_{l}']=(lambda l=l:cozy_house(l),2,1,1.1875)
if __name__=='__main__':
    for n in ARG:
        A.clear();f,N,fl,tall=G[n];SAG.update(c=1.5,h=1.5,z=9.,amp=0.);BAND[0]='red';ROOF[:]=['straw','straw','straw3','straw2'];fl and floor(N);f();render(n,N,768,tall)
