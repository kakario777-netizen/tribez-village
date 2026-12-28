# 스토리 그림 주문서 만들기: python3 tools/story_job.py <밑그림 폴더> [이름 ...]  → pixellab/job.json
import sys,json,base64,io
from PIL import Image
G=sys.argv[1];ONLY=sys.argv[2:]
HEAD='cute cartoon pixel art for a cozy stone age village builder game, '
TAIL=', true isometric 2:1 view, detailed pixel shading, light from the top-left, thin dark brown outline, bright warm natural colors, transparent background, no cast shadow, no text'
SAND=', standing on a flat diamond-shaped sandy ground tile with small grass patches'
SM='stonecutter workshop with grey stone block walls and a blue-grey slate shingle gable roof with red zigzag band, stone hammer and chisel sign on the roof, big cream limestone block on log rollers in the yard, neat stacks of square cream stone blocks'
PF='pig farm with brown shingle barn roof, wooden pig face sign, cute pink pigs in a muddy pen, log fence, yellow feeding trough'
BH='stone age bathhouse, log cabin with turquoise shingle gable roof and red zigzag band, round hot spring pool with turquoise water and rounded stone rim, bamboo water pipe, towels on a line'
CH='cozy log cottage with dusty plum shingle gable roof and red zigzag band, round stone foundation, big stone chimney, round glowing window with a flower box, wooden door, clay jar'
D={'stone_mill_1':SM,'stone_mill_2':SM+', wooden tripod crane lifting a stone block','stone_mill_3':SM+', wooden tripod crane, carved cream stone columns','stone_mill_4':SM+', wooden tripod crane, carved stone column, painted tribal totem pole, colorful feathers, golden round emblem, torch lamp',
 'pig_farm_2':PF+', straw bales, basket of oranges','pig_farm_3':PF+', straw bales, small stone water well with thatched top, painted tribal totem pole','pig_farm_4':PF+', straw bales, small stone water well with thatched top, painted tribal totem pole, golden sun rays around the pig sign, colorful feathers, torch lamps',
 'bathhouse_1':BH,'bathhouse_2':BH+', round wooden bathtub','bathhouse_3':BH+', round wooden bathtub, small rock waterfall, painted tribal totem pole','bathhouse_4':BH+', round wooden bathtub, small rock waterfall, painted tribal totem pole, big golden seashell sign on the roof, colorful feathers, torch lamps',
 'school':'stone age school, log house with blue shingle gable roof and red zigzag band, small bell tower with a golden bell, slate chalkboard with simple shapes, rows of log benches, painted tribal totem pole, clay jar',
 'cozy_house_1':CH,'cozy_house_2':CH+', log bench, firewood','cozy_house_3':CH+', log bench, small porch roof over the door, attic dormer window','cozy_house_4':CH+', porch roof with flowers, attic dormer window, red heart emblem, painted tribal totem pole, colorful feathers, torch lamp',
 'altar':'wedding altar, round stepped grey stone platform, arch covered with pink white and red flowers, small stone pedestal with a red heart, two torch lamps, flower bushes',
 'hermit_hut':'hermit hut made from a giant hollow tree stump with thick bark and roots, round green palm leaf roof, arched door, round glowing window, brown owl on a wooden perch, black cooking pot, red mushrooms, clay jars',
 'stonehenge_ruin':'ruined ancient stone circle, weathered grey beige megaliths, some standing and some fallen and broken, overgrown with grass and bushes','stonehenge':'restored ancient stone circle, five megalith stone gates in a ring with small glowing cyan runes, round stone altar with a glowing cyan crystal in the center, two torches',
 'raft_ruin':'broken wooden log raft, loose scattered logs, snapped mast, torn cream sail cloth, coil of rope','raft':'big wooden log raft with rope lashings, cream sail with a red stripe and orange sun emblem, small thatched cabin, wooden crates, clay jar, steering oar, lantern',
 'column':'decorative carved cream stone column with red and teal painted band','idol':'small grey stone tribal idol statue with a big carved face, glowing yellow eyes, colorful feathers on top','brazier':'stone fire bowl brazier with a red band on three wooden legs, burning orange flames','bloom_tree':'round blooming tree with layered pointed green leaves and many pink and white blossoms, brown trunk'}
NOFLOOR={'raft_ruin','raft','column','idol','brazier','bloom_tree'}
SZ={'altar':(256,256),'hermit_hut':(256,304),'column':(128,192),'idol':(128,192),'brazier':(128,192),'bloom_tree':(160,200)}
I={'cut_stone':'two neat stacked square cream limestone blocks with smooth chiseled edges','hammer':'stone age sledgehammer with a grey stone head tied with rope to a wooden handle','juicy_fruit':'juicy round red-orange tropical fruit cut in half beside a whole one, green leaf','bamboo_pipe':'two short green bamboo pipes tied together with rope','clay_tablet':'clay writing tablet with simple carved picture symbols',
 'guitar':'small handmade wooden guitar with strings','maraca':'pair of colorful wooden maracas with red and yellow zigzag','drum':'small tribal hand drum with leather top and red zigzag','starfish':'cute orange starfish','herb':'bundle of green healing herbs with small white flowers tied with rope','medicine':'small round glass bottle with glowing green medicine and a cork','coal':'three shiny black lumps of coal',
 'shaman_mask':'old wooden tribal shaman mask with purple and white paint and small horns','glass_ball':'shiny blue glass crystal ball on a small wooden stand','blueprint':'old rolled parchment showing a drawing of a stone circle','transmitter':'old green military radio transmitter with antenna and dials','compass':'round brass compass with red needle','backpack':'brown leather explorer backpack with rolled blanket','propeller':'single two-blade wooden airplane propeller with red hub','canister':'olive green metal fuel canister with handle','flashlight':'yellow metal flashlight','spanner':'grey steel spanner wrench'}
T=[]
for n,d in D.items():
    if ONLY and n not in ONLY: continue
    w,h=SZ.get(n) or ((256,304) if n.startswith('cozy') else (384,384));g=Image.open(f'{G}/{n}.png').convert('RGBA').resize((w,h),Image.LANCZOS);b=io.BytesIO();g.save(b,'PNG')
    T.append({'name':'s1_'+n,'path':'/map-objects','body':{'description':HEAD+d+('' if n in NOFLOOR else SAND)+TAIL,'image_size':{'width':w,'height':h},'view':'high top-down','outline':'selective outline','shading':'detailed shading','detail':'high detail','init_image':{'type':'base64','base64':base64.b64encode(b.getvalue()).decode()},'init_image_strength':250}})
for n,d in I.items():
    if ONLY and n not in ONLY: continue
    T.append({'name':'s1_i_'+n,'path':'/map-objects','body':{'description':'cute cartoon pixel art game item icon, '+d+', thick dark brown outline, bright warm colors, light from top-left, centered, single object, transparent background, no text, no ground, no shadow','image_size':{'width':96,'height':96},'view':'side','outline':'single color outline','shading':'medium shading','detail':'medium detail'}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T),'장')
