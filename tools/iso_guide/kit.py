# 같은 카메라(2:1 정마름모)로 건물 밑그림을 만드는 도구. 칸 1 = 1. 앞 꼭짓점 (0,0), x=0 면이 왼쪽 앞, y=0 면이 오른쪽 앞
import bpy,math,random
from mathutils import Vector as V, Matrix
M={}
ROOF=['straw','straw','straw3','straw2']   # 지붕 재료: build 에서 ROOF[:]=[...] 로 바꿈
BAND=['red']   # 지붕 띠 색
PAL=dict(straw=(.93,.70,.29),straw2=(.80,.54,.19),straw3=(.98,.81,.45),red=(.78,.2,.14),cream=(1,.93,.78),log=(.66,.34,.16),log2=(.52,.25,.11),end=(.95,.74,.45),
 plank=(.8,.5,.25),plank2=(.7,.41,.19),dark=(.10,.07,.07),sand=(.93,.76,.48),sand2=(.85,.65,.38),under=(.5,.34,.2),stone3=(.78,.76,.75),palm=(.45,.66,.22),palm2=(.3,.5,.18),palm3=(.62,.76,.3),purp=(.5,.28,.62),purp2=(.38,.2,.5),bone=(.95,.9,.78),pig=(.97,.66,.62),pig2=(.88,.5,.48),mud=(.48,.32,.2),mud2=(.38,.25,.16),orange=(.96,.52,.1),orange2=(.86,.4,.08),mel=(.25,.55,.18),mel2=(.55,.78,.3),wheat=(.93,.74,.3),shing=(.62,.4,.26),shing2=(.5,.31,.2),rk=(.62,.57,.52),rk2=(.52,.47,.45),rk3=(.72,.67,.6),moss=(.45,.6,.22),twig=(.6,.42,.24),twig2=(.45,.3,.17),glow=(1,.8,.3),terra=(.85,.4,.24),terra2=(.7,.3,.18),leaf=(.36,.6,.18),leaf2=(.26,.48,.16),pink=(.95,.5,.6),white=(1,.97,.92),hide=(.86,.66,.42),hide2=(.55,.34,.19),grass=(.45,.72,.2),grass2=(.34,.6,.15),stone=(.66,.64,.66),stone2=(.52,.51,.56),
 rope=(.95,.84,.6),clay=(.93,.42,.14),clay2=(.82,.32,.1),curtain=(.78,.1,.12),curtain2=(.62,.06,.1),teal=(.12,.6,.6),yellow=(1,.78,.1),black=(.12,.08,.06))
class Acc:
    def __init__(s): s.v=[];s.f=[]
A={}
XF=[Matrix.Identity(4)]
SAG=dict(c=1.5,h=1.5,z=9.,amp=.0)   # 용마루 휨: 가운데가 처지고 양 끝이 들림
def soft(p):   # 바닥은 그대로 두고 위쪽만 손으로 지은 듯 휘고 비뚤게
    x,y,z=p;k=min(1,max(0,z-.06)/.5)
    x2=x+k*(.035*math.sin(2.1*y+1.9*z+.4)+.02*math.sin(4.3*y-z));y2=y+k*(.035*math.sin(2.4*x+2.2*z+1.1)+.02*math.sin(3.9*x+z))
    r=min(1,max(0,z-SAG['z'])/.7);u=(y-SAG['c'])/SAG['h']
    return (x2,y2,z+SAG['amp']*r*(u*u-.45)+k*.015*math.sin(3*x+2.6*y))
FL=[False]   # 바닥을 그리는 중이면 True: 재료 이름 뒤에 @ 를 붙여 바닥과 건물 몸통을 나눔 (FLOORMASK=1 이면 바닥만 흰색으로 뽑음)
def poly(m,vs,fs):
    if FL[0]: m+='@'
    a=A.setdefault(m,Acc());n=len(a.v);a.v+=[soft(XF[-1]@V(p)) for p in vs];a.f+=[[i+n for i in f] for f in fs]
def obox(m,c,ex,ey,ez):  # 중심, 반축 벡터 3개
    c=V(c);ex,ey,ez=V(ex),V(ey),V(ez)
    vs=[c+sx*ex+sy*ey+sz*ez for sz in(-1,1) for sy in(-1,1) for sx in(-1,1)]
    poly(m,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
def box(m,x0,y0,z0,x1,y1,z1): obox(m,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),((x1-x0)/2,0,0),(0,(y1-y0)/2,0),(0,0,(z1-z0)/2))
def cyl(m,p,q,r,r2=None,n=12,cap=None):
    p,q=V(p),V(q);r2=r if r2 is None else r2;d=(q-p).normalized();u=d.orthogonal().normalized();w=d.cross(u)
    ring=lambda c,rr:[c+rr*(math.cos(a)*u+math.sin(a)*w) for a in[2*math.pi*i/n for i in range(n)]]
    vs=ring(p,r)+ring(q,r2);poly(m,vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    c=cap or m;poly(c,ring(p-d*.002,r),[tuple(range(n))[::-1]]);poly(c,ring(q+d*.002,r2),[tuple(range(n))])
def ball(m,c,r,sz=1,n=10):
    vs=[];fs=[]
    for j in range(n+1):
        t=math.pi*j/n
        for i in range(n*2):
            a=math.pi*i/n;vs.append((c[0]+r*math.sin(t)*math.cos(a),c[1]+r*math.sin(t)*math.sin(a),c[2]+r*sz*math.cos(t)))
    k=n*2
    for j in range(n):
        for i in range(k): fs.append((j*k+i,(j+1)*k+i,(j+1)*k+(i+1)%k,j*k+(i+1)%k))
    poly(m,vs,fs)
def lathe(m,c,prof,n=16):
    vs=[(c[0]+r*math.cos(2*math.pi*i/n),c[1]+r*math.sin(2*math.pi*i/n),c[2]+z) for r,z in prof for i in range(n)]
    poly(m,vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)])
def jar(x,y,s=1,m='clay'):
    lathe(m,(x,y,.02),[(0,0),(.09*s,0),(.15*s,.1*s),(.15*s,.2*s),(.09*s,.29*s),(.11*s,.33*s),(.08*s,.33*s),(.05*s,.25*s)])
    lathe('cream',(x,y,.02),[(.152*s,.13*s),(.158*s,.15*s),(.152*s,.18*s)])
def basket(x,y,s=1,fill='grass'):
    lathe('straw2',(x,y,.02),[(0,0),(.13*s,0),(.17*s,.2*s),(.15*s,.2*s)]);lathe('rope',(x,y,.02),[(.165*s,.17*s),(.185*s,.2*s),(.165*s,.23*s)])
    for i in range(6): a=i*1.05;ball(fill,(x+.08*s*math.cos(a),y+.08*s*math.sin(a),.24*s),.065*s,n=6)
def tuft(x,y,s=1):
    for i in range(7):
        a=i*.9;cyl('grass' if i%2 else 'grass2',(x,y,.0),(x+.1*s*math.cos(a),y+.1*s*math.sin(a),(.14+.05*(i%3))*s),.025*s,.004,5)
def rock(x,y,s=1): ball('stone' if s>.8 else 'stone2',(x,y,.03*s),.12*s,.75,5)
def floor(n):
    FL[0]=True;_floor(n);FL[0]=False
def _floor(n):
    random.seed(n);e=.03;N=24   # 땅과 같은 높이, 가장자리만 살짝 울퉁불퉁
    pts=[]
    for (ax,ay),(bx,by) in(((0,0),(n,0)),((n,0),(n,n)),((n,n),(0,n)),((0,n),(0,0))):
        for i in range(N):
            t=i/N;j=.01 if i==0 else max(0,.022+.014*math.sin(i*1.3)+random.uniform(-.01,.012));x=ax+(bx-ax)*t;y=ay+(by-ay)*t
            pts.append((x+(j if ax==bx==0 else -j if ax==bx else 0),y+(j if ay==by==0 else -j if ay==by else 0),0))
    poly('sand',pts,[tuple(range(len(pts)))])
    for i in range(26):
        x,y=random.uniform(.15,n-.15),random.uniform(.15,n-.15);r=random.uniform(.03,.1)
        poly('sand2',[(x+r*math.cos(a)*1.3,y+r*math.sin(a),.004+i*.0004) for a in[k*.785 for k in range(8)]],[tuple(range(8))])
    for i in range(10):
        s=random.choice([0,1]);t=random.uniform(.1,n-.1);x,y=(t,.12) if s else(.12,t);r=random.uniform(.07,.14)
        poly('grass',[(x+r*math.cos(a)*random.uniform(.7,1.1),max(.03,y+r*math.sin(a)*random.uniform(.7,1.1)),.016+i*.0006) for a in[k*.6 for k in range(10)]],[tuple(range(10))])
def slope(a0,a1,b0,b1,tiers=8,w=.03,band=None,zig=True,seed=1):
    # a0→a1 처마선, b0→b1 용마루선. 짚 가닥을 층층이
    random.seed(seed);a0,a1,b0,b1=map(V,(a0,a1,b0,b1));L=(a1-a0).length;n=int(L/w);al=(a1-a0).normalized();up=((b0+b1)/2-(a0+a1)/2)
    nrm=al.cross(up).normalized();nrm=nrm if nrm.z>0 else -nrm;S=up.length;ud=up.normalized()
    pt=lambda u,t:(a0.lerp(a1,u)).lerp(b0.lerp(b1,u),t)+nrm*(.17*math.sin(math.pi*min(1,max(0,t*.92+.04)))+.02*math.sin(9*u+5*t))-V((0,0,.05*max(0,.12-t)/.12))
    gr=[pt(i/12,j/6)-nrm*.03 for j in range(7) for i in range(13)];poly(ROOF[-1],gr,[(j*13+i,j*13+i+1,j*13+i+14,j*13+i+13) for j in range(6) for i in range(12)])
    for k in range(tiers):
        t0=k/tiers;t1=min(1,(k+1.35)/tiers);isb=band is not None and k==band
        for i in range(n):
            u=(i+.5)/n;j=(random.uniform(-.3,.1)+.16*math.sin(i*.42+k*2.1)+.1*math.sin(i*.17+k))/tiers*(1 if not isb else .2);p,q=pt(u,max(-.05,t0+j)),pt(u,t1)
            d=(q-p);c=(p+q)/2+nrm*(.055)
            tilt=nrm*.05
            m=BAND[0] if isb else random.choice(ROOF)
            obox(m,c,al*(L/n*.52),(d/2-tilt),nrm*.018)
        if isb and zig:
            h=1/tiers;m=int(L/.26)
            for i in range(m):
                off=nrm*.125
                f=lambda uu,tt:pt(uu,tt)+nrm*(.13-.07*(tt-t0)/h)
                u0,u1,um=i/m,(i+1)/m,(i+.5)/m;tk=.24*h;lo,hi=t0+.12*h,t0+.68*h
                poly('cream',[f(u0,lo),f(u0,lo+tk),f(um,hi+tk),f(um,hi)],[(0,1,2,3)]);poly('cream',[f(um,hi),f(um,hi+tk),f(u1,lo+tk),f(u1,lo)],[(0,1,2,3)])
def gable(x0,x1,y0,y1,z,h,over=.16,tiers=6,band=1):
    # 용마루가 y 방향. 앞 지붕면은 왼쪽 앞을, 박공은 오른쪽 앞을 봄
    xm=(x0+x1)/2;dz=h*over/((x1-x0)/2);Y0,Y1=y0-over,y1+over
    slope((x0-over,Y1,z-dz),(x0-over,Y0,z-dz),(xm,Y1,z+h),(xm,Y0,z+h),tiers,band=band,seed=3)
    slope((x1+over,Y0,z-dz),(x1+over,Y1,z-dz),(xm,Y0,z+h),(xm,Y1,z+h),tiers,band=band,seed=4)
    for i in range(12): y=Y0-.08+(Y1-Y0+.16)*i/12;cyl('log',(xm,y,z+h+.09),(xm,y+(Y1-Y0+.16)/12+.01,z+h+.09),.08-.012*(i%2)*0,cap='end' if i in(0,11) else None)
    for t in(.12,.5,.88):
        yy=Y0+(Y1-Y0)*t;cyl('rope',(xm,yy-.07,z+h+.09),(xm,yy+.07,z+h+.09),.1)
    cross(xm,Y0+.02,z+h+.1);cross(xm,Y1-.02,z+h+.1)
    for s in(-1,1): cyl('log2',(xm,Y0+.03,z+h+.05),(xm+s*((x1-x0)/2+over),Y0+.03,z-dz+.03),.05,cap='end')
def logwall(p,q,z0,z1,r=.085):
    p,q=V(p),V(q);d=(q-p).normalized();n=round((z1-z0)/(2*r));r=(z1-z0)/(2*n)
    for i in range(n):
        z=z0+r+2*r*i;cyl('log' if i%2 else 'log2',(p-d*.09)+V((0,0,z)),(q+d*.09)+V((0,0,z)),r*1.03,cap='end')
def post(x,y,z0,z1,r=.09,band=True):
    cyl('log',(x,y,z0),(x,y,z1),r,cap='end')
    if band:
        for f in(.18,.86): cyl('rope',(x,y,z0+(z1-z0)*f-.03),(x,y,z0+(z1-z0)*f+.03),r+.018)
        zz=z0+(z1-z0)*.66
        cyl('red',(x,y,zz-.1),(x,y,zz+.1),r+.02);cyl('cream',(x,y,zz-.035),(x,y,zz+.035),r+.03)
def fence(pts,h=.3):
    for p,q in zip(pts,pts[1:]):
        p,q=V((*p,0)),V((*q,0));n=max(1,round((q-p).length/.42))
        for i in range(n+1): c=p.lerp(q,i/n);cyl('log',c,c+V((0,0,h)),.05,cap='end')
        for z in(.4,.78): cyl('plank',p+V((0,0,h*z)),q+V((0,0,h*z)),.032)
def feathers(c,n=7,s=.4,axis=(0,1,0)):
    c=V(c);ax=V(axis)
    for i in range(n):
        a=math.radians(-65+130*i/(n-1));d=ax*math.sin(a)+V((0,0,1))*math.cos(a);w=d.cross(V((-1,-1,0)).normalized())
        obox('cream',c+d*s*.5,w*.05,d*s*.5,V((-1,-1,0)).normalized()*.012);obox('red',c+d*s*.92,w*.052,d*s*.16,V((-1,-1,0)).normalized()*.02)
def ell(m,c,ex,ey,ez,n=6):
    c,ex,ey,ez=map(V,(c,ex,ey,ez));vs=[];fs=[];k=2*n
    for j in range(n+1):
        t=math.pi*j/n
        for i in range(k): a=math.pi*i/n;vs.append(c+ex*math.sin(t)*math.cos(a)+ey*math.sin(t)*math.sin(a)+ez*math.cos(t))
    for j in range(n):
        for i in range(k): fs.append((j*k+i,(j+1)*k+i,(j+1)*k+(i+1)%k,j*k+(i+1)%k))
    poly(m,vs,fs)
class Face:   # 정면 n 을 보는 판 위에 그리기. a=오른쪽, b=위, k=튀어나온 정도
    def __init__(s,c,n,sc=1): s.c=V(c);s.n=V(n).normalized();s.w=V((0,0,1)).cross(s.n).normalized();s.u=s.n.cross(s.w);s.s=sc
    def p(s,a,b,k=0): return s.c+(s.w*a+s.u*b+s.n*k)*s.s
    def plate(s,m,pts,k0,k1):
        n=len(pts);poly(m,[s.p(*q,k0) for q in pts]+[s.p(*q,k1) for q in pts],[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    def disc(s,m,a,b,ra,rb,k0,k1,rot=0): s.plate(m,[(a+ra*math.cos(t)*math.cos(rot)-rb*math.sin(t)*math.sin(rot),b+ra*math.cos(t)*math.sin(rot)+rb*math.sin(t)*math.cos(rot)) for t in[2*math.pi*i/16 for i in range(16)]],k0,k1)
    def feather(s,a,b,ang,L,m,tip,k=0):
        x,y=math.sin(ang),math.cos(ang)
        f=lambda t,w:(a+x*L*t+y*w*L,b+y*L*t-x*w*L)
        s.plate(m,[f(0,-.03),f(.3,-.1),f(.72,-.11),f(.72,.11),f(.3,.1),f(0,.03)],k,k+.03);s.plate(tip,[f(.7,-.11),f(.88,-.08),f(1,0),f(.88,.08),f(.7,.11)],k,k+.035)
def mask(c,n,sc=1):
    f=Face(c,n,sc);S=[(0,-.62),(.2,-.52),(.36,-.25),(.42,.1),(.38,.38),(.2,.5),(-.2,.5),(-.38,.38),(-.42,.1),(-.36,-.25),(-.2,-.52)]
    for i in range(9): a=-1.2+2.4*i/8;f.feather(.3*math.sin(a),.32+.12*math.cos(a),a,.62,('white','red','teal')[i%3],('red','yellow','cream')[i%3],-.06)
    f.plate('log2',S,-.05,.06);f.plate('clay2',[(a*.86,b*.88) for a,b in S],.06,.1)
    f.plate('red',[(-.33,.3),(-.2,.42),(.2,.42),(.33,.3),(.3,.23),(-.3,.23)],.1,.13)
    for i in range(5): x=-.24+.12*i;f.plate('cream',[(x-.045,.26),(x+.045,.26),(x,.36)],.13,.15)
    for q in(-1,1):
        f.disc('black',q*.17,.09,.14,.085,.1,.13,q*.25);f.disc('cream',q*.17,.09,.105,.055,.13,.15,q*.25);f.disc('black',q*.16,.09,.038,.045,.15,.17)
        for j in(0,1): f.plate('cream',[(q*.2,-.12-.09*j),(q*.33,-.06-.09*j),(q*.32,-.11-.09*j),(q*.2,-.17-.09*j)],.1,.125)
    f.plate('log',[(-.045,.2),(.045,.2),(.085,-.14),(-.085,-.14)],.1,.2)
    f.disc('black',0,-.33,.17,.095,.1,.125)
    for i in range(4): x=-.1+.066*i;f.plate('white',[(x-.025,-.27),(x+.025,-.27),(x+.02,-.32),(x-.02,-.32)],.125,.14);f.plate('white',[(x-.02,-.36),(x+.02,-.36),(x+.02,-.4),(x-.02,-.4)],.125,.14)
def totem(x,y,h=1.25,r=.15,n=(-1,-1,0)):
    N=V(n).normalized();W=V((0,0,1)).cross(N);seg=h/3;cs=(('log','teal'),('log','yellow'),('log','red'))
    cyl('stone',(x,y,0),(x,y,.07),r+.06,r+.03,9)
    for i,(b,pc) in enumerate(cs):
        z=.05+i*seg;C=V((x,y,z));cyl(b,C,C+V((0,0,seg)),r,cap='end');cyl(pc,C+V((0,0,seg*.84)),C+V((0,0,seg*.99)),r+.02);cyl('log2',C,C+V((0,0,seg*.05)),r+.012)
        f=Face(C+N*(r*.8)+V((0,0,seg*.5)),N,seg*2.2)
        for q in(-1,1): f.disc('white',q*.15,.08,.085,.07,0,.1);f.disc('black',q*.14,.08,.04,.045,.1,.12);f.plate(pc,[(q*.04,.13),(q*.26,.2),(q*.26,.15),(q*.04,.09)],.05,.13)
        if i==1: ell('yellow',f.p(0,-.02,.1),W*.03,N*.1,V((0,0,.035)))
        else: f.disc('black',0,-.12,.13,.05,.0,.1);f.plate('white',[(-.09,-.09),(.09,-.09),(.07,-.12),(-.07,-.12)],.1,.12);f.plate(pc,[(-.03,.06),(.03,.06),(.05,-.04),(-.05,-.04)],.06,.14)
    f=Face((x,y,.05+seg*2.45),N,1)
    for q in(-1,1):
        for j in range(3): f.feather(q*r*.7,.02-.05*j,q*(1.15+.3*j),.3-.04*j,('red','cream','teal')[j],('yellow','red','cream')[j],-.02)
    for a in(-.5,0,.5): Face((x,y,.05+h),N,1).feather(.05*a,-.02,a,.27,'white','red',0)
def axe(x,y,z,s=1):   # 왼쪽 앞을 보는 큰 돌도끼: 반달 돌날 + 자루
    f=Face((x,y,z),(-1,0,.1),s);cyl('log',f.p(.3,-.05),f.p(-.12,1.12),.05*s,.065*s,cap='end')
    dx,dy=-.337,.941;q=lambda a,b:(-.03+a*dy+b*dx,.87+a*(-dx)*1+b*dy)      # a=자루에 직각, b=자루 방향
    H=[(.16,.1),(.16,-.1),(-.12,-.13),(-.3,-.27),(-.43,-.33),(-.52,-.16),(-.55,.02),(-.5,.2),(-.4,.35),(-.28,.25),(-.12,.13)]
    f.plate('stone2',[q(*p) for p in H],-.09,.09);f.plate('stone',[q(*p) for p in[(.13,.07),(.13,-.07),(-.13,-.09),(-.3,-.2),(-.38,-.02),(-.31,.2),(-.13,.09)]],.09,.13)
    f.plate('white',[q(*p) for p in[(-.43,-.33),(-.52,-.16),(-.55,.02),(-.5,.2),(-.4,.35),(-.44,.18),(-.47,.02),(-.45,-.14)]],.09,.12)
    for t in(-.055,.055): f.plate('rope',[q(-.09,t-.03),q(.09,t-.03),q(.09,t+.03),q(-.09,t+.03)],-.12,.16)
def bush(x,y,s=1,fl='pink'):
    random.seed(int(x*97+y*31))
    for i in range(9): a=i*2.4;r=.035*math.sqrt(i)*3*s;ball('leaf' if i%3 else 'leaf2',(x+r*math.cos(a)*.6,y+r*math.sin(a)*.6,(.1+.05*(i%3))*s),.1*s,.9,4)
    for i in range(7): a=i*.9+.3;ball(fl if i%2 else 'white',(x-.05*s+.12*s*math.cos(a),y-.05*s+.12*s*math.sin(a),(.2+.03*(i%3))*s),.032*s,1,4)
def stones(p,q,s=.13):
    p,q=V(p),V(q);n=max(1,int((q-p).length/(s*1.7)));random.seed(n)
    for i in range(n+1): c=p.lerp(q,i/n);ball('stone' if i%2 else 'stone2',(c.x,c.y,c.z+.05),s*random.uniform(.8,1.1),.8,4)
def hide(c,n,s=1):
    f=Face(c,n,s);H=[(-.1,.3),(-.26,.34),(-.24,.2),(-.18,.08),(-.2,-.1),(-.3,-.26),(-.18,-.24),(-.06,-.2),(0,-.33),(.06,-.2),(.18,-.24),(.3,-.26),(.2,-.1),(.18,.08),(.24,.2),(.26,.34),(.1,.3),(0,.24)]
    f.plate('hide2',H,0,.02);f.plate('hide',[(a*.8,b*.8) for a,b in H],.02,.035);cyl('plank',f.p(-.3,.33,.02),f.p(.3,.33,.02),.022*s)
def shield(c,n,s=1):
    f=Face(c,n,s);f.disc('log2',0,0,.24,.3,0,.03);f.disc('red',0,0,.2,.26,.03,.045);f.disc('cream',0,0,.13,.17,.045,.055);f.disc('teal',0,0,.07,.1,.055,.07)
def cross(xm,y,z,L=.2):   # 용마루 끝 엇갈린 막대
    for q in(-1,1): cyl('log',(xm-q*.1,y,z-.12),(xm+q*L*.62,y,z+L),.04,cap='end')
    cyl('rope',(xm,y-.06,z),(xm,y+.06,z),.075)
def cone(c,r,z,h,tiers=6,band=None,r1=.06,seed=2):   # 둥근 짚 지붕
    random.seed(seed);cx,cy=c
    def pt(a,t): t2=min(1,max(-.06,t));rr=r+(r1-r)*t2+.13*r*math.sin(math.pi*max(0,t2));zz=z+h*t2-.05*max(0,.12-t2)/.12;return V((cx+rr*math.cos(a),cy+rr*math.sin(a),zz))
    lathe(ROOF[-1],(cx,cy,0),[((pt(0,i/8)-V((cx,cy,0))).x-.03,pt(0,i/8).z) for i in range(9)],28)
    for k in range(tiers):
        t0=k/tiers;t1=min(1,(k+1.4)/tiers);isb=k==band;n=int(2*math.pi*(r+(r1-r)*t0)/.034)+6
        for i in range(n):
            a=2*math.pi*(i+random.random()*.4)/n;j=(random.uniform(-.28,.1)+.14*math.sin(a*7+k*2))/tiers*(.15 if isb else 1)
            p,q=pt(a,t0+j),pt(a,t1);d=q-p;al=V((-math.sin(a),math.cos(a),0));nr=al.cross(d).normalized()
            obox(BAND[0] if isb else random.choice(ROOF),(p+q)/2+nr*.05,al*(math.pi*(r+(r1-r)*t0)/n*1.15),d/2-nr*.045,nr*.017)
        if isb:
            m=max(8,int(2*math.pi*r*(1-t0*.8)/.2));H=1/tiers
            for i in range(m):
                A=lambda f:2*math.pi*(i+f)/m
                def g(f,t): p=pt(A(f),t);o=V((p.x-cx,p.y-cy,0)).normalized();return p+(o*.8+V((0,0,.5)))*(.14-.06*(t-t0)/H)
                lo,hi,tk=t0+.12*H,t0+.66*H,.26*H
                poly('cream',[g(0,lo),g(0,lo+tk),g(.5,hi+tk),g(.5,hi)],[(0,1,2,3)]);poly('cream',[g(.5,hi),g(.5,hi+tk),g(1,lo+tk),g(1,lo)],[(0,1,2,3)])
def tuftop(c,z,s=1):   # 지붕 꼭대기 짚 꼭지
    random.seed(8);cyl('straw2',(c[0],c[1],z-.1*s),(c[0],c[1],z+.12*s),.1*s,.07*s);cyl('rope',(c[0],c[1],z+.04*s),(c[0],c[1],z+.12*s),.095*s)
    for i in range(26): a=i*2.4;r=random.uniform(.06,.2)*s;cyl(('straw','straw3','straw2')[i%3],(c[0],c[1],z+.08*s),(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z+random.uniform(.24,.4)*s),.02*s,.012*s,5)
def roundwall(c,r,z0,z1,door=math.pi,dw=.42):
    n=int(2*math.pi*r/.15)
    for i in range(n):
        a=2*math.pi*i/n;da=abs((a-door+math.pi)%(2*math.pi)-math.pi)
        if da<dw: continue
        x,y=c[0]+r*math.cos(a),c[1]+r*math.sin(a);cyl(('log','log2','log')[i%3],(x,y,z0),(x,y,z1+.03*(i%3)),.082,cap='end')
    cyl('dark',(c[0],c[1],z0),(c[0],c[1],z1),r*.8,n=24)
def wallstone(p,q,z0,z1,s=.24,t=.13,seed=5):   # 울퉁불퉁 돌벽
    random.seed(seed);p,q=V(p),V(q);d=(q-p);L=d.length;d=d/L;w=V((-d.y,d.x,0));rows=max(1,round((z1-z0)/(s*.72)));h=(z1-z0)/rows
    for r in range(rows):
        x=-s*.4*(r%2)
        while x<L-.02:
            l=s*random.uniform(.75,1.35);a,b=max(0,x),min(L,x+l);x+=l
            if b-a<.05: continue
            c=p+d*(a+b)/2+V((0,0,z0+h*(r+.5)));obox(random.choice(['stone','stone','stone2']),c+w*random.uniform(-.015,.015),d*((b-a)/2-.008)+w*random.uniform(-.012,.012),w*t*random.uniform(.9,1.1),V((d.x*.01,d.y*.01,h/2-.008)))
def crag(c,r,h,m,sd,n=8):   # 큰 바위 한 덩이: 층마다 울퉁불퉁
    random.seed(sd);U=random.uniform;c=V(c);L=[(1,0),(1.04,.28),(.92,.55),(.68,.8),(.32,1)];vs=[];ph=U(0,6)
    sk=[U(.8,1.15) for _ in range(n)]
    for t,z in L:
        for i in range(n): a=ph+2*math.pi*(i+.0)/n;q=r*t*sk[i]*U(.92,1.08);vs.append(c+V((q*math.cos(a),q*math.sin(a),h*z*U(.94,1.05))))
    poly(m,vs,[tuple(range(4*n,5*n))]+[(l*n+i,l*n+(i+1)%n,(l+1)*n+(i+1)%n,(l+1)*n+i) for l in range(4) for i in range(n)])
def srock(x,y,z,r,h=.8,m='rk',sd=0,P=3.4):   # 매끈하고 뭉툭한 바위: 모서리가 둥근 상자꼴 + 큰 굴곡 (금 없음)
    random.seed(sd);U=random.uniform;n=18;k=2*n;a0=U(0,3);ax,ay=U(.92,1.12),U(.85,1.02);tx,ty=U(-.16,.16),U(-.16,.16);ph=[U(0,6) for _ in range(4)];vs=[];fs=[]
    R=Matrix.Rotation(U(-.28,.28),3,'X')@Matrix.Rotation(U(-.28,.28),3,'Y')
    for j in range(n+1):
        t=math.pi*j/n
        for i in range(k):
            a=2*math.pi*i/k;d=V((math.sin(t)*math.cos(a),math.sin(t)*math.sin(a),math.cos(t)));g=(abs(d.x)**P+abs(d.y)**P+abs(d.z)**P)**(-1/P)
            w=1+.05*math.sin(2.6*d.x+ph[0])+.05*math.sin(2.9*d.y+ph[1])+.04*math.sin(3.2*d.z+4*d.x*d.y+ph[2]);q=R@(d*g*w*.9);f=1-.13*q.z
            X,Y,Z=q.x*ax*f,q.y*ay*f,q.z*h+tx*q.x+ty*q.y;vs.append((x+r*(X*math.cos(a0)-Y*math.sin(a0)),y+r*(X*math.sin(a0)+Y*math.cos(a0)),z+r*Z))
    for j in range(n):
        for i in range(k): fs.append((j*k+i,(j+1)*k+i,(j+1)*k+(i+1)%k,j*k+(i+1)%k))
    poly(m,vs,fs)
def tent(c,r,z0,z1,cols,k=10,r1=.05,bulge=.12):   # 천막: 색 조각이 번갈아
    for i in range(k):
        a0,a1=2*math.pi*i/k,2*math.pi*(i+1)/k;P=[]
        for j in range(7):
            t=j/6;rr=r+(r1-r)*t-bulge*r*math.sin(math.pi*t);z=z0+(z1-z0)*t
            for q in range(4): a=a0+(a1-a0)*q/3;w=1+.05*math.sin(math.pi*q/3)*(1-t);P.append((c[0]+rr*w*math.cos(a),c[1]+rr*w*math.sin(a),z-(.06*math.sin(math.pi*q/3) if j==0 else 0)))
        poly(cols[i%len(cols)],P,[(j*4+q,j*4+q+1,j*4+q+5,j*4+q+4) for j in range(6) for q in range(3)])
def awning(x0,x1,y0,y1,z0,z1,cols,k=8):   # 왼쪽 앞으로 내려오는 줄무늬 차양
    for i in range(k):
        a=y0+(y1-y0)*i/k;b=y0+(y1-y0)*(i+1)/k;n=6
        P=[(x0+(x1-x0)*j/n,y,z0+(z1-z0)*(j/n)**.75) for j in range(n+1) for y in(a,b)]
        poly(cols[i%len(cols)],P,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n)]);poly(cols[i%len(cols)],[(x0,a,z0),(x0,b,z0),(x0-.02,b,z0-.1),(x0-.02,(a+b)/2,z0-.16),(x0-.02,a,z0-.1)],[(0,1,2,3,4)])
def pot(x,y,s=1,z=0,stew='orange2'):
    lathe('black',(x,y,z),[(.05*s,0),(.2*s,.05*s),(.26*s,.2*s),(.22*s,.34*s),(.26*s,.38*s),(.22*s,.38*s),(.2*s,.32*s)]);cyl(stew,(x,y,z+.3*s),(x,y,z+.33*s),.21*s,n=14)
def skull(c,n,s=1):
    f=Face(c,n,s);f.disc('bone',0,.05,.17,.15,-.04,.1);f.plate('bone',[(-.09,-.17),(.09,-.17),(.1,-.03),(-.1,-.03)],-.02,.09)
    for q in(-1,1): f.disc('black',q*.07,.04,.045,.05,.1,.12)
    f.plate('black',[(-.02,-.06),(.02,-.06),(0,-.01)],.1,.115)
def pig(x,y,s=1,a=0):
    d=V((math.cos(a),math.sin(a),0));w=V((-d.y,d.x,0));c=V((x,y,.17*s));ell('pig',c,d*.24*s,w*.16*s,V((0,0,.15*s)),7);h=c+d*.24*s+V((0,0,.05*s));ell('pig',h,d*.13*s,w*.13*s,V((0,0,.12*s)),6);cyl('pig2',h+d*.1*s,h+d*.17*s,.055*s)
    for q in(-1,1):
        ball('black',tuple(h+d*.09*s+w*q*.07*s+V((0,0,.05*s))),.02*s,n=4);cyl('pig2',h+w*q*.08*s+V((0,0,.08*s)),h+w*q*.12*s+V((0,0,.17*s)),.045*s,.01,6)
        for r in(-1,1): cyl('pig2',c+d*r*.13*s+w*q*.09*s,c+d*r*.13*s+w*q*.09*s-V((0,0,.17*s)),.04*s)
def flowerbig(c,s=1,m='red'):
    f=Face(c,(-1,-1,.6),s)
    for i in range(5): a=i*1.257;f.disc(m,.1*math.sin(a),.1*math.cos(a),.085,.085,0,.03)
    f.disc('yellow',0,0,.05,.05,.03,.06)
def leafy(c,r,sz=.8,n=420,cols=('leaf','leaf2','mel2','leaf'),sd=1,fl=None,nf=16):   # 잎사귀를 겹겹이 붙인 나무 갓 (공처럼 보이지 않게)
    random.seed(sd);c=V(c);ell('leaf2',c,(r*.86,0,0),(0,r*.86,0),(0,0,r*sz*.86),7)
    for i in range(n):
        z=1-2*(i+.5)/n;a=i*2.39996;q=math.sqrt(1-z*z);d=V((q*math.cos(a),q*math.sin(a),z));P=c+V((d.x*r,d.y*r,d.z*r*sz))*random.uniform(.88,1.06)
        t=(V((d.x,d.y,-.55))).normalized();w=t.cross(d).normalized() if t.cross(d).length>.01 else V((1,0,0));L=r*random.uniform(.13,.2);m='mel2' if d.z>.45 and random.random()<.65 else random.choice(cols)
        poly(m,[P-t*L,P+w*L*.5+d*.02,P+t*L-d*.01,P-w*L*.5+d*.02],[(0,1,2,3)])
    if fl:
        for i in range(nf): a=i*2.4;z=random.uniform(-.2,.9);q=math.sqrt(1-z*z);ball(fl,tuple(c+V((q*math.cos(a)*r,q*math.sin(a)*r,z*r*sz))*1.02),.045,1,4)
def boulder(x,y,s=1,z=0,sd=0):   # 각지고 울퉁불퉁한 바위 두세 덩이
    random.seed(sd+int(x*50));U=random.uniform
    for m,dx,dy,dz,k in(('stone',0,0,.13,1),('stone2',.15,-.11,.08,.62),('stone3',-.12,.06,.1,.55)):
        r=.23*s*k;n=5;c=V((x+dx*s,y+dy*s,z+dz*s));vs=[];ph=U(0,6)
        for t,zz in((.75,-.55),(1,0),(.72,.6)):
            for i in range(n+1): a=ph+2*math.pi*i/(n+1)+U(-.2,.2);q=r*t*U(.82,1.15);vs.append(c+V((q*math.cos(a),q*math.sin(a),r*zz*U(.85,1.15))))
        k2=n+1;poly(m,vs,[tuple(range(2*k2,3*k2))]+[(l*k2+i,l*k2+(i+1)%k2,(l+1)*k2+(i+1)%k2,(l+1)*k2+i) for l in(0,1) for i in range(k2)])
MASK=__import__('os').environ.get('FLOORMASK')
def render(name,n,size=1024,tall=1.0):
    if MASK: size=n*128
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    for m,a in A.items():
        me=bpy.data.meshes.new(m);me.from_pydata(a.v,[],a.f);me.update();m[:2]=='rk' and me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new(m,me);sc.collection.objects.link(o)
        mt=bpy.data.materials.new(m);mt.use_nodes=True;b=next(x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        c=[v**2.2 for v in PAL[m.rstrip('@')]];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.9;me.materials.append(mt)
        if MASK: b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Emission Color'].default_value=(1,1,1,1);b.inputs['Emission Strength'].default_value=1. if m[-1]=='@' or (m in('mud','mud2') and name[:5]=='patch') else 0.;b.inputs['Specular IOR Level'].default_value=0
    W=n*math.sqrt(2);cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.sensor_fit='HORIZONTAL';cam.ortho_scale=W*512/504;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
    el=math.radians(30);d=V((math.cos(el)/math.sqrt(2),)*2+(-math.sin(el),));up=V((math.sin(el)/math.sqrt(2),)*2+(math.cos(el),))
    # 앞 꼭짓점(0,0)이 화면 아래에서 6/512 위에 오게
    co.location=V((0,0,0))-d*30+up*(cam.ortho_scale*(.5*tall-6/512));co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    L=bpy.data.lights.new('s','SUN');L.energy=3.6;L.angle=.15;L.color=(1,.95,.84);lo=bpy.data.objects.new('s',L);lo.rotation_euler=V((.75,-.25,-1)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(lo)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.72,.82,1,1);bg.inputs[1].default_value=.75
    MASK and (setattr(L,'energy',0),bg.inputs[1].__setattr__('default_value',0));sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    if MASK: sc.cycles.use_denoising=False;sc.cycles.samples=8;sc.cycles.max_bounces=0
    sc.render.resolution_x=size;sc.render.resolution_y=round(size*tall);sc.render.filepath=f'{__import__('os').getcwd()}/{name}.png';bpy.ops.render.render(write_still=True)
