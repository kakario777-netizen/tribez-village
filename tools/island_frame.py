# 섬 지도 그림 주문: 같은 섬 틀(얕은 물 → 모래 해변 → 낮은 흙벽 → 땅)을 밑그림으로 주고 섬마다 윤곽·크기·땅만 다르게
import io,sys,json,base64,numpy as np
from PIL import Image
from scipy import ndimage as nd
V=sys.argv[1];W,H=256,224
# 이름: (크기, 윤곽 씨앗, 땅 밝은색, 땅 어두운색, 모래색, 설명)
I={'ancients':(1.0,3,(126,190,62),(98,160,48),(240,214,150),"lush green jungle village island, a few leafy round trees at the back, one straw roof tribal hut in the middle, two small grey standing stones"),
'marble_fjord':(0.9,8,(240,246,252),(206,222,238),(226,222,214),"snow covered winter island, a white snowy mountain peak at the back, three snowy pine trees, one small wooden hut with thick snow on the roof"),
'mystery_shore':(0.94,15,(240,196,104),(222,172,84),(250,224,160),"golden desert island, red orange sandstone rocks at the back, three palm trees, one small oasis pond and one orange striped merchant tent"),
'ancestors_atoll':(0.88,22,(150,206,96),(120,180,80),(252,236,190),"coral island with a round turquoise lagoon in the middle, pink and orange corals around the lagoon, four palm trees"),
'murlod_island':(0.95,31,(92,138,70),(70,112,58),(176,160,116),"dark green mossy swamp island, giant red mushrooms, mossy rocks and one round mud hut with two horns on the roof"),
'alien_shore':(0.84,44,(150,112,190),(122,86,164),(214,190,206),"purple alien island, a round glowing cyan crater in the middle and big cyan crystals around it"),
'piedmont_lands':(1.0,52,(120,184,70),(92,152,52),(236,210,150),"green highland island with one tall terraced green mountain in the middle, a thin waterfall and a small white cloud around the top"),
'farmers_bay':(0.97,63,(150,200,70),(122,172,56),(242,216,150),"farm island, green grass with a few golden wheat field rows in front, one red barn and one wooden windmill at the back"),
'fishermans_cove':(0.86,71,(134,190,80),(104,160,62),(240,216,160),"fishing village island, a red and white lighthouse at the back, one small fishing hut with a red roof, a small wooden pier at the front left, grey rocks")}
def blob(seed,rx,ry):
    r=np.random.RandomState(seed);y,x=np.mgrid[:H,:W].astype(float);cx,cy=W/2,H*0.62
    t=np.arctan2((y-cy)/ry,(x-cx)/rx);d=np.hypot((x-cx)/rx,(y-cy)/ry);e=1.0
    for k in(2,3,4,5,7): e=e+r.uniform(.03,.075)*np.cos(k*t+r.uniform(0,6.28))
    return d/e
def frame(n):
    s,sd,g,g2,sand,_=I[n];a=np.zeros((H,W,4),'uint8');d=blob(sd,112*s,66*s)
    def put(m,c): a[m]=(*c,255)
    put(d<1.06,(70,44,30)) if 0 else None
    put(d<1.0,(104,206,206));put(d<.95,(176,236,228));put(d<.90,sand);put((d<.90)&(d>.86),tuple(int(c*.86) for c in sand))
    top=d<.74;wall=np.zeros_like(top)
    for k in range(1,12): wall|=np.roll(top,k,0)
    wall&=~top;put(wall,(150,98,56));put(wall&np.roll(top,4,0),(178,122,72))
    put(top,g);put(top&(nd.gaussian_filter(np.random.RandomState(sd).randn(H,W),9)>.02),g2);put(top&(d>.70),tuple(min(255,int(c*1.12)) for c in g))
    return Image.fromarray(a)
Z='godot/assets/sprites2d/'
def spr(p,w):
    a=Image.open(Z+p+'.png').convert('RGBA');a=a.crop(a.getbbox());return a.resize((w,round(a.height*w/a.width)),Image.LANCZOS)
def shape(w,h,draw):      # 도형은 4배로 그려 줄임
    from PIL import ImageDraw
    a=Image.new('RGBA',(w*4,h*4));d=ImageDraw.Draw(a)
    def P(pts,c): d.polygon([(x*4,y*4) for x,y in pts],fill=c)
    def E(b,c): d.ellipse([q*4 for q in b],fill=c)
    draw(P,E);return a.resize((w,h),Image.LANCZOS)
def mount(cols,cap):      # 뾰족한 산: 왼쪽 밝고 오른쪽 어두움
    def f(P,E):
        P([(4,88),(22,48),(34,30),(50,4),(58,18),(50,92),(24,94)],cols[0]);P([(50,4),(66,26),(80,52),(98,86),(74,94),(50,92),(58,18)],cols[1])
        if cap: P([(50,4),(36,28),(42,34),(48,28),(53,36),(60,29),(68,32),(66,26)],cap)
    return shape(102,96,f)
def terrace(P,E):
    for k,(x0,x1,y,h) in enumerate(((4,98,72,20),(16,86,48,24),(30,72,26,22))):
        P([(x0,y+6),(x1,y+6),(x1,y+h),((x0+x1)/2,y+h+7),(x0,y+h)],(132,92,56));E((x0,y-4,x1,y+15),(112,178,66))
    P([(50,30),(56,30),(58,98),(50,98)],(150,224,240));
    for b in((22,10,52,30),(40,4,72,26),(58,12,86,30)): E(b,(250,252,255))
def light(P,E):
    P([(8,80),(12,24),(28,24),(32,80)],(248,244,236))
    for y in(30,48,66): P([(11-(y-30)*.07,y),(29+(y-30)*.07,y),(30+(y-30)*.07,y+9),(10-(y-30)*.07,y+9)],(214,60,48))
    P([(11,12),(29,12),(29,24),(11,24)],(255,222,110));P([(8,13),(20,1),(32,13)],(196,48,40));P([(7,23),(33,23),(33,27),(7,27)],(90,60,44))
def barn(P,E):
    P([(6,28),(30,40),(30,66),(6,54)],(204,58,46));P([(30,40),(62,24),(62,50),(30,66)],(168,42,38));P([(6,28),(18,8),(30,40)],(214,70,54));P([(18,8),(50,-2),(64,23),(30,41)],(122,74,58));P([(13,42),(23,47),(23,62),(13,57)],(250,236,214))
def mill(P,E):
    P([(18,90),(22,40),(38,40),(42,90)],(222,190,140));P([(18,41),(30,24),(42,41)],(170,84,50))
    for a in((30,40,4,14),(30,40,56,14),(30,40,4,66),(30,40,56,66)):
        x0,y0,x1,y1=a;dx,dy=(y1-y0)*.12,-(x1-x0)*.12;P([(x0,y0),(x1,y1),(x1+dx,y1+dy),(x0+dx,y0+dy)],(250,240,214))
def crys(w,h,c,c2): return shape(w,h,lambda P,E:(P([(w*.5,0),(w*.1,h*.35),(w*.2,h),(w*.5,h)],c),P([(w*.5,0),(w*.9,h*.35),(w*.8,h),(w*.5,h)],c2)))
def shroom(w,c): return shape(w,w,lambda P,E:(P([(w*.38,w*.5),(w*.62,w*.5),(w*.68,w),(w*.32,w)],(240,224,196)),E((0,w*.05,w,w*.68),c),E((w*.2,w*.18,w*.38,w*.34),(255,240,220)),E((w*.56,w*.24,w*.76,w*.42),(255,240,220))))
def palm(s): return shape(s,s,lambda P,E:(P([(s*.46,s),(s*.5,s*.35),(s*.56,s*.35),(s*.58,s)],(150,100,58)),[P([(s*.53,s*.36),(s*.53+dx*s*.25,s*.16+dy*s*.1),(s*.53+dx*s*.46,s*.3+dy*s*.2),(s*.53+dx*s*.24,s*.28+dy*s*.12)],c) for dx,dy,c in((-1,0,(104,178,60)),(1,0,(78,148,48)),(-.8,1.2,(88,160,52)),(.8,1.2,(66,130,44)),(-.35,-1,(120,190,66)),(.4,-1,(96,168,56)))]))
def pool(w,h,c,rim): return shape(w,h,lambda P,E:(E((0,0,w,h),rim),E((4,3,w-4,h-4),c),E((w*.2,h*.2,w*.5,h*.4),(200,250,248))))
def tent(P,E):
    for k in range(6): P([(30,4),(4+k*8.6,44+k%5*1.5),(4+(k+1)*8.6,44+(k+1)%5*1.5)],(240,134,50) if k%2==0 else (252,236,206))
    P([(24,50),(30,22),(36,50)],(96,58,40))
def coral(w,c): return shape(w,w,lambda P,E:[P([(w*.45,w),(w*x,w*y),(w*(x+.16),w*y),(w*.58,w)],c) for x,y in((.05,.35),(.3,.05),(.6,.12),(.8,.42))])
def put_on(n,f):
    T=lambda i,w: spr('obstacles/tree_%d'%i,w)
    L={'ancients':lambda:[(T(1,62),72,112),(T(2,58),186,116),(T(3,54),130,100),(spr('body/hut_2',76),126,152),(spr('obstacles/stone',30),186,150),(T(4,40),66,150)],
    'marble_fjord':lambda:[(mount(((250,252,255),(196,212,232)),None),124,126),(spr('snow/tree_1',40),70,138),(spr('snow/tree_2',42),188,130),(spr('snow/hut_1',52),140,162),(spr('snow/tree_3',32),88,160)],
    'mystery_shore':lambda:[(spr('shore/huge_stone',74),92,118),(palm(66),184,126),(pool(56,22,(70,200,206),(180,140,80)),168,156),(shape(60,54,tent),110,154),(palm(54),62,146)],
    'ancestors_atoll':lambda:[(pool(96,44,(52,206,214),(250,234,186)),126,150),(palm(66),74,126),(palm(62),180,124),(coral(24,(244,112,140)),70,154),(coral(26,(250,150,70)),186,152),(coral(20,(244,112,140)),118,164),(palm(48),128,108)],
    'murlod_island':lambda:[(T(5,56),84,118),(shroom(46,(206,52,46)),182,126),(spr('body/murlod_hut',74),130,152),(shroom(30,(206,52,46)),80,156),(spr('obstacles/stone',32),186,158)],
    'alien_shore':lambda:[(pool(84,38,(60,236,244),(88,60,122)),126,150),(crys(30,62,(150,244,255),(70,180,230)),90,124),(crys(26,52,(150,244,255),(70,180,230)),158,120),(crys(22,42,(190,250,255),(90,196,236)),178,146),(crys(18,30,(190,250,255),(90,196,236)),76,148)],
    'piedmont_lands':lambda:[(shape(102,106,terrace),128,148),(T(1,42),68,146),(T(2,40),192,142),(T(3,32),86,164)],
    'farmers_bay':lambda:[(shape(64,68,barn),98,128),(shape(60,92,mill),176,132),(spr('buildings/patch_wheat_3',62),100,166),(spr('buildings/patch_wheat_3',62),154,168)],
    'fishermans_cove':lambda:[(shape(40,82,light),100,122),(spr('body/house_1',66),146,150),(spr('obstacles/big_stone',34),186,144),(T(1,36),176,118)]}[n]()
    for a,x,y in sorted(L,key=lambda q:q[2]): f.alpha_composite(a,(int(x-a.width/2),int(y-a.height)))
    return f
if __name__=='__main__':
    T=[];S=Image.new('RGB',(W*5,H*2),(54,140,180))
    for i,n in enumerate(I):
        f=put_on(n,frame(n));S.paste(f,(i%5*W,i//5*H),f);b=io.BytesIO();f.save(b,'PNG')
        for st,seed in((140,7),(190,7),(240,77)):
            T.append({'name':f'{V}{n}_{st}','path':'/map-objects','body':{'description':'cute cartoon pixel art, one small complete island on a game world map, '+I[n][5]+', sandy beach all around the edge, low brown earth cliff between beach and ground, thin ring of shallow turquoise water, things standing upright on the island, clean crisp pixels, bright cheerful colors, no text','image_size':{'width':W,'height':H},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()},'init_image_strength':st,'text_guidance_scale':9,'seed':seed}})
    S.save('/tmp/frames.png');json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
