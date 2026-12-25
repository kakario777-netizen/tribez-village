import sys,math;from kit import *
from mathutils import Matrix
n=sys.argv[1]
def lumber():
    SAG.update(z=1.1,amp=.16)
    x0,x1,y0,y1=1.35,2.8,.22,2.78;zt=1.1
    logwall((x1,y0,0),(x1,y1,0),0,zt);logwall((x0+.1,y1,0),(x1,y1,0),0,zt)
    logwall((x0+.1,y0,0),(x1,y0,0),0,.62)          # 오른쪽 앞 낮은 통나무 벽
    poly('under',[(x0+.15,y0,.03),(x1,y0,.03),(x1,y1,.03),(x0+.15,y1,.03)],[(0,1,2,3)])
    for y in(y0,(y0+y1)/2,y1): post(x0,y,0,zt+.05,.1)
    post(x1,y0,0,zt,.1,False);cyl('log',(x0,y0-.12,zt),(x0,y1+.12,zt),.08,cap='end');cyl('log',(x0-.1,y0,zt),(x1+.1,y0,zt),.07,cap='end')
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+.95)],[(0,1,2)])
    gable(x0,x1,y0,y1,zt,.98)
    # 작업대 + 톱질하는 통나무 (지붕 앞 마당)
    for y in(1.0,2.1):
        for s in(-1,1): cyl('log2',(.95+s*.17,y,0),(.95-s*.1,y,.5),.04)
    cyl('log',(.95,.7,.55),(.95,2.4,.55),.14,cap='end');obox('stone',(.95,1.55,.72),(.3,0,0),(0,.012,0),(0,0,.13))
    for s in(-1,1): cyl('log2',(.95+s*.3,1.55,.6),(.95+s*.3,1.55,.92),.03)
    for r,row in enumerate((4,3,2)):              # 장작더미 (오른쪽 앞)
        for i in range(row): x=1.75+.21*(i+r*.5);cyl('log',(x,.03,.1+.18*r),(x,.17,.1+.18*r),.1,cap='end')
    for i in range(3): cyl('log',(.32+.0*i+[0,.24,.12][i],1.95+0*i,[.11,.11,.3][i]),(.32+[0,.24,.12][i],2.75,[.11,.11,.3][i]),.11,cap='end')
    for i in range(5): box('plank' if i%2 else 'end',.2,.55,.02+.05*i,.55,1.25,.06+.05*i)   # 판자 더미
    cyl('log2',(.45,.3,0),(.45,.3,.24),.15,cap='end');cyl('plank',(.45,.3,.3),(.62,.18,.62),.022);obox('stone',(.45,.3,.3),(.09,-.05,.05),(.0,.02,0),(.03,.02,-.06))
    axe((x0+x1)/2-.02,1.5,zt+.92,.95)
    stones((x0+.05,y0-.1,0),(1.6,y0-.1,0));stones((x0-.02,y1+.02,0),(x0-.02,y1+.02,0))
    hide((2.45,y0-.1,.72),(0,-1,0),.95);shield(((x0+x1)/2,y0-.03,zt+.36),(0,-1,0),.75);bush(2.62,.13,.9);bush(.14,2.88,.8,'yellow')
    tuft(.15,1.6);tuft(1.4,.08);tuft(2.85,.1);rock(.12,2.85,.7);rock(1.15,.12,.7)
def theater():
    SAG.update(z=1.6,amp=.15)
    x0,x1,y0,y1=1.3,2.8,.2,2.8;zs=.32;zt=1.6
    for i in range(12): a=y0+(y1-y0)*i/12;box('plank' if i%2 else 'plank2',x0,a,zs-.07,x1,a+(y1-y0)/12-.012,zs)
    cyl('log',(x0,y0,.17),(x0,y1,.17),.14,cap='end');cyl('log',(x0,y0,.17),(x1,y0,.17),.14,cap='end')
    for i in range(2): box('plank',x0-.18-.16*i,1.2,0,x0-.02-.16*i,1.8,.24-.12*i)  # 계단
    logwall((x1,y0,0),(x1,y1,0),zs,zt);logwall((x0+.5,y1,0),(x1,y1,0),zs,zt)
    for y in(y0,y1): post(x0,y,0,zt,.11)
    post(x1,y0,0,zt,.1);post((x0+x1)/2,y0,zs,zt,.07,False)
    def cur(p,q,z0,z1,k):
        p,q=V(p),V(q)
        for i in range(k): c=p.lerp(q,(i+.5)/k);cyl('curtain' if i%2 else 'curtain2',c+V((0,0,z0)),c+V((0,0,z1)),(q-p).length/k*.62,n=8)
    cur((x0+.06,y0+.12,0),(x0+.06,y0+.62,0),zs,zt,6);cur((x0+.06,y1-.62,0),(x0+.06,y1-.12,0),zs,zt,6)
    cur((x0+.08,y0+.1,0),(x0+.08,y1-.1,0),zt-.3,zt,22);cur((x0+.75,y0+.05,0),(x1-.08,y0+.05,0),zs,zt,8)
    for y in(y0+.62,y1-.62): cyl('yellow',(x0-.03,y-.18,zs+.6),(x0-.03,y,zs+.6),.09)
    cyl('log',(x0,y0-.12,zt),(x0,y1+.12,zt),.09,cap='end');cyl('log',(x0-.1,y0,zt),(x1+.1,y0,zt),.08,cap='end')
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+.72)],[(0,1,2)])
    gable(x0,x1,y0,y1,zt,.75,tiers=5)
    mask((x0-.3,1.5,zt+.36),(-1,0,.3),.86)
    cyl('log2',(x0+.55,1.5,zs),(x0+.55,1.5,zs+.3),.2,.24,14,cap='cream');                      # 무대 위 북
    for y in(.42,1.55,):                                                     # 통나무 관객석, 무대와 나란히
        pass
    for x in(.3,.72):
        for a,b in((.35,1.15),(1.85,2.65)):
            cyl('log',(x,a,.17),(x,b,.17),.1,cap='end')
            for y in(a+.14,b-.14): cyl('log2',(x,y,0),(x,y,.1),.08)
    totem(1.0,.17);totem(1.0,2.83)
    stones((x0+.1,y0-.12,0),(x1,y0-.12,0),.1);shield(((x0+x1)/2,y0-.03,zt+.28),(0,-1,0),.7);bush(2.5,.06,.75);bush(.13,1.5,.8)
    tuft(2.2,.06);rock(1.7,.07,.7);tuft(.1,2.9);rock(.15,.12,.8)
def ware(lv=1):
    SAG.update(z=1.42,amp=.17)
    # 다락 창고: 통나무 다리 위에 올린 곳간. 문은 왼쪽 앞
    x0,x1,y0,y1=.95,2.75,.35,2.65;zf=.55;zt=1.42
    for x in(x0,(x0+x1)/2,x1):
        for y in(y0,(y0+y1)/2,y1): cyl('stone',(x,y,0),(x,y,.12),.17,.14,8);cyl('log2',(x,y,.1),(x,y,zf),.11)
    poly('under',[(x0+.1,y0+.1,.03),(x1,y0+.1,.03),(x1,y1,.03),(x0+.1,y1,.03)],[(0,1,2,3)])
    for i in range(11): a=y0-.15+(y1-y0+.3)*i/11;box('plank' if i%2 else 'plank2',x0-.42,a,zf,x1+.1,a+(y1-y0+.3)/11-.012,zf+.09)
    z0=zf+.09
    logwall((x0,y0,0),(x0,1.12,0),z0,zt);logwall((x0,1.88,0),(x0,y1,0),z0,zt);logwall((x0,y0,0),(x1,y0,0),z0,zt)
    poly('dark',[(x0+.05,1.05,z0),(x0+.05,1.95,z0),(x0+.05,1.95,zt),(x0+.05,1.05,zt)],[(0,1,2,3)])
    for y in(1.14,1.86): cyl('plank',(x0-.06,y,z0),(x0-.06,y,zt),.06)
    for y in(y0,y1): post(x0-.02,y,z0,zt+.03,.1)
    post(x1,y0,z0,zt,.1)
    basket(0,0,.01);XF.append(Matrix.Translation((x0+.1,1.5,z0)));basket(0,0,1.25,'yellow');XF.pop()
    gable(x0,x1,y0,y1,zt,1.05,over=.2,tiers=7)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+1.03)],[(0,1,2)])
    obox('log2',(XM,y0-.02,zt+.35),(.2,0,0),(0,.03,0),(0,0,.2));obox('dark',(XM,y0-.06,zt+.35),(.14,0,0),(0,.02,0),(0,0,.14))
    XF.append(Matrix.Translation((XM,1.5,zt+1.1)));basket(0,0,1.6,'clay');XF.pop()                       # 지붕 위 큰 바구니(간판)
    for i in range(5): f=i/5;box('plank',.12+(x0-.42-.12)*f-.0,1.27,zf*(f+.2)-.05,.12+(x0-.54)*(f+.2)+.03,1.73,zf*(f+.2)+.02)   # 계단
    for y in(1.25,1.75): cyl('log2',(.1,y,.03),(x0-.4,y,zf),.045)
    for x,y,s in((.3,.35,1.15),(.62,.62,1),(.28,.78,.8)): jar(x,y,s)
    for x,y,s,f in((.3,2.3,1.2,'red'),(.3,2.7,1,'grass')): basket(x,y,s,f)
    for x,y in((1.3,.16),(1.72,.16),(1.51,.17)): pass
    for x,z in((1.35,0),(1.72,0),(1.53,.32)):                                  # 나무 상자
        box('plank',x-.17,.03,z+.01,x+.17,.31,z+.31);box('log2',x-.18,.02,z+.24,x+.18,.32,z+.3);box('log2',x-.18,.02,z+.02,x+.18,.32,z+.08)
    jar(2.2,.17,.95);jar(2.52,.2,.8,'clay2');tuft(2.85,.12);rock(.1,1.05,.7);rock(.95,.1,.7)
    hide((2.2,y0-.1,z0+.42),(0,-1,0),.95);bush(.12,1.95,.8);bush(2.86,.1,.7,'yellow')
def ware2(): ware();extra(2)
def ware3(): ware();extra(3)
def extra(lv):
    # 레벨업: 1레벨 건물은 그대로 두고 덧붙여 커짐
    x0,x1=.95,2.75;xm=1.85
    # 오른쪽 앞 처마 밑 덧지붕
    for x in(1.15,2.62): cyl('log',(x,.1,0),(x,.1,.78),.06,cap='end')
    slope((2.8,-.02,.74),(1.0,-.02,.74),(2.8,.36,1.12),(1.0,.36,1.12),3,band=None,seed=6)
    for y in(.62,2.38): cyl('red',(x0-.36,y,1.0),(x0-.36,y,1.02),.01)
    shield((xm-.32,.33,1.62),(0,-1,0),.6)
    for i in range(5): Face((xm,.12,2.62),(-1,-1,0)).feather(0,0,-1.0+.5*i,.42,('white','red','teal')[i%3],('red','yellow','cream')[i%3])
    if lv>=3:
        # 지붕 위 망루
        z=2.08;SAG.update(z=9)
        for x in(1.45,2.25):
            for y in(1.1,1.9): cyl('log',(x,y,z-.3),(x,y,z+.66),.065,cap='end')
        for q in range(6): box('plank' if q%2 else 'plank2',1.32,.98+.175*q,z+.02,2.38,1.145+.175*q,z+.1)
        logwall((1.42,1.08,0),(1.42,1.92,0),z+.1,z+.34,.06);logwall((1.42,1.08,0),(2.28,1.08,0),z+.1,z+.34,.06)
        cone((1.85,1.5),.66,z+.6,.42,4,1);tuftop((1.85,1.5),z+1.0,.6)
        XF.append(Matrix.Translation((1.68,1.42,z+.12)));basket(0,0,1.3,'red');XF.pop()
        totem(.42,2.05,1.15,.15)
        f=Face((x0-.12,2.3,1.05),(-1,0,0),.8);f.disc('log2',0,0,.24,.24,0,.03);f.disc('yellow',0,0,.19,.19,.03,.05)
def hut():
    c=(1.0,1.0);R=.68;D=math.pi*1.13                      # 문은 왼쪽 앞
    for i in range(20): a=i*.314;ball('stone' if i%2 else 'stone2',(c[0]+(R+.1)*math.cos(a),c[1]+(R+.1)*math.sin(a),.05),.1,.8,4)
    roundwall(c,R,0,.86,D)
    for s in(-1,1): a=D+s*.4;x,y=c[0]+(R+.05)*math.cos(a),c[1]+(R+.05)*math.sin(a);post(x,y,0,.84,.075)
    a=D;q=V((-math.sin(a),math.cos(a),0));o=V((math.cos(a),math.sin(a),0));m=V((*c,0))+o*(R+.07);cyl('log',m-q*.34+V((0,0,.78)),m+q*.34+V((0,0,.78)),.07,cap='end')
    for i,s in enumerate((.13,.1)): cyl('stone',m+o*(.06+.24*i)+q*.05*i,m+o*(.06+.24*i)+q*.05*i+V((0,0,.055-.02*i)),s,n=9)
    hide((c[0]+(R+.1)*math.cos(4.55),c[1]+(R+.1)*math.sin(4.55),.45),(math.cos(4.55),math.sin(4.55),0),.8)
    cone(c,.86,.84,.5,6,1,r1=.4);cone(c,.55,1.25,.5,4,0,r1=.06,seed=5);tuftop(c,1.74,.95)
    for i in range(5): Face((c[0]-.05,c[1]-.05,1.8),(-1,-1,0)).feather(0,.05,-1.0+.5*i,.28,('white','red')[i%2],('red','yellow')[i%2],.02)
    jar(.42,.3,.8);jar(.24,.42,.62,'clay2');bush(.62,.13,.75);bush(1.55,.13,.7,'yellow');bush(.1,1.62,.75);tuft(1.88,.16)
    for i in range(3): cyl('log',(1.0+.13*(i%2)+.06*(i>1),.06,.06+.1*(i>1)),(1.0+.13*(i%2)+.06*(i>1),.34,.06+.1*(i>1)),.06,cap='end')
def quarry():
    SAG.update(z=.95,amp=.12);x0,x1,y0,y1=1.45,2.82,1.0,2.8;zt=.98
    wallstone((x0,y0,0),(x0,1.55,0),0,zt);wallstone((x0,2.2,0),(x0,y1,0),0,zt,seed=6);wallstone((x0,y0,0),(x1,y0,0),0,zt,seed=7);wallstone((x0,1.5,0),(x0,2.25,0),.8,zt)
    poly('dark',[(x0+.1,1.5,0),(x0+.1,2.25,0),(x0+.1,2.25,zt),(x0+.1,1.5,zt)],[(0,1,2,3)])
    for y in(1.56,2.19): cyl('log',(x0-.13,y,0),(x0-.13,y,.84),.07,cap='end')
    cyl('log',(x0-.13,1.44,.84),(x0-.13,2.31,.84),.075,cap='end')
    xm=(x0+x1)/2;poly('plank2',[(x0,y0-.02,zt),(x1,y0-.02,zt),(xm,y0-.02,zt+.8)],[(0,1,2)]);gable(x0,x1,y0,y1,zt,.82,tiers=7)
    shield((xm,y0-.06,zt+.3),(0,-1,0),.8)
    for x,y,z,s in((1.72,1.55,1.62,.95),(1.62,2.05,1.5,.8),(1.95,1.85,1.9,.7),(1.9,2.4,1.85,.7)): boulder(x,y,s,z-.17)
    Z=.3                                                  # 낮은 돌담, 왼쪽 앞에 출입구
    wallstone((.13,.13,0),(2.87,.13,0),0,Z,.27,.1,8);wallstone((.13,.13,0),(.13,1.25,0),0,Z,.27,.1,9);wallstone((.13,2.1,0),(.13,2.87,0),0,Z,.27,.1,10)
    boulder(.13,.13,.55,.24);boulder(2.8,.15,.5,.24)
    boulder(.62,.62,1.1,sd=11);boulder(.8,.42,.7,sd=5);boulder(1.05,.55,.7,sd=3);boulder(2.35,.55,1.1,sd=2);boulder(2.62,.42,.75,sd=8);boulder(2.45,.75,.7,.1,sd=9)
    for i,(x,y,z) in enumerate(((1.45,.42,0),(1.72,.42,0),(1.45,.68,0),(1.72,.68,0),(1.58,.55,.2))): obox('stone' if i%2 else 'stone2',(x,y,z+.1),(.125,.012*(i-2),0),(-.012*(i-2),.12,0),(0,0,.095))   # 다듬은 돌
    f=Face((.95,2.45,.36),(-1,-.5,.2),.75);cyl('log',f.p(.25,-.45),f.p(-.2,.4),.04);f.plate('stone2',[(-.55,.2),(-.2,.5),(.15,.5),(.1,.4),(-.2,.36),(-.5,.12)],-.04,.05)   # 곡괭이
    basket(.6,1.55,1.05,'stone');bush(.35,2.6,.7);tuft(2.9,.3);tuft(.35,.3)
PALM=['palm','palm','palm3','palm2']
def jamboa():
    SAG.update(z=1.25,amp=.2);ROOF[:]=PALM;x0,x1,y0,y1=1.2,2.75,.3,2.6;zt=1.2
    for x in(x0,x1): stones((x,y0-.05,0),(x,y1,0),.1)
    logwall((x0,y0,0),(x0,1.05,0),.1,zt);logwall((x0,1.8,0),(x0,y1,0),.1,zt);logwall((x0,y0,0),(x1,y0,0),.1,zt)
    poly('dark',[(x0+.06,1,0),(x0+.06,1.85,0),(x0+.06,1.85,zt),(x0+.06,1,zt)],[(0,1,2,3)])
    for y in(1.06,1.8): cyl('log',(x0-.08,y,0),(x0-.08,y,zt),.08,cap='end')
    for y in(y0,y1): post(x0-.03,y,0,zt,.1)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+1)],[(0,1,2)]);gable(x0,x1,y0,y1,zt,1.05,over=.24,tiers=6,band=None)
    mask((x0-.42,1.43,zt+.42),(-1,0,.3),.62)
    f=Face((XM,y0-.03,zt+.35),(0,-1,0),1);f.disc('log2',0,0,.2,.2,0,.03);f.disc('dark',0,0,.15,.15,.03,.04)
    cyl('log',(.35,.35,0),(.35,.35,1.05),.045);cyl('log',(.35,1.15,0),(.35,1.15,1.05),.045);cyl('rope',(.35,.3,1),(.35,1.2,1),.02)   # 생선 말리는 줄
    for k in range(4): y=.48+.18*k;ell('teal',(.35,y,.8),(.03,0,0),(0,.05,0),(0,0,.13),5);cyl('teal',(.35,y,.68),(.35,y,.6),.015,.06,6)
    for i in range(3): cyl('stone',(.85-.3*i,1.43,0),(.85-.3*i,1.43,.045),.16,n=9)
    jar(.8,2.35,1.1);jar(.55,2.6,.8,'clay2');bush(.2,2.1,.9);bush(2.3,.12,.85,'yellow');boulder(.7,.15,.5);tuft(1.6,.1);hide((2.25,y0-.1,.7),(0,-1,0),.9)
def cave():
    for x,y,r,h,m,sd in((2.1,1.7,.78,2.0,'rk',1),(2.3,2.35,.5,1.45,'rk2',2),(2.35,.95,.55,1.5,'rk3',3),(1.5,2.4,.5,1.15,'rk3',4),(1.6,.72,.5,1.05,'rk',5),(2.55,.45,.36,.85,'rk2',6),(1.95,.4,.38,.7,'rk3',7),(1.9,2.7,.32,.75,'rk',8),(1.55,1.15,.42,1.35,'rk2',9),(1.6,2.0,.42,1.4,'rk',10),(1.2,.75,.34,.75,'rk3',12),(1.2,2.45,.34,.7,'rk2',13),(2.65,1.5,.4,1.3,'rk3',14)): crag((x,y,0),r,h,m,sd)
    crag((1.35,1.6,.98),.45,.45,'rk3',15)
    f=Face((.93,1.58,.45),(-1,0,.12),1);f.plate('rk2',[(-.62,-.45),(.62,-.45),(.6,.2),(.38,.55),(0,.68),(-.38,.55),(-.6,.2)],-.3,.0);f.plate('dark',[(-.45,-.45),(.45,-.45),(.45,.12),(.28,.42),(0,.52),(-.28,.42),(-.45,.12)],0,.02)
    for q in(-1,1):
        post(.72,1.58+q*.55,0,.95,.075);f2=Face((.72,1.58+q*.55,1.0),(-1,-1,0),1)
    cyl('log',(.72,.92,.95),(.72,2.24,.95),.075,cap='end');skull((.62,1.58,1.0),(-1,0,.1),1.1)
    for x,y,s in((.45,.5,1),(.9,.32,.75),(.35,2.6,.9),(.75,2.75,.6),(2.75,.25,.8),(2.0,.22,.6)): boulder(x,y,s,sd=int(x*9))
    for c,r in(((2.05,1.65,1.98),.3),((2.3,.93,1.48),.22),((2.28,2.33,1.43),.2),((1.58,.7,1.03),.2),((1.33,1.6,1.42),.2)): ell('moss',c,(r,0,.02),(0,r*.9,0),(0,0,.09),6)
    for y in(1.0,1.2,2.0,2.2): cyl('leaf2',(.92,y,1.35),(.84,y,.9+.1*math.sin(y*9)),.025,.05,5)
    for i in range(3): cyl('stone',(.55-.27*i,1.55,0),(.55-.27*i,1.55,.03),.12,n=8)
    bush(.18,1.15,.7);tuft(.2,2.0);tuft(1.6,.12);cyl('log',(.3,.95,0),(.3,.95,.55),.035);ball('glow',(.3,.95,.62),.09,1.4,6)
def cave_gate():   # 동굴 입구 틀만 (통나무 기둥·들보·해골·횃불)
    f=Face((.93,1.58,.45),(-1,0,.12),1);f.plate('dark',[(-.5,-.45),(.5,-.45),(.5,.15),(.3,.45),(0,.55),(-.3,.45),(-.5,.15)],0,.02)
    for q in(-1,1): post(.72,1.58+q*.55,0,.95,.08)
    cyl('log',(.72,.9,.95),(.72,2.26,.95),.085,cap='end');skull((.6,1.58,1.02),(-1,0,.1),1.15)
    for y in(1.0,1.2,2.0,2.2): cyl('leaf2',(.7,y,.95),(.66,y,.55+.1*math.sin(y*9)),.025,.05,5)
    cyl('log',(.3,.95,0),(.3,.95,.6),.04);ball('glow',(.3,.95,.68),.1,1.4,6)
    for i in range(3): cyl('stone',(.5-.2*i,1.55,0),(.5-.2*i,1.55,.03),.12,n=8)
def cafe():
    SAG.update(c=1,h=1,z=.78,amp=.1);ROOF[:]=['terra','terra','terra2','clay'];x0,x1,y0,y1=.85,1.85,.22,1.8;zt=.78
    logwall((x0,1.25,0),(x0,y1,0),0,zt,.07);logwall((x0,y0,0),(x1,y0,0),0,zt,.07);poly('dark',[(x0+.4,y0,0),(x0+.4,y1,0),(x0+.4,y1,zt),(x0+.4,y0,zt)],[(0,1,2,3)])
    box('plank',x0-.08,y0,.34,x0+.16,1.22,.42);box('log2',x0,y0,0,x0+.1,1.22,.34)                              # 주문대
    for y,m in((.4,'red'),(.65,'yellow'),(.92,'leaf')): lathe('clay',(x0,y,.42),[(.03,0),(.1,.05),(.09,.07)]);ball(m,(x0,y,.5),.06,n=5)
    for y in(y0,1.25,y1): post(x0-.02,y,0,zt,.065)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+.5)],[(0,1,2)]);gable(x0,x1,y0,y1,zt,.52,over=.16,tiers=5,band=None)
    for k in range(6): cyl('stone' if k%2 else 'stone2',(1.3,1.62,zt+.2+.12*k),(1.3,1.62,zt+.33+.12*k),.15-.01*k,n=8)      # 굴뚝
    cyl('bone',(XM-.12,.5,zt+.62),(XM-.12,.85,zt+.72),.04);ell('clay2',(XM-.12,1.0,zt+.76),(.13,0,0),(0,.21,.05),(0,-.03,.13),6);ball('bone',(XM-.12,.47,zt+.61),.065,n=5)   # 고기 간판
    pot(.38,1.5,.95,.1);
    for i in range(3): a=i*2.1;cyl('log2',(.38+.2*math.cos(a),1.5+.2*math.sin(a),.03),(.38,1.5,.09),.04)
    cyl('plank',(.42,.55,.2),(.42,.55,.26),.22,n=12);cyl('log2',(.42,.55,0),(.42,.55,.2),.06)
    for x,y in((.12,.55),(.42,.2)): cyl('log2',(x,y,0),(x,y,.13),.08,cap='end')
    bush(1.5,.08,.6);tuft(.1,1.1);jar(1.15,.1,.6)
def shaman():
    c=(1.05,1.05);tent(c,.8,.12,1.75,['purp','purp2','purp','purp2'],12,.07,.1)
    for i in range(12): a=i*.5236;cyl('bone',(c[0]+.83*math.cos(a),c[1]+.83*math.sin(a),0),(c[0]+.8*math.cos(a),c[1]+.8*math.sin(a),.2),.04,.02,6)
    for i in range(5): a=i*1.257;cyl('log',(c[0]+.05*math.cos(a),c[1]+.05*math.sin(a),1.6),(c[0]+.24*math.cos(a+.6),c[1]+.24*math.sin(a+.6),2.1),.03,.02,6)
    cyl('yellow',(c[0],c[1],1.55),(c[0],c[1],1.66),.12)
    f=Face((.36,1.0,.42),(-1,-.12,.42),1);f.plate('yellow',[(-.27,-.38),(.27,-.38),(.27,0),(.15,.28),(0,.38),(-.15,.28),(-.27,0)],-.05,.02);f.plate('dark',[(-.21,-.38),(.21,-.38),(.21,0),(.12,.22),(0,.3),(-.12,.22),(-.21,0)],.02,.035)
    skull((.48,1.0,1.0),(-1,-.1,.4),1.15)
    for q in(-1,1): cyl('bone',(.42,1+q*.12,1.12),(.38,1+q*.34,1.34),.04,.01,6)
    for i in range(7): t=i/6;y=.35+.05*i;f2=Face((1.05+.45*math.cos(4.2+t*1.2),1.05+.6*math.sin(4.2+t*1.2)-.12,.95+.1*math.sin(t*3.1)),(0,-1,.3),.5);f2.disc(('teal','yellow','red')[i%3],0,0,.1,.1,0,.04)
    pot(.3,.38,.75,.06,'leaf');cyl('leaf',(.3,.38,.34),(.3,.38,.36),.12)
    for x,y,m in((.75,.14,'teal'),(.98,.1,'pink'),(.12,1.5,'yellow')): lathe(m,(x,y,.02),[(0,0),(.09,.03),(.09,.12),(.035,.2),(.045,.26),(.02,.26)]);cyl('log2',(x,y,.27),(x,y,.31),.03)
    totem(1.72,.24,.95,.1);bush(.14,1.8,.6);tuft(1.35,.1)
def trade():
    x0,x1,y0,y1=.7,1.8,.25,1.75
    for x,h in((x0,.95),(x1,1.4)):
        for y in(y0,y1): post(x,y,0,h,.06)
    box('plank2',x1-.06,y0,0,x1,y1,.9);box('plank',x0-.05,y0,.36,x0+.32,y1,.44);box('log2',x0,y0,0,x0+.26,y1,.36)
    awning(.42,x1+.12,.1,1.9,.98,1.62,['teal','cream'],10);cyl('log',(x1+.1,.05,1.62),(x1+.1,1.95,1.62),.05,cap='end')
    XF.append(Matrix.Translation((x0+.12,.48,.43)));basket(0,0,.85,'red');XF.pop();XF.append(Matrix.Translation((x0+.12,.82,.43)));basket(0,0,.85,'yellow');XF.pop()
    cyl('yellow',(x0+.1,1.3,.44),(x0+.1,1.3,.86),.025);cyl('yellow',(x0+.1,1.08,.84),(x0+.1,1.52,.84),.022)
    for y in(1.1,1.5): lathe('yellow',(x0+.1,y,.55),[(0,0),(.11,.04),(.12,.06)]);cyl('rope',(x0+.1,y,.6),(x0+.1,y,.84),.012)
    f=Face((.95,1.0,1.55),(-1,0,.5),1);f.disc('log2',0,0,.3,.3,-.02,.04);f.disc('yellow',0,0,.25,.25,.04,.08);f.disc('orange',0,0,.16,.16,.08,.1);f.disc('yellow',0,0,.1,.1,.1,.12)   # 금화 간판
    for x,y,z in((.3,.3,0),(.3,.62,0),(.3,.46,.28)): box('plank',x-.15,y-.15,z,x+.15,y+.15,z+.27);box('log2',x-.16,y-.16,z+.21,x+.16,y+.16,z+.27)
    box('red',.12,1.15,.01,.5,1.75,.03);
    for i in range(3): y=1.25+.2*i;box('cream',.12,y,.03,.5,y+.06,.036)
    jar(.3,1.45,.75,'teal');jar(1.25,.12,.7);basket(1.55,.12,.7,'orange');tuft(.1,.95);bush(1.85,.12,.5)
def chick(lv=1):
    c=(1.1,1.1);random.seed(9)
    for i in range(150+30*lv):                                                       # 나뭇가지로 엮은 큰 둥지
        a=random.uniform(0,6.28);h=random.random();r=.5+.22*h+random.uniform(-.05,.05);z=.05+.34*h;q=a+random.uniform(.35,.7);e=random.uniform(-.1,.1)
        cyl(random.choice(['twig','twig2','straw2','twig']),(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z),(c[0]+r*math.cos(q),c[1]+r*math.sin(q),z+e),.028,.018,5)
    lathe('twig2',(c[0],c[1],0),[(.45,0),(.66,.3),(.6,.34),(.4,.16),(0,.14)]);
    for i in range(30): a=i*2.4;r=.1*math.sqrt(i)*.8;cyl('straw3',(c[0]+r*math.cos(a),c[1]+r*math.sin(a),.2),(c[0]+r*math.cos(a)+.16,c[1]+r*math.sin(a)+.05,.28),.02,n=5)
    E=[(1.1,1.1,1.0)] if lv<3 else [(1.0,1.2,.95),(1.25,.95,.8)]
    for x,y,s in E:
        ell('cream',(x,y,.2+.34*s),(.25*s,0,0),(0,.25*s,0),(0,0,.36*s),9)
        for a,z in((3.3,.42),(4.2,.62),(3.9,.34),(4.9,.45),(3.0,.66)): rr=.25*s*math.sin(math.acos(max(-1,min(1,(z-.34)/.36))))+.005;ell('orange',(x+rr*math.cos(a),y+rr*math.sin(a),.2+z*s),(.035,0,0),(0,.035,0),(0,0,.035),4)
    for i in range(5): Face((1.72,1.72,.3),(-1,-1,0),1).feather(0,0,-1.1+.55*i,.6,('white','red')[i%2],('red','yellow')[i%2],0)
    fence([(.12,1.9),(.12,.95)],.26);fence([(.12,.5),(.12,.12),(1.9,.12)],.26)
    lathe('stone',(.36,1.55,0),[(0,.02),(.15,.02),(.18,.1),(.14,.1),(.12,.05)]);cyl('teal',(.36,1.55,.06),(.36,1.55,.07),.13)
    for i in range(9): ball('yellow',(.38+.05*(i%3),.45+.05*(i//3),.03),.022,n=3)
    if lv>=2: post(.3,.3,0,1.0,.05);cyl('rope',(.3,.3,.95),(1.72,.3,.95),.012);post(1.75,.3,0,1.0,.05);[Face((.45+.2*i,.3,.94),(0,-1,0),1).plate(('red','yellow','teal')[i%3],[(-.07,0),(.07,0),(0,-.17)],0,.01) for i in range(7)]
    if lv>=4: totem(1.8,.75,1.2,.1);totem(.35,1.85,1.2,.1)
    tuft(.7,.08);bush(1.86,.45,.5)
def bar(lv=1):
    c=(1.08,1.08)
    lathe('log2',(c[0],c[1],0),[(.62,0),(.62,.42)],20)
    for i in range(22): a=i*.2856;cyl('log' if i%2 else 'plank',(c[0]+.62*math.cos(a),c[1]+.62*math.sin(a),0),(c[0]+.62*math.cos(a),c[1]+.62*math.sin(a),.42),.08)
    cyl('plank',(c[0],c[1],.42),(c[0],c[1],.49),.78,n=24);cyl('dark',(c[0],c[1],.49),(c[0],c[1],.495),.46,n=20)
    cyl('log',(c[0],c[1],.4),(c[0],c[1],1.5),.08)
    for i in range(4): a=.78+i*1.5708;cyl('log',(c[0]+.6*math.cos(a),c[1]+.6*math.sin(a),.45),(c[0]+.55*math.cos(a),c[1]+.55*math.sin(a),1.05),.045)
    ROOF[:]=['orange','straw','orange','orange2'] if lv<3 else ['straw','orange','straw3','orange2']
    cone(c,.88,.98,.55,5,1,r1=.06)
    if lv>=3: cone(c,.5,1.42,.4,4,0,r1=.06,seed=7)
    top=1.55 if lv<3 else 1.84
    for i in range(7): a=i*.9;cyl('palm' if i%2 else 'palm3',(c[0],c[1],top-.03),(c[0]+.3*math.cos(a),c[1]+.3*math.sin(a),top+.08-.06*(i%2)),.05,.01,5)
    flowerbig((c[0]-.08,c[1]-.08,top+.1),1.2,'red')
    for i,(a,m) in enumerate(((3.3,'clay2'),(3.75,'yellow'),(4.2,'leaf'),(4.65,'clay2'),(5.0,'orange'))): x,y=c[0]+.66*math.cos(a),c[1]+.66*math.sin(a);lathe('shing2' if m=='clay2' else 'clay',(x,y,.49),[(.02,0),(.075,.03),(.08,.1),(.06,.12)]);ball('white' if m=='clay2' else m,(x,y,.59),.055,.6,5);cyl('red',(x,y,.6),(x+.04,y+.04,.74),.01)
    for a in((3.2,3.93,4.7) if lv<2 else (2.9,3.4,3.93,4.45,4.95)): x,y=c[0]+.95*math.cos(a),c[1]+.95*math.sin(a);cyl('log2',(x,y,0),(x,y,.24),.07);cyl('red',(x,y,.24),(x,y,.29),.1)
    if lv>=2:
        for i in range(8): a=2.4+i*.42;x,y=c[0]+.92*math.cos(a),c[1]+.92*math.sin(a);cyl('rope',(x,y,.98),(x,y,.88),.008);ball('glow',(x,y,.84),.05,1.2,5)
    if lv>=4: totem(.3,1.72,1.0,.09);totem(1.72,.3,1.0,.09)
    bush(.14,.6,.55);bush(1.55,.12,.5,'yellow');tuft(.12,1.4)
def pigs():
    SAG.update(z=.9,amp=.12);ROOF[:]=['shing','shing','shing2','twig'];x0,x1,y0,y1=1.75,2.8,.35,2.65;zt=.9
    poly('mud',[(.35,.4,.02),(1.0,.3,.02),(1.6,.5,.02),(1.75,1.4,.02),(1.6,2.3,.02),(.9,2.65,.02),(.4,2.2,.02),(.28,1.3,.02)],[tuple(range(8))]);ell('mud2',(.85,1.8,.0),(.42,0,0),(0,.36,0),(0,0,.05),6)
    logwall((x0,y0,0),(x1,y0,0),0,zt);poly('dark',[(x0+.35,y0,0),(x0+.35,y1,0),(x0+.35,y1,zt),(x0+.35,y0,zt)],[(0,1,2,3)])
    for y in(y0,1.1,1.9,y1): post(x0,y,0,zt,.075)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+.7)],[(0,1,2)]);gable(x0,x1,y0,y1,zt,.72,over=.17,tiers=5,band=None)
    f=Face((x0-.2,1.5,zt+.3),(-1,0,.4),1);f.disc('pig',0,0,.27,.24,0,.1);f.disc('pig2',0,-.04,.12,.09,.1,.16);[f.disc('black',q*.12,.08,.03,.035,.1,.12) for q in(-1,1)];[f.plate('pig2',[(q*.12,.16),(q*.26,.32),(q*.26,.12)],.02,.1) for q in(-1,1)]
    pig(.8,.9,1.15,3.7);pig(1.2,1.95,1.2,4.2);pig(.75,2.2,.75,3.3);pig(1.35,1.3,.7,4.8)
    fence([(.12,.12),(2.88,.12)],.32);fence([(.12,.12),(.12,1.25)],.32);fence([(.12,1.85),(.12,2.88)],.32)
    box('log2',.35,1.35,.02,.6,2.0,.16);box('yellow',.38,1.38,.15,.57,1.97,.18);tuft(.05,1.4);bush(2.7,.05,.5);tuft(1.4,.05)
def farm(crop,st):
    random.seed(3);poly('mud2',[(.1,.1,.02),(1.9,.1,.02),(1.9,1.9,.02),(.1,1.9,.02)],[(0,1,2,3)])
    X=[.4+.4*i for i in range(4)]
    for x in X: ell('mud',(x,1,.03),(.15,0,0),(0,.86,0),(0,0,.09),6)
    if crop:
        for x in X:
            for k in range({'wheat':9,'corn':5,'pumpkin':3,'watermelon':3}[crop]):
                n={'wheat':9,'corn':5,'pumpkin':3,'watermelon':3}[crop];y=.28+1.45*(k+.5*(n<4)*(X.index(x)%2)*.6)/(n-1 if n>3 else 2.4);g=st/3
                if st==1: [cyl('leaf',(x,y,.1),(x+.07*math.cos(a),y+.07*math.sin(a),.2),.022,.006,5) for a in(0,1.6,3.1,4.7)];continue
                if crop=='wheat':
                    for q in range(6): a=random.uniform(0,6);h=.32*g+.12;dx,dy=.05*math.cos(a),.05*math.sin(a);cyl('wheat' if st==3 else 'mel2',(x+dx,y+dy,.08),(x+2*dx,y+2*dy,.1+h),.012,n=4);ell('wheat' if st==3 else 'mel2',(x+2.1*dx,y+2.1*dy,.14+h),(.024,0,0),(0,.024,0),(0,0,.07),4)
                elif crop=='corn':
                    h=.62*g+.05;cyl('leaf2',(x,y,.08),(x,y,.1+h),.025);[cyl('leaf' if q%2 else 'mel2',(x,y,.14+h*q/5),(x+.17*math.cos(q*2.1),y+.17*math.sin(q*2.1),.24+h*q/5),.03,.005,5) for q in range(5)]
                    if st==3: [ell('yellow',(x-.05*e,y-.05,.36+.13*e),(.04,0,.01),(0,.04,0),(0,0,.1),5) for e in(0,1)]
                else:
                    for q in range(5 if crop=='pumpkin' or st<3 else 2): a=q*1.257+k;ell('leaf' if q%2 else 'leaf2',(x+.13*math.cos(a),y+.13*math.sin(a),.13),(.08,0,.02),(0,.07,0),(0,0,.03),4)
                    if st==3:
                        if crop=='pumpkin':
                            for q in range(7): a=q*.9;ell('orange' if q%2 else 'orange2',(x+.055*math.cos(a),y+.055*math.sin(a),.2),(.08,0,0),(0,.08,0),(0,0,.105),5)
                            cyl('leaf2',(x,y,.28),(x+.02,y,.36),.022)
                        else: ell('mel2',(x,y,.21),(.13,0,0),(0,.19,0),(0,0,.12),7);[ell('leaf2',(x+.036*math.cos(a),y,.21+.034*math.sin(a)),(.1*abs(math.cos(a))+.018,0,.0),(0,.183,0),(0,0,.092*abs(math.sin(a))+.018),6) for a in [-.2+q*.55 for q in range(7)]]
                    else: ball('yellow',(x,y,.2),.04,n=4)
    fence([(.08,.08),(1.92,.08)],.24);fence([(.08,.08),(.08,.78)],.24);fence([(.08,1.22),(.08,1.92)],.24);fence([(1.92,.08),(1.92,1.92),(.08,1.92)],.2);tuft(.04,.5);tuft(1.3,.03);rock(.05,1.85,.6)
def hutx(lv=1):   # 오두막: 1레벨은 그대로, 덧붙여 커짐
    hut();c=(1.0,1.0)
    if lv>=2:
        fence([(1.9,.08),(1.15,.08)],.24);fence([(.08,1.9),(.08,1.2)],.24)
        for y in(.0,.5): cyl('log',(.16,1.25+y,0),(.16,1.25+y,.62),.03)
        cyl('rope',(.16,1.2,.6),(.16,1.8,.6),.014);hide((.14,1.5,.42),(-1,0,0),.55)
    if lv>=3: cone(c,.34,1.62,.42,4,0,r1=.05,seed=9);tuftop(c,2.02,.8);totem(.22,1.02,.9,.09)
    if lv>=4:
        totem(1.45,.2,1.0,.1);skull((c[0]-.55,c[1]-.5,1.12),(-1,-1,.3),.8)
        for i in range(7): Face((c[0]-.03,c[1]-.03,2.12),(-1,-1,0)).feather(0,0,-1.2+.4*i,.4,('white','red','teal')[i%3],('red','yellow','cream')[i%3],.02)
def nice(lv=1):   # 좋은 오두막: 돌 기단 위 둥근 집, 밝은 짚에 청록 띠, 앞에 작은 현관 지붕
    ROOF[:]=['straw3','cream','straw3','straw'];BAND[0]='teal';c=(1.06,1.06);R=.66;D=math.pi*1.13
    cyl('stone2',(*c,0),(*c,.16),.86,.82,22,cap='stone')
    for i in range(24): a=i*.2618;ball('stone' if i%2 else 'stone3',(c[0]+.84*math.cos(a),c[1]+.84*math.sin(a),.08),.1,.8,4)
    XF.append(Matrix.Translation((0,0,.16)));roundwall(c,R,0,.86,D);o=V((math.cos(D),math.sin(D),0));q=V((-o.y,o.x,0));m=V((*c,0))+o*(R+.05)
    for s in(-1,1):
        p=m+q*s*.33;cyl('log',p,p+V((0,0,.84)),.07,cap='end');p2=m+o*.26+q*s*.36;cyl('log',p2-V((0,0,.1)),p2+V((0,0,.72)),.05,cap='end')
    P0,P1=m+o*.38-q*.5+V((0,0,.68)),m+o*.38+q*.5+V((0,0,.68));slope(P0,P1,m-o*.05-q*.5+V((0,0,1.0)),m-o*.05+q*.5+V((0,0,1.0)),3,band=None,seed=3)
    for a in(4.45,2.6): f=Face((c[0]+(R+.09)*math.cos(a),c[1]+(R+.09)*math.sin(a),.5),(math.cos(a),math.sin(a),0),1);f.disc('plank',0,0,.17,.17,0,.03);f.disc('dark',0,0,.12,.12,.03,.04);f.plate('plank',[(-.015,-.12),(.015,-.12),(.015,.12),(-.015,.12)],.04,.05);f.plate('plank',[(-.12,-.015),(.12,-.015),(.12,.015),(-.12,.015)],.04,.05)
    cone(c,.9,.84,.62,7,1,r1=.3,seed=4)
    if lv>=3: cone(c,.46,1.36,.5,4,0,r1=.06,seed=6);top=1.86
    else: cone(c,.36,1.4,.34,3,None,r1=.06,seed=6);top=1.72
    tuftop(c,top,.8)
    for i in range(3+2*min(lv,3)): n=3+2*min(lv,3);Face((c[0]-.04,c[1]-.04,top+.1),(-1,-1,0)).feather(0,0,-1.1+2.2*i/(n-1),.3+.04*lv,('white','teal','red')[i%3],('teal','cream','yellow')[i%3],.02)
    XF.pop()
    for i,s in enumerate((.13,.1)): cyl('stone',m+o*(.3+.2*i),m+o*(.3+.2*i)+V((0,0,.05)),s,n=9)
    bush(1.55,.12,.75);bush(.12,1.7,.8,'yellow');jar(.3,.28,.8);tuft(1.9,.3)
    if lv>=2: jar(.52,.16,.65,'teal');fence([(1.92,.08),(1.1,.08)],.22);bush(1.2,.16,.55,'red')
    if lv>=4: totem(.16,1.3,1.05,.1);totem(1.3,.16,1.05,.1)
def house(lv=1):   # 집: 네모 통나무집, 밤색 나무 널 지붕 + 굴뚝
    ROOF[:]=['shing','shing','terra2','shing2'];BAND[0]='red';SAG.update(c=1,h=1,z=1.0,amp=.12);x0,x1,y0,y1=.62,1.82,.24,1.76;zt=.92
    stones((x0,y0-.05,0),(x1,y0-.05,0),.09);stones((x0-.04,y0,0),(x0-.04,y1,0),.09)
    logwall((x0,y0,0),(x0,.74,0),0,zt,.075);logwall((x0,1.22,0),(x0,y1,0),0,zt,.075);logwall((x0,y0,0),(x1,y0,0),0,zt,.075)
    box('dark',x0+.02,.72,0,x0+.06,1.24,.74);box('log2',x0-.05,.74,.02,x0+.0,1.0,.7)          # 반쯤 열린 문
    for y in(.74,1.22): cyl('log',(x0-.05,y,0),(x0-.05,y,.78),.055,cap='end')
    cyl('log',(x0-.06,.64,.78),(x0-.06,1.32,.78),.06,cap='end')
    for y in(y0,y1): post(x0-.02,y,0,zt,.075)
    post(x1,y0,0,zt,.075)
    f=Face((1.22,y0-.1,.52),(0,-1,0),1);f.plate('plank',[(-.2,-.16),(.2,-.16),(.2,.16),(-.2,.16)],0,.03);f.plate('dark',[(-.14,-.11),(.14,-.11),(.14,.11),(-.14,.11)],.03,.04);f.plate('plank',[(-.015,-.11),(.015,-.11),(.015,.11),(-.015,.11)],.04,.05)
    for q in(-1,1): f.plate('red',[(q*.21,-.15),(q*.33,-.15),(q*.33,.15),(q*.21,.15)],.0,.04)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+.68)],[(0,1,2)]);gable(x0,x1,y0,y1,zt,.7,over=.17,tiers=6)
    for k in range(6): cyl('stone' if k%2 else 'stone2',(1.42,1.45,zt+.3+.11*k),(1.42,1.45,zt+.42+.11*k),.13-.006*k,n=8)
    f=Face((XM,y0-.03,zt+.3),(0,-1,0),.6);f.disc('yellow',0,0,.2,.2,0,.04);f.disc('red',0,0,.12,.12,.04,.06)
    for i in range(2): cyl('stone',(.4-.2*i,.98,0),(.4-.2*i,.98,.04),.12,n=9)
    jar(.25,.4,.85);bush(.2,1.55,.75);bush(1.7,.08,.6,'yellow')
    if lv>=2:
        for x in(.95,1.18,1.41): cyl('log',(x,.02,.07),(x,.16,.07),.07,cap='end')
        cyl('log',(1.06,.02,.19),(1.06,.16,.19),.07,cap='end');cyl('log',(1.3,.02,.19),(1.3,.16,.19),.07,cap='end');jar(.42,.2,.6,'clay2')
    if lv>=3:   # 앞 현관 지붕
        for y in(.62,1.34): cyl('log',(.24,y,0),(.24,y,.66),.05,cap='end')
        slope((.14,1.46,.62),(.14,.5,.62),(x0+.02,1.46,.98),(x0+.02,.5,.98),3,band=None,seed=6)
    if lv>=4:   # 지붕 다락창
        box('log',.72,.8,1.2,1.0,1.2,1.5);box('dark',.70,.88,1.24,.73,1.12,1.44);slope((.62,1.3,1.46),(.62,.7,1.46),(1.12,1.3,1.74),(1.12,.7,1.74),2,band=None,seed=8);totem(.16,1.78,.95,.09)
    if lv>=5:
        totem(1.86,.2,.95,.09);skull((XM-.02,y0-.16,zt+.72),(0,-1,.1),.8)
        for i in range(5): Face((XM,y0-.1,zt+.84),(-1,-1,0)).feather(0,0,-1+.5*i,.34,('white','red')[i%2],('red','yellow')[i%2],.02)
def forester(lv=1):   # 나무집: 굵은 나무 줄기에 문, 가지 위 작은 집
    c=V((1.08,1.08,0))
    for i in range(9):
        a=i*.698+.2;d=V((math.cos(a),math.sin(a),0));cyl('log2' if i%2 else 'log',c+d*.2+V((0,0,.38)),c+d*(.62+.1*(i%3))+V((0,0,.02)),.13,.04,8)
    lathe('log',c,[(.52,0),(.4,.2),(.34,.5),(.32,.85),(.36,1.15),(.3,1.3)],14)
    for i in range(14): a=i*.449;d=V((math.cos(a),math.sin(a),0));cyl('log2',c+d*.47+V((0,0,.03)),c+d*.33+V((0,0,.9)),.022,n=5)
    f=Face((c.x-.4,c.y-.12,.36),(-1,-.25,.2),1);f.plate('plank',[(-.22,-.34),(.22,-.34),(.22,.05),(.13,.24),(0,.31),(-.13,.24),(-.22,.05)],-.06,.05);f.plate('dark',[(-.16,-.34),(.16,-.34),(.16,.03),(.09,.18),(0,.24),(-.09,.18),(-.16,.03)],.05,.06)
    f=Face((c.x-.06,c.y-.38,.62),(-.1,-1,.1),1);f.disc('plank',0,0,.13,.13,-.03,.05);f.disc('dark',0,0,.09,.09,.05,.06)
    fl='pink' if lv>=4 else 'red' if lv>=2 else None
    for x,y,z,r,s in((1.5,1.5,1.62,.5,1),(.62,1.42,1.5,.44,2),(1.44,.64,1.5,.44,3),(1.1,1.1,1.95,.52,4),(.8,.82,1.72,.36,5)): leafy((x,y,z),r,.78,330,sd=s,fl=fl)
    def nest(x,y,z,k=1):
        box('plank2',x-.24*k,y-.24*k,z-.04,x+.24*k,y+.24*k,z);box('log',x-.15*k,y-.15*k,z,x+.15*k,y+.15*k,z+.24*k);box('dark',x-.17*k,y-.06*k,z+.02,x-.14*k,y+.06*k,z+.17*k)
        a=V((x,y,0));cone((x,y),.27*k,z+.2*k,.26*k,3,None,r1=.03,seed=3)
        cyl('log2',(x,y,z-.04),(1.08,1.08,z-.35),.05)
    nest(.52,.98,1.18)
    if lv>=2: nest(1.02,.42,1.05,.9);[cyl('rope',(.28,.8+q,.02),(.44,.86+q,1.16),.016) for q in(0,.16)];[cyl('plank',(.28+.022*i,.8+.008*i,.1+.15*i),(.28+.022*i,.96+.008*i,.1+.15*i),.018) for i in range(7)]
    if lv>=3: fence([(.08,1.9),(.08,1.3)],.22);fence([(1.9,.08),(1.3,.08)],.22);[cyl('log',(1.5+.13*i,.2,.07),(1.5+.13*i,.44,.07),.065,cap='end') for i in range(3)]
    if lv>=4: totem(1.84,.5,.9,.09);[ball('glow',(.52+.18*i,.98-.17*i,1.1),.05,1.2,5) for i in range(1,3)]
    jar(.4,.2,.7);jar(.2,1.12,.6,'clay2');bush(1.55,.16,.6);tuft(.15,1.6);bush(.2,1.75,.6,'yellow');axe(.62,.3,.02,.42)
def hq(lv=1):   # 본부: 돌 기단 위 두 층짜리 큰 회관 (4x4칸)
    ROOF[:]=['straw','straw','straw3','straw2'];BAND[0]='red';SAG.update(c=2,h=2,z=1.75,amp=.16)
    P=.3;box('stone2',.55,.3,0,3.7,3.7,P-.02);wallstone((.55,.3,0),(3.7,.3,0),0,P,.34,.1,3);wallstone((.55,.3,0),(.55,3.7,0),0,P,.34,.1,4);box('stone',.6,.35,P-.03,3.7,3.7,P)
    for i in range(3): box('stone3' if i%2 else 'stone',.52-.2*(i+1),1.5,0,.55-.2*i,2.5,P-.09*i-.03)
    for y in(1.4,2.6): box('stone2',.0,y-.1,0,.6,y+.1,.26);ell('stone',(.12,y,.32),(.16,0,0),(0,.13,0),(0,0,.12),6)   # 거북 돌
    x0,x1,y0,y1=1.25,3.5,.55,3.45;zt=1.55
    logwall((x0,y0,0),(x0,1.5,0),P,zt,.1);logwall((x0,2.5,0),(x0,y1,0),P,zt,.1);logwall((x0,y0,0),(x1,y0,0),P,zt,.1)
    poly('dark',[(x0+.06,1.45,P),(x0+.06,2.55,P),(x0+.06,2.55,zt),(x0+.06,1.45,zt)],[(0,1,2,3)])
    for s in(-1,1):
        for i in range(4): cyl('cream' if i%2 else 'rope',(x0-.02,2+s*(.5-.07*i),P),(x0-.02,2+s*(.5-.02*i),zt-.05),.045,n=7)     # 휘장
    for y in(y0,1.45,2.55,y1): post(x0-.05,y,P,zt,.12)
    post(x1,y0,P,zt,.12)
    for x in(1.9,2.75): shield((x,y0-.13,1.0),(0,-1,0),1.1)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+.95)],[(0,1,2)])
    gable(x0,x1,y0,y1,zt,1.0,over=.26,tiers=7)
    # 앞 현관 지붕 (왼쪽 앞)
    for y in(1.3,2.7): post(.82,y,P,1.3,.1)
    slope((.62,2.95,1.26),(.62,1.05,1.26),(1.3,2.95,1.72),(1.3,1.05,1.72),4,band=1,seed=11)
    mask((.86,2.0,1.72),(-1,0,.3),.62)
    XF.append(Matrix.Translation((0,0,2.2)));SAG['z']=9;z2=.5
    a0,a1,b0,b1=1.85,2.9,1.15,2.85
    logwall((a0,b0,0),(a0,b1,0),0,z2,.08);logwall((a0,b0,0),(a1,b0,0),0,z2,.08)
    for y in(1.6,2.4): box('dark',a0-.1,y-.14,.14,a0-.07,y+.14,.38)
    for y in(b0,b1): post(a0-.03,y,0,z2,.08)
    XF.pop();SAG['z']=2.75;SAG['amp']=.1;poly('plank2',[(a0,b0,2.7),(a1,b0,2.7),((a0+a1)/2,b0,3.2)],[(0,1,2)]);gable(a0,a1,b0,b1,2.7,.55,over=.22,tiers=4)
    n=5+2*min(lv,3)
    for i in range(n): a=-1.25+2.5*i/(n-1);Face((2.1,1.88,3.42),(-1,-.35,.1),1).feather(.16*math.sin(a),0,a,.42+.05*min(lv,3),('white','cream','white')[i%3],('red','teal','red')[i%3] if lv>2 else 'red',.02*(i%2))
    f=Face((2.0,1.86,3.42),(-1,-.35,.1),1);f.disc('red',0,0,.17,.11,.0,.05);f.disc('yellow',0,0,.09,.07,.05,.08)
    jar(.3,1.0,1.0);jar(.32,.72,.75,'clay2');bush(.3,3.1,1.0);bush(3.0,.12,.9,'yellow');tuft(1.6,.12)
    if lv>=2: totem(.45,.2,1.5,.17);totem(.2,3.55,1.5,.17)
    if lv>=3: totem(3.75,.14,1.5,.17);[Face((x0-.2,y,1.62),(-1,0,0),1).plate('teal',[(-.12,0),(.12,0),(.12,-.36),(0,-.48),(-.12,-.36)],0,.02) for y in(.85,3.15)]
    if lv>=4:
        for x in(1.6,2.45,3.3): cyl('log',(x,.2,P),(x,.2,1.2),.07,cap='end')
        slope((3.55,.06,1.16),(1.4,.06,1.16),(3.55,.5,1.5),(1.4,.5,1.5),3,band=None,seed=12);basket(1.9,.12,1.1,'red');jar(2.3,.12,.9)
        for y in(1.2,2.8): cyl('log',(.35,y,.2),(.35,y,.8),.045);ball('glow',(.35,y,.9),.11,1.4,6)
    if lv>=5:
        for s in(-1,1): Face((2.3,2+s*.95,3.1),(-1,0,0),1).plate('red',[(0,0),(.42*s,-.1),(0,-.24)],0,.02);cyl('log',(2.3,2+s*.95,2.8),(2.3,2+s*.95,3.4),.03)
        f=Face((1.02,2.0,2.35),(-1,0,.6),1);f.disc('yellow',0,0,.3,.3,0,.06);f.disc('orange',0,0,.2,.2,.06,.09);[f.plate('yellow',[(.3*math.cos(a-.12),.3*math.sin(a-.12)),(.44*math.cos(a),.44*math.sin(a)),(.3*math.cos(a+.12),.3*math.sin(a+.12))],0,.05) for a in[i*.785 for i in range(8)]]
def build_site(N):   # 공사장: 기초 돌 + 기둥 뼈대 + 자재
    SAG['z']=9;a,b=.35 if N<3 else .5,N-.22;h=.95 if N<3 else 1.25 if N<4 else 1.5
    wallstone((a,a,0),(b,a,0),0,.16,.26,.09,3);wallstone((a,a,0),(a,b,0),0,.16,.26,.09,4);m=(a+b)/2;K=[a,b] if N<3 else [a,m,b]
    for x in K:
        for y in K:
            if N>2 and x==m and y==m: continue
            cyl('log',(x,y,0),(x,y,h+(.25 if (x+y)>2*m else 0)),.065,cap='end');cyl('rope',(x,y,h*.5-.04),(x,y,h*.5+.04),.085)
    for z in(h*.5,h): 
        for u in(a,b): cyl('plank',(u,a-.12,z),(u,b+.12,z),.045,cap='end');cyl('plank',(a-.12,u,z),(b+.12,u,z),.045,cap='end')
    cyl('log2',(b,a,h*.5),(m,a,h),.04);cyl('log2',(a,b,h*.5),(a,m,h),.04)
    for i in range(int((b-m)/.16)): box('plank' if i%2 else 'plank2',m+.16*i,m,h*.5+.03,m+.16*i+.145,b,h*.5+.08)           # 안쪽 발판
    logwall((b,a,0),(b,b,0),.05,h*.42,.07);logwall((a+.3,b,0),(b,b,0),.05,h*.42,.07)
    for s in(-.1,.1): cyl('log2',(a-.24,a+.5+s,0),(a-.02,a+.5+s,h+.1),.025)
    for i in range(6): z=.12+i*h/6.2;cyl('plank',(a-.23+.22*z/h,a+.38,z),(a-.23+.22*z/h,a+.62,z),.02)
    for i,(x,z) in enumerate(((0,.08),(.17,.08),(.085,.22))): cyl('log',(N*.5+x,.03,z),(N*.5+x,.3,z),.08,cap='end')
    for i in range(4): box('plank' if i%2 else 'end',.06,N*.62,.01+.05*i,.28,N*.62+.55,.05+.05*i)
    boulder(N-.35,.14,.6);boulder(.16,.2,.55,sd=4);basket(.14,N*.45,.7,'stone');tuft(.1,N-.15)
def quarryx(lv):   # 채석장 레벨업: 1레벨 건물에 덧붙임
    quarry()
    if lv>=2:   # 돌 드는 나무 기중기
        cyl('log',(1.12,.98,0),(1.12,.98,1.55),.08,cap='end');cyl('log',(1.3,1.16,1.5),(.5,.36,1.72),.06,cap='end');cyl('log2',(1.12,.98,1.05),(.78,.64,1.62),.045);cyl('rope',(1.12,.98,1.42),(1.12,.98,1.6),.11)
        cyl('rope',(.54,.4,1.68),(.54,.4,1.12),.018);obox('stone',(.54,.4,.98),(.15,0,0),(0,.15,0),(0,0,.12));cyl('rope',(.54,.4,.85),(.54,.4,1.11),.03)
    if lv>=3:   # 오른쪽 앞 작업장 지붕
        for x in(1.42,2.78): cyl('log',(x,.34,0),(x,.34,.8),.06,cap='end')
        slope((2.92,.2,.76),(1.3,.2,.76),(2.92,.98,1.14),(1.3,.98,1.14),4,band=None,seed=9);totem(.2,2.82,1.2,.13)
    if lv>=4:
        for y in(1.42,2.33): cyl('log',(1.02,y,0),(1.02,y,.62),.04);ball('glow',(1.02,y,.7),.09,1.4,6)
        f=Face((1.4,1.9,1.5),(-1,0,.5),1);f.disc('log2',0,0,.3,.3,-.02,.04);f.disc('yellow',0,0,.25,.25,.04,.08);f.disc('red',0,0,.13,.13,.08,.1)
        for i in range(7): Face((2.12,1.05,1.98),(-1,-1,0)).feather(0,0,-1.2+.4*i,.45,('white','red','teal')[i%3],('red','yellow','cream')[i%3],.02)
        totem(2.86,.2,1.15,.12)
def lumberx(lv):   # 제재소 레벨업: 1레벨 건물에 덧붙임
    lumber()
    if lv>=2:   # 통나무 드는 기중기 + 높아진 판자 더미
        cyl('log',(1.12,.42,0),(1.12,.42,1.5),.075,cap='end');cyl('log',(1.26,.28,1.46),(.42,1.12,1.68),.055,cap='end');cyl('log2',(1.12,.42,1.0),(.76,.78,1.58),.04);cyl('rope',(1.12,.42,1.36),(1.12,.42,1.54),.1)
        cyl('rope',(.46,1.08,1.65),(.46,1.08,1.02),.018);cyl('log',(.46,.68,.92),(.46,1.48,.92),.12,cap='end');cyl('rope',(.46,1.0,.92),(.46,1.16,.92),.135)
        for i in range(4): box('end' if i%2 else 'plank',.2,.55,.27+.05*i,.55,1.25,.31+.05*i)
    if lv>=3:   # 장승 + 세워 둔 판자 + 두 번째 장작더미
        totem(.3,2.74,1.15,.12);totem(2.76,.1,1.1,.11)
        for r,row in enumerate((3,2,1)):
            for i in range(row): x=.36+.2*(i+r*.5);cyl('log',(x,1.95,.42+.17*r) if 0 else (x-.1,1.9,.1+.17*r),(x-.1,2.55,.1+.17*r),.095,cap='end')
    if lv>=4:   # 금빛 톱날 간판 + 등불 + 깃털
        f=Face((1.58,1.5,1.86),(-1,0,.6),1)
        f.plate('yellow',[(r*math.cos(i*.2618),r*math.sin(i*.2618)) for i in range(24) for r in[(.4 if i%2 else .3)]],0,.05);f.disc('orange',0,0,.2,.2,.05,.08);f.disc('yellow',0,0,.1,.1,.08,.1)
        for y in(.98,2.72): cyl('log',(1.2,y,0),(1.2,y,.66),.04);ball('glow',(1.2,y,.74),.09,1.4,6)
        for i in range(7): Face((2.07,.1,2.2),(-1,-1,0)).feather(0,0,-1.2+.4*i,.45,('white','red','teal')[i%3],('red','yellow','cream')[i%3],.02)
def tradex(lv):   # 교역소 레벨업
    trade()
    if lv>=2:   # 삼각 깃발 줄 + 물건 더
        for x,y in((.36,.1),(.36,1.9)): cyl('log',(x,y,0),(x,y,1.12),.035,cap='end')
        cyl('rope',(.36,.1,1.08),(.36,1.9,1.08),.012)
        for i in range(8): y=.2+.21*i;poly(('red','yellow','teal')[i%3],[(.355,y,1.08),(.355,y+.15,1.08),(.355,y+.075,.9)],[(0,1,2)])
        jar(.55,.14,.6,'teal');basket(.18,1.0,.75,'mel2')
    if lv>=3:   # 장승 + 오른쪽 앞 작은 차양 진열대
        totem(1.78,.17,.95,.1);totem(.2,1.8,.95,.1)
        box('plank',.95,.1,0,1.6,.26,.34);basket(1.1,.18,.6,'orange');
        for i in range(5): box(('red','cream')[i%2],.9+.15*i,.06,.62,1.05+.15*i,.28,.66)
        for x in(.92,1.62): cyl('log',(x,.08,0),(x,.08,.62),.03)
    if lv>=4:   # 해 모양 금화 간판 + 등불 + 깃털
        f=Face((.95,1.0,1.55),(-1,0,.5),1);[f.plate('yellow',[(.27*math.cos(a-.15),.27*math.sin(a-.15)),(.44*math.cos(a),.44*math.sin(a)),(.27*math.cos(a+.15),.27*math.sin(a+.15))],0,.05) for a in[i*.785 for i in range(8)]]
        for i in range(9): Face((1.88,1.0,1.62),(-1,-1,0)).feather(0,0,-1.2+.3*i,.42,('white','red','teal')[i%3],('red','yellow','cream')[i%3],.02)
        for x,y in((.12,.16),): cyl('log',(x,y,0),(x,y,.5),.035);ball('glow',(x,y,.57),.08,1.4,6)
        for i in range(9): cyl('yellow',(.62+.03*(i%3),.16+.05*(i//3),.01+.03*(i%4)),(.62+.03*(i%3),.16+.05*(i//3),.035+.03*(i%4)),.06,n=10)
def ware4(lv):   # 창고 4~7레벨
    ware3();SAG['z']=9
    totem(2.88,.12,1.2,.13)
    if lv>=5:   # 줄무늬 차양 진열대
        for y in(1.98,2.8): cyl('log',(.2,y,0),(.2,y,.78),.05,cap='end')
        awning(.12,.92,1.9,2.88,.78,1.12,['teal','cream'],8);fence([(.06,.12),(.06,1.15)],.24)
    if lv>=6:   # 뒤쪽 둥근 탑
        c=(2.3,2.45)
        for i in range(16): a=i*.3927;cyl('log' if i%2 else 'log2',(c[0]+.36*math.cos(a),c[1]+.36*math.sin(a),1.3),(c[0]+.36*math.cos(a),c[1]+.36*math.sin(a),2.75),.075,cap='end')
        for q in(3.6,4.3): f=Face((c[0]+.42*math.cos(q),c[1]+.42*math.sin(q),2.5),(math.cos(q),math.sin(q),0),1);f.disc('dark',0,0,.08,.12,0,.02)
        cone(c,.6,2.7,.55,5,1,seed=12);tuftop(c,3.22,.7)
    if lv>=7:
        f=Face((.98,1.5,1.98),(-1,0,.6),1);f.disc('yellow',0,0,.26,.26,0,.06);f.disc('orange',0,0,.17,.17,.06,.09);[f.plate('yellow',[(.26*math.cos(a-.13),.26*math.sin(a-.13)),(.4*math.cos(a),.4*math.sin(a)),(.26*math.cos(a+.13),.26*math.sin(a+.13))],0,.05) for a in[i*.785 for i in range(8)]]
        for y in(1.12,1.88): cyl('log',(.12,y,0),(.12,y,.62),.04);ball('glow',(.12,y,.7),.09,1.4,6)
        for i in range(7): Face((2.22,2.38,3.3),(-1,-1,0)).feather(0,0,-1.2+.4*i,.4,('white','red','teal')[i%3],('red','yellow','cream')[i%3],.02)
ROCKS={'boulder_1':[(1,1,.35,.62,.95,'rk3',1),(.45,.75,.22,.38,.8,'rk',2),(1.0,.3,.28,.42,.85,'rk',3)],
 'boulder_2':[(1.1,1.1,.75,.48,1.1,'rk3',4),(.55,1.0,.3,.42,.85,'rk',5),(1.05,.45,.32,.44,.9,'rk',6),(.55,.45,.18,.28,.8,'rk3',7)],
 'boulder_3':[(1.1,1.1,.4,.72,.72,'rk3',8),(.5,.55,.2,.36,.8,'rk',9),(1.25,.35,.2,.32,.8,'rk',10)],
 'boulder_4':[(1,1,.2,.34,.75,'rk3',11),(.62,.95,.1,.2,.7,'rk',12),(.95,.6,.12,.22,.75,'rk',13)],
 'boulder_5':[(1,1,.3,.44,1.0,'rk3',14),(.95,.45,.16,.28,.8,'rk',15),(.5,.8,.1,.2,.75,'rk',16)],
 'boulder_6':[(1.2,1.2,.35,.42,.9,'rk3',17),(.6,1.3,.22,.34,.8,'rk',18),(1.3,.6,.22,.36,.8,'rk',19),(.65,.65,.16,.3,.8,'rk3',20)],
 'stone':[(1,1,.24,.4,.85,'rk3',21),(1.0,.5,.14,.25,.8,'rk',22),(.55,.75,.1,.18,.75,'rk',23)],
 'gold_vein':[(1,1,.4,.58,1.0,'rk',24),(.55,.55,.18,.3,.8,'rk3',25),(1.2,.45,.18,.28,.8,'rk',26)],
 'big_stone':[(1.25,1.25,.75,.62,1.05,'rk3',27),(.55,1.25,.38,.5,.9,'rk',28),(1.3,.5,.4,.52,.9,'rk',29),(.7,.6,.26,.42,.85,'rk3',30),(.25,.9,.1,.2,.75,'rk',31),(1.0,.12,.1,.2,.75,'rk3',32)],
 'huge_stone':[(2.0,1.55,1.15,.82,.9,'rk3',71),(1.15,2.25,.7,.66,.95,'rk',72),(2.25,.7,.6,.6,.95,'rk',73),(1.3,1.2,.62,.62,.72,'rk3',74),(.6,1.75,.3,.42,.85,'rk',75),(1.5,.42,.3,.4,.85,'rk',76),(.75,.95,.18,.28,.8,'rk3',77),(.45,1.3,.09,.17,.75,'rk',78)]}
CR={  # 크고 각진 바위 덩이: (x,y,z,r,h,색,씨앗,이끼)
 'boulder_1':[(1,1,.4,.62,.85,'rk3',1,1),(.42,.85,.18,.34,.7,'rk',2,0),(1.05,.3,.24,.4,.75,'rk',3,0)],
 'boulder_2':[(1.05,1.05,.6,.55,1.25,'rk3',4,1),(.5,1.05,.25,.4,.8,'rk',5,0),(1.05,.4,.3,.46,.9,'rk',6,1)],
 'boulder_3':[(1.05,1.05,.38,.7,.62,'rk3',8,1),(.45,.6,.16,.32,.7,'rk',9,0)],
 'boulder_6':[(1.15,1.15,.3,.5,.75,'rk3',17,1),(.5,1.2,.18,.32,.75,'rk',18,0),(1.2,.5,.2,.36,.75,'rk',19,1)],
 'crag_1':[(1.6,1.6,1.1,.85,1.1,'rk3',101,1),(.85,1.9,.55,.68,.95,'rk',102,1),(1.9,.85,.7,.7,1.05,'rk',103,1),(.95,.95,.35,.55,.7,'rk3',104,1),(.35,1.4,.15,.3,.7,'rk',105,0)],
 'crag_2':[(1.4,1.8,1.25,.8,1.3,'rk',111,1),(1.9,1.0,.6,.78,.85,'rk3',112,1),(.75,1.35,.5,.62,.9,'rk3',113,1),(1.25,.55,.25,.42,.7,'rk',114,0)],
 'crag_3':[(1.75,1.35,.85,1.0,.8,'rk3',121,1),(.95,2.0,.75,.66,1.2,'rk',122,1),(.95,.9,.4,.6,.75,'rk',123,1),(1.9,.4,.3,.42,.8,'rk3',124,0)],
 'big_stone':[(1.2,1.2,.7,.66,1.15,'rk3',131,1),(.5,1.2,.32,.48,.8,'rk',132,1),(1.25,.45,.38,.5,.9,'rk',133,0),(.62,.55,.18,.34,.7,'rk3',134,0)],
 'huge_stone':[(1.75,1.7,1.15,.95,1.1,'rk3',141,1),(.9,2.05,.6,.72,.95,'rk',142,1),(2.1,.8,.75,.76,1.05,'rk',143,1),(1.05,1.0,.4,.62,.75,'rk3',144,1),(.4,1.45,.16,.32,.7,'rk',145,0),(1.55,.35,.18,.34,.7,'rk3',146,0)]}
CV=[(2.1,1.8,.95,1.0,1.1,'rk3',151,1),(2.35,.75,.6,.72,1.05,'rk',152,1),(1.6,2.5,.5,.62,1.05,'rk',153,1),(1.5,1.55,1.15,.66,.7,'rk',154,1),(1.5,.5,.34,.5,.85,'rk3',155,0),(1.1,2.6,.18,.34,.8,'rk3',156,0),(2.6,.22,.15,.26,.75,'rk3',157,0)]
def crags(L,ferns=()):
    for x,y,z,r,h,m,sd,mo in L:
        srock(x,y,z,r,h,m,sd,7.5)
        if mo and False:   # 이끼 원판은 눈처럼 보여서 안 붙임 (픽셀랩 글로만 요청)
            random.seed(sd)
            for i in range(3): a=random.uniform(2.5,5.4);q=r*.42;ell('moss' if i%2 else 'leaf2',(x+q*math.cos(a),y+q*math.sin(a),z+r*h*.86),(r*random.uniform(.25,.42),0,-.03),(0,r*random.uniform(.2,.34),-.03),(0,0,.07),6)
    for x,y,s in ferns: tuft(x,y,s)
def goldrock():   # 금맥: 각진 바위 앞면에 각진 금덩이가 박힘 (둥근 동전 모양 금지)
    crags([(1.15,1.15,.48,.68,.95,'rk3',201,0),(.42,1.2,.2,.36,.75,'rk',202,0),(1.2,.4,.22,.38,.75,'rk',203,0)])
    for x,y,z,r,sd in((.62,.8,.62,.2,1),(.52,.98,.3,.15,2),(.82,.55,.36,.19,3),(.72,.72,.92,.14,4),(1.02,.46,.74,.15,5),(.62,.62,.12,.13,6),(.28,.95,.36,.1,7)): srock(x,y,z,r,1.0,'yellow',300+sd,9)
def rockset(n):
    if n=='gold_vein': goldrock();return
    if n in CR: crags(CR[n],{'crag_1':((.55,.7,1.5),(1.5,.25,1.2)),'crag_2':((.7,.7,1.5),),'crag_3':((.5,1.3,1.4),(1.4,.3,1.4)),'big_stone':((.25,.8,1.2),(.95,.12,1.2)),'huge_stone':((.6,.55,1.6),(.15,1.9,1.3),(2.0,.1,1.3))}.get(n,()));return
    for x,y,z,r,h,m,sd in ROCKS[n]: srock(x,y,z,r,h,m,sd)
    random.seed(len(n))
    for i in range(4): a=2.6+i*.95;srock(1+.75*math.cos(a),1+.75*math.sin(a),.04,.08,.7,'rk3',50+i)
def cave2():   # 동굴: 크고 각진 바위산 + 통나무 입구
    crags(CV)
    for y in(.98,2.16): srock(1.1,y,.42,.34,1.2,'rk',int(y*40),7)
    cave_gate();bush(.2,2.6,.7);tuft(.25,2.0);tuft(1.7,.1);tuft(2.9,.12)
F={'lumber_mill':lumber,'theater':theater,'warehouse_1':ware,'warehouse_2':ware2,'warehouse_3':ware3,'hut_1':hut,'quarry_1':quarry,'jamboa_house':jamboa,'cave':cave,'cave_gate':cave_gate,'cave_floor':lambda:0,'cafeteria':cafe,'shaman_shop':shaman,'trading_post':trade,'pig_farm':pigs,'patch_empty':lambda:farm('',0)}
for l in(1,2,3,4): F[f'chicken_lair_{l}']=lambda l=l:chick(l);F[f'ancient_bar_{l}']=lambda l=l:bar(l)
for q in('watermelon','pumpkin','corn','wheat'):
    for l in(1,2,3): F[f'patch_{q}_{l}']=lambda q=q,l=l:farm(q,l)
for l in(1,2,3,4,5): F[f'house_{l}']=lambda l=l:house(l);F[f'main_{l}']=lambda l=l:hq(l)
for l in(1,2,3,4): F[f'hut_{l}']=lambda l=l:hutx(l);F[f'nice_hut_{l}']=lambda l=l:nice(l);F[f'forester_{l}']=lambda l=l:forester(l)
for l in(2,3,4): F[f'construction_{l}']=lambda l=l:build_site(l)
for l in(2,3,4): F[f'quarry_{l}']=lambda l=l:quarryx(l)
for l in(2,3,4): F[f'lumber_mill_{l}']=lambda l=l:lumberx(l);F[f'trading_post_{l}']=lambda l=l:tradex(l)
for l in(4,5,6,7): F[f'warehouse_{l}']=lambda l=l:ware4(l)
for q in list(ROCKS)+['crag_1','crag_2','crag_3']: F['rk_'+q]=lambda q=q:rockset(q)
F['cave2']=cave2
if __name__=='__main__':
    N=4 if n.startswith('main') or n=='construction_4' else 3 if n=='construction_3' or n in('cave2','rk_huge_stone','rk_crag_1','rk_crag_2','rk_crag_3','lumber_mill','theater','jamboa_house','cave','cave_gate','cave_floor','pig_farm') or n.startswith(('warehouse','quarry','lumber_mill')) else 2
    n!='cave_gate' and n[:3]!='rk_' and floor(N);F[n]();render(n,N,768,1.25 if n in('warehouse_4','warehouse_5','warehouse_6','warehouse_7') else 1.1 if n[:3]=='rk_' else 1.3125 if n.startswith('forester') else 1.1875 if n[:-2] in('hut','nice_hut','house') else 1.0)
