# 섬 지도에 띄울 섬 그림 주문
import json,sys
V=sys.argv[1];T=[]
S=", one small complete island seen from above at an isometric angle like a game world map icon, sandy or rocky shore all around, cute hand painted cozy pixel art, bright warm colors, soft light from the upper left, thin dark brown outline, centered, whole island visible, isolated on transparent background, no sea, no water around, no text"
D={'ancients':"round green tropical jungle island with leafy trees, one straw roof tribal hut and small grey standing stones",
'marble_fjord':"round snow covered island with a white snowy mountain peak, snowy pine trees and one small hut with snow on the roof",
'mystery_shore':"golden desert sand island with palm trees, a small oasis pond and one striped orange merchant tent",
'ancestors_atoll':"ring shaped coral atoll island with a bright turquoise lagoon in the middle, pink and orange corals, white sand and few palm trees",
'murlod_island':"dark green swamp island with mossy rocks, giant mushrooms and little mud huts with horns",
'alien_shore':"purple rocky island with a glowing blue crater and big cyan crystals, fallen star",
'piedmont_lands':"tall green terraced hill island with a high mountain whose top is wrapped in a white cloud ring, small waterfall",
'farmers_bay':"flat golden wheat field island with neat farm rows, a red barn and a windmill",
'fishermans_cove':"rocky cove island with a small wooden pier, fishing hut, a red and white lighthouse"}
for n,d in D.items():
    for sd in(7,77,500):
        T.append({'name':f'{V}{n}_{sd}','path':'/create-image-pixflux','body':{'description':d+S,'negative_description':'sea, water background, square tile, frame, text, person, blurry','image_size':{'width':144,'height':128},'outline':'selective outline','shading':'detailed shading','detail':'highly detailed','no_background':True,'seed':sd}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
