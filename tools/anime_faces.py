# 일본 애니풍 얼굴 후보: 마을 캐릭터(정면)의 머리를 키워 밑그림으로 쓰고 PixelLab 으로 새로 그림
import json,base64,io,sys
from PIL import Image
VER=sys.argv[1];T=[]
A="japanese anime style, JRPG visual novel character portrait, bishoujo bishounen beauty, adult about twenty years old, delicate slim face with small pointed chin, very large beautiful shiny anime eyes with layered irises and highlights, long eyelashes, tiny simple nose, tiny mouth with gentle smile, glossy flowing hair with highlights, slender neck, head and shoulders, front view, soft cel shading, dark brown outline, warm colors, pixel art, plain flat light blue background, no text, no frame"
N="western cartoon, american cartoon, realistic nose, thick lips, big nose, square jaw, heavy makeup, wrinkles, old, child, baby, ugly, angry, text, frame, border"
D={'girl':('aurora',"beautiful gentle young woman, long orange hair in two loose braids, side swept bangs, green leaf headband with leaves on one side, white shell necklace, brown leather tribal dress"),
 'explorer':('professor',"handsome gentle young man, soft messy blond hair, round brass aviator goggles worn up on his hair, beige scarf, brown leather jacket")}
for w,(c,d) in D.items():
    a=Image.open(f'pixellab/out/y6_c_{c}b/c_rotation_urls_south.png').convert('RGBA');a=a.crop(a.getbbox());h=round(a.height*.60);a=a.crop((0,0,a.width,h))
    for S in(64,128):
        k=S/h*1.0;b=a.resize((round(a.width*k),S),0 if S==64 else 1);o=Image.new('RGBA',(S,S),(110,176,208,255));o.alpha_composite(b,((S-b.width)//2,0)) if b.width<=S else o.alpha_composite(b.crop(((b.width-S)//2,0,(b.width-S)//2+S,S)))
        f=io.BytesIO();o.convert('RGB').save(f,'PNG');i=base64.b64encode(f.getvalue()).decode();o.save(f'/tmp/init_{w}_{S}.png')
        for st in(130,300,None):
            for sd in(7,77):
                body={'description':d+', '+A,'negative_description':N,'image_size':{'width':S,'height':S},'outline':'selective outline','shading':'detailed shading','detail':'highly detailed','no_background':False,'seed':sd}
                if st: body.update(init_image={'type':'base64','base64':i},init_image_strength=st)
                T.append({'name':f'{VER}{w}_{S}_{st or 0}_{sd}','path':'/create-image-pixflux','body':body})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
