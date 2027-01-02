# 바닥 그림을 두 묶음(ground_a, ground_b)으로 합침.
# 폰 그래픽 칩은 한 번에 쓸 수 있는 그림 수가 16장(그중 절반쯤은 엔진이 씀)이라, 따로따로 넣으면 물이 하얗게/보라색으로 나옴
from PIL import Image
D='godot/assets/sprites2d/terrain/'
def pack(out,names,s,D=D):
    im=Image.new('RGB',(s*len(names),s))
    for i,n in enumerate(names):
        a=Image.open(D+n+'.png').convert('RGB');a=a if a.size==(s,s) else a.crop((0,0,s,s));assert a.size==(s,s);im.paste(a,(i*s,0))
    im.save(out+'.png')
    open(out+'.png.import','w').write('[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="res://%s.png"\n\n[params]\n\ncompress/mode=0\ncompress/high_quality=false\ncompress/lossy_quality=0.7\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=%d\nslices/vertical=1\n'%(out[6:],len(names)))
pack('godot/assets/bake/ground_a',['grass','flower','forest','path','dry'],800)      # 첫 섬: 800px = 세계 400 (그림들과 점 크기가 같음), 5번째는 마른 풀
pack('godot/assets/bake/ground_b',['sand','water','rock'],512)

import os
if os.path.exists('godot/assets/sprites2d/snow/grass.png'):
    os.makedirs('godot/assets/bake/snow',exist_ok=True);S='godot/assets/sprites2d/snow/'
    pack('godot/assets/bake/snow/ground_a',['grass','flower','forest','path','dry'],800,S)
    pack('godot/assets/bake/snow/ground_b',['sand','water','rock','ice'],400,S)
if os.path.exists('godot/assets/sprites2d/shore/grass.png'):
    os.makedirs('godot/assets/bake/shore',exist_ok=True);S='godot/assets/sprites2d/shore/'
    pack('godot/assets/bake/shore/ground_a',['grass','flower','forest','path','dry'],800,S)
    pack('godot/assets/bake/shore/ground_b',['sand','water','rock'],400,S)

if os.path.exists('godot/assets/sprites2d/atoll/rock.png'):
    os.makedirs('godot/assets/bake/atoll',exist_ok=True);S='godot/assets/sprites2d/atoll/'
    pack('godot/assets/bake/atoll/ground_a',['grass','flower','forest','path','dry'],800,S)
    pack('godot/assets/bake/atoll/ground_b',['sand','water','rock'],400,S)
