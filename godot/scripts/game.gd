extends Node
## 게임 상태·규칙. 자동 로드 이름: Game
## 예전 안드로이드판 GameState.kt 를 그대로 옮김 (자원·건설·업그레이드·딜·세금·장애물·퀘스트·레벨·저장)

signal message(text: String)
signal quest_done(qid: String)
signal level_up(lv: int)
signal building_added(uid: int)
signal building_moved(uid: int)
signal building_removed(uid: int)
signal reward_fx(x: float, y: float, r: Dictionary)   # 받은 자원이 그 자리에서 튀어오르는 효과
signal obstacle_removed(uid: int)
signal obstacle_changed(uid: int)
signal obstacle_added(uid: int)
signal world_reset()
signal areas_changed()
signal ship_sent(harbor: int)              # 비행선이 떠남
signal ship_landed(res: String, n: int)     # 다른 섬에서 온 비행선이 내림

const SPEEDS := [1, 10, 60, 600]
const SAVE_VERSION := 103
const SAVE_PATH := "user://save.json"
const SCENERY_UID := 1000000

var gold := 0
var food := 0
var wood := 0
var stone := 0
var lumber := 0
var cut_stone := 0
var marble := 0
var sand := 0
var cut_marble := 0
var bag := {}   # 소비 아이템 {id: 개수}
var drum_until := 0.0   # 잔치 북 효과가 끝나는 시각
var daily := {}   # 오늘의 부탁 {day, list: [{id, have, item, got}], bonus}
var stats: Dictionary = {}          # 업적용 누적 횟수 {키: 수}
var claimed: Dictionary = {}        # 업적 id → 받은 단계 수
var murlod_at := 0.0
var xp := 0
var level := 1
var clock := 0.0
var speed := 10
var next_uid := 1000

var buildings: Array = []          # {uid,type,x,y,level,state,jobStart,jobEnd,jobWorkers,dealId,taxAt}
var obstacles: Dictionary = {}     # uid → {uid,type,x,y,state,jobStart,jobEnd,jobWorkers}
var areas: Array = []              # Rect2i
var active_quests: Dictionary = {} # qid → Array[int] (순서 유지)
var quest_order: Array = []
var done_quests: Array = []
var seen_quests: Array = []
var allow_max_zoom := false        # 설정: 최대 확대 허용
var explore: Dictionary = {}       # 진행 중인 영토 탐험 {tid,uid,state,jobStart,jobEnd,jobDur,jobWorkers,arrived}
const EXPLORE_UID := 900000

var _bgrid := PackedInt32Array()
var _ogrid := PackedInt32Array()
var _b_by_uid: Dictionary = {}


func _ready() -> void:
	if not load_game():
		new_game()


# ================================================================ 섬 오가기
## 금화·레벨·가방·업적·끝낸 퀘스트·시계는 모든 섬이 같이 쓰고, 자원·건물·주민·땅은 섬마다 따로.
## 시계가 하나라서 떠나 있는 섬의 일도 계속 흘러가고, 돌아오면 다 돼 있음
var other_islands := {}            # 섬 id → 떠날 때 모습


func island_open(id: String) -> bool:
	var info := Data.island_info(id)
	if not bool(info.get("implemented", false)):
		return false
	var a := str(info.get("after", ""))
	return a == "" or a in done_quests


## 이 건물에 필요한 본관 레벨 (섬마다 다를 수 있음)
func req_main(def: Dictionary) -> int:
	return int(Data.island_info(Data.island).get("reqMain", {}).get(def["id"], def["reqMain"]))


## 이 섬에서 지을 수 있는 건물인지 (눈 섬: 텃밭 없음, 눈 덮인 그림이 있는 건물과 장식만)
func island_has(def: Dictionary) -> bool:
	if str(def.get("onlyOn", "")) != "" and str(def["onlyOn"]) != Data.island:
		return false
	return not Data.snowy or def["category"] == "decor" or Spr.snow_ready(def["id"], 1)


## 그 섬에서 지금 할 수 있는 퀘스트 수 (다른 섬에 할 일이 있는지 알려 줄 때)
func quests_on(id: String) -> int:
	if id == Data.island:
		return active_quests.size()
	if not island_open(id):
		return 0
	var c := 0
	for q in Data.quests:
		if str(q.get("island", Data.HOME)) != id or q["id"] in done_quests or level < int(q["minLevel"]):
			continue
		if q["after"].all(func(a): return str(a) in done_quests):
			c += 1
	return c


# ---------------------------------------------------------------- 비행선 (섬끼리 자원 보내기)
const SHIP_TIME := {"food": 6.0, "wood": 6.0, "stone": 6.0, "lumber": 12.0, "cut_stone": 12.0, "marble": 12.0, "sand": 12.0, "cut_marble": 12.0}   # 1개에 걸리는 시간. 원작(30초·1분)은 결제 유도용으로 느려서 1/5로 줄임
const SHIP_AMOUNTS := [50, 100, 200, 300]
var shipments: Array = []      # {from, to, res, n, start, at, b}


func free_ships(b: Dictionary) -> int:
	var c := int(b["level"])
	for s in shipments:
		if int(s["b"]) == int(b["uid"]) and clock < float(s["at"]):
			c -= 1
	return maxi(0, c)


func ship_block(b: Dictionary, to: String, res: String, n: int) -> String:
	if int(b["level"]) < 1 or b["state"] != "idle": return "작업 중"
	if to == Data.island or not island_open(to): return "갈 수 없는 섬이에요"
	if free_ships(b) < 1: return "비행선이 모두 나가 있어요"
	if amount(res) < n: return "부족: " + Data.fmt_res({res: n - amount(res)})
	return ""


func send_ship(b: Dictionary, to: String, res: String, n: int) -> bool:
	var why := ship_block(b, to, res, n)
	if why != "":
		Snd.play("error", -4.0); message.emit(why); return false
	pay({res: n})
	shipments.append({"from": Data.island, "to": to, "res": res, "n": n, "start": clock, "at": clock + n * float(SHIP_TIME[res]), "b": int(b["uid"])})
	_stat("send_" + res, n)
	_stat("send_%s>%s" % [res, to], n)      # 어느 섬으로 보냈는지도 셈
	Snd.play("ship_go")
	ship_sent.emit(int(b["uid"]))
	check_quests()
	save_game()
	return true


## 대리석이 온 뒤: 되살린 스톤헨지를 한 단계 더 올릴 수 있게 (의식 중만 아니면 바로 바꿈)
func _ready_henge() -> void:
	if active_quests.has("s_refit"):      # 얼음이 녹은 뒤: 갇힌 배를 고칠 수 있게
		for o in obstacles.values():
			if o["type"] == "ice_ship" and o["state"] != "work":
				o["type"] = "ice_ship_up"; o["state"] = "idle"; o.erase("done1")
				obstacle_changed.emit(int(o["uid"]))
	if not active_quests.has("h_henge"):
		return
	for o in obstacles.values():
		if o["type"] == "stonehenge" and o["state"] != "work":
			o["type"] = "stonehenge_up"; o["state"] = "idle"; o.erase("done1")
			obstacle_changed.emit(int(o["uid"]))


## 이 섬으로 온 비행선 내리기. 실어 온 짐은 창고보다 많아도 그대로 둠
func _land_ships() -> void:
	for s in shipments.duplicate():
		if str(s["to"]) != Data.island or clock < float(s["at"]):
			continue
		shipments.erase(s)
		var r := str(s["res"]); var n := int(s["n"])
		set(r, amount(r) + n)
		_stat("recv_%s_%s" % [Data.island, r], n)
		message.emit("비행선이 도착했어요! %s" % Data.fmt_res({r: n}))
		ship_landed.emit(r, n)
		Snd.play("ship_land")
		check_quests()


func quest_here(q: Dictionary) -> bool:
	return str(q.get("island", Data.HOME)) == Data.island


func go_island(id: String) -> bool:
	if id == Data.island or not island_open(id):
		return false
	_event("visit", id)
	other_islands[Data.island] = _island_state().duplicate(true)
	Data.load_island(id)
	if other_islands.has(id):
		var d: Dictionary = other_islands[id]
		other_islands.erase(id)
		_apply_island(d)
	else:
		_fresh_island()
	refresh_quests()
	save_game()
	return true


## 처음 밟는 섬: 처음 놓인 건물·나무와 배에 실어 온 자원으로 시작
func _fresh_island() -> void:
	stored = []
	buildings.clear(); obstacles.clear(); areas.clear(); _b_by_uid.clear(); explore = {}
	active_quests.clear(); quest_order.clear()
	var r: Dictionary = Data.start_res if Data.island == Data.HOME else Data.res(Data.island_info(Data.island).get("startRes", {}))
	food = int(r.get("food", 80)); wood = int(r.get("wood", 0))
	stone = int(r.get("stone", 0)); lumber = int(r.get("lumber", 0)); cut_stone = 0; marble = 0; sand = 0; cut_marble = 0
	areas.append(Data.start_frame)
	for b in Data.objects.get("buildings", []):
		var nb := _new_building(str(b[0]), int(b[1]), int(b[2]))
		nb["level"] = int(b[3])
		buildings.append(nb)
	for o in Data.objects.get("obstacles", []):
		if str(o[0]) in REMOVED_OBSTACLES:
			continue
		obstacles[int(o[3])] = _new_obstacle(int(o[3]), str(o[0]), int(o[1]), int(o[2]))
	npc_home = Vector2(-1, -1); prof_home = Vector2(-1, -1); _cleared_key = -1
	_rebuild_grid()
	_starter_decor()


# ================================================================ 계산 값
func bdef(b: Dictionary) -> Dictionary:
	return Data.building_defs[b["type"]]


func odef(o: Dictionary) -> Dictionary:
	return Data.obstacle_defs[o["type"]]


func main_level() -> int:
	for b in buildings:
		if b["type"] == "main":
			return int(b["level"])
	return 1


func population() -> int:
	var s := 0
	for b in buildings:
		if int(b["level"]) >= 1:
			s += int(bdef(b)["levels"][0]["villagers"])
	return s


func busy_workers() -> int:
	var s := 0
	for b in buildings:
		if b["state"] in ["construct", "upgrade", "deal"]:
			s += int(b["jobWorkers"])
	for o in obstacles.values():
		if o["state"] == "work":
			s += int(o["jobWorkers"])
	if not explore.is_empty():
		s += int(explore["jobWorkers"])
	return s


func free_workers() -> int:
	return population() - busy_workers()


func happiness() -> int:
	var s := 0
	for b in buildings:
		var lv := int(b["level"])
		var levels: Array = bdef(b)["levels"]
		if lv >= 1 and lv - 1 < levels.size():
			s += max(int(levels[lv - 1]["happiness"]), int(levels[0]["happiness"]))   # 올려도 처음 받은 행복은 그대로
	return s


## 행복 레벨(원작 표): 행복 점수가 쌓이면 오르고, 이 수만큼만 주민을 들일 수 있음. 표가 끝나면 마지막 간격으로 이어짐
func happy_at(lv: int) -> int:
	var i := lv - Data.happy_from
	var n: int = Data.happy_start.size()
	if i <= 0: return 0
	if i < n: return int(Data.happy_start[i])
	return int(Data.happy_start[n - 1]) + (int(Data.happy_start[n - 1]) - int(Data.happy_start[maxi(n - 2, 0)])) * (i - n + 1)


func happy_level() -> int:
	var h := happiness()
	var lv: int = Data.happy_from
	while h >= happy_at(lv + 1) and lv < 9999: lv += 1
	return lv


## 이 집을 지으려면 있어야 하는 행복 레벨 (충분하면 0). 집은 종류마다 3채까지(원작), 새 집이 나올 때마다 주민이 더 늘어남
## 행복 점수는 늘 건물 합계로 새로 셈: 묶이는 최대치가 없어서 하나 치우면 딱 그만큼만 줄고, 이미 있는 주민은 떠나지 않음
func happy_need(def: Dictionary) -> int:
	if def["category"] != "house": return 0
	if def["happinessExempt"] and count(str(def["id"])) < 3: return 0      # 처음 오두막 3채는 행복과 상관없이
	var need := population() + int(def["levels"][0]["villagers"])
	return need if happy_level() < need else 0


func capacity() -> int:
	var s := 0
	for b in buildings:
		if b["type"] == "warehouse" and int(b["level"]) >= 1:
			s += int(bdef(b)["levels"][int(b["level"]) - 1]["capacity"])
	return s


func amount(id: String) -> int:
	match id:
		"gold": return gold
		"food": return food
		"wood": return wood
		"stone": return stone
		"lumber": return lumber
		"cut_stone": return cut_stone
		"marble": return marble
		"sand": return sand
		"cut_marble": return cut_marble
		"xp": return xp
	return 0


## 그 레벨이 되는 데 필요한 누적 경험치. 표가 끝난 뒤에도 같은 규칙(필요량이 레벨마다 200만씩 늘어남)으로 끝없이 이어짐
func xp_at(lv: int) -> int:
	var n: int = Data.xp_start.size()
	if lv <= n: return int(Data.xp_start[maxi(lv, 1) - 1])
	var last := int(Data.xp_start[n - 1])
	var gap := last - int(Data.xp_start[n - 2])
	var k := lv - n
	return last + gap * k + 1000000 * k * (k + 1)


func xp_for_next() -> int:
	return xp_at(level + 1)


func xp_for_cur() -> int:
	return xp_at(level)


func count(type: String) -> int:
	var c := 0
	for b in buildings:
		if b["type"] == type:
			c += 1
	return c


## 보관함에 넣어 둔 것까지 센 수 (개수 제한은 이걸로 봄)
func owned(type: String) -> int:
	return count(type) + stored.filter(func(b): return b["type"] == type).size()


func max_count(def: Dictionary) -> int:
	var bm: Array = def["maxByMain"]
	if bm.size() > 0:
		return int(bm[min(main_level() - 1, bm.size() - 1)])
	return int(def["max"])


# ================================================================ 새 게임 / 숲
func new_game() -> void:
	other_islands = {}; shipments = []
	if Data.island != Data.HOME:
		Data.load_island(Data.HOME)
	done_quests.clear(); seen_quests.clear()
	clock = 0.0
	gold = int(Data.start_res.get("gold", 800))
	murlod_at = 0.0; stats = {}; claimed = {}; bag = {}; daily = {}; drum_until = 0.0
	xp = 0; level = 1
	next_uid = 1000
	_fresh_island()
	refresh_quests()
	world_reset.emit()


## 이 섬에서는 쓰지 않는 장애물 (뽑는 풀: 사용자 요청으로 뺌, 퀘스트는 덤불로도 채워짐)
const REMOVED_OBSTACLES := ["grass"]


func _new_building(type: String, x: int, y: int) -> Dictionary:
	var b := {"uid": next_uid, "type": type, "x": x, "y": y, "level": 0, "state": "idle",
		"jobStart": 0.0, "jobEnd": 0.0, "jobWorkers": 0, "dealId": "", "taxAt": 0.0}
	next_uid += 1
	return b


func _new_obstacle(uid: int, type: String, x: int, y: int) -> Dictionary:
	return {"uid": uid, "type": type, "x": x, "y": y, "state": "idle", "jobStart": 0.0, "jobEnd": 0.0, "jobWorkers": 0}


## 잠긴 땅의 숲 (미리 계산한 배치에서, 열린 땅에 있는 건 빼고)
func _add_scenery(old_boxes: Array = []) -> void:
	for o in Data.objects.get("obstacles", []):
		var uid := int(o[3])
		if obstacles.has(uid) or str(o[0]) in REMOVED_OBSTACLES:
			continue
		if is_unlocked(int(o[1]), int(o[2])):
			# 예전 저장에서 새로 내 땅에 들어온 칸이면 그 자리 나무·돌도 가져옴
			var was_locked := not old_boxes.is_empty()
			for r in old_boxes:
				if (r as Rect2i).has_point(Vector2i(int(o[1]), int(o[2]))):
					was_locked = false
			if not was_locked:
				continue
		obstacles[uid] = _new_obstacle(uid, str(o[0]), int(o[1]), int(o[2]))


## 이야기에 꼭 필요한 구조물 (uid 3100000번대): 예전 저장에서 이미 연 땅이라 빠졌으면 놓음. 자리에 건물이 있으면 가까운 빈자리로
func _place_story() -> void:
	# 이야기는 끝났는데 모습이 옛날 그대로면 맞춰 줌 (예전 판에서 앞질러 끝난 것)
	for o in obstacles.values():
		while o["state"] == "idle":
			var od: Dictionary = Data.obstacle_defs[o["type"]]
			if od["becomes"] == "" or od["needQuest"] == "" or not od["needQuest"] in done_quests: break
			o["type"] = od["becomes"]; o.erase("done1")
	if "m_seal" in done_quests:
		for u in obstacles.keys():
			if obstacles[u]["type"] == "mist_vent": obstacles.erase(u)
	for o in Data.objects.get("obstacles", []):
		var uid := int(o[3])
		if uid < 3100000 or obstacles.has(uid) or not is_unlocked(int(o[1]), int(o[2])):
			continue
		var t := str(o[0])
		var nq := str(Data.obstacle_defs[t]["needQuest"])
		if nq != "" and nq in done_quests: continue      # 이미 끝내서 사라진 것
		if not (t in ["hermit_hut", "stonehenge_ruin", "raft_ruin", "idol_broken", "captain_tent", "sand_ruin_1", "sand_ruin_2", "sand_ruin_3", "sand_ruin_4", "star_ship", "mist_vent", "merchant_tent", "merchant_ruin", "guardian_1", "sister_1", "duri_ruin", "reef_bridge_x", "reef_bridge_y"]):
			continue
		_rebuild_grid()
		var d: Dictionary = Data.obstacle_defs[t]
		var w := int(d["w"]); var h := int(d["h"])
		var at := Vector2i(int(o[1]), int(o[2]))
		var hit := false
		for i in w:
			for j in h:
				if not building_at(at.x + i, at.y + j).is_empty(): hit = true
		if hit:
			for r in range(1, 30):
				for dy in range(-r, r + 1):
					for dx in range(-r, r + 1):
						if hit and maxi(absi(dx), absi(dy)) == r and is_unlocked_rect(at.x + dx, at.y + dy, w, h) and terrain_ok(at.x + dx, at.y + dy, w, h) and is_free(at.x + dx, at.y + dy, w, h):
							at += Vector2i(dx, dy); hit = false
				if not hit: break
		else:
			for i in w:
				for j in h:
					var ob := obstacle_at(at.x + i, at.y + j)
					if not ob.is_empty(): obstacles.erase(int(ob["uid"]))
		obstacles[uid] = _new_obstacle(uid, t, at.x, at.y)


# ================================================================ 칸·배치
func is_unlocked(x: int, y: int) -> bool:
	var p := Vector2i(x - y, x + y)
	for a in areas:
		if a.has_point(p):
			return true
	return false


func is_unlocked_rect(x: int, y: int, w: int, h: int) -> bool:
	for i in range(x, x + w):
		for j in range(y, y + h):
			if not is_unlocked(i, j):
				return false
	return true


## 영토 모양이 바뀌면서 내 땅 밖에 남은 건물은 가장 가까운 빈자리로 옮김 (예전 저장 한 번만)
func _move_inside() -> void:
	for b in buildings:
		var d := bdef(b)
		var w := int(d["w"]); var h := int(d["h"])
		var x := int(b["x"]); var y := int(b["y"])
		if is_unlocked_rect(x, y, w, h):
			continue
		for r in range(1, 40):
			var done := false
			for dy in range(-r, r + 1):
				for dx in range(-r, r + 1):
					if maxi(absi(dx), absi(dy)) == r and can_move(b, x + dx, y + dy):
						_grid_b(b, 0)
						b["x"] = x + dx; b["y"] = y + dy
						_grid_b(b, int(b["uid"]))
						done = true
						break
				if done: break
			if done: break


func _rebuild_grid() -> void:
	var nn := Data.n
	_bgrid = PackedInt32Array(); _bgrid.resize(nn * nn); _bgrid.fill(0)
	_ogrid = PackedInt32Array(); _ogrid.resize(nn * nn); _ogrid.fill(0)
	_b_by_uid.clear()
	for b in buildings:
		_b_by_uid[int(b["uid"])] = b
		_grid_b(b, int(b["uid"]))
	for o in obstacles.values():
		_grid_o(o, int(o["uid"]))


func _grid_b(b: Dictionary, v: int) -> void:
	var d := bdef(b)
	for j in range(int(b["y"]), int(b["y"]) + int(d["h"])):
		for i in range(int(b["x"]), int(b["x"]) + int(d["w"])):
			if i >= 0 and j >= 0 and i < Data.n and j < Data.n:
				_bgrid[j * Data.n + i] = v


func _grid_o(o: Dictionary, v: int) -> void:
	var d := odef(o)
	for j in range(int(o["y"]), int(o["y"]) + int(d["h"])):
		for i in range(int(o["x"]), int(o["x"]) + int(d["w"])):
			if i >= 0 and j >= 0 and i < Data.n and j < Data.n:
				_ogrid[j * Data.n + i] = v


func building_at(x: int, y: int) -> Dictionary:
	if x < 0 or y < 0 or x >= Data.n or y >= Data.n:
		return {}
	var u := _bgrid[y * Data.n + x]
	return _b_by_uid.get(u, {}) if u != 0 else {}


func obstacle_at(x: int, y: int) -> Dictionary:
	if x < 0 or y < 0 or x >= Data.n or y >= Data.n:
		return {}
	var u := _ogrid[y * Data.n + x]
	return obstacles.get(u, {}) if u != 0 else {}


func building_by_uid(uid: int) -> Dictionary:
	return _b_by_uid.get(uid, {})


## NPC 집 구역 (건축 불가): 오로라 = 시작 땅 남서쪽 해안 끝 5×5
var prof_home := Vector2(-1, -1)     # 교수를 들어 옮긴 자리
var npc_home := Vector2(-1, -1)      # 오로라를 들어 옮긴 자리 (옮기기 전엔 -1)


func npc_zones() -> Array:
	if npc_home.x >= 0.0:            # 옮긴 뒤엔 원래 자리에도 지을 수 있음
		return []
	var sa: Rect2i = Data.start_area
	return [Rect2i(sa.position.x, sa.position.y + 25, 5, 5)]


func in_npc_zone(x: int, y: int, w: int = 1, h: int = 1) -> bool:
	for z in npc_zones():
		if (z as Rect2i).intersects(Rect2i(x, y, w, h)):
			return true
	return false


func is_free(x: int, y: int, w: int, h: int, ignore_uid: int = -1) -> bool:
	if x < 0 or y < 0 or x + w > Data.n or y + h > Data.n:
		return false
	if in_npc_zone(x, y, w, h):
		return false
	for j in range(y, y + h):
		for i in range(x, x + w):
			var b := building_at(i, j)
			if not b.is_empty() and int(b["uid"]) != ignore_uid:
				return false
			var o := obstacle_at(i, j)
			if not o.is_empty() and int(o["uid"]) != ignore_uid:
				return false
	return true


func terrain_ok(x: int, y: int, w: int, h: int) -> bool:
	for i in range(x, x + w):
		for j in range(y, y + h):
			if not Data.buildable(Data.tile(i, j)):
				return false
	return true


func can_place(def: Dictionary, x: int, y: int) -> bool:
	var w := int(def["w"]); var h := int(def["h"])
	return is_unlocked_rect(x, y, w, h) and terrain_ok(x, y, w, h) and is_free(x, y, w, h)


func territory_at(x: int, y: int) -> Dictionary:
	for t in Data.territories:
		if Data.in_area(t["area"], x, y):
			return t
	return {}


# ================================================================ 자원
func can_afford(cost: Dictionary) -> bool:
	for k in cost.keys():
		if amount(k) < int(cost[k]):
			return false
	return true


## 이야기에서 아직 안 나온 자원은 화면에 안 보임
func res_open(id: String) -> bool:
	return not (id in ["sand", "cut_marble"]) or "m_wife" in done_quests or amount(id) > 0


func missing(cost: Dictionary) -> Dictionary:
	var out := {}
	for k in cost.keys():
		if amount(k) < int(cost[k]):
			out[k] = int(cost[k]) - amount(k)
	return out


func pay(cost: Dictionary) -> void:
	for k in cost.keys():
		var v := int(cost[k])
		match k:
			"gold": gold -= v
			"food": food -= v
			"wood": wood -= v
			"stone": stone -= v
			"lumber": lumber -= v
			"cut_stone": cut_stone -= v
			"marble": marble -= v
			"sand": sand -= v
			"cut_marble": cut_marble -= v


## 보상 지급. 창고를 넘치는 음식·나무는 버려지고 알림
func give(r: Dictionary) -> void:
	var lost := false
	var cap := capacity()
	for k in r.keys():
		var v := int(r[k])
		match k:
			"gold": gold += v; _stat("gold", v)
			"xp": _add_xp(v)
			"food":
				var nv: int = min(cap, food + v)
				if nv < food + v: lost = true
				food = max(food, nv)
			"wood":
				var nv2: int = min(cap, wood + v)
				if nv2 < wood + v: lost = true
				wood = max(wood, nv2)
			"stone":
				var nv3: int = min(cap, stone + v)
				if nv3 < stone + v: lost = true
				stone = max(stone, nv3)
			"lumber":
				var nv4: int = min(cap, lumber + v)
				if nv4 < lumber + v: lost = true
				lumber = max(lumber, nv4)
			"cut_stone":
				var nv5: int = min(cap, cut_stone + v)
				if nv5 < cut_stone + v: lost = true
				cut_stone = max(cut_stone, nv5)
			"marble":
				var nv6: int = min(cap, marble + v)
				if nv6 < marble + v: lost = true
				marble = max(marble, nv6)
			"sand", "cut_marble":
				var had := amount(k)
				if had + v > cap: lost = true
				set(k, maxi(had, mini(cap, had + v)))
	if lost:
		message.emit("창고가 가득 차서 일부 자원을 받지 못했어요")


## 치트: 고른 만큼 그대로 넣고 뺌 (창고 크기와 상관없음, 업적 기록에는 안 들어감)
func cheat_add(k: String, n: int) -> void:
	if k == "level":
		for i in maxi(0, n):
			if xp_for_next() < 0: break
			_add_xp(maxi(0, xp_for_next() - xp))
	elif k == "xp": _add_xp(maxi(0, n))
	else: set(k, maxi(0, amount(k) + n))


func _add_xp(v: int) -> void:
	xp += v
	while true:
		var nx := xp_for_next()
		if nx >= 0 and xp >= nx:
			level += 1
			Snd.play("levelup")
			level_up.emit(level)
			call_deferred("refresh_quests")
		else:
			break


# ================================================================ 일꾼 도착 방식 작업
## 일을 맡기면 시간은 바로 흐르지 않음: 주민이 달려가 도착해야 시작 (jobStart < 0 = 기다리는 중)
func _begin_job(j: Dictionary, dur: float, workers: int) -> void:
	j["jobDur"] = dur
	j["jobWorkers"] = workers
	j["arrived"] = 0
	j["jobStart"] = -1.0
	j["jobEnd"] = 1e18
	if workers <= 0:
		_start_timer(j)


func _start_timer(j: Dictionary) -> void:
	j["jobStart"] = clock
	j["jobEnd"] = clock + float(j.get("jobDur", 0.0))


func is_waiting(j: Dictionary) -> bool:
	return float(j.get("jobStart", 0.0)) < 0.0


## 주민 한 명이 일터에 도착
func arrive(uid: int) -> void:
	var j := job_by_uid(uid)
	if j.is_empty() or not is_waiting(j):
		return
	j["arrived"] = int(j.get("arrived", 0)) + 1
	if int(j["arrived"]) >= int(j["jobWorkers"]):
		_start_timer(j)


func job_by_uid(uid: int) -> Dictionary:
	if not explore.is_empty() and int(explore["uid"]) == uid:
		return explore
	var b := building_by_uid(uid)
	if not b.is_empty():
		return b
	return obstacles.get(uid, {})


# ================================================================ 건설
## 지금 하는 퀘스트가 지으라고 한 건물이면 잠금 없이 (앞 섬의 곁가지 퀘스트를 미뤄도 막히지 않게)
func _quest_asks(id: String) -> bool:
	for qid in active_quests:
		var q: Dictionary = Data.quest_by_id.get(qid, {})
		if q.is_empty() or not quest_here(q): continue
		for s in q["steps"]:
			if s["type"] in ["build", "upgrade"] and s["target"] == id: return true
	return false


func build_block(def: Dictionary) -> String:
	if not def["implemented"]: return "아직 준비 중이에요"
	if not def["buildable"]: return "건설 불가"
	if not island_has(def): return "이 섬에는 지을 수 없어요"
	if level < int(def["reqLevel"]): return "레벨 %d 필요" % int(def["reqLevel"])
	if main_level() < req_main(def): return "본관 %d레벨 필요" % req_main(def)
	if def["reqQuest"] != "" and not (def["reqQuest"] in done_quests) and not _quest_asks(str(def["id"])):
		var rq: Dictionary = Data.quest_by_id.get(def["reqQuest"], {})
		return "퀘스트 '%s' 완료 필요" % rq.get("title", def["reqQuest"])
	var mc := max_count(def)
	if mc >= 0 and owned(def["id"]) >= mc: return "최대 %d개" % mc
	var l: Dictionary = def["levels"][0]
	var hn := happy_need(def)
	if hn > 0: return "행복 레벨 %d 필요 (지금 %d). 장식이나 식당을 지어 보세요" % [hn, happy_level()]
	if free_workers() < int(l["workers"]): return "쉬는 일꾼 %d명 필요" % int(l["workers"])
	if not can_afford(l["cost"]): return "부족: " + Data.fmt_res(missing(l["cost"]))
	return ""


## 건물 옮기기 (꾹 눌러 게이지가 차면)
func can_move(b: Dictionary, x: int, y: int) -> bool:
	var d := bdef(b)
	var w := int(d["w"]); var h := int(d["h"])
	return is_unlocked_rect(x, y, w, h) and terrain_ok(x, y, w, h) and is_free(x, y, w, h, int(b["uid"]))


## 다시 열리는 덤불(산딸기 등)은 따고 나서 옮길 수 있음
func can_move_obstacle(o: Dictionary, x: int, y: int) -> bool:
	var d := odef(o)
	return o["state"] != "work" and is_unlocked_rect(x, y, int(d["w"]), int(d["h"])) and terrain_ok(x, y, int(d["w"]), int(d["h"])) \
		and is_free(x, y, int(d["w"]), int(d["h"]), int(o["uid"]))


func movable_obstacle(o: Dictionary) -> bool:
	return str(o.get("type", "")) == "berry_bush"


func move_obstacle(o: Dictionary, x: int, y: int) -> bool:
	if not can_move_obstacle(o, x, y):
		message.emit("그 자리로는 옮길 수 없어요"); return false
	_grid_o(o, 0)
	o["x"] = x; o["y"] = y
	_grid_o(o, int(o["uid"]))
	Snd.play("drop")
	obstacle_removed.emit(int(o["uid"]))
	obstacle_added.emit(int(o["uid"]))
	save_game()
	return true


func move_building(b: Dictionary, x: int, y: int) -> bool:
	if not can_move(b, x, y):
		message.emit("그 자리로는 옮길 수 없어요"); return false
	_grid_b(b, 0)
	b["x"] = x; b["y"] = y
	_grid_b(b, int(b["uid"]))
	Snd.play("drop")
	building_moved.emit(int(b["uid"]))
	_stat("move")
	save_game()
	return true


func build(def: Dictionary, x: int, y: int) -> bool:
	var block := build_block(def)
	if block != "":
		Snd.play("error", -4.0); message.emit(block); return false
	if not can_place(def, x, y):
		message.emit("그 자리에는 지을 수 없어요"); return false
	var l: Dictionary = def["levels"][0]
	pay(l["cost"])
	var b := _new_building(def["id"], x, y)
	buildings.append(b)
	_b_by_uid[int(b["uid"])] = b
	_grid_b(b, int(b["uid"]))
	if float(l["time"]) <= 0.0:
		_finish_construct(b)
	else:
		b["state"] = "construct"
		_begin_job(b, float(l["time"]), int(l["workers"]))
	Snd.play("drop")
	building_added.emit(int(b["uid"]))
	_event("build", def["id"])
	return true


# ---------------------------------------------------------------- 마을 편집 (옮기기·보관·철거)
var stored: Array = []      # 보관함 (섬마다 따로): {uid, type, level, tax, wish}
var editing := false


## 여기 서 있는 걸 막는 건물 (길은 밟고 다님)
func solid_at(x: int, y: int) -> Dictionary:
	var b := building_at(x, y)
	return {} if b.is_empty() or bdef(b)["road"] else b


## 보관·철거를 막는 까닭 (없으면 빈 글자)
func lift_block(list: Array) -> String:
	var ppl := 0; var room := 0
	for b in list:
		var d := bdef(b)
		if b["type"] == "main": return "본관은 옮기기만 할 수 있어요"
		if b["state"] != "idle": return "%s: 일이 끝난 뒤에 할 수 있어요" % d["name"]
		if b["type"] == "zeppelin_harbor" and free_ships(b) < int(b["level"]): return "비행선이 돌아온 뒤에 할 수 있어요"
		if int(b["level"]) >= 1:
			ppl += int(d["levels"][0]["villagers"])
			if b["type"] == "warehouse": room += int(d["levels"][int(b["level"]) - 1]["capacity"])
	if ppl > 0 and free_workers() < ppl: return "주민들이 일을 마친 뒤에 할 수 있어요"
	if room > 0:
		for k in ["food", "wood", "stone", "lumber", "cut_stone", "marble", "sand", "cut_marble"]:
			if amount(k) > capacity() - room: return "%s 둘 자리가 모자라요" % str(Data.res_by_id[k]["name"])
	return ""


func _take_off(b: Dictionary) -> void:
	_grid_b(b, 0)
	buildings.erase(b)
	_b_by_uid.erase(int(b["uid"]))
	building_removed.emit(int(b["uid"]))


func store_buildings(list: Array) -> bool:
	var why := lift_block(list)
	if why != "":
		Snd.play("error", -4.0); message.emit(why); return false
	for b in list:
		stored.append({"uid": int(b["uid"]), "type": b["type"], "level": int(b["level"]), "tax": maxf(0.0, float(b["taxAt"]) - clock), "wish": maxf(0.0, float(b.get("wishAt", 0.0)) - clock)})
		_take_off(b)
	Snd.play("pop")
	return true


## 보관함에서 꺼내 놓음 (레벨은 그대로)
func unstore(uid: int, x: int, y: int) -> bool:
	for s in stored:
		if int(s["uid"]) != uid: continue
		if not can_place(Data.building_defs[s["type"]], x, y): return false
		stored.erase(s)
		var b := {"uid": uid, "type": s["type"], "x": x, "y": y, "level": int(s["level"]), "state": "idle", "jobStart": 0.0, "jobEnd": 0.0, "jobWorkers": 0, "dealId": "",
			"taxAt": clock + float(s["tax"]), "wishAt": clock + float(s["wish"])}
		buildings.append(b)
		_b_by_uid[uid] = b
		_grid_b(b, uid)
		building_added.emit(uid)
		return true
	return false


## 돌려받는 값: 짓고 올리는 데 든 금화와 자원의 절반
func refund_of(list: Array) -> Dictionary:
	var r := {}
	for b in list:
		for i in int(b["level"]):
			var c: Dictionary = bdef(b)["levels"][i]["cost"]
			for k in c.keys(): r[k] = int(r.get(k, 0)) + int(c[k])
	for k in r.keys(): r[k] = int(r[k]) / 2
	return r


func demolish(list: Array) -> bool:
	var why := lift_block(list)
	if why != "":
		Snd.play("error", -4.0); message.emit(why); return false
	var r := refund_of(list)
	for b in list: _take_off(b)
	give(r)
	Snd.play("drop")
	return true


## 편집을 시작할 때의 모습 / 취소하면 그대로 되돌림 (철거한 것은 못 되돌림)
func layout_snapshot() -> Dictionary:
	var at := {}
	for b in buildings: at[int(b["uid"])] = Vector2i(int(b["x"]), int(b["y"]))
	return at


func layout_restore(at: Dictionary) -> void:
	for b in buildings.duplicate():
		if not at.has(int(b["uid"])): store_quiet(b)
	var moved: Array = []
	for b in buildings:
		var p: Vector2i = at[int(b["uid"])]
		if p != Vector2i(int(b["x"]), int(b["y"])):
			_grid_b(b, 0); moved.append(b)
	for b in moved:
		var p: Vector2i = at[int(b["uid"])]
		b["x"] = p.x; b["y"] = p.y
		_grid_b(b, int(b["uid"]))
		building_moved.emit(int(b["uid"]))
	for s in stored.duplicate():
		if at.has(int(s["uid"])): unstore(int(s["uid"]), at[int(s["uid"])].x, at[int(s["uid"])].y)


func store_quiet(b: Dictionary) -> void:
	stored.append({"uid": int(b["uid"]), "type": b["type"], "level": int(b["level"]), "tax": maxf(0.0, float(b["taxAt"]) - clock), "wish": maxf(0.0, float(b.get("wishAt", 0.0)) - clock)})
	_take_off(b)


## 편집 중 자리 옮기기 (저장은 나중에 한 번)
func shift_building(b: Dictionary, x: int, y: int) -> bool:
	if not can_move(b, x, y): return false
	_grid_b(b, 0)
	b["x"] = x; b["y"] = y
	_grid_b(b, int(b["uid"]))
	building_moved.emit(int(b["uid"]))
	return true


## 장식 치우기: 금화 절반을 돌려받음
func remove_decor(b: Dictionary) -> void:
	if bdef(b)["category"] != "decor":
		return
	_grid_b(b, 0)
	buildings.erase(b)
	_b_by_uid.erase(int(b["uid"]))
	building_removed.emit(int(b["uid"]))
	var g := int(bdef(b)["levels"][0]["cost"].get("gold", 0)) / 2
	if g > 0:
		give({"gold": g})
	Snd.play("pop")


## 처음부터 길가에 놓여 있는 장식 몇 개 (진짜 물건이라 옮기거나 치울 수 있음)
func _starter_decor() -> void:
	var want := ["torch", "log_seat", "torch", "tribe_banner", "small_bed", "log_seat", "torch"]
	var used: Array = []
	var c0 := Vector2(Data.start_area.position) + Vector2(14, 17)
	for b in buildings:
		if b["type"] == "main":
			c0 = Vector2(int(b["x"]) + 1, int(b["y"]) + 4)
	var spots: Array = []
	for c in Data.area_tiles(Data.start_frame):
		if Data.tile(c.x, c.y) in [",", "f", "*"]:
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if Data.tile(c.x + d.x, c.y + d.y) == "=":
					spots.append(c)
					break
	spots.sort_custom(func(a, b): return Vector2(a).distance_squared_to(c0) < Vector2(b).distance_squared_to(c0))
	for c in spots:
		if want.is_empty():
			break
		if Data.snowy and want[0] == "small_bed": want.pop_front()      # 눈밭엔 꽃밭 없음
		var far := true
		for u in used:
			far = far and Vector2(u).distance_to(Vector2(c)) >= 4.5
		if not far or not can_place(Data.building_defs[want[0]], c.x, c.y):
			continue
		var b := _new_building(want.pop_front(), c.x, c.y)
		b["level"] = 1
		buildings.append(b)
		_b_by_uid[int(b["uid"])] = b
		_grid_b(b, int(b["uid"]))
		used.append(c)


func upgrade_block(b: Dictionary) -> String:
	var def := bdef(b)
	if b["state"] != "idle": return "작업 중"
	var lv := int(b["level"])
	if lv >= def["levels"].size(): return "최대 레벨"
	if Data.snowy and lv >= 1 and def["category"] != "decor" and not Spr.snow_ready(def["id"], lv + 1): return "이 섬에서는 아직 올릴 수 없어요"
	var l: Dictionary = def["levels"][lv]
	if int(l["reqLevel"]) > 0 and level < int(l["reqLevel"]): return "레벨 %d 필요" % int(l["reqLevel"])
	var hr = l["reqHouse"]
	if hr is Dictionary:
		var hn := 0
		for o in buildings:
			if o["type"] == hr["type"] and int(o["level"]) >= int(hr["level"]):
				hn += 1
		if hn < int(hr["count"]):
			var hname: String = Data.building_defs[hr["type"]]["name"] if Data.building_defs.has(hr["type"]) else str(hr["type"])
			return "%s %d채를 %d레벨까지 (%d/%d)" % [hname, int(hr["count"]), int(hr["level"]), hn, int(hr["count"])]
	for k in l["cost"].keys():
		if Data.res_by_id.has(k) and not Data.res_by_id[k]["implemented"]:
			return "%s 재료는 아직 준비 중이에요" % Data.res_by_id[k]["name"]
	if free_workers() < int(l["workers"]): return "쉬는 일꾼 %d명 필요" % int(l["workers"])
	if not can_afford(l["cost"]): return "부족: " + Data.fmt_res(missing(l["cost"]))
	return ""


func upgrade(b: Dictionary) -> bool:
	var block := upgrade_block(b)
	if block != "":
		Snd.play("error", -4.0); message.emit(block); return false
	var l: Dictionary = bdef(b)["levels"][int(b["level"])]
	pay(l["cost"])
	if float(l["time"]) <= 0.0:
		b["level"] = int(b["level"]) + 1
		give(l["reward"])
		Snd.play("upgraded")
		_event("upgrade", b["type"])
	else:
		b["state"] = "upgrade"
		Snd.play("work")
		_begin_job(b, float(l["time"]), int(l["workers"]))
	return true


func _finish_construct(b: Dictionary) -> void:
	var def := bdef(b)
	b["level"] = 1
	b["state"] = "idle"
	b["jobWorkers"] = 0
	if def["tax"].size() > 0:
		b["taxAt"] = clock + float(def["tax"][0]["time"])
	give(def["levels"][0]["reward"])
	reward_fx.emit(float(b["x"]) + int(def["w"]) / 2.0, float(b["y"]) + int(def["h"]) / 2.0, def["levels"][0]["reward"])
	Snd.play("built")
	if not def["road"]: message.emit("%s 완성!" % def["name"])


# ================================================================ 딜(생산·거래)
func deal_block(b: Dictionary, d: Dictionary) -> String:
	if b["state"] != "idle": return "작업 중"
	if int(b["level"]) < int(d["minLevel"]): return "건물 %d레벨 필요" % int(d["minLevel"])
	if int(d["reqLevel"]) > 0 and level < int(d["reqLevel"]): return "레벨 %d 필요" % int(d["reqLevel"])
	if free_workers() < int(d["workers"]): return "쉬는 일꾼 %d명 필요" % int(d["workers"])
	if not can_afford(d["cost"]): return "부족: " + Data.fmt_res(missing(d["cost"]))
	return ""


func start_deal(b: Dictionary, d: Dictionary) -> bool:
	var block := deal_block(b, d)
	if block != "":
		Snd.play("error", -4.0); message.emit(block); return false
	pay(d["cost"])
	b["state"] = "deal"
	Snd.play("work")
	b["dealId"] = d["id"]
	_begin_job(b, float(d["time"]), int(d["workers"]))
	_event("deal", b["type"], d["id"])
	return true


func current_deal(b: Dictionary) -> Dictionary:
	for d in bdef(b)["deals"]:
		if d["id"] == b["dealId"]:
			return d
	return {}


## 다 치웠을 때 나는 소리
const DONE_SND := {"guardian_3": "guardian", "guardian_4": "guardian", "tree": "tree_fall", "apple_tree": "tree_fall", "big_tree": "tree_fall", "stone": "rock_break", "big_stone": "rock_break", "huge_stone": "rock_break",
	"gold_vein": "rock_break", "marble_rock": "rock_break", "rockslide": "rock_break", "murlod_hut": "rock_break", "chest": "chest_open", "chest_jamboa": "chest_open", "murlod": "murlod_run", "yeti": "yeti_run", "tiger": "tiger_run"}


## 거둘 때: 받은 것에 맞는 소리 (금화가 섞이면 금화 소리)
func _got_snd(r: Dictionary) -> String:
	for k in [["gold", "coins"], ["food", "got_food"], ["wood", "got_wood"], ["lumber", "got_wood"], ["stone", "got_stone"], ["cut_stone", "got_stone"], ["marble", "got_stone"], ["sand", "got_stone"], ["cut_marble", "got_stone"]]:
		if int(r.get(k[0], 0)) > 0: return k[1]
	return "reward"


func collect(b: Dictionary) -> void:
	if b["state"] == "ready":
		var d := current_deal(b)
		if not d.is_empty():
			var got := drum_bonus(d["reward"])
			give(got)
			for rk in ["wood", "stone", "lumber", "cut_stone", "marble", "sand", "cut_marble"]:
				if d["reward"].has(rk): _stat("res_" + rk, int(d["reward"][rk]))
			var bd := bdef(b)
			reward_fx.emit(float(b["x"]) + int(bd["w"]) / 2.0, float(b["y"]) + int(bd["h"]) / 2.0, got)
			Snd.play(_got_snd(d["reward"]), 0.0, 0.06, "reward")
			pass   # 받은 것은 그 자리에서 아이콘으로 튀어오름
		var did: String = b["dealId"]
		b["state"] = "idle"; b["dealId"] = ""
		_event("dealdone", b["type"], did)


# ================================================================ 세금
func tax_ready(b: Dictionary) -> bool:
	return bdef(b)["tax"].size() > 0 and int(b["level"]) >= 1 and b["state"] == "idle" and clock >= float(b["taxAt"])


func collect_tax(b: Dictionary) -> void:
	if not tax_ready(b):
		return
	var t: Dictionary = bdef(b)["tax"][int(b["level"]) - 1]
	var got := drum_bonus(t["reward"])
	give(got)
	var bd := bdef(b)
	reward_fx.emit(float(b["x"]) + int(bd["w"]) / 2.0, float(b["y"]) + int(bd["h"]) / 2.0, got)
	Snd.play("coins")
	b["taxAt"] = clock + float(t["time"])
	pass
	_event("tax", b["type"])


# ================================================================ 장애물
func obstacle_block(o: Dictionary) -> String:
	var d := odef(o)
	if not d["implemented"]: return d["note"] if d["note"] != "" else "아직 준비 중이에요"
	if not is_unlocked(int(o["x"]), int(o["y"])): return "아직 잠긴 땅이에요"
	if o["state"] == "work": return "작업 중"
	if o["state"] == "regrow": return "%s 다시 할 수 있어요 (%s)" % [d["name"], Data.fmt_time(float(o["jobEnd"]) - clock)]
	if d["needQuest"] != "" and not quest_seen(d["needQuest"]):
		return d["note"] if d["note"] != "" else "아직 할 수 없어요"
	if o["type"] == "murlod" and has_chicken():
		return ""
	if free_workers() < int(d["workers"]): return "쉬는 일꾼 %d명 필요" % int(d["workers"])
	if not can_afford(_first_cost(o, d)): return "부족: " + Data.fmt_res(missing(_first_cost(o, d)))
	return ""


func work_obstacle(o: Dictionary) -> bool:
	var block := obstacle_block(o)
	if block != "":
		Snd.play("error", -4.0); message.emit(block); return false
	var d := odef(o)
	if o["type"] == "murlod" and has_chicken():
		o["state"] = "work"; o["chicken"] = true
		_begin_job(o, 40.0, 0)
		message.emit("자이언트 닭이 머로드를 쫓아가요!")
		Snd.play("chicken2")
		return true
	pay(_first_cost(o, d))
	o["state"] = "work"
	obstacle_changed.emit(int(o["uid"]))
	Snd.play("work", -3.0)
	_begin_job(o, float(_first_time(o, d)), int(d["workers"]))
	return true


## 동굴처럼 첫 탐험만 비싸고 오래 걸리는 것
func _first_cost(o: Dictionary, d: Dictionary) -> Dictionary:
	return d["firstCost"] if (not d["firstCost"].is_empty() and not bool(o.get("done1", false))) else d["cost"]


func _first_time(o: Dictionary, d: Dictionary) -> float:
	return float(d["firstTime"]) if (float(d["firstTime"]) > 0.0 and not bool(o.get("done1", false))) else float(d["time"])


func has_chicken() -> bool:
	for b in buildings:
		if b["type"] == "chicken_lair" and int(b["level"]) >= 1:
			return true
	return false


func quest_seen(qid: String) -> bool:
	return active_quests.has(qid) or qid in done_quests


# ---------------------------------------------------------------- 소원 (주점·식당 손님이 가끔 원하는 것)
const WISHES := {"ancient_bar": [{"food": 2}, {"gold": 6, "xp": 1}, "🍹"], "cafeteria": [{"food": 10}, {"gold": 12, "xp": 2}, "🍲"], "shaman_shop": [{"food": 15}, {"gold": 40, "xp": 5}, "🔮"],
	"bathhouse": [{"food": 5}, {"gold": 25, "xp": 7}, "🛁"], "theater": [{"food": 30}, {"gold": 200, "xp": 30}, "🎭"]}


func wish_ready(b: Dictionary) -> bool:
	if not WISHES.has(b["type"]) or int(b["level"]) < 1 or b["state"] != "idle":
		return false
	if float(b.get("wishAt", 0.0)) <= 0.0:
		b["wishAt"] = clock + randf_range(60.0, 240.0)
	return clock >= float(b["wishAt"])


func grant_wish(b: Dictionary) -> void:
	var w: Array = WISHES[b["type"]]
	if not can_afford(w[0]):
		Snd.play("error", -4.0); message.emit("소원 들어주기: 부족 " + Data.fmt_res(missing(w[0]))); return
	pay(w[0]); give(w[1])
	b["wishAt"] = clock + randf_range(120.0, 420.0)
	Snd.play("coins")
	message.emit("손님 소원을 들어줬어요! %s" % [Data.fmt_res(w[1])])
	_event("wish", b["type"])


# ---------------------------------------------------------------- 머로드 (큰 나무를 벤 뒤부터 마을에 나타남)
## 지금 하는 퀘스트에 머로드가 필요한지
const WALKERS := ["murlod", "yeti", "tiger"]      # 마을을 돌아다니는 장난꾸러기들


## 지금 이 섬에 나타날 녀석: 눈꽃 섬에서는 '털북숭이' 퀘스트부터 친해질 때까지 털북숭이
func walker_kind() -> String:
	if Data.island == "mystery_shore" and quest_seen("m_tiger") and not "m_cat" in done_quests: return "tiger"      # 안개 해안: 밥을 차려 주기 전까지 호랑이
	return "yeti" if quest_seen("s_yeti") and Data.snowy and not "s_dinner" in done_quests else "murlod"


func murlod_wanted() -> bool:
	var wk := walker_kind()
	for qid in quest_order:
		if not active_quests.has(qid):
			continue
		var q: Dictionary = Data.quest_by_id[qid]
		for i in q["steps"].size():
			var s: Dictionary = q["steps"][i]
			if step_progress(q, i) < int(s["count"]) and (s["target"] == wk or "clear:" + wk in str(s.get("from", "")).split("|")):
				return true
	return false


## 머로드가 한 칸 옆으로 갈 수 있는 자리들
func murlod_steps(x: int, y: int) -> Array:
	var out: Array = []
	for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var c: Vector2i = Vector2i(x, y) + d
		if is_unlocked(c.x, c.y) and Data.buildable(Data.tile(c.x, c.y)) and is_free(c.x, c.y, 1, 1):
			out.append(c)
	return out


## 갇혔거나 잠긴 땅에 숨은 머로드는 열린 땅의 트인 자리로
func murlod_relocate(o: Dictionary) -> void:
	for tries in 200:
		var ts: Array = Data.area_tiles(areas[randi() % areas.size()])
		if ts.is_empty():
			continue
		var c: Vector2i = ts.pick_random()
		if Data.buildable(Data.tile(c.x, c.y)) and is_free(c.x, c.y, 1, 1) and murlod_steps(c.x, c.y).size() >= 3:
			murlod_step(o, c)
			return


func murlod_step(o: Dictionary, to: Vector2i) -> void:
	_grid_o(o, 0)
	o["x"] = to.x; o["y"] = to.y
	_grid_o(o, int(o["uid"]))


func _spawn_murlods() -> void:
	if not quest_seen("q_murlods"):
		return
	var need := murlod_wanted()
	if need:                          # 퀘스트에 필요하면 조금 자주
		murlod_at = minf(murlod_at, clock + 240.0)
	if clock < murlod_at:
		return
	murlod_at = clock + (randf_range(180.0, 300.0) if need else randf_range(1500.0, 2100.0))   # 평소엔 25~35분에 한 번
	var n := 0
	for o in obstacles.values():
		if o["type"] in WALKERS:
			n += 1
	if n >= (2 if need else 1):
		return
	for tries in 200:
		var ts: Array = Data.area_tiles(areas[randi() % areas.size()])
		if ts.is_empty():
			continue
		var tv: Vector2i = ts[randi() % ts.size()]
		var x := tv.x
		var y := tv.y
		if Data.buildable(Data.tile(x, y)) and is_free(x, y, 1, 1) and (tries > 150 or murlod_steps(x, y).size() >= 2):
			var o := _new_obstacle(next_uid, walker_kind(), x, y)
			next_uid += 1
			obstacles[int(o["uid"])] = o
			_grid_o(o, int(o["uid"]))
			obstacle_added.emit(int(o["uid"]))
			message.emit("%s 나타났어요! 눌러서 쫓아내세요" % {"yeti": "털북숭이가", "tiger": "줄무늬 도둑이"}.get(o["type"], "머로드가"))
			Snd.play(str(o["type"]), -2.0)
			return


# ================================================================ 영토 탐험 (구름 걷기)
func territory_by_id(tid: String) -> Dictionary:
	for t in Data.territories:
		if t["id"] == tid:
			return t
	return {}


func territory_open(t: Dictionary) -> bool:
	return areas.has(t["area"])


## 이미 연 땅에 맞닿은 영토만 탐험 가능 (원작처럼)
func territory_adjacent(t: Dictionary) -> bool:
	for a in areas:
		if Data.areas_touch(a, t["area"]):
			return true
	return false


func explore_block(t: Dictionary) -> String:
	if t.is_empty(): return "영토 정보가 없어요"
	if territory_open(t): return "이미 연 땅이에요"
	if not explore.is_empty(): return "다른 영토를 탐험 중이에요"
	if not territory_adjacent(t): return "맞닿은 땅부터 열 수 있어요"
	if free_workers() < int(t["workers"]): return "쉬는 일꾼 %d명 필요" % int(t["workers"])
	if gold < int(t["gold"]): return "골드 %s 부족" % Data.fmt_num(int(t["gold"]) - gold)
	return ""


func start_explore(t: Dictionary) -> bool:
	var block := explore_block(t)
	if block != "":
		Snd.play("error", -4.0); message.emit(block); return false
	gold -= int(t["gold"])
	explore = {"tid": t["id"], "uid": EXPLORE_UID, "state": "work"}
	_begin_job(explore, float(t["time"]), int(t["workers"]))
	Snd.play("whoosh")
	message.emit("%s 탐험을 시작해요" % t["name"])
	return true


func _finish_explore() -> void:
	var t := territory_by_id(explore["tid"])
	explore = {}
	if not t.is_empty():
		_unlock(t)


func _unlock(t: Dictionary) -> void:
	areas.append(t["area"])
	Snd.play("unlock")
	message.emit("%s 구름이 걷혔어요!" % t["name"])
	areas_changed.emit()
	_event("expand", t["id"])


# ================================================================ 시간 진행
## 앱을 꺼 두거나 내려 둔 동안에도 마을 시간은 흐름. 껐을 때와 켰을 때의 시각 차이로 한 번에 계산하므로 길이 제한 없음 (시험용 빠른 속도만 x10으로 셈)
var saved_at := 0.0      # 마지막으로 저장한 실제 시각

func catch_up() -> void:
	var real := maxf(0.0, Time.get_unix_time_from_system() - saved_at) if saved_at > 0.0 else 0.0
	saved_at = Time.get_unix_time_from_system()
	if real < 1.0: return
	for j in buildings + obstacles.values() + ([explore] if not explore.is_empty() else []):      # 걸어가던 주민은 벌써 도착
		if (j == explore or j["state"] in ["construct", "upgrade", "deal", "work"]) and is_waiting(j): _start_timer(j)
	var n := _running_jobs().size()
	Snd.quiet = true
	tick(real * mini(speed, 10))
	Snd.quiet = false
	n -= _running_jobs().size()
	if real >= 60.0: message.emit("자리를 비운 동안 %s 지났어요%s" % [("%d일 %d시간" % [int(real / 86400.0), int(fmod(real, 86400.0) / 3600.0)]) if real >= 86400.0 else ("%d시간" % int(real / 3600.0)) if real >= 3600.0 else ("%d분" % int(real / 60.0)), ". 일 %d가지가 끝났어요!" % n if n > 0 else ""])
	save_game()


func advance(real_seconds: float) -> void:
	daily_check()
	tick(real_seconds * speed)


func tick(game_seconds: float) -> void:
	clock += game_seconds
	for b in buildings.duplicate():
		if b["state"] in ["construct", "upgrade", "deal"] and clock >= float(b["jobEnd"]):
			match b["state"]:
				"construct":
					_finish_construct(b)
				"upgrade":
					var def := bdef(b)
					var l: Dictionary = def["levels"][int(b["level"])]
					b["level"] = int(b["level"]) + 1
					b["state"] = "idle"; b["jobWorkers"] = 0
					give(l["reward"])
					if def["tax"].size() > 0:
						b["taxAt"] = min(float(b["taxAt"]), clock + float(def["tax"][int(b["level"]) - 1]["time"]))
					Snd.play("upgraded")
					message.emit("%s %d레벨!" % [def["name"], int(b["level"])])
					_event("upgrade", b["type"])
				"deal":
					b["state"] = "ready"; b["jobWorkers"] = 0
					Snd.play("ready", -3.0)
	if not explore.is_empty() and not is_waiting(explore) and clock >= float(explore["jobEnd"]):
		_finish_explore()
	_land_ships()
	_ready_henge()
	_spawn_murlods()
	for qid in quest_order:          # 모아 두기 퀘스트는 자원이 찬 순간 끝남
		if active_quests.has(qid) and Data.quest_by_id[qid]["steps"][0]["type"] == "have":
			check_quests()
			break
	var done: Array = []
	for o in obstacles.values():
		if o["state"] == "work" and clock >= float(o["jobEnd"]):
			done.append(o)
		elif o["state"] == "regrow" and clock >= float(o["jobEnd"]):
			o["state"] = "idle"
			obstacle_changed.emit(int(o["uid"]))
	for o in done:
		var d := odef(o)
		var first := not bool(o.get("done1", false))
		var rw: Dictionary = d["firstReward"] if (first and not d["firstReward"].is_empty()) else d["reward"]
		o["done1"] = true
		give(rw)
		reward_fx.emit(float(o["x"]) + int(d["w"]) / 2.0, float(o["y"]) + int(d["h"]) / 2.0, rw)
		Snd.play(DONE_SND.get(o["type"], "rustle" if d["persistent"] else "pop"), -2.0)
		message.emit("%s 받았어요" % [Data.fmt_res(rw)])
		if bool(o.get("chicken", false)):
			_event("chicken", "murlod")
		if d["spawn"] is Array and d["spawn"].size() >= 3:
			var sp: Array = d["spawn"]
			var so := _new_obstacle(next_uid, str(sp[0]), int(o["x"]) + int(sp[1]), int(o["y"]) + int(sp[2]))
			next_uid += 1
			obstacles[int(so["uid"])] = so
			_grid_o(so, int(so["uid"]))
			obstacle_added.emit(int(so["uid"]))
		if d["becomes"] != "":
			o["type"] = d["becomes"]; o["state"] = "idle"; o["jobWorkers"] = 0; o.erase("done1")
			_ocount_key = -1      # 수는 그대로여도 종류가 바뀌었으니 다시 셈
			obstacle_changed.emit(int(o["uid"]))
			_event("clear", d["id"])
			continue
		if d["persistent"]:
			o["state"] = "regrow"; o["jobWorkers"] = 0
			o["jobStart"] = clock; o["jobEnd"] = clock + float(d["regrow"])
			obstacle_changed.emit(int(o["uid"]))
			_event("gather", d["id"])
		else:
			_grid_o(o, 0)
			obstacles.erase(int(o["uid"]))
			obstacle_removed.emit(int(o["uid"]))
			_event("clear", d["id"])


# ================================================================ 퀘스트
func _event(type: String, target: String, deal: String = "") -> void:
	_count_event(type, target)
	_daily_event(type, target)
	var keys := [type + ":" + target, type + ":*"]
	if deal != "":
		keys.append(type + ":" + target + ":" + deal)
	for qid in quest_order:
		if not active_quests.has(qid):
			continue
		var q: Dictionary = Data.quest_by_id[qid]
		var prog: Array = active_quests[qid]
		for i in q["steps"].size():
			var s: Dictionary = q["steps"][i]
			if s["type"] == "find":
				# 퀘스트 아이템: 정해진 일을 할 때 확률로 나옴 (원작 방식)
				if int(prog[i]) >= int(s["count"]): continue
				var hit := false
				for k in keys:
					if k in str(s["from"]).split("|"):
						hit = true
				if hit and randf() < float(s["chance"]):
					prog[i] = int(prog[i]) + 1
					var it: Dictionary = Data.items.get(s["target"], {})
					message.emit("%s 찾았어요! (%d/%d)" % [it.get("name", s["target"]), int(prog[i]), int(s["count"])])
					Snd.play("pop")
				continue
			if s["type"] != type: continue
			if not (target in str(s["target"]).split("|")): continue
			if s["deal"] != "" and s["deal"] != deal: continue
			if int(prog[i]) < int(s["count"]):
				prog[i] = int(prog[i]) + 1
	check_quests()


## 퀘스트가 나오기 전에 미리 해 둔 몫. 미리 지은 건물, 다시 안 생기는 나무·돌만 셈
## (전에 끝낸 퀘스트가 이미 세어 간 만큼은 뺌. 흔하고 계속 자라는 나무·덤불은 해당 없음)
const UNIQUE_OBSTACLES := ["big_tree", "apple_tree", "stump", "stone", "big_stone", "huge_stone", "gold_vein", "chest", "jamboa_ruin", "murlod_hut", "snowdrift", "big_snowdrift", "music_ruin", "igloo", "marble_rock", "rockslide", "merchant_ruin", "mist_vent", "sand_ruin_1", "sand_ruin_2", "sand_ruin_3", "sand_ruin_4"]


func _done_before(s: Dictionary) -> int:
	var t := str(s["target"])
	if s["type"] == "build" and Data.building_defs.has(t):
		var have := owned(t)
		var mc := max_count(Data.building_defs[t])
		if mc >= 0 and have >= mc:           # 더 지을 수 없는 건물이면 다 한 것
			return int(s["count"])
		for b in Data.objects.get("buildings", []):
			if str(b[0]) == t:
				have -= 1                    # 처음부터 있던 것
		return have - _counted("build", t)
	if s["type"] == "clear" and t in UNIQUE_OBSTACLES:
		return _cleared(t) - _counted("clear", t)
	if s["type"] == "gather" and t in ["cave", "airplane"]:
		for o in obstacles.values():
			if o["type"] == t and bool(o.get("done1", false)):
				return 1
	return 0


## 끝낸 퀘스트들이 이미 세어 간 수
func _counted(type: String, t: String, isl: String = "") -> int:
	var c := 0
	for qid in done_quests:
		if not Data.quest_by_id.has(qid):
			continue
		if isl != "" and str(Data.quest_by_id[qid].get("island", Data.HOME)) != isl:
			continue
		for s in Data.quest_by_id[qid]["steps"]:
			if s["type"] == type and str(s["target"]) == t:
				c += int(s["count"])
	return c


## 열린 땅에 처음 있던 것 가운데 지금 없는 수 = 치운 수 (예전 저장에도 그대로 통함)
var _cleared_memo := {}
var _cleared_key := -1


func _cleared(t: String) -> int:
	var key := obstacles.size() * 1000003 + areas.size()
	if key != _cleared_key:
		_cleared_key = key
		_cleared_memo.clear()
		for o in Data.objects.get("obstacles", []):
			if str(o[0]) in UNIQUE_OBSTACLES and not obstacles.has(int(o[3])) and is_unlocked(int(o[1]), int(o[2])):
				_cleared_memo[str(o[0])] = int(_cleared_memo.get(str(o[0]), 0)) + 1
	return int(_cleared_memo.get(t, 0))


func step_progress(q: Dictionary, i: int) -> int:
	var s: Dictionary = q["steps"][i]
	if s["type"] == "upgrade":
		var c := 0
		for b in buildings:
			if b["type"] == s["target"] and int(b["level"]) >= int(s["level"]):
				c += 1
		return min(c, int(s["count"]))
	if s["type"] == "have":          # 창고에 모아 두기
		return mini(amount(s["target"]), int(s["count"]))
	if s["type"] == "send" and s.has("to"):
		var before := 0      # 같은 섬으로 보낸 앞 퀘스트 몫은 뺌
		for qid in done_quests:
			for t in Data.quest_by_id.get(qid, {}).get("steps", []):
				if t["type"] == "send" and t.get("to", "") == s["to"] and t["target"] == s["target"]: before += int(t["count"])
		return clampi(int(stats.get("send_%s>%s" % [s["target"], s["to"]], 0)) - before, 0, int(s["count"]))
	if s["type"] == "send":
		return clampi(int(stats.get("send_" + str(s["target"]), 0)) - _counted("send", str(s["target"])), 0, int(s["count"]))
	if s["type"] == "receive":
		return clampi(int(stats.get("recv_%s_%s" % [Data.island, s["target"]], 0)) - _counted("receive", str(s["target"]), str(q.get("island", ""))), 0, int(s["count"]))
	if s["type"] == "expand":
		var t := territory_by_id(s["target"])
		return 1 if (not t.is_empty() and territory_open(t)) else 0
	var prog: Array = active_quests.get(q["id"], [])
	var p: int = int(prog[i]) if i < prog.size() else 0
	if p < int(s["count"]):
		p = mini(int(s["count"]), maxi(p, _done_before(s)))
	# 섬에 남은 장애물이 모자라 끝낼 수 없게 되면(퀘스트가 나오기 전에 미리 치운 경우) 그 걸음은 끝난 것으로 침
	if s["type"] == "clear" and p + obstacles_left(str(s["target"]).split("|")) < int(s["count"]):
		return int(s["count"])
	if s["type"] == "find" and p < int(s["count"]):
		var possible := false
		for src in str(s["from"]).split("|"):
			if _find_source_possible(src):
				possible = true
				break
		if not possible:
			return int(s["count"])
	return p


## 섬 전체(잠긴 땅 포함)에 남은 그 종류 장애물 수
var _ocount := {}
var _ocount_key := -1
func obstacles_left(types: Array) -> int:
	for t in types:                  # 돌아다니는 녀석은 언제든 또 나타남
		if str(t) in WALKERS: return 999
	var key := obstacles.size() * 1000003 + next_uid + areas.size() * 7919
	if key != _ocount_key:   # 장애물이 늘거나 줄었을 때만 다시 셈
		_ocount_key = key
		_ocount.clear()
		for o in obstacles.values():
			# 앞으로라도 손댈 수 있는 것만 (열린 땅이나 탐험할 영토 안). 섬 밖 장식 숲은 뺌
			var ox := int(o["x"]); var oy := int(o["y"])
			if not is_unlocked(ox, oy) and territory_at(ox, oy).is_empty():
				continue
			var t := str(o["type"])
			_ocount[t] = int(_ocount.get(t, 0)) + 1
	var c := 0
	for t in types:
		c += int(_ocount.get(str(t), 0))
	return c


## 퀘스트 아이템이 나올 일이 아직 남아 있는지
func _find_source_possible(src: String) -> bool:
	var p := src.split(":")
	if p.size() < 2:
		return true
	match p[0]:
		"clear":
			return obstacles_left([p[1]]) > 0
		"upgrade":
			if not Data.building_defs.has(p[1]):
				return false
			var def: Dictionary = Data.building_defs[p[1]]
			var mc := max_count(def)
			if mc < 0 or owned(p[1]) < mc:
				return true
			for b in buildings:
				if b["type"] == p[1] and int(b["level"]) < def["levels"].size():
					return true
			return false
	return true


func quest_complete(q: Dictionary) -> bool:
	if not q["implemented"]:
		return false
	for i in q["steps"].size():
		if step_progress(q, i) < int(q["steps"][i]["count"]):
			return false
	return true


func check_quests() -> void:
	var done: Array = []
	for qid in quest_order:
		if active_quests.has(qid) and quest_complete(Data.quest_by_id[qid]):
			done.append(qid)
	for qid in done:
		complete_quest(Data.quest_by_id[qid], true)


func complete_quest(q: Dictionary, with_reward: bool) -> void:
	if not active_quests.has(q["id"]):
		return
	active_quests.erase(q["id"])
	quest_order.erase(q["id"])
	done_quests.append(q["id"])
	if with_reward:
		give(q["reward"])
		Snd.play("quest")
		quest_done.emit(q["id"])
	refresh_quests()


func refresh_quests() -> void:
	for q in Data.quests:
		var id: String = q["id"]
		if id in done_quests or active_quests.has(id):
			continue
		var ok := level >= int(q["minLevel"])
		for a in q["after"]:
			if not (str(a) in done_quests):
				ok = false
		if ok and quest_here(q):
			var arr: Array = []
			arr.resize(q["steps"].size()); arr.fill(0)
			active_quests[id] = arr
			quest_order.append(id)
	var done: Array = []
	for qid in quest_order:
		if active_quests.has(qid) and quest_complete(Data.quest_by_id[qid]):
			done.append(qid)
	for qid in done:
		complete_quest(Data.quest_by_id[qid], true)


# ================================================================ 저장 / 불러오기
func _island_state() -> Dictionary:
	var ol: Array = []
	for o in obstacles.values():
		if is_unlocked(int(o["x"]), int(o["y"])):
			ol.append(o)
	var ar: Array = []
	for t in Data.territories:      # 연 영토 이름으로 저장 (시작 땅은 늘 열려 있음)
		if territory_open(t):
			ar.append(t["id"])
	var aq := {}
	for qid in quest_order:
		if active_quests.has(qid):
			aq[qid] = active_quests[qid]
	return {"food": food, "wood": wood, "stone": stone, "lumber": lumber, "cutStone": cut_stone, "marble": marble, "sand": sand, "cutMarble": cut_marble,
		"areas": ar, "buildings": buildings.duplicate(), "obstacles": ol, "active": aq, "order": quest_order,
		"explore": explore, "npcHome": [npc_home.x, npc_home.y], "profHome": [prof_home.x, prof_home.y], "decor2": true, "stored": stored.duplicate(true)}


func save_game() -> bool:
	if editing: return false      # 편집 중엔 "저장"을 눌러야 저장
	var o := _island_state()
	saved_at = Time.get_unix_time_from_system()
	o.merge({"v": SAVE_VERSION, "at": saved_at, "island": Data.island, "others": other_islands, "ships": shipments, "gold": gold, "bag": bag, "daily": daily, "drum": drum_until, "stats": stats, "claimed": claimed,
		"murlodAt": murlod_at, "xp": xp, "level": level, "clock": clock, "speed": speed, "nextUid": next_uid,
		"done": done_quests, "seen": seen_quests, "maxZoom": allow_max_zoom})
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null: return false
	f.store_string(JSON.stringify(o))
	return true


func load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not (d is Dictionary) or int(d.get("v", 0)) != SAVE_VERSION:
		return false
	var isl := str(d.get("island", Data.HOME))
	if Data.island_info(isl).is_empty():
		return false
	if isl != Data.island:
		Data.load_island(isl)
	shipments = d.get("ships", []) if d.get("ships", []) is Array else []
	other_islands = d.get("others", {}) if d.get("others", {}) is Dictionary else {}
	saved_at = float(d.get("at", 0.0)); gold = int(d["gold"]); bag = d.get("bag", {}); daily = d.get("daily", {}); drum_until = float(d.get("drum", 0.0)); murlod_at = float(d.get("murlodAt", 0.0))
	xp = int(d["xp"]); level = int(d["level"]); clock = float(d["clock"]); speed = int(d.get("speed", 10))
	next_uid = int(d["nextUid"]); allow_max_zoom = bool(d.get("maxZoom", false))
	done_quests = []
	for q in d.get("done", []):
		done_quests.append(str(q))
	seen_quests = []
	for q in d.get("seen", []):
		seen_quests.append(str(q))
	_apply_island(d)
	_load_stats(d)
	refresh_quests()
	return true


## 저장된 섬 하나를 지금 섬으로 펼침
func _apply_island(d: Dictionary) -> void:
	food = int(d["food"]); wood = int(d["wood"])
	stone = int(d.get("stone", 0)); lumber = int(d.get("lumber", 0)); cut_stone = int(d.get("cutStone", 0)); marble = int(d.get("marble", 0)); sand = int(d.get("sand", 0)); cut_marble = int(d.get("cutMarble", 0))
	areas.clear()
	areas.append(Data.start_frame)
	var old_boxes: Array = []        # 예전 저장: 영토가 화면에서 마름모이던 때의 칸 네모
	for a in d["areas"]:
		if a is String:
			var tt := territory_by_id(a)
			if not tt.is_empty():
				areas.append(tt["area"])
			continue
		old_boxes.append(Rect2i(int(a[0]), int(a[1]), int(a[2]) - int(a[0]), int(a[3]) - int(a[1])))
		for tt in Data.territories:
			var o: Array = tt["old"]
			if o.size() == 4 and int(o[0]) == int(a[0]) and int(o[1]) == int(a[1]):
				areas.append(tt["area"])
	stored = []
	for b in d.get("stored", []):
		if Data.building_defs.has(str(b["type"])):
			stored.append({"uid": int(b["uid"]), "type": str(b["type"]), "level": int(b["level"]), "tax": float(b.get("tax", 0.0)), "wish": float(b.get("wish", 0.0))})
	buildings.clear()
	for b in d["buildings"]:
		if not Data.building_defs.has(str(b["type"])):
			continue
		buildings.append({"uid": int(b["uid"]), "type": str(b["type"]), "x": int(b["x"]), "y": int(b["y"]),
			"level": int(b["level"]), "state": str(b["state"]), "jobStart": float(b["jobStart"]), "jobEnd": float(b["jobEnd"]),
			"jobWorkers": int(b["jobWorkers"]), "dealId": str(b.get("dealId", "")), "taxAt": float(b.get("taxAt", 0.0)),
			"jobDur": float(b.get("jobDur", 0.0)), "arrived": 0, "wishAt": float(b.get("wishAt", 0.0))})
	obstacles.clear()
	for o in d["obstacles"]:
		if not Data.obstacle_defs.has(str(o["type"])) or str(o["type"]) in REMOVED_OBSTACLES:
			continue
		var ob := _new_obstacle(int(o["uid"]), str(o["type"]), int(o["x"]), int(o["y"]))
		ob["state"] = str(o["state"]); ob["jobStart"] = float(o["jobStart"]); ob["jobEnd"] = float(o["jobEnd"])
		ob["jobWorkers"] = int(o["jobWorkers"]); ob["jobDur"] = float(o.get("jobDur", 0.0))
		if bool(o.get("done1", false)): ob["done1"] = true
		if bool(o.get("chicken", false)): ob["chicken"] = true
		obstacles[int(ob["uid"])] = ob
	_add_scenery(old_boxes)
	_place_story()
	var nh: Array = d.get("npcHome", [-1, -1])
	npc_home = Vector2(float(nh[0]), float(nh[1]))
	var ph: Array = d.get("profHome", [-1, -1])
	prof_home = Vector2(float(ph[0]), float(ph[1]))
	explore = d.get("explore", {}) if d.get("explore", {}) is Dictionary else {}
	# 저장 당시 걸어가던 일은 다시 걸어가게
	for j in buildings + obstacles.values() + ([explore] if not explore.is_empty() else []):
		if float(j.get("jobStart", 0.0)) < 0.0:
			j["arrived"] = 0
	active_quests.clear(); quest_order.clear()
	for qid in d.get("order", []):
		var k := str(qid)
		if Data.quest_by_id.has(k) and d["active"].has(k):
			var q: Dictionary = Data.quest_by_id[k]
			var arr: Array = []
			var src: Array = d["active"][k]
			for i in q["steps"].size():
				arr.append(int(src[i]) if i < src.size() else 0)
			active_quests[k] = arr
			quest_order.append(k)
	_cleared_key = -1
	_rebuild_grid()
	if not old_boxes.is_empty():
		_move_inside()
	if not d.has("decor2"):          # 예전 저장: 배경에 그려져 있던 횃불·의자를 진짜 장식으로 몇 개만
		_starter_decor()


# ================================================================ 업적 (원작 숫자·보상)
func _stat(k: String, v: int = 1) -> void:
	stats[k] = int(stats.get(k, 0)) + v


func _count_event(type: String, target: String) -> void:
	match type:
		"build":
			_stat("build")
			if Data.building_defs[target]["category"] == "decor": _stat("decor")
			if target == "warehouse": _stat("warehouse")
		"clear":
			match target:
				"bush": _stat("bush")
				"tree", "apple_tree", "big_tree": _stat("tree")
				"stone", "big_stone", "huge_stone": _stat("stone")
				"chest", "chest_jamboa": _stat("treasure")
				"murlod": _stat("murlod")
				"gold_vein": _stat("mine")
		"gather":
			if target == "airplane": _stat("airplane")
		"wish":
			if target == "ancient_bar": _stat("wish_bar")
		"tax":
			_stat("profit")
		"dealdone":
			_stat("profit")
			var cat: String = Data.building_defs[target]["category"]
			if cat == "production": _stat("production")
			elif cat == "trade": _stat("trade")
			match target:
				"patch": _stat("patch")
				"ancient_bar": _stat("bar")
				"chicken_lair": _stat("lair")


## 예전 저장에는 횟수가 없음: 지금 마을에 보이는 만큼은 이미 한 것으로 셈
func _load_stats(d: Dictionary) -> void:
	stats = {}; claimed = {}
	var ss: Variant = d.get("stats", null)
	if ss is Dictionary:
		for k in ss.keys(): stats[str(k)] = int(ss[k])
		var cc: Variant = d.get("claimed", {})
		if cc is Dictionary:
			for k in cc.keys(): claimed[str(k)] = int(cc[k])
		return
	for b in buildings:
		if b["type"] == "main": continue
		_stat("build")
		if bdef(b)["category"] == "decor": _stat("decor")
		if b["type"] == "warehouse": _stat("warehouse")
	stats["gold"] = gold


func ach_value(id: String) -> int:
	match id:
		"level": return level
		"people": return population()
		"territory": return max(0, areas.size() - 1)
		"wood": return int(stats.get("res_wood", 0))
		"stone_res": return int(stats.get("res_stone", 0))
		"lumber": return int(stats.get("res_lumber", 0))
		"cut_stone": return int(stats.get("res_cut_stone", 0))
	return int(stats.get(id, 0))


## 받을 수 있는 업적 수
func ach_ready(a: Dictionary) -> bool:
	var i := int(claimed.get(a["id"], 0))
	return i < a["tiers"].size() and ach_value(a["id"]) >= int(a["tiers"][i]["count"])


func ach_ready_count() -> int:
	var c := 0
	for a in Data.achievements:
		if ach_ready(a): c += 1
	return c


## 지금 받을 수 있는 단계 전부 (여러 단계를 한꺼번에 넘었을 수도 있음)
func ach_all(a: Dictionary) -> Array:
	var out: Array = []
	for i in range(int(claimed.get(a["id"], 0)), a["tiers"].size()):
		if ach_value(a["id"]) < int(a["tiers"][i]["count"]): break
		out.append(a["tiers"][i])
	return out


func claim_all_ach() -> void:
	var gold := 0; var x := 0
	for a in Data.achievements:
		var l := ach_all(a)
		if l.is_empty(): continue
		claimed[a["id"]] = int(claimed.get(a["id"], 0)) + l.size()
		for t in l:
			gold += int(t["gold"]); x += int(t["xp"])
	if gold + x == 0: return
	give({"gold": gold, "xp": x})
	Snd.play("quest")
	save_game()


func claim_ach(a: Dictionary) -> bool:
	if not ach_ready(a): return false
	var i := int(claimed.get(a["id"], 0))
	claimed[a["id"]] = i + 1
	var t: Dictionary = a["tiers"][i]
	give({"gold": int(t["gold"]), "xp": int(t["xp"])})
	Snd.play("quest")
	save_game()
	return true


# ================================================================ 오늘의 부탁 (날마다 셋, 하고 싶을 때만)
var _daily_ms := -100000

func daily_open() -> bool:
	return level >= int(Data.daily.get("minLevel", 6))


func daily_def(id: String) -> Dictionary:
	for e in Data.daily.get("list", []):
		if str(e["id"]) == id: return e
	return {}


## 날짜가 바뀌었으면 새 부탁 셋. 다 해 놓고 안 받은 것은 저절로 받음
func daily_check(day: String = "") -> void:
	if day == "":
		if Time.get_ticks_msec() - _daily_ms < 5000: return
		_daily_ms = Time.get_ticks_msec()
		day = Time.get_date_string_from_system()
	if not daily_open() or str(daily.get("day", "")) == day: return
	var old: Array = []
	for i in daily.get("list", []).size():
		old.append(str(daily["list"][i]["id"]))
		claim_daily(i)
	claim_daily_bonus()
	var pool: Array = []; var again: Array = []   # 어제 것은 모자랄 때만 다시
	for e in Data.daily["list"]:
		if _daily_can(e): (again if str(e["id"]) in old else pool).append(str(e["id"]))
	pool.shuffle(); again.shuffle()
	pool += again
	var list: Array = []
	var slots: Array = Data.daily["slots"]
	for i in mini(int(Data.daily["count"]), pool.size()):
		var sl: Array = slots[i % slots.size()]
		list.append({"id": pool[i], "have": 0, "item": str(sl[randi() % sl.size()]), "got": false})
	daily = {"day": day, "list": list, "bonus": false}


## 지금 할 수 있는 부탁인지: 필요한 건물이나 물체가 어느 섬에든 있어야 함
func _daily_can(e: Dictionary) -> bool:
	var need := str(e.get("need", ""))
	if need != "":
		var blds: Array = buildings.duplicate()
		for k in other_islands: blds += other_islands[k].get("buildings", [])
		return blds.any(func(b): return str(b["type"]) in need.split("|") and int(b["level"]) >= 1)
	if e.has("needObs"):
		return obstacles.values().any(func(o): return o["type"] == e["needObs"] and is_unlocked(int(o["x"]), int(o["y"])) and str(odef(o)["needQuest"]) in ["", "null"])
	return true


func _daily_event(type: String, target: String) -> void:
	for t in daily.get("list", []):
		var e := daily_def(str(t["id"]))
		if e.is_empty() or str(e["type"]) != type or not (str(e["target"]) in ["*", target]): continue
		if int(t["have"]) >= int(e["count"]): continue
		t["have"] = int(t["have"]) + 1
		if int(t["have"]) >= int(e["count"]):
			message.emit("오늘의 부탁 '%s' 끝! 퀘스트 창에서 보상을 받으세요" % str(e["title"]))
			Snd.play("quest", -4.0)


func daily_ready(i: int) -> bool:
	var t: Dictionary = daily["list"][i]
	var e := daily_def(str(t["id"]))
	return not e.is_empty() and not bool(t["got"]) and int(t["have"]) >= int(e["count"])


func daily_done_count() -> int:
	return daily.get("list", []).filter(func(t): return bool(t["got"])).size()


func daily_bonus_ready() -> bool:
	var n: int = daily.get("list", []).size()
	return n > 0 and not bool(daily.get("bonus", false)) and daily_done_count() >= n


func daily_ready_count() -> int:
	var c := 1 if daily_bonus_ready() else 0
	for i in daily.get("list", []).size():
		if daily_ready(i): c += 1
	return c


func daily_reward(bonus: bool = false) -> Dictionary:
	return {"gold": int(Data.daily["bonusGold"]) * level} if bonus else {"gold": int(Data.daily["gold"]) * level, "xp": maxi(int(Data.daily["xp"]) * level, int((xp_for_next() - xp_for_cur()) * 0.03))}


func claim_daily(i: int) -> bool:
	if not daily_ready(i): return false
	var t: Dictionary = daily["list"][i]
	t["got"] = true
	add_item(str(t["item"]))
	give(daily_reward())
	Snd.play("quest")
	save_game()
	return true


func claim_daily_bonus() -> bool:
	if not daily_bonus_ready(): return false
	daily["bonus"] = true
	add_item(str(Data.daily["bonusItem"]))
	give(daily_reward(true))
	Snd.play("quest")
	save_game()
	return true


# ================================================================ 소비 아이템
const PACKS := {"food_pack": "food", "wood_pack": "wood", "stone_pack": "stone"}
const HOURGLASS := 3600.0
const DRUM_TIME := 4.0 * 3600.0

func add_item(id: String, n: int = 1) -> void:
	bag[id] = int(bag.get(id, 0)) + n


func drum_on() -> bool:
	return clock < drum_until


func drum_bonus(r: Dictionary) -> Dictionary:
	if not drum_on() or not r.has("gold"): return r
	var o := r.duplicate()
	o["gold"] = int(ceil(int(r["gold"]) * 1.5))
	return o


## 모래시계로 앞당길 수 있는 일 (주민이 아직 걸어가는 중인 것은 뺌)
func _running_jobs() -> Array:
	var js: Array = buildings.filter(func(b): return b["state"] in ["construct", "upgrade", "deal"])
	js += obstacles.values().filter(func(o): return o["state"] == "work")
	if not explore.is_empty(): js.append(explore)
	return js.filter(func(j): return not is_waiting(j) and float(j["jobEnd"]) > clock)


func item_block(id: String) -> String:
	if int(bag.get(id, 0)) <= 0: return "가방에 없어요"
	if PACKS.has(id) and amount(PACKS[id]) >= capacity(): return "창고가 가득 찼어요"
	if id == "hourglass" and _running_jobs().is_empty(): return "지금 하고 있는 일이 없어요"
	if id == "feast_drum" and drum_on(): return "아직 북소리가 울리고 있어요"
	return ""


func use_item(id: String) -> bool:
	if item_block(id) != "": return false
	bag[id] = int(bag[id]) - 1
	if int(bag[id]) <= 0: bag.erase(id)
	if PACKS.has(id):
		var r := {PACKS[id]: maxi(100, int(capacity() * 0.25))}
		r[PACKS[id]] = mini(r[PACKS[id]], capacity() - amount(PACKS[id]))
		give(r)
		message.emit("%s 받았어요" % Data.fmt_res(r))
		Snd.play(_got_snd(r))
	elif id == "hourglass":
		for j in _running_jobs():
			j["jobStart"] = maxf(0.0, float(j["jobStart"]) - HOURGLASS)
			j["jobEnd"] = float(j["jobEnd"]) - HOURGLASS
		message.emit("시간이 1시간 훌쩍 지나갔어요")
		Snd.play("ready")
	elif id == "feast_drum":
		drum_until = clock + DRUM_TIME
		message.emit("둥둥둥! 4시간 동안 금화를 더 받아요")
		Snd.play("quest")
	save_game()
	return true


func reset_game() -> void:
	new_game()
	save_game()
