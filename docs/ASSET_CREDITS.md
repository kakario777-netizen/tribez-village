# 그림 출처

게임 안 그림(건물·주민·나무·돌·바위·구름)은 아래 **CC0(퍼블릭 도메인)** 3D 모델을 가져와 직접 가공해서 2D 그림으로 렌더한 것입니다.
원작(The Tribez) 그림은 쓰지 않습니다.

| 묶음 | 만든 사람 | 라이선스 | 쓰는 곳 |
|---|---|---|---|
| KayKit Adventurers Character Pack 1.0 | Kay Lousberg (kaylousberg.com) | CC0 1.0 | 주민 4종 (Barbarian, Rogue) |
| KayKit Medieval Hexagon Pack 1.0 | Kay Lousberg | CC0 1.0 | 집·창고·주점·나무꾼·본관·건설 중, 침엽수, 돌, 바위, 구름, 소품 |
| KayKit Halloween Bits 1.0 | Kay Lousberg | CC0 1.0 | 단풍 침엽수 |

받은 곳: github.com/KayKit-Game-Assets (각 저장소의 LICENSE.txt 에 CC0 명시)

## 가공한 내용
- 팔레트 다시 칠함: 주황 지붕 → 짚·흙기와 색, 회색 돌 → 따뜻한 흙돌, 주민 옷 → 가죽·털옷 색, 피부·머리색 변경
- 무기·방패·망토 떼어 냄, 원작 시점(2:1 아이소메트릭)으로 렌더
- 여러 모델을 섞어 레벨별 건물 구성(통·상자·자루·깃발 등 추가), 텃밭 작물·활엽수·덤불·열매는 직접 만든 도형
- 재질별 패턴 셰이더(무광): 나무 판자(이음새·판마다 색·결), 나무껍질 세로 골, 초가 짚단 층, 흙기와 엇갈린 줄, 돌 얼룩·금, 회벽, 흙밭 고랑, 잎 뭉치, 머리카락 가닥·윤기, 털가죽, 가죽옷
- 렌더 후 짙은 테두리, 대비 보정

생성기: `tools/render3d/` (three.js + 크로미움으로 렌더)
