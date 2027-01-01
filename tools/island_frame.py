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
if __name__=='__main__':
    T=[];S=Image.new('RGB',(W*5,H*2),(54,140,180))
    for i,n in enumerate(I):
        f=frame(n);S.paste(f,(i%5*W,i//5*H),f);b=io.BytesIO();f.save(b,'PNG')
        for st,seed in((180,7),(260,7),(220,77)):
            T.append({'name':f'{V}{n}_{st}','path':'/map-objects','body':{'description':'cute cartoon pixel art, one small complete island on a game world map, '+I[n][5]+', sandy beach all around the edge, low brown earth cliff between beach and ground, thin ring of shallow turquoise water, things standing upright on the island, clean crisp pixels, bright cheerful colors, no text','image_size':{'width':W,'height':H},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()},'init_image_strength':st,'text_guidance_scale':9,'seed':seed}})
    S.save('/tmp/frames.png');json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
