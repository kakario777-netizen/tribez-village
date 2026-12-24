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
F={'lumber_mill':lumber,'theater':theater,'warehouse_1':ware,'warehouse_2':ware2,'warehouse_3':ware3,'hut_1':hut,'quarry_1':quarry,'jamboa_house':jamboa,'cave':cave,'cave_gate':cave_gate,'cave_floor':lambda:0,'cafeteria':cafe,'shaman_shop':shaman,'trading_post':trade,'pig_farm':pigs,'patch_empty':lambda:farm('',0)}
for l in(1,2,3,4): F[f'chicken_lair_{l}']=lambda l=l:chick(l);F[f'ancient_bar_{l}']=lambda l=l:bar(l)
for q in('watermelon','pumpkin','corn','wheat'):
    for l in(1,2,3): F[f'patch_{q}_{l}']=lambda q=q,l=l:farm(q,l)
if __name__=='__main__':
    N=3 if n in('lumber_mill','theater','jamboa_house','cave','cave_gate','cave_floor','pig_farm') or n.startswith(('warehouse','quarry')) else 2
    n!='cave_gate' and floor(N);F[n]();render(n,N)
