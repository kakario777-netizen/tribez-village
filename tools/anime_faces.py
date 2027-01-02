# 일본 애니풍 인물 얼굴 (128px, 밑그림 없이 글 설명만) + 주민 4번 다시 (머리 비율을 1~3번에 맞춤)
import json,sys
VER=sys.argv[1];ONLY=sys.argv[2:];T=[]
A=", japanese anime style, JRPG visual novel character portrait, large beautiful shiny anime eyes with layered irises and highlights, tiny simple nose, small mouth, glossy hair with highlights, close-up of head and shoulders, big head filling the picture, front view facing the viewer, soft cel shading, thin dark brown outline, warm colors, pixel art, plain flat sky blue background, no text, no frame"
Y="adult about twenty years old, delicate slim face with small pointed chin, long eyelashes, slender neck, gentle smile, "
NEG="western cartoon, american cartoon, realistic nose, thick lips, big nose, square jaw, heavy makeup, ugly, angry, side view, looking away, text, frame, border, white outline, sticker"
D={'girl':Y+"beautiful gentle young woman, long orange hair in two loose braids over the shoulders, side swept bangs, green leaf headband with two big green leaves on one side, white shell necklace, brown leather tribal dress",
'explorer':Y+"handsome gentle young man, soft messy blond hair, round brass aviator goggles worn up on his hair, beige scarf, brown leather jacket",
'jamboa':"jolly friendly plump grandfather, tanned skin, fluffy grey beard and mustache, happy closed smiling eyes, straw hat with a red band and a flower, white bead necklace, red floral vest",
'shaman':"kind wise elderly grandmother about seventy, soft smile wrinkles beside the eyes and mouth, gentle half closed smiling eyes, white hair in a high round bun with red and yellow feathers and one yellow flower, turquoise earrings and bead necklace, purple shawl",
'hermit':"wise gentle elderly grandfather, soft smiling eyes, fluffy long white beard and thick white eyebrows, dark green hood over his head, a small cute round brown owl sitting on his shoulder, front view",
'singer':"adorable teenage girl singer, short navy blue bob hair with straight bangs, white snowflake hair pin, turquoise earrings, light blue winter coat with white fur collar, sweet smile",
'child':"adorable cheerful little boy, short messy light brown hair, red knitted beanie with a white pompom, red scarf, brown winter coat, big curious eyes, happy open smile, front view",
'father':"handsome kind man in his thirties, short brown hair, very short neat brown beard, dark blue ship captain hat with a green leaf badge, dark blue coat with golden buttons, warm confident smile",
'mother':"beautiful gentle woman in her early thirties, long wavy orange hair, small green leaf hair clip, cream knitted scarf, teal green winter coat, warm motherly smile",
'merchant':"cheerful friendly charming desert merchant young man, tan skin, round gentle smiling eyes, soft eyebrows, small thin curled black mustache, orange and cream striped turban with a teal gem, golden earring, purple scarf, warm open smile, front view",
'danbi':"beautiful bold confident desert woman in her thirties, tan skin, long dark braid over one shoulder, teal head scarf with small golden coins, golden round earrings, orange vest, bright cheerful smile",
'robot':"cute small round robot mascot, not human, turquoise metal round head with golden rivets, black glass face screen with two round glowing cyan eyes and a tiny glowing smile, small antenna with a red ball, golden bolt ears, turquoise metal body",
'duri':"gentle giant shy young caveman, broad round shoulders, round soft chubby cheeks, warm tan skin, big kind shy puppy eyes, messy fluffy dark brown hair covering his eyebrows, a small white shell hair clip, brown fur tunic with a rope, bashful small smile, blushing cheeks",
'guardian':"adorable gentle elephant mascot, not human, carved warm sandstone skin, very big round ears with turquoise inside, short curled trunk, tiny cream tusks, golden forehead ornament with a glowing cyan round gem, kind big shiny eyes, rosy cheeks"}
for n,d in D.items():
    if ONLY and n not in ONLY: continue
    for sd in((7,77,500,21,1500,31) if n in('girl','explorer') else (7,77,500)):
        T.append({'name':f'{VER}{n}_{sd}','path':'/create-image-pixflux','body':{'description':d+A,'negative_description':NEG,'image_size':{'width':128,'height':128},'outline':'selective outline','shading':'detailed shading','detail':'highly detailed','no_background':False,'seed':sd}})
if not ONLY or 'f2' in ONLY:
    CS='beautiful cute anime chibi pixel art character, cozy stone age village game, about 3 heads tall, slim graceful body, very big round head, pretty delicate face with big sparkling eyes and long lashes and a gentle smile, neat shiny layered hair, detailed nice clothes, warm saturated colors, soft clean shading, clean dark brown outline, no background. '
    for i,h in enumerate(('long voluminous wavy black hair down to the chest, a pink flower at the side of the head','thick fluffy shoulder length black hair with bangs, two small low side buns, a pink flower','big voluminous black hair with bangs tied in a long side ponytail over the shoulder with a pink flower')):
        T.append({'name':f'{VER}c_f2{"abc"[i]}','path':'/create-character-v3','body':{'description':CS+'pretty cheerful young cavewoman villager, warm brown skin, '+h+', orange and cream striped fur dress with a belt, wooden bracelets, leather sandals','n_directions':8,'image_size':{'width':96,'height':96},'view':'low top-down'}})
json.dump({'tasks':T},open('pixellab/job.json','w'));print(len(T))
