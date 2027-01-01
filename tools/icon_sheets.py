# 픽셀·얇은 선 아이콘을 깃털(items/feather) 그림체로 다시 그리려고, 원본을 5x5 판으로 모음 → pixellab/iconref/sheet_N.png + sheets.json
import glob,os,json
from PIL import Image
G='godot/assets/sprites2d/';U='godot/assets/sprites/ui/'
def first(d,i):
    for p in(f'{G}{d}/{i}.png',f'{G}{d}/{i}_1.png',f'{G}shore/{i}.png',f'{G}shore/{i}_1.png',f'{G}snow/{i}.png',f'{G}snow/{i}_1.png'):
        if os.path.exists(p): return p
L=[(n,U+n+'.png') for n in('icon_marble','icon_cut_marble','icon_cut_stone','icon_sand','icon_lumber')]
L+=[(os.path.basename(f)[:-4],f) for f in sorted(glob.glob(G+'items/find_*.png'))]+[(n,f'{G}items/{n}.png') for n in('gift','food_pack','hourglass','stone_pack','wood_pack','feast_drum')]
B='main hut nice_hut house cottage cozy_house mansion hotel patch ancient_bar cafeteria bathhouse forester lumber_mill quarry stone_mill marble_pit marble_shop sand_pit pig_farm chicken_lair warehouse trading_post school altar cauldron shaman_shop theater post_office zeppelin_harbor bench bloom_tree bonfire brazier column flowerbed idol pretty_bush torch'.split()
O='tree big_tree apple_tree bush berry_bush stump stone big_stone marble_rock gold_vein rockslide snowdrift igloo cave chest airplane captain_tent guardian_1 hermit_hut ice_ship idol_broken jamboa_ruin leaf_ship merchant_tent mist_vent murlod murlod_hut music_house raft sand_house_3 star_ship stonehenge tiger yeti'.split()
for i in B: L.append(('q_'+i,(G+'buildings/patch_empty.png') if i=='patch' else first('buildings',i)))
for i in O: L.append(('q_'+i,first('obstacles',i)))
bad=[n for n,p in L if p is None];print('없음',bad);L=[x for x in L if x[1]]
os.makedirs('pixellab/iconref',exist_ok=True);C=256;K=7
L=L[25:]      # 앞의 25개는 첫 판에서 끝남
NEW=['set_sound','set_cheat','set_music','set_voice','set_sfx','set_wave','set_light','set_screen','set_far','set_text','set_time','set_gift','set_level','set_new','set_update','set_back']
L+=[(n,None) for n in NEW]
S=[]
for k in range(0,len(L),49):
    part=L[k:k+49];im=Image.new('RGB',(C*K,C*(K+1)),(255,255,255))
    for i,(n,p) in enumerate(part):
        if p is None: continue
        a=Image.open(p).convert('RGBA');a=a.crop(a.getbbox());r=212/max(a.size);a=a.resize((round(a.width*r),round(a.height*r)),0 if r>=2 else 3)
        im.paste(a,(i%K*C+(C-a.width)//2,i//K*C+C+(C-a.height)//2),a)
    for i,n in enumerate(['items/feather','items/torch','items/pot','items/basket','ui2/tab_house','items/fish','items/crop_pumpkin']):      # 맨 윗줄 = 그림체 본보기
        a=Image.open(G+n+'.png').convert('RGBA');a=a.crop(a.getbbox());r=212/max(a.size);a=a.resize((round(a.width*r),round(a.height*r)),3);im.paste(a,(i*C+(C-a.width)//2,(C-a.height)//2),a)
    im.save(f'pixellab/iconref/c{k//49+1}.png');S.append([n for n,_ in part])
json.dump(S,open('pixellab/iconref/sheets_b.json','w'));print(len(L),[len(x) for x in S])
for k,x in enumerate(S,1):
    print(k);[print('  Row',r//7+2,', '.join(n.replace('q_','').replace('find_','').replace('_',' ') for n in x[r:r+7])) for r in range(0,len(x),7)]
# UI 부품 본보기
st=Image.new('RGB',(1040,620),(255,255,255));y=0
for f,x,y,w in((G+'ui2/status_frame.png',20,20,632),(G+'ui2/res_wood.png',20,260,404),(U+'slot.png',700,20,256),('godot/assets/sprites/ui/btn_teal.png',700,300,256),(G+'items/feather.png',470,260,190)):
    a=Image.open(f).convert('RGBA');a=a.resize((w,round(a.height*w/a.width)),3);st.paste(a,(x,y),a)
st.save('pixellab/iconref/uistyle.png')
