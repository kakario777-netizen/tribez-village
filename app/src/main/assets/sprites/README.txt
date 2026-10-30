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
