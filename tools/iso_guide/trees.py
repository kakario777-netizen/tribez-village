# 나무·덤불 한 벌 밑그림: 나무꾼 오두막의 나무와 같은 잎(leafy)·같은 줄기 색·같은 빛. 도트도 건물과 같은 밀도(그림 2px = 화면 1px)
# 쓰기: python3 trees.py <이름> → 현재 폴더에 <이름>.png
import sys,math,random;from kit import *
SAG['z']=99
def trunk(c,h,r=.13,lean=(0,0),roots=6):
    c=V(c);t=c+V((lean[0],lean[1],h));cyl('log',c+V((0,0,.02)),c.lerp(t,.45),r*1.15,r*.9,12);cyl('log',c.lerp(t,.43),t,r*.9,r*.7,12)
    for i in range(roots): a=i*6.283/roots+.5;d=V((math.cos(a),math.sin(a),0));cyl('log2' if i%2 else 'log',c+d*r*.5+V((0,0,.16)),c+d*(r*2.1)+V((0,0,.01)),r*.5,.015,7)
    for i in range(5): a=i*1.26+.3;d=V((math.cos(a),math.sin(a),0));cyl('log2',c+d*r*1.08+V((0,0,.05)),c.lerp(t,.8)+d*r*.78,.014,n=5)
    return t
def branch(a,b,r=.05): cyl('log',a,b,r,r*.7,8)
LV=lambda c,r,sd,fl=None,sz=.8,n=None:leafy(c,r,sz,n or int(150+r*330),sd=sd,fl=fl,nf=8 if fl!='pink' else 34)
def tree(N,h,blobs,r=.13,lean=(0,0),fl=None,sz=.8):
    C=(N/2,N/2,0);h-=.17;t=trunk(C,h,r,lean);blobs=[(x,y,z-.2,q) for x,y,z,q in blobs]
    for i,(x,y,z,q) in enumerate(blobs): branch(V(C).lerp(t,.75),(N/2+x*.6,N/2+y*.6,z-q*.3),r*.4);LV((N/2+x,N/2+y,z),q,i+3,fl,sz)
    tuft(N/2-.2,N/2+.12,.8);tuft(N/2+.1,N/2-.22,.8)
def t1(fl=None): tree(1.0,.72,[(.2,.2,.98,.32),(-.2,.2,.92,.31),(.2,-.2,.92,.31),(0,0,1.22,.34),(-.17,-.17,.95,.29)],fl=fl)
def t2(): tree(1.0,.8,[(.1,-.14,.95,.32),(-.12,.14,1.02,.31),(-.1,-.1,1.2,.31),(.05,.05,1.38,.3),(.0,.0,1.0,.33)],.12)
def t3(fl=None): tree(1.0,.62,[(.24,-.24,.88,.31),(-.24,.24,.84,.3),(-.06,-.06,1.02,.36),(.16,.16,1.14,.3)],.14,fl=fl)
def t4(): tree(1.0,.78,[(-.2,.24,1.02,.3),(.06,-.1,1.2,.34),(.22,-.3,.9,.25),(-.14,-.06,.93,.26)],.12,(-.06,.1))
def t5(): tree(1.0,.7,[(.1,.1,.96,.32),(-.1,-.06,.9,.31),(0,0,1.22,.3)],.11)
def pine():   # 잎을 층층이 붙인 침엽수. 잎 색은 넓은잎나무와 같은 계열
    N=1.0;C=V((N/2,N/2,0));trunk(C,.6,.11);random.seed(4)
    for k,(z,R,h) in enumerate(((.42,.47,.44),(.74,.38,.4),(1.03,.29,.36),(1.29,.2,.36))):
        cyl('leaf2',C+V((0,0,z)),C+V((0,0,z+h)),R*.82,.03,14)
        for j in range(4):
            f=j/4;q=R*(1-f*.85);zz=z+h*f*.9;m=max(7,int(24*q/.47))
            for i in range(m):
                a=(i+.5*(j%2))*6.283/m+random.uniform(-.06,.06);d=V((math.cos(a),math.sin(a),0));w=V((-d.y,d.x,0));L=.17*(.75+.5*q);p=C+d*q*.8+V((0,0,zz+.06));e=C+d*(q*1.06+.02)+V((0,0,zz-L*.55))
                poly(('mel2','leaf','leaf2')[(i+j)%3] if j else ('leaf','leaf2')[i%2],[p,p.lerp(e,.55)+w*.055+V((0,0,.02)),e,p.lerp(e,.55)-w*.055+V((0,0,.02))],[(0,1,2,3)])
    tuft(N/2-.18,N/2+.1,.875);tuft(N/2+.1,N/2-.2,.8)
def big():
    N=2.0;C=(1,1,0);t=trunk(C,.95,.26,roots=9)
    B=[(.42,.42,1.3,.46),(-.42,.42,1.2,.44),(.42,-.42,1.2,.44),(.1,.1,1.72,.5),(-.3,-.3,1.3,.42),(-.12,.42,1.55,.36),(.42,-.12,1.55,.36)]
    for i,(x,y,z,q) in enumerate(B): branch(V(C).lerp(t,.7),(1+x*.7,1+y*.7,z-q*.4),.1);LV((1+x,1+y,z),q,i+3)
    for x,y in((-.4,.2),(.2,-.42),(-.3,-.25)): tuft(1+x,1+y,1)
def low(N,fl=None,sd=1):
    c=N/2
    for i,(x,y,z,q) in enumerate(((.16,.16,.24,.25),(-.17,.17,.18,.23),(.17,-.17,.18,.23),(-.08,-.08,.2,.26),(.0,.0,.38,.2))): LV((c+x,c+y,z),q,i+sd,fl,.82,150)
def stump():
    c=V((.5,.5,0));cyl('log',c,c+V((0,0,.3)),.26,.23,16,cap='end')
    for q in(.17,.1): 
        for i in range(16): a,b=i*.3927,(i+1)*.3927;cyl('plank2',c+V((q*math.cos(a),q*math.sin(a),.305)),c+V((q*math.cos(b),q*math.sin(b),.305)),.009,n=4)
    for i in range(8): a=i*.785+.2;d=V((math.cos(a),math.sin(a),0));cyl('log2' if i%2 else 'log',c+d*.17+V((0,0,.18)),c+d*.42+V((0,0,.01)),.075,.02,8)
    for i in range(10): a=i*.628;d=V((math.cos(a),math.sin(a),0));cyl('log2',c+d*.262+V((0,0,.03)),c+d*.236+V((0,0,.29)),.014,n=5)
    tuft(.2,.62,1.1);tuft(.62,.2,1.1);LV((.74,.3,.06),.1,3,n=40)
G={'tree_1':(t1,1.0,1.4),'tree_2':(t2,1.0,1.5),'tree_3':(t3,1.0,1.4),'tree_4':(t4,1.0,1.4),'tree_5':(t5,1.0,1.4),'tree_6':(pine,1.0,1.5),
 'apple_tree':(lambda:t1('red'),1.0,1.4),'bloom_tree':(lambda:t3('pink'),1.0,1.4),'big_tree':(big,2,1.25),'bush':(lambda:low(1),1,.875),'berry_bush':(lambda:low(1,'red'),1,.875),'berry_bush_empty':(lambda:low(1,None,1),1,.875),'stump':(stump,1,.875)}
if __name__=='__main__':
    n=sys.argv[1];f,N,tall=G[n];f();render(n,N,768,tall)   # 1.25칸 모형을 1칸 폭 그림(160px)에 담아 나무를 1.25배로
