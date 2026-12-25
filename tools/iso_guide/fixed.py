# 땅에 고정된 구조물(비행기·폐가·머로드 오두막·상자·팻말·다리) 밑그림. 건물과 같은 카메라와 칸 틀
# 쓰기: python3 fixed.py <이름>  → 현재 폴더에 <이름>.png (768 폭)
import sys,math,random;from kit import *
PAL.update(olive=(.45,.5,.26),olive2=(.36,.41,.2),olive3=(.56,.6,.34),rust=(.66,.36,.18),glass=(.35,.62,.68),metal=(.62,.6,.56),dirt=(.6,.42,.25),mmoss=(.42,.5,.2),mmoss2=(.33,.4,.16),iron=(.34,.33,.36),gold=(1,.76,.16))
def airplane():
    SAG['z']=9
    Z=lambda x:.44+.13*max(0,x-.5)   # 앞이 땅에 박혀 꼬리가 들림
    poly('dirt',[(1.6+1.45*math.cos(a)*(1+.08*math.sin(5*a)),1.5+.62*math.sin(a)*(1+.1*math.sin(7*a)),.012) for a in[i*.2618 for i in range(24)]],[tuple(range(24))])
    P=[(.36,.2),(.44,.3),(.7,.34),(1.15,.35),(1.6,.31),(2.1,.22),(2.55,.13),(2.88,.07)];n=16
    vs=[(x,1.5+r*math.cos(2*math.pi*i/n),Z(x)+r*math.sin(2*math.pi*i/n)) for x,r in P for i in range(n)]
    for j in range(len(P)-1): poly(('rust','metal','olive','olive','olive','olive2','olive')[j],[vs[j*n+i] for i in range(n)]+[vs[(j+1)*n+i] for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    for x,r in((.72,.35),(1.62,.32),(2.12,.23)): cyl('olive3',(x-.02,1.5,Z(x)),(x+.02,1.5,Z(x)),r,n=16)
    cyl('dark',(.34,1.5,.44),(.4,1.5,.44),.22,n=14);cyl('red',(.18,1.5,.43),(.36,1.5,.44),.03,.1,10)                         # 프로펠러
    for a,L in((.5,.5),(2.6,.5),(4.7,.4)):
        d=V((0,math.cos(a),math.sin(a)));obox('log' if a<4 else 'log2',V((.27,1.5,.44))+d*L*.55,d*L*.5,V((0,-math.sin(a),math.cos(a)))*.055,(.022,0,0))
        obox('cream',V((.265,1.5,.44))+d*L*.98,d*L*.07,V((0,-math.sin(a),math.cos(a)))*.056,(.024,0,0))
    def wing(y0,y1,x0,x1,tp,z,dz,m='olive',th=.045):   # y0 몸통쪽 → y1 끝, 끝은 tp 만큼 좁아짐
        q=[(x0,y0,z),(x1,y0,z),(x1-tp,y1,z+dz),(x0+tp,y1,z+dz)];poly(m,[(a,b,c-th) for a,b,c in q]+[(a,b,c+th) for a,b,c in q],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
    def star(c,r):
        poly('cream',[(c[0]+(r if i%2==0 else r*.42)*math.cos(i*.6283),c[1]+(r if i%2==0 else r*.42)*math.sin(i*.6283),c[2]) for i in range(10)],[tuple(range(10))])
    wing(1.25,.08,.72,1.42,.13,.46,.06);star((1.07,.5,.565),.2);wing(.22,.1,.76,1.38,.02,.5,.01,'rust',.05)                    # 오른쪽 날개(온전)
    wing(1.75,2.32,.72,1.42,.05,.46,-.04)                                                                                 # 왼쪽 날개(부러짐)
    for i in range(4): x=.78+.17*i;obox('olive3',(x,2.36+.04*(i%2),.42),(.05,0,0),(0,.07,0),(0,0,.03))
    q=[(.3,2.5,.05),(.86,2.42,.24),(.95,2.86,.2),(.42,2.92,.05)];poly('olive2',q+[(a,b,c+.07) for a,b,c in q],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
    wing(1.42,.98,2.5,2.84,.07,.72,.03);wing(1.58,2.02,2.5,2.84,.07,.72,.03)                                                # 꼬리
    q=[(2.45,.8),(2.88,.76),(2.93,1.32),(2.7,1.32)];poly('olive',[(a,1.47,b) for a,b in q]+[(a,1.53,b) for a,b in q],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
    poly('red',[(2.68,1.46,1.18),(2.92,1.46,1.18),(2.93,1.46,1.33),(2.7,1.46,1.33)],[(0,1,2,3)])
    ell('glass',(1.42,1.5,.82),(.4,0,.03),(0,.2,0),(0,0,.24),9)                                                             # 조종석
    for x in(1.14,1.42,1.68):
        for i in range(10): a,b=math.pi*i/10,math.pi*(i+1)/10;h=math.sqrt(max(0,1-((x-1.42)/.4)**2));cyl('olive3',(x,1.5+.21*h*math.cos(a),.82+.25*h*math.sin(a)),(x,1.5+.21*h*math.cos(b),.82+.25*h*math.sin(b)),.02,n=5)
    for x,y,z in((.95,1.16,.55),(2.0,1.33,.72),(1.2,.95,.5),(2.3,1.42,.7)): ell('rust',(x,y,z),(.1,0,0),(0,.05,.02),(0,0,.06),5)
    for x,y,z0 in((1.9,1.3,.85),(1.85,1.32,.8),(.9,1.18,.72),(2.7,1.1,.74),(1.3,2.0,.5)):                                      # 덩굴
        for i in range(5): t=i/5;ball('leaf' if i%2 else 'leaf2',(x+.05*math.sin(i*2),y-.05*i*.5,z0-.12*i),.07,.8,4)
    for x,y,s in((.2,1.05,1),(.55,1.95,.9),(1.75,.75,1.1),(2.2,.6,.9),(1.75,2.3,1.2),(2.35,2.4,1),(2.8,1.0,.8),(.5,.25,.8),(2.6,.2,.8)): tuft(x,y,s*1.5)
    bush(2.5,2.75,.9,'yellow');bush(2.15,.3,.8);boulder(.25,.6,.6);boulder(1.35,2.75,.55);boulder(2.75,.55,.5)
    box('plank',.15,2.08,0,.45,2.38,.26);box('log2',.14,2.07,.1,.46,2.39,.15);jar(.55,.55,.7)
def ruin():   # 잠보아의 집이 무너진 모습: 같은 자리·같은 초록 지붕
    ROOF[:]=['palm','palm','palm3','palm2'];SAG['z']=9;x0,x1,y0,y1=1.2,2.75,.3,2.6
    for x in(x0,x1): stones((x,y0-.05,0),(x,y1,0),.12)
    stones((x0,y0,0),(x1,y0,0),.12);stones((x0,y1,0),(x1,y1,0),.12)
    logwall((x1,y0,0),(x1,y1,0),.08,.8);logwall((x0+.2,y1,0),(x1,y1,0),.08,.55);logwall((x0+.75,y0,0),(x1,y0,0),.08,.72);logwall((x0,y0,0),(x0+.6,y0,0),.08,.25);logwall((x0,1.95,0),(x0,y1,0),.08,.4)
    for x,y,h in((x0,y0,.62),(x0,1.05,.4),(x0,1.8,.9),(x0,y1,.55),(x1,y0,1.25),(x1,y1,1.15)): post(x,y,0,h,.1,h>.6);cyl('end',(x,y,h-.02),(x+.04,y-.03,h+.12),.07,.01,5)
    slope((1.0,2.75,.1),(1.05,1.15,.06),(2.5,2.6,1.2),(2.35,1.35,1.02),6,band=None,seed=3)                                  # 내려앉은 앞 지붕
    slope((2.95,.25,.45),(2.95,1.5,.55),(2.3,.5,1.02),(2.35,1.5,1.12),4,band=None,seed=4)
    cyl('log',(2.62,2.85,1.38),(1.75,.05,.62),.09,cap='end')                                                              # 부러진 용마루
    for t in(.2,.6): a=V((2.62,2.85,1.38)).lerp(V((1.75,.05,.62)),t);b=V((2.62,2.85,1.38)).lerp(V((1.75,.05,.62)),t+.05);cyl('rope',a,b,.115)
    for p,q in(((1.45,.55,.05),(2.15,.85,1.15)),((1.5,1.1,.1),(2.45,.75,1.3)),((.55,.35,.08),(1.35,.75,.12)),((.3,1.1,.07),(.95,1.5,.1)),((.5,2.7,.07),(1.0,2.2,.09))): cyl('log' if p[0]>.5 else 'log2',p,q,.075,cap='end')
    mask((.72,1.02,.36),(-1,-.15,.75),.52)                                                                               # 떨어진 가면
    for i in range(3): cyl('stone',(.95-.28*i,1.75-.05*i,0),(.95-.28*i,1.75-.05*i,.045),.14,n=9)
    jar(.45,2.2,1.0);ell('clay2',(.35,.45,.1),(.13,.06,0),(-.05,.12,0),(0,0,.1),6);boulder(2.2,.08,.45);boulder(.25,1.65,.45)
    for i in range(14): random.seed(i);x,y=random.uniform(.2,1.1),random.uniform(.2,2.8);a=random.uniform(0,3);obox('palm' if i%2 else 'palm3',(x,y,.03),(.11*math.cos(a),.11*math.sin(a),0),(-.02*math.sin(a),.02*math.cos(a),0),(0,0,.01))
    bush(2.85,.12,.7,'yellow');bush(.15,2.86,.7);tuft(1.5,.1,1.2);tuft(2.9,1.6,1.3);tuft(.15,.95,1.1)
def murlod_hut():   # 머로드(초록 도깨비) 오두막: 이끼 낀 둥근 흙집, 뼈와 해골
    c=(1.08,1.08);R=.62;D=math.pi*1.13;ROOF[:]=['mmoss','mmoss2','straw2','mmoss'];BAND[0]='purp'
    lathe('mud',(c[0],c[1],0),[(R+.08,0),(R+.05,.3),(R,.75),(R-.1,.95)],26)
    random.seed(4)
    for i in range(34): a=random.uniform(0,6.28);z=random.uniform(.05,.75);r=R+.05;(abs((a-D+math.pi)%6.283-math.pi)>.5) and ell(('stone','stone2','mud2')[i%3],(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z),(.09,0,0),(0,.09,0),(0,0,.07),4)
    f=Face((c[0]+(R+.1)*math.cos(D),c[1]+(R+.1)*math.sin(D),.36),(math.cos(D),math.sin(D),0),1)
    f.plate('log2',[(-.33,-.36),(.33,-.36),(.33,.08),(.18,.36),(-.18,.36),(-.33,.08)],-.12,.03);f.plate('dark',[(-.25,-.36),(.25,-.36),(.25,.06),(.13,.28),(-.13,.28),(-.25,.06)],.03,.05)
    for q in(-1,1): f.disc('glow',q*.08,-.02,.045,.055,.05,.06);cyl('bone',f.p(q*.36,-.36,.05),f.p(q*.2,.42,.08),.05,.02,7)
    cone(c,.84,.82,.62,5,1,r1=.34);cone(c,.46,1.36,.5,3,None,r1=.05,seed=5)
    skull((c[0]-.42,c[1]-.33,1.33),(-1,-.65,.3),1.25);sk=V((c[0]-.42,c[1]-.33,1.43));w=V((.55,-.84,0))
    for q in(-1,1): cyl('bone',sk+w*q*.16,sk+w*q*.4+V((0,0,.1)),.05,.035,7);cyl('bone',sk+w*q*.4+V((0,0,.1)),sk+w*q*.44+V((0,0,.33)),.035,.008,7)
    for i in range(4): a=i*1.6;cyl('log2',(c[0],c[1],1.72),(c[0]+.14*math.cos(a),c[1]+.14*math.sin(a),2.12),.03,.012,6)
    for x,y in((.12,.55),(.12,.3),(.12,1.62),(.12,1.86),(.36,.12),(.62,.12),(1.45,.12),(1.7,.12)): cyl('log2',(x,y,0),(x+.03,y,.38),.055,.05,7);cyl('end',(x+.03,y,.38),(x+.03,y,.52),.05,.004,7)
    cyl('log',(.24,1.45,0),(.24,1.45,1.0),.035);poly('red',[(.23,1.45,.98),(.23,1.12,.93),(.23,1.18,.8),(.23,1.1,.7),(.23,1.45,.62)],[(0,1,2,3,4)]);skull((.2,1.45,1.06),(-1,-.3,0),.5)
    for p,q in(((.5,.32,.04),(.72,.26,.05)),((.35,.75,.03),(.42,.92,.04))):
        cyl('bone',p,q,.022)
        for e in(p,q): ball('bone',e,.038,n=4)
    pot(1.88,.42,.55,.04,'leaf');bush(1.86,1.3,.6,'purp');tuft(.95,.1,1.2);tuft(1.9,.85,1.2);boulder(.15,1.1,.28)
def chest(jam=False):
    SAG['z']=9;x0,x1,y0,y1=.26,.76,.14,.88;b,b2,m=('log','log2','rope') if jam else ('plank2','log2','iron');h=.34;xm=(x0+x1)/2;r=(x1-x0)/2
    box(b,x0,y0,.03,x1,y1,h)
    for i in range(1,3): box(b2,x0-.006,y0-.006,h*i/3-.008,x1,y1,h*i/3+.008)
    N=10
    for i in range(N):   # 둥근 뚜껑
        a,c=math.pi*i/N,math.pi*(i+1)/N;f=lambda t,y,k=1:(xm-r*k*math.cos(t),y,h+.02+r*.85*k*math.sin(t));poly(b if i%2 else ('red' if jam else 'plank'),[f(a,y0),f(c,y0),f(c,y1),f(a,y1)],[(0,1,2,3)])
        for y in(y0,y1): poly(b,[f(a,y),f(c,y),(xm,y,h)],[(0,1,2)])
        for y in((y0+.12,(y0+y1)/2,y1-.12) if not jam else (y0+.14,y1-.14)): poly(m,[f(a,y-.035,1.05),f(c,y-.035,1.05),f(c,y+.035,1.05),f(a,y+.035,1.05)],[(0,1,2,3)])
    for y in((y0+.12,(y0+y1)/2,y1-.12) if not jam else (y0+.14,y1-.14)): box(m,x0-.02,y-.035,0,x0+.02,y+.035,h)
    for x,y in((x0,y0),(x0,y1),(x1,y0)): box(m if not jam else 'cream',x-.025,y-.025,0,x+.025,y+.025,h+.02)
    box(m if not jam else 'red',x0-.018,y0-.018,h-.025,x1,y1,h+.03)
    f=Face((x0-.02,(y0+y1)/2,h-.03),(-1,0,0),1)
    if jam:
        mask((x0-.04,(y0+y1)/2,h-.02),(-1,0,.1),.2)
        g=Face((xm,y0-.01,.17),(0,-1,0),1);[g.plate('cream',[(-.2+.1*i,-.05),(-.1+.1*i,-.05),(-.15+.1*i,.06)],0,.012) for i in range(4)]
    else: f.disc('gold',0,-.02,.085,.095,0,.04);f.disc('dark',0,0,.025,.025,.04,.05);f.plate('dark',[(-.012,0),(.012,0),(.02,-.06),(-.02,-.06)],.04,.05)
def sign(kind):
    SAG['z']=9;box('log2',.44,.44,0,.56,.56,1.2) if 0 else cyl('log',(.52,.5,0),(.52,.5,1.32),.085,.075,cap='end')
    for z in(.42,1.17): cyl('rope',(.52,.5,z-.05),(.52,.5,z+.05),.105)
    f=Face((.4,.5,.83),(-1,0,0),1);W=.6;H=.27
    f.plate('plank',[(-W,-H+.03),(-W+.08,-H-.02),(W-.05,-H),(W+.02,-.1),(W-.03,.05),(W,H-.02),(-W+.1,H+.03),(-W-.03,H-.05),(-W+.03,.04)],-.06,.05)
    f.plate('plank2',[(-W+.04,-.02),(W-.05,-.012),(W-.05,.002),(-W+.04,-.006)],.05,.055)
    for q in(-1,1): f.plate('red',[(q*(W-.04),-H+.05),(q*(W-.04),H-.05),(q*(W-.2),0)],.05,.07);f.plate('cream',[(q*(W-.04),-.09),(q*(W-.04),.09),(q*(W-.12),0)],.07,.08)
    if kind=='plus':
        for m,w,l,k in(('log2',.085,.21,.075),('gold',.055,.18,.1)): f.plate(m,[(-w,-l),(w,-l),(w,l),(-w,l)],.05,k);f.plate(m,[(-l,-w),(l,-w),(l,w),(-l,w)],.05,k)
    else:
        f.disc('log2',-.04,.04,.19,.19,.05,.08);f.disc('gold',-.04,.04,.165,.165,.08,.1);f.disc('glass',-.04,.04,.11,.11,.1,.11);f.plate('log2',[(.06,-.12),(.12,-.06),(.27,-.2),(.2,-.27)],.05,.09);f.plate('gold',[(.08,-.11),(.11,-.08),(.24,-.2),(.2,-.24)],.09,.105)
    for x,y,s in((.3,.35,.55),(.62,.24,.45),(.24,.68,.45),(.75,.5,.4)): boulder(x,y,s)
    tuft(.18,.48,1.1);tuft(.5,.2,1.1);tuft(.8,.3,.9)
def bridge(L):   # 물 위 나무다리: 길이 방향 y, 가운데 (1.5625,1.5625)
    SAG['z']=9;C=1.5625;y0,y1=C-L/2,C+L/2;x0,x1=C-.42,C+.42;dz=lambda y:.2+.1*(1-((y-C)/(L/2))**2)
    n=round(L/.17)
    for i in range(n):
        y=y0+(i+.5)*L/n;random.seed(i);e=random.uniform(-.03,.03);obox(('plank','plank2','plank','end')[i%4],(C+e,y,dz(y)),(.44,0,0),(0,L/n*.44,0),(0,0,.035))
    for x in(x0+.05,x1-.05):
        for i in range(8): a,b=y0+L*i/8,y0+L*(i+1)/8;cyl('log2',(x,a,dz(a)-.08),(x,b,dz(b)-.08),.05)
    P=[y0+.12,C-L/6,C+L/6,y1-.12]
    for x in(x0,x1):
        for j,y in enumerate(P):
            t=.62 if j in(0,3) else .5;cyl('log',(x,y,-.12 if j in(1,2) else 0),(x,y,dz(y)+t-.1),.075 if j in(0,3) else .055,cap='end');cyl('rope',(x,y,dz(y)+t-.24),(x,y,dz(y)+t-.15),.095 if j in(0,3) else .072)
        for a,b in zip(P,P[1:]):
            for i in range(6): u,v=i/6,(i+1)/6;g=lambda q:(x,a+(b-a)*q,dz(a+(b-a)*q)+.33-.09*math.sin(math.pi*q));cyl('rope',g(u),g(v),.024,n=6)
G={'airplane':(airplane,3,1,1),'jamboa_ruin':(ruin,3,1,1),'murlod_hut':(murlod_hut,2,1,1.1875),'chest':(chest,1,0,1),'chest_jamboa':(lambda:chest(True),1,0,1),'sign_plus':(lambda:sign('plus'),1,0,1.25),'sign_explore':(lambda:sign('find'),1,0,1.25),'bridge_2':(lambda:bridge(3.2),3.125,0,1),'bridge_3':(lambda:bridge(4.2),3.125,0,1)}
if __name__=='__main__':
    n=sys.argv[1];f,N,fl,tall=G[n];fl and floor(N);f();render(n,N,768,tall)
