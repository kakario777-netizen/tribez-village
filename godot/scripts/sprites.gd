extends Node
## 그림 불러오기 (한 번 읽은 건 기억). 자동 로드 이름: Spr

var _cache: Dictionary = {}
var _variants: Dictionary = {}


var _warm: Array = []


## 처음 창을 열 때 그림을 읽느라 멈추지 않게, 게임 시작 뒤 건물·UI·초상 그림을 뒤에서 미리 읽어 둠
func _ready() -> void:
	for dir in ["ui", "buildings", "portraits", "items", "obstacles"]:
		var d := DirAccess.open("res://assets/sprites/" + dir)
		if d == null:
			continue
		for f in d.get_files():
			var nm := f.trim_suffix(".import")
			if nm.ends_with(".png"):
				var full := "res://assets/sprites/%s/%s" % [dir, nm]
				if ResourceLoader.load_threaded_request(full) == OK:
					_warm.append(full)


## 눈 섬에서는 같은 이름의 눈 덮인 그림을 먼저 씀
const SNOW_DIRS := ["buildings", "obstacles", "deco", "terrain"]


## 두 배 크기로 넣어 둔 UI 그림: 게임에서는 절반 크기로 보이게 (폰의 큰 화면에서도 또렷)
const HD := ["btn_green", "btn_orange", "btn_teal", "btn_gray", "groove", "knob", "badge", "tog_on", "tog_off", "plate", "plate_dark", "win_info", "card_cream", "card_wood", "card_cream_s", "card_wood_s", "card_deal", "card_info", "store_card"]
func _hd(path: String) -> Texture2D:
	var full := "res://assets/sprites2d/%s.png" % path
	if not ResourceLoader.exists(full): return null
	var im := (load(full) as Texture2D).get_image()
	if im.is_compressed(): im.decompress()
	im.clear_mipmaps()
	im.generate_mipmaps()
	var t := ImageTexture.create_from_image(im)
	t.set_size_override(Vector2i(im.get_width() / 2, im.get_height() / 2))
	return t


func tex(path: String) -> Texture2D:
	if path.begins_with("ui2/") and path.get_file() in HD:
		if not _cache.has(path): _cache[path] = _hd(path)
		return _cache[path]
	if Data.skin != "" and path.get_slice("/", 0) in SNOW_DIRS:
		var sp := Data.skin + "/" + path.get_file()
		if not _cache.has(sp):
			var sf := "res://assets/sprites2d/%s.png" % sp
			_cache[sp] = load(sf) if ResourceLoader.exists(sf) else null
		if _cache[sp] != null:
			return _cache[sp]
	if _cache.has(path):
		return _cache[path]
	var full := "res://assets/sprites2d/%s.png" % path          # 2D 개편 그림 먼저
	if not ResourceLoader.exists(full) and (path.begins_with("buildings/") or path.begins_with("obstacles/") or path.begins_with("people/") or path.begins_with("pets/")):
		return null                                              # 옛 비스듬한 그림은 쓰지 않음
	if not ResourceLoader.exists(full):
		full = "res://assets/sprites/%s.png" % path
	var t: Texture2D = null
	if full in _warm:
		t = ResourceLoader.load_threaded_get(full) as Texture2D
		_warm.erase(full)
	elif ResourceLoader.exists(full):
		t = load(full) as Texture2D
	_cache[path] = t
	return t


## 눈 덮인 건물 그림이 있는지
func snow_ready(id: String, level: int) -> bool:
	return ResourceLoader.exists("res://assets/sprites2d/snow/%s_%d.png" % [id, level]) or (level == 1 and ResourceLoader.exists("res://assets/sprites2d/snow/%s.png" % id))


func building(id: String, level: int, constructing: bool = false) -> Texture2D:
	if constructing:
		var c := tex("buildings/%s_build" % id)
		return c if c != null else tex("buildings/construction")
	if id == "patch":            # 밭은 레벨과 상관없이 빈 밭 그림 (상점·옮기기·업그레이드 칸)
		return tex("buildings/patch_empty")
	var t := tex("buildings/%s_%d" % [id, level])
	if t == null:
		t = tex("buildings/" + id)
	return t


## 같은 종류 여러 장(<id>_1, <id>_2 …) 중 uid 로 골라 섞어 씀 (예전 안드로이드판과 같은 규칙)
## 건물 그림을 [몸통, 바닥]으로 (tools/split_floor.py 가 나눠 둔 것). 나눈 그림이 없으면 [그림, null]
var _split := {}


func split(t: Texture2D) -> Array:
	var k := t.resource_path
	if not _split.has(k):
		var n := k.get_file()
		var root := "res://assets/sprites2d/" + ("snow/" if k.contains("/snow/") else "shore/" if k.contains("/shore/") else "atoll/" if k.contains("/atoll/") else "")
		var b := root + "body/" + n
		var ok := (k.contains("/buildings/") or k.contains("/obstacles/") or k.contains("/snow/") or k.contains("/shore/") or k.contains("/atoll/")) and ResourceLoader.exists(b)
		_split[k] = [load(b), load(root + "floor/" + n)] if ok else [t, null]
	return _split[k]


func obstacle(id: String, uid: int, regrow: bool = false) -> Texture2D:
	if id == "stonehenge_up": id = "stonehenge"      # 올리기 전 모습은 그대로
	if id == "ice_ship_up": id = "ice_ship"
	if regrow:
		var e := tex("obstacles/%s_empty" % id)
		if e != null:
			return e
	var vk := Data.skin + ":" + id      # 섬마다 그림 수가 다를 수 있음
	if not _variants.has(vk):
		var vs: Array = []
		for i in range(1, 21):
			if ResourceLoader.exists("res://assets/sprites2d/obstacles/%s_%d.png" % [id, i]) or ResourceLoader.exists("res://assets/sprites2d/%s/%s_%d.png" % [Data.skin if Data.skin != "" else "obstacles", id, i]):
				vs.append(i)
		_variants[vk] = vs
	var v: Array = _variants[vk]
	if v.size() > 0:
		return tex("obstacles/%s_%d" % [id, v[posmod(uid * (11 if v.size() % 7 == 0 else 7) + 3, v.size())]])
	return tex("obstacles/" + id)
