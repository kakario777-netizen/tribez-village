# 산호고리 섬(4섬) 땅·나무·바위·다리 주문서 → pixellab/job.json. python3 tools/atoll_job.py [이름…]   (넣기: tools/import_atoll.py)
import base64,io,json,sys,os,numpy as np
from PIL import Image,ImageDraw
S='godot/assets/sprites2d/';V=os.environ.get('VER','at1_');ONLY=sys.argv[1:];T=[]
b64=lambda im:(lambda b:(im.save(b,'PNG'),{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()})[1])(io.BytesIO())
def tint(im,rgb,k=1.0):
    a=np.asarray(im.convert('RGBA')).astype(float);l=a[...,:3].mean(-1);m=a[...,3]>40;l=(l-l[m].mean())/255*k;o=a.copy()
    for i in range(3): o[...,i]=np.clip(rgb[i]*(1+l*1.5),0,255)
    return Image.fromarray(o.astype('uint8'))
def rocktint(im,rgb,k=1.15):      # 돌만 산호색으로, 돌 틈의 풀은 초록 그대로
    a=np.asarray(im.convert('RGBA')).astype(float);R,G,B=a[...,0],a[...,1],a[...,2];g=(G>R*1.04)&(G>B*1.12);t=np.asarray(tint(im,rgb,k)).astype(float)
    t[...,:3]=np.minimum(t[...,:3],[252,224,208]);t[g]=a[g]*[.86,1.02,.95,1];return Image.fromarray(np.clip(t,0,255).astype('uint8'))
TAIL=', cute cartoon pixel art for a cozy village builder game, no ground, detailed pixel shading, light from the top-left, thin dark brown outline, bright warm natural colors, transparent background, no cast shadow, no text'
def add(n,d,w,h,init=None,st=260,seeds=(1,),view='high top-down'):
    if ONLY and n not in ONLY: return
    for s in seeds:
        b={'description':d+TAIL,'image_size':{'width':w,'height':h},'view':view,'outline':'selective outline','shading':'detailed shading','detail':'high detail','seed':s*37}
        if init is not None: b.update(init_image=b64(init),init_image_strength=st)
        T.append({'name':f'{V}{n}_s{s}','path':'/map-objects','body':b})
for n,src,c,d in(('rock','rock',(226,176,168),'pale pink and cream coral limestone rocks closely packed, flat faces with a few small round holes'),):
    if not ONLY or n in ONLY:
        im=tint(Image.open(S+'terrain/rock.png').convert('RGB').resize((400,400)),c).convert('RGB')
        T.append({'name':f'{V}g_{n}','path':'/create-image-pixflux','body':{'description':'top-down view of the ground in a cozy cartoon pixel art village game, crisp small pixels, one uniform flat base color, '+d+', irregular natural scatter, evenly spread, no circles, no big patches, no objects, no grid, no border, no text','image_size':{'width':400,'height':400},'view':'high top-down','outline':'lineless','shading':'basic shading','detail':'medium detail','no_background':False,'init_image':b64(im),'init_image_strength':600}})
P={'tree_1':'one tall coconut palm with a gently curved light brown ringed trunk and a full crown of fresh green fronds, three coconuts','tree_2':'one banana plant with several broad bright green leaves and one bunch of yellow bananas',
 'tree_3':'one round leafy tropical tree with glossy teal green leaves and a few big pink plumeria flowers, short brown trunk','tree_4':'two slim coconut palms growing from one spot leaning apart, fresh green fronds',
 'tree_5':'one low fan palm with wide round pleated green fan leaves, very short trunk, no grass on the ground','tree_6':'one pandanus tree standing on thin stilt roots with spiky green leaf rosettes','tree_7':'one wide mangrove tree with arched prop roots and dense round dark teal green crown',
 'big_tree':'one huge old banyan tree with a very thick trunk, hanging roots and a wide dense green crown','apple_tree':'one mango tree with a round dense green crown full of orange red mangoes, short brown trunk',
 'bush':'one round hibiscus bush with dense green leaves and four big red pink flowers','stump':'one small cut palm tree stump, light brown rings'}
for n,d in P.items():
    w,h={'big_tree':(224,232),'bush':(96,80),'stump':(80,64)}.get(n,(160,168));add(n,d,w,h,seeds=(1,2))
CO='pile of chunky warm peach pink coral stone boulders with flat faces and little round holes, a small branch of hot pink coral and fresh green grass tufts between the stones'
for n in('stone','big_stone','huge_stone'):
    a=Image.open(S+f'obstacles/{n}.png').convert('RGBA');w,h=[(q+7)//8*8 for q in a.size];o=Image.new('RGBA',(w,h));t=rocktint(a,(234,184,166));o.paste(t,((w-t.width)//2,h-t.height),t);add(n,CO,w,h,o)
for f in [f'boulder_{i}' for i in range(1,7)]+[f'crag_{i}' for i in range(1,5)]:
    a=Image.open(S+f'deco/{f}.png').convert('RGBA');w,h=[max(192,(q+7)//8*8+16) for q in a.size];o=Image.new('RGBA',(w,h));t=rocktint(a,(234,184,166));o.paste(t,((w-t.width)//2,(h-t.height)//2),t)
    add(f,'chunky warm peach pink coral stone boulder with flat faces and a few little round holes, fresh green grass tufts',w,h,o,300)
for n,d in(('co_1','one small branching bright pink coral'),('co_2','one small round orange brain coral'),('co_3','one small purple fan coral'),('co_4','one big white and pink spiral seashell'),('co_5','one small cluster of yellow tube corals'),('co_6','one turquoise starfish and two tiny shells')): add(n,d,64,56)
# 다리: 칸 축을 따라 놓인 나무다리. 6x2칸을 400px 폭으로
ST=int(os.environ.get('ST',170))
def bridge(broken):
    K=4;W,H=400,272;im=Image.new('RGBA',(W*K,H*K));d=ImageDraw.Draw(im);u=W/8.0   # 칸 1개 = 50x25
    def p(x,y,z=0): return ((y*-u/1+x*u+2*u)*1.0*K,((x+y)*u/2+52-z)*K)
    def poly(pts,c,o=(74,46,30)): d.polygon(pts,fill=c,outline=o)
    for x in(.5,2,4,5.5):
        for y in(.25,1.75):
            a,b=p(x,y,0);d.rectangle([a-5*K,b-4*K,a+5*K,b+22*K],fill=(112,74,46),outline=(74,46,30))
    n=24
    for i in range(n):
        if broken and i in(7,9,10,11,12,13,15,16): continue
        x0,x1=i*6/n,(i+.86)*6/n;c=[(206,154,96),(190,138,82),(216,166,108)][i%3]
        poly([p(x0,.25,12),p(x1,.25,12),p(x1,1.75,12),p(x0,1.75,12)],c);poly([p(x0,1.75,12),p(x1,1.75,12),p(x1,1.75,5),p(x0,1.75,5)],(140,94,56))
    for y in(.25,1.75):
        X=[0.1,1.2,2.4,3.6,4.8,5.9]
        for j,x in enumerate(X):
            if broken and j in(2,3): continue
            a,b=p(x,y,12);d.rectangle([a-4*K,b-26*K,a+4*K,b],fill=(150,100,60),outline=(74,46,30));d.ellipse([a-6*K,b-33*K,a+6*K,b-21*K],fill=(248,196,190),outline=(74,46,30))
            if j+1<len(X) and not(broken and j+1 in(2,3)):
                a2,b2=p(X[j+1],y,12);d.line([(a,b-19*K),((a+a2)/2,(b+b2)/2-13*K),(a2,b2-19*K)],fill=(232,206,150),width=4*K)
    return im.resize((W,H),Image.LANCZOS)
B='one long wooden plank footbridge on stilts seen from above at an isometric angle going from upper left to lower right, rope railings, pink seashells on the posts'
add('bridge_ok',B+', well built and tidy, worn rounded wooden planks with visible wood grain, thick braided rope, chunky hand made look',400,272,bridge(False),ST,(1,2));add('bridge_ruin',B+', broken, the middle planks are missing leaving a wide open gap, snapped ropes hanging, splintered plank ends, a little green moss, worn wooden planks with visible wood grain, thick braided rope, chunky hand made look',400,272,bridge(True),ST,(1,2))
if __name__=='__main__':
    json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T),'장');S2=Image.new('RGB',(820,280),(60,160,200));[S2.paste(bridge(b),(i*410,4),bridge(b)) for i,b in enumerate((False,True))];S2.save('/tmp/br.png')
