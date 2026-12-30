# 바닥을 채우는 작은 그림들 주문 (풀 더미·클로버·흙자리·잔돌·둔덕·낙엽)
import json,sys
V=sys.argv[1];T=[]
S=", hand painted cute pixel art, cozy stone age village builder game, seen from above at an isometric angle, soft light from the upper left, warm natural colors, no outline, no shadow under it, isolated on transparent background"
L=[('tuft',64,48,4,"small low clump of short leafy meadow grass, many pointed grass blades fanning out, medium yellowish green #7ba63c with lighter tips and darker base"),
('tall',64,64,3,"clump of taller wild meadow grass with long curved blades, fresh green with yellowish tips, a few thin seed heads"),
('clover',80,48,3,"flat low patch of small round clover leaves spread on the ground, irregular loose edges, medium green #6f9c3a with lighter leaves"),
('carpet',128,72,4,"wide flat irregular patch of thick short lawn grass made of hundreds of tiny grass blades, ragged loose edges fading out, medium green #75a239, flat on the ground"),
('dirt',128,72,4,"flat irregular patch of bare light brown earth where the lawn is worn out, tiny pebbles and small cracks, ragged edges with short green grass blades growing over it, flat on the ground"),
('pebble',64,40,3,"three to five small smooth grey beige pebbles lying in short green grass blades"),
('mound',144,80,4,"low gentle rounded grassy hillock, small soft bump of lawn covered with short grass, bright yellowish green lit top left side, darker green lower right side, ragged grass edges at the bottom"),
('leaves',64,40,2,"a few small fallen leaves, yellow and orange and green, scattered loosely flat on the ground")]
for n,w,h,c,d in L:
    for i in range(c):
        T.append({'name':f'{V}{n}_{i+1}','path':'/create-image-pixflux','body':{'description':d+S,'negative_description':'black outline, text, frame, border, square tile, block, cliff, person, flower pot, tree','image_size':{'width':w,'height':h},'outline':'lineless','shading':'detailed shading','detail':'highly detailed','no_background':True,'seed':11+i*37}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
