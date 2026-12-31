# 섬 지도 그림 넣기 (고른 것)
import glob
from PIL import Image
L={'ancients':'is1_ancients_77','marble_fjord':'is1_marble_fjord_500','mystery_shore':'is1_mystery_shore_500','ancestors_atoll':'is1_ancestors_atoll_77','murlod_island':'is1_murlod_island_77','alien_shore':'is1_alien_shore_77','piedmont_lands':'is1_piedmont_lands_77','farmers_bay':'is1_farmers_bay_77','fishermans_cove':'is1_fishermans_cove_77'}
for n,v in L.items():
    a=Image.open(glob.glob(f'pixellab/out/{v}/*.png')[0]).convert('RGBA');a.crop(a.getbbox()).save(f'godot/assets/sprites2d/islands/{n}.png');print(n,a.getbbox())
