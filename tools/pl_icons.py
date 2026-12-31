# 깃털 그림체를 픽셀랩으로 뽑으면 어떤지 한 세트(25개) 시험: bf=그림체 본보기 방식, pf=글 설명만
import json,base64,io,sys
from PIL import Image
V=sys.argv[1]
def b64(p,s):
    a=Image.open(p).convert('RGBA');a=a.crop(a.getbbox());a.thumbnail((s-12,s-12));f=Image.new('RGBA',(s,s));f.paste(a,((s-a.width)//2,(s-a.height)//2),a);o=io.BytesIO();f.save(o,'PNG');return {'type':'base64','base64':base64.b64encode(o.getvalue()).decode()}
st=b64('godot/assets/sprites2d/items/feather.png',128)
D="three white marble blocks|polished pale blue marble cube with golden corners|grey cut stone block with a hammer|pile of golden sand with a wooden scoop|stack of wooden planks|brown leather backpack|red balloon|green bamboo pipe tied with rope|string bracelet with colored beads|glass jar of red berries|blue square gem|blue crystal shards|old blueprint scroll|bone flute|old golden key with a green leaf|red calculator|green metal canister|round flask with blue water|orange clay tablet with sun and fish|black coal lumps|golden compass|red hand drum|sealed envelope with red wax|purple plum and yellow lemon fruit|brass spyglass".split('|')
T=[]
for i,d in enumerate(D):
    p=d+", single casual mobile game item icon, thick uniform dark brown outline, smooth glossy cartoon shading, soft highlight at the upper left, rounded chunky shape, warm saturated colors, centered, transparent background"
    b={'description':p,'negative_description':'text, frame, background, thin outline, realistic, many items','image_size':{'width':128,'height':128},'no_background':True,'seed':7}
    T.append({'name':f'{V}bf_{i+1:02d}','path':'/create-image-bitforge','body':{**b,'style_image':st,'style_strength':55,'outline':'single color outline','shading':'detailed shading','detail':'medium detail'}})
    T.append({'name':f'{V}pf_{i+1:02d}','path':'/create-image-pixflux','body':{**b,'outline':'single color outline','shading':'detailed shading','detail':'medium detail'}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
