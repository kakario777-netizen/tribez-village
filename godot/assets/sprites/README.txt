여기에 PNG 그림을 넣으면 게임 안 임시 도형 대신 자동으로 쓰입니다.

buildings/<건물id>_<레벨>.png   예) buildings/hut_1.png, buildings/hut_2.png
buildings/<건물id>.png          레벨 구분 없이 하나만 쓸 때
buildings/<건물id>_build.png    건설 중 모습
obstacles/<장애물id>.png         tree, apple_tree, big_tree, stump, bush, grass, berry_bush, stone, big_stone
villager.png                     걸어다니는 주민

건물id: main, hut, nice_hut, patch, forester, ancient_bar, warehouse, cauldron, cafeteria ...
(app/src/main/assets/data/buildings.json 의 id)

그림 기준점: 바닥(마름모) 아래 꼭짓점 쪽 가운데. 그림의 가로 폭 = 바닥 마름모 폭.
배경은 투명하게.

출처 (모두 무료·CC0)
- KayKit Medieval Hexagon / City Builder / Halloween / Character Pack Adventures (Kay Lousberg, CC0) — 바위·나무·구름·일부 건물 조각·주민
- Kenney Pirate Kit 상자 (Kenney, CC0, pmndrs/market-assets 경유) — obstacles/chest*.png
- Kenney Nature Kit (CC0) — 사과나무·활엽수·큰 나무·덤불·산딸기 덤불·치울 풀숲·작물(수박·호박·옥수수·밀)·모닥불·금맥 바위
- Kenney Survival Kit (CC0) — 머로드 오두막 천막·화덕
- OpenGameArt 'Rooster (Animated)' by Čestmír Dammer (CC0) — 자이언트 닭 둥지의 수탉, 둥지 둘레를 걷는 자이언트 닭(pets/)
- Quaternius Ultimate Fantasy RTS (CC0) '첫 시대' 나무 건물 — 오두막·멋진 오두막·집·본관·창고·주점·나무꾼·채석장·식당·금맥
- Quaternius Cute Animated Monsters 'GreenDemon' (CC0) — 머로드
- 바닥 질감: OpenGameArt 'Hand Painted Grass' (CC0) → 풀·꽃풀·숲바닥, 'Simple Seamless tiles of dirt and sand' (CC0) → 모래·흙길
- 그 밖에 tools/render3d/prim.py 로 만든 임시 그림(오두막·머로드·닭 둥지 등)은 맞는 무료 에셋을 찾으면 교체 예정

[사용자 제작 그림 (GPT 이미지 생성)]
건물(오두막·좋은 오두막·큰집·족장의 집·창고·나무꾼 집·고대 술집·채석장·구내식당·밭), 나무·사과나무·큰 나무·덤불·산딸기 덤불,
바닥 질감(풀밭·꽃밭·숲·모래·물), 자원·경험치 아이콘, items/ 아이템 아이콘, portraits/ 초상 — 사용자가 직접 만들어 제공. tools/import_art.py 로 정리.

[2026-12-24] sprites2d/buildings 의 주점·닭 둥지·식당·주술사 상점·교역소·돼지 농장·채석장·창고·제재소·극장·밭, obstacles 의 cave·jamboa_house,
deco 의 banner·lamp·seat·garden·butterfly·bird 는 직접 만든 입체 밑그림(tools/iso_guide)으로 PixelLab 에서 뽑은 그림 (tools/import_pixellab_buildings.py)

[화풍 통일] 건물·나무·덤불·꽃·돌·동굴·장식은 모두 PixelLab 으로 새로 뽑은 그림.
건물(본부·오두막·좋은 오두막·집·나무집·공사장 포함)은 tools/iso_guide 의 입체 밑그림으로 바닥·각도를 고정.
바닥(풀·꽃밭·숲·흙길)도 PixelLab. 넣기: python3 tools/import_ground.py (모래·물은 기존 그림)
땅에 고정된 구조물(비행기·무너진 집·머로드 오두막·상자·팻말·다리)도 PixelLab. 밑그림 tools/iso_guide/fixed.py, 넣기 tools/import_style_pass.py
게임에 넣기: python3 tools/import_style_pass.py (새 그림을 다듬지 않고 여백만 잘라 넣음. 나뭇잎 초록만 조금 눌러 풀밭과 맞춤)
- sprites2d/faces (인물 얼굴 4명): PixelLab 생성, tools/import_faces.py 로 변환
- sprites2d/terrain/stake_1~3 (경계 말뚝): PixelLab 생성
- sprites2d/buildings/flowerbed·small_bed (화단), deco/chopblock (장작 받침): PixelLab 생성

인물 얼굴(sprites2d/faces) 5명: PixelLab 글 설명만으로 생성(바탕 그림 없음), tools/import_faces.py 로 둥글게 자름

[눈꽃 섬] sprites2d/snow: 1섬 그림에 눈을 얹은 밑그림(tools/snow_job.py)으로 PixelLab 에서 다시 뽑음. 넣기 tools/import_snow.py (고른 것 tools/snow_pick.py), 바닥 묶음 tools/pack_ground.py, 지도 tools/make_island2.py → tools/godot_bake.py snow
[6장] 가락 얼굴(faces/singer), 가락의 집(obstacles/music_house·music_ruin), 물건(items/find_mitten·music_sheet·bone_flute): PixelLab. 집 밑그림 tools/iso_guide/story.py, 넣기 tools/import_ch6.py → import_snow.py
[7장] 비행선 선착장(buildings/zeppelin_harbor_1·2, snow 포함), 비행선(deco/airship), 머로드 얼음집(obstacles/igloo), 송이 얼굴(faces/child), 물건(items/find_sled·pot): PixelLab. 밑그림 tools/iso_guide/story.py, 넣기 tools/import_ch7.py → import_snow.py
[8장] 얼음에 갇힌 배(obstacles/ice_ship), 털북숭이(obstacles/yeti_*), 물건(receiver·newspaper·cabin_key·warm_stone·logbook·note): PixelLab. 넣기 tools/import_ch8.py
[9장] 대리석 채굴장 1~4, 극장 2~4, 선착장 3(모두 눈 버전 포함), 하얀 돌더미(obstacles/marble_rock_1·2), 하얀 스톤헨지(obstacles/stonehenge2), 대리석 아이콘(ui/icon_marble), 물건(pickaxe·little_idol): PixelLab. 밑그림 tools/iso_guide/story.py, 넣기 tools/import_ch9.py → import_snow.py
[10·11장] 우상(idol_broken·mended·awake), 천막, 무너진 바위, 잎새호, 우상의 눈·푸른 결정, 아빠·엄마 얼굴: PixelLab. 밑그림 tools/iso_guide/story.py, 주문 tools/story_job.py, 넣기 tools/import_ch10.py·import_faces.py
[소비 아이템] items/hourglass·food_pack·wood_pack·stone_pack·feast_drum·gift: PixelLab. 주문 tools/story_job.py, 넣기 tools/import_items.py
[안개 해안] sprites2d/shore 땅·야자나무·붉은 바위: PixelLab. 주문 tools/shore_job.py, 넣기 tools/import_shore.py → pack_ground.py, 지도 tools/make_island3.py → godot_bake.py shore
[12·13장] 시골집 1~4(buildings/cottage), 모래 유적·모래집 1~4(obstacles/sand_ruin·sand_house), 호랑이(obstacles/tiger_*), 상인 얼굴, 물건(paw_print·old_bell·shovel·slate): PixelLab. 밑그림 tools/iso_guide/story.py, 주문 tools/story_job.py, 넣기 tools/import_ch12.py·import_faces.py
[14·15장] 별배(obstacles/star_ship), 안개 구멍(mist_vent), 상인 천막·무너진 집·보라 지붕 집(merchant_*), 모래 채취장·대리석 다듬는 집 1~4(buildings/sand_pit·marble_shop), 또또·단비 얼굴, 아이콘(sand·cut_marble), 물건(star_button·star_cell·bead·rag_doll·half_plan): PixelLab. 밑그림 tools/iso_guide/story.py, 주문 tools/story_job.py, 넣기 tools/import_ch14.py·import_faces.py
[16·17장] 돌지기 1~4(obstacles/guardian_*)와 얼굴, 큰 저택·호텔 1~4, 우체국, 본관 6~8, 물건(envelope·parcel·pearl·water_orb), 길·넓은 길(buildings/road_*·wide_road_*), 편집 단추 그림, 오로라·교수 얼굴(스무 살): PixelLab. 밑그림 tools/iso_guide/story.py, 주문 tools/story_job.py, 넣기 tools/import_ch16.py·import_faces.py

- UI 부품(단추·창·칸·막대·스위치, ui2/)과 아이콘(qicon/, items/): GPT 이미지로 만든 판을 잘라 씀 (tools/import_uikit.py, tools/cut_icons.py)
- 섬 지도의 섬(islands/): 같은 섬 틀 밑그림(tools/island_frame.py)을 주고 픽셀랩으로 뽑음
- 산호고리 섬(atoll/, 다리·돌고래 석상·두리의 집): 픽셀랩 (tools/atoll_job.py, tools/story_job.py → import_atoll.py, import_ch18.py)
