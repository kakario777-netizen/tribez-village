# 바닥을 채우는 작은 그림들 주문 (풀 더미·클로버·흙자리·잔돌·둔덕·낙엽)
import json,sys
V=sys.argv[1];T=[]
S=", game sprite, cute hand painted pixel art, soft light from the upper left, warm natural colors, no soil, no ground tile, no base, floating alone on transparent background"
L=[('tuft',48,32,6,"a few short wide grass blades, small grass tuft like a little green crown, fresh yellowish green blades with light tips"),
('wide',80,40,5,"wide low row of short leafy grass blades and small leaves, meadow grass clump, fresh yellowish green with light tips and dark green gaps"),
('weed',64,40,4,"small low ground plant with broad rounded leaves spreading sideways, plantain weed rosette, fresh green"),
('clover',80,40,3,"low spread of small round clover leaves, irregular loose edges, yellowish green with darker gaps"),
('stones',48,32,4,"three small smooth rounded pebbles of different sizes lying close together, warm beige and light grey"),
('daisy',48,32,3,"few tiny white daisies with yellow centers on short green stems with small leaves"),
('mud',96,48,4,"flat puddle shaped stain of dry light brown earth with crumbly irregular edges and a few darker crumbs, seen from above, very flat")]
for n,w,h,c,d in L:
    for i in range(c):
        T.append({'name':f'{V}{n}_{i+1}','path':'/create-image-pixflux','body':{'description':d+S,'negative_description':'isometric tile, soil block, dirt base, rocks under plant, black outline, text, frame, border, square tile, block, cliff, person, flower pot, tree','image_size':{'width':w,'height':h},'outline':'lineless','shading':'detailed shading','detail':'highly detailed','no_background':True,'seed':11+i*37}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
