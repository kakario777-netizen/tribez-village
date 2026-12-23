import sys,math;from kit import *
from mathutils import Matrix
n=sys.argv[1]
def lumber():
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
    XM=(x0+x1)/2;c=(XM,1.5,zt+1.42)                 # 지붕 위 큰 돌도끼
    cyl('plank',(XM,1.15,zt+1.02),(XM,1.72,zt+1.72),.045);obox('stone',(XM,1.72,zt+1.62),(.07,0,0),(0,.24,-.19),(0,.12,.14));cyl('rope',(XM,1.6,zt+1.57),(XM,1.68,zt+1.67),.08)
    tuft(.15,1.6);tuft(1.4,.08);tuft(2.85,.1);rock(.12,2.85,.7);rock(1.15,.12,.7)
def theater():
    x0,x1,y0,y1=1.3,2.8,.2,2.8;zs=.36;zt=1.75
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
    c=V((x0-.2,1.5,zt+.28));d=V((-1,0,.35)).normalized()                # 지붕 앞 큰 가면
    cyl('clay',c-d*.05,c+d*.06,.36,.32,20);
    for s in(-1,1): cyl('cream',c+d*.06+V((0,s*.13,.07)),c+d*.09+V((0,s*.13,.07)),.085);cyl('black',c+d*.09+V((0,s*.13,.07)),c+d*.11+V((0,s*.13,.07)),.045)
    obox('black',c+d*.08+V((0,0,-.15)),(.01,0,0),(0,.15,0),(0,0,.05));obox('yellow',c+d*.1,(.05,0,0),(0,.04,0),(0,0,.09));feathers(c+V((.06,0,.28)),9,.42)
    cyl('log2',(x0+.55,1.5,zs),(x0+.55,1.5,zs+.3),.2,.24,14,cap='cream');                      # 무대 위 북
    for y in(.42,1.55,):                                                     # 통나무 관객석, 무대와 나란히
        pass
    for x in(.3,.72):
        for a,b in((.35,1.15),(1.85,2.65)):
            cyl('log',(x,a,.17),(x,b,.17),.1,cap='end')
            for y in(a+.14,b-.14): cyl('log2',(x,y,0),(x,y,.1),.08)
    for y in(.12,2.88):                                                      # 토템 두 개
        for i,m in enumerate(('teal','yellow','red')): cyl(m,(1.02,y if y>1 else .14,.3*i),(1.02,y if y>1 else .14,.3*i+.29),.12)
    tuft(.12,1.5);tuft(2.2,.06);rock(1.7,.07,.7);tuft(.1,2.9);rock(.15,.12,.8)
def ware():
    # 다락 창고: 통나무 다리 위에 올린 곳간. 문은 왼쪽 앞
    x0,x1,y0,y1=.95,2.75,.35,2.65;zf=.62;zt=1.55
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
    gable(x0,x1,y0,y1,zt,1.12,over=.2,tiers=7)
    XM=(x0+x1)/2;poly('plank2',[(x0,y0,zt),(x1,y0,zt),(XM,y0,zt+1.1)],[(0,1,2)])
    obox('log2',(XM,y0-.02,zt+.35),(.2,0,0),(0,.03,0),(0,0,.2));obox('dark',(XM,y0-.06,zt+.35),(.14,0,0),(0,.02,0),(0,0,.14))
    XF.append(Matrix.Translation((XM,1.5,zt+1.17)));basket(0,0,1.75,'clay');XF.pop()                       # 지붕 위 큰 바구니(간판)
    for i in range(5): f=i/5;box('plank',.12+(x0-.42-.12)*f-.0,1.27,zf*(f+.2)-.05,.12+(x0-.54)*(f+.2)+.03,1.73,zf*(f+.2)+.02)   # 계단
    for y in(1.25,1.75): cyl('log2',(.1,y,.03),(x0-.4,y,zf),.045)
    for x,y,s in((.3,.35,1.15),(.62,.62,1),(.28,.78,.8)): jar(x,y,s)
    for x,y,s,f in((.3,2.3,1.2,'red'),(.3,2.7,1,'grass')): basket(x,y,s,f)
    for x,y in((1.3,.16),(1.72,.16),(1.51,.17)): pass
    for x,z in((1.35,0),(1.72,0),(1.53,.32)):                                  # 나무 상자
        box('plank',x-.17,.03,z+.01,x+.17,.31,z+.31);box('log2',x-.18,.02,z+.24,x+.18,.32,z+.3);box('log2',x-.18,.02,z+.02,x+.18,.32,z+.08)
    jar(2.2,.17,.95);jar(2.52,.2,.8,'clay2');tuft(2.85,.12);tuft(.12,2.0);rock(.1,1.05,.7);rock(.95,.1,.7)
floor(3);{'lumber_mill':lumber,'theater':theater,'warehouse_1':ware}[n]();render(n,3)
