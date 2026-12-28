# 젊은 인물 얼굴: 주술사(q2_shaman_0)의 눈·코·턱선을 그대로 두고 주름·눈썹을 지운 뒤 머리·옷만 바꾼 밑그림 → 픽셀랩 주문서
import json,base64,io,glob
from PIL import Image,ImageDraw
A=Image.open(glob.glob('pixellab/out/q2_shaman_0/*.png')[0]).convert('RGB')
SKY=(150,215,240);K=(44,36,40);SK=(252,188,150)
def E(d,b,f): d.ellipse(b,fill=f,outline=K)
def P(d,p,f): d.polygon(p,fill=f,outline=K)
def face(im):    # 남길 얼굴: 눈썹 아래 얼굴판과 귀 (귀걸이는 뺌)
    m=Image.new('L',(64,64));d=ImageDraw.Draw(m)
    d.polygon([(19,24),(45,24),(45,40),(41,45),(37,47),(27,47),(23,45),(19,40)],fill=255);d.rectangle((12,31,20,38),fill=255);d.rectangle((45,31,51,38),fill=255)
    im.paste(A,(0,0),m);d=ImageDraw.Draw(im);d.rectangle((20,20,44,28),fill=SK)
    d.rectangle((31,39,33,39),fill=(225,140,110));d.rectangle((31,38,32,38),fill=SK)
    return d
def girl():
    im=Image.new('RGB',(64,64),SKY);d=ImageDraw.Draw(im);O=(238,120,40)
    P(d,[(14,63),(17,55),(26,50),(38,50),(47,55),(50,63)],(126,80,44));d.rectangle((28,46,36,52),fill=SK)
    E(d,(10,5,54,46),O);d=face(im)
    P(d,[(18,32),(15,24),(17,14),(25,8),(39,8),(47,14),(49,24),(46,32),(43,24),(36,19),(31,23),(24,21),(20,26)],O)
    P(d,[(13,17),(20,11),(32,9),(44,11),(51,17),(50,20),(43,14),(32,12),(21,14),(14,20)],(110,70,40))
    for a in ([(14,17),(3,8),(5,18)],[(13,19),(1,20),(9,25)],[(50,17),(61,8),(59,18)],[(51,19),(63,20),(55,25)]): P(d,a,(110,170,60))
    for y in (40,46,52): E(d,(10,y,17,y+7),O);E(d,(47,y,54,y+7),O)
    for x in (24,28,32,36): E(d,(x,50,x+4,54),(248,248,240))
    d.rectangle((29,42,34,43),fill=(230,90,90));return im
def explorer():
    im=Image.new('RGB',(64,64),SKY);d=ImageDraw.Draw(im);Y=(250,204,84)
    P(d,[(12,63),(15,55),(25,50),(39,50),(49,55),(52,63)],(132,82,48))
    P(d,[(12,34),(8,28),(11,24),(7,17),(15,15),(16,7),(24,9),(30,3),(36,8),(45,5),(47,13),(56,14),(53,21),(57,27),(51,34)],Y);d=face(im)
    P(d,[(22,47),(42,47),(45,55),(32,58),(19,55)],(240,220,170))
    P(d,[(18,32),(17,18),(47,18),(46,32),(43,25),(38,28),(35,22),(30,27),(27,22),(22,28)],Y)
    d.rectangle((13,14,51,16),fill=(110,66,36));E(d,(18,8,31,20),(110,214,210));E(d,(33,8,46,20),(110,214,210));return im
S=", very cute adorable chibi pixel art character face portrait, front view, soft round baby face, big round shiny dark eyes with white sparkle, tiny nose, soft pink blush cheeks, small sweet smile, smooth young skin, soft dark brown outline, gentle warm pastel shading, chunky pixels, plain flat light blue background, no text, no frame"
D={'girl':"cute little tribal girl, warm orange hair with soft bangs and highlights, two neat thin braids, brown vine headband with two green leaves on each side, white shell necklace, brown leather dress",
'explorer':"cute charming boyish young man explorer, fluffy blond hair, brass goggles with teal lenses resting on the hair, cream scarf, brown leather jacket"}
def b64(im):
    f=io.BytesIO();im.save(f,'PNG');return {'type':'base64','base64':base64.b64encode(f.getvalue()).decode()}
if __name__=='__main__':
    T=[];sh=Image.new('RGB',(660,330))
    for i,(k,f) in enumerate((('girl',girl),('explorer',explorer))):
        im=f();sh.paste(im.resize((320,320),0),(i*330,0))
        for st in (150,250,350,450):
            for s in (11,500,2500): T.append({'name':f'q4_{k}_{st}_{s}','path':'/create-image-pixflux','body':dict(outline='single color outline',shading='detailed shading',detail='highly detailed',no_background=False,image_size={'width':64,'height':64},description=D[k]+S,init_image=b64(im),init_image_strength=st,seed=s)})
    sh.save('/tmp/fg.png');json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
