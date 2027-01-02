extends Node2D
## 섬 화면: 바닥(셰이더)·바닥 장식·나무와 건물·주민·진행바/말풍선·건설 미리보기·구름·멀리보기
## 입력: 끌기(이동), 두 손가락(확대), 탭(건물·장애물·땅), 미리보기 끌어 옮기기

const CHUNK := 24                 # 물체를 묶는 칸 단위 (화면 밖 묶음은 숨김)
const OVERVIEW_ZOOM := 0.42       # 이보다 멀리 보면 숲 미니 그림으로 바꿈
const SPRITE_RES := 4.25          # 그림이 기본 크기의 4배 해상도 → 실제 화면 배율이 이보다 크면 흐려지니 확대 제한
const ZOOMS := [0.3, 0.8, 1.5, 2.2]
const ZOOMS_LOCKED := [1.0, 1.4, 1.8, 2.4]
const DEFAULT_ZOOM := 1.6          # 기본 화면 크기 160% (정마름모 칸 기준)
const LOCK_MIN := 1.0             # 화면 크기 고정(기본): 100~240%
const LOCK_MAX := 2.4
const NORMAL_MAX := 2.4           # 설정에서 "최대 확대"를 켜면 더 크게
const DIRS := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
const TAP_SLOP := 14.0
const VILLAGER_H := 50.0          # 주민 그림 높이 (정마름모 칸 가로 64 기준)
const SPR_PX := 2.0                # 건물 그림: 게임 1단위 = 4픽셀 (바닥 아래 꼭짓점이 그림 아래 가운데)

var cam: Camera2D
var terrain: Polygon2D
var terrain_mat: ShaderMaterial
var decal_layer: Node2D
var objects_layer: Node2D
var overview: Sprite2D
var overlay: Overlay
var fog: Polygon2D
var fog_mat: ShaderMaterial
var sign_territories: Array = []   # 탐험 가능한(맞닿은) 영토 (영토가 바뀔 때만 다시 계산)
var chunks: Dictionary = {}       # Vector2i → Node2D
var b_sprites: Dictionary = {}    # uid → Sprite2D
var o_sprites: Dictionary = {}
var walkers: Array = []
var hud: Node
var font: Font

var touches: Dictionary = {}
var pinch_dist := 0.0
var press_pos := Vector2.ZERO
var press_ms := 0
var press_moved := false
var multi := false
var dragging_ghost := false
var grab := Vector2i.ZERO
var mouse_down := false

var ghost: Dictionary = {}        # 짓는 중인 건물 정의 (비어 있으면 미리보기 없음)
var ghost_pos := Vector2i.ZERO
var moving_uid := -1               # 옮기는 중인 건물 (-1 = 새로 짓기)
const HOLD_START := 0.25          # 꾹 누르기: 이만큼 지나면 게이지 시작
const HOLD_FULL := 1.0            # 게이지가 다 차는 시간
var hold_uid := -1
var hold_t := 0.0

var zoom_min := 0.12
var zoom_max := 2.4
var shot_path := ""
var shot_zoom := ""
const UIK := preload("res://scripts/ui_kit.gd")
var life: Node2D
var shot_ui := ""
var shot_uiscale := 0.0
var shot_ms := 0          # --shotms=N: 창을 띄운 뒤 N밀리초 지나서 찍기 (연출 확인용)
var _ui_at := 0
var autoquit := -1
var frame := 0
var last_view := Rect2()
var areas_sig := ""
var save_timer := 0.0


class Overlay extends Node2D:
	var host
	func _draw() -> void:
		host.draw_overlay(self)


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			shot_path = a.substr(7)
		elif a.begins_with("--autoquit="):
			autoquit = int(a.substr(11))
		elif a.begins_with("--zoom="):
			shot_zoom = a.substr(7)
		elif a.begins_with("--uiscale="):   # 화면 확인용: UI 크기 배율
			shot_uiscale = float(a.substr(10))
		elif a.begins_with("--shotms="):
			shot_ms = int(a.substr(9))
		elif a.begins_with("--ui="):
			shot_ui = a.substr(5)
		elif a == "--grid":   # 화면 확인용: 다른 --ui 와 함께 자리 테두리·격자
			debug_grid = true
	font = load("res://assets/fonts/Jua-Regular.ttf")
	Snd.place(Data.snowy)
	var cf := ConfigFile.new()
	if cf.load("user://settings.cfg") == OK: light_on = bool(cf.get_value("display", "light", true))
	_build_terrain()
	_build_decals()
	if Data.snowy:
		_build_floes()
	objects_layer = Node2D.new()
	objects_layer.y_sort_enabled = true
	add_child(objects_layer)
	_build_overview()
	overlay = Overlay.new()
	overlay.host = self
	overlay.z_index = 18
	life = load("res://scripts/village_life.gd").new()
	add_child(life)
	# 말풍선·시간판·자리 표시는 빛(그늘)을 받지 않게 그 위층에. 카메라는 똑같이 따라감
	var ol := CanvasLayer.new(); ol.layer = 3; ol.follow_viewport_enabled = true
	add_child(ol); ol.add_child(overlay)
	_build_fog()
	_build_camera()
	_rebuild_objects()
	Game.building_added.connect(_on_building_added)
	Game.building_moved.connect(_on_building_moved)
	Game.building_removed.connect(func(uid):
		if b_sprites.has(uid):
			b_sprites[uid].queue_free()
			b_sprites.erase(uid))
	Game.reward_fx.connect(_on_reward_fx)
	Game.obstacle_removed.connect(_on_obstacle_removed)
	Game.obstacle_changed.connect(_on_obstacle_changed)
	Game.obstacle_added.connect(_on_obstacle_added)
	Game.world_reset.connect(_on_world_reset)
	Game.areas_changed.connect(_on_areas_changed)
	_add_grade()
	hud = load("res://scripts/hud.gd").new()
	hud.island = self
	add_child(hud)
	Game.catch_up.call_deferred()
	_update_zoom_limits()
	get_viewport().size_changed.connect(_update_zoom_limits)
	_set_zoom(DEFAULT_ZOOM)
	if shot_zoom == "far":
		Game.allow_max_zoom = true
		_update_zoom_limits()
		_set_zoom(0.45)
	elif shot_zoom == "near":
		_set_zoom(9.0)
	elif shot_zoom == "mid":
		Game.allow_max_zoom = true
		_update_zoom_limits()
		_set_zoom(1.0)
		call_deferred("center_on", Data.start_area.position.x + 12.0, Data.start_area.position.y + 4.0)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		Game.save_game()
	elif what == NOTIFICATION_APPLICATION_RESUMED and is_inside_tree():
		Game.catch_up()


# ================================================================ 바닥
func _bake(k: String) -> String:       # 섬마다 미리 구운 바닥 자료
	return "res://assets/bake/%s%s.png" % ["" if Data.skin == "" else Data.skin + "/", k]


## 배를 타고 다른 섬으로: 화면을 덮고 섬을 바꾼 뒤 화면 전체를 새로 만듦
func sail(id: String) -> void:
	var cl := CanvasLayer.new(); cl.layer = 100
	var c := ColorRect.new(); c.color = Color(0.09, 0.3, 0.42, 0.0); c.set_anchors_preset(Control.PRESET_FULL_RECT)
	cl.add_child(c); add_child(cl)
	var tw := create_tween()
	tw.tween_property(c, "color:a", 1.0, 0.45)
	Snd.play("sail", 0.0, 0.0, "whoosh")
	await tw.finished
	if Game.go_island(id):
		get_tree().reload_current_scene()
	else:
		cl.queue_free()


func _build_terrain() -> void:
	terrain = Polygon2D.new()
	var w := Data.n * Data.TW
	var h := Data.n * Data.TH + Data.oy + 30.0
	var m := 8000.0
	terrain.polygon = PackedVector2Array([Vector2(-m, -m), Vector2(w + m, -m), Vector2(w + m, h + m), Vector2(-m, h + m)])
	terrain_mat = ShaderMaterial.new()
	terrain_mat.shader = load("res://shaders/terrain.gdshader")
	for k in ["splat_a", "splat_b", "splat_c", "noise"]:
		var pname: String = "tex_noise" if k == "noise" else k
		terrain_mat.set_shader_parameter(pname, load(_bake(k)))
	for k in ["ground_a", "ground_b"]:
		terrain_mat.set_shader_parameter(k, load(_bake(k)))
	if Data.skin != "":
		terrain_mat.set_shader_parameter("b_px", 400.0)
	terrain_mat.set_shader_parameter("rich", {"snow": 0.8, "shore": 0.5, "atoll": 0.8}.get(Data.skin, 1.0))
	if Data.snowy:
		terrain_mat.set_shader_parameter("lake_layer", 3.0)
	if Data.skin in ["shore", "atoll"]:
		terrain_mat.set_shader_parameter("forest_mix", 1.0)
	terrain_mat.set_shader_parameter("map_n", float(Data.n))
	terrain_mat.set_shader_parameter("ox", Data.ox)
	terrain_mat.set_shader_parameter("oy", Data.oy)
	terrain.material = terrain_mat
	add_child(terrain)
	_refresh_unlocked()


## 열린 땅 표시를 다시 만듦 (영토가 늘어나면)
func _refresh_unlocked() -> void:
	var sig := str(Game.areas)
	if sig == areas_sig:
		return
	areas_sig = sig
	_compute_view_open()
	if fog_mat != null:
		_fog_rects()
		_list_signs()


## 연 영토 네모를 안개 셰이더에 넘김 (맨 윗줄 영토는 뒤쪽 바위산까지 같이 밝게)
func _fog_rects() -> void:
	var rs := PackedVector4Array()
	for a in Game.areas:
		var r := Data.area_px(a)
		var top := r.position.y - (3000.0 if Data.island == Data.HOME and (a as Rect2i).position.y <= Data.start_frame.position.y else 0.0)
		rs.append(Vector4(r.position.x, top, r.end.x, r.end.y))
	fog_mat.set_shader_parameter("rect_n", mini(rs.size(), 24))
	while rs.size() < 24:
		rs.append(Vector4.ZERO)
	fog_mat.set_shader_parameter("rects", rs)


var view_open := PackedByteArray()   # 화면상 '내 땅'으로 보이는 칸: 연 영토 + 그 앞 바다(어느 영토에도 안 속한 칸은 가장 가까운 영토를 따름)


func _compute_view_open() -> void:
	var nn := Data.n
	view_open.resize(nn * nn)
	view_open.fill(2)                # 2 = 아직 모름
	var q := PackedInt32Array()
	for t in Data.territories:
		var v := 1 if Game.territory_open(t) else 0
		for c in Data.area_tiles(t["area"]):
			var i: int = c.y * nn + c.x
			view_open[i] = v
			q.append(i)
	for a in Game.areas:          # 시작 땅
		for c in Data.area_tiles(a):
			var i: int = c.y * nn + c.x
			if view_open[i] == 2:
				q.append(i)
			view_open[i] = 1
	var head := 0
	while head < q.size():
		var i := q[head]
		head += 1
		var x := i % nn
		var y := i / nn
		for nb in [i - 1 if x > 0 else -1, i + 1 if x < nn - 1 else -1, i - nn if y > 0 else -1, i + nn if y < nn - 1 else -1]:
			if nb >= 0 and view_open[nb] == 2:
				view_open[nb] = view_open[i]
				q.append(nb)


func view_is_open(x: int, y: int) -> bool:
	if x < 0 or y < 0 or x >= Data.n or y >= Data.n:
		return true
	return view_open.size() > 0 and view_open[y * Data.n + x] == 1


## 육지 1 / 바다 0 — 안개는 육지에만 (바다는 원작처럼 맑게). 해안선은 살짝 흐리게
func _land_mask() -> ImageTexture:
	var nn := Data.n
	var bytes := PackedByteArray()
	bytes.resize(nn * nn * 2)
	for y in nn:
		var row: String = Data.map_rows[y] if y < Data.map_rows.size() else ""
		for x in nn:
			bytes[(y * nn + x) * 2] = 0 if (x >= row.length() or row[x] == "~") else 255
			bytes[(y * nn + x) * 2 + 1] = 255 if (x < row.length() and row[x] == "^") else 0      # 바위
	var img := Image.create_from_data(nn, nn, false, Image.FORMAT_RG8, bytes)
	img.resize(nn / 2, nn / 2, Image.INTERPOLATE_BILINEAR)
	img.resize(nn, nn, Image.INTERPOLATE_CUBIC)
	return ImageTexture.create_from_image(img)


# ================================================================ 바닥 장식 (그림마다 한 번에 그리기)
func _quad_mesh() -> ArrayMesh:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = PackedVector2Array([Vector2(-0.5, -1), Vector2(0.5, -1), Vector2(0.5, 0), Vector2(-0.5, 0)])
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
	arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _build_decals() -> void:
	decal_layer = Node2D.new()
	add_child(decal_layer)
	var quad := _quad_mesh()
	for dname in Data.decals.keys():
		if not ResourceLoader.exists("res://assets/sprites2d/terrain/%s.png" % dname):
			continue   # 옛 화풍 바닥 장식은 쓰지 않음
		var t := Spr.tex("terrain/" + str(dname))
		if t == null:
			continue
		var arr: Array = Data.decals[dname]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_2D
		mm.mesh = quad
		mm.instance_count = arr.size()
		for i in arr.size():
			var e: Array = arr[i]
			mm.set_instance_transform_2d(i, Transform2D(Vector2(float(e[2]), 0), Vector2(0, float(e[3])), Vector2(float(e[0]), float(e[1]))))
		var mmi := MultiMeshInstance2D.new()
		mmi.multimesh = mm
		mmi.texture = t
		decal_layer.add_child(mmi)
	_scatter_ground(quad)
	_scatter_flora(quad)


## 바닥을 채우는 풀 더미·클로버·잔돌·데이지: 두 칸에 하나꼴, 넓은 얼룩을 따라 많고 적음이 다름 (한 그림씩 한 번에 그림)
func _scatter_ground(quad: Mesh) -> void:
	# 앞에 적은 것일수록 흔함
	var beach := ["sa_shell_1", "sa_stone_1", "sa_shell_2", "sa_star_1", "sa_wood_1", "sa_shell_4", "sa_star_2"]
	var sets := {".": beach, ",": ["tuft_1", "tuft_2", "wide_1", "wide_2", "tuft_3", "wide_3", "tuft_4", "clover_1", "clover_2", "weed_2", "stones_1", "stones_2", "daisy_1", "daisy_2"],
		"f": ["wide_2", "clover_2", "weed_1", "weed_2", "tuft_4", "clover_1", "stones_2"]}
	if Data.snowy:
		var sn := ["sn_drift_1", "sn_drift_4", "sn_drift_3", "sn_lump_1", "sn_grass_2", "sn_lump_4", "sn_grass_4", "sn_stone_1", "sn_lump_3", "sn_grass_1", "sn_stone_2", "sn_twig_1", "sn_ice_1", "sn_twig_2", "sn_ice_3"]
		sets = {",": sn, "f": sn}
	elif Data.skin == "shore":
		sets = {",": ["sa_ripple_1", "sa_ripple_4", "sa_grass_1", "sa_dune_1", "sa_grass_3", "sa_stone_1", "sa_grass_2", "sa_dune_3", "sa_stone_3", "sa_grass_4", "sa_stone_2", "sa_wood_1", "sa_cact_2", "sa_shell_1"],
			"f": ["tuft_1", "wide_1", "wide_2", "tuft_2", "clover_1", "tuft_4", "weed_2", "daisy_1"],
			".": beach}
		sets["*"] = sets[","]
	elif Data.skin == "atoll":
		sets[","] = ["tuft_1", "wide_1", "tuft_2", "clover_1", "wide_2", "tuft_3", "clover_2", "wide_3", "daisy_1", "tuft_4", "daisy_2", "sa_shell_1"]
		sets["*"] = sets[","]
		sets["."] = ["sa_shell_1", "co_1", "sa_shell_2", "co_5", "sa_star_1", "co_3", "co_2", "co_6", "co_4", "sa_star_2"]
	var thin := 0.55 if Data.skin in ["snow", "shore"] else 1.0      # 눈·모래는 풀보다 듬성듬성
	var pts := {}
	for y in Data.n:
		for x in Data.n:
			var c := Data.tile(x, y)
			if not sets.has(c): continue
			var ok := true      # 길·물가에 걸치지 않게
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if not sets.has(Data.tile(x + d.x, y + d.y)): ok = false
			var lush := _h01(x / 5, y / 5, 71) * 0.6 + _h01(x / 2, y / 2, 72) * 0.4
			if not ok or _h01(x, y, 73) > (0.2 + 0.5 * lush) * (thin if c != "f" or Data.snowy else 1.0) * (0.5 if c == "." else 1.0): continue
			var L: Array = sets[c]
			var r := _h01(x, y, 74)
			var k: String = L[int(r * r * L.size()) % L.size()] if c in ",*" or Data.snowy else L[int(r * L.size()) % L.size()]      # 풀이 흔하고 돌·꽃은 드묾
			if not pts.has(k): pts[k] = []
			pts[k].append(Vector3(Data.bx(x + 0.5, y + 0.5) + (_h01(x, y, 75) - 0.5) * 40.0, Data.by(x + 0.5, y + 0.5) + 8.0 + (_h01(x, y, 76) - 0.5) * 20.0, -1.0 if _h01(x, y, 77) < 0.5 else 1.0))
	for k in pts:
		var t: Texture2D = Spr.tex("ground/" + str(k))
		if t == null: continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_2D
		mm.mesh = quad
		mm.instance_count = pts[k].size()
		for i in pts[k].size():
			var v: Vector3 = pts[k][i]
			mm.set_instance_transform_2d(i, Transform2D(Vector2(t.get_width() * 0.5 * v.z, 0), Vector2(0, t.get_height() * 0.5), Vector2(v.x, v.y)))      # 다른 그림들과 점 크기가 같음
		var mmi := MultiMeshInstance2D.new()
		mmi.multimesh = mm
		mmi.texture = t
		decal_layer.add_child(mmi)


## 빈 땅 꾸미기: 들꽃·버섯을 3칸(숲은 4칸)에 하나꼴로 띄엄띄엄 (뭉쳐 피면 어수선함)
func _scatter_flora(quad: Mesh) -> void:
	if Data.skin != "":
		return
	var kinds := [["deco/flowers_1", 0.44], ["deco/flowers_2", 0.44], ["deco/flowers_3", 0.44], ["deco/mushrooms", 0.46]]
	var pts: Array = [[], [], [], []]
	for by in Data.n / 3:
		for bx in Data.n / 3:
			var x := bx * 3 + int(_h01(bx, by, 41) * 2.0)      # 옆 묶음과 딱 붙지 않게 3칸 중 앞 2칸에서 고름
			var y := by * 3 + int(_h01(bx, by, 42) * 2.0)
			var c := Data.tile(x, y)
			var r := _h01(bx, by, 43)
			var k := -1
			if c == "," and r < 0.42:
				k = int(_h01(bx / 3, by / 3, 44) * 3.0) % 3 if _h01(bx, by, 45) < 0.6 else int(_h01(bx, by, 46) * 3.0) % 3
			elif c == "f" and r < 0.3:
				k = 3
			if k >= 0:
				pts[k].append(Vector3(Data.bx(x + 0.5, y + 0.5) + (_h01(x, y, 60) - 0.5) * 26.0, Data.by(x + 0.5, y + 0.5) + (_h01(x, y, 80) - 0.5) * 12.0, 0.85 + 0.25 * _h01(x, y, 90)))
	for k in 4:
		var t: Texture2D = Spr.tex(kinds[k][0])
		if t == null or pts[k].is_empty():
			continue
		var w: float = Data.T * float(kinds[k][1])
		var h: float = w * t.get_height() / t.get_width()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_2D
		mm.mesh = quad
		mm.instance_count = pts[k].size()
		for i in pts[k].size():
			var v: Vector3 = pts[k][i]
			mm.set_instance_transform_2d(i, Transform2D(Vector2(w * v.z, 0), Vector2(0, h * v.z), Vector2(v.x, v.y)))
		var mmi := MultiMeshInstance2D.new()
		mmi.multimesh = mm
		mmi.texture = t
		decal_layer.add_child(mmi)


## 바위(^) 지형: 아래쪽 끝은 절벽 면, 옆은 바위 덩어리, 안쪽은 바위 바닥 + 가끔 바위 무더기
## 북쪽 본토 절벽 곳곳에 동굴 입구, 시작 땅 서쪽 절벽엔 폭포
func _is_rock(x: int, y: int) -> bool:
	if x < 0 or y < 0 or x >= Data.n or y >= Data.n:
		return true
	return Data.tile(x, y) == "^"


func _h01(x: int, y: int, k: int) -> float:
	var v := (x * 374761393 + y * 668265263 + k * 1274126177) & 0x7fffffff
	v = ((v ^ (v >> 13)) * 1274126177) & 0x7fffffff
	return float((v ^ (v >> 16)) & 0xffff) / 65535.0


var cliff_cells := {}
var anim_sprites: Array = []     # 움직이는 그림 (폭포·연못): 그림 몇 장을 번갈아 보여 줌


func _update_anim() -> void:
	var now := Time.get_ticks_msec() / 1000.0
	for a in anim_sprites:
		var sp: Sprite2D = a["s"]
		if is_instance_valid(sp):
			var fr: Array = a["f"]
			sp.texture = fr[int(now * float(a["fps"])) % fr.size()]


func _cliff_cover(x: int, y: int) -> bool:
	return cliff_cells.has(Vector2i(x, y))


## 원작처럼 바위 땅을 둥근 바위 덩어리 무더기로 덮음 (반듯한 절벽 면 대신)
const BOULDER_CLIFFS := true


func _build_boulders(rs: Texture2D, rm: Texture2D) -> void:
	var bt: Array = []
	for n in ["deco/boulder_1", "deco/boulder_2", "deco/boulder_3", "deco/boulder_4", "deco/boulder_5", "deco/boulder_6"]:
		var t: Texture2D = Spr.tex(n)
		if t != null:
			bt.append(t)
	if bt.size() < 6:
		return
	var crags: Array = []
	for n in ["deco/crag_1", "deco/crag_3", "deco/crag_2", "deco/crag_4"]:
		var t: Texture2D = Spr.tex(n)
		if t != null:
			crags.append(t)
	# 산 안쪽은 큰 바위 덩이를 듬성듬성 겹쳐 덮고(자잘한 돌 반복 금지), 가장자리만 작은 바위로 마무리
	for y in Data.n:
		for x in Data.n:
			if not _is_rock(x, y) or x <= 0 or y <= 0 or x >= Data.n - 1 or y >= Data.n - 1:
				continue
			var room := 9   # 바위 아닌 땅까지 거리 (1=가장자리)
			for r in range(1, 3):
				for dy in range(-r, r + 1):
					for dx in range(-r, r + 1):
						if room > r and not _is_rock(x + dx, y + dy):
							room = r
			var back := not _is_rock(x - 1, y) or not _is_rock(x, y - 1) or not _is_rock(x - 1, y - 1)
			var t: Texture2D
			var k := 0.5
			var tall := room >= 2   # 큰 덩이는 뒤쪽 세 칸이 모두 산일 때만 (뒤의 집·주민을 가리지 않게)
			for q in range(1, 4):
				tall = tall and _is_rock(x - q, y) and _is_rock(x, y - q) and _is_rock(x - q, y - q)
			if tall and not crags.is_empty():
				if posmod(x + 2 * y, 4) != 0:   # 네 칸에 하나, 줄 맞지 않게 엇갈림
					continue
				t = crags[posmod(int(floor((x + 2 * y) / 4.0)) + y * 2 + (1 if _h01(x, y, 23) > 0.7 else 0), crags.size())]   # 같은 바위가 나란히 오지 않게
				k *= 0.95 + 0.3 * _h01(x, y, 25)
			else:
				t = bt[[0, 1, 2, 5, 3, 0, 5][int(_h01(x, y, 23) * 6.999)]]   # 풀 낀 것은 일곱에 하나
				k *= 0.7 if back else 1.0 + 0.25 * _h01(x, y, 25)
			var jx := (_h01(x, y, 27) - 0.5) * 0.6
			var jy := (_h01(x, y, 29) - 0.5) * 0.5
			var s := Sprite2D.new()
			_place_sprite(s, t, Vector2(Data.bx(x + 0.6 + jx, y + 0.75 + jy), Data.by(x + 0.6 + jx, y + 0.75 + jy)), t.get_width() * k)
			var south := not _is_rock(x, y + 1) or not _is_rock(x + 1, y)
			var v := (0.94 if south else 1.0) * (0.95 + 0.08 * _h01(x, y, 33))
			s.modulate = Color(v, v, v)
			_solid(s, 0.2)
			_chunk_for(x, y).add_child(s)
			if south: _shade(s, t.get_height() * s.scale.y * 0.3, 0.4, -0.2)
	_build_forest_decor()


## 원작처럼 숲을 빽빽하게: 아직 안 연 숲 칸의 빈자리에 나무·덤불을 겹쳐 채움 (장식, 누를 수 없음)
## 땅을 열면 그 칸 장식은 사라짐 (_prune_forest_decor)
var forest_decor := {}


func _build_forest_decor() -> void:
	for k in forest_decor.keys():
		if is_instance_valid(forest_decor[k]):
			forest_decor[k].queue_free()
	forest_decor.clear()
	var texs: Array = []
	for n in ["obstacles/tree_1", "obstacles/tree_2", "obstacles/tree_3", "obstacles/tree_4", "obstacles/tree_5", "obstacles/tree_6", "obstacles/bush"]:
		var t: Texture2D = Spr.tex(n)
		if t != null:
			texs.append(t)
	if texs.is_empty():
		return
	for y in Data.n:
		for x in Data.n:
			if Data.tile(x, y) != "f" or Game.is_unlocked(x, y) or not Game.obstacle_at(x, y).is_empty():
				continue
			if _h01(x, y, 51) > 0.85:
				continue
			var t: Texture2D = texs[int(_h01(x, y, 53) * texs.size()) % texs.size()]
			var w := t.get_width() * 0.5   # 누를 수 있는 나무와 같은 그림·같은 크기
			var s := Sprite2D.new()
			_place_sprite(s, t, Vector2(Data.bx(x + 0.5 + (_h01(x, y, 57) - 0.5) * 0.5, y + 0.85 + (_h01(x, y, 59) - 0.5) * 0.3), Data.by(x + 0.5 + (_h01(x, y, 57) - 0.5) * 0.5, y + 0.85 + (_h01(x, y, 59) - 0.5) * 0.3)), w)
			s.flip_h = _h01(x, y, 61) < 0.5
			var v := 0.88 + 0.12 * _h01(x, y, 63)
			s.modulate = Color(v, v, v)
			_maybe_sway(s, "tree")
			_chunk_for(x, y).add_child(s)
			_shade(s, 5.0, 0.38, -0.18)
			forest_decor[Vector2i(x, y)] = s


func _prune_forest_decor() -> void:
	for k in forest_decor.keys():
		if Game.is_unlocked(k.x, k.y):
			if is_instance_valid(forest_decor[k]):
				forest_decor[k].queue_free()
			forest_decor.erase(k)


func _build_cliffs() -> void:
	# 2D 탑다운 게임(스타듀밸리·RPG 메이커 등)처럼: 고원 윗면은 그냥 땅, 아래(남쪽) 가장자리에만 세로 절벽 면,
	# 옆 가장자리는 낮은 바위 테두리, 위(북쪽) 가장자리는 선만 → 사람이 못 오르는 '솟은 땅'으로 보임
	cliff_cells.clear()
	for a_ in anim_sprites:
		if is_instance_valid(a_["s"]):
			a_["s"].queue_free()
	anim_sprites.clear()
	var face := Spr.tex("deco/cliff_face_h")
	var cave: Texture2D = null   # 옛 굵은 도트 동굴 그림은 화풍이 달라 안 씀
	var rs := Spr.tex("obstacles/big_stone")
	var rm := Spr.tex("obstacles/huge_stone")
	if face == null:
		return
	var sa := Data.start_area
	var nn := Data.n
	var pieces: Array = []      # [x0, y(아래 끝 칸), 칸 수]
	for y in nn:
		var x := 0
		while x < nn:
			if _is_rock(x, y) and not _is_rock(x, y + 1) and y + 1 < nn:
				var x0 := x
				while x < nn and _is_rock(x, y) and not _is_rock(x, y + 1):
					x += 1
				var k := x0
				while k < x:
					pieces.append([k, y, min(3, x - k)])
					k += 3
			else:
				x += 1
	# 동굴 자리: 시작 땅·비행기 땅 북쪽 절벽 중 가장 가까운 3칸 조각
	var cave_at := {}
	for tx in [sa.position.x + 9, sa.position.x + 44]:
		var best := -1; var bd := 1e9
		for i in pieces.size():
			var pc: Array = pieces[i]
			if pc[2] == 3 and pc[1] < sa.position.y + 3:
				var d: float = abs(pc[0] + 1 - tx) + abs(pc[1] - sa.position.y) * 2.0
				if d < bd:
					bd = d; best = i
		if best >= 0:
			cave_at[best] = true
	var fw := float(face.get_width())
	var fh := float(face.get_height())
	var k3 := Data.T * 3.0 / fw
	for i in pieces.size():
		var pc: Array = pieces[i]
		var x0: int = pc[0]; var yb: int = pc[1]; var w: int = pc[2]
		if BOULDER_CLIFFS:   # 네모난 절벽 그림은 안 씀 — 전부 둥근 바위로
			continue
		for cx in range(x0, x0 + w):
			cliff_cells[Vector2i(cx, yb)] = true
		var s := Sprite2D.new()
		var t: Texture2D = cave if cave_at.has(i) and cave != null else face
		s.texture = t
		s.centered = false
		var tw := float(t.get_width()); var th := float(t.get_height())
		var kk := Data.T * 3.0 / tw
		if w < 3:
			# 남는 1~2칸은 절벽 그림을 잘라서(늘리지 않고) 씀
			s.region_enabled = true
			var off := (_h01(x0, yb, 2) * (3 - w)) * tw / 3.0
			s.region_rect = Rect2(off, 0, tw * w / 3.0, th)
			s.offset = Vector2(-tw * w / 6.0, -th)
		else:
			s.offset = Vector2(-tw / 2.0, -th)
		s.scale = Vector2(kk, kk)
		s.position = Vector2(Data.bx(x0 + w / 2.0, yb + 1), Data.by(x0 + w / 2.0, yb + 1) + 3.0)
		_chunk_for(x0, yb).add_child(s)
	# 옆 가장자리: 낮은 바위 테두리 (한 칸씩)
	for y in nn:
		for x in nn:
			if BOULDER_CLIFFS or not _is_rock(x, y) or cliff_cells.has(Vector2i(x, y)):
				continue
			var side := not _is_rock(x - 1, y) or not _is_rock(x + 1, y)
			if side:
				var s := Sprite2D.new()
				var dx := -0.15 if not _is_rock(x - 1, y) else 0.15
				_place_sprite(s, rs, Vector2(Data.bx(x + 0.5 + dx, y + 1.0), Data.by(x + 0.5 + dx, y + 1.0)), Data.T * 1.35)
				s.flip_h = _h01(x, y, 13) < 0.5
				_chunk_for(x, y).add_child(s)
			elif _h01(x, y, 7) < 0.025 and _is_rock(x, y + 2) and _is_rock(x - 1, y) and _is_rock(x + 1, y):
				var s := Sprite2D.new()     # 고원 위에 가끔 바위
				_place_sprite(s, rm, Vector2(Data.bx(x + 0.5, y + 1.0), Data.by(x + 0.5, y + 1.0)), Data.T * 1.8)
				_chunk_for(x, y).add_child(s)
	if BOULDER_CLIFFS:
		_build_boulders(rs, rm)
	_build_lake_plants()
	# 강 다리: 강 폭이 2~3칸이고 양쪽이 땅인 곳 중 섬 가운데 가까운 두 곳
	var br := Spr.tex("deco/bridge_2")
	if br != null:
		var cands: Array = []
		for y in range(1, nn - 1):
			var x := 1
			while x < nn - 1:
				if Data.tile(x, y) == "w" and Data.tile(x - 1, y) != "w":
					var x0 := x
					while x < nn and Data.tile(x, y) == "w":
						x += 1
					var run := x - x0
					if run >= 2 and run <= 3 and Data.walkable(Data.tile(x0 - 1, y)) and Data.walkable(Data.tile(x, y)) \
							and Data.tile(x0, y - 1) == "w" and Data.tile(x0, y + 1) == "w":
						var c := Vector2(nn / 2.0, nn / 2.0)
						cands.append([Vector2(x0 + run / 2.0, y).distance_to(c) + (0.0 if run == 3 else 6.0), x0, y, run])   # 나무에 덜 가리는 넓은 자리 먼저
				else:
					x += 1
		cands.sort_custom(func(a, b): return a[0] < b[0])
		var used: Array = []
		for cd in cands:
			var far := true
			for u in used:
				if abs(u[2] - cd[2]) < 8:
					far = false
			if not far:
				continue
			used.append(cd)
			var s := Sprite2D.new()
			s.texture = Spr.tex("deco/bridge_%d" % cd[3])   # 강 폭(2·3칸)에 맞는 그림. 그림 한가운데 = 다리 한가운데
			s.scale = Vector2(0.5, 0.5)
			s.position = Vector2(Data.bx(cd[1] + cd[3] / 2.0, cd[2] + 0.5), Data.by(cd[1] + cd[3] / 2.0, cd[2] + 0.5))
			_chunk_for(cd[1], cd[2]).add_child(s)
			_clear_bridge_front.call_deferred(cd[1], cd[2], cd[3])
			if used.size() >= 2:
				break


## 다리를 가리는 장식 나무는 비켜 줌
func _clear_bridge_front(x0: int, y0: int, run: int) -> void:
	for y in range(y0 - 1, y0 + 4):
		for x in range(x0 - 1, x0 + run + 3):
			var fk := Vector2i(x, y)
			if forest_decor.has(fk) and is_instance_valid(forest_decor[fk]):
				forest_decor[fk].visible = false


## 시작 땅 연못·폭포 그림 (바닥 물 위에 덮음, 시작 땅 기준 칸)
var water_deco: Array = []


## 시작 땅 서쪽 호수: 물 위엔 살랑이는 연잎·연꽃, 물가엔 갈대
const LAKE_PLANTS := [["lily_1", 18.3, 29.3], ["lily_2", 20.3, 28.6], ["lily_3", 17.0, 30.8], ["lily_2", 19.6, 31.0],
	["reed_1", 16.3, 29.1], ["reed_2", 21.6, 28.3], ["reed_1", 20.9, 31.5], ["reed_2", 17.4, 32.7], ["reed_1", 18.3, 32.9]]


var lake_plants: Array = []


## 건물 바로 뒤의 물풀은 지붕에서 돋은 것처럼 보이니 숨김
func _hide_plants_behind() -> void:
	for p in lake_plants:
		if not is_instance_valid(p):
			continue
		var pr := _sprite_rect(p).grow(4.0)
		var hid := false
		for s in b_sprites.values():
			if is_instance_valid(s) and s.position.y > p.position.y and _sprite_rect(s).intersects(pr):
				hid = true
				break
		p.visible = not hid


func _build_lake_plants() -> void:
	lake_plants.clear()
	if Data.island != Data.HOME:     # 자리가 1섬 연못에 맞춰져 있음
		return
	for q in LAKE_PLANTS:
		var t := Spr.tex("deco/" + str(q[0]))
		var fx: float = q[1]; var fy: float = q[2]
		if t == null or not Data.tile(int(fx), int(fy)) in ["w", ".", ","]:
			continue
		var s := Sprite2D.new()
		_place_sprite(s, t, Vector2(Data.bx(fx, fy), Data.by(fx, fy)), t.get_width() * 0.5)
		s.flip_h = _h01(int(fx * 10), int(fy * 10), 5) < 0.5
		_chunk_for(int(fx), int(fy)).add_child(s)
		lake_plants.append(s)
		if str(q[0]).begins_with("reed"):
			_maybe_sway(s, "tree")
			continue
		var tw := s.create_tween().set_loops()
		var d := 1.6 + _h01(int(fx), int(fy), 6)
		tw.tween_property(s, "offset:y", s.offset.y - 3.0, d).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tw.tween_property(s, "offset:y", s.offset.y, d).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _build_water_deco() -> void:
	for d in water_deco:
		if is_instance_valid(d):
			d.queue_free()
	water_deco.clear()
	var sa := Data.start_area
	for spec in [["deco/pond", 1, 12, 6, false], ["deco/waterfall", 2, 7, 4, true]]:
		var t := Spr.tex(spec[0])
		if t == null:
			continue
		var x: int = sa.position.x + int(spec[1]); var y: int = sa.position.y + int(spec[2]); var n: int = spec[3]
		var s := Sprite2D.new()
		_place_sprite(s, t, Vector2(Data.bx(x + n, y + n), Data.by(x + n, y + n)), t.get_width() / SPR_PX)
		water_deco.append(s)
		if spec[4]:
			_chunk_for(x + n - 1, y + n - 1).add_child(s)
		else:
			decal_layer.add_child(s)


## 눈 섬 앞바다: 떠다니는 얼음판 (물가에서 두 칸 넘게 떨어진 곳에 띄엄띄엄, 천천히 흔들림)
func _build_floes() -> void:
	var ts: Array = []
	for i in range(1, 4):
		var t := Spr.tex("deco/floe_%d" % i)
		if t != null: ts.append(t)
	if ts.is_empty():
		return
	for by in Data.n / 6:
		for bx in Data.n / 6:
			if _h01(bx, by, 71) > 0.55:
				continue
			var x := bx * 6 + int(_h01(bx, by, 72) * 5.0)
			var y := by * 6 + int(_h01(bx, by, 73) * 5.0)
			var sea := true
			for dy in range(-2, 3):
				for dx in range(-2, 3):
					sea = sea and x + dx >= 0 and y + dy >= 0 and x + dx < Data.n and y + dy < Data.n and Data.tile(x + dx, y + dy) == "~"
			if not sea:
				continue
			var t: Texture2D = ts[int(_h01(bx, by, 74) * ts.size()) % ts.size()]
			var s := Sprite2D.new()
			_place_sprite(s, t, Vector2(Data.bx(x + 0.5, y + 0.5), Data.by(x + 0.5, y + 0.5)), t.get_width() / SPR_PX)
			s.flip_h = _h01(bx, by, 75) < 0.5
			water_deco.append(s)
			decal_layer.add_child(s)
			var tw := s.create_tween().set_loops()
			var d := 2.2 + _h01(bx, by, 76) * 1.5
			tw.tween_property(s, "position", s.position + Vector2(5.0, 2.0), d).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
			tw.tween_property(s, "position", s.position, d).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


# ================================================================ 나무·돌·건물 (앞뒤 순서는 y 정렬)
func _chunk_for(x: int, y: int) -> Node2D:
	var k := Vector2i(x / CHUNK, y / CHUNK)
	if not chunks.has(k):
		var c := Node2D.new()
		c.y_sort_enabled = true
		objects_layer.add_child(c)
		chunks[k] = c
	return chunks[k]


## 건물: 그림은 바닥 아래 꼭짓점에 맞추되, 앞뒤 순서는 바닥 가운데 기준 (옆에 붙은 나무·그루터기가 건물에 먹히지 않게)
## 위에서 보는 2D: 그림 아래 가운데를 바닥 아래 변 가운데에 (앞뒤 순서 = 아래 변 y)
func _place_footprint(s: Sprite2D, t: Texture2D, x: float, y: float, w: float, h: float, width: float) -> void:
	# 정마름모: 그림 아래 가운데 = 바닥 마름모 아래 꼭짓점
	# 바닥은 따로 떼어 모든 물체 아래에 깔고, 몸통만 바닥 한가운데 기준으로 앞뒤를 정함 (옆 나무·사람이 바닥에 잘리지 않게)
	var parts := Spr.split(t)
	var front := Vector2(Data.bx(x + w, y + h), Data.by(x + w, y + h))
	var mid := Vector2(Data.bx(x + w / 2.0, y + h / 2.0), Data.by(x + w / 2.0, y + h / 2.0))
	_place_sprite(s, parts[0], front, width)
	s.position = mid
	s.offset += (front - mid) / s.scale
	s.set_meta("front", front - mid)
	_set_floor(s, parts[1], front, width)


## 건물 바닥 그림: 물체 층 맨 아래. 건물이 사라지거나 흐려지면 같이 따라감
var floor_layer: Node2D


func _need_floor() -> void:
	if floor_layer == null or not is_instance_valid(floor_layer):
		floor_layer = Node2D.new()
		add_child(floor_layer)
		move_child(floor_layer, (shade_layer if shade_layer != null and is_instance_valid(shade_layer) else objects_layer).get_index())      # 땅 → 건물 바닥 → 그림자 → 물체


func _set_floor(s: Sprite2D, t: Texture2D, front: Vector2, width: float) -> void:
	var f: Sprite2D = s.get_meta("floor") if s.has_meta("floor") else null
	if t == null:
		if f != null and is_instance_valid(f): f.visible = false
		return
	_need_floor()
	if f == null or not is_instance_valid(f):
		f = Sprite2D.new()
		floor_layer.add_child(f)
		s.set_meta("floor", f)
		s.tree_exiting.connect(func():
			if is_instance_valid(f): f.queue_free())
	f.visible = true
	_place_sprite(f, t, front - floor_layer.position, width)


## 땅에 눕는 그림자: 물체마다 자기 그림의 윤곽을 그대로 눕혀 씀 (키 큰 나무는 길게, 덤불·돌은 짧게).
## 해가 왼쪽 위에 있어 오른쪽 앞으로 눕고, 한 묶음으로 모아 그려서 겹쳐도 더 진해지지 않음
var shade_layer: CanvasGroup
var _shade_mat: ShaderMaterial


func _need_shade() -> void:
	if shade_layer != null and is_instance_valid(shade_layer): return
	shade_layer = CanvasGroup.new()
	shade_layer.fit_margin = 2.0; shade_layer.clear_margin = 2.0
	shade_layer.self_modulate = {"snow": Color(0.16, 0.26, 0.5, 0.22), "shore": Color(0.36, 0.2, 0.1, 0.26), "atoll": Color(0.06, 0.2, 0.26, 0.25)}.get(Data.skin, Color(0.03, 0.14, 0.1, 0.27))
	shade_layer.visible = light_on
	add_child(shade_layer)
	move_child(shade_layer, objects_layer.get_index())      # 바닥 위, 물체 아래
	_shade_mat = ShaderMaterial.new()
	_shade_mat.shader = Shader.new()
	_shade_mat.shader.code = "shader_type canvas_item;\nvoid fragment(){ COLOR = vec4(1.0, 1.0, 1.0, step(0.4, texture(TEXTURE, UV).a)); }"


## s의 그림자를 만들거나 새로 맞춤. lift: 그림 맨 아래에서 땅에 닿는 줄까지(세계 단위), lean: 옆으로 눕는 정도, len: 길이
func _shade(s: Sprite2D, lift: float, lean: float, len: float) -> void:
	_need_shade()
	var h: Sprite2D = s.get_meta("shade") if s.has_meta("shade") else null
	if h == null or not is_instance_valid(h):
		h = Sprite2D.new()
		h.material = _shade_mat
		h.centered = false
		shade_layer.add_child(h)
		s.set_meta("shade", h)
		s.tree_exiting.connect(func():
			if is_instance_valid(h): h.queue_free())
		s.visibility_changed.connect(func():
			if is_instance_valid(h): h.visible = s.visible)
	s.set_meta("shade_v", [lift, lean, len])
	_shade_sync(s)


func _shade_sync(s: Sprite2D) -> void:
	var h: Sprite2D = s.get_meta("shade")
	if not is_instance_valid(h) or s.texture == null: return
	var v: Array = s.get_meta("shade_v")
	if h.texture != s.texture: h.texture = s.texture
	h.offset = s.offset; h.flip_h = s.flip_h
	var u := _used_rect(s.texture)
	var by: float = s.position.y + (s.offset.y + u.end.y) * s.scale.y - float(v[0])      # 땅에 닿는 줄
	var ln := float(v[1]); var k := float(v[2])
	# 땅 줄보다 높이 z만큼 위의 점 → 오른쪽으로 ln*z, 아래로 -k*z
	h.transform = Transform2D(Vector2(s.scale.x, 0), Vector2(-ln * s.scale.y, k * s.scale.y), Vector2(s.position.x + ln * (by - s.position.y), by + k * (s.position.y - by)))


## 움직이거나 그림이 바뀌는 것들의 그림자 따라가기
var _shade_t := 0.0
func _step_shade(dt: float) -> void:
	if not light_on or shade_layer == null or not is_instance_valid(shade_layer): return
	var live: Array = walkers.map(func(w): return w["sprite"])
	for q in [npc, npc2, pet]:
		if not q.is_empty(): live.append(q["sprite"])
	for uid in murlods:
		if o_sprites.has(uid): live.append(o_sprites[uid])
	for s in live:
		if not is_instance_valid(s) or s.texture == null: continue
		if not s.has_meta("shade"): _shade(s, 3.0, 0.5, -0.24)
		else: _shade_sync(s)
	_shade_t += dt
	if _shade_t < 0.15: return
	_shade_t = 0.0
	for d in [b_sprites, o_sprites]:      # 건물·물체: 자리나 그림이 바뀐 것만
		for s in d.values():
			if not is_instance_valid(s) or not s.has_meta("shade"): continue
			var key := [s.position, s.texture, s.scale]
			if s.get_meta("shade_k", []) != key:
				s.set_meta("shade_k", key)
				_shade_sync(s)
			var h: Sprite2D = s.get_meta("shade")
			if is_instance_valid(h): h.modulate.a = 1.0 if s.modulate.a > 0.9 else 0.0      # 옮기느라 비치는 건물은 그림자 없이


## 설정의 "빛과 그림자" 켜고 끄기 (느린 기기용)
var light_on := true
var _light_layer: CanvasLayer
func set_light(on: bool) -> void:
	light_on = on
	if shade_layer != null and is_instance_valid(shade_layer): shade_layer.visible = on
	if _light_layer != null: _light_layer.visible = on


## 원작 광원 느낌: 밝은 곳은 따뜻하게(노랑), 어두운 곳은 차갑게(청록), 채도·대비 조금 올림
## 섬 화면에만 (HUD는 그 위 층이라 영향 없음)
var light_mat: ShaderMaterial
func _step_light() -> void:       # 구름 그늘이 화면이 아니라 땅에 붙어 있게 지금 보는 자리를 알려 줌
	if light_mat == null: return
	var inv := get_viewport().get_canvas_transform().affine_inverse()
	light_mat.set_shader_parameter("org", inv.origin)
	light_mat.set_shader_parameter("span", inv.get_scale() * get_viewport().get_visible_rect().size)


func _add_grade() -> void:
	var cl := CanvasLayer.new()
	cl.layer = 2
	var r := ColorRect.new()
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	light_mat = ShaderMaterial.new()
	var m := light_mat
	m.shader = load("res://shaders/light.gdshader")
	var nz := FastNoiseLite.new()
	nz.seed = 7; nz.frequency = 0.028; nz.fractal_octaves = 2; nz.fractal_gain = 0.35
	m.set_shader_parameter("cloud", ImageTexture.create_from_image(nz.get_seamless_image(128, 128)))
	if Data.snowy:                   # 눈밭이 누렇게 뜨지 않게 차가운 빛
		m.set_shader_parameter("warm", Vector3(-0.022, -0.008, 0.012))
		m.set_shader_parameter("sun", Vector3(1.03, 1.02, 1.0)); m.set_shader_parameter("shade", Vector3(0.85, 0.9, 0.97)); m.set_shader_parameter("rays", 0.05)
	elif Data.skin == "atoll":       # 산호 모래가 그늘에서 잿빛이 되지 않게
		m.set_shader_parameter("shade", Vector3(0.95, 0.925, 0.91)); m.set_shader_parameter("sun", Vector3(1.03, 1.01, 0.99))
	elif Data.skin == "shore":       # 모래밭 그늘은 칙칙하지 않게 따뜻하고 옅게
		m.set_shader_parameter("shade", Vector3(0.90, 0.885, 0.88)); m.set_shader_parameter("sun", Vector3(1.05, 1.03, 0.98))
	r.material = m
	cl.add_child(r)
	add_child(cl)
	_light_layer = cl
	cl.visible = light_on
	if Data.snowy and not "s_wake" in Game.done_quests:      # 우상이 깨어나면 눈이 그침
		_add_snowfall()


## 눈 섬: 화면 위로 천천히 내리는 눈 (큰 눈송이 조금 + 작은 눈송이)
func _add_snowfall() -> void:
	var cl := CanvasLayer.new()
	cl.layer = 1
	add_child(cl)
	Game.quest_done.connect(func(qid):
		if qid == "s_wake" and is_instance_valid(cl):
			for p in cl.get_children(): p.emitting = false)
	var im := Image.create(5, 5, false, Image.FORMAT_RGBA8)
	for y in 5:
		for x in 5:
			if absi(x - 2) + absi(y - 2) <= 2:
				im.set_pixel(x, y, Color(1, 1, 1, 1) if absi(x - 2) + absi(y - 2) <= 1 else Color(0.8, 0.89, 0.97, 0.9))
	var t := ImageTexture.create_from_image(im)
	for spec in [[46, 0.8, 46.0, 14.0], [22, 1.5, 70.0, 10.0]]:      # 수, 크기, 빠르기, 사는 시간
		var p := CPUParticles2D.new()
		var vis := get_viewport().get_visible_rect().size
		p.texture = t
		p.amount = spec[0]
		p.lifetime = spec[3] * vis.y / 720.0 * 1.15
		p.preprocess = p.lifetime
		p.position = Vector2(vis.x * 0.5 + 60.0, -12.0)
		p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		p.emission_rect_extents = Vector2(vis.x * 0.62, 4.0)
		p.direction = Vector2(-0.22, 1.0)
		p.spread = 9.0
		p.gravity = Vector2.ZERO
		p.initial_velocity_min = spec[2]; p.initial_velocity_max = spec[2] * 1.5
		p.scale_amount_min = spec[1] * 0.7; p.scale_amount_max = spec[1]
		cl.add_child(p)


func _place_sprite(s: Sprite2D, t: Texture2D, anchor: Vector2, width: float) -> void:
	s.texture = t
	s.centered = false
	s.offset = Vector2(-t.get_width() / 2.0, -t.get_height())
	var k := width / float(t.get_width())
	s.scale = Vector2(k, k)
	s.position = anchor


func building_tex(b: Dictionary) -> Texture2D:
	var id: String = b["type"]
	if b["state"] == "construct":
		# 공사장: 칸 수에 맞는 정마름모 공사장 그림 (1칸은 2칸 그림을 줄여 씀)
		var fw: int = int(Game.bdef(b)["w"])
		var c := Spr.tex("buildings/construction_%d" % clamp(fw, 2, 4))
		if c == null:
			c = Spr.building(id, 1, true)
		if c != null:
			return c
	if id == "patch":
		var crop: String = b["dealId"]
		if crop == "" or not (b["state"] in ["deal", "ready"]):
			return Spr.tex("buildings/patch_empty")
		var p := 1.0
		if b["state"] == "deal":
			p = (Game.clock - float(b["jobStart"])) / max(0.001, float(b["jobEnd"]) - float(b["jobStart"]))
		var stage := 1 if p < 0.34 else (2 if p < 0.67 else 3)
		var pt := Spr.tex("buildings/patch_%s_%d" % [crop, stage])
		return pt if pt != null else Spr.tex("buildings/patch_empty")
	if Game.bdef(b)["road"]:
		return Spr.tex("buildings/%s_%d" % [id, 1 + int(b["x"]) % 3 + 3 * (int(b["y"]) % 3)])
	return Spr.building(id, max(1, int(b["level"])))


## 그림이 놓일 폭. 보통은 바닥 칸 폭, 칸보다 넓게 뽑은 나무는 제 크기(그림 2px = 화면 1px)
func _art_w(type: String, w: int, h: int) -> float:
	return 80.0 if type == "bloom_tree" else (w + h) * 32.0


func _make_building(b: Dictionary) -> void:
	var t := building_tex(b)
	if t == null:
		return
	var d := Game.bdef(b)
	var x := int(b["x"]); var y := int(b["y"])
	var w := int(d["w"]); var h := int(d["h"])
	var s := Sprite2D.new()
	if d["road"]:      # 길: 모든 물체 아래에 깔림
		_need_floor()
		floor_layer.add_child(s)
		floor_layer.move_child(s, 0)
		_place_sprite(s, t, Vector2(Data.bx(x + 1, y + 1), Data.by(x + 1, y + 1)) - floor_layer.position, 65.0)
		s.set_meta("tex", t)
		b_sprites[int(b["uid"])] = s
		return
	_place_footprint(s, t, x, y, w, h, _art_w(b["type"], w, h))
	s.set_meta("tex", t)
	_solid(s, 0.13)
	_chunk_for(x, y).add_child(s)
	if b["type"] != "patch":      # 땅에 파인 밭은 높이가 없음. 건물은 바닥 마름모 가운데 줄에서 눕힘
		_shade(s, (w + h) * 8.0 if d["category"] != "decor" else (w + h) * 5.0, 0.42, -0.2)
	if b["type"] == "tribe_banner" and life != null:   # 깃발은 바람에 살랑살랑
		s.material = life.flutter
	b_sprites[int(b["uid"])] = s


## 장애물 보이는 크기 (칸 폭 대비). 나무·덤불은 원작처럼 칸을 넘어 크게, 작은 돌·그루터기·상자는 작게
## 바닥을 덮는 물체: 그림의 실제(불투명) 폭 ÷ 바닥 마름모 폭
const OBST_COVER := {"stone": 0.7, "stump": 0.72, "grass": 0.7, "snowdrift": 0.75, "big_snowdrift": 0.8, "igloo": 0.95, "chest": 0.63, "chest_jamboa": 0.63, "bush": 0.88,
	"berry_bush": 0.84, "big_stone": 0.95, "marble_rock": 0.95, "rockslide": 0.95, "huge_stone": 0.95, "gold_vein": 0.85, "murlod": 0.6, "yeti": 0.8, "tiger": 0.95}

var _used_cache := {}


## 그림의 불투명한 부분 상자 (투명 여백 빼고) — 한 번만 계산
func _used_rect(t: Texture2D) -> Rect2:
	var key := t.get_rid()
	if _used_cache.has(key):
		return _used_cache[key]
	var r := Rect2(Vector2.ZERO, t.get_size())
	var img := t.get_image()
	if img != null:
		if img.is_compressed():
			img.decompress()
		var u := img.get_used_rect()
		if u.size.x > 0:
			r = Rect2(u)
	_used_cache[key] = r
	return r


var _trunk_cache := {}


## 나무 그림의 밑동 자리 (그림 픽셀 좌표)
func _trunk_base(t: Texture2D) -> Vector2:
	var key := t.get_rid()
	if _trunk_cache.has(key):
		return _trunk_cache[key]
	var u := _used_rect(t)
	var res := Vector2(u.position.x + u.size.x / 2.0, u.end.y)
	var img := t.get_image()
	if img != null:
		if img.is_compressed():
			img.decompress()
		var y0 := int(u.end.y - u.size.y * 0.12)
		var sx := 0.0; var n := 0
		for yy in range(y0, int(u.end.y)):
			for xx in range(int(u.position.x), int(u.end.x), 2):
				if img.get_pixel(xx, yy).a > 0.08:
					sx += xx; n += 1
		if n > 0:
			res = Vector2(sx / n, u.end.y - u.size.y * 0.07)
	_trunk_cache[key] = res
	return res


## 그림의 불투명한 맨 아래 가운데를 땅 위 점 p에 맞춤. width: by_used면 불투명 폭 기준, 아니면 그림 전체 폭 기준
func _place_on_ground(s: Sprite2D, t: Texture2D, p: Vector2, width: float, by_used: bool) -> void:
	var u := _used_rect(t)
	s.texture = t
	s.centered = false
	s.offset = -Vector2(u.position.x + u.size.x / 2.0, u.end.y)
	var k := width / (u.size.x if by_used else float(t.get_width()))
	s.scale = Vector2(k, k)
	s.position = p


## 그림 고르기: 화면에서 바로 위아래 줄에 서는 칸(x+1, y+1)과는 늘 다른 그림이 되게 (같은 나무가 탑처럼 쌓여 보이지 않게)
func _look_seed(o: Dictionary) -> int:
	var x := int(o["x"]); var y := int(o["y"])
	return int(_h01(x - y + 500, 3, 41) * 1000.0) + mini(x, y)


func _make_obstacle(o: Dictionary) -> void:
	var d := Game.odef(o)
	var t := Spr.obstacle(o["type"], _look_seed(o), o["state"] == "regrow")
	if t == null:
		return
	var x := int(o["x"]); var y := int(o["y"])
	var cx := x + int(d["w"]) / 2.0
	var cy := y + int(d["h"]) / 2.0
	var s := Sprite2D.new()
	var w := int(d["w"]); var h := int(d["h"])
	var otype := str(o["type"])
	var dw := (w + h) * 32.0          # 바닥 마름모 가로 폭
	var dh := dw * 0.5                # 바닥 마름모 세로 높이
	var c := Vector2(Data.bx(cx, cy), Data.by(cx, cy))   # 바닥 마름모 가운데
	if otype in ["cave", "jamboa_house", "jamboa_ruin", "airplane", "murlod_hut", "hermit_hut", "stonehenge_ruin", "stonehenge", "stonehenge_up", "stonehenge2", "raft_ruin", "raft", "music_ruin", "music_house", "ice_ship", "ice_ship_up", "leaf_ship", "captain_tent", "idol_broken", "idol_mended", "idol_awake", "star_ship", "guardian_1", "guardian_2", "guardian_3", "guardian_4", "sister_1", "sister_2", "sister_3"]:   # 마름모 바닥까지 그려진 그림: 건물처럼 칸에 딱 맞춤
		_place_footprint(s, t, x, y, w, h, dw)
	elif otype.begins_with("reef_bridge"):      # 다리: 그림 한가운데 = 다리 한가운데 (그림 400px = 칸 8개 폭)
		s.texture = t
		s.scale = Vector2.ONE * dw / t.get_width()
		s.position = c
	elif "tree" in otype or "palm" in otype:
		# 나무: 줄기 밑동(그림의 불투명한 맨 아래 가운데)을 칸 가운데에. 크기는 칸보다 크게
		_place_on_ground(s, t, c, t.get_width() * 0.5, false)
		# 밑동 맞춤: 뿌리 끝이 아니라 줄기·뿌리 퍼진 가운데(아래 12% 띠의 가운데, 맨 아래보다 7% 위)를 칸 가운데에
		var base := _trunk_base(t)
		s.offset = -base
	else:
		# 돌·덤불·그루터기·동굴 같은 바닥을 덮는 물체: 그림의 불투명한 폭을 마름모 폭에 맞추고, 밑면을 마름모 아래쪽에
		var cover: float = OBST_COVER.get(otype, 0.95 if d["anchor"] == "bottom" else 0.8)
		var lift := 0.10 if d["anchor"] == "bottom" else 0.15
		_place_on_ground(s, t, c + Vector2(0, dh * (0.5 - lift)), t.get_width() * 0.5 if "bush" in otype or otype == "stump" else dw * cover, true)
		s.offset.y += dh * (0.5 - lift) / s.scale.y   # 앞뒤 순서는 바닥 한가운데 기준
		s.position = c
	s.set_meta("otype", o["type"])
	if not otype in Game.WALKERS: _solid(s, 0.14)
	_maybe_sway(s, str(o["type"]))
	if o["type"] == "berry_bush":
		_add_glow(s, t)
	if otype in Game.WALKERS:      # 돌아다니므로 땅 조각이 아니라 물체 층에
		objects_layer.add_child(s)
		if not murlods.has(int(o["uid"])):
			murlods[int(o["uid"])] = {"x": x + 0.5, "y": y + 0.5, "wait": 1.5, "steps": 0, "dir": Vector2i.ZERO, "left": false, "back": false, "phase": 0.0}
	elif otype.begins_with("reef_bridge"): floor_layer.add_child(s)      # 주민이 위로 지나감
	else:
		_chunk_for(x, y).add_child(s)
	o_sprites[int(o["uid"])] = s
	if not otype in Game.WALKERS and not otype in ["grass", "ice_ship", "ice_ship_up", "leaf_ship", "raft", "raft_ruin"] and not otype.begins_with("reef_bridge"):      # 풀은 땅에 붙어 있고 배는 물 위
		if "tree" in otype or "palm" in otype: _shade(s, 5.0, 0.38, -0.18)
		elif w * h >= 4: _shade(s, (w + h) * 7.0, 0.42, -0.2)
		else: _shade(s, _used_rect(t).size.y * s.scale.y * 0.32, 0.42, -0.26)
	_update_glow(o)


var _sway_mat: ShaderMaterial


## 나무·덤불·풀은 바람에 살랑 (그림은 그대로, 위쪽만 살짝 기울어짐)
func _maybe_sway(s: Sprite2D, otype: String) -> void:
	if not ("tree" in otype or "palm" in otype or "bush" in otype or otype == "grass"):
		return
	if _sway_mat == null:
		_sway_mat = ShaderMaterial.new()
		_sway_mat.shader = load("res://shaders/sway.gdshader")
	s.material = _sway_mat


var _solid_mats := {}
## 건물·바위의 입체감 (흔들리지 않음). v: 세기
func _solid(s: Sprite2D, v: float) -> void:
	if not _solid_mats.has(v):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/sway.gdshader")
		m.set_shader_parameter("amount", 0.0); m.set_shader_parameter("volume", v)
		_solid_mats[v] = m
	s.material = _solid_mats[v]


## 건물이 통 튀듯 눌렸다 늘어남 (아래 가운데 기준)
func bounce(s: Node2D) -> void:
	if not is_instance_valid(s):
		return
	_stop_bounce(s)
	var base: Vector2 = s.scale
	s.set_meta("base_scale", base)
	var tw := s.create_tween()
	s.set_meta("bt", tw)
	var a := Vector2(base.x * 1.1, base.y * 0.88); var b := Vector2(base.x * 0.95, base.y * 1.07)
	var f := _scale_keep_front.bind(s)
	tw.tween_method(f, base, a, 0.08)
	tw.tween_method(f, a, b, 0.1)
	tw.tween_method(f, b, base, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## 크기를 바꿔도 바닥 앞 꼭짓점은 제자리
func _scale_keep_front(k: Vector2, s: Node2D) -> void:
	s.scale = k
	if s is Sprite2D and s.has_meta("front"):
		s.offset.y = float(s.get_meta("front").y) / k.y - s.texture.get_height()


## 튀는 중이면 멈추고 원래 크기로
func _stop_bounce(s: Node2D) -> void:
	var old: Variant = s.get_meta("bt") if s.has_meta("bt") else null
	if old is Tween and (old as Tween).is_valid() and (old as Tween).is_running():
		(old as Tween).kill()
		_scale_keep_front(s.get_meta("base_scale", s.scale), s)


var _glow_mat: ShaderMaterial
var _glow_tex: Texture2D


## 딸 수 있을 때만 덤불 뒤에 아주 약한 빛
func _add_glow(s: Sprite2D, t: Texture2D) -> void:
	if _glow_mat == null:
		_glow_mat = ShaderMaterial.new()
		_glow_mat.shader = load("res://shaders/glow.gdshader")
		var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
		img.fill(Color.WHITE)
		_glow_tex = ImageTexture.create_from_image(img)
	var g := Sprite2D.new()
	g.name = "glow"
	g.texture = _glow_tex
	g.material = _glow_mat
	g.show_behind_parent = true
	var k := s.scale.x
	g.scale = Vector2.ONE * (110.0 / k) / 64.0      # 화면에서 약 1.7칸 폭
	g.position = Vector2(0, -t.get_height() * 0.30)
	s.add_child(g)


func _update_glow(o: Dictionary) -> void:
	var s: Sprite2D = o_sprites.get(int(o["uid"]))
	if s == null or not s.has_node("glow"):
		return
	s.get_node("glow").visible = o["state"] == "idle" and Game.is_unlocked(int(o["x"]), int(o["y"]))


func _rebuild_objects() -> void:
	for c in chunks.values():
		c.queue_free()
	chunks.clear(); b_sprites.clear(); o_sprites.clear()
	for w in walkers:
		w["sprite"].queue_free()
	walkers.clear()
	for b in Game.buildings:
		_make_building(b)
	for o in Game.obstacles.values():
		_make_obstacle(o)
	border_sprites.clear()   # (연못·폭포 그림은 바닥과 어울리지 않아 뺌)
	_rebuild_border()
	_build_cliffs()

	last_view = Rect2()


## 원작처럼 받은 자원 아이콘이 그 자리에서 떠오르며 사라짐
var floaters: Array = []
const FX_ICON := {"gold": "ui/icon_coin", "xp": "ui/icon_star", "food": "ui/icon_food", "wood": "ui/icon_wood", "stone": "ui/icon_stone", "lumber": "ui/icon_lumber", "cut_stone": "ui/icon_cut_stone", "marble": "ui/icon_marble", "sand": "ui/icon_sand", "cut_marble": "ui/icon_cut_marble"}


func _on_reward_fx(x: float, y: float, r: Dictionary) -> void:
	var bb := Game.building_at(int(floor(x)), int(floor(y)))
	if not bb.is_empty() and b_sprites.has(int(bb["uid"])):
		bounce(b_sprites[int(bb["uid"])])
	var i := 0
	var now := Time.get_ticks_msec() / 1000.0
	for k in r.keys():
		if int(r[k]) <= 0:
			continue
		floaters.append({"pos": Vector2(Data.bx(x, y), Data.by(x, y)), "key": str(k), "n": int(r[k]), "t0": now + i * 0.18, "dx": (i - (r.size() - 1) / 2.0) * 50.0})
		i += 1


func _draw_floaters(c: CanvasItem, now: float) -> void:
	var keep: Array = []
	for f in floaters:
		var t: float = now - float(f["t0"])
		if t > 1.6:
			continue
		keep.append(f)
		if t < 0.0:
			continue
		var at: Vector2 = f["pos"]
		_scl(c, at)
		var rise := 70.0 * (1.0 - pow(1.0 - min(t / 1.2, 1.0), 2.0))
		var a: float = clamp((1.6 - t) / 0.4, 0.0, 1.0)
		var pop: float = 1.0 + 0.35 * max(0.0, 1.0 - t / 0.2)
		var center: Vector2 = at + Vector2(float(f["dx"]), -40.0 - rise)
		var tex := Spr.tex(str(FX_ICON.get(f["key"], "ui/icon_star")))
		var sz := 46.0 * pop
		if tex != null:
			c.draw_texture_rect(tex, Rect2(center - Vector2(sz, sz) / 2.0, Vector2(sz, sz)), false, Color(1, 1, 1, a))
		var label := "+%d" % int(f["n"])
		c.draw_string_outline(font, center + Vector2(-50, 44), label, HORIZONTAL_ALIGNMENT_CENTER, 100, 26, 7, Color(0.15, 0.08, 0.02, a))
		c.draw_string(font, center + Vector2(-50, 44), label, HORIZONTAL_ALIGNMENT_CENTER, 100, 26, Color(1, 0.96, 0.7, a))
		_unscl(c)
	floaters = keep


func _on_building_moved(uid: int) -> void:
	if b_sprites.has(uid):
		b_sprites[uid].queue_free()
		b_sprites.erase(uid)
	_on_building_added(uid)


func _on_building_added(uid: int) -> void:
	var b := Game.building_by_uid(uid)
	if not b.is_empty():
		_make_building(b)
		if b_sprites.has(uid):
			bounce(b_sprites[uid])


func _on_obstacle_removed(uid: int) -> void:
	if o_sprites.has(uid):
		o_sprites[uid].queue_free()
		o_sprites.erase(uid)


func _on_obstacle_changed(uid: int) -> void:
	if not Game.obstacles.has(uid):
		return
	var o: Dictionary = Game.obstacles[uid]
	if o_sprites.has(uid) and o_sprites[uid].get_meta("otype", "") == o["type"]:
		var t := Spr.obstacle(o["type"], _look_seed(o), o["state"] == "regrow")
		if t == null or Spr.split(t)[0] == o_sprites[uid].texture:
			_update_glow(o)
			return
		# 그림이 바뀌면(열매 다 땀 등) 불투명 상자 기준으로 다시 놓기
		o_sprites[uid].queue_free(); o_sprites.erase(uid)
		_make_obstacle(o)
		return
	if o_sprites.has(uid):          # 종류가 바뀜 (부서진 집 → 고친 집)
		o_sprites[uid].queue_free(); o_sprites.erase(uid)
	_make_obstacle(o)


func _on_obstacle_added(uid: int) -> void:
	if Game.obstacles.has(uid):
		_make_obstacle(Game.obstacles[uid])


func _on_areas_changed() -> void:
	_prune_forest_decor()
	_refresh_unlocked()
	for o in Game.obstacles.values():
		if o["type"] == "berry_bush":
			_update_glow(o)
	_rebuild_border()
	last_view = Rect2()


## 내 땅 네모 가장자리에 짧고 뭉툭한 말뚝을 촘촘히 (잠긴 육지와 맞닿은 곳만)
var border_sprites: Array = []


func _rebuild_border() -> void:
	for sp in border_sprites:
		if is_instance_valid(sp):
			sp.queue_free()
	border_sprites.clear()
	var tex: Array = []
	for i in range(1, 4):
		var t := Spr.tex("terrain/stake_%d" % i)
		if t != null:
			tex.append(t)
	if tex.is_empty():
		return
	for a in Game.areas:
		var r := Data.area_px(a)
		var nx := int(r.size.x / STAKE_GAP_X)
		for i in nx + 1:
			var x := r.position.x + r.size.x * i / nx
			_stake(Vector2(x, r.position.y), Vector2(0, -1), tex, i)
			_stake(Vector2(x, r.end.y), Vector2(0, 1), tex, i + 3)
		var ny := int(r.size.y / STAKE_GAP_Y)
		for i in range(1, ny):
			var y := r.position.y + r.size.y * i / ny
			_stake(Vector2(r.position.x, y), Vector2(-1, 0), tex, i + 5)
			_stake(Vector2(r.end.x, y), Vector2(1, 0), tex, i + 8)


const STAKE_GAP_X := 17.0      # 말뚝 사이 간격 (기본 px)
const STAKE_GAP_Y := 17.0


## 말뚝 하나: 안쪽은 내 땅·바깥쪽은 아직 안 연 땅일 때만, 물·바위 위에는 안 박음
func _stake(p: Vector2, out: Vector2, tex: Array, k: int) -> void:
	for a in Game.areas:
		if Data.area_px(a).grow(1.5).has_point(p + out * 6.0):
			return
	for off in [Vector2.ZERO, out * 14.0, out * -14.0]:
		var c := Data.to_tile(p + off)
		if not Data.walkable(Data.tile(int(floor(c.x)), int(floor(c.y)))) or Data.tile(int(floor(c.x)), int(floor(c.y))) == ".":
			return
	var c := Data.to_tile(p)
	var tx := int(floor(c.x)); var ty := int(floor(c.y))
	if Data.tile(tx, ty) == "=":      # 길목은 비워 둠
		return
	for q in [p + Vector2(0, 5), p]:   # 나무·바위 밑동과 겹치면 뺌
		var ob := Game.obstacle_at(int(floor(Data.to_tile(q).x)), int(floor(Data.to_tile(q).y)))
		if not ob.is_empty() and int(Game.odef(ob)["w"]) > 1:
			return
	var t: Texture2D = tex[(k * 7 + k / 3) % tex.size()]
	var sp := Sprite2D.new()
	_place_sprite(sp, t, p + Vector2(0, 3.0), t.get_width() / SPR_PX)
	_chunk_for(tx, ty).add_child(sp)
	_shade(sp, 3.0, 0.5, -0.22)
	border_sprites.append(sp)


func _on_world_reset() -> void:
	cancel_ghost()
	life.reset()
	sign_sprites.clear(); sign_sig = ""
	_rebuild_objects()
	_refresh_unlocked()
	center_on_main()


func _sync_buildings() -> void:
	for b in Game.buildings:
		var uid := int(b["uid"])
		if not b_sprites.has(uid):
			continue
		var s: Sprite2D = b_sprites[uid]
		var t := building_tex(b)
		if t != null and s.get_meta("tex") != t:
			var d := Game.bdef(b)
			var x := int(b["x"]); var y := int(b["y"])
			var w := int(d["w"]); var h := int(d["h"])
			_stop_bounce(s)
			_place_footprint(s, t, x, y, w, h, _art_w(b["type"], w, h))
			s.set_meta("tex", t)
			bounce(s)


func _build_overview() -> void:
	overview = Sprite2D.new()
	overview.texture = load(_bake("overview_trees"))
	overview.centered = false
	overview.scale = Vector2(8, 8)
	overview.visible = false
	add_child(overview)


# ================================================================ 아직 안 연 땅을 덮는 구름
func _build_fog() -> void:
	fog = Polygon2D.new()
	var w := Data.n * Data.TW
	var h := Data.n * Data.TH + Data.oy + 30.0
	var m := 8000.0
	fog.polygon = PackedVector2Array([Vector2(-m, -m), Vector2(w + m, -m), Vector2(w + m, h + m), Vector2(-m, h + m)])
	fog_mat = ShaderMaterial.new()
	fog_mat.shader = load("res://shaders/fog.gdshader")
	fog_mat.set_shader_parameter("land", _land_mask())
	fog_mat.set_shader_parameter("map_n", float(Data.n))
	fog_mat.set_shader_parameter("ox", Data.ox)
	fog_mat.set_shader_parameter("oy", Data.oy)
	fog.material = fog_mat
	_fog_rects()
	fog.z_index = 15
	add_child(fog)
	if Data.island == "mystery_shore" and not "m_clear" in Game.done_quests:
		_build_mist()
	_list_signs()


## 안개 해안의 바다 안개: 안개 구멍을 막으면(m_seal) 절반으로, 돌지기가 들이마시면(m_clear) 다 걷힘
func _build_mist() -> void:
	var mist := Polygon2D.new()
	mist.polygon = fog.polygon
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/mist.gdshader")
	m.set_shader_parameter("land", fog_mat.get_shader_parameter("land"))
	for k in ["map_n", "ox", "oy"]:
		m.set_shader_parameter(k, fog_mat.get_shader_parameter(k))
	m.set_shader_parameter("power", 0.55 if "m_seal" in Game.done_quests else 1.0)
	mist.material = m
	mist.z_index = 16
	add_child(mist)
	Game.quest_done.connect(func(qid):
		if not qid in ["m_seal", "m_clear"] or not is_instance_valid(mist): return
		var to := 0.55 if qid == "m_seal" else 0.0
		var tw := mist.create_tween()
		tw.tween_method(func(v): m.set_shader_parameter("power", v), float(m.get_shader_parameter("power")), to, 5.0)
		if qid == "m_clear":
			Snd.play("mist_clear", 0.0, 0.0, "whoosh")
			tw.tween_callback(mist.queue_free))


func _locked_land(x: int, y: int) -> bool:
	return x >= 0 and y >= 0 and x < Data.n and y < Data.n and not Game.is_unlocked(x, y) and not view_is_open(x, y)


func _hash01(x: int, y: int, s: int) -> float:
	var v := (x * 374761393 + y * 668265263 + s * 982451653) & 0xffffffff
	v = ((v ^ (v >> 13)) * 1274126177) & 0xffffffff
	return float((v ^ (v >> 16)) & 0xffff) / 65535.0


## 지금 탐험할 수 있는(맞닿은) 영토 목록
func _list_signs() -> void:
	sign_territories.clear()
	for t in Data.territories:
		if not Game.territory_open(t) and Game.territory_adjacent(t):
			sign_territories.append(t)


# ================================================================ 자이언트 닭 (원작 디노처럼 둥지 둘레를 거닐고 머로드를 쫓음)
var pet: Dictionary = {}
const CHICKEN_SCALE := 0.8   # 서 있는 키 122점 → 약 98 (주민의 두 배 반, 집보다는 조금 작게)


func _pet_free(p: Vector2) -> bool:
	for o in [Vector2.ZERO, Vector2(0.45, 0), Vector2(-0.45, 0), Vector2(0, 0.45), Vector2(0, -0.45)]:
		var x := int(floor(p.x + o.x)); var y := int(floor(p.y + o.y))
		if not Game.is_unlocked(x, y) or not Data.buildable(Data.tile(x, y)) or not Game.building_at(x, y).is_empty() or not Game.obstacle_at(x, y).is_empty():
			return false
	return true


## 닭이 건물·동굴·나무 위로 지나가지 않게: 가는 길이 끝까지 비어 있을 때만. 이미 막힌 자리에 있으면 빠져나오는 건 허락
func _pet_path(a: Vector2, b: Vector2) -> bool:
	if not _pet_free(b):
		return false
	var out := _pet_free(a)
	var n := int(ceil(a.distance_to(b) / 0.3))
	for i in range(1, n):
		var ok := _pet_free(a.lerp(b, float(i) / n))
		if ok: out = true
		elif out: return false
	return true


## 머로드: 몇 칸 걷다가 멈춰 킬킬거리고 또 걸음. 쫓아내러 가면 그 자리에 섬
var murlods: Dictionary = {}


func _update_murlods(dt: float) -> void:
	for uid in murlods.keys():
		var o: Dictionary = Game.obstacles.get(uid, {})
		var s: Sprite2D = o_sprites.get(uid)
		if o.is_empty() or not (o["type"] in Game.WALKERS) or s == null:
			murlods.erase(uid)
			continue
		var m: Dictionary = murlods[uid]
		var to := Vector2(int(o["x"]) + 0.5, int(o["y"]) + 0.5)
		var d := to - Vector2(m["x"], m["y"])
		var fr := "obstacles/%s_%d" % [o["type"], int(Time.get_ticks_msec() / 140 + uid) % 9]
		if d.length() > 0.02:
			var st := d.normalized() * minf(d.length(), 0.8 * dt)
			m["x"] += st.x; m["y"] += st.y
			m["phase"] = float(m["phase"]) + st.length() * 9.0
			m["left"] = (d.x - d.y) < 0; m["back"] = (d.x + d.y) < -0.01
			fr = "obstacles/%s_walk%d%s" % [o["type"], int(m["phase"]) & 7, "_b" if m["back"] else ""]
		elif o["state"] == "idle" and ghost.is_empty() and moving_obs != uid:
			m["wait"] = float(m["wait"]) - dt
			if m["wait"] <= 0.0:
				if int(m["steps"]) <= 0:
					m["steps"] = randi_range(3, 7)
				var can := Game.murlod_steps(int(o["x"]), int(o["y"]))
				if can.is_empty() or not Game.is_unlocked(int(o["x"]), int(o["y"])):
					Game.murlod_relocate(o)
					m["x"] = int(o["x"]) + 0.5; m["y"] = int(o["y"]) + 0.5; m["wait"] = 2.0
				else:
					var here := Vector2i(int(o["x"]), int(o["y"]))
					var ahead: Vector2i = here + m["dir"]
					var fwd: Array = can.filter(func(c): return c != here - m["dir"])      # 되돌아가는 건 막다른 곳에서만
					var nx: Vector2i = ahead if ahead in can and randf() < 0.65 else (fwd if not fwd.is_empty() else can).pick_random()
					m["dir"] = nx - here
					Game.murlod_step(o, nx)
					m["steps"] = int(m["steps"]) - 1
					m["wait"] = randf_range(2.0, 4.5) if int(m["steps"]) <= 0 else 0.0
					if int(m["steps"]) <= 0 and randf() < 0.5: _critter_sfx(str(o["type"]), m["x"], m["y"])
		var t := Spr.tex(fr)
		if t != null:
			s.texture = t
			s.offset = Vector2(-t.get_width() / 2.0, -t.get_height())
		s.flip_h = m["left"]
		s.position = Vector2(Data.bx(m["x"], m["y"]), Data.by(m["x"], m["y"]) + (5.0 if o["type"] == "murlod" else 5.0 + 16.0 * s.scale.y))      # 털북숭이는 걸을 때 발이 내려와 그림 아래 여백 있음


func _update_pet(dt: float) -> void:
	var lair: Dictionary = {}
	for b in Game.buildings:
		if b["type"] == "chicken_lair" and int(b["level"]) >= 1:
			lair = b
			break
	if lair.is_empty():
		if not pet.is_empty():
			pet["sprite"].queue_free(); pet = {}
		return
	var home := Vector2(int(lair["x"]) + 1.0, int(lair["y"]) + 2.4)
	if pet.is_empty():
		var s := Sprite2D.new()
		s.centered = false
		objects_layer.add_child(s)
		pet = {"x": home.x, "y": home.y, "tx": home.x, "ty": home.y, "wait": 1.0, "phase": 0.0, "left": false, "back": false,
			"peck": 0.0, "sprite": s}
	# 쫓는 머로드가 있으면 그쪽으로 달려감
	var chase: Dictionary = {}
	for o in Game.obstacles.values():
		if o["type"] == "murlod" and bool(o.get("chicken", false)) and o["state"] == "work":
			chase = o
			break
	var speed := 1.1
	if not chase.is_empty():
		pet["tx"] = float(chase["x"]) + 0.5; pet["ty"] = float(chase["y"]) + 0.5; speed = 4.5; pet["wait"] = 0.0
	var dx: float = float(pet["tx"]) - float(pet["x"])
	var dy: float = float(pet["ty"]) - float(pet["y"])
	var dist := sqrt(dx * dx + dy * dy)
	var fr := "idle%d" % (int(Time.get_ticks_msec() / 150) % 9)
	if dist > 0.05:
		var step: float = min(dist, speed * dt)
		pet["x"] = float(pet["x"]) + dx / dist * step
		pet["y"] = float(pet["y"]) + dy / dist * step
		pet["left"] = (dx - dy) < 0
		pet["back"] = (dx + dy) < -0.01
		pet["phase"] = float(pet["phase"]) + step * 4.2
		fr = ("run%d" if speed > 2.0 else "walk%d") % (int(floor(float(pet["phase"]))) & 7)
	else:
		pet["wait"] = float(pet["wait"]) - dt
		if float(pet["peck"]) > 0.0:
			pet["peck"] = float(pet["peck"]) - dt
			fr = "peck%d" % (int(Time.get_ticks_msec() / 110) % 8)
		if float(pet["wait"]) <= 0.0:
			# 둥지 둘레 아무 데나 (걸을 수 있는 땅만)
			for k in 24:
				var nx := home.x + randf_range(-3.5, 3.5)
				var ny := home.y + randf_range(-3.0, 3.5)
				if _pet_path(Vector2(pet["x"], pet["y"]), Vector2(nx, ny)):
					pet["tx"] = nx; pet["ty"] = ny
					break
			pet["wait"] = randf_range(2.0, 5.0)
			pet["peck"] = randf_range(0.0, 1.6) if randf() < 0.5 else 0.0
			if randf() < 0.3: _critter_sfx("chicken", float(pet["x"]), float(pet["y"]))
	if bool(pet["back"]):
		fr += "_b"
	var t := Spr.tex("pets/rooster_" + fr)
	if t == null:
		return
	var sp: Sprite2D = pet["sprite"]
	sp.texture = t
	var kk := CHICKEN_SCALE
	sp.scale = Vector2(kk, kk)
	sp.flip_h = bool(pet["left"])
	sp.offset = Vector2(-t.get_width() / 2.0, -t.get_height() + 6.0)   # 발밑 여백 6점
	sp.position = Vector2(Data.bx(float(pet["x"]), float(pet["y"])), Data.by(float(pet["x"]), float(pet["y"])) + 3.0)


# ================================================================ NPC (자기 집 구역 안에서만 지냄)
var npc: Dictionary = {}       # 오로라
var npc2: Dictionary = {}      # 교수


func _update_npc(dt: float) -> void:
	_npc_step(dt, npc, "aurora", Game.npc_home)
	_npc_step(dt, npc2, "professor", Game.prof_home)


func _npc_step(dt: float, npc: Dictionary, who: String, home: Vector2) -> void:
	var z := Rect2i(int(home.x) - 1, int(home.y) - 1, 3, 3)      # 옮겨 둔 자리 둘레
	if home.x < 0.0:
		if who == "aurora":
			z = Game.npc_zones()[0]
		else:      # 교수는 따로 옮기기 전엔 오로라 가까이에서 지냄
			var ah: Vector2 = Game.npc_home if Game.npc_home.x >= 0.0 else Vector2(Game.npc_zones()[0].position) + Vector2(2.5, 2.5)
			z = Rect2i(int(ah.x) + 1, int(ah.y) - 2, 4, 4)
	if npc.is_empty():
		var s := Sprite2D.new()
		s.centered = false
		objects_layer.add_child(s)
		npc.merge({"x": z.position.x + z.size.x * 0.5, "y": z.position.y + z.size.y * 0.5, "tx": -1.0, "ty": -1.0, "wait": 1.0, "left": false,
			"back": false, "phase": 0.0, "mode": "idle", "sprite": s})
		if home.x >= 0.0:
			npc["x"] = home.x; npc["y"] = home.y
	var lifted: bool = npc.get("carried", false)
	if not lifted and _blocked(int(npc["x"]), int(npc["y"]), -1):      # 서 있던 자리에 건물이 생기면 비켜섬
		var fp := _free_near(int(npc["x"]), int(npc["y"]))
		if fp.x >= 0.0:
			npc["x"] = fp.x; npc["y"] = fp.y; npc["tx"] = -1.0
	var now := Time.get_ticks_msec() / 1000.0
	if lifted:
		npc["tx"] = -1.0; npc["mode"] = "wave"
	elif npc["tx"] >= 0.0:
		var dx: float = npc["tx"] - npc["x"]
		var dy: float = npc["ty"] - npc["y"]
		var d := sqrt(dx * dx + dy * dy)
		if d < 0.05:
			npc["tx"] = -1.0
			npc["wait"] = 2.5 + randf() * 5.0
			npc["mode"] = ["idle", "idle", "work", "wave"][randi() % 4]
		else:
			var st: float = min(d, 0.45 * dt)
			npc["x"] += dx / d * st; npc["y"] += dy / d * st
			npc["left"] = (dx - dy) < 0
			npc["back"] = (dx + dy) < -0.01
			npc["phase"] = fmod(npc["phase"] + dt * 9.0, 8.0)
	else:
		npc["wait"] -= dt
		if npc["wait"] <= 0.0:
			for k in 10:
				var tx := randf_range(z.position.x + 0.6, z.end.x - 0.6)
				var ty := randf_range(z.position.y + 0.6, z.end.y - 0.6)
				if _can_stand(int(tx), int(ty)):
					npc["tx"] = tx; npc["ty"] = ty
					break
			npc["wait"] = 2.0
	var fr := ""
	var flip := false
	if npc["tx"] >= 0.0:
		var dir := "side"
		if npc["back"]:
			dir = "back"
		elif abs(npc["ty"] - npc["y"]) > abs(npc["tx"] - npc["x"]):
			dir = "front"
		fr = "npc/%s_walk_%s_%d" % [who, dir, int(npc["phase"]) % 8]
		flip = npc["left"]   # 픽셀랩 대각선 그림: 왼쪽은 뒤집기
	else:
		match npc["mode"]:
			"work":
				fr = "npc/%s_work_%d" % [who, int(now * 8.0) % 8]
			"wave":
				fr = "npc/%s_wave_%d" % [who, int(now * 8.0) % 8]
			_:
				fr = "npc/%s_idle_%d" % [who, int(now * 6.0) % 9]
	var t := Spr.tex(fr)
	var s: Sprite2D = npc["sprite"]
	if t == null:
		return
	s.texture = t
	s.flip_h = flip
	var k := 41.0 / (t.get_height() * 0.95)      # 그림 속 몸 높이(그림의 95%)가 주민 키(41)와 같게
	s.scale = Vector2(k, k)
	s.offset = Vector2(-t.get_width() / 2.0, -t.get_height())
	s.position = Vector2(Data.bx(float(npc["x"]), float(npc["y"])), Data.by(float(npc["x"]), float(npc["y"])))
	s.rotation = sin(now * 9.0) * 0.13 if lifted else 0.0
	s.z_index = 60 if lifted else 0
	if lifted:
		s.offset.y -= 12.0 / k


## 밭 안의 일할 자리: 앞쪽 절반(작물 앞에 서 보이게)에서 이랑 하나
func _field_spot(j: Dictionary) -> Vector2:
	var w := float(j["w"]); var h := float(j["h"])
	for k in 12:
		var p := Vector2(randf_range(0.45, w - 0.45), randf_range(0.45, h - 0.45))
		if p.x + p.y >= (w + h) * 0.5 + 0.1:
			return p + Vector2(j["x"], j["y"])
	return Vector2(float(j["x"]) + w * 0.62, float(j["y"]) + h * 0.62)


## 일할 때 앞에 놓는 물건 (장작 받침·돌)
func _hold_tool(w: Dictionary) -> void:
	var st: Array = w["stand"]
	if st[3] == "" or (w.has("tool") and is_instance_valid(w["tool"])):
		return
	var t := Spr.tex(st[3])
	if t == null:
		return
	var ts := Sprite2D.new()
	_place_sprite(ts, t, Vector2(Data.bx(w["x"], w["y"]) + (-17.0 if st[2] else 17.0), Data.by(w["x"], w["y"]) + 5.0), st[4])
	objects_layer.add_child(ts)
	w["tool"] = ts


func _drop_tool(w: Dictionary) -> void:
	if w.has("tool"):
		if is_instance_valid(w["tool"]):
			w["tool"].queue_free()
		w.erase("tool")


## 밭일: 한자리에서 몇 번 괭이질하고 옆 이랑으로 조금 옮겨 감
func _step_field(w: Dictionary, dt: float) -> void:
	if w.get("fgo", false):
		var to: Vector2 = w["fto"]
		var d := to - Vector2(w["x"], w["y"])
		if d.length() < 0.03:
			w["fgo"] = false
			w["fwait"] = randf_range(4.0, 7.0)
			return
		var st := d.normalized() * minf(d.length(), 0.45 * dt)
		w["x"] += st.x; w["y"] += st.y
		w["left"] = (d.x - d.y) < 0
		w["back"] = (d.x + d.y) < -0.01
		return
	w["back"] = false
	w["fwait"] = float(w.get("fwait", 4.0)) - dt
	if w["fwait"] <= 0.0:
		w["fto"] = _field_spot(w["field"])
		w["fgo"] = true


## 일터(또는 놀 곳) 둘레의 빈자리: 앞쪽(왼쪽 앞·오른쪽 앞)부터, 다른 건물·주민과 안 겹치게. 없으면 (-1,-1)
func _spot_beside(x: int, y: int, w: int, h: int, who: Dictionary) -> Vector2:
	var front: Array = []
	var back: Array = []
	for i in w * 2:
		front.append(Vector2(x + 0.25 + 0.5 * i, y + h + 0.32)); back.append(Vector2(x + 0.25 + 0.5 * i, y - 0.32))
	for i in h * 2:
		front.append(Vector2(x + w + 0.32, y + 0.25 + 0.5 * i)); back.append(Vector2(x - 0.32, y + 0.25 + 0.5 * i))
	for group in [front, back]:
		var best := Vector2(-1, -1)
		var bd := 1e9
		for p in group:
			var tx := int(floor(p.x)); var ty := int(floor(p.y))
			if not _walk(tx, ty) or _blocked(tx, ty, -1):
				continue
			var taken := false
			for o in walkers:
				if o != who and (Vector2(o["x"], o["y"]).distance_to(p) < 0.42 or Vector2(o.get("spot", Vector2(-9, -9))).distance_to(p) < 0.42):
					taken = true; break
			if taken:
				continue
			var d := Vector2(who["x"], who["y"]).distance_to(p)
			if d < bd:
				bd = d; best = p
		if best.x >= 0.0:
			return best
	return Vector2(-1, -1)


func _path_to_spot(w: Dictionary, sp: Vector2) -> Array:
	if sp.x < 0.0:
		return []
	var gx := int(floor(sp.x)); var gy := int(floor(sp.y))
	var p := _find_path(int(w["x"]), int(w["y"]), func(a, b): return a == gx and b == gy, -1)
	if not p.is_empty():
		if p.size() > 1:
			p.pop_front()
			p.pop_back()
		else:
			p.clear()
		p.append(sp - Vector2(0.5, 0.5))   # 마지막은 칸 가운데가 아니라 정한 자리
	return p


func _free_near(x: int, y: int) -> Vector2:
	for r in range(1, 7):
		for dy in range(r, -r - 1, -1):
			for dx in range(r, -r - 1, -1):
				if maxi(absi(dx), absi(dy)) == r and _walk(x + dx, y + dy) and not _blocked(x + dx, y + dy, -1):
					return Vector2(x + dx + 0.5, y + dy + 0.5)
	return Vector2(-1, -1)


const LEISURE := {"bonfire": "smile", "bench": "smile", "flowerbed": "smile", "pretty_bush": "smile", "cauldron": "smile", "cafeteria": "smile", "ancient_bar": "smile", "theater": "star", "trading_post": "coin"}


## 쉬는 주민: 모닥불·주점 같은 곳에 놀러 가거나, 다른 주민에게 가서 수다
func _plan_leisure(w: Dictionary) -> bool:
	var r := randf()
	if r < 0.4:
		var places: Array = []
		for b in Game.buildings:
			if LEISURE.has(b["type"]) and int(b["level"]) >= 1 and absf(float(b["x"]) - w["x"]) + absf(float(b["y"]) - w["y"]) < 16.0:
				places.append(b)
		if places.is_empty():
			return false
		var b: Dictionary = places[randi() % places.size()]
		var d := Game.bdef(b)
		var sp := _spot_beside(int(b["x"]), int(b["y"]), int(d["w"]), int(d["h"]), w)
		var p := _path_to_spot(w, sp)
		if p.is_empty() or p.size() > 22:
			return false
		w["path"] = p; w["spot"] = sp; w["visit"] = LEISURE[b["type"]]
		w["look"] = Vector2(int(b["x"]) + int(d["w"]) / 2.0, int(b["y"]) + int(d["h"]) / 2.0)
		return true
	if r < 0.75:
		for o in walkers:
			if o == w or int(o["job"]) >= 0 or not o["path"].is_empty() or o.get("visit", "") == "chat":
				continue
			var od := Vector2(o["x"], o["y"])
			if od.distance_to(Vector2(w["x"], w["y"])) > 9.0:
				continue
			for off in [Vector2(0.7, -0.7), Vector2(-0.7, 0.7)]:   # 화면에서 바로 왼쪽·오른쪽 옆
				var sp: Vector2 = od + off
				if not _walk(int(sp.x), int(sp.y)) or _blocked(int(sp.x), int(sp.y), -1):
					continue
				var p := _path_to_spot(w, sp)
				if p.is_empty() or p.size() > 14:
					continue
				w["path"] = p; w["spot"] = sp; w["visit"] = "chat"; w["friend"] = o; w["look"] = od
				o["wait"] = 14.0
				return true
	return false


func _arrive_leisure(w: Dictionary) -> void:
	w["spot"] = Vector2(-9, -9)
	var v: String = w.get("visit", "")
	if v == "":
		return
	var now := Time.get_ticks_msec() / 1000.0
	var stay := 6.0 + randf() * 4.0
	w["wait"] = stay
	_face(w, w["look"])
	if v == "treat":
		w["wait"] = 5.6; w["back"] = false; w["visit"] = ""
		w["drink_until"] = now + 5.0
		w["emote"] = "smile"; w["emote_from"] = now + 4.6; w["emote_until"] = now + 6.6
	elif v == "chat":
		var o: Dictionary = w["friend"]
		var ic: String = ["smile", "star", "smile", "smile"][randi() % 4]
		w["emote"] = ic; w["emote_from"] = now + 0.3; w["emote_until"] = now + stay * 0.45
		if int(o["job"]) < 0 and o["path"].is_empty():
			_face(o, Vector2(w["x"], w["y"]))
			o["wait"] = stay
			o["emote"] = "smile"; o["emote_from"] = now + stay * 0.5; o["emote_until"] = now + stay * 0.95
	else:
		w["emote"] = v; w["emote_from"] = now + 0.8; w["emote_until"] = now + stay * 0.7


func _face(w: Dictionary, at: Vector2) -> void:
	var dx: float = at.x - float(w["x"]); var dy: float = at.y - float(w["y"])
	w["left"] = (dx - dy) < 0
	w["back"] = (dx + dy) < -0.4


## 축하할 때 주민들이 폴짝폴짝
var cheer_until := 0.0
func cheer(sec: float = 3.0) -> void:
	cheer_until = Time.get_ticks_msec() / 1000.0 + sec
	Snd.play("cheer", -3.0)


# ================================================================ 주민 (한가하면 산책, 일이 생기면 그 자리로 가서 일함)
func _new_walker(x: float, y: float, seed: int) -> Dictionary:
	var s := Sprite2D.new()
	s.centered = false
	objects_layer.add_child(s)
	return {"x": x, "y": y, "seed": seed, "path": [], "wait": randf() * 2.0, "job": -1, "at_job": false,
		"left": false, "phase": 0.0, "speed": 0.85 + randf() * 0.3, "arrived": false, "sprite": s}


func _blocked(x: int, y: int, except: int) -> bool:
	var b := Game.solid_at(x, y)
	if not b.is_empty() and int(b["uid"]) != except:
		return true
	var o := Game.obstacle_at(x, y)
	return not o.is_empty() and int(o["uid"]) != except and not Game.odef(o)["walk"]


## 걸을 수 있는 칸: 땅이거나 고친 다리 위
func _walk(x: int, y: int) -> bool:
	if Data.walkable(Data.tile(x, y)): return true
	var o := Game.obstacle_at(x, y)
	return not o.is_empty() and Game.odef(o)["walk"]


## 너비 우선 길찾기: goal(x,y) 를 만족하는 가장 가까운 칸까지
func _find_path(sx: int, sy: int, goal: Callable, except: int) -> Array:
	var nn := Data.n
	if sx < 0 or sy < 0 or sx >= nn or sy >= nn:
		return []
	var prev := {}
	var start := sy * nn + sx
	prev[start] = -1
	var q: Array = [start]
	var head := 0
	var found := -1
	while head < q.size() and head < 4000:
		var v: int = q[head]
		head += 1
		var x := v % nn
		var y := v / nn
		if goal.call(x, y):
			found = v
			break
		for d in DIRS:
			var nx: int = x + d.x
			var ny: int = y + d.y
			if nx < 0 or ny < 0 or nx >= nn or ny >= nn:
				continue
			var id := ny * nn + nx
			if prev.has(id):
				continue
			if not _walk(nx, ny):
				continue
			if not goal.call(nx, ny) and _blocked(nx, ny, except):
				continue
			prev[id] = v
			q.append(id)
	if found < 0:
		return []
	var out: Array = []
	var cur := found
	while cur >= 0:
		out.push_front(Vector2i(cur % nn, cur / nn))
		cur = prev[cur]
	return out


func _active_jobs() -> Array:
	var out: Array = []
	for b in Game.buildings:
		if b["state"] in ["construct", "upgrade", "deal"] and int(b["jobWorkers"]) > 0:
			var d := Game.bdef(b)
			out.append({"uid": int(b["uid"]), "need": int(b["jobWorkers"]), "x": int(b["x"]), "y": int(b["y"]), "w": int(d["w"]), "h": int(d["h"]),
				"field": b["type"] == "patch" and b["state"] == "deal", "stands": STATIONS.get(b["type"], []) if b["state"] == "deal" else []})
	for o in Game.obstacles.values():
		if o["state"] == "work" and int(o["jobWorkers"]) > 0:
			var d := Game.odef(o)
			out.append({"uid": int(o["uid"]), "need": int(o["jobWorkers"]), "x": int(o["x"]), "y": int(o["y"]), "w": int(d["w"]), "h": int(d["h"]), "haul": o["type"] == "cave"})
	if not Game.explore.is_empty() and int(Game.explore["jobWorkers"]) > 0:
		var t := Game.territory_by_id(Game.explore["tid"])
		if not t.is_empty():
			var at := _sign_tile(t)
			out.append({"uid": int(Game.explore["uid"]), "need": int(Game.explore["jobWorkers"]), "x": at.x, "y": at.y,
				"w": 1, "h": 1, "explore": true, "area": t["area"]})
	return out


func _near(j: Dictionary, x: int, y: int) -> bool:
	if j.get("explore", false):
		# 탐험: 연 땅 쪽에서 그 영토와 맞닿은 칸까지 가면 됨
		if not Game.is_unlocked(x, y):
			return false
		var r: Rect2i = j["area"]
		return Data.in_area(r, x + 1, y) or Data.in_area(r, x - 1, y) or Data.in_area(r, x, y + 1) or Data.in_area(r, x, y - 1)
	var inside: bool = x >= j["x"] and x < j["x"] + j["w"] and y >= j["y"] and y < j["y"] + j["h"]
	return x >= j["x"] - 1 and x <= j["x"] + j["w"] and y >= j["y"] + j["h"] - 1 and y <= j["y"] + j["h"] and not inside


## 생산 건물 안에서 일하는 자리: [칸 x, 칸 y, 왼쪽 보기, 앞에 놓는 물건, 물건 폭]. 두 번째 일꾼은 다음 자리
const STATIONS := {
	"forester": [[1.22, 1.72, false, "deco/chopblock", 23.0], [1.86, 1.12, true, "deco/chopblock", 23.0]],
	"quarry": [[1.72, 1.95, false, "obstacles/stone", 24.0], [1.3, 2.5, true, "obstacles/stone", 24.0]],
	"lumber_mill": [[1.3, 2.62, false, "", 0.0], [2.72, 1.8, true, "deco/chopblock", 23.0]],
	"stone_mill": [[1.45, 2.42, false, "", 0.0], [2.72, 1.85, true, "obstacles/stone", 22.0]],
	"pig_farm": [[1.6, 2.68, false, "", 0.0], [2.35, 2.5, true, "", 0.0]],
	"shaman_shop": [[1.12, 1.72, false, "", 0.0], [1.82, 1.12, true, "", 0.0]],
	"bathhouse": [[1.15, 2.62, false, "", 0.0], [2.72, 1.6, true, "", 0.0]],
	"marble_pit": [[0.62, 1.9, false, "obstacles/stone", 22.0], [1.95, 0.62, true, "obstacles/stone", 22.0]],
	"sand_pit": [[0.75, 1.95, false, "", 0.0], [2.0, 0.62, true, "", 0.0]],
	"marble_shop": [[0.62, 1.7, false, "", 0.0], [1.7, 0.5, true, "", 0.0]],
	"hotel": [[0.3, 1.85, false, "", 0.0], [2.15, 0.3, true, "", 0.0]],
	"theater": [[1.35, 2.2, false, "", 0.0], [2.0, 1.75, true, "", 0.0]],
	"ancient_bar": [[1.12, 1.86, false, "", 0.0], [1.88, 1.2, true, "", 0.0]],
	"trading_post": [[1.1, 1.8, false, "", 0.0], [1.85, 1.3, true, "", 0.0]],
	"chicken_lair": [[1.0, 1.72, false, "", 0.0], [1.74, 1.06, true, "", 0.0]]}


## 일터로 보내기 (들어 옮긴 주민도 이걸로 다시 일하러 감)
func _go_job(w: Dictionary, j: Dictionary) -> void:
	w["at_job"] = false
	w.erase("field"); w.erase("stand"); w.erase("haul")
	if j.get("explore", false):
		w["spot"] = Vector2(-1, -1)
		w["path"] = _find_path(int(w["x"]), int(w["y"]), func(gx, gy): return _near(j, gx, gy), int(j["uid"]))
		if w["path"].is_empty():
			w["at_job"] = true
		return
	var sp := _spot_beside(int(j["x"]), int(j["y"]), int(j["w"]), int(j["h"]), w)
	w["spot"] = sp
	w["path"] = _path_to_spot(w, sp)
	var inp := Vector2(-1, -1)
	if j.get("haul", false):       # 동굴: 들락날락하며 돌을 퍼냄
		w["field"] = j
		w["haul"] = {"ph": "to", "t": 0.0, "n": 0}
	elif j.get("field", false):      # 밭일은 밭 안에 들어가서
		inp = _field_spot(j)
	else:
		for st in j.get("stands", []):      # 생산 건물은 마당 안 정해진 자리에서
			var taken := false
			for o in walkers:
				taken = taken or (not is_same(o, w) and int(o["job"]) == int(j["uid"]) and o.get("stand", []) == st)
			if not taken:
				inp = Vector2(float(j["x"]) + st[0], float(j["y"]) + st[1])
				w["stand"] = st
				break
	if inp.x >= 0.0:
		w["field"] = j
		if w["path"].is_empty():
			w["x"] = inp.x; w["y"] = inp.y
		else:
			w["path"].append(inp - Vector2(0.5, 0.5))
	elif w["path"].is_empty() and sp.x >= 0.0:   # 길이 막혔으면 일터 옆 빈자리로 옮겨 바로 시작
		w["x"] = sp.x; w["y"] = sp.y
	if w["path"].is_empty():
		w["at_job"] = true


func _update_walkers(dt: float) -> void:
	if Game.areas.is_empty():
		return
	var ground: Array = Data.area_tiles(Game.areas[randi() % Game.areas.size()])
	var want: int = clamp(Game.population(), 0, 60)
	var mx := Data.start_area.position.x + 12.5
	var my := Data.start_area.position.y + 20.5
	for b in Game.buildings:
		if b["type"] == "main":
			mx = int(b["x"]) + 2.5; my = int(b["y"]) + 4.5
	while walkers.size() < want:
		walkers.append(_new_walker(mx, my, walkers.size() * 7 + 3))
	while walkers.size() > want:
		var w: Dictionary = walkers.pop_back()
		w["sprite"].queue_free()
		_drop_tool(w)
	# 일 배정
	var jobs := _active_jobs()
	var ids := {}
	for j in jobs:
		ids[j["uid"]] = true
	for w in walkers:
		if int(w["job"]) >= 0 and not ids.has(int(w["job"])):
			w["job"] = -1; w["at_job"] = false; w["arrived"] = false; w["path"] = []; w["wait"] = 1.0 + randf() * 2.0
	for j in jobs:
		var have := 0
		for w in walkers:
			if int(w["job"]) == int(j["uid"]):
				have += 1
		while have < int(j["need"]):
			var best: Dictionary = {}
			var bd := 1e9
			for w in walkers:
				if int(w["job"]) < 0:
					var dd: float = abs(float(w["x"]) - j["x"]) + abs(float(w["y"]) - j["y"])
					if dd < bd:
						bd = dd; best = w
			if best.is_empty():
				break
			best["job"] = j["uid"]; best["at_job"] = false; best["arrived"] = false; best["visit"] = ""
			best["emote_until"] = 0.0
			_go_job(best, j)
			have += 1
	# 걷기
	var cheering := Time.get_ticks_msec() / 1000.0 < cheer_until
	for w in walkers:
		if w.get("carried", false):
			continue
		if cheering and int(w["job"]) < 0:      # 축하할 땐 멈춰 서서 박수
			continue
		var path: Array = w["path"]
		if not path.is_empty():
			var nx: float = path[0].x + 0.5
			var ny: float = path[0].y + 0.5
			var dx: float = nx - w["x"]
			var dy: float = ny - w["y"]
			var dist := sqrt(dx * dx + dy * dy)
			# 평소엔 아주 느긋하게, 일이 생기면 부랴부랴 달려감
			var spd: float = w["speed"] * (3.2 if int(w["job"]) >= 0 else (1.9 if w.get("visit", "") == "treat" else 0.55))
			if dist < 0.04:
				path.pop_front()
				if path.is_empty() and int(w["job"]) >= 0:
					w["at_job"] = true
				elif path.is_empty():
					_arrive_leisure(w)
			else:
				var step: float = min(dist, spd * dt)
				w["x"] = w["x"] + dx / dist * step
				w["y"] = w["y"] + dy / dist * step
				w["left"] = (dx - dy) < 0
				w["back"] = (dx + dy) < -0.01
				w["phase"] = fmod(w["phase"] + dt * (14.0 if int(w["job"]) >= 0 else 5.0), TAU)
			continue
		if w.has("field"):
			if int(w["job"]) >= 0 and w["at_job"]:
				if w.has("haul"):
					_step_haul(w, dt)
				elif not w.has("stand"):
					_step_field(w, dt)
			else:   # 일이 끝나면 밭 밖으로 걸어 나감
				var fj: Dictionary = w["field"]
				w.erase("field"); w.erase("stand"); w.erase("haul")
				var outp := _spot_beside(int(fj["x"]), int(fj["y"]), int(fj["w"]), int(fj["h"]), w)
				if outp.x >= 0.0:
					w["path"] = [outp - Vector2(0.5, 0.5)]
					continue
		elif _blocked(int(w["x"]), int(w["y"]), -1):   # 서 있던 자리에 건물이 생김 → 가까운 빈자리로 비켜섬
			var fr2 := _free_near(int(w["x"]), int(w["y"]))
			if fr2.x >= 0.0:
				w["x"] = fr2.x; w["y"] = fr2.y
		if int(w["job"]) >= 0:
			if w["at_job"] and not w["arrived"]:
				w["arrived"] = true
				Game.arrive(int(w["job"]))
			continue
		if w.has("treat"):
			_go_treat(w)
			continue
		if w["wait"] > 0:
			w["wait"] = w["wait"] - dt
			continue
		w["visit"] = ""
		if _plan_leisure(w):
			w["wait"] = 1.0
			continue
		for k in 25:
			if ground.is_empty():
				break
			var gv: Vector2i = ground[randi() % ground.size()]
			var tx := gv.x
			var ty := gv.y
			if not _walk(tx, ty):
				continue
			if not Game.solid_at(tx, ty).is_empty() or not Game.obstacle_at(tx, ty).is_empty():
				continue
			var p := _find_path(int(w["x"]), int(w["y"]), func(gx, gy): return gx == tx and gy == ty, -1)
			if not p.is_empty() and p.size() <= 9:
				w["path"] = p
				break
		w["wait"] = 1.5 + randf() * 3.5     # 잠깐 멈춰 서 있다가 다시 어슬렁
	# 그림
	var now := Time.get_ticks_msec() / 1000.0
	for w in walkers:
		var s: Sprite2D = w["sprite"]
		var look: int = int(w["seed"]) % 4
		var fr := "idle%d" % (int(now * 6.0 + float(w["seed"]) * 2.1) % 9)
		s.rotation = 0.0
		s.z_index = 0
		s.modulate.a = 1.0
		if not w.has("haul") and w.has("pile"):
			if is_instance_valid(w["pile"]): w["pile"].queue_free()
			w.erase("pile")
		if not (w["at_job"] and w.has("stand")):
			_drop_tool(w)
		if w.get("carried", false):
			w["back"] = false
			s.rotation = sin(now * 9.0) * 0.13
			s.z_index = 60
		elif now < cheer_until and not w.has("haul") and (int(w["job"]) < 0 or w["at_job"]):
			w["back"] = false; w["left"] = false
			_drop_tool(w)
			fr = "clap%d" % [2, 3, 4, 3][int(now * 9.0 + float(w["seed"]) * 1.3) % 4]      # 벌렸다 마주치기
		elif int(w["job"]) < 0 and now < float(w.get("drink_until", 0.0)) and w["path"].is_empty():
			w["back"] = false
			fr = "drink%d" % (int(now * 5.0) % 8)
		elif w["at_job"] and w.has("haul"):
			fr = _haul_frame(w, s, now)
		elif w["at_job"] and w.has("stand"):
			w["left"] = w["stand"][2]; w["back"] = false
			var sf := int(now * 7.0 + float(w["seed"]) * 0.37) % 8
			fr = "%s%d" % [_work_anim(int(w["job"])), sf]
			if sf < int(w.get("lastf", 0)):      # 한 바퀴 돌 때마다 (느린 화면에서도 안 놓치게)
				_work_sfx(w)
			w["lastf"] = sf
			_hold_tool(w)
		elif w["at_job"] and w.has("field"):
			if w.get("fgo", false):
				fr = "walk%d" % (int(now * 7.0) % 8)
			else:
				var hf := int(now * 8.0 + float(w["seed"]) * 0.37) % 8
				fr = "hoe%d" % hf
				if hf < int(w.get("lastf", 0)):      # 한 바퀴 돌 때마다 (느린 화면에서도 안 놓치게)
					_work_sfx(w)
				w["lastf"] = hf
		elif w["at_job"]:
			# 일터 쪽을 바라보고 일함 (4장)
			var jj := Game.job_by_uid(int(w["job"]))
			if not jj.is_empty() and jj.has("x"):
				var jx: float = float(jj["x"]) + float(jj.get("w", 1)) * 0.5 - float(w["x"])
				var jy: float = float(jj["y"]) + float(jj.get("h", 1)) * 0.5 - float(w["y"])
				w["left"] = (jx - jy) < 0
				w["back"] = (jx + jy) < -0.01
			var wf := int(now * 8.0 + float(w["seed"]) * 0.37) % 8
			fr = "%s%d" % [_work_anim(int(w["job"])), wf]
			if wf == 4 and int(w.get("lastf", 0)) != 4:
				_work_sfx(w)
			w["lastf"] = wf
		elif not w["path"].is_empty():
			fr = "walk%d" % (int(floor(w["phase"] / (TAU / 8.0))) & 7)
		if w.get("back", false):
			fr += "_b"
		var t := Spr.tex("people/villager_%d_%s" % [look, fr])
		if t == null:
			continue
		s.texture = t
		var k := VILLAGER_H / float(t.get_height())
		s.scale = Vector2(k, k)
		s.flip_h = w["left"]
		s.offset = Vector2(-t.get_width() / 2.0, -t.get_height())
		s.position = Vector2(Data.bx(w["x"], w["y"]), Data.by(w["x"], w["y"]) + 3.0)
		if w.get("carried", false):
			s.offset.y -= 12.0 / k


## 동굴 일: 입구로 들어감 → 안에서 잠깐 → 돌 바구니를 안고 나옴 → 앞에 쏟음
func _step_haul(w: Dictionary, dt: float) -> void:
	var h: Dictionary = w["haul"]
	var j: Dictionary = w["field"]
	var door := Vector2(float(j["x"]) + 1.54, float(j["y"]) + 2.3)
	var fx := int(j["x"]) + 1; var fy := int(j["y"]) + 3
	var out := Vector2(door.x, float(j["y"]) + (3.5 if Data.walkable(Data.tile(fx, fy)) and not _blocked(fx, fy, -1) else 2.9))
	h["t"] = float(h["t"]) - dt
	match h["ph"]:
		"to":
			if _haul_move(w, out, 1.4 * dt): h["ph"] = "in"
		"in":
			if _haul_move(w, door, 0.9 * dt): h["ph"] = "hid"; h["t"] = 2.6
		"hid":
			if h["t"] <= 0.0: h["ph"] = "out"
		"out":
			if _haul_move(w, out, 0.7 * dt):
				h["ph"] = "dump"; h["t"] = 1.2; h["n"] = mini(int(h["n"]) + 1, 4)
				_haul_pile(w, out)
		"dump":
			if h["t"] <= 0.0: h["ph"] = "in"


func _haul_move(w: Dictionary, to: Vector2, step: float) -> bool:
	var d := to - Vector2(w["x"], w["y"])
	if d.length() < 0.02:
		return true
	var st := d.normalized() * minf(d.length(), step)
	w["x"] += st.x; w["y"] += st.y
	w["left"] = (d.x - d.y) < 0
	w["back"] = (d.x + d.y) < -0.01
	return false


func _haul_pile(w: Dictionary, at: Vector2) -> void:
	if not w.has("pile") or not is_instance_valid(w["pile"]):
		w["pile"] = Sprite2D.new()
		objects_layer.add_child(w["pile"])
	var t := Spr.tex("obstacles/stone")
	if t != null:
		_place_sprite(w["pile"], t, Vector2(Data.bx(at.x, at.y) - 19.0, Data.by(at.x, at.y) + 5.0), 14.0 + 4.0 * int(w["haul"]["n"]))
	if cam.zoom.x >= 0.45 and _view_rect().has_point(w["pile"].position):
		Snd.play("drop", -8.0, 0.1)


func _haul_frame(w: Dictionary, s: Sprite2D, now: float) -> String:
	var ph: String = w["haul"]["ph"]
	var f := int(now * 8.0 + float(w["seed"])) % 8
	if ph in ["in", "out", "hid"]:      # 입구 안쪽으로 갈수록 어두운 굴에 묻힘
		s.modulate.a = 0.0 if ph == "hid" else clampf((float(w["y"]) - float(w["field"]["y"]) - 2.32) / 0.22, 0.0, 1.0)
	if ph in ["out", "hid"]:
		w["back"] = false
		return "haul%d" % f
	if ph == "dump":
		w["back"] = false; w["left"] = true
		return "weed%d" % clampi(int((1.2 - float(w["haul"]["t"])) / 1.2 * 8.0), 0, 7)
	return "walk%d" % f


## 앞(화면 아래쪽)에 선 건물에 가리지 않는 칸인지
func _in_sight(x: int, y: int) -> bool:
	for k in range(1, 4):
		for d in [Vector2i(k, k), Vector2i(k, k - 1), Vector2i(k - 1, k)]:
			if not Game.solid_at(x + d.x, y + d.y).is_empty():
				return false
	return true


## 소원을 들어준 손님: 그 건물로 가서 5초쯤 마심
func _go_treat(w: Dictionary) -> void:
	var b := Game.building_by_uid(int(w["treat"]))
	w.erase("treat")
	w["wait"] = 0.0
	if b.is_empty():
		return
	w["visit"] = "treat"
	w["path"] = []
	# 그 건물이 다른 건물에 꽉 둘러싸였으면 같은 종류의 다른 곳으로
	for c_b in [b] + Game.buildings.filter(func(o): return o["type"] == b["type"] and int(o["level"]) >= 1 and not is_same(o, b)):
		var d := Game.bdef(c_b)
		var c := Vector2(int(c_b["x"]) + int(d["w"]) / 2.0, int(c_b["y"]) + int(d["h"]) / 2.0)
		w["look"] = c
		for r in [2.0, 2.6, 3.4]:      # 건물 가까이면서 앞 건물에 가리지 않는 칸
			var p := _find_path(int(w["x"]), int(w["y"]), func(gx, gy): return Vector2(gx + 0.5, gy + 0.5).distance_to(c) <= r and not _blocked(gx, gy, -1) and _in_sight(gx, gy), -1)
			if not p.is_empty():
				w["path"] = p
				break
		if not w["path"].is_empty():
			break
	if w["path"].is_empty():
		_arrive_leisure(w)


## 일터에 맞는 일하는 동작 (픽셀랩 주민 동작 10가지)
func _work_anim(uid: int) -> String:
	if uid == Game.EXPLORE_UID:
		return "dig"
	var b := Game.building_by_uid(uid)
	if not b.is_empty():
		if b["state"] == "construct" or b["state"] == "upgrade":
			return "hammer"
		match String(b["type"]):
			"patch": return "hoe"
			"forester": return "chop"
			"ancient_bar": return "pour"
			"quarry": return "pick"
			"chicken_lair": return "feed"
			"lumber_mill": return "chop"
			"trading_post": return "feed"
			"pig_farm": return "feed"
			"shaman_shop", "bathhouse": return "pour"
			"theater", "hotel": return "clap"
		return "hammer"
	var j := Game.job_by_uid(uid)
	var t: String = j.get("type", "")
	if t in ["tree", "apple_tree", "big_tree", "stump"]:
		return "chop"
	if t in ["stone", "big_stone", "huge_stone", "gold_vein", "murlod_hut", "airplane", "guardian_2"]:
		return "pick"
	if t in ["bush", "grass", "berry_bush"]:
		return "weed"
	if t in ["chest", "chest_jamboa"]:
		return "dig"
	if t in Game.WALKERS:
		return "shoo"
	return "hammer"


const WORK_SND := {"forester": "chop", "lumber_mill": "saw", "quarry": "mine", "marble_pit": "mine", "stone_mill": "mine", "sand_pit": "shovel", "marble_shop": "mine", "patch": "hoe", "pig_farm": "feed", "chicken_lair": "feed",
	"ancient_bar": "pour", "bathhouse": "bath", "shaman_shop": "potion", "trading_post": "trade", "theater": "show", "altar": "show", "hotel": "hotel"}
const WORK_ALT := {"pour": "rustle", "trade": "rustle", "shovel": "rustle"}      # 아직 없는 소리 대신


## 돌아다니는 것들 울음: 가까이 보일 때만
func _critter_sfx(id: String, x: float, y: float) -> void:
	if cam.zoom.x >= 0.45 and _view_rect().grow(-40.0).has_point(Vector2(Data.bx(x, y), Data.by(x, y))):
		Snd.play(id, -9.0 if cam.zoom.x < 0.7 else -6.0, 0.1)


## 일하는 소리: 화면 안에 보이고 너무 멀리 축소하지 않았을 때만 (나무 찍기·돌 깨기·망치질·풀 헤치기)
func _work_sfx(w: Dictionary) -> void:
	if cam.zoom.x < 0.45:
		return
	var pos := Vector2(Data.bx(w["x"], w["y"]), Data.by(w["x"], w["y"]))
	if not _view_rect().grow(-40.0).has_point(pos):
		return
	var j := Game.job_by_uid(int(w["job"]))
	if j.is_empty() or Game.is_waiting(j):
		return
	var snd := "rustle"
	if j.has("state") and Game.building_by_uid(int(w["job"])).size() > 0:
		snd = "build" if (j["state"] == "construct" or j["state"] == "upgrade") else WORK_SND.get(j["type"], "rustle")
	elif int(w["job"]) == Game.EXPLORE_UID:
		snd = "step"
	elif j.has("type"):
		var t: String = j["type"]
		if t in ["tree", "apple_tree", "big_tree", "stump"]:
			snd = "chop"
		elif t in ["stone", "big_stone", "huge_stone", "gold_vein", "murlod_hut", "marble_rock", "airplane", "rockslide", "idol_broken", "idol_mended", "guardian_2"]:
			snd = "mine"
		elif t in ["chest", "chest_jamboa", "guardian_1", "sister_1"]:
			snd = "shovel"
		elif t in Game.WALKERS:
			snd = t
	Snd.play(snd, -7.0 if cam.zoom.x < 0.7 else -4.0, 0.1, WORK_ALT.get(snd, ""))


# ================================================================ 진행바·말풍선·미리보기 (매 프레임 다시 그림)
func _top_of(x: float, y: float, w: float, h: float) -> Vector2:
	return Vector2(Data.bx(x + w / 2.0, y + h / 2.0), Data.by(x + w / 2.0, y + h / 2.0) - (30.0 + 18.0 * min(w, h)))


func _sprite_top(s: Sprite2D, fallback: Vector2) -> Vector2:
	if s == null or not is_instance_valid(s) or s.texture == null:
		return fallback
	var r := _sprite_rect(s)
	return Vector2(r.position.x + r.size.x * 0.5, r.position.y + r.size.y * 0.12)


## 퀘스트 찾기: 대상마다 위에 천천히 오르내리는 화살표
const POINT_SEC := 600.0      # 길잡이(hud)가 할 일이 끝나면 지움
var pointers: Array = []        # [{"kind": b|o|w|s, "uid", "until"}]


func point_at(kind: String, uid: int) -> void:
	show_targets([[kind, uid]])


## 대상들에 화살표를 띄우고, 다 보이면 한가운데로·아니면 가장 가까운 것으로 화면을 옮김. list: [[종류, 번호], …]
func show_targets(list: Array, go: bool = true) -> void:
	pointers.clear()
	var until := Time.get_ticks_msec() / 1000.0 + POINT_SEC
	var box := Rect2(); var near := Vector2.ZERO; var nd := 1e12
	for it in list:
		pointers.append({"kind": it[0], "uid": it[1], "until": until})
		var p := _target_pos(it[0], it[1])
		if p == Vector2.INF:
			continue
		box = Rect2(p, Vector2.ZERO) if nd > 1e11 else box.expand(p)
		var d := p.distance_squared_to(cam.position)
		if d < nd:
			nd = d; near = p
	if nd > 1e11 or not go:
		return
	var v := _view_rect().size
	cam.position = box.get_center() if box.size.x < v.x * 0.6 and box.size.y < v.y * 0.5 else near
	_clamp_camera()


## 화살표가 가리킬 자리 (그림 위 가운데)
func _target_pos(kind: String, uid: Variant) -> Vector2:
	if kind == "w":
		var b := Game.building_by_uid(int(uid))
		var w := _wisher(b) if not b.is_empty() and Game.wish_ready(b) else {}
		return w["sprite"].position + Vector2(0, -44) if not w.is_empty() else Vector2.INF
	if kind == "s":
		var sg: Sprite2D = sign_sprites.get(uid)
		return sg.position + Vector2(0, -44) if sg != null and is_instance_valid(sg) else Vector2.INF
	var s: Sprite2D = (b_sprites if kind == "b" else o_sprites).get(int(uid))
	if s == null or not is_instance_valid(s):
		return Vector2.INF
	var r := _sprite_rect(s)
	return Vector2(r.position.x + r.size.x * 0.5, r.position.y + 2.0)


func _draw_pointer(c: CanvasItem, now: float) -> void:
	var t := Spr.tex("ui/s_down")
	var view := _view_rect()
	var bounce := (0.5 - 0.5 * cos(now * 3.2)) * 13.0      # 2초에 한 번쯤 부드럽게
	var seen := false; var near := Vector2.INF; var nd := 1e12
	for i in range(pointers.size() - 1, -1, -1):
		var p: Dictionary = pointers[i]
		var at := _target_pos(p["kind"], p["uid"])
		if float(p["until"]) < now or at == Vector2.INF:
			pointers.remove_at(i)
			continue
		if not view.has_point(at):
			var d := at.distance_squared_to(view.get_center())
			if d < nd: nd = d; near = at
			continue
		seen = true
		for mt in mark_taps:            # 말풍선이 떠 있으면 가리지 않게 그 위로
			if p["kind"] in ["b", "w"] and int(mt[1]) == int(p["uid"]) and mt[2] == (p["kind"] == "w"):
				at = Vector2((mt[0] as Rect2).get_center().x, (mt[0] as Rect2).position.y)
		_scl(c, at)
		var sz := 48.0
		c.draw_texture_rect(t, Rect2(at.x - sz / 2, at.y - sz - 4 - bounce, sz, sz), false)
		_unscl(c)
	if seen or near == Vector2.INF: return
	# 가리킬 것이 모두 화면 밖이면 화면 가장자리에서 그쪽을 가리킴
	var z := cam.zoom.x
	var m := view.grow_individual(-150.0 / z, -140.0 / z, -80.0 / z, -140.0 / z)
	var ctr := m.get_center()
	var dir := (near - ctr).normalized()
	var k := minf(m.size.x * 0.5 / maxf(absf(dir.x), 0.001), m.size.y * 0.5 / maxf(absf(dir.y), 0.001))
	var sz2 := 58.0
	c.draw_set_transform(ctr + dir * (k + bounce / z), dir.angle() - PI / 2.0, Vector2(1, 1) / z)
	c.draw_texture_rect(t, Rect2(-sz2 / 2, -sz2 / 2, sz2, sz2), false)
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## 소원 있는 손님: 그 건물에서 가까운 한가한 주민이 맡음 (소원을 들어줄 때까지 같은 사람)
var wishers: Dictionary = {}


func _wisher(b: Dictionary) -> Dictionary:
	var uid := int(b["uid"])
	if wishers.has(uid) and walkers.any(func(w): return is_same(w, wishers[uid])):
		return wishers[uid]
	wishers.erase(uid)
	var best: Dictionary = {}
	var bd := 1e9
	for w in walkers:
		if wishers.values().any(func(o): return is_same(o, w)):
			continue
		var d := absf(float(w["x"]) - float(b["x"])) + absf(float(w["y"]) - float(b["y"])) + (1000.0 if int(w["job"]) >= 0 else 0.0)
		if d < bd:
			bd = d; best = w
	if not best.is_empty():
		wishers[uid] = best
	return best


var debug_grid := false   # 화면 확인용(--ui=grid): 건물·장애물 자리 마름모 테두리


func _draw_foot(c: CanvasItem, x: float, y: float, w: float, h: float, col: Color) -> void:
	var pts := PackedVector2Array([Vector2(Data.bx(x, y), Data.by(x, y)), Vector2(Data.bx(x + w, y), Data.by(x + w, y)),
		Vector2(Data.bx(x + w, y + h), Data.by(x + w, y + h)), Vector2(Data.bx(x, y + h), Data.by(x, y + h)), Vector2(Data.bx(x, y), Data.by(x, y))])
	c.draw_polyline(pts, col, 2.0)


var mark_taps: Array = []      # 화면에 그린 말풍선 [네모, 건물 uid] — 건물보다 먼저 눌리게


func draw_overlay(c: CanvasItem) -> void:
	if debug_grid:
		for b in Game.buildings:
			var d := Game.bdef(b)
			_draw_foot(c, int(b["x"]), int(b["y"]), int(d["w"]), int(d["h"]), Color(0, 1, 1, 0.9))
		for o in Game.obstacles.values():
			var od: Dictionary = Data.obstacle_defs.get(o["type"], {})
			_draw_foot(c, int(o["x"]), int(o["y"]), int(od.get("w", 1)), int(od.get("h", 1)), Color(1, 0.9, 0, 0.9))
	if edit:      # 편집 중에는 말풍선·팻말 대신 고른 것만
		mark_taps.clear()
		for u in edit_sel.keys():
			var sb := Game.building_by_uid(u)
			if sb.is_empty(): continue
			for j in int(Game.bdef(sb)["h"]):
				for i in int(Game.bdef(sb)["w"]):
					_draw_tile(c, int(sb["x"]) + i, int(sb["y"]) + j, Color(1.0, 0.86, 0.2, 0.55), 0.04)
		if not ghost.is_empty(): _draw_ghost(c)
		return
	var view := _view_rect().grow(120)
	var now := Time.get_ticks_msec() / 1000.0
	var marks: Array = []
	for b in Game.buildings:
		var d := Game.bdef(b)
		var top := _sprite_top(b_sprites.get(int(b["uid"])), _top_of(int(b["x"]), int(b["y"]), int(d["w"]), int(d["h"])))
		if Game.wish_ready(b):         # 소원은 건물이 아니라 그 손님 머리 위에
			var ws := _wisher(b)
			if not ws.is_empty() and view.has_point(ws["sprite"].position):
				marks.append([ws["sprite"].position + Vector2(0, -42 - (12 if ws.get("carried", false) else 0)), "bubble", "ui/icon_food", b, "wish"])
		if not view.has_point(top):
			continue
		match b["state"]:
			"construct", "upgrade", "deal":
				marks.append([top, "time", b])
			"ready":
				marks.append([top, "bubble", _deal_icon(Game.current_deal(b)), b])
			_:
				if Game.tax_ready(b):
					marks.append([top, "bubble", "ui/icon_coin", b])
	for o in Game.obstacles.values():
		if o["state"] != "work":
			continue
		var d := Game.odef(o)
		var cx := int(o["x"]) + int(d["w"]) / 2.0
		var cy := int(o["y"]) + int(d["h"]) / 2.0
		var p := Vector2(Data.bx(cx, cy), Data.by(cx, cy) - 44.0 * int(d["w"]))
		if view.has_point(p):
			marks.append([p, "time", o])
	# 앞쪽 것부터 자리를 잡고, 겹치면 위로 밀어 올림
	marks.sort_custom(func(a, b): return a[0].y > b[0].y)
	var k := _overlay_px() / cam.zoom.x
	var used: Array = []
	mark_taps.clear()
	if not ghost.is_empty():      # 자리 고르는 중엔 말풍선을 치워 땅이 잘 보이게
		marks.clear()
	for mk in marks:
		var sz := (Vector2(76, 34) if mk[1] == "time" else Vector2(34, 46)) * k
		var at: Vector2 = mk[0]
		for n in 10:
			var r := Rect2(at.x - sz.x / 2.0, at.y - sz.y, sz.x, sz.y)
			var hit := false
			for ur in used:
				if ur.intersects(r):
					at.y = ur.position.y - 1.0; hit = true
			if not hit:
				break
		used.append(Rect2(at.x - sz.x / 2.0, at.y - sz.y, sz.x, sz.y))
		if mk[1] == "time":
			_draw_progress(c, at, float(mk[2]["jobStart"]), float(mk[2]["jobEnd"]))
		else:
			_draw_bubble(c, at, mk[2], now)
			mark_taps.append([Rect2(at.x - sz.x / 2.0, at.y - sz.y, sz.x, sz.y).grow(5.0 * k), int(mk[3]["uid"]), mk.size() > 4])
	_draw_territory_signs(c, view)
	_draw_floaters(c, now)
	if not ghost.is_empty():
		_draw_ghost(c)
	else:
		_draw_pointer(c, now)
	_draw_hold(c)


## 새 땅 팻말: 그 땅의 빈 칸에 심어 둔 진짜 물체 (나무 뒤로 가면 가려지고, 확대하면 같이 커짐)
var sign_sprites: Dictionary = {}
var sign_sig := ""
func _sync_signs() -> void:
	var ids := PackedStringArray()
	for t in sign_territories:
		if not Game.territory_open(t):
			ids.append(str(t["id"]))
	var sig := ",".join(ids) + "|" + str(Game.explore.get("tid", ""))
	if sig == sign_sig:
		return
	sign_sig = sig
	for k in sign_sprites.keys():
		if is_instance_valid(sign_sprites[k]):
			sign_sprites[k].queue_free()
	sign_sprites.clear()
	for t in sign_territories:
		if Game.territory_open(t):
			continue
		var ex: bool = not Game.explore.is_empty() and Game.explore["tid"] == t["id"]
		var tex := Spr.tex("ui/sign_explore" if ex else "ui/sign_plus")
		if tex == null:
			continue
		var at := _sign_tile(t)
		var s := Sprite2D.new()
		_place_sprite(s, tex, Vector2(Data.bx(at.x + 0.5, at.y + 0.5), Data.by(at.x + 0.5, at.y + 0.5) + 8.0), 40.0)
		_chunk_for(at.x, at.y).add_child(s)
		_shade(s, 4.0, 0.5, -0.22)
		sign_sprites[t["id"]] = s
		for dy in range(-1, 3):   # 팻말을 가리는 장식 나무는 비켜 줌
			for dx in range(-1, 3):
				var fk := Vector2i(at.x + dx, at.y + dy)
				if forest_decor.has(fk) and is_instance_valid(forest_decor[fk]):
					forest_decor[fk].visible = false


var _sign_at: Dictionary = {}   # 영토 → [연 땅 상태, 팻말 칸]


func _sign_tile(t: Dictionary) -> Vector2i:
	if _sign_at.has(t["id"]) and _sign_at[t["id"]][0] == areas_sig:
		return _sign_at[t["id"]][1]
	var tiles: Array = Data.area_tiles(t["area"])
	var land: Array = tiles.filter(func(c): return Data.buildable(Data.tile(c.x, c.y)))
	if land.is_empty():
		land = tiles
	var mid := Vector2.ZERO
	for c in land:
		mid += Vector2(c)
	mid /= float(land.size())
	var midx := Data.bx(mid.x + 0.5, mid.y + 0.5)
	var best := Vector2i(mid)
	var bs := 1e9
	for c in land:
		var x: int = c.x; var y: int = c.y
		if not Game.obstacle_at(x, y).is_empty():
			continue
		var at := Vector2(Data.bx(x + 0.5, y + 0.5), Data.by(x + 0.5, y + 0.5))
		var gap := 1e9   # 연 땅까지 거리 (px)
		for o in Game.areas:
			var r := Data.area_px(o)
			gap = minf(gap, Vector2(maxf(maxf(r.position.x - at.x, at.x - r.end.x), 0.0), maxf(maxf(r.position.y - at.y, at.y - r.end.y), 0.0)).length())
		var sc := absf(gap - 60.0) * 0.05 + absf(at.x - midx) * 0.035
		for d in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1), Vector2i(1, 2)]:
			if not Game.obstacle_at(x + d.x, y + d.y).is_empty():
				sc += 4.0
		if sc < bs:
			bs = sc; best = Vector2i(x, y)
	_sign_at[t["id"]] = [areas_sig, best]
	return best


func _draw_territory_signs(c: CanvasItem, view: Rect2) -> void:
	if cam.zoom.x < 0.3:
		return
	for t in sign_territories:
		var s: Sprite2D = sign_sprites.get(t["id"])
		if s == null or not is_instance_valid(s) or not view.grow(100).has_point(s.position):
			continue
		var exploring: bool = not Game.explore.is_empty() and Game.explore["tid"] == t["id"]
		_scl(c, s.position, 0.62)
		var name_ := str(t["name"])
		var tw := UIK.face(name_).get_string_size(name_, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 26.0
		_plate(c, Rect2(s.position.x - tw / 2.0, s.position.y + 3, tw, 24))
		_plate_text(c, name_, Vector2(s.position.x, s.position.y + 20.5), 16, Color8(255, 240, 208))
		_unscl(c)
		if exploring:
			_draw_progress(c, s.position + Vector2(0, -56), float(Game.explore["jobStart"]), float(Game.explore["jobEnd"]))


## 나무 판 (자원 칸·창 테두리와 같은 갈색 나무 + 밝은 테)
func _plate(c: CanvasItem, r: Rect2) -> void:
	UIK.draw_wood(c, r.grow(2.0), 9)


func _plate_text(c: CanvasItem, t: String, base: Vector2, size: int, col: Color) -> void:
	UIK.draw_num(c, t, Vector2(base.x, base.y - size * 0.37), size, col)


func _draw_progress(c: CanvasItem, at: Vector2, start: float, end: float) -> void:
	_scl(c, at)
	var W := 72.0; var H := 30.0
	var r := Rect2(at.x - W / 2, at.y - H, W, H)
	_plate(c, r)
	var label := ""
	var p := 0.0
	if start < 0.0:   # 일꾼이 오는 중
		label = "가는 중" + ".".repeat(1 + int(Time.get_ticks_msec() / 400) % 3)
	else:
		p = clamp((Game.clock - start) / max(0.001, end - start), 0.0, 1.0)
		label = Data.fmt_time(end - Game.clock)
	_plate_text(c, label, Vector2(at.x, r.position.y + 17.0), 15, Color8(255, 240, 208))
	var bar := Rect2(r.position.x + 7, r.end.y - 9, W - 14, 5)
	c.draw_rect(bar, Color8(50, 28, 16))
	if p > 0.0:
		c.draw_rect(Rect2(bar.position, Vector2(bar.size.x * p, bar.size.y)), Color8(142, 206, 74))
		c.draw_rect(Rect2(bar.position, Vector2(bar.size.x * p, 2)), Color8(196, 236, 128))
	_unscl(c)


## 거래가 끝났을 때 말풍선에 넣을 그림: 작물 그림, 없으면 받는 자원
func _deal_icon(dl: Dictionary) -> String:
	if Spr.tex("items/crop_" + str(dl.get("id", ""))) != null:
		return "items/crop_" + str(dl["id"])
	for key in dl.get("reward", {}).keys():
		var n: String = {"gold": "coin", "food": "food", "wood": "wood", "stone": "stone", "lumber": "lumber", "cut_stone": "cut_stone", "marble": "marble", "sand": "sand", "cut_marble": "cut_marble"}.get(str(key), "")
		if n != "":
			return "ui/icon_" + n
	return "ui/icon_star"


## 멀리 볼 때는 주민을 안 움직이니 기다리는 일은 바로 시작
func _auto_arrive() -> void:
	for j in _active_jobs():
		var job := Game.job_by_uid(int(j["uid"]))
		while not job.is_empty() and Game.is_waiting(job):
			Game.arrive(int(j["uid"]))


## 건물 위 표시는 확대·축소와 상관없이 화면에서 늘 같은 크기
func _overlay_px() -> float:
	return clampf(1.25 + 0.28 * cam.zoom.x, 1.4, 1.95)


func _scl(c: CanvasItem, at: Vector2, mul: float = 1.0) -> void:
	var k := _overlay_px() * mul / cam.zoom.x
	c.draw_set_transform(at * (1.0 - k), 0.0, Vector2(k, k))


func _unscl(c: CanvasItem) -> void:
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## 원작처럼 흰 방패 말풍선 (위아래로 살짝 흔들림)
func _draw_bubble(c: CanvasItem, at: Vector2, icon: String, now: float) -> void:
	_scl(c, at)
	_draw_bubble_raw(c, at, icon, now)
	_unscl(c)


func _draw_bubble_raw(c: CanvasItem, at: Vector2, icon: String, now: float) -> void:
	# 원작처럼 크림 방패 안에 그림 (그림이 없으면 글자 그림문자)
	var bob := sin(now * 4.0) * 2.5
	var sw := 34.0
	var sh_t := Spr.tex("ui2/shield_cream")
	var sh := sw * (float(sh_t.get_height()) / sh_t.get_width() if sh_t != null else 1.2)
	var r := Rect2(at.x - sw / 2, at.y - sh - 4 + bob, sw, sh)
	if sh_t != null:
		c.draw_texture_rect(sh_t, r, false)
	var it := Spr.tex(icon)
	if it != null:
		c.draw_texture_rect(it, Rect2(r.position.x + sw * 0.16, r.position.y + sh * 0.14, sw * 0.68, sw * 0.68), false)


## 칸 하나를 마름모로 칠함 (m: 안쪽 여백, 칸 비율)
func _draw_tile(c: CanvasItem, i: float, j: float, col: Color, m: float) -> void:
	var a := i + m; var b := j + m; var e := i + 1.0 - m; var f := j + 1.0 - m
	c.draw_colored_polygon(PackedVector2Array([Vector2(Data.bx(a, b), Data.by(a, b)), Vector2(Data.bx(e, b), Data.by(e, b)),
		Vector2(Data.bx(e, f), Data.by(e, f)), Vector2(Data.bx(a, f), Data.by(a, f))]), col)


## 배치 표시: 놓을 수 있는 칸은 초록 칸, 막힌 칸은 빨간 칸에 X. 놓을 자리는 진하게 + 테두리 + 위에 큰 표시
func _draw_ghost(c: CanvasItem) -> void:
	var w := int(ghost["w"]); var h := int(ghost["h"])
	var ok := _ghost_ok()
	var gx := ghost_pos.x; var gy := ghost_pos.y
	var ign := moving_uid if moving_uid >= 0 else moving_obs
	var R := 13
	var view := _view_rect().grow(40.0)
	for j in range(gy - R, gy + h + R):
		for i in range(gx - R, gx + w + R):
			if (i >= gx and i < gx + w and j >= gy and j < gy + h) or not Game.is_unlocked(i, j):
				continue
			var tl := Data.tile(i, j)
			if tl == "~" or tl == "w" or tl == "^" or not view.has_point(Vector2(Data.bx(i + 0.5, j + 0.5), Data.by(i + 0.5, j + 0.5))):
				continue
			# 멀어질수록 옅어짐 (표시가 뚝 끊겨 보이지 않게)
			var far := maxi(maxi(gx - i, i - gx - w + 1), maxi(gy - j, j - gy - h + 1))
			var fade := clampf(float(R - far) / 5.0, 0.0, 1.0)
			if Game.terrain_ok(i, j, 1, 1) and Game.is_free(i, j, 1, 1, ign):
				_draw_tile(c, i, j, Color(0.62, 1.0, 0.42, 0.36 * fade), 0.05)
			else:
				_draw_tile(c, i, j, Color(0.86, 0.13, 0.08, 0.44 * fade), 0.05)
				_tile_x(c, i, j, Color(1.0, 0.9, 0.86, 0.6 * fade), 1.6)
	for j in range(gy, gy + h):
		for i in range(gx, gx + w):
			var cell_ok := Game.is_unlocked(i, j) and Game.terrain_ok(i, j, 1, 1) and Game.is_free(i, j, 1, 1, ign)
			_draw_tile(c, i, j, Color(0.2, 0.86, 0.22, 0.85) if cell_ok else Color(0.92, 0.1, 0.06, 0.88), 0.03)
			if not cell_ok:
				_tile_x(c, i, j, Color.WHITE, 2.6)
	var pts := PackedVector2Array([Vector2(Data.bx(gx, gy), Data.by(gx, gy)), Vector2(Data.bx(gx + w, gy), Data.by(gx + w, gy)),
		Vector2(Data.bx(gx + w, gy + h), Data.by(gx + w, gy + h)), Vector2(Data.bx(gx, gy + h), Data.by(gx, gy + h))])
	pts.append(pts[0])
	c.draw_polyline(pts, Color8(30, 70, 20) if ok else Color8(90, 14, 8), 5.0)
	c.draw_polyline(pts, Color8(214, 255, 170) if ok else Color8(255, 196, 180), 2.4)
	var t: Texture2D = Spr.obstacle(str(ghost["id"]), _look_seed(Game.obstacles.get(moving_obs, {"x": 0, "y": 0}))) if ghost.get("obstacle", false) else Spr.building(ghost["id"], 1)
	if moving_uid >= 0:
		var mb := Game.building_by_uid(moving_uid)
		if not mb.is_empty():
			t = building_tex(mb)
	var top := pts[0]
	if t != null:
		var fw := _art_w(str(ghost["id"]), w, h)
		var fh := fw * t.get_height() / float(t.get_width())
		var at := Rect2(pts[2].x - fw / 2.0, pts[2].y - fh, fw, fh)
		c.draw_texture_rect(t, at, false, Color(1, 1, 1, 0.82) if ok else Color(1.0, 0.5, 0.45, 0.72))
		top = Vector2(pts[2].x, at.position.y)
	var mark := Spr.tex("ui/btn_ok" if ok else "ui/btn_no")
	_scl(c, top)
	if mark != null:
		c.draw_texture_rect(mark, Rect2(top.x - 17.0, top.y - 36.0, 34.0, 34.0), false)
	if not ok:
		var why := _ghost_why()
		var tw := UIK.face(why).get_string_size(why, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x + 24.0
		_plate(c, Rect2(top.x - tw / 2.0, top.y - 63.0, tw, 23))
		_plate_text(c, why, Vector2(top.x, top.y - 46.0), 15, Color8(255, 226, 206))
	_unscl(c)


func _tile_x(c: CanvasItem, i: int, j: int, col: Color, wd: float) -> void:
	var m := Vector2(Data.bx(i + 0.5, j + 0.5), Data.by(i + 0.5, j + 0.5))
	c.draw_line(m + Vector2(-8, -4), m + Vector2(8, 4), col, wd)
	c.draw_line(m + Vector2(-8, 4), m + Vector2(8, -4), col, wd)


## 왜 못 놓는지 한마디 (겹치는 것의 이름)
func _ghost_why() -> String:
	var ign := moving_uid if moving_uid >= 0 else moving_obs
	var land := true; var mine := true
	for j in range(ghost_pos.y, ghost_pos.y + int(ghost["h"])):
		for i in range(ghost_pos.x, ghost_pos.x + int(ghost["w"])):
			var b := Game.building_at(i, j)
			if not b.is_empty() and int(b["uid"]) != ign:
				return "%s 자리" % Game.bdef(b)["name"]
			var o := Game.obstacle_at(i, j)
			if not o.is_empty() and int(o["uid"]) != ign and Game.is_unlocked(i, j):
				return "%s 자리" % Game.odef(o)["name"]
			mine = mine and Game.is_unlocked(i, j)
			land = land and Game.terrain_ok(i, j, 1, 1)
			if Game.in_npc_zone(i, j):
				return "오로라 자리"
	if not mine: return "아직 안 연 땅"
	if not land: return "지을 수 없는 땅"
	return "놓을 수 없는 곳"


## 자리 고르는 동안 다른 건물은 비쳐 보이게 (칸 표시가 가려지지 않게). 건물 숨기기를 켜면 더 옅게
func _fade_others() -> void:
	if edit:
		_edit_tint()
		return
	var a := 1.0
	if hide_buildings: a = 0.16
	elif not ghost.is_empty(): a = 0.62
	for uid in b_sprites.keys():
		if uid != moving_uid and is_instance_valid(b_sprites[uid]):
			_tint(b_sprites[uid], Color(1, 1, 1, a))


# ================================================================ 건설 모드
func start_ghost(def: Dictionary) -> void:
	ghost = def
	var center := tile_at_screen(get_viewport().get_visible_rect().size / 2.0)
	ghost_pos = center
	for r in 17:
		var found := false
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if Game.can_place(def, center.x + dx, center.y + dy):
					ghost_pos = Vector2i(center.x + dx, center.y + dy)
					found = true
					break
			if found:
				break
		if found:
			break
	_fade_others()


var moving_obs := -1


func start_move_obstacle(o: Dictionary) -> void:
	cancel_ghost()
	var d := Game.odef(o)
	ghost = {"id": o["type"], "w": int(d["w"]), "h": int(d["h"]), "obstacle": true}
	ghost_pos = Vector2i(int(o["x"]), int(o["y"]))
	moving_obs = int(o["uid"])
	if o_sprites.has(moving_obs):
		_tint(o_sprites[moving_obs], Color(1, 1, 1, 0.25))
	_fade_others()
	Snd.play("pop")


func start_move(b: Dictionary) -> void:
	cancel_ghost()
	var d := Game.bdef(b)
	ghost = d.duplicate()
	ghost["id"] = b["type"]
	ghost["w"] = int(d["w"]); ghost["h"] = int(d["h"])
	ghost_pos = Vector2i(int(b["x"]), int(b["y"]))
	moving_uid = int(b["uid"])
	if b_sprites.has(moving_uid):
		_tint(b_sprites[moving_uid], Color(1, 1, 1, 0.25))
	_fade_others()
	Snd.play("pop")


func _ghost_ok() -> bool:
	if moving_obs >= 0:
		return Game.obstacles.has(moving_obs) and Game.can_move_obstacle(Game.obstacles[moving_obs], ghost_pos.x, ghost_pos.y)
	if moving_uid >= 0:
		var b := Game.building_by_uid(moving_uid)
		return not b.is_empty() and Game.can_move(b, ghost_pos.x, ghost_pos.y)
	return Game.can_place(ghost, ghost_pos.x, ghost_pos.y)


func confirm_ghost() -> bool:
	if ghost.is_empty():
		return false
	if moving_obs >= 0:
		if Game.obstacles.has(moving_obs) and Game.move_obstacle(Game.obstacles[moving_obs], ghost_pos.x, ghost_pos.y):
			cancel_ghost()
			return true
		return false
	if moving_uid >= 0:
		var b := Game.building_by_uid(moving_uid)
		if not b.is_empty() and Game.move_building(b, ghost_pos.x, ghost_pos.y):
			cancel_ghost()
			return true
		return false
	if Game.build(ghost, ghost_pos.x, ghost_pos.y):
		if ghost.get("category", "") == "decor" and Game.build_block(ghost) == "" and _next_ghost():
			_fade_others()          # 장식은 X 를 누를 때까지 이어서 지음
		else:
			cancel_ghost()
		return true
	return false


## 방금 지은 자리 다음 칸: 놓던 방향으로 이어지게, 막혔으면 가장 가까운 빈칸
var ghost_dir := Vector2i(1, 0)
var ghost_last := Vector2i(-999, -999)


func _next_ghost() -> bool:
	var at := ghost_pos
	var step := at - ghost_last
	if absi(step.x) + absi(step.y) == 1:
		ghost_dir = step
	ghost_last = at
	for d in [ghost_dir, Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1)]:
		if Game.can_place(ghost, at.x + d.x, at.y + d.y):
			ghost_pos = at + d
			return true
	for r in range(1, 9):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if maxi(absi(dx), absi(dy)) == r and Game.can_place(ghost, at.x + dx, at.y + dy):
					ghost_pos = at + Vector2i(dx, dy)
					return true
	return false


## 짓기·옮기기 때 다른 건물을 반투명하게 (원작 '건물 숨기기'처럼 땅을 보기 쉽게)
var hide_buildings := false


func _tint(s: Sprite2D, c: Color) -> void:
	s.modulate = c
	if s.has_meta("floor") and is_instance_valid(s.get_meta("floor")):
		s.get_meta("floor").modulate = c


func set_hide_buildings(on: bool) -> void:
	hide_buildings = on
	_fade_others()


func cancel_ghost() -> void:
	if moving_obs >= 0 and o_sprites.has(moving_obs):
		_tint(o_sprites[moving_obs], Color.WHITE)
	moving_obs = -1
	hide_buildings = false
	if moving_uid >= 0 and b_sprites.has(moving_uid):
		_tint(b_sprites[moving_uid], Color.WHITE)
	moving_uid = -1
	ghost = {}
	dragging_ghost = false
	_fade_others()


# ================================================================ 마을 편집: 골라서 옮기고 또 골라서 옮긴 뒤 한 번에 저장
var edit := false
var edit_multi := false
var edit_sel := {}            # 여러 개 고르기로 고른 것들 (uid → true)
var edit_from := {}           # 시작할 때의 자리
var edit_paint := false       # 장식·길 위를 쓸어 여러 개 고르는 중
var edit_paint_on := true


func start_edit() -> void:
	cancel_ghost()
	edit = true; edit_multi = false; edit_sel = {}
	edit_from = Game.layout_snapshot()
	Game.save_game()
	Game.editing = true
	Snd.play("open", -5.0)
	_edit_tint()
	hud.edit_changed()


func end_edit(keep: bool) -> void:
	_edit_drop()
	if keep:
		var n := 0
		for b in Game.buildings:
			if edit_from.has(int(b["uid"])) and edit_from[int(b["uid"])] != Vector2i(int(b["x"]), int(b["y"])): n += 1
		if n > 0: Game._stat("move", n)
	else:
		Game.layout_restore(edit_from)
	edit = false; edit_multi = false; edit_sel = {}
	Game.editing = false
	Game.save_game()
	Snd.play("confirm" if keep else "close")
	cancel_ghost()
	hud.edit_changed()


func set_edit_multi(on: bool) -> void:
	_edit_drop()
	edit_multi = on; edit_sel = {}
	_edit_tint()
	hud.edit_changed()


## 지금 고른 것들
func edit_list() -> Array:
	var out: Array = []
	if edit_multi:
		for u in edit_sel.keys():
			var b := Game.building_by_uid(u)
			if not b.is_empty(): out.append(b)
	elif moving_uid >= 0:
		var b := Game.building_by_uid(moving_uid)
		if not b.is_empty(): out.append(b)
	return out


## 들고 있던 건물을 내려놓음 (못 놓는 자리면 원래 자리 그대로)
func _edit_drop() -> void:
	moving_uid = -1; ghost = {}; dragging_ghost = false


func _edit_tint() -> void:
	for uid in b_sprites.keys():
		if not is_instance_valid(b_sprites[uid]): continue
		var c := Color(1, 1, 1, 0.55)
		if uid == moving_uid: c = Color(1, 1, 1, 0.0)      # 들고 있는 그림이 대신 보임
		elif edit_sel.has(uid): c = Color(1.0, 0.95, 0.6, 1.0)
		_tint(b_sprites[uid], c)


func _edit_pick(b: Dictionary) -> void:
	var d := Game.bdef(b)
	ghost = d.duplicate()
	ghost["id"] = b["type"]
	ghost_pos = Vector2i(int(b["x"]), int(b["y"]))
	moving_uid = int(b["uid"])
	Snd.play("pop", -4.0)
	_edit_tint()
	hud.edit_changed()


func _edit_put() -> void:
	var b := Game.building_by_uid(moving_uid)
	if b.is_empty() or (int(b["x"]) == ghost_pos.x and int(b["y"]) == ghost_pos.y): return
	if Game.shift_building(b, ghost_pos.x, ghost_pos.y):
		Snd.play("drop", -4.0)
	_edit_tint()


func _edit_at(p: Vector2) -> Dictionary:
	var t := tile_at_screen(p)
	var on := Game.building_at(t.x, t.y)
	if not on.is_empty() and Game.bdef(on)["category"] == "decor": return on
	return _building_under(p)


func _edit_toggle(b: Dictionary, on: bool) -> void:
	var u := int(b["uid"])
	if edit_sel.has(u) == on: return
	if on: edit_sel[u] = true
	else: edit_sel.erase(u)
	Snd.play("click", -8.0)
	_edit_tint()
	hud.edit_changed()


func _edit_tap(p: Vector2) -> void:
	var b := _edit_at(p)
	if edit_multi:
		if not b.is_empty() and b["type"] != "main": _edit_toggle(b, not edit_sel.has(int(b["uid"])))
		return
	if not b.is_empty() and int(b["uid"]) != moving_uid:
		_edit_pick(b)
	elif b.is_empty() and moving_uid >= 0:      # 빈 땅을 누르면 고른 건물이 그리로
		var t := tile_at_screen(p)
		ghost_pos = Vector2i(t.x - int(ghost["w"]) / 2, t.y - int(ghost["h"]) / 2)
		_edit_put()


func edit_store() -> void:
	var l := edit_list()
	if l.is_empty() or not Game.store_buildings(l): return
	_edit_drop(); edit_sel = {}
	_edit_tint(); hud.edit_changed()


func edit_demolish() -> void:
	var l := edit_list()
	if l.is_empty() or not Game.demolish(l): return
	_edit_drop(); edit_sel = {}
	_edit_tint(); hud.edit_changed()


## 보관함에서 꺼냄: 화면 가운데에서 가장 가까운 빈자리에 놓고 바로 고른 상태로
func edit_take(uid: int) -> bool:
	for s in Game.stored:
		if int(s["uid"]) != uid: continue
		var d: Dictionary = Data.building_defs[s["type"]]
		var c := tile_at_screen(get_viewport().get_visible_rect().size / 2.0)
		for r in 30:
			for dy in range(-r, r + 1):
				for dx in range(-r, r + 1):
					if maxi(absi(dx), absi(dy)) == r and Game.can_place(d, c.x + dx, c.y + dy) and Game.unstore(uid, c.x + dx, c.y + dy):
						edit_multi = false; edit_sel = {}
						_edit_pick(Game.building_by_uid(uid))
						return true
		Game.message.emit("둘 만한 빈자리가 없어요")
		return false
	return false


# ================================================================ 카메라
func _build_camera() -> void:
	cam = Camera2D.new()
	cam.zoom = Vector2(1, 1)
	add_child(cam)
	cam.make_current()
	center_on_main()


func center_on(tx: float, ty: float) -> void:
	cam.position = Vector2(Data.bx(tx, ty), Data.by(tx, ty))
	_clamp_camera()


func center_on_main() -> void:
	for b in Game.buildings:
		if b["type"] == "main":
			center_on(int(b["x"]) + 2.0, int(b["y"]) + 2.0)
			return
	var sa := Data.start_area
	center_on(sa.position.x + sa.size.x / 2.0, sa.position.y + sa.size.y / 2.0)


func _screen_factor() -> float:
	var vis := get_viewport().get_visible_rect().size
	var win := DisplayServer.window_get_size()
	if vis.y <= 0:
		return 1.0
	return float(win.y) / vis.y


func update_zoom_limits() -> void:
	_update_zoom_limits()


func _update_zoom_limits() -> void:
	if Game.allow_max_zoom:      # 고정 끔: 자유롭게
		zoom_min = 0.12
		zoom_max = min(3.2, SPRITE_RES / max(0.5, _screen_factor()))
	else:
		zoom_min = LOCK_MIN
		zoom_max = LOCK_MAX
	_set_zoom(cam.zoom.x)


func _set_zoom(z: float) -> void:
	cam.zoom = Vector2.ONE * clamp(z, zoom_min, zoom_max)


func zoom_at(z: float, screen_pt: Vector2) -> void:
	var before := screen_to_world(screen_pt)
	_set_zoom(z)
	var after := screen_to_world(screen_pt)
	cam.position += before - after
	_clamp_camera()


func cycle_zoom() -> int:
	var cur := -1
	var zs: Array = ZOOMS if Game.allow_max_zoom else ZOOMS_LOCKED
	for i in zs.size():
		if abs(zs[i] - cam.zoom.x) < 0.05:
			cur = i
	var nz: float = zs[(1 if cur < 0 else cur + 1) % zs.size()]
	zoom_at(nz, get_viewport().get_visible_rect().size / 2.0)
	return int(round(cam.zoom.x * 100))


func screen_to_world(p: Vector2) -> Vector2:
	var vs := get_viewport().get_visible_rect().size
	return cam.position + (p - vs / 2.0) / cam.zoom.x


func tile_at_screen(p: Vector2) -> Vector2i:
	var t := Data.to_tile(screen_to_world(p))
	return Vector2i(int(floor(t.x)), int(floor(t.y)))


func _view_rect() -> Rect2:
	var vs := get_viewport().get_visible_rect().size
	return Rect2(cam.position - vs / 2.0 / cam.zoom.x, vs / cam.zoom.x)


## 화면은 내 영토(+ 옆 영토 팻말이 보일 만큼) 밖으로 나가지 않게
## 화면이 움직일 수 있는 범위: 연 땅의 육지 + 옆 영토 팻말이 보일 만큼
var _cam_r := Rect2()
var _cam_sig := ""


func _cam_rect() -> Rect2:
	var sig := str(Game.areas)
	if sig == _cam_sig:
		return _cam_r
	_cam_sig = sig
	var first := true
	for a in Game.areas:
		for c in Data.area_tiles(a):
			if Data.tile(c.x, c.y) == "~":
				continue
			var p := Vector2(Data.bx(c.x + 0.5, c.y + 0.5), Data.by(c.x + 0.5, c.y + 0.5))
			if first:
				_cam_r = Rect2(p, Vector2.ZERO)
				first = false
			else:
				_cam_r = _cam_r.expand(p)
	_cam_r = _cam_r.grow(240.0)
	return _cam_r


func _clamp_camera() -> void:
	if shot_zoom == "far" or Game.areas.is_empty():
		return
	var r := _cam_rect()
	var x0 := r.position.x; var x1 := r.end.x
	var y0 := r.position.y; var y1 := r.end.y
	var half := get_viewport().get_visible_rect().size / (2.0 * cam.zoom.x)
	var cx: float = (x0 + x1) / 2.0 if x1 - x0 <= half.x * 2.0 else clamp(cam.position.x, x0 + half.x, x1 - half.x)
	var cy: float = (y0 + y1) / 2.0 if y1 - y0 <= half.y * 2.0 else clamp(cam.position.y, y0 + half.y, y1 - half.y)
	cam.position = Vector2(cx, cy)


# ================================================================ 입력
func _unhandled_input(e: InputEvent) -> void:
	# 한 손가락 탭·끌기는 (터치에서 흉내 낸) 마우스 이벤트로만 처리 — UI 가 먼저 받아 막으면 섬까지 안 옴
	# 두 손가락 확대·축소만 터치 이벤트로 처리
	if e is InputEventScreenTouch:
		if e.pressed:
			touches[e.index] = e.position
			if touches.size() >= 2:
				multi = true
				dragging_ghost = false
		else:
			touches.erase(e.index)
		pinch_dist = 0.0
	elif e is InputEventScreenDrag:
		touches[e.index] = e.position
		if touches.size() >= 2:
			var pts: Array = touches.values()
			var a: Vector2 = pts[0]
			var b: Vector2 = pts[1]
			var d := a.distance_to(b)
			if pinch_dist > 0.0:
				zoom_at(cam.zoom.x * d / pinch_dist, (a + b) / 2.0)
			pinch_dist = d
	elif e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed:
			zoom_at(cam.zoom.x * 1.12, e.position)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed:
			zoom_at(cam.zoom.x / 1.12, e.position)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				mouse_down = true
				_press(e.position)
			elif mouse_down:
				mouse_down = false
				_release(e.position)
	elif e is InputEventMouseMotion and mouse_down and touches.size() < 2:
		_drag(e.position, e.relative)


func _press(p: Vector2) -> void:
	press_pos = p
	press_moved = false
	multi = touches.size() >= 2
	press_ms = Time.get_ticks_msec()
	dragging_ghost = false
	hold_uid = -1
	hold_t = 0.0
	edit_paint = false
	if edit:
		hold_person = {}
		if edit_multi and not multi:
			var eb := _edit_at(p)
			if not eb.is_empty() and Game.bdef(eb)["category"] == "decor":      # 장식·길에서 시작해 쓸면 지나간 것들이 골라짐
				edit_paint = true; edit_paint_on = not edit_sel.has(int(eb["uid"]))
		elif not ghost.is_empty():
			var et := tile_at_screen(p)
			var tb := _edit_at(p)
			if (et.x >= ghost_pos.x and et.x < ghost_pos.x + int(ghost["w"]) and et.y >= ghost_pos.y and et.y < ghost_pos.y + int(ghost["h"])) or (not tb.is_empty() and int(tb["uid"]) == moving_uid):
				dragging_ghost = true
				grab = et - ghost_pos
		return
	hold_person = _person_under(p) if ghost.is_empty() and not hud.input_blocked() and not multi else {}
	if hold_person.is_empty() and ghost.is_empty() and not hud.input_blocked():
		var hb := _building_under(p)
		if not hb.is_empty():
			hold_uid = int(hb["uid"])
		else:
			var ho := Game.obstacle_at(tile_at_screen(p).x, tile_at_screen(p).y)
			if not ho.is_empty() and Game.movable_obstacle(ho):
				hold_uid = -2 - int(ho["uid"])
	if not ghost.is_empty():
		var t := tile_at_screen(p)
		if t.x >= ghost_pos.x - 1 and t.x <= ghost_pos.x + int(ghost["w"]) and t.y >= ghost_pos.y - 1 and t.y <= ghost_pos.y + int(ghost["h"]):
			dragging_ghost = true
			grab = t - ghost_pos


# ---------------------------------------------------------------- 주민·오로라 들어 옮기기 (꾹 누르면 들림, 놓으면 그 자리에)
const LIFT_SEC := 0.38
var hold_person: Dictionary = {}
var carry: Dictionary = {}
var carry_from := Vector2.ZERO
var carry_p := Vector2.ZERO


func _person_under(p: Vector2) -> Dictionary:
	if not objects_layer.visible or cam.zoom.x < 0.45:
		return {}
	var wp := screen_to_world(p)
	var best: Dictionary = {}
	var by := -1e9
	for w in walkers + ([npc] if not npc.is_empty() else []) + ([npc2] if not npc2.is_empty() else []):
		var s: Sprite2D = w["sprite"]
		if is_instance_valid(s) and Rect2(s.position.x - 14, s.position.y - 42, 28, 46).has_point(wp) and s.position.y > by:
			by = s.position.y; best = w
	return best


func _lift(who: Dictionary) -> void:
	carry = who
	carry_from = Vector2(who["x"], who["y"])
	who["carried"] = true
	pointers.clear()
	Snd.play("lift", -2.0, 0.08, "pop")


func _carry_to(p: Vector2) -> void:
	var t := Data.to_tile(screen_to_world(p) + Vector2(0, 22))      # 손가락이 몸통을 잡은 느낌으로 발은 조금 아래
	carry["x"] = t.x; carry["y"] = t.y


func _can_stand(x: int, y: int) -> bool:
	return Game.is_unlocked(x, y) and Data.walkable(Data.tile(x, y)) and not _blocked(x, y, -1)


func _put_down() -> void:
	var w := carry
	carry = {}
	w["carried"] = false
	var x := int(floor(w["x"])); var y := int(floor(w["y"]))
	if not _can_stand(x, y):           # 물·건물 위나 잠긴 땅이면 가까운 빈칸, 그것도 없으면 원래 자리
		var f := _free_near(x, y)
		if f.x < 0.0 or not Game.is_unlocked(int(f.x), int(f.y)):
			f = carry_from
		w["x"] = f.x; w["y"] = f.y
	Snd.play("drop")
	var now := Time.get_ticks_msec() / 1000.0
	if is_same(w, npc) or is_same(w, npc2):
		if is_same(w, npc): Game.npc_home = Vector2(w["x"], w["y"])
		else: Game.prof_home = Vector2(w["x"], w["y"])
		w["tx"] = -1.0; w["wait"] = 4.0; w["mode"] = "wave"
		return
	w["path"] = []
	w.erase("fgo")
	w["visit"] = ""
	if int(w["job"]) >= 0:
		for j in _active_jobs():
			if int(j["uid"]) == int(w["job"]):
				_go_job(w, j)
				return
	w["wait"] = 4.0
	w["emote"] = "smile"; w["emote_from"] = now; w["emote_until"] = now + 2.0


func _drag(p: Vector2, rel: Vector2) -> void:
	if not carry.is_empty():
		_carry_to(p)
		carry_p = p
		return
	# 가만히 꾹 누르는 중(손가락 떨림)엔 화면이 움직이지 않게: 일정 거리 이상 끌어야 화면 이동 시작
	var slop := TAP_SLOP * (2.0 if hold_uid >= 0 and hold_t >= HOLD_START else 1.0)
	if not press_moved and p.distance_to(press_pos) > slop:
		press_moved = true
		if not dragging_ghost:
			rel = p - press_pos          # 그동안 참았던 만큼 한 번에 따라감
	if edit_paint:
		if press_moved:
			var pb := _edit_at(p)
			if not pb.is_empty() and Game.bdef(pb)["category"] == "decor": _edit_toggle(pb, edit_paint_on)
		return
	if dragging_ghost:
		ghost_pos = tile_at_screen(p) - grab
		if moving_uid < 0 and moving_obs < 0 and ghost.get("road", false) and press_moved and _ghost_ok() and Game.build_block(ghost) == "":      # 길: 손가락으로 그은 대로 깔림
			Game.build(ghost, ghost_pos.x, ghost_pos.y)
			_fade_others()
	elif press_moved:
		cam.position -= rel / cam.zoom.x
		_clamp_camera()


func _building_under(p: Vector2) -> Dictionary:
	var wp := screen_to_world(p)
	var best_y := -1e9
	var best: Dictionary = {}
	for b in Game.buildings:
		var s: Sprite2D = b_sprites.get(int(b["uid"]))
		if s != null and _sprite_rect(s).has_point(wp) and s.position.y > best_y:
			best_y = s.position.y; best = b
	if best.is_empty():
		var t := tile_at_screen(p)
		best = Game.building_at(t.x, t.y) if edit else Game.solid_at(t.x, t.y)
	return best


## 꾹 누르기 게이지 (원작처럼 동그라미가 차면 옮기기 시작)
func _update_hold(delta: float) -> void:
	if not carry.is_empty():
		if not mouse_down or multi:
			_put_down()
			return
		# 화면 가장자리로 끌면 그쪽으로 화면이 따라감
		var vs := get_viewport().get_visible_rect().size
		var mv := Vector2(float(carry_p.x > vs.x - 90.0) - float(carry_p.x < 90.0), float(carry_p.y > vs.y - 70.0) - float(carry_p.y < 70.0))
		if mv != Vector2.ZERO:
			cam.position += mv * delta * 420.0 / cam.zoom.x
			_clamp_camera()
			_carry_to(carry_p)
		return
	if not hold_person.is_empty():
		if not mouse_down or press_moved or multi:
			hold_person = {}
			return
		hold_t += delta
		if hold_t >= LIFT_SEC:
			_lift(hold_person)
			hold_person = {}
			press_moved = true          # 손을 떼도 탭으로 치지 않게
			carry_p = press_pos
			_carry_to(press_pos)
		return
	if hold_uid == -1:
		return
	if not mouse_down or press_moved or multi or not ghost.is_empty():
		hold_uid = -1; hold_t = 0.0; return
	hold_t += delta
	if hold_t >= HOLD_START + HOLD_FULL:
		var hu := hold_uid
		hold_uid = -1; hold_t = 0.0
		press_moved = true          # 손을 떼도 탭으로 치지 않게
		if hu <= -2:
			var o: Dictionary = Game.obstacles.get(-2 - hu, {})
			if not o.is_empty():
				start_move_obstacle(o)
				dragging_ghost = true
				grab = tile_at_screen(press_pos) - ghost_pos
			return
		var b := Game.building_by_uid(hu)
		if not b.is_empty():
			start_move(b)
			dragging_ghost = true
			grab = tile_at_screen(press_pos) - ghost_pos


func _draw_hold(c: CanvasItem) -> void:
	if hold_uid < 0 or hold_t < HOLD_START:
		return
	var k: float = clamp((hold_t - HOLD_START) / HOLD_FULL, 0.0, 1.0)
	var at := screen_to_world(press_pos) + Vector2(0, -40.0 / cam.zoom.x)
	var r := 26.0 / cam.zoom.x
	var wd := 7.0 / cam.zoom.x
	c.draw_circle(at, r + wd, Color(0, 0, 0, 0.45))
	c.draw_arc(at, r, 0, TAU, 40, Color(1, 1, 1, 0.35), wd)
	c.draw_arc(at, r, -PI / 2, -PI / 2 + TAU * k, 40, Color8(120, 220, 90), wd)


func _release(p: Vector2) -> void:
	hold_person = {}
	if not carry.is_empty():
		_put_down()
		return
	# 너무 오래 누른 건 탭이 아님, 창을 막 닫은 직후의 손가락은 무시 (다른 창이 바로 열리는 것 방지)
	if edit:
		if hud.input_blocked(): pass
		elif dragging_ghost and press_moved: _edit_put()
		elif not press_moved and not multi: _edit_tap(p)
		dragging_ghost = false; edit_paint = false
		return
	if not press_moved and not multi and Time.get_ticks_msec() - press_ms < 600 and not hud.input_blocked():
		_tap(p)
	dragging_ghost = false


func _tap(p: Vector2) -> void:
	if hud.input_blocked():
		return
	if hud.advisor_open():
		hud.next_advisor()
		return
	var t := tile_at_screen(p)
	if not ghost.is_empty():
		ghost_pos = Vector2i(t.x - int(ghost["w"]) / 2, t.y - int(ghost["h"]) / 2)
		return
	# 그려진 모양 기준으로 먼저 (나무 윗부분을 눌러도 나무가 선택되게)
	var wp := screen_to_world(p)
	# 말풍선이 보이면 뒤에 무엇이 있든 말풍선이 먼저 (앞쪽 = 나중 것부터가 아니라 먼저 자리 잡은 것부터)
	for mt in mark_taps:
		if (mt[0] as Rect2).has_point(wp):
			var mb := Game.building_by_uid(int(mt[1]))
			if not mb.is_empty() and mt[2]:
				var wg := _wisher(mb)
				Game.grant_wish(mb)
				if not Game.wish_ready(mb):
					wishers.erase(int(mb["uid"]))
					var tn := Time.get_ticks_msec() / 1000.0
					wg["emote"] = "smile"; wg["emote_from"] = tn; wg["emote_until"] = tn + 2.0
					wg["treat"] = int(mb["uid"])
					if int(wg["job"]) < 0: wg["path"] = []
				return
			if not mb.is_empty():
				hud.on_building_tap(mb)
				return
	# 오로라·교수를 누르면 퀘스트 목록
	for nn in [npc, npc2]:
		if nn.is_empty(): continue
		var np_: Vector2 = nn["sprite"].position
		if Rect2(np_.x - 16, np_.y - 42, 32, 44).has_point(wp):
			Snd.play("click", -6.0)
			hud.quest_book()
			return
	var best_y := -1e9
	var best_b: Dictionary = {}
	var best_o: Dictionary = {}
	for b in Game.buildings:
		var s: Sprite2D = b_sprites.get(int(b["uid"]))
		if s != null and _sprite_rect(s).has_point(wp) and s.position.y > best_y:
			best_y = s.position.y; best_b = b; best_o = {}
	var seen := {}
	for dy in range(-1, 6):
		for dx in range(-1, 6):
			var o := Game.obstacle_at(t.x + dx, t.y + dy)
			if o.is_empty() or seen.has(o["uid"]):
				continue
			seen[o["uid"]] = true
			if not Game.is_unlocked(int(o["x"]), int(o["y"])):
				continue
			var s: Sprite2D = o_sprites.get(int(o["uid"]))
			if s != null and _sprite_rect(s).has_point(wp) and s.position.y > best_y:
				best_y = s.position.y; best_o = o; best_b = {}
	if not best_b.is_empty():
		hud.on_building_tap(best_b); return
	if not best_o.is_empty():
		hud.on_obstacle_tap(best_o); return
	var b2 := Game.solid_at(t.x, t.y)
	if not b2.is_empty():
		hud.on_building_tap(b2); return
	var o2 := Game.obstacle_at(t.x, t.y)
	if not o2.is_empty():
		hud.on_obstacle_tap(o2); return
	if t.x >= 0 and t.y >= 0 and t.x < Data.n and t.y < Data.n and not Game.is_unlocked(t.x, t.y) and Data.tile(t.x, t.y) != "~":
		hud.expansion_dialog(Game.territory_at(t.x, t.y))


func _sprite_rect(s: Sprite2D) -> Rect2:
	var sz := s.texture.get_size() * s.scale
	var r := Rect2(s.position + s.offset * s.scale, sz)
	# 투명한 가장자리는 조금 덜어냄
	return r.grow_individual(-sz.x * 0.12, -sz.y * 0.05, -sz.x * 0.12, 0)


# ================================================================ 매 프레임
func _process(delta: float) -> void:
	_step_light()
	_step_shade(delta)
	_update_hold(delta)
	frame += 1
	Game.advance(delta)
	save_timer += delta
	if save_timer > 10.0:
		save_timer = 0.0
		Game.save_game()
	_refresh_unlocked()
	_sync_buildings()
	if frame % 15 == 0:
		_sync_signs()
		_hide_plants_behind()
	var z := cam.zoom.x
	var far := z < OVERVIEW_ZOOM
	overview.visible = false   # 멀리 보기 그림은 옛 비스듬한 판 기준이라 2D 개편 동안 끔
	objects_layer.visible = not far
	if shade_layer != null: shade_layer.visible = not far and light_on
	if floor_layer != null and is_instance_valid(floor_layer): floor_layer.visible = not far
	decal_layer.visible = not far
	if not far:
		_update_walkers(min(delta, 0.2))
		_update_pet(min(delta, 0.2))
		_update_murlods(min(delta, 0.2))
		_update_npc(min(delta, 0.2))
		_update_anim()
	else:
		_auto_arrive()
	# 화면에 보이는 묶음만 켬 (그림은 위로 솟으니 아래쪽 여유를 더 둠)
	var view := _view_rect().grow_individual(200, 120, 200, 420)
	if not far and view != last_view:
		last_view = view
		var t0 := Data.to_tile(view.position)
		var t1 := Data.to_tile(view.position + Vector2(view.size.x, 0))
		var t2 := Data.to_tile(view.position + Vector2(0, view.size.y))
		var t3 := Data.to_tile(view.end)
		var mnx: float = min(min(t0.x, t1.x), min(t2.x, t3.x))
		var mxx: float = max(max(t0.x, t1.x), max(t2.x, t3.x))
		var mny: float = min(min(t0.y, t1.y), min(t2.y, t3.y))
		var mxy: float = max(max(t0.y, t1.y), max(t2.y, t3.y))
		for k in chunks.keys():
			var c: Node2D = chunks[k]
			var x0 := float(k.x * CHUNK)
			var y0 := float(k.y * CHUNK)
			var vis := x0 + CHUNK >= mnx and x0 <= mxx and y0 + CHUNK >= mny and y0 <= mxy
			c.visible = vis
	var tm := Time.get_ticks_msec() / 1000.0
	overlay.visible = not far
	overlay.queue_redraw()
	if shot_ui != "" and frame == 20:
		_ui_at = Time.get_ticks_msec()
		if shot_uiscale > 0.0:
			hud._set_ui_scale(shot_uiscale)
		_shot_ui()
	if shot_path != "" and ((shot_ms == 0 and frame == 60) or (shot_ms > 0 and _ui_at > 0 and Time.get_ticks_msec() - _ui_at >= shot_ms)):
		shot_ms = -1
		var img := get_viewport().get_texture().get_image()
		img.save_png(shot_path)
		print("SHOT_SAVED ", shot_path)
		get_tree().quit()
	if autoquit > 0 and frame >= autoquit:
		print("AUTOQUIT_OK")
		get_tree().quit()


## 빌드 서버 화면 확인용: 창을 미리 열어 둠
func _shot_ui() -> void:
	hud.advisor.visible = false
	match shot_ui:
		"grid":   # 화면 확인용: 격자 + 자리 테두리 (건물은 그대로 보임)
			hud.close_dialog()
			hud.visible = false
			debug_grid = true
		"clean":   # 화면 확인용: 말풍선·창 없이 맵만
			hud.close_dialog()
			hud.visible = false
		"store":
			hud.open_store("house")
		"building":
			for b in Game.buildings:
				if b["type"] == "main":
					hud.building_dialog(b)
		"deal":   # 거래 건물 창 확인용: 거래가 있는 건물 하나를 1레벨로 세워 창을 띄움
			for d in Data.buildings:
				if d["deals"].size() >= 4:
					var nb := {"uid": 99999, "type": d["id"], "x": 0, "y": 0, "level": 1, "state": "idle", "jobEnd": 0.0, "taxAt": 0.0}
					hud.building_dialog(nb)
					break
		"explore":
			if not sign_territories.is_empty():
				var t: Dictionary = sign_territories[0]
				var a := _sign_tile(t)
				center_on(a.x, a.y)
				hud.expansion_dialog(t)
		"quest":
			if not Game.quest_order.is_empty():
				hud.quest_dialog(Data.quest_by_id[Game.quest_order[0]])
		"book":
			hud.quest_book()
		"island":
			hud.island_dialog()
		"fx":   # 보상 연출 확인용: 본채에서 자원이 날아감
			for b in Game.buildings:
				if b["type"] == "main":
					var d := Game.bdef(b)
					Game.reward_fx.emit(float(b["x"]) + int(d["w"]) / 2.0, float(b["y"]) + int(d["h"]) / 2.0, {"gold": 40, "wood": 10, "xp": 15})
		"hide":   # 건물 숨기기 모드 확인용
			set_hide_buildings(true)
		"levelup":
			hud.level_up_dialog(2)
		"settings":
			hud.settings_dialog()
		"work":
			Game.give({"gold": 2000, "food": 300, "wood": 300})
			var n := 0
			for o in Game.obstacles.values():
				if Game.is_unlocked(int(o["x"]), int(o["y"])) and n < 3:
					if Game.work_obstacle(o):
						n += 1
			var hut: Dictionary = Data.building_defs["hut"]
			start_ghost(hut)
		"village":   # 화면 확인용: 시작 땅에 건물을 여러 채 세우고 주민들이 일하게 함
			Game.give({"gold": 50000, "food": 5000, "wood": 5000, "stone": 5000})
			var want := [["hut", 4], ["nice_hut", 2], ["hut", 1], ["house", 3], ["forester", 2], ["patch", 1], ["patch", 1],
				["chicken_lair", 1], ["quarry", 1], ["cafeteria", 1], ["trading_post", 1], ["lumber_mill", 1],
				["shaman_shop", 1], ["cauldron", 1], ["flowerbed", 1], ["bonfire", 1], ["pretty_bush", 1], ["bench", 1], ["hut", 2], ["nice_hut", 4]]
			var mb: Dictionary = {}
			for b in Game.buildings:
				if b["type"] == "main":
					mb = b
			for wv in want:
				if not Data.building_defs.has(wv[0]):
					continue
				var def: Dictionary = Data.building_defs[wv[0]]
				var w := int(def["w"]); var h := int(def["h"])
				var placed := false
				for r in 20:
					for dy in range(-r, r + 1):
						for dx in range(-r, r + 1):
							if placed or (abs(dx) != r and abs(dy) != r):
								continue
							var px := int(mb["x"]) + 2 + dx * 1; var py := int(mb["y"]) + 2 + dy * 1
							if Game.is_unlocked_rect(px - 1, py - 1, w + 2, h + 2) and Game.terrain_ok(px, py, w, h) and Game.is_free(px - 1, py - 1, w + 2, h + 2) \
									and not Game.in_npc_zone(px, py, w, h):
								var nb := Game._new_building(wv[0], px, py)
								nb["level"] = int(wv[1])
								Game.buildings.append(nb)
								Game._b_by_uid[int(nb["uid"])] = nb
								Game._grid_b(nb, int(nb["uid"]))
								Game.building_added.emit(int(nb["uid"]))
								placed = true
			# 일: 밭 하나는 농사, 하나는 공사 중, 나무·돌 몇 개
			var did_patch := false
			for b in Game.buildings:
				if b["type"] == "patch" and not did_patch:
					var d: Dictionary = Game.bdef(b)["deals"][0]
					Game.start_deal(b, d); did_patch = true
				elif b["type"] == "forester" or b["type"] == "chicken_lair" or b["type"] == "quarry":
					var ds: Array = Game.bdef(b)["deals"]
					if not ds.is_empty():
						Game.start_deal(b, ds[0])
			var n := 0
			for o in Game.obstacles.values():
				if Game.is_unlocked(int(o["x"]), int(o["y"])) and n < 4 and o["type"] in ["tree", "stone", "bush", "big_tree", "apple_tree"]:
					if Game.work_obstacle(o):
						n += 1
			center_on(int(mb["x"]) + 2.0, int(mb["y"]) + 4.0)
			if debug_grid:
				hud.visible = false
