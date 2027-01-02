extends Node
## 게임 데이터 (팬위키 기반 JSON) + 지도 + 미리 계산한 배치. 자동 로드 이름: Data
## 예전 안드로이드판 GameData.kt 를 옮긴 것 — JSON 의 빠진 값은 같은 기본값으로 채움

const T := 32.0          # 크기 기준 단위 (기본 px)
const TW := 64.0         # 정마름모 칸: 가로 64, 세로 32 (2:1)
const TH := 32.0

var n: int = 384
var ox: float = 0.0
var oy: float = 70.0
var map_rows: PackedStringArray = PackedStringArray()

var resources: Array = []          # [{id,name,emoji,storable,implemented}]
var res_by_id: Dictionary = {}
var buildings: Array = []          # 정리된 건물 정의 (아래 _norm_building)
var building_defs: Dictionary = {}
var obstacles: Array = []
var obstacle_defs: Dictionary = {}
var quests: Array = []
var quest_by_id: Dictionary = {}
var givers: Dictionary = {}
var items: Dictionary = {}
var daily: Dictionary = {}        # 오늘의 부탁 (data/daily.json)
var features: Array = []
var achievements: Array = []       # [{id,icon,text,tiers:[{name,count,gold,xp}]}]
var xp_start: Array = []
var happy_from := 4
var happy_start: Array = [0]
var start_res: Dictionary = {}
var islands: Array = []
var territories: Array = []        # [{id,name,size,gold,workers,time,area:Rect2i(x-y, x+y 좌표),old,est}]

var objects: Dictionary = {}       # 미리 계산한 시작 건물·장애물·숲
var decals: Dictionary = {}
var clouds: Array = []
var start_area: Rect2i = Rect2i()      # 시작 땅 물건 배치 기준 (칸 좌표 네모)
var start_frame: Rect2i = Rect2i()     # 시작 땅 영토 (화면에서 네모, 아래 '영토' 좌표)


func _ready() -> void:
	load_all()


func read_json(path: String) -> Variant:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("데이터 파일을 못 읽음: " + path)
		return null
	return JSON.parse_string(f.get_as_text())


## "m:ss" 또는 "h:mm:ss" → 초
func parse_time(s: Variant) -> float:
	var parts := str(s).strip_edges().split(":")
	var v: Array = []
	for p in parts:
		v.append(float(p) if p.is_valid_float() else 0.0)
	if v.size() == 3:
		return v[0] * 3600.0 + v[1] * 60.0 + v[2]
	if v.size() == 2:
		return v[0] * 60.0 + v[1]
	if v.size() == 1:
		return v[0]
	return 0.0


## {"gold": 10, "_note": ...} → 밑줄 키 빼고 정수로
func res(d: Variant) -> Dictionary:
	var out := {}
	if d is Dictionary:
		for k in d.keys():
			if not str(k).begins_with("_"):
				out[str(k)] = int(d[k])
	return out


func _norm_building(b: Dictionary) -> Dictionary:
	var size: Array = b.get("size", [1, 1])
	var levels: Array = []
	for l in b.get("levels", []):
		var hr = l.get("reqHouse", null)
		levels.append({
			"time": parse_time(l.get("time", "0:00")), "cost": res(l.get("cost", {})),
			"workers": int(l.get("workers", 0)), "reward": res(l.get("reward", {})),
			"villagers": int(l.get("villagers", 0)), "capacity": int(l.get("capacity", 0)),
			"happiness": int(l.get("happiness", 0)), "reqLevel": int(l.get("reqLevel", 0)),
			"reqHouse": hr if hr is Dictionary else null, "speedUp": int(l.get("speedUp", 1)),
		})
	var tax: Array = []
	for t in b.get("tax", []):
		tax.append({"time": parse_time(t.get("time", "0:00")), "reward": res(t.get("reward", {}))})
	var deals: Array = []
	for d in b.get("deals", []):
		deals.append({
			"id": str(d["id"]), "name": str(d.get("name", "")), "emoji": str(d.get("emoji", "")),
			"minLevel": int(d.get("minLevel", 1)), "reqLevel": int(d.get("reqLevel", 0)),
			"time": parse_time(d.get("time", "0:00")), "cost": res(d.get("cost", {})),
			"workers": int(d.get("workers", 1)), "reward": res(d.get("reward", {})), "speedUp": int(d.get("speedUp", 1)),
		})
	var mx = b.get("max", null)
	var mbm = b.get("maxByMain", null)
	return {
		"id": str(b["id"]), "name": str(b.get("name", "")), "nameEn": str(b.get("nameEn", "")),
		"emoji": str(b.get("emoji", "")), "category": str(b.get("category", "")),
		"w": int(size[0]), "h": int(size[1]),
		"max": (int(mx) if mx != null else -1), "maxByMain": (mbm if mbm is Array else []),
		"reqLevel": int(b.get("reqLevel", 1)), "reqMain": int(b.get("reqMain", 1)), "reqQuest": str(b.get("reqQuest", "")),
		"implemented": bool(b.get("implemented", true)), "buildable": bool(b.get("buildable", true)),
		"happinessExempt": bool(b.get("happinessExempt", false)), "note": str(b.get("note", "")), "onlyOn": str(b.get("onlyOn", "")), "road": bool(b.get("road", false)),
		"levels": levels, "tax": tax, "deals": deals,
	}


func load_all() -> void:
	var rs: Variant = read_json("res://data/resources.json")
	if rs is Array:
		for r in rs:
			var e := {"id": str(r["id"]), "name": str(r.get("name", "")), "emoji": str(r.get("emoji", "")),
				"storable": bool(r.get("storable", false)), "implemented": bool(r.get("implemented", true))}
			resources.append(e)
			res_by_id[e["id"]] = e

	var bd: Variant = read_json("res://data/buildings.json")
	if bd is Array:
		for b in bd:
			var nb := _norm_building(b)
			buildings.append(nb)
			building_defs[nb["id"]] = nb

	var od: Variant = read_json("res://data/obstacles.json")
	if od is Dictionary:
		for o in od.get("list", []):
			var size: Array = o.get("size", [1, 1])
			var e := {
				"id": str(o["id"]), "name": str(o.get("name", "")), "emoji": str(o.get("emoji", "")),
				"w": int(size[0]), "h": int(size[1]), "action": str(o.get("action", "치우기")),
				"time": parse_time(o.get("time", "0:10")), "cost": res(o.get("cost", {})),
				"workers": int(o.get("workers", 1)), "reward": res(o.get("reward", {})),
				"regrow": parse_time(o.get("regrow", "0")) if o.has("regrow") else 0.0,
				"persistent": bool(o.get("persistent", false)), "est": bool(o.get("est", false)),
				"implemented": bool(o.get("implemented", true)),
				"anchor": str(o.get("anchor", "")), "note": str(o.get("note", "")),
				"needQuest": str(o.get("needQuest", "")), "becomes": str(o.get("becomes", "")),
				"spawn": o.get("spawn", null), "firstCost": res(o.get("firstCost", {})),
				"firstTime": parse_time(o.get("firstTime", "0")) if o.has("firstTime") else 0.0,
				"firstReward": res(o.get("firstReward", {})), "walk": bool(o.get("walk", false)),      # walk: 고친 다리처럼 위로 걸어 다님
			}
			obstacles.append(e)
			obstacle_defs[e["id"]] = e

	var qd: Variant = read_json("res://data/quests.json")
	if qd is Dictionary:
		for q in qd.get("list", []):
			var steps: Array = []
			for s in q.get("steps", []):
				steps.append({"type": str(s.get("type", "")), "target": str(s.get("target", "")),
					"deal": (str(s["deal"]) if s.has("deal") else ""), "count": int(s.get("count", 1)),
					"level": int(s.get("level", 1)), "text": str(s.get("text", "")),
					"from": str(s.get("from", "")), "chance": float(s.get("chance", 0.35))})
				if s.has("fromIsland"): steps[-1]["fromIsland"] = str(s["fromIsland"])
				if s.has("to"): steps[-1]["to"] = str(s["to"])      # 비행선이 가야 할 섬
			var e := {"id": str(q["id"]), "title": str(q.get("title", "")), "after": q.get("after", []),
				"steps": steps, "reward": res(q.get("reward", {})), "implemented": bool(q.get("implemented", true)),
				"giver": str(q.get("giver", "aurora")), "desc": str(q.get("desc", "")),
				"minLevel": int(q.get("minLevel", 0)),
				"talk": q.get("talk", []), "talkDone": q.get("talkDone", [])}      # 이야기 장면
			if q.has("island"): e["island"] = str(q["island"])
			if q.has("chapter"): e["chapter"] = str(q["chapter"])
			quests.append(e)
			quest_by_id[e["id"]] = e
		givers = qd.get("givers", {})
		items = qd.get("items", {})

	var fd: Variant = read_json("res://data/features.json")
	if fd is Array:
		features = fd
	var dd: Variant = read_json("res://data/daily.json")
	if dd is Dictionary:
		daily = dd
	var ad: Variant = read_json("res://data/achievements.json")
	if ad is Dictionary:
		achievements = ad.get("list", [])
	var ld: Variant = read_json("res://data/levels.json")
	if ld is Dictionary:
		xp_start = ld.get("xpStart", [])
		happy_from = int(ld.get("happyFrom", 4)); happy_start = ld.get("happyStart", [0])
	var isl: Variant = read_json("res://data/islands.json")
	if isl is Dictionary:
		start_res = res(isl.get("start", {}))
		islands = isl.get("islands", [])
	load_island(HOME)


const HOME := "ancients"
var island := HOME                 # 지금 보고 있는 섬
var skin := ""                    # 섬마다 다른 그림 묶음 (sprites2d/<skin>, bake/<skin>). 1섬은 빈칸
var snowy := false                 # 눈 덮인 섬 (그림을 sprites2d/snow 에서 먼저 찾음)


func island_info(id: String) -> Dictionary:
	for e in islands:
		if str(e.get("id", "")) == id:
			return e
	return {}


## 섬 하나의 지도·영토·배치를 읽음 (다른 섬으로 건너갈 때마다 다시)
func load_island(id: String) -> void:
	var info := island_info(id)
	island = id
	snowy = bool(info.get("snow", false))
	skin = str(info.get("skin", "snow" if snowy else ""))
	var f0 := str(info.get("file", HOME))
	map_rows = FileAccess.get_file_as_string("res://data/map_%s.txt" % f0).strip_edges().split("\n")
	n = map_rows.size()
	ox = n * 32.0
	territories = []; objects = {}; decals = {}; clouds = []; _area_tiles = {}
	var td: Variant = read_json("res://data/territories_%s.json" % f0)
	if td is Dictionary:
		for t in td.get("territories", []):
			var a: Array = t.get("area", [0, 0, 0, 0])
			territories.append({"id": str(t.get("id", t.get("name", ""))), "name": str(t.get("name", "")),
				"size": str(t.get("size", "")), "gold": int(t.get("gold", 0)), "workers": int(t.get("workers", 0)),
				"time": parse_time(t.get("time", "0:00")),
				"area": Rect2i(int(a[0]), int(a[1]), int(a[2]) - int(a[0]), int(a[3]) - int(a[1])),
				"old": t.get("old", []), "est": bool(t.get("est", false))})
		var f: Array = td.get("startFrame", [0, 0, 0, 0])
		start_frame = Rect2i(int(f[0]), int(f[1]), int(f[2]) - int(f[0]), int(f[3]) - int(f[1]))

	var ob: Variant = read_json("res://data/objects_%s.json" % f0)
	if ob is Dictionary:
		objects = ob
	var dc: Variant = read_json("res://data/decals_%s.json" % f0)
	if dc is Dictionary:
		decals = dc
	var cl: Variant = read_json("res://data/clouds_%s.json" % f0)
	if cl is Array:
		clouds = cl
	if objects.has("start"):
		var s: Array = objects["start"]
		start_area = Rect2i(int(s[0]), int(s[1]), int(s[2]) - int(s[0]), int(s[3]) - int(s[1]))


# ---------------------------------------------------------------- 좌표
## 칸 좌표 → 화면(기본 px). 위에서 보는 네모 칸: x 오른쪽, y 아래쪽
func bx(x: float, y: float = 0.0) -> float:
	return (x - y) * 32.0 + ox


func by(x: float, y: float) -> float:
	return (x + y) * 16.0 + oy


## 화면(기본 px) 좌표 → 칸 좌표 (실수)
func to_tile(p: Vector2) -> Vector2:
	var u := (p.x - ox) / 32.0
	var v := (p.y - oy) / 16.0
	return Vector2((u + v) * 0.5, (v - u) * 0.5)


# ---------------------------------------------------------------- 영토: 칸은 마름모지만 영토는 화면에서 반듯한 네모
## 영토 네모는 (가로 = x-y, 세로 = x+y) 좌표. 칸 (x,y) 가 그 네모 안인지
func in_area(r: Rect2i, x: int, y: int) -> bool:
	return r.has_point(Vector2i(x - y, x + y))


var _area_tiles: Dictionary = {}


## 영토 안의 칸 전부 (지도 안쪽만, 한 번 구한 건 기억)
func area_tiles(r: Rect2i) -> Array:
	if _area_tiles.has(r):
		return _area_tiles[r]
	var out: Array = []
	for v in range(r.position.y, r.end.y):
		for u in range(r.position.x, r.end.x):
			if posmod(u + v, 2) != 0:
				continue
			var x := (v + u) / 2
			var y := (v - u) / 2
			if x >= 0 and y >= 0 and x < n and y < n:
				out.append(Vector2i(x, y))
	_area_tiles[r] = out
	return out


## 영토 네모의 화면(기본 px) 범위
func area_px(r: Rect2i) -> Rect2:
	return Rect2((r.position.x - 0.5) * 32.0 + ox, (r.position.y + 0.5) * 16.0 + oy, r.size.x * 32.0, r.size.y * 16.0)


## 두 영토가 변을 맞대고 있는지 (모서리만 닿은 건 아님)
func areas_touch(a: Rect2i, b: Rect2i) -> bool:
	var ox_ := mini(a.end.x, b.end.x) - maxi(a.position.x, b.position.x)
	var oy_ := mini(a.end.y, b.end.y) - maxi(a.position.y, b.position.y)
	return (ox_ > 1 and oy_ == 0) or (oy_ > 1 and ox_ == 0)


func tile(x: int, y: int) -> String:
	if y < 0 or y >= map_rows.size() or x < 0 or x >= map_rows[y].length():
		return "~"
	return map_rows[y][x]


func buildable(c: String) -> bool:
	return c == "," or c == "*" or c == "f"


func walkable(c: String) -> bool:
	return c == "," or c == "*" or c == "f" or c == "=" or c == "." or c == "b"


func size_of(defs: Dictionary, id: String) -> Vector2i:
	if defs.has(id):
		return Vector2i(int(defs[id]["w"]), int(defs[id]["h"]))
	return Vector2i(1, 1)


# ---------------------------------------------------------------- 표시용 글자
func fmt_time(sec: float) -> String:
	var s := int(max(0.0, sec))
	var h := s / 3600
	var m := (s % 3600) / 60
	var ss := s % 60
	if h > 0:
		return "%d:%02d:%02d" % [h, m, ss]
	return "%d:%02d" % [m, ss]


func fmt_num(v: int) -> String:
	if v >= 1000000000:
		return "%.1fB" % (v / 1000000000.0)
	if v >= 1000000:
		return "%.1fM" % (v / 1000000.0)
	if v >= 10000:
		return "%.1fK" % (v / 1000.0)
	return str(v)


func fmt_res(r: Dictionary) -> String:
	if r.is_empty():
		return "무료"
	var parts := PackedStringArray()
	for k in r.keys():
		var e: String = res_by_id[k]["name"] if res_by_id.has(k) else str(k)
		parts.append("%s %s" % [e, fmt_num(int(r[k]))])
	return ", ".join(parts)
