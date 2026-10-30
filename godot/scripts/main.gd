extends Node2D
## 1단계: 섬 화면 (바닥·바닥장식·나무와 건물·구름·멀리보기) + 카메라(끌기·두 손가락 확대·휠)

const CHUNK := 24                 # 물체를 묶는 칸 단위 (화면 밖 묶음은 숨김)
const OVERVIEW_ZOOM := 0.42       # 이보다 멀리 보면 숲 미니 그림으로 바꿈
const SPRITE_RES := 4.25          # 그림이 기본 크기의 4배 해상도 → 실제 화면 배율이 이보다 크면 흐려지니 확대 제한

var cam: Camera2D
var terrain: Polygon2D
var decal_layer: Node2D
var objects_layer: Node2D
var overview: Sprite2D
var clouds_layer: Node2D
var clouds: Array = []
var chunks: Dictionary = {}       # Vector2i → Node2D
var info: Label
var touches: Dictionary = {}
var pinch_dist := 0.0
var zoom_min := 0.12
var zoom_max := 2.4
var shot_path := ""
var shot_zoom := ""
var autoquit := -1
var frame := 0
var last_view := Rect2()


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			shot_path = a.substr(7)
		elif a.begins_with("--autoquit="):
			autoquit = int(a.substr(11))
		elif a.begins_with("--zoom="):
			shot_zoom = a.substr(7)
	_build_terrain()
	_build_decals()
	_build_objects()
	_build_overview()
	_build_clouds()
	_build_camera()
	_build_hud()
	_update_zoom_limits()
	get_viewport().size_changed.connect(_update_zoom_limits)
	if shot_zoom == "far":
		_set_zoom(0.2)
	elif shot_zoom == "near":
		_set_zoom(2.0)


# ---------------------------------------------------------------- 바닥
func _build_terrain() -> void:
	terrain = Polygon2D.new()
	var w := Data.n * Data.TW
	var h := Data.n * Data.TH + Data.oy + 30.0
	var m := 8000.0
	terrain.polygon = PackedVector2Array([Vector2(-m, -m), Vector2(w + m, -m), Vector2(w + m, h + m), Vector2(-m, h + m)])
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/terrain.gdshader")
	for k in ["splat_a", "splat_b", "splat_c", "noise"]:
		var pname: String = "tex_noise" if k == "noise" else k
		mat.set_shader_parameter(pname, load("res://assets/bake/%s.png" % k))
	for k in ["grass", "flower", "forest", "sand", "water", "sea", "path"]:
		mat.set_shader_parameter("tex_" + k, Spr.tex("terrain/" + k))
	mat.set_shader_parameter("tex_macro", Spr.tex("terrain/grass_macro"))
	mat.set_shader_parameter("map_n", float(Data.n))
	mat.set_shader_parameter("ox", Data.ox)
	mat.set_shader_parameter("oy", Data.oy)
	# 열린 땅 표시 (지금은 시작 영토만)
	var img := Image.create(Data.n, Data.n, false, Image.FORMAT_L8)
	img.fill(Color(0, 0, 0))
	img.fill_rect(Data.start_area, Color(1, 1, 1))
	mat.set_shader_parameter("unlocked", ImageTexture.create_from_image(img))
	terrain.material = mat
	add_child(terrain)


# ---------------------------------------------------------------- 바닥 장식 (그림마다 한 번에 그리기)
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


# ---------------------------------------------------------------- 나무·돌·건물 (앞뒤 순서는 y 정렬)
func _chunk_for(x: int, y: int) -> Node2D:
	var k := Vector2i(x / CHUNK, y / CHUNK)
	if not chunks.has(k):
		var c := Node2D.new()
		c.y_sort_enabled = true
		objects_layer.add_child(c)
		chunks[k] = c
	return chunks[k]


func _add_sprite(parent: Node2D, t: Texture2D, anchor: Vector2, width: float) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = t
	s.centered = false
	s.offset = Vector2(-t.get_width() / 2.0, -t.get_height())
	var k := width / float(t.get_width())
	s.scale = Vector2(k, k)
	s.position = anchor
	parent.add_child(s)
	return s


func _build_objects() -> void:
	objects_layer = Node2D.new()
	objects_layer.y_sort_enabled = true
	add_child(objects_layer)
	for b in Data.objects.get("buildings", []):
		var id: String = b[0]
		var x := int(b[1])
		var y := int(b[2])
		var sz := Data.size_of(Data.building_defs, id)
		var t := Spr.building(id, int(b[3]))
		if t == null:
			continue
		_add_sprite(_chunk_for(x, y), t, Vector2(Data.bx(x + sz.x, y + sz.y), Data.by(x + sz.x, y + sz.y)), (sz.x + sz.y) * 32.0)
	for o in Data.objects.get("obstacles", []):
		var id: String = o[0]
		var x := int(o[1])
		var y := int(o[2])
		var sz := Data.size_of(Data.obstacle_defs, id)
		var t := Spr.obstacle(id, int(o[3]))
		if t == null:
			continue
		var cx := x + sz.x / 2.0
		var cy := y + sz.y / 2.0
		_add_sprite(_chunk_for(x, y), t, Vector2(Data.bx(cx, cy), Data.by(cx, cy) + 4.0), (sz.x + sz.y) * 32.0 * 1.1)


func _build_overview() -> void:
	overview = Sprite2D.new()
	overview.texture = load("res://assets/bake/overview_trees.png")
	overview.centered = false
	overview.scale = Vector2(8, 8)
	overview.visible = false
	add_child(overview)


# ---------------------------------------------------------------- 구름 (섬 바깥 바다 위, 흐릿하게)
func _build_clouds() -> void:
	clouds_layer = Node2D.new()
	clouds_layer.z_index = 20
	add_child(clouds_layer)
	for c in Data.clouds:
		var t := Spr.tex("cloud_%d" % (1 + (int(c[0]) + int(c[1])) % 3))
		if t == null:
			continue
		var s := Sprite2D.new()
		s.texture = t
		var w := 60.0 * float(c[2]) * 3.6
		var k := w / float(t.get_width())
		s.scale = Vector2(k, k)
		s.modulate = Color(1, 1, 1, 0.6)
		clouds_layer.add_child(s)
		clouds.append([s, float(c[0]), float(c[1])])


# ---------------------------------------------------------------- 카메라·입력
func _build_camera() -> void:
	cam = Camera2D.new()
	var sa := Data.start_area
	var cx := sa.position.x + sa.size.x / 2.0
	var cy := sa.position.y + sa.size.y / 2.0
	cam.position = Vector2(Data.bx(cx, cy), Data.by(cx, cy))
	cam.zoom = Vector2(1, 1)
	add_child(cam)
	cam.make_current()


func _screen_factor() -> float:
	var vis := get_viewport().get_visible_rect().size
	var win := DisplayServer.window_get_size()
	if vis.y <= 0:
		return 1.0
	return float(win.y) / vis.y


func _update_zoom_limits() -> void:
	# 실제 화면 픽셀 기준 배율이 그림 해상도(4.25배)를 넘지 않게
	zoom_max = min(2.4, SPRITE_RES / max(0.5, _screen_factor()))
	_set_zoom(cam.zoom.x)


func _set_zoom(z: float) -> void:
	cam.zoom = Vector2.ONE * clamp(z, zoom_min, zoom_max)


func _zoom_at(z: float, screen_pt: Vector2) -> void:
	var vs := get_viewport().get_visible_rect().size
	var before := cam.position + (screen_pt - vs / 2.0) / cam.zoom.x
	_set_zoom(z)
	var after := cam.position + (screen_pt - vs / 2.0) / cam.zoom.x
	cam.position += before - after
	_clamp_camera()


func _clamp_camera() -> void:
	var w := Data.n * Data.TW
	var h := Data.n * Data.TH + Data.oy
	cam.position = Vector2(clamp(cam.position.x, 0.0, w), clamp(cam.position.y, 0.0, h))


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			touches[e.index] = e.position
		else:
			touches.erase(e.index)
		pinch_dist = 0.0
	elif e is InputEventScreenDrag:
		touches[e.index] = e.position
		if touches.size() == 1:
			cam.position -= e.relative / cam.zoom.x
			_clamp_camera()
		elif touches.size() >= 2:
			var pts: Array = touches.values()
			var a: Vector2 = pts[0]
			var b: Vector2 = pts[1]
			var d := a.distance_to(b)
			if pinch_dist > 0.0:
				_zoom_at(cam.zoom.x * d / pinch_dist, (a + b) / 2.0)
			pinch_dist = d
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom_at(cam.zoom.x * 1.12, e.position)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom_at(cam.zoom.x / 1.12, e.position)
	elif e is InputEventMouseMotion and (e.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
		cam.position -= e.relative / cam.zoom.x
		_clamp_camera()


# ---------------------------------------------------------------- 화면 위 글자·버튼 (1단계는 최소한만)
func _pill() -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.31, 0.19, 0.1, 0.88)
	sb.border_color = Color(0.94, 0.78, 0.38)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(18)
	sb.content_margin_left = 16
	sb.content_margin_right = 16
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	return sb


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var root := Control.new()
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_apply_safe_area(root)
	var title := PanelContainer.new()
	title.add_theme_stylebox_override("panel", _pill())
	title.position = Vector2(14, 14)
	var tl := Label.new()
	tl.text = "트라이브 빌리지 · 고도 1단계 (섬 화면)"
	tl.add_theme_font_size_override("font_size", 22)
	tl.add_theme_color_override("font_color", Color(1, 0.96, 0.85))
	title.add_child(tl)
	root.add_child(title)
	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", _pill())
	info = Label.new()
	info.text = "확대 100%  ·  60 fps"
	info.add_theme_font_size_override("font_size", 20)
	info.add_theme_color_override("font_color", Color(1, 0.96, 0.85))
	box.add_child(info)
	root.add_child(box)
	box.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	box.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 14)
	var btns := VBoxContainer.new()
	btns.add_theme_constant_override("separation", 12)
	for spec in [["+", 1.25], ["−", 0.8]]:
		var b := Button.new()
		b.text = spec[0]
		b.custom_minimum_size = Vector2(76, 76)
		b.add_theme_font_size_override("font_size", 40)
		var st := _pill()
		st.bg_color = Color(0.2, 0.5, 0.52, 0.92)
		st.set_corner_radius_all(16)
		b.add_theme_stylebox_override("normal", st)
		b.add_theme_stylebox_override("hover", st)
		b.add_theme_stylebox_override("pressed", st)
		var f: float = spec[1]
		b.pressed.connect(func(): _zoom_at(cam.zoom.x * f, get_viewport().get_visible_rect().size / 2.0))
		btns.add_child(b)
	root.add_child(btns)
	btns.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	btns.grow_vertical = Control.GROW_DIRECTION_BEGIN
	btns.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 22)


## 카메라 구멍·둥근 모서리를 피해 글자·버튼을 안쪽으로
func _apply_safe_area(root: Control) -> void:
	var safe := DisplayServer.get_display_safe_area()
	var win := DisplayServer.window_get_size()
	if safe.size.x <= 0 or win.x <= 0:
		return
	var f := _screen_factor()
	root.offset_left = safe.position.x / f
	root.offset_top = safe.position.y / f
	root.offset_right = -(win.x - safe.end.x) / f
	root.offset_bottom = -(win.y - safe.end.y) / f


# ---------------------------------------------------------------- 매 프레임
func _process(delta: float) -> void:
	frame += 1
	var vs := get_viewport().get_visible_rect().size
	var z := cam.zoom.x
	var far := z < OVERVIEW_ZOOM
	overview.visible = far
	objects_layer.visible = not far
	decal_layer.visible = not far
	# 화면에 보이는 묶음만 켬 (그림은 위로 솟으니 아래쪽 여유를 더 둠)
	var view := Rect2(cam.position - vs / 2.0 / z, vs / z).grow_individual(200, 120, 200, 420)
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
			c.visible = x0 + CHUNK >= mnx and x0 <= mxx and y0 + CHUNK >= mny and y0 <= mxy
	# 구름은 천천히 흔들리며 떠다님
	var tm := Time.get_ticks_msec() / 1000.0
	for c in clouds:
		var s: Sprite2D = c[0]
		var drift := sin(tm * 0.12 + float(c[1]) * 0.3) * 0.6
		s.position = Vector2(Data.bx(c[1] + drift, c[2]), Data.by(c[1] + drift, c[2]) - 20.0)
	if info != null and frame % 10 == 0:
		info.text = "확대 %d%%  ·  %d fps" % [int(round(z * 100)), Engine.get_frames_per_second()]
	if shot_path != "" and frame == 150:
		var img := get_viewport().get_texture().get_image()
		img.save_png(shot_path)
		print("SHOT_SAVED ", shot_path)
		get_tree().quit()
	if autoquit > 0 and frame >= autoquit:
		print("AUTOQUIT_OK")
		get_tree().quit()
