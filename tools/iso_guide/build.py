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
        totem(.5,2.02,.95,.12)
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
    boulder(.62,.62,1.25);boulder(1.05,.5,.8,sd=3);boulder(2.35,.55,1.35,sd=2)
    for i,(x,y,z) in enumerate(((1.45,.42,0),(1.72,.42,0),(1.45,.68,0),(1.72,.68,0),(1.58,.55,.2))): obox('stone' if i%2 else 'stone2',(x,y,z+.1),(.125,.012*(i-2),0),(-.012*(i-2),.12,0),(0,0,.095))   # 다듬은 돌
    f=Face((.95,2.45,.36),(-1,-.5,.2),.75);cyl('log',f.p(.25,-.45),f.p(-.2,.4),.04);f.plate('stone2',[(-.55,.2),(-.2,.5),(.15,.5),(.1,.4),(-.2,.36),(-.5,.12)],-.04,.05)   # 곡괭이
    basket(.6,1.55,1.05,'stone');bush(.35,2.6,.7);tuft(2.9,.3);tuft(.35,.3)
N=2 if n.startswith('hut') else 3
floor(N);{'lumber_mill':lumber,'theater':theater,'warehouse_1':ware,'warehouse_2':ware2,'warehouse_3':ware3,'hut_1':hut,'quarry_1':quarry}[n]();render(n,N)
