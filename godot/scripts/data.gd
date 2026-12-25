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
var features: Array = []
var achievements: Array = []       # [{id,icon,text,tiers:[{name,count,gold,xp}]}]
var xp_start: Array = []
var start_res: Dictionary = {}
var islands: Array = []
var territories: Array = []        # [{id,name,size,gold,workers,time,gems,area:Rect2i,est}]

var objects: Dictionary = {}       # 미리 계산한 시작 건물·장애물·숲
var decals: Dictionary = {}
var clouds: Array = []
var start_area: Rect2i = Rect2i()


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
		"happinessExempt": bool(b.get("happinessExempt", false)), "note": str(b.get("note", "")),
		"levels": levels, "tax": tax, "deals": deals,
	}


func load_all() -> void:
	var txt := FileAccess.get_file_as_string("res://data/map_ancients.txt")
	map_rows = txt.strip_edges().split("\n")
	n = map_rows.size()
	ox = n * 32.0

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
				"firstReward": res(o.get("firstReward", {})),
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
			var e := {"id": str(q["id"]), "title": str(q.get("title", "")), "after": q.get("after", []),
				"steps": steps, "reward": res(q.get("reward", {})), "implemented": bool(q.get("implemented", true)),
				"giver": str(q.get("giver", "aurora")), "desc": str(q.get("desc", "")),
				"minLevel": int(q.get("minLevel", 0))}
			quests.append(e)
			quest_by_id[e["id"]] = e
		givers = qd.get("givers", {})
		items = qd.get("items", {})

	var fd: Variant = read_json("res://data/features.json")
	if fd is Array:
		features = fd
	var ad: Variant = read_json("res://data/achievements.json")
	if ad is Dictionary:
		achievements = ad.get("list", [])
	var ld: Variant = read_json("res://data/levels.json")
	if ld is Dictionary:
		xp_start = ld.get("xpStart", [])
	var isl: Variant = read_json("res://data/islands.json")
	if isl is Dictionary:
		start_res = res(isl.get("start", {}))
		islands = isl.get("islands", [])
	var td: Variant = read_json("res://data/territories_ancients.json")
	if td is Dictionary:
		for t in td.get("territories", []):
			var a: Array = t.get("area", [0, 0, 0, 0])
			territories.append({"id": str(t.get("id", t.get("name", ""))), "name": str(t.get("name", "")),
				"size": str(t.get("size", "")), "gold": int(t.get("gold", 0)), "workers": int(t.get("workers", 0)),
				"time": parse_time(t.get("time", "0:00")), "gems": int(t.get("gems", 0)),
				"area": Rect2i(int(a[0]), int(a[1]), int(a[2]) - int(a[0]), int(a[3]) - int(a[1])), "est": bool(t.get("est", false))})

	var ob: Variant = read_json("res://data/objects_ancients.json")
	if ob is Dictionary:
		objects = ob
	var dc: Variant = read_json("res://data/decals_ancients.json")
	if dc is Dictionary:
		decals = dc
	var cl: Variant = read_json("res://data/clouds_ancients.json")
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
