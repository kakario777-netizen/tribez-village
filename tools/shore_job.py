# 안개 해안(3섬) 땅·나무·바위 주문서 → pixellab/job.json. python3 tools/shore_job.py [이름…]
import base64,io,json,sys,numpy as np
from PIL import Image
S='godot/assets/sprites2d/';V=__import__('os').environ.get('VER','sh1_');ONLY=sys.argv[1:];T=[]
b64=lambda im:(lambda b:(im.save(b,'PNG'),{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()})[1])(io.BytesIO())
def tint(im,rgb,k=1.0):      # 무늬는 두고 색만 바꾼 밑그림
    a=np.asarray(im.convert('RGBA')).astype(float);l=a[...,:3].mean(-1);m=a[...,3]>40;l=(l-l[m].mean())/255*k;o=a.copy()
    for i in range(3): o[...,i]=np.clip(rgb[i]*(1+l*1.5),0,255)
    return Image.fromarray(o.astype('uint8'))
G={'sand':('path',(250,232,186),'pale cream wet beach sand with a few tiny white shells and specks'),'grass':('path',(238,198,120),'warm golden desert sand with faint soft wind ripples and a few tiny pebbles'),
   'flower':('grass',(222,180,98),'warm golden desert sand with a few scattered short dry yellow grass tufts'),'forest':('grass',(150,170,74),'oasis ground, short olive green grass with patches of golden sand showing through'),
   'rock':('rock',(188,112,70),'red orange sandstone rocks closely packed, flat faces'),'path':('path',(206,150,92),'trodden darker brown desert dirt with a few tiny pebbles')}
for n,(src,c,d) in G.items():
    if ONLY and n not in ONLY: continue
    im=tint(Image.open(S+f'terrain/{src}.png').convert('RGB').resize((400,400)) if src=='rock' else Image.open(S+f'terrain/{src}.png'),c).convert('RGB')
    for st in(450,600): T.append({'name':f'{V}g_{n}_{st}','path':'/create-image-pixflux','body':{'description':'top-down view of the ground in a cozy cartoon pixel art village game, crisp small pixels, one uniform flat base color, '+d+', irregular natural scatter, evenly spread, no circles, no big patches, no light spots, no objects, no rows, no grid, no border, no text','image_size':{'width':400,'height':400},'view':'high top-down','outline':'lineless','shading':'basic shading','detail':'medium detail','no_background':False,'init_image':b64(im),'init_image_strength':st}})
TAIL=', cute cartoon pixel art for a cozy village builder game, no ground, detailed pixel shading, light from the top-left, thin dark brown outline, bright warm natural colors, transparent background, no cast shadow, no text'
P={'tree_1':'one coconut palm tree with a slightly curved ringed brown trunk and a full round crown of big green fronds, two brown coconuts','tree_2':'one short stout fan palm tree with thick brown trunk and a dense round crown of fan shaped green leaves',
   'tree_3':'one palm tree with a straight trunk and drooping yellow green fronds','tree_4':'two small palm trees growing from one spot leaning apart, green fronds','tree_5':'one young low palm with wide green fronds almost touching the ground, very short trunk, no grass on the ground',
   'tree_6':'one acacia tree with a thin forked brown trunk and a flat wide olive green canopy','tree_7':'one half dry desert tree with twisted grey brown branches and a few clumps of small olive leaves',
   'big_tree':'one huge old baobab tree with a very thick light brown trunk and a wide crown of green leaves','apple_tree':'one date palm tree with a thick patterned trunk, full green fronds and big hanging bunches of orange dates',
   'bush':'one round green cactus cluster with three rounded pads, tiny thorns and one pink flower','stump':'one small cut palm tree stump, light brown rings'}
for n,d in P.items():
    if ONLY and n not in ONLY: continue
    w,h={'big_tree':(224,232),'bush':(96,80),'stump':(80,64)}.get(n,(160,168))
    T.append({'name':V+n,'path':'/map-objects','body':{'description':d+TAIL,'image_size':{'width':w,'height':h},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail'}})
for n in('stone','big_stone','huge_stone'):
    if ONLY and n not in ONLY: continue
    a=Image.open(S+f'obstacles/{n}.png').convert('RGBA');w,h=[(q+7)//8*8 for q in a.size];o=Image.new('RGBA',(w,h));t=tint(a,(206,132,84),1.3);o.paste(t,((w-t.width)//2,h-t.height),t)
    T.append({'name':V+n,'path':'/map-objects','body':{'description':'pile of chunky red orange desert sandstone boulders with flat faces and light sandy tops, a tiny dry grass tuft'+TAIL,'image_size':{'width':w,'height':h},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':b64(o),'init_image_strength':260}})
for f in [f'boulder_{i}' for i in range(1,7)]+[f'crag_{i}' for i in range(1,5)]:      # 바위산을 이루는 바위들
    if ONLY and f not in ONLY: continue
    a=Image.open(S+f'deco/{f}.png').convert('RGBA');w,h=[max(192,(q+7)//8*8+16) for q in a.size]      # 작은 판이면 동그랗게 잘려 나옴;o=Image.new('RGBA',(w,h));t=tint(a,(206,128,80),1.3);o.paste(t,((w-t.width)//2,(h-t.height)//2),t)
    T.append({'name':V+f,'path':'/map-objects','body':{'description':'chunky red orange desert sandstone boulder with flat faces and light sandy top'+TAIL,'image_size':{'width':w,'height':h},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':b64(o),'init_image_strength':300}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T),'장')
