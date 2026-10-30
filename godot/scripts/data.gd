extends Node
## 게임 데이터 (팬위키 기반 JSON) + 지도 + 미리 계산한 배치. 자동 로드 이름: Data

const TW := 64.0
const TH := 32.0

var n: int = 384
var ox: float = 0.0
var oy: float = 70.0
var map_rows: PackedStringArray = PackedStringArray()
var obstacle_defs: Dictionary = {}
var building_defs: Dictionary = {}
var objects: Dictionary = {}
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


func load_all() -> void:
	var txt := FileAccess.get_file_as_string("res://data/map_ancients.txt")
	map_rows = txt.strip_edges().split("\n")
	n = map_rows.size()
	ox = n * 32.0
	var od: Variant = read_json("res://data/obstacles.json")
	if od is Dictionary:
		for o in od["list"]:
			obstacle_defs[o["id"]] = o
	var bd: Variant = read_json("res://data/buildings.json")
	if bd is Array:
		for b in bd:
			building_defs[b["id"]] = b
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


func bx(x: float, y: float) -> float:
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


func size_of(defs: Dictionary, id: String) -> Vector2i:
	if defs.has(id) and defs[id].has("size"):
		var s: Array = defs[id]["size"]
		return Vector2i(int(s[0]), int(s[1]))
	return Vector2i(1, 1)
