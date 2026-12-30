# 눈 섬·안개 해안 바닥을 채우는 작은 그림들 주문
import json,sys
V=sys.argv[1];T=[]
S=", game sprite, cute hand painted pixel art, soft light from the upper left, flat low object lying on the ground, no ground tile, no base, floating alone on transparent background"
L=[('sn_drift',80,32,4,"small low smooth snow drift, a soft curved ridge of white snow shaped by wind, white lit top and pale blue shaded side"),
('sn_lump',48,32,4,"few small rounded lumps of white snow lying together, pale blue shading"),
('sn_ice',56,32,3,"few small flat shards of light blue ice with white shine"),
('sn_grass',48,40,4,"small tuft of dry pale straw colored grass blades with white snow on the tips"),
('sn_stone',48,32,3,"three small grey blue pebbles with little white snow caps"),
('sn_twig',56,32,2,"small bare brown twig with a few red berries and a bit of snow"),
('sa_ripple',96,32,4,"low soft wind ripples of golden beach sand, three curved parallel small sand ridges, light sandy top and warm tan shaded side"),
('sa_dune',80,32,3,"small low smooth mound of golden sand, light top and warm tan shaded side"),
('sa_shell',40,32,4,"two small seashells, a cream spiral shell and a pink scallop shell"),
('sa_star',32,32,2,"one small orange starfish"),
('sa_wood',64,32,3,"small piece of pale weathered driftwood branch"),
('sa_grass',56,40,4,"small tuft of dry beach grass, thin curved olive and straw yellow blades"),
('sa_stone',48,32,3,"three small smooth sandstone pebbles, warm tan and cream"),
('sa_cact',40,40,2,"tiny round green desert succulent plant with a small pink flower")]
for n,w,h,c,d in L:
    for i in range(c):
        T.append({'name':f'{V}{n}_{i+1}','path':'/create-image-pixflux','body':{'description':d+S,'negative_description':'isometric tile, soil block, square, black outline, text, frame, border, person, tree, water, shadow','image_size':{'width':w,'height':h},'outline':'lineless','shading':'detailed shading','detail':'highly detailed','no_background':True,'seed':23+i*41}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
