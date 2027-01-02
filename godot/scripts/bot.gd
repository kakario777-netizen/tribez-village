extends Node
## 자동 플레이 봇: 화면 없이 게임 규칙(Game)만으로 퀘스트를 끝까지 깨 보며 막히는 곳을 찾음
## 실행: godot --headless --path godot res://bot.tscn -- --bot-days=60
## 결과: 표준 출력에 "BOT ..." 줄과 마지막 "BOTREPORT {json}" 한 줄

var max_days := 60.0          # 게임 안 시간 한도 (일)
var stuck_hours := 72.0       # 이 시간 동안 퀘스트 하나도 못 깨면 "막힘"
var log_lines: Array = []
var quest_time: Dictionary = {}    # qid → 완료한 게임 시각(시간)
var level_time: Dictionary = {}    # 레벨 → 도달 시각(시간)
var problems: Array = []           # 규칙 위반 같은 이상 현상
var last_block: Dictionary = {}    # "퀘스트:단계" → 마지막으로 막힌 이유
var actions := 0
var _lv_seen := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bot-days="):
			max_days = float(a.substr(11))
	var sd := 3
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bot-seed="):
			sd = int(a.split("=")[1])
	seed(sd)
	Game.new_game()
	if "--bot-island2" in OS.get_cmdline_user_args():      # 1섬을 다 깬 상태에서 눈꽃 섬만 확인
		for q in Data.quests:
			if Game.quest_here(q): Game.done_quests.append(q["id"])
		for q in Data.quests:
			if str(q["id"]).begins_with("h_"): Game.done_quests.erase(q["id"])
		for b in Game.buildings:
			if b["type"] == "main": b["level"] = 5
			if b["type"] == "warehouse": b["level"] = 7
		Game.food = 1200; Game.wood = 900; Game.stone = 900; Game.lumber = 600; Game.cut_stone = 600
		for i in 3:      # 시험용 1섬 주민
			var at := _find_spot(Data.building_defs["hut"])
			var nb: Dictionary = Game._new_building("hut", at.x, at.y)
			nb["level"] = 4
			Game.buildings.append(nb); Game._rebuild_grid()
		Game.active_quests.clear(); Game.quest_order.clear()
		Game.level = 26; Game.xp = int(Data.xp_start[25]); Game.gold = 250000
		for a in OS.get_cmdline_user_args():      # --bot-upto=s_wake: 눈꽃 섬 이야기를 그 퀘스트까지 깬 것으로 치고 뒷부분만 빨리 확인
			if a.begins_with("--bot-upto="):
				skipped = true
				for q in Data.quests:
					if not (q["id"] in Game.done_quests): Game.done_quests.append(q["id"])
					if q["id"] == a.split("=")[1]: break
				var nxt: Array = Data.quests.filter(func(q): return not (q["id"] in Game.done_quests))
				Game.go_island(str(nxt[0].get("island", _other())) if not nxt.is_empty() else _other())
				if Data.island in ["mystery_shore", "ancestors_atoll"]:      # 3·4섬은 처음부터 직접
					var lv0 := 33 if Data.island == "mystery_shore" else 42
					Game.level = lv0; Game.xp = Game.xp_at(lv0); Game.gold = 200000 if lv0 == 33 else 500000
					Game.active_quests.clear(); Game.quest_order.clear(); Game.refresh_quests()
					break
				for t in Data.territories:
					if not Game.territory_open(t): Game.areas.append(t["area"])
				for o in Game.obstacles.values():      # 건너뛴 퀘스트에서 다 지은 것
					if o["type"] == "music_ruin": o["type"] = "music_house"
				for i in 4:
					var at := _find_spot(Data.building_defs["house"])
					var nb: Dictionary = Game._new_building("house", at.x, at.y)
					nb["level"] = 3
					Game.buildings.append(nb); Game._rebuild_grid()
				Game.active_quests.clear(); Game.quest_order.clear(); Game.refresh_quests()
				Game.level = 30; Game.xp = int(Data.xp_start[29])
	Game.quest_done.connect(func(q): quest_time[q] = Game.clock / 3600.0; _log("퀘스트 완료 %s (%s)" % [q, Data.quest_by_id[q]["title"]]))
	Game.level_up.connect(func(lv): level_time[lv] = Game.clock / 3600.0; _log("레벨 %d" % lv))
	_run.call_deferred()


func _log(t: String) -> void:
	var line := "[%6.1fh] %s" % [Game.clock / 3600.0, t]
	log_lines.append(line)
	print("BOT ", line)


func _run() -> void:
	var last_done_at := 0.0
	var last_done_n := -1
	var guard := 0
	while Game.clock < max_days * 86400.0 and guard < 400000:
		guard += 1
		if Game.level != _lv_seen:   # 레벨업 때 미뤄 둔 퀘스트 열기 (봇은 프레임을 안 넘기므로 직접)
			_lv_seen = Game.level
			Game.refresh_quests()
		_arrive_all()
		_harvest()
		for a in Data.achievements:
			while Game.claim_ach(a): actions += 1
		_do_quests()
		_economy()
		_check_rules()
		if Game.done_quests.size() != last_done_n:
			last_done_n = Game.done_quests.size()
			last_done_at = Game.clock
		if Game.done_quests.size() >= Data.quests.size():
			_log("모든 퀘스트 완료!")
			break
		if Game.quest_order.is_empty():      # 이 섬 할 일이 끝났으면 할 일이 있는 섬으로
			for e in Data.islands:
				if str(e["id"]) != Data.island and Game.quests_on(str(e["id"])) > 0:
					_log("섬 이동 → %s" % e["name"]); Game.go_island(str(e["id"]))
					if skipped and Data.island == "mystery_shore" and Game.main_level() < 5:      # 4섬부터 시작했으면 모래를 보낼 안개 해안에 있어야 할 것
						for b in Game.buildings:
							if b["type"] == "main": b["level"] = 8
							if b["type"] == "warehouse": b["level"] = 7
						for r in [["zeppelin_harbor", 2], ["sand_pit", 2], ["house", 4], ["house", 4], ["patch", 4]]:
							var at := _find_spot(Data.building_defs[r[0]])
							if at.x < 0: continue
							var nb: Dictionary = Game._new_building(r[0], at.x, at.y); nb["level"] = r[1]; Game.buildings.append(nb); Game._rebuild_grid()
						Game.food = 1500
					if skipped and Data.island == "marble_fjord" and Game.main_level() < 3:      # 건너뛰고 시작해 빈 섬이면 원래 있을 건물을 채움
						for b in Game.buildings:
							if b["type"] == "main": b["level"] = 5
							if b["type"] == "warehouse": b["level"] = 7
						for r in [["zeppelin_harbor", 2], ["marble_pit", 4], ["marble_pit", 3], ["house", 4], ["house", 4], ["nice_hut", 4], ["nice_hut", 4], ["patch", 4]]:
							var at := _find_spot(Data.building_defs[r[0]])
							if at.x < 0: continue
							var nb: Dictionary = Game._new_building(r[0], at.x, at.y); nb["level"] = r[1]; Game.buildings.append(nb); Game._rebuild_grid()
						Game.food = 1000
					break
		if Game.clock - last_done_at > stuck_hours * 3600.0:
			_log("막힘: %.0f시간 동안 퀘스트 진전 없음" % stuck_hours)
			break
		Game.tick(_next_dt())
	_report()
	var ok := Game.done_quests.size() >= Data.quests.size() and problems.is_empty()
	print("BOTRESULT %s 퀘스트 %d/%d · %.1f시간 · 레벨 %d · 문제 %d" % ["OK" if ok else "FAIL", Game.done_quests.size(), Data.quests.size(), Game.clock / 3600.0, Game.level, problems.size()])
	_write_md(ok)
	get_tree().quit(0 if ok else 1)


## 사람이 보는 요약 (GitHub Actions 결과 화면에 붙음): 레벨 속도, 오래 기다린 구간, 막힌 곳
func _write_md(ok: bool) -> void:
	var path := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--bot-md="): path = a.substr(9)
	if path == "": return
	var L := PackedStringArray()
	L.append("### %s 퀘스트 %d/%d · 게임 시간 %.1f시간 · 레벨 %d · 주민 %d · 문제 %d" % ["✅" if ok else "❌", Game.done_quests.size(), Data.quests.size(), Game.clock / 3600.0, Game.level, Game.population(), problems.size()])
	var lv := PackedStringArray()
	for k in level_time.keys(): lv.append("Lv%d %.1fh" % [int(k), float(level_time[k])])
	L.append("레벨 도달: " + " · ".join(lv))
	# 퀘스트 사이에 오래 기다린 구간 (지루한 곳 후보)
	var qs: Array = quest_time.keys()
	qs.sort_custom(func(a, b): return float(quest_time[a]) < float(quest_time[b]))
	var gaps: Array = []
	var prev := 0.0
	for q in qs:
		gaps.append([float(quest_time[q]) - prev, q]); prev = float(quest_time[q])
	gaps.sort_custom(func(a, b): return a[0] > b[0])
	L.append("")
	L.append("오래 기다린 퀘스트 (앞 퀘스트 끝나고 걸린 시간):")
	for g in gaps.slice(0, 5):
		L.append("- %s %s: %.1f시간" % [g[1], Data.quest_by_id[g[1]]["title"], g[0]])
	for qid in Game.quest_order:
		if Game.active_quests.has(qid):
			L.append("- 막힘 %s %s" % [qid, Data.quest_by_id[qid]["title"]])
	for pr in problems: L.append("- 문제: " + str(pr))
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f: f.store_string("\n".join(L) + "\n\n"); f.close()


# ---------------------------------------------------------------- 기본 동작
## 일꾼은 바로 도착한 것으로 침 (걷는 시간은 화면 연출)
func _arrive_all() -> void:
	var jobs: Array = []
	for b in Game.buildings:
		if Game.is_waiting(b) and int(b.get("jobWorkers", 0)) > 0 and b["state"] in ["construct", "upgrade", "deal"]:
			jobs.append(int(b["uid"]))
	for o in Game.obstacles.values():
		if o["state"] == "work" and Game.is_waiting(o):
			jobs.append(int(o["uid"]))
	if not Game.explore.is_empty() and Game.is_waiting(Game.explore):
		jobs.append(int(Game.explore["uid"]))
	for uid in jobs:
		var j := Game.job_by_uid(uid)
		for i in int(j.get("jobWorkers", 0)):
			Game.arrive(uid)


func _harvest() -> void:
	for b in Game.buildings.duplicate():
		if b["state"] == "ready":
			Game.collect(b); actions += 1
		if Game.tax_ready(b):
			Game.collect_tax(b); actions += 1
		if Game.wish_ready(b) and Game.can_afford(Game.WISHES[b["type"]][0]):
			Game.grant_wish(b); actions += 1


func _next_dt() -> float:
	var nxt := Game.clock + 600.0
	for b in Game.buildings:
		if b["state"] in ["construct", "upgrade", "deal"] and not Game.is_waiting(b):
			nxt = min(nxt, float(b["jobEnd"]))
		if Data.building_defs[b["type"]]["tax"].size() > 0 and int(b["level"]) >= 1 and b["state"] == "idle" and float(b["taxAt"]) > Game.clock:
			nxt = min(nxt, float(b["taxAt"]))
	for o in Game.obstacles.values():
		if o["state"] in ["work", "regrow"] and not Game.is_waiting(o):
			nxt = min(nxt, float(o["jobEnd"]))
	if not Game.explore.is_empty() and not Game.is_waiting(Game.explore):
		nxt = min(nxt, float(Game.explore["jobEnd"]))
	return clamp(nxt - Game.clock, 5.0, 600.0)


# ---------------------------------------------------------------- 퀘스트 따라가기
var skipped := false
var need_workers := 0   # 퀘스트가 일꾼이 모자라 막혔을 때 비워 둘 일꾼 수


var hold_step := []   # 일꾼이 모자라 막힌 단계 [qid, i]: 일꾼이 모일 때까지 다른 일은 멈춤


func _do_quests() -> void:
	if not hold_step.is_empty() and Game.active_quests.has(hold_step[0]):
		var hq: Dictionary = Data.quest_by_id[hold_step[0]]
		var hi: int = hold_step[1]
		if Game.step_progress(hq, hi) < int(hq["steps"][hi]["count"]):
			var why := _do_step(hq["steps"][hi])
			if why.find("쉬는 일꾼") >= 0:
				need_workers = 99   # 아직 모자람: 이번엔 아무것도 새로 시작 안 함
				return
		hold_step = []
	need_workers = 0
	for qid in Game.quest_order.duplicate():
		if not Game.active_quests.has(qid):
			continue
		var q: Dictionary = Data.quest_by_id[qid]
		for i in q["steps"].size():
			var s: Dictionary = q["steps"][i]
			if Game.step_progress(q, i) >= int(s["count"]):
				continue
			var why := _do_step(s)
			if why != "":
				last_block["%s:%d" % [qid, i]] = why
				var m := RegEx.create_from_string("쉬는 일꾼 (\\d+)명").search(why)
				if m != null:
					need_workers = max(need_workers, int(m.get_string(1)))
					if hold_step.is_empty():
						hold_step = [qid, i]
					need_workers = 99   # 이 단계에 일꾼이 모일 때까지 다른 퀘스트·살림은 새로 시작 안 함
					return
			else:
				last_block.erase("%s:%d" % [qid, i])


func _do_step(s: Dictionary) -> String:
	var tgt := str(s["target"])
	match str(s["type"]):
		"build":
			return _build(tgt)
		"upgrade":
			var lv := int(s["level"])
			var have := 0
			for b in Game.buildings:
				if b["type"] == tgt and int(b["level"]) >= lv:
					have += 1
			for b in Game.buildings:
				if b["type"] == tgt and int(b["level"]) < lv and b["state"] == "idle" and int(b["level"]) >= 1:
					var why := Game.upgrade_block(b)
					if why == "":
						Game.upgrade(b); actions += 1
						return ""
					var hr = Game.bdef(b)["levels"][int(b["level"])]["reqHouse"]
					if hr is Dictionary and why.find("채를") >= 0 and _count_type(str(hr["type"])) < int(hr["count"]):
						return _build(str(hr["type"]))
					return "업그레이드 막힘: " + why
			if _count_type(tgt) < int(s["count"]):
				return _build(tgt)
			return "건설/업그레이드 진행 중"
		"deal":
			return _deal(tgt, str(s["deal"]))
		"clear", "gather":
			return _work_obstacle(tgt.split("|"))
		"have":
			if Game.capacity() < int(s["count"]): return "부족: 창고"
			return _deal({"lumber": "lumber_mill", "stone": "quarry", "food": "patch"}.get(tgt, "patch"), "")
		"tax", "wish":
			if _count_type(tgt) == 0:
				return _build(tgt)
			return ""
		"expand":
			var t := Game.territory_by_id(tgt)
			var why := Game.explore_block(t)
			if why == "":
				Game.start_explore(t); actions += 1
			return why
		"visit":
			return "" if Game.go_island(tgt) else "섬 이동 막힘"
		"send":
			for b in Game.buildings:
				if b["type"] == "zeppelin_harbor" and int(b["level"]) >= 1:
					var dst := str(s.get("to", _other()))
					return "" if Game.send_ship(b, dst, tgt, 100) else "비행선: " + Game.ship_block(b, dst, tgt, 100)
			return _build("zeppelin_harbor")
		"receive":
			return "비행선 기다리는 중"
		"chicken":
			if not Game.has_chicken():
				return _build("chicken_lair")
			return _work_obstacle(Game.WALKERS)
		"find":
			var last := ""
			for src in str(s["from"]).split("|"):
				var why := _find_from(src)
				if why == "":
					return ""
				last = why
			return last
	return "모르는 단계 종류: " + str(s["type"])


## 퀘스트 아이템이 나오는 일 하나 해 보기 ("tax:hut", "clear:bush" 같은 출처)
func _find_from(src: String) -> String:
	var p := src.split(":")
	if p.size() >= 2:
			match p[0]:
				"tax", "wish":
					if _count_type(p[1]) == 0: return _build(p[1])
					return ""
				"clear", "gather":
					return _work_obstacle([p[1]])
				"deal", "dealdone":
					return _deal(p[1], p[2] if p.size() > 2 else "")
				"build":
					return _build(p[1])
				"upgrade":
					for b in Game.buildings:
						if b["type"] == p[1] and Game.upgrade_block(b) == "":
							Game.upgrade(b); actions += 1
							return ""
					return "업그레이드할 %s 없음" % p[1]
				"chicken":
					return _work_obstacle(Game.WALKERS)
				"expand":
					return "탐험 중 찾기"
	return "모르는 find 출처: " + src


func _count_type(t: String) -> int:
	var c := 0
	for b in Game.buildings:
		if b["type"] == t:
			c += 1
	return c


func _build(id: String) -> String:
	if not Data.building_defs.has(id):
		return "건물 정의 없음: " + id
	var def: Dictionary = Data.building_defs[id]
	var why := Game.build_block(def)
	if why != "":
		# 집이 부족해 행복도가 모자라면 행복 건물부터
		if Game.happy_need(def) > 0 and not Game.buildings.any(func(b): return b["state"] == "construct" and int(Game.bdef(b)["levels"][0]["happiness"]) > 0):
			for hid in ["cafeteria", "school", "altar", "cauldron", "idol", "pretty_bush", "bench", "flowerbed"]:
				if Data.building_defs.has(hid) and _build(hid) == "": break
		return "건설 막힘(%s): %s" % [id, why]
	var spot := _find_spot(def)
	if spot.x < 0:
		return "건설 막힘(%s): 놓을 자리 없음" % id
	if Game.build(def, spot.x, spot.y):
		actions += 1
		_log("건설 %s (%d,%d)" % [id, spot.x, spot.y])
		return ""
	return "건설 실패: " + id


func _find_spot(def: Dictionary) -> Vector2i:
	for a in Game.areas:
		for c in Data.area_tiles(a):
			if Game.can_place(def, c.x, c.y):
				return c
	return Vector2i(-1, -1)


func _deal(btype: String, did: String) -> String:
	var any := false
	for b in Game.buildings:
		if b["type"] != btype or int(b["level"]) < 1:
			continue
		any = true
		if b["state"] != "idle":
			continue
		for d in Data.building_defs[btype]["deals"]:
			if did != "" and d["id"] != did:
				continue
			var why := Game.deal_block(b, d)
			if why == "":
				Game.start_deal(b, d); actions += 1
				return ""
			if did != "" and why.find("건물") == 0 and Game.upgrade_block(b) == "":   # 거래에 필요한 레벨까지 올림
				Game.upgrade(b); actions += 1
				return ""
			if did != "" and why.find("건물") == 0:
				why += " / " + Game.upgrade_block(b)   # 올리는 데 모자란 것도 알림
			if did != "":
				return "거래 막힘(%s:%s): %s" % [btype, did, why]
	if not any:
		return _build(btype) if _count_type(btype) == 0 else "짓는 중(%s)" % btype
	return "거래할 빈 건물 없음(%s)" % btype


func _work_obstacle(types: Array) -> String:
	var last := "장애물 없음: " + "|".join(types)
	for o in Game.obstacles.values():
		if not (str(o["type"]) in types):
			continue
		if not Game.is_unlocked(int(o["x"]), int(o["y"])):
			continue
		var why := Game.obstacle_block(o)
		if why == "":
			Game.work_obstacle(o); actions += 1
			return ""
		last = "장애물 막힘(%s): %s" % [o["type"], why]
	return last


# ---------------------------------------------------------------- 살림 (퀘스트와 별개로 자원 모으기)
func _economy() -> void:
	if need_workers >= 99:
		return   # 일꾼을 모으는 중
	var short := {}   # 퀘스트가 모자라다고 한 자원
	for k in last_block.keys():
		for rr in ["lumber", "cut_stone", "marble", "sand", "cut_marble"]:   # 만드는 데 오래 걸리는 것은 따로 챙김
			if str(last_block[k]).find("부족") >= 0 and _lacks(str(last_block[k]), rr): short[rr] = true
	var low := short.duplicate()   # 창고를 올릴 때는 퀘스트가 모자라다는 음식·돌도 아낌
	for k in last_block.keys():
		for rr in ["food", "stone"]:
			if str(last_block[k]).find("부족") >= 0 and _lacks(str(last_block[k]), rr) and int(Game.get(rr)) < Game.capacity() * 0.6: low[rr] = true
	# 0) 창고가 작아 퀘스트 비용을 못 담으면 창고부터
	for k in last_block.keys():
		if str(last_block[k]).find("부족") >= 0:
			for b in Game.buildings:
				if b["type"] == "warehouse" and Game.upgrade_block(b) == "" and not _uses_short(b, low):
					Game.upgrade(b); actions += 1
					_log("창고 업그레이드 → %d" % (int(b["level"]) + 1))
			# 창고가 가득 찼는데도 모자라면 (올릴 수 없으면) 창고를 하나 더 짓기
			# 모자란 그 자원이 창고에 꽉 찼을 때만 (다른 자원이 찼다고 짓지 않음)
			var full := false
			for r in ["food", "wood", "stone", "lumber", "cut_stone", "marble", "sand", "cut_marble"]:
				if _lacks(str(last_block[k]), r) and int(Game.get(r)) >= Game.capacity(): full = true
			if full and _count_type("warehouse") < 20 and Game.build_block(Data.building_defs["warehouse"]) == "":
				_build("warehouse")
			break
	if short.has("cut_stone") and _count_type("stone_mill") < 1:
		var sw := _build("stone_mill")
		if _lacks(sw, "lumber"):
			short["lumber"] = true; low["lumber"] = true
			if _count_type("lumber_mill") < 1: _build("lumber_mill")
	# 1) 본관·집은 올릴 수 있으면 올림 (사람이 하듯)
	for b in Game.buildings:
		var cat: String = Data.building_defs[b["type"]]["category"]
		if (b["type"] == "main" or cat == "house" or b["type"] in ["warehouse"]) and Game.upgrade_block(b) == "" and not _uses_short(b, low if b["type"] == "warehouse" else short):
			Game.upgrade(b); actions += 1
			_log("업그레이드 %s → %d" % [b["type"], int(b["level"]) + 1])
	# 2) 일꾼이 모자라면 집 늘리기
	if Game.free_workers() <= 2 and Game.population() < 14:      # 집 수 상한이 없으니 스스로 멈춤
		for hid in ["house", "nice_hut", "hut"]:
			if Data.building_defs.has(hid) and Game.build_block(Data.building_defs[hid]) == "":
				_build(hid)
				break
	# 3) 영토 탐험 (옆 영토 중 가장 싼 것)
	if Game.explore.is_empty():
		var cheapest: Dictionary = {}
		for t in Data.territories:
			if Game.explore_block(t) == "" and (cheapest.is_empty() or int(t["gold"]) < int(cheapest["gold"])):
				cheapest = t
		if not cheapest.is_empty() and Game.gold > int(cheapest["gold"]) * 2:
			Game.start_explore(cheapest); actions += 1
			_log("탐험 시작 %s" % cheapest["id"])
	# 4) 남는 일꾼으로 자원 모으기: 가장 모자란 자원(나무·돌·음식)을 먼저 채움
	var reserve: int = max(need_workers, 0 if Game.population() < 10 else 2)
	var cap := Game.capacity()
	var want := {}
	for k in ["food", "wood", "stone", "lumber", "cut_stone", "marble", "sand", "cut_marble"]:
		want[k] = 1.0 - float(Game.get(k)) / max(1.0, cap)   # 비어 있을수록 큼
	want["gold"] = 0.3 if Game.gold < 100000 else 0.01   # 넉넉하면 금화 벌이는 뒤로
	want["xp"] = 0.1
	for k in short.keys():
		want[k] = float(want.get(k, 0.0)) + 3.0
		var raw: String = {"lumber": "wood", "cut_stone": "stone", "cut_marble": "sand"}.get(k, "")   # 재료도 함께
		if raw != "": want[raw] = float(want[raw]) + 3.0
	for k in last_block.keys():   # 건물을 올리려는데 돌·나무가 모자라면 그것부터
		if str(last_block[k]).find(" / 부족") >= 0:
			for rr in ["wood", "stone"]:
				if _lacks(str(last_block[k]), rr): want[rr] = float(want[rr]) + 3.0
	if low.has("food"): want["food"] = float(want["food"]) + 3.0
	var keep := {}   # 퀘스트가 특정 거래를 원하는 건물은 다른 거래로 채우지 않음
	for qid in Game.quest_order:
		if not Game.active_quests.has(qid): continue
		var q: Dictionary = Data.quest_by_id[qid]
		for i in q["steps"].size():
			if q["steps"][i]["type"] == "deal" and q["steps"][i]["deal"] != "" and Game.step_progress(q, i) < int(q["steps"][i]["count"]): keep[q["steps"][i]["target"]] = true
			if q["steps"][i]["type"] == "upgrade" and Game.step_progress(q, i) < int(q["steps"][i]["count"]): keep[q["steps"][i]["target"]] = true   # 올릴 건물은 비워 둠
	var jobs: Array = []   # [점수, 종류, 대상, 거래]
	for b in Game.buildings:
		if b["state"] != "idle" or int(b["level"]) < 1 or (keep.has(b["type"]) and not (b["type"] == "lumber_mill" and short.has("lumber")) and not (b["type"] == "stone_mill" and short.has("cut_stone"))):
			continue
		for d in Data.building_defs[b["type"]]["deals"]:
			# 퀘스트에 모자란 음식·돌을 먹는 거래는 안 함 (그 거래로 만드는 것도 모자랄 때는 빼고)
			if d["cost"].keys().any(func(k): return low.has(k) and k != "gold") and not d["reward"].keys().any(func(k): return short.has(k)):
				continue
			if Game.deal_block(b, d) == "":
				jobs.append([_score(d["reward"], want) / max(60.0, float(d["time"])) * 600.0, "deal", b, d])
	for o in Game.obstacles.values():
		if o["type"] in ["hermit_hut", "raft", "raft_ruin", "stonehenge_ruin", "stonehenge_up", "music_ruin", "music_house", "ice_ship", "ice_ship_up", "leaf_ship", "captain_tent", "idol_broken", "idol_mended", "rockslide", "star_ship", "merchant_tent", "merchant_ruin", "mist_vent", "guardian_1", "guardian_2", "guardian_3", "guardian_4", "sister_1", "sister_2", "reef_bridge_x", "reef_bridge_y", "duri_ruin"]: continue
		var od := Game.odef(o)
		if od["persistent"] or o["type"] in ["airplane", "cave", "jamboa_ruin", "murlod_hut", "huge_stone", "gold_vein"]:
			if not od["persistent"]:
				continue
		if not Game.is_unlocked(int(o["x"]), int(o["y"])) or Game.obstacle_block(o) != "":
			continue
		jobs.append([_score(od["reward"], want) / max(60.0, float(od["time"])) * 600.0, "obs", o, null])
	# 퀘스트에 모자란 자원(목재·다듬은 돌)을 만드는 일은 금화 벌이보다 먼저
	for j in jobs:
		if j[1] != "deal": continue
		for k in short.keys():
			if j[3]["reward"].has(k):
				j[0] = float(j[0]) + 100000.0
	jobs.sort_custom(func(a, b): return a[0] > b[0])
	for j in jobs:
		if Game.free_workers() <= reserve:
			break
		var jw := int(j[3]["workers"]) if j[1] == "deal" else int(Game.odef(j[2])["workers"])
		if need_workers > 0 and Game.free_workers() - jw < need_workers:
			continue
		if j[0] <= 0.0:
			continue
		if j[1] == "deal":
			if Game.deal_block(j[2], j[3]) == "":
				Game.start_deal(j[2], j[3]); actions += 1
		elif Game.obstacle_block(j[2]) == "":
			Game.work_obstacle(j[2]); actions += 1


## 그 자원이 모자라다는 말인지 ("다듬은 돌"과 "돌"을 구분)
func _lacks(why: String, res: String) -> bool:
	if res == "stone": why = why.replace(str(Data.res_by_id["cut_stone"]["name"]), "")
	return why.find(str(Data.res_by_id[res]["name"])) >= 0


func _uses_short(b: Dictionary, short: Dictionary) -> bool:
	for k in Data.building_defs[b["type"]]["levels"][int(b["level"])]["cost"].keys():
		if short.has(k) and k != "gold": return true
	return false


func _score(r: Dictionary, want: Dictionary) -> float:
	var sc := 0.0
	for k in r.keys():
		sc += float(r[k]) * float(want.get(str(k), 0.05))
	return sc


# ---------------------------------------------------------------- 규칙 점검
func _check_rules() -> void:
	for k in ["gold", "food", "wood", "stone", "lumber", "cut_stone", "marble", "sand", "cut_marble"]:
		if int(Game.get(k)) < 0:
			_problem("%s 음수: %d" % [k, int(Game.get(k))])
	if Game.busy_workers() > Game.population():
		_problem("일하는 일꾼(%d)이 주민 수(%d)보다 많음" % [Game.busy_workers(), Game.population()])
	for k in ["food", "wood", "stone", "lumber", "cut_stone", "marble", "sand", "cut_marble"]:
		if not Data.snowy and int(Game.get(k)) > Game.capacity() + 1:   # 눈꽃 섬은 배에 실어 온 짐이 창고보다 많음
			_problem("%s가 창고 용량 초과: %d/%d" % [k, int(Game.get(k)), Game.capacity()])


func _problem(t: String) -> void:
	if t in problems:
		return
	problems.append(t)
	_log("문제: " + t)


# ---------------------------------------------------------------- 결과
func _report() -> void:
	var stuck: Array = []
	for qid in Game.quest_order:
		if not Game.active_quests.has(qid):
			continue
		var q: Dictionary = Data.quest_by_id[qid]
		var steps: Array = []
		for i in q["steps"].size():
			steps.append({"text": q["steps"][i]["text"], "progress": Game.step_progress(q, i), "count": int(q["steps"][i]["count"]),
				"block": last_block.get("%s:%d" % [qid, i], "")})
		stuck.append({"id": qid, "title": q["title"], "minLevel": int(q["minLevel"]), "steps": steps})
	var never: Array = []
	for q in Data.quests:
		if not (q["id"] in Game.done_quests) and not Game.active_quests.has(q["id"]):
			never.append(q["id"])
	var rep := {
		"hours": snappedf(Game.clock / 3600.0, 0.1), "level": Game.level, "done": Game.done_quests.size(), "total": Data.quests.size(),
		"actions": actions, "gold": Game.gold, "food": Game.food, "wood": Game.wood, "stone": Game.stone, "lumber": Game.lumber,
		"population": Game.population(), "happiness": Game.happiness(), "buildings": Game.buildings.size(), "areas": Game.areas.size(),
		"quest_hours": quest_time, "level_hours": level_time, "active": stuck, "not_started": never, "problems": problems,
	}
	var avail := {}
	for o in Game.obstacles.values():
		if Game.is_unlocked(int(o["x"]), int(o["y"])):
			var k := "%s/%s" % [o["type"], o["state"]]
			avail[k] = int(avail.get(k, 0)) + 1
	rep["unlocked_obstacles"] = avail
	var busy := []
	for b in Game.buildings:
		busy.append("%s L%d %s" % [b["type"], int(b["level"]), b["state"]])
	rep["building_list"] = busy
	rep["free_workers"] = Game.free_workers()
	rep["explore"] = Game.explore.duplicate()
	rep["clock"] = Game.clock
	var bw := []
	for b in Game.buildings:
		if int(b.get("jobWorkers", 0)) > 0 and b["state"] in ["construct", "upgrade", "deal"]:
			bw.append("%s %s w%d end%.0f wait%s" % [b["type"], b["state"], int(b["jobWorkers"]), float(b["jobEnd"]) - Game.clock, str(Game.is_waiting(b))])
	for o in Game.obstacles.values():
		if o["state"] == "work":
			bw.append("%s work w%d end%.0f wait%s" % [o["type"], int(o["jobWorkers"]), float(o["jobEnd"]) - Game.clock, str(Game.is_waiting(o))])
	rep["busy"] = bw
	var st := []
	for b in Game.buildings:
		if Game.is_waiting(b) and b["state"] == "deal":
			var u := int(b["uid"])
			st.append({"uid": u, "by_uid_same": Game.building_by_uid(u) == b, "obs_same_uid": Game.obstacles.has(u), "arrived": b.get("arrived"), "w": b.get("jobWorkers"), "deal": b.get("dealId")})
	rep["stuck_jobs"] = st
	var why := {}
	for b in Game.buildings:
		if b["type"] == "main": why["main_up"] = Game.upgrade_block(b)
	for hid in ["hut", "nice_hut", "house", "chicken_lair"]:
		why[hid] = Game.build_block(Data.building_defs[hid])
	rep["why"] = why
	print("BOTREPORT ", JSON.stringify(rep))


func _other() -> String:
	return "marble_fjord" if Data.island == Data.HOME else Data.HOME
