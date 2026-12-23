# 같은 카메라(2:1 정마름모)로 건물 밑그림을 만드는 도구. 칸 1 = 1. 앞 꼭짓점 (0,0), x=0 면이 왼쪽 앞, y=0 면이 오른쪽 앞
import bpy,math,random
from mathutils import Vector as V, Matrix
M={}
PAL=dict(straw=(1,.74,.2),straw2=(.96,.62,.12),straw3=(1,.84,.38),red=(.86,.13,.09),cream=(1,.93,.78),log=(.66,.34,.16),log2=(.52,.25,.11),end=(.95,.74,.45),
 plank=(.8,.5,.25),plank2=(.7,.41,.19),dark=(.10,.07,.07),sand=(.93,.76,.48),sand2=(.85,.65,.38),under=(.5,.34,.2),grass=(.45,.72,.2),grass2=(.34,.6,.15),stone=(.66,.64,.66),stone2=(.52,.51,.56),
 rope=(.95,.84,.6),clay=(.93,.42,.14),clay2=(.82,.32,.1),curtain=(.78,.1,.12),curtain2=(.62,.06,.1),teal=(.12,.6,.6),yellow=(1,.78,.1),black=(.12,.08,.06))
class Acc:
    def __init__(s): s.v=[];s.f=[]
A={}
XF=[Matrix.Identity(4)]
def poly(m,vs,fs):
    a=A.setdefault(m,Acc());n=len(a.v);a.v+=[tuple(XF[-1]@V(p)) for p in vs];a.f+=[[i+n for i in f] for f in fs]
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
    random.seed(n);e=.03;N=24   # 땅과 같은 높이, 가장자리만 살짝 울퉁불퉁
    pts=[]
    for (ax,ay),(bx,by) in(((0,0),(n,0)),((n,0),(n,n)),((n,n),(0,n)),((0,n),(0,0))):
        for i in range(N):
            t=i/N;j=0 if i==0 else random.uniform(0,.045);x=ax+(bx-ax)*t;y=ay+(by-ay)*t
            pts.append((x+(j if ax==bx==0 else -j if ax==bx else 0),y+(j if ay==by==0 else -j if ay==by else 0),0))
    poly('sand',pts,[tuple(range(len(pts)))])
    for i in range(26):
        x,y=random.uniform(.15,n-.15),random.uniform(.15,n-.15);r=random.uniform(.03,.1)
        poly('sand2',[(x+r*math.cos(a)*1.3,y+r*math.sin(a),.004+i*.0004) for a in[k*.785 for k in range(8)]],[tuple(range(8))])
    for i in range(10):
        s=random.choice([0,1]);t=random.uniform(.1,n-.1);x,y=(t,.12) if s else(.12,t);r=random.uniform(.07,.14)
        poly('grass',[(x+r*math.cos(a)*random.uniform(.7,1.1),max(.03,y+r*math.sin(a)*random.uniform(.7,1.1)),.016+i*.0006) for a in[k*.6 for k in range(10)]],[tuple(range(10))])
def slope(a0,a1,b0,b1,tiers=6,w=.055,band=None,zig=True,seed=1):
    # a0→a1 처마선, b0→b1 용마루선. 짚 가닥을 층층이
    random.seed(seed);a0,a1,b0,b1=map(V,(a0,a1,b0,b1));L=(a1-a0).length;n=int(L/w);al=(a1-a0).normalized();up=((b0+b1)/2-(a0+a1)/2)
    nrm=al.cross(up).normalized();nrm=nrm if nrm.z>0 else -nrm;S=up.length;ud=up.normalized()
    pt=lambda u,t:(a0.lerp(a1,u)).lerp(b0.lerp(b1,u),t)
    box_=[pt(0,0),pt(1,0),pt(1,1),pt(0,1)];poly('straw2',[p-nrm*.02 for p in box_],[(0,1,2,3)]);
    for k in range(tiers):
        t0=k/tiers;t1=min(1,(k+1.35)/tiers);isb=band is not None and k==band
        for i in range(n):
            u=(i+.5)/n;j=random.uniform(-.25,.12)/tiers*(1 if not isb else .2);p,q=pt(u,max(-.05,t0+j)),pt(u,t1)
            d=(q-p);c=(p+q)/2+nrm*(.055)
            tilt=nrm*.035
            m='red' if isb else random.choice(['straw','straw','straw3','straw2'])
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
    cyl('log',(xm,Y0-.08,z+h+.09),(xm,Y1+.08,z+h+.09),.075,cap='end')
    for t in(.12,.5,.88):
        yy=Y0+(Y1-Y0)*t;cyl('rope',(xm,yy-.07,z+h+.09),(xm,yy+.07,z+h+.09),.1)
    for s in(-1,1): cyl('log2',(xm,Y0+.03,z+h+.05),(xm+s*((x1-x0)/2+over),Y0+.03,z-dz+.03),.05,cap='end')
def logwall(p,q,z0,z1,r=.085):
    p,q=V(p),V(q);d=(q-p).normalized();n=round((z1-z0)/(2*r));r=(z1-z0)/(2*n)
    for i in range(n):
        z=z0+r+2*r*i;cyl('log' if i%2 else 'log2',(p-d*.09)+V((0,0,z)),(q+d*.09)+V((0,0,z)),r*1.03,cap='end')
def post(x,y,z0,z1,r=.09,band=True):
    cyl('log',(x,y,z0),(x,y,z1),r,cap='end')
    if band:
        zz=z0+(z1-z0)*.72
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
def render(name,n,size=1024):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    for m,a in A.items():
        me=bpy.data.meshes.new(m);me.from_pydata(a.v,[],a.f);me.update();o=bpy.data.objects.new(m,me);sc.collection.objects.link(o)
        mt=bpy.data.materials.new(m);mt.use_nodes=True;b=next(x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        c=[v**2.2 for v in PAL[m]];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.9;me.materials.append(mt)
    W=n*math.sqrt(2);cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=W*512/504;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
    el=math.radians(30);d=V((math.cos(el)/math.sqrt(2),)*2+(-math.sin(el),));up=V((math.sin(el)/math.sqrt(2),)*2+(math.cos(el),))
    # 앞 꼭짓점(0,0)이 화면 아래에서 6/512 위에 오게
    co.location=V((0,0,0))-d*30+up*(cam.ortho_scale*(.5-6/512));co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    L=bpy.data.lights.new('s','SUN');L.energy=3.6;L.angle=.15;L.color=(1,.95,.84);lo=bpy.data.objects.new('s',L);lo.rotation_euler=V((.75,-.25,-1)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(lo)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.72,.82,1,1);bg.inputs[1].default_value=.75
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=sc.render.resolution_y=size;sc.render.filepath=f'{name}.png';bpy.ops.render.render(write_still=True)
