extends CanvasLayer
## 화면 위 UI (원작 배치): 레벨 별·경험치·행복도·일꾼, 자원 알약, 퀘스트 줄, 하단 메뉴, 망치(상점),
## 건물·딜·상점·퀘스트·레벨업·설정 창, 안내 말풍선, 알림
## 예전 안드로이드판 MainActivity.kt 를 옮김

const K = preload("res://scripts/ui_kit.gd")

var island                        # main.gd (섬 화면)
var root: Control
var theme_: Theme
var star: StarBadge
var xp_bar: Bar
var happy_bar: Bar
var workers_lbl: Bar
var pills: Dictionary = {}
var pill_row: HBoxContainer
var pill_col: VBoxContainer
var trophy_badge: Control
var daily_badge: Control
var map_badge: Control      # 다른 섬에 할 일이 있을 때
var pill_icons: Dictionary = {}     # 자원 → 위쪽 칸 아이콘 (날아가는 아이콘의 도착점)
var shown: Dictionary = {}          # 화면에 보이는 숫자 (실제 값으로 차르르 올라감)
var hold_until: Dictionary = {}     # 아이콘이 도착할 때까지 숫자를 붙잡아 둠
var fx_layer: Control
var quest_col: VBoxContainer
var zoom_btn: Button
var speed_btn: Button
var build_bar: PanelContainer
var advisor: Control
var adv_face: Label
var adv_name: Label
var adv_text: Label
var adv_title: Label
var toast: PanelContainer
var toast_lbl: Label
var toast_until := 0.0
var dialog_layer: Control
var quest_sig := "-"
var advisor_queue: Array = []
var hud_timer := 0.0


# ---------------------------------------------------------------- 그림 조각
class StarBadge extends Control:
	var level := 1
	var _lbl: Label
	func _ready() -> void:
		var r := TextureRect.new()
		r.texture = load("res://assets/sprites/ui/star_blue.png")
		r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(r)
		r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_lbl = Label.new()
		_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_lbl.add_theme_font_override("font", K.bold_raw())
		_lbl.add_theme_color_override("font_color", Color.WHITE)
		_lbl.add_theme_color_override("font_outline_color", Color8(14, 48, 104))
		_lbl.add_theme_constant_override("outline_size", 8)
		_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_lbl)
		_lbl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		# 별 몸통 한가운데 (아래쪽 꽃 장식 때문에 그림 중심보다 위)
		_lbl.offset_top = -custom_minimum_size.y * 0.07
		_lbl.offset_bottom = -custom_minimum_size.y * 0.07
		_lbl.add_theme_font_size_override("font_size", int(custom_minimum_size.y * 0.36))
		_lbl.text = str(level)
	func _draw() -> void:
		if _lbl != null:
			_lbl.text = str(level)
			_lbl.add_theme_font_size_override("font_size", int(custom_minimum_size.y * (0.36 if level < 100 else 0.28 if level < 1000 else 0.22)))      # 세 자리부터는 별 안에 들어가게


class Petals extends Control:
	var ps: Array = []
	var age := 0.0
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		for i in 70:
			ps.append({"x": randf(), "y": randf_range(-0.9, -0.05), "v": randf_range(0.16, 0.34), "s": randf_range(18, 38), "r": randf() * TAU, "w": randf_range(-2.5, 2.5),
				"t": ["deco/flowers_1", "deco/flowers_2", "deco/flowers_3", "ui/icon_star"][i % 4]})
	func _process(d: float) -> void:
		age += d
		if age > 6.0:
			queue_free()
			return
		queue_redraw()
	func _draw() -> void:
		for p in ps:
			var t := Spr.tex(p["t"])
			if t == null:
				continue
			var y: float = (p["y"] + p["v"] * age) * size.y
			var x: float = p["x"] * size.x + sin(age * 2.0 + p["r"]) * 26.0
			var h: float = p["s"] * t.get_height() / t.get_width()
			draw_set_transform(Vector2(x, y), p["r"] + p["w"] * age, Vector2.ONE)
			draw_texture_rect(t, Rect2(-p["s"] / 2.0, -h / 2.0, p["s"], h), false, Color(1, 1, 1, clampf(6.0 - age, 0.0, 1.0)))


class Bar extends Control:
	var fraction := 0.0
	var text := ""
	var icon := ""
	var icon_tex: Texture2D = null
	var col := Color8(150, 226, 70)
	var col2 := Color8(60, 150, 30)
	var groove := false      # 상태판 안의 홈 (테두리 없이 파인 자리)
	var cap := ""            # 왼쪽에 작게 붙는 이름
	func _draw() -> void:
		if groove:
			_draw_groove()
			return
		K.draw_wood(self, Rect2(Vector2.ZERO, size), int(size.y * 0.42))
		var f := clampf(fraction, 0.0, 1.0)
		var inr := Rect2(Vector2(5, 5), size - Vector2(10, 10))
		if f > 0.03: K.draw_fill(self, Rect2(inr.position, Vector2(maxf(inr.size.y, inr.size.x * f), inr.size.y)), col)
		var fs := int(size.y * 0.56)
		if icon_tex != null:
			var isz := size.y * 0.86
			var tw := K.bold_raw().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			var x0 := (size.x - tw - isz - 4) / 2.0
			draw_texture_rect(icon_tex, Rect2(x0, (size.y - isz) / 2.0, isz, isz), false)
			K.draw_num(self, text, Vector2(x0 + isz + 4, size.y / 2.0), fs, Color8(255, 244, 214), true)
			return
		K.draw_num(self, text, size / 2.0, fs, Color8(255, 244, 214))


	func _draw_groove() -> void:
		var x0 := size.y + 4.0 if icon_tex != null else 0.0
		var r := Rect2(x0, 0, size.x - x0, size.y)
		K.draw_groove(self, r)
		var f := clampf(fraction, 0.0, 1.0)
		var inr := r.grow(-3.0)
		if f > 0.02:
			K.draw_fill(self, Rect2(inr.position, Vector2(maxf(inr.size.y, inr.size.x * f), inr.size.y)), col)
		if icon_tex != null:      # 그림은 비율 그대로 홈 왼쪽에
			var k := (size.y + 4.0) / maxf(icon_tex.get_width(), icon_tex.get_height())
			var isz := icon_tex.get_size() * k
			draw_texture_rect(icon_tex, Rect2(Vector2(size.y * 0.5 - isz.x * 0.5, (size.y - isz.y) * 0.5), isz), false)
		var fs := int(size.y * 0.66)
		while fs > 12 and K.bold_raw().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > r.size.x - 8.0: fs -= 1
		K.draw_num(self, text, r.get_center(), fs, Color8(255, 246, 222))


## 위쪽 자원 칸: 원본 그림을 늘리지 않고 그대로, 아이콘은 동그란 홈에, 숫자는 짙은 속판 한가운데
class ResPill extends Control:
	var text := "0":
		set(v):
			if v != text:
				text = v
				queue_redraw()
	func _draw() -> void:
		draw_texture_rect(Spr.tex("ui2/res_wood"), Rect2(0, 0, 202, 64), false)
		var fs := 24
		while fs > 15 and K.bold_raw().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > 122.0:
			fs -= 1
		K.draw_num(self, text, Vector2(125, 35), fs)


## 기타 자원 칸 아래에 달린 손잡이 (누르면 목록이 아래로 펼쳐짐)
class DropTab extends Control:
	var open := false:
		set(v):
			open = v
			queue_redraw()
	func _draw() -> void:
		K.draw_wood(self, Rect2(Vector2.ZERO, size), 9)
		var c := size / 2.0 + Vector2(0, 1)
		var d := -1.0 if open else 1.0
		draw_colored_polygon(PackedVector2Array([c + Vector2(-9, -4 * d), c + Vector2(9, -4 * d), c + Vector2(0, 6 * d)]), Color8(255, 226, 150))


## 펼친 기타 자원 목록의 한 줄
class ResRow extends Control:
	var key := ""
	var text := "":
		set(v):
			if v != text:
				text = v
				queue_redraw()
	var on := false:
		set(v):
			on = v
			queue_redraw()
	func _draw() -> void:
		if on:
			var sb := StyleBoxFlat.new()
			sb.bg_color = Color8(150, 84, 40)
			sb.set_corner_radius_all(9)
			draw_style_box(sb, Rect2(Vector2(2, 2), size - Vector2(4, 4)))
		draw_texture_rect(Spr.tex("ui/icon_" + K.icon_for(key)), Rect2(10, (size.y - 36) / 2.0, 36, 36), false)
		K.draw_num(self, text, Vector2((size.x + 44.0) / 2.0, size.y / 2.0), 19)


## 받을 것이 있을 때 버튼 모서리에 붙는 빨간 동그라미
class CountBadge extends Control:
	var n := 0:
		set(v):
			n = v; visible = v > 0; queue_redraw()
	func _draw() -> void:
		var c := size / 2.0
		draw_texture_rect(Spr.tex("ui2/badge"), Rect2(c - Vector2(17, 17), Vector2(34, 34)), false)
		K.draw_num(self, str(n), c, 18 if n < 10 else 15)


## 아이콘 + 숫자 작은 나무 칸 (주민 수)
class CountPill extends Control:
	var icon_tex: Texture2D
	var text := "":
		set(v):
			if v != text:
				text = v
				queue_redraw()
	func _draw() -> void:
		K.draw_wood(self, Rect2(Vector2.ZERO, size), int(size.y * 0.42))
		if icon_tex != null:
			draw_texture_rect(icon_tex, Rect2(9, 3, size.y - 6, size.y - 6), false)
		K.draw_num(self, text, Vector2((size.x + size.y) / 2.0, size.y / 2.0), int(size.y * 0.56))


## 소리 크기 막대: 끌거나 눌러서 맞춤. 맨 왼쪽은 꺼짐. 손을 떼면 그 크기로 한 번 들려줌
class VolSlider extends Control:
	var kind := "music"
	var sample := ""
	var held := false
	func _ready() -> void: mouse_filter = Control.MOUSE_FILTER_STOP
	func _gui_input(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
			held = e.pressed
			if held: _to(e.position.x)
			else:
				Snd.save_vol()
				if kind == "sfx": Snd.play(sample)
				elif kind == "voice": Snd.say(sample)
			accept_event()
		elif e is InputEventMouseMotion and held:
			_to(e.position.x); accept_event()
	func _track() -> Rect2: return Rect2(24, size.y / 2.0 - 10, size.x - 106, 20)
	func _to(x: float) -> void:
		var r := _track()
		Snd.set_vol(kind, snappedf(clampf((x - r.position.x) / r.size.x, 0.0, 1.0), 0.05))
		queue_redraw()
	func _draw() -> void:
		var r := _track(); var v := float(Snd.vol[kind])
		K.draw_wood(self, r.grow_individual(10, 3, 10, 3), 0)
		if v > 0.0: K.draw_fill(self, Rect2(r.position + Vector2(-5, 2), Vector2(r.size.x * v + 10, r.size.y - 4)), Color8(134, 190, 40))
		var c := Vector2(r.position.x + r.size.x * v, size.y / 2.0)
		draw_texture_rect(Spr.tex("ui2/knob"), Rect2(c - Vector2(22, 21), Vector2(44, 42)), false)
		K.draw_num(self, "%d" % int(round(v * 100)) if v > 0.0 else "끔", Vector2(size.x - 28, size.y / 2.0), 22)


# ---------------------------------------------------------------- 만들기
## 폰의 뒤로 가기: 창이 떠 있으면 창만 닫고, 없으면 저장하고 나감
func _notification(what: int) -> void:
	if what != NOTIFICATION_WM_GO_BACK_REQUEST: return
	if dialog_layer != null and dialog_layer.get_child_count() > 0: close_dialog()
	elif advisor != null and advisor.visible: next_advisor()
	else:
		Game.save_game()
		get_tree().quit()


func _ready() -> void:
	layer = 5
	get_tree().quit_on_go_back = false
	theme_ = Theme.new()
	theme_.default_font = load("res://assets/fonts/Jua-Regular.ttf")
	theme_.default_font_size = 20
	root = Control.new()
	root.theme = theme_
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui_scale = float(_cfg_get("display", "ui_scale", 1.0))
	_apply_fullscreen(_cfg_get("display", "fullscreen", true))
	_apply_safe_area()
	get_viewport().size_changed.connect(_apply_safe_area)
	Updater.checked.connect(_on_update_checked)
	Updater.progress.connect(_on_update_progress)
	Updater.finished.connect(_on_update_finished)
	get_tree().create_timer(5.0).timeout.connect(func():
		Updater.mark_ok()
		if not "--shot" in " ".join(OS.get_cmdline_user_args()):   # 화면 찍기 확인 중엔 업데이트 창 안 띄움
			if not Updater.has_meta("auto"):      # 앱을 켠 뒤 한 번만 (섬을 옮겨도 다시 묻지 않음)
				Updater.set_meta("auto", true)
				Updater.check())
	_build_top_left()
	_build_top_right()
	_build_quest_column()
	_build_bottom_left()
	_build_bottom_right()
	_build_build_bar()
	_build_advisor()
	_build_toast()
	dialog_layer = Control.new()
	dialog_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dialog_layer)
	dialog_layer.theme = theme_
	dialog_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	Game.message.connect(show_msg)
	Game.quest_done.connect(func(qid): quest_done_dialog(Data.quest_by_id[qid]))
	Game.level_up.connect(level_up_dialog)
	Game.world_reset.connect(_on_world_reset)
	Game.reward_fx.connect(_fly_rewards)
	fx_layer = Control.new()
	fx_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(fx_layer)
	fx_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var ga := GuideArrow.new()
	ga.hud = self
	fx_layer.add_child(ga)
	ga.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	update_hud()


func _cfg_get(sec: String, key: String, def: Variant) -> Variant:
	var c := ConfigFile.new()
	if c.load("user://settings.cfg") == OK:
		return c.get_value(sec, key, def)
	return def


func _cfg_set(sec: String, key: String, v: Variant) -> void:
	var c := ConfigFile.new()
	c.load("user://settings.cfg")
	c.set_value(sec, key, v)
	c.save("user://settings.cfg")


## 기본은 상태바·내비게이션 바가 보이는 화면 안에서 최대로, 설정에서 켜면 완전 전체화면(몰입 모드)
func _apply_fullscreen(on: bool) -> void:
	if OS.get_name() != "Android":
		return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_MAXIMIZED)


# ---------------------------------------------------------------- 앱 안 업데이트 (다시 설치 없이 데이터만 교체)
var _update_manual := false
var _update_lbl: Label


func _on_update_checked(v: int) -> void:
	var manual := _update_manual
	_update_manual = false
	if v <= 0:
		if manual:
			show_msg("이미 최신 버전이에요 (%s)" % Updater.version_text())
		return
	while not manual and (advisor.visible or not advisor_queue.is_empty() or dialog_layer.get_child_count() > 0 or (chapter_card != null and is_instance_valid(chapter_card))):
		await get_tree().create_timer(1.0).timeout      # 이야기가 끝난 뒤에 알림
	var body := open_dialog("새 버전 있음", 0.5)
	var vl := K.label("2.0.%d" % v, 21, K.INK, true)
	vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(vl)
	_update_lbl = K.label("", 20, K.GOLD)
	_update_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(_update_lbl)
	var row := K.hbox(14)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(K.button("받기", "green", 22, func():
		_update_lbl.text = "받는 중..."
		Updater.download()))
	row.add_child(K.button("나중에", "gray", 22, close_dialog))
	body.add_child(row)


func _on_update_progress(done: int, total: int) -> void:
	if _update_lbl != null and is_instance_valid(_update_lbl):
		_update_lbl.text = "받는 중... %.1f / %.1f MB" % [done / 1048576.0, max(total, 0) / 1048576.0] if total > 0 else "받는 중... %.1f MB" % (done / 1048576.0)


func _on_update_finished(ok: bool, msg: String) -> void:
	if not ok:
		if _update_lbl != null and is_instance_valid(_update_lbl):
			_update_lbl.text = msg
		else:
			show_msg(msg)
		return
	Game.save_game()
	var body := open_dialog("업데이트 준비 완료", 0.5)
	body.add_child(K.label("게임을 다시 켜면 적용돼요.", 21, K.INK, true))
	var row := K.hbox(14)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(K.button("지금 끄기", "green", 22, func(): get_tree().quit()))
	row.add_child(K.button("나중에", "gray", 22, close_dialog))
	body.add_child(row)


func _set_fullscreen(on: bool) -> void:
	_cfg_set("display", "fullscreen", on)
	_apply_fullscreen(on)
	await get_tree().process_frame
	await get_tree().process_frame
	_apply_safe_area()


func _apply_safe_area() -> void:
	# 카메라 구멍(노치)은 무시하고 화면 끝까지 씀 (사용자 요청)
	var vis := root.get_viewport().get_visible_rect().size
	var L := 0.0; var T := 0.0; var R := 0.0; var B := 0.0
	# UI 크기 (설정에서 조절): 화면 전체를 그 배율로 키우고, 그만큼 좁은 영역에 배치
	var k: float = ui_scale
	root.set_anchors_preset(Control.PRESET_TOP_LEFT)
	root.position = Vector2(L, T)
	root.scale = Vector2(k, k)
	root.size = Vector2(vis.x - L - R, vis.y - T - B) / k


var ui_scale: float = 1.0
const UI_SCALES := [0.9, 1.0, 1.1, 1.2, 1.3]


func _set_ui_scale(v: float) -> void:
	ui_scale = v
	_cfg_set("display", "ui_scale", v)
	_apply_safe_area()


func _corner(c: Control, preset: int, margin: int, grow_h: int, grow_v: int) -> void:
	root.add_child(c)
	c.grow_horizontal = grow_h
	c.grow_vertical = grow_v
	c.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_MINSIZE, margin)


func _build_top_left() -> void:
	# 나무판 한 장 안에: 위 = 레벨 별과 경험치, 아래 = 행복과 주민
	var box := Control.new()
	box.custom_minimum_size = Vector2(372, 114)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fr := TextureRect.new()
	fr.texture = Spr.tex("ui2/status_frame")
	fr.mouse_filter = Control.MOUSE_FILTER_STOP      # 판을 눌러도 뒤의 섬이 눌리지 않게
	box.add_child(fr)
	fr.position = Vector2(50, 2)
	xp_bar = Bar.new(); xp_bar.groove = true
	xp_bar.col = Color8(70, 160, 236)
	_stat(box, xp_bar, Rect2(118, 19, 230, 32), func(): show_msg("레벨 %d · 다음 레벨까지 경험치 %s" % [Game.level, Data.fmt_num(maxi(0, Game.xp_for_next() - Game.xp))]))
	happy_bar = Bar.new(); happy_bar.groove = true
	happy_bar.icon_tex = Spr.tex("ui/icon_smile")
	happy_bar.col = Color8(226, 150, 40)
	_stat(box, happy_bar, Rect2(118, 60, 116, 32), func(): _happy_msg())
	workers_lbl = Bar.new(); workers_lbl.groove = true
	workers_lbl.icon_tex = K.icon("worker", 30).texture
	workers_lbl.col = Color8(96, 160, 62)
	_stat(box, workers_lbl, Rect2(242, 60, 106, 32), func(): show_msg("주민 %d명 중 %d명이 쉬고 있어요 (%d명 일하는 중)" % [Game.population(), Game.free_workers(), Game.busy_workers()]))
	star = StarBadge.new()
	star.custom_minimum_size = Vector2(112, 112)
	_stat(box, star, Rect2(0, 0, 112, 112), func(): show_msg("레벨 %d · 경험치 %d" % [Game.level, Game.xp]))
	_corner(box, Control.PRESET_TOP_LEFT, 8, Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_END)


func _stat(box: Control, c: Control, r: Rect2, cb: Callable) -> void:
	c.mouse_filter = Control.MOUSE_FILTER_STOP
	c.gui_input.connect(func(e): _click(e, cb))
	box.add_child(c)
	c.position = r.position; c.size = r.size


func _click(e: InputEvent, cb: Callable) -> void:
	if _is_click(e):
		cb.call()


## 두 동작을 차례로 하는 콜백
func _seq(a: Callable, b: Callable) -> Callable:
	return func():
		a.call()
		b.call()


func _set_max_zoom(on: bool) -> void:
	Game.allow_max_zoom = on
	island.update_zoom_limits()
	Game.save_game()


func _cycle_zoom() -> void:
	K.set_caption(zoom_btn, "%d%%" % island.cycle_zoom())


func _set_speed(sp: int) -> void:
	Game.speed = sp
	cheat_dialog()


func _on_world_reset() -> void:
	quest_sig = "-"
	advisor_queue.clear()


## 손을 뗄 때 한 번만 (터치는 마우스로 흉내 내서 들어옴 — 두 번 눌리지 않게 마우스만 봄)
var _press_at := Vector2(-999, -999)


## 누른 자리에서 뗐을 때만 누른 것으로 침 (스크롤하려고 민 것과 구분)
func _is_click(e: InputEvent) -> bool:
	if not (e is InputEventMouseButton) or e.button_index != MOUSE_BUTTON_LEFT:
		return false
	if e.pressed:
		_press_at = e.global_position
		return false
	return e.global_position.distance_to(_press_at) < 16.0


var _closed_ms := 0


## 창이 떠 있거나 방금 닫혔으면 섬 탭을 무시
func input_blocked() -> bool:
	return dialog_layer.get_child_count() > 0 or Time.get_ticks_msec() - _closed_ms < 450


func _build_top_right() -> void:
	var row := K.hbox(2)
	pill_row = row
	pill_col = K.vbox(0)
	pill_col.add_child(row)
	for spec in [["gold", "coin"], ["food", "food"]]:
		var p := ResPill.new()
		p.custom_minimum_size = Vector2(202, 64)
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ic := K.icon(spec[1], 40)
		p.add_child(ic)
		ic.position = Vector2(13.5, 15)
		pill_icons[spec[0]] = ic
		pills[spec[0]] = p
		row.add_child(p)
	# 나머지 자원은 한 칸에: 손잡이를 누르면 아래로 펼쳐지고, 고른 자원이 접혔을 때 보임
	for r in Data.resources:
		if r["storable"] and r["implemented"] and r["id"] != "food":
			other_keys.append(str(r["id"]))
	other_sel = str(_cfg_get("display", "other_res", "wood"))
	if not other_sel in other_keys:
		other_sel = other_keys[0]
	other_pill = ResPill.new()
	other_pill.custom_minimum_size = Vector2(202, 64)
	other_pill.mouse_filter = Control.MOUSE_FILTER_STOP
	other_pill.gui_input.connect(func(e): _click(e, _toggle_other))
	other_icon = K.icon(K.icon_for(other_sel), 40)
	other_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	other_pill.add_child(other_icon)
	other_icon.position = Vector2(13.5, 15)
	row.add_child(other_pill)
	for k in other_keys:
		pill_icons[k] = other_icon
	_corner(pill_col, Control.PRESET_TOP_RIGHT, 10, Control.GROW_DIRECTION_BEGIN, Control.GROW_DIRECTION_END)
	other_box = Control.new()
	other_box.clip_contents = true
	other_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	other_box.size = Vector2(158, 0)
	other_pill.add_child(other_box)
	other_box.position = Vector2(34, OTHER_Y)
	var bg := Control.new()
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	bg.size = Vector2(158, other_keys.size() * 48 + 14)
	bg.draw.connect(func(): K.draw_wood(bg, Rect2(Vector2.ZERO, bg.size), 14))
	other_box.add_child(bg)
	for i in other_keys.size():
		var key: String = other_keys[i]
		var rw := ResRow.new()
		rw.key = key
		rw.on = key == other_sel
		rw.size = Vector2(144, 48)
		rw.position = Vector2(7, 7 + i * 48)
		rw.gui_input.connect(func(e): _click(e, func(): _pick_other(key)))
		bg.add_child(rw)
		other_rows[key] = rw
	other_bg = bg
	other_tab = DropTab.new()
	other_tab.size = Vector2(62, 24)
	other_tab.position = Vector2(82, OTHER_Y - 6)
	other_tab.mouse_filter = Control.MOUSE_FILTER_STOP
	other_tab.gui_input.connect(func(e): _click(e, _toggle_other))
	other_pill.add_child(other_tab)


const OTHER_Y := 60.0
var other_keys: Array = []
var other_sel := "wood"
var other_pill: ResPill
var other_icon: TextureRect
var other_box: Control
var other_tab: DropTab
var other_rows: Dictionary = {}


## 기타 자원 목록 펼치기·접기
func _toggle_other() -> void:
	other_tab.open = not other_tab.open
	var h := other_bg.size.y if other_tab.open else 0.0
	Snd.play("click", -8.0)
	var tw := other_box.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(other_box, "size:y", h, 0.2)
	tw.tween_property(other_tab, "position:y", OTHER_Y - 6.0 + maxf(0.0, h - 4.0), 0.2)


func _pick_other(k: String) -> void:
	other_sel = k
	_cfg_set("display", "other_res", k)
	other_icon.texture = K.icon(K.icon_for(k), 40).texture
	for r in other_rows.keys():
		other_rows[r].on = r == k
	update_hud()
	if other_tab.open:
		_toggle_other()


func _build_quest_column() -> void:
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	sc.scroll_deadzone = 14
	quest_col = K.vbox(6)
	quest_col.mouse_filter = Control.MOUSE_FILTER_PASS
	sc.add_child(quest_col)
	root.add_child(sc)
	_normal_ui.append(sc)
	sc.anchor_left = 0; sc.anchor_right = 0; sc.anchor_top = 0; sc.anchor_bottom = 1
	sc.offset_left = 10; sc.offset_right = 122; sc.offset_top = 126; sc.offset_bottom = -104
	sc.gui_input.connect(func(e): _quest_drag(sc, e))


func _build_bottom_left() -> void:
	var row := K.hbox(6)
	var qr := K.square("ic:scroll", 84, quest_book)
	daily_badge = CountBadge.new()
	daily_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	qr.add_child(daily_badge)
	daily_badge.position = Vector2(56, -4); daily_badge.size = Vector2(32, 32)
	row.add_child(qr)
	var mr := K.square("ic:map", 84, island_dialog)
	_tag(mr, ["map"], false)
	map_badge = CountBadge.new()
	map_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mr.add_child(map_badge)
	map_badge.position = Vector2(56, -4); map_badge.size = Vector2(32, 32)
	row.add_child(mr)
	row.add_child(K.square("ic:bag", 84, bag_dialog))
	var tr := K.square("ic:trophy", 84, achievements_dialog)
	trophy_badge = CountBadge.new()
	trophy_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tr.add_child(trophy_badge)
	trophy_badge.position = Vector2(56, -4); trophy_badge.size = Vector2(32, 32)
	row.add_child(tr)
	_normal_ui.append(row)
	_corner(row, Control.PRESET_BOTTOM_LEFT, 10, Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_BEGIN)


func _build_bottom_right() -> void:
	var row := K.hbox(6)
	row.alignment = BoxContainer.ALIGNMENT_END
	var small := K.hbox(6)
	small.size_flags_vertical = Control.SIZE_SHRINK_END
	zoom_btn = K.square("ic:magnifier", 72, _cycle_zoom, 0, "100%")
	speed_btn = K.square("ic:hourglass", 72, cheat_dialog, 0, "x10")
	small.add_child(zoom_btn)
	small.add_child(speed_btn)
	small.add_child(K.square("ic:gear", 72, settings_dialog))
	small.add_child(K.square("ic:edit", 72, func(): island.start_edit()))
	row.add_child(small)
	var hammer := K.square("ic:hammer", 112, func(): open_store("house"))
	_tag(hammer, ["store"], false)
	row.add_child(hammer)
	_normal_ui.append(row)
	_corner(row, Control.PRESET_BOTTOM_RIGHT, 10, Control.GROW_DIRECTION_BEGIN, Control.GROW_DIRECTION_BEGIN)


func _build_build_bar() -> void:
	build_bar = PanelContainer.new()
	build_bar.add_theme_stylebox_override("panel", K.parchment(18))
	var h := K.hbox(10)
	var hide_t := K.button("건물 숨기기", "teal", 18)
	hide_t.toggle_mode = true
	hide_t.toggled.connect(func(on):
		hide_t.text = "건물 보이기" if on else "건물 숨기기"
		island.set_hide_buildings(on))
	build_bar.visibility_changed.connect(func():
		hide_t.set_pressed_no_signal(false)
		hide_t.text = "건물 숨기기")
	hide_t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(hide_t)
	h.add_child(_tag(K.tex_button("btn_ok", func(): island.confirm_ghost(), 58), ["place"], true))
	h.add_child(K.tex_button("btn_no", func(): island.cancel_ghost(), 58))
	build_bar.add_child(h)
	build_bar.visible = false
	root.add_child(build_bar)
	build_bar.grow_horizontal = Control.GROW_DIRECTION_BOTH
	build_bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
	build_bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 110)


# ---------------------------------------------------------------- 마을 편집 막대
var _normal_ui: Array = []      # 편집하는 동안 숨기는 버튼들
var edit_bar: PanelContainer


func edit_changed() -> void:
	for c in _normal_ui: c.visible = not island.edit
	if edit_bar != null: edit_bar.queue_free(); edit_bar = null
	if not island.edit: return
	advisor.visible = false
	var list: Array = island.edit_list()
	var decor := list.all(func(b): return Game.bdef(b)["category"] == "decor")
	edit_bar = PanelContainer.new()
	edit_bar.add_theme_stylebox_override("panel", K.parchment(16))
	var v := K.vbox(8)
	var name_ := "고른 것 없음"
	if list.size() == 1: name_ = str(Game.bdef(list[0])["name"]) + ("  레벨 %d" % int(list[0]["level"]) if Game.bdef(list[0])["levels"].size() > 1 else "")
	elif list.size() > 1: name_ = "%d개 고름" % list.size()
	var nl := K.label(name_, 22, K.INK_DARK if list.size() > 0 else K.SUB)
	nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(nl)
	var h := K.hbox(10)
	var can: bool = list.size() > 0 and list.all(func(b): return b["type"] != "main")
	h.add_child(_edit_btn("하나씩", "gray" if island.edit_multi else "teal", func(): if island.edit_multi: island.set_edit_multi(false)))
	h.add_child(_edit_btn("여러 개", "teal" if island.edit_multi else "gray", func(): if not island.edit_multi: island.set_edit_multi(true)))
	h.add_child(_edit_gap())
	h.add_child(_edit_btn("보관", "teal" if can else "gray", func(): if can: island.edit_store()))
	var brk: bool = can and (decor or list.size() == 1)
	h.add_child(_edit_btn("철거", "orange" if brk else "gray", func():
		if brk: _confirm_demolish()
		elif list.size() > 1: show_msg("건물은 한 번에 하나만 철거할 수 있어요")))
	h.add_child(_edit_btn("보관함 %d" % Game.stored.size(), "teal" if Game.stored.size() > 0 else "gray", func(): if Game.stored.size() > 0: storage_dialog()))
	h.add_child(_edit_gap())
	h.add_child(_edit_btn("취소", "gray", func(): island.end_edit(false)))
	h.add_child(_edit_btn("저장", "green", func(): island.end_edit(true)))
	v.add_child(h)
	edit_bar.add_child(v)
	root.add_child(edit_bar)
	edit_bar.grow_horizontal = Control.GROW_DIRECTION_BOTH
	edit_bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
	edit_bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 12)


func _edit_btn(t: String, col: String, cb: Callable) -> Button:
	var b := K.button(t, col, 20, cb)
	b.custom_minimum_size = Vector2(116, 52)
	return b


func _edit_gap() -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(12, 0)
	return c


## 철거 전에 한 번 더 묻기 + 돌려받는 것
func _confirm_demolish() -> void:
	var list: Array = island.edit_list()
	var why := Game.lift_block(list)
	if why != "":
		Snd.play("error", -4.0); show_msg(why); return
	var what := str(Game.bdef(list[0])["name"]) if list.size() == 1 else "장식 %d개" % list.size()
	var body := open_dialog("%s 철거" % what, 0.44)
	var q := K.label("정말 철거할까요? 되돌릴 수 없어요", 22, K.INK, true)
	q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(q)
	var r := Game.refund_of(list)
	var rr := K.hbox(18)
	rr.alignment = BoxContainer.ALIGNMENT_CENTER
	rr.add_child(K.label("돌려받음", 21, K.SUB))
	for k in r.keys():
		if int(r[k]) > 0: rr.add_child(_item(str(k), int(r[k]), 22, K.INK))
	if rr.get_child_count() > 1: body.add_child(rr)
	var row := K.hbox(14)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(K.button("철거", "orange", 22, _seq(close_dialog, func(): island.edit_demolish())))
	row.add_child(K.button("그만두기", "teal", 22, close_dialog))
	body.add_child(row)


## 보관함: 같은 종류·레벨끼리 묶어 보여 주고, 누르면 하나 꺼냄
func storage_dialog() -> void:
	var vs := root.get_viewport().get_visible_rect().size
	var body := open_dialog("보관함", 928.0 / vs.x)
	var g := GridContainer.new()
	g.columns = 6
	g.custom_minimum_size.x = 6 * 142 - 10
	g.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 10)
	var seen := {}
	for s in Game.stored:
		var key := "%s:%d" % [s["type"], int(s["level"])]
		if not seen.has(key): seen[key] = []
		seen[key].append(int(s["uid"]))
	for key in seen.keys():
		var id: String = key.get_slice(":", 0)
		var lv := int(key.get_slice(":", 1))
		var d: Dictionary = Data.building_defs[id]
		var uid: int = seen[key][-1]
		var c := Panel.new()
		c.custom_minimum_size = Vector2(132, 142)
		c.mouse_filter = Control.MOUSE_FILTER_PASS
		c.add_theme_stylebox_override("panel", K.card_box())
		_mid(c, K.tex_rect(Spr.building(id, maxi(1, lv)), 112, 72), Rect2(0, 8, 132, 74))
		_mid(c, K.label(d["name"], 17, K.INK_DARK), Rect2(0, 84, 132, 24))
		var sub := "레벨 %d" % lv if d["levels"].size() > 1 else ""
		if seen[key].size() > 1 or sub == "": sub += ("  " if sub != "" else "") + "×%d" % seen[key].size()
		_mid(c, K.label(sub, 17, K.SUB), Rect2(0, 108, 132, 24))
		c.gui_input.connect(func(e): _click(e, _seq(close_dialog, func(): island.edit_take(uid))))
		g.add_child(c)
	body.add_child(g)


## 원작 왼쪽 아래 오로라 안내 말풍선
func _build_advisor() -> void:
	var h := K.hbox(6)
	h.alignment = BoxContainer.ALIGNMENT_END
	var face_col := K.vbox(-14)
	var face := _portrait(104)
	adv_face = Label.new()
	face_col.add_child(face)
	var np := PanelContainer.new()
	np.add_theme_stylebox_override("panel", K.box2("plate_dark", 20, 14, 20, 14, 14, 2, 14, 4))
	np.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	adv_name = K.label("오로라", 17, Color.WHITE)
	np.add_child(adv_name)
	face_col.add_child(np)
	h.add_child(face_col)
	var bubble := PanelContainer.new()
	bubble.add_theme_stylebox_override("panel", K.speech2())
	var bv := K.vbox(4)
	adv_title = K.label("", 24, K.GOLD)
	bv.add_child(adv_title)
	adv_text = K.label("", 22, K.INK_DARK, true)
	adv_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	adv_text.custom_minimum_size = Vector2(380, 0)
	bv.add_child(adv_text)
	bubble.add_child(bv)
	bubble.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	h.add_child(bubble)
	advisor = h
	advisor.visible = false
	advisor.mouse_filter = Control.MOUSE_FILTER_STOP
	advisor.gui_input.connect(func(e): _click(e, next_advisor))
	for c in [face, bubble, np]:
		c.mouse_filter = Control.MOUSE_FILTER_PASS
	_corner(advisor, Control.PRESET_BOTTOM_LEFT, 0, Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_BEGIN)
	advisor.offset_left = 12
	advisor.offset_bottom = -86


func _build_toast() -> void:
	toast = PanelContainer.new()
	toast.add_theme_stylebox_override("panel", K.pill_box())
	toast_lbl = K.shadow_label("", 26)
	toast.add_child(toast_lbl)
	toast.visible = false
	toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	toast.theme = root.theme
	toast.z_index = 50
	add_child(toast)   # 창보다 위에 (회색 버튼을 누른 까닭이 가려지지 않게)
	toast.grow_horizontal = Control.GROW_DIRECTION_BOTH
	toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 96)


# ---------------------------------------------------------------- 갱신
func _process(delta: float) -> void:
	if toast.visible and Time.get_ticks_msec() / 1000.0 > toast_until:
		toast.visible = false
	_quest_scroll(delta)
	_guide_step(delta)
	hud_timer += delta
	if hud_timer > 0.1:
		hud_timer = 0.0
		update_hud()
		if island.edit: island._edit_tint()
	build_bar.visible = not island.ghost.is_empty() and not island.edit


var other_bg: Control
var _other_n := -1


## 아직 안 나온 자원(모래·빛나는 대리석)은 펼친 목록에서 빼고 줄을 다시 맞춤
func _layout_other() -> void:
	var n := 0
	for k in other_keys:
		var on: bool = Game.res_open(k)
		other_rows[k].visible = on
		if on:
			other_rows[k].position = Vector2(7, 7 + n * 48); n += 1
	if n == _other_n: return
	_other_n = n
	other_bg.size = Vector2(158, n * 48 + 14); other_bg.queue_redraw()
	if other_tab.open: other_box.size.y = other_bg.size.y


var _happy_lv := 0
var _happy_isl := ""


func _happy_msg() -> void:
	var hl := Game.happy_level()
	show_msg("행복 레벨 %d · 주민 %d명 · 다음 레벨까지 행복 %d" % [hl, Game.population(), Game.happy_at(hl + 1) - Game.happiness()])


func update_hud() -> void:
	star.level = Game.level
	star.queue_redraw()
	var cur := Game.xp_for_cur()
	var nx := Game.xp_for_next()
	if nx > 0:
		xp_bar.fraction = float(Game.xp - cur) / max(1, nx - cur)
		xp_bar.text = "%d / %d" % [Game.xp - cur, nx - cur] if nx - cur < 100000 else "%s / %s" % [Data.fmt_num(Game.xp - cur), Data.fmt_num(nx - cur)]
	else:
		xp_bar.fraction = 1.0
		xp_bar.text = str(Game.xp)
	xp_bar.queue_redraw()
	var hl := Game.happy_level()
	var h0 := Game.happy_at(hl)
	happy_bar.fraction = float(Game.happiness() - h0) / max(1, Game.happy_at(hl + 1) - h0)
	happy_bar.text = "행복 %d" % hl
	happy_bar.queue_redraw()
	if _happy_isl == Data.island and hl > _happy_lv and _happy_lv > 0:
		Snd.play("levelup", -8.0)
		show_msg("행복 레벨 %d! 주민을 %d명까지 부를 수 있어요" % [hl, maxi(hl, Game.population())])
	_happy_isl = Data.island; _happy_lv = hl
	workers_lbl.text = "%d/%d" % [Game.free_workers(), Game.population()]
	workers_lbl.fraction = float(Game.free_workers()) / maxf(1.0, Game.population())
	workers_lbl.queue_redraw()
	pills["gold"].text = "%s" % Data.fmt_num(_shown("gold", Game.gold))
	pills["food"].text = "%d/%d" % [_shown("food", Game.food), Game.capacity()]
	_layout_other()
	for k in other_keys:
		other_rows[k].text = "%d/%d" % [_shown(k, Game.amount(k)), Game.capacity()]
	other_pill.text = other_rows[other_sel].text
	trophy_badge.n = Game.ach_ready_count()
	daily_badge.n = Game.daily_ready_count()
	K.set_caption(speed_btn, "x%d" % Game.speed)
	K.set_caption(zoom_btn, "%d%%" % int(round(island.cam.zoom.x * 100)))
	var sig := ",".join(PackedStringArray(Game.quest_order))
	if sig != quest_sig:
		quest_sig = sig
		var away := 0
		for e in Data.islands:
			if str(e["id"]) != Data.island: away += Game.quests_on(str(e["id"]))
		map_badge.n = away
		_rebuild_quest_column()
		for qid in Game.quest_order:
			if not (qid in Game.seen_quests):
				Game.seen_quests.append(qid)
				var nq: Dictionary = Data.quest_by_id[qid]
				if nq.has("chapter"): advisor_queue.append({"chapter": nq["chapter"]})
				_queue_talk(nq.get("talk", []), false, str(nq["id"]) + "_t")
				advisor_queue.append(nq)
		if not advisor.visible and not advisor_queue.is_empty() and dialog_layer.get_child_count() == 0:
			next_advisor()


## 보이는 숫자를 실제 값 쪽으로 몇 번에 나눠 올림 (줄어들 땐 바로)
func _shown(k: String, real: int) -> int:
	if not shown.has(k) or real < int(shown[k]):
		shown[k] = real
		return real
	if Time.get_ticks_msec() < int(hold_until.get(k, 0)):
		return int(shown[k])
	var cur: int = int(shown[k])
	if cur < real:
		cur += max(1, int(ceil((real - cur) * 0.35)))
		shown[k] = min(cur, real)
	return int(shown[k])


## 받은 자원 아이콘이 건물에서 위쪽 칸으로 날아가 꽂힘 (원작 느낌)
func _fly_rewards(x: float, y: float, r: Dictionary) -> void:
	if island == null:
		return
	var wp := Vector2(Data.bx(x, y), Data.by(x, y))
	var from: Vector2 = island.get_viewport().get_canvas_transform() * wp + Vector2(0, -60)
	var i := 0
	for k in r.keys():
		var key := str(k)
		var n := int(r[k])
		if n <= 0:
			continue
		var target: Control = pill_icons.get(key, null)
		if key == "xp":
			target = star
		if target == null or not is_instance_valid(target):
			continue
		var cnt: int = clamp(int(ceil(n / 5.0)), 2, 6)
		var delay := 0.45 + i * 0.12
		var fly_t := 0.55
		hold_until[key] = Time.get_ticks_msec() + int((delay + fly_t + 0.05 * cnt) * 1000.0)
		var tex: Texture2D = Spr.tex("ui/icon_" + K.icon_for(key))
		for j in cnt:
			_fly_one(tex, from + Vector2(randf_range(-36, 36), randf_range(-20, 20)), target, delay + j * 0.05, fly_t, j == 0)
		i += 1


func _fly_one(tex: Texture2D, from: Vector2, target: Control, delay: float, dur: float, first: bool) -> void:
	if tex == null:
		return
	var r := TextureRect.new()
	r.texture = tex
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.size = Vector2(44, 44)
	r.pivot_offset = r.size / 2.0
	r.position = from - r.size / 2.0
	r.modulate.a = 0.0
	fx_layer.add_child(r)
	var tw := r.create_tween()
	tw.tween_interval(delay)
	tw.tween_property(r, "modulate:a", 1.0, 0.05)
	# 위로 살짝 튀었다가 곡선으로 날아감
	var mid := from + Vector2(randf_range(-80, 80), -90)
	tw.tween_method(func(t: float):
		if not is_instance_valid(target):
			return
		var to: Vector2 = target.get_global_rect().get_center()
		var p := from.lerp(mid, t).lerp(mid.lerp(to, t), t)
		r.position = p - r.size / 2.0
		r.scale = Vector2.ONE * lerpf(1.15, 0.7, t), 0.0, 1.0, dur).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		if is_instance_valid(target):
			K.pulse(target, 1.3)
		if first:
			Snd.play("click", -10.0, 0.1)
		r.queue_free())


## 레벨업: 별이 사방으로 터져 나감
func _star_burst(center: Vector2) -> void:
	var tex: Texture2D = Spr.tex("ui/icon_star")
	if tex == null:
		return
	for j in 14:
		var r := TextureRect.new()
		r.texture = tex
		r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var sz := randf_range(30, 56)
		r.size = Vector2(sz, sz)
		r.pivot_offset = r.size / 2.0
		r.position = center - r.size / 2.0
		fx_layer.add_child(r)
		var ang := TAU * j / 14.0 + randf_range(-0.2, 0.2)
		var dist := randf_range(180, 320)
		var tw := r.create_tween().set_parallel(true)
		tw.tween_property(r, "position", center + Vector2.from_angle(ang) * dist - r.size / 2.0, 0.8).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
		tw.tween_property(r, "rotation", randf_range(-3.0, 3.0), 0.8)
		tw.tween_property(r, "modulate:a", 0.0, 0.35).set_delay(0.5)
		tw.chain().tween_callback(r.queue_free)


## 원작풍 금테 둥근 초상화 (주민 그림을 크게)
const PORTRAITS := {"aurora": "girl", "professor": "explorer", "shaman": "shaman", "jamboa": "jamboa", "hermit": "hermit", "singer": "singer", "child": "child", "father": "father", "mother": "mother", "merchant": "merchant", "robot": "robot", "danbi": "danbi", "guardian": "guardian", "duri": "duri"}
var adv_portrait: TextureRect


func _portrait_tex(giver: String) -> Texture2D:
	return Spr.tex("portraits/" + str(PORTRAITS.get(giver, "girl")))


func _portrait(size: int, _look: int = 1, giver: String = "aurora") -> Control:
	var c := _ring_portrait(size, giver)
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	if adv_portrait == null and size == 104:
		adv_portrait = c.get_child(0) as TextureRect
		adv_portrait.set_meta("portrait", true)
	return c


## 퀘스트 아이콘: 대상 건물·장애물 그림 (없으면 두루마리)
func _quest_tex(q: Dictionary) -> Texture2D:
	return _step_tex(q["steps"][0])


## 할 일마다 어울리는 그림: 건물·장애물·모을 물건·머로드·새 땅
func _step_tex(s: Dictionary) -> Texture2D:
	var kind := str(s["type"])
	if kind == "find" or (kind == "deal" and str(s["target"]) == "patch"):
		var it := Spr.tex("items/" + ("find_" + str(s["target"]) if kind == "find" else ("crop_pumpkin" if str(s["text"]).contains("호박") else "crop_corn" if str(s["text"]).contains("옥수수") else "crop_wheat" if str(s["text"]).contains("밀") else "crop_watermelon")))
		if it == null and kind == "find":
			it = Spr.tex("items/" + str(s["target"]))
		if it != null:
			return it
	if kind == "expand":
		return Spr.tex("qicon/ic_sign")
	if kind == "visit":
		return Spr.tex("qicon/ic_map")
	if kind in ["have", "send", "receive"]:
		return load("res://assets/sprites/ui/icon_%s.png" % str(s["target"]))
	if str(s["target"]) == "murlod":
		if Spr.tex("qicon/murlod") != null: return Spr.tex("qicon/murlod")
		for mn in ["npc/murlod_s0", "npc/murlod_idle0", "people/murlod", "obstacles/murlod"]:
			if ResourceLoader.exists("res://assets/sprites2d/%s.png" % mn):
				return Spr.tex(mn)
	var t: String = str(s["target"]).split("|")[0]
	var qi := Spr.tex("qicon/" + str({"guardian_2": "guardian_1", "guardian_3": "guardian_1", "guardian_4": "guardian_1", "sister_2": "sister_1", "sister_3": "sister_1", "duri_ruin": "duri_house", "reef_bridge_x": "reef_bridge", "reef_bridge_y": "reef_bridge", "huge_stone": "big_stone", "big_snowdrift": "snowdrift", "chest_jamboa": "chest", "ice_ship_up": "ice_ship",
		"idol_mended": "idol_broken", "idol_awake": "idol_broken", "merchant_ruin": "merchant_tent", "music_ruin": "music_house", "raft_ruin": "raft", "sand_house_4": "sand_house_3", "sand_ruin_1": "sand_house_3", "sand_ruin_2": "sand_house_3",
		"sand_ruin_3": "sand_house_3", "sand_ruin_4": "sand_house_3", "stonehenge2": "stonehenge", "stonehenge_ruin": "stonehenge", "stonehenge_up": "stonehenge"}.get(t, t)))      # 아이콘용으로 따로 그린 그림
	if qi != null: return qi
	if Data.building_defs.has(t):
		var bt := Spr.building(t, 1)
		if bt != null:
			return bt
	if Data.obstacle_defs.has(t):
		var ot := Spr.obstacle(t, 1)
		if ot != null:
			return ot
	return Spr.tex("ui/ic_scroll")


func _quest_icon(q: Dictionary) -> String:
	var s: Dictionary = q["steps"][0]
	var t: String = str(s["target"]).split("|")[0]
	if Data.building_defs.has(t):
		return Data.building_defs[t]["emoji"]
	if Data.obstacle_defs.has(t):
		return Data.obstacle_defs[t]["emoji"]
	if Data.items.has(t):
		return str(Data.items[t].get("emoji", "📜"))
	return "📜" if q["implemented"] else "🚧"


## 왼쪽 퀘스트 단추: 틀(slot) 비율 그대로 크게, 그림은 투명 여백을 떼고 틀 안쪽에 꽉 차게
const QB_W := 108.0
func _quest_btn(q: Dictionary) -> Control:
	var ft: Texture2D = load("res://assets/sprites/ui/slot.png")
	var k := QB_W / ft.get_width()
	var b := Button.new()
	b.flat = true; b.focus_mode = Control.FOCUS_NONE
	b.mouse_filter = Control.MOUSE_FILTER_PASS      # 단추 위에서 끌어도 목록이 움직이게
	b.custom_minimum_size = Vector2(QB_W, ft.get_height() * k)
	for st in ["normal", "hover", "pressed", "focus"]: b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	var f := K.tex_rect(ft, QB_W, ft.get_height() * k)
	b.add_child(f)
	f.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var t := _quest_tex(q)
	if t != null:
		var at := AtlasTexture.new()
		at.atlas = t; at.region = island._used_rect(t)
		var pic := K.tex_rect(at, 10, 10)
		b.add_child(pic)
		pic.position = Vector2(19, 25) * k; pic.size = Vector2(88, 80) * k
	b.pressed.connect(K._click_sfx)
	K.press_fx(b)
	b.pressed.connect(func(): if not _qdragged: quest_dialog(q))
	return b


## 손가락·마우스로 끌기: 조금만 움직여도 바로 따라오고, 놓으면 미끄러지다 멈춤
var _qdrag := false
var _qdragged := false
var _qy := 0.0
var _qv := 0.0
func _quest_drag(sc: ScrollContainer, e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and e.pressed:
		_qdrag = true; _qdragged = false; _qy = e.global_position.y; _qv = 0.0


func _input(e: InputEvent) -> void:
	if not _qdrag: return
	var sc: ScrollContainer = quest_col.get_parent()
	if e is InputEventMouseMotion:
		var dy: float = e.global_position.y - _qy
		if not _qdragged and absf(dy) < 9.0: return
		_qdragged = true
		_qacc += -dy / ui_scale; _qy = e.global_position.y
		_qv = lerpf(_qv, -dy / ui_scale / maxf(get_process_delta_time(), 0.008), 0.4)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and not e.pressed:
		_qdrag = false
		if sc.scroll_vertical < 0: _qv = 0.0


var _qacc := 0.0
func _quest_scroll(d: float) -> void:
	if not _qdrag and absf(_qv) > 20.0:
		_qacc += _qv * d
		_qv *= pow(0.02, d)
	if absf(_qacc) >= 1.0:
		var n := int(_qacc)
		_qacc -= n
		(quest_col.get_parent() as ScrollContainer).scroll_vertical += n


func _rebuild_quest_column() -> void:
	for c in quest_col.get_children():
		c.queue_free()
	for qid in Game.quest_order:
		var q: Dictionary = Data.quest_by_id[qid]
		var b := _quest_btn(q)
		if not q["implemented"]:
			b.modulate = Color(0.8, 0.8, 0.8)
		quest_col.add_child(b)


func show_msg(s: String) -> void:
	toast_lbl.text = s
	toast.visible = true
	toast.reset_size()
	toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 96)
	toast_until = Time.get_ticks_msec() / 1000.0 + 2.2


func advisor_open() -> bool:
	return advisor.visible


## 이야기 장면: 인물들이 한 줄씩 주고받는 말을 조언 말풍선 줄에 세움
func _queue_talk(lines: Array, first: bool = false, voice: String = "") -> void:
	var out: Array = []
	for i in lines.size(): out.append({"giver": lines[i][0], "desc": lines[i][1], "voice": voice + str(i) if voice != "" else ""})
	advisor_queue = out + advisor_queue if first else advisor_queue + out


## 새 장이 열릴 때 화면 가운데 잠깐 뜨는 나무 판
var chapter_card: Control


func _chapter_card(title: String) -> void:
	if chapter_card != null and is_instance_valid(chapter_card): chapter_card.queue_free()
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", K.box2("plate_dark", 20, 14, 20, 14, 56, 18, 56, 22))
	p.add_child(K.label(title, 46, Color.WHITE))
	cc.add_child(p)
	fx_layer.add_child(cc)
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	chapter_card = cc
	cc.modulate.a = 0.0
	Snd.play("levelup", -6.0)
	# 한 프레임에 많아야 0.05초씩만 흐르게: 섬을 불러오느라 화면이 멈춰도 카드가 그냥 지나가지 않음
	var t := 0.0
	while t < 2.65:
		await get_tree().process_frame
		if not is_instance_valid(cc) or not cc.is_inside_tree(): return
		t += minf(get_process_delta_time(), 0.05)
		cc.modulate.a = clampf(t / 0.35, 0.0, 1.0) if t < 2.25 else clampf((2.65 - t) / 0.4, 0.0, 1.0)
	cc.queue_free()
	if dialog_layer.get_child_count() == 0: next_advisor()


func next_advisor() -> void:
	Snd.hush()
	if advisor_queue.is_empty():
		advisor.visible = false
		return
	var q: Dictionary = advisor_queue.pop_front()
	if q.has("ending"):
		advisor.visible = false
		ending_dialog(str(q["ending"]))
		return
	if q.has("chapter") and not q.has("id"):
		advisor.visible = false
		if dialog_layer.get_child_count() > 0:      # 창이 떠 있으면 닫힌 뒤에 보여 줌
			advisor_queue.push_front(q)
			return
		_chapter_card(str(q["chapter"]))
		return
	var g: Dictionary = Data.givers.get(q["giver"], {})
	adv_name.text = g.get("name", "오로라")
	if adv_portrait != null and adv_portrait.has_meta("portrait"):
		var fp := "res://assets/sprites2d/faces/%s.png" % str(PORTRAITS.get(str(q["giver"]), "girl"))
		if ResourceLoader.exists(fp):
			adv_portrait.texture = load(fp)
	adv_title.text = q.get("title", "")
	adv_title.visible = adv_title.text != ""
	adv_text.text = K.kr(q["desc"])
	Snd.say(str(q["voice"]) if q.has("voice") else (str(q["id"]) + "_d" if q.has("id") else ""))
	var was := advisor.visible
	advisor.visible = true
	if not was:
		K.pop_in(advisor, 0.8)


# ---------------------------------------------------------------- 섬에서 탭
## 선착장을 열 때: 하고 있는 퀘스트가 보내라는 섬과 자원을 미리 골라 둠
func _ship_quest() -> void:
	for qid in Game.active_quests:
		var q: Dictionary = Data.quest_by_id.get(qid, {})
		if q.is_empty() or not Game.quest_here(q): continue
		for i in q["steps"].size():
			var s: Dictionary = q["steps"][i]
			if s["type"] == "send" and Game.step_progress(q, i) < int(s["count"]):
				if s.has("to"): _ship_to = str(s["to"])
				_ship_res = str(s["target"]); return


func on_building_tap(b: Dictionary) -> void:
	if b["type"] == "zeppelin_harbor": _ship_quest()
	if b["state"] == "ready":
		Game.collect(b)
	elif Game.tax_ready(b):
		Game.collect_tax(b)
	else:
		building_dialog(b)


func on_obstacle_tap(o: Dictionary) -> void:
	var d := Game.odef(o)
	if (o["type"] == "raft" and Game.island_open("marble_fjord")) or (o["type"] == "leaf_ship" and Data.island != "marble_fjord"):      # 타고 온 배: 다른 섬으로
		island_dialog()
		return
	if not Game.is_unlocked(int(o["x"]), int(o["y"])):
		expansion_dialog(Game.territory_at(int(o["x"]), int(o["y"])))
		return
	if d["walk"]: return
	if not d["implemented"]:
		not_impl("%s 치우기" % d["name"])
		return
	if d["cost"].is_empty() and int(d["workers"]) <= 1:
		Game.work_obstacle(o)
		return
	var first := not bool(o.get("done1", false))
	var rw: Dictionary = d["firstReward"] if (first and not d["firstReward"].is_empty()) else d["reward"]
	var body := _window(str(d["name"]), CARD_W * 1.25 + 40)
	var pic := Spr.obstacle(str(o["type"]), int(o.get("uid", 0)))
	var cost := _pairs(Game._first_cost(o, d))
	cost.append(["workers", int(d["workers"])])
	var ob := _btn(str(d["action"]), Game.obstacle_block(o), "teal", _seq(func(): Game.work_obstacle(o), close_dialog), 22)
	_tag(ob, ["clear:" + str(o["type"])], Game.obstacle_block(o) == "")
	body.add_child(_card(CARD_W * 1.25, float(Game._first_time(o, d)), _pic(pic) if pic != null else null, cost, _pairs(rw), ob))


# ---------------------------------------------------------------- 창 공통
## 가운데 창을 열고 내용 상자(VBox)를 돌려줌
var _title_lsp: Control      # 제목 왼쪽 빈자리 (뒤로 가는 화살표가 들어감)
func open_dialog(title: String, width_frac: float = 0.56, blue: bool = false, max_h: float = 0.66) -> VBoxContainer:
	_clear_dialog()
	Snd.play("open", -5.0)
	var vs := root.get_viewport().get_visible_rect().size
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.45)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dialog_layer.add_child(dim)
	dim.self_modulate.a = 0.0
	dim.create_tween().tween_property(dim, "self_modulate:a", 1.0, 0.15)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.gui_input.connect(func(e): _click(e, close_dialog))
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.add_child(cc)
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var w: float = clamp(vs.x * width_frac, 420.0, vs.x - 40.0)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", K.blue_panel() if blue else K.parchment())
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.custom_minimum_size = Vector2(w, 0)
	var v := K.vbox(8)
	var trow := K.hbox(0)
	var lsp := Control.new(); lsp.custom_minimum_size = Vector2(54, 0)
	trow.add_child(lsp)
	var bn := K.banner(title, 26)
	bn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	trow.add_child(bn)
	var rsp0 := Control.new(); rsp0.custom_minimum_size = Vector2(54, 54)
	trow.add_child(rsp0)
	v.add_child(trow)
	_title_lsp = lsp
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	sc.custom_minimum_size = Vector2(w - 52, 60)
	var body := K.vbox(12)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	v.add_child(sc)
	K.touch_scroll(sc)
	var bar := Panel.new()   # 더 있다는 표시 (누르는 것 아님)
	bar.add_theme_stylebox_override("panel", K.box(Color8(150, 104, 52, 150), Color.TRANSPARENT, 3, 0, 0))
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.top_level = false
	dim.add_child(bar)
	var place_bar := func():
		var full := body.size.y
		bar.visible = full > sc.size.y + 6.0
		if bar.visible:
			var gr := sc.get_global_rect()
			var hh := gr.size.y * sc.size.y / full
			bar.size = Vector2(6, hh)
			bar.global_position = Vector2(gr.end.x + 7.0, gr.position.y + (gr.size.y - hh) * sc.scroll_vertical / maxf(1.0, full - sc.size.y))
	get_tree().process_frame.connect(place_bar)
	bar.tree_exiting.connect(func(): get_tree().process_frame.disconnect(place_bar))
	panel.add_child(v)
	cc.add_child(panel)
	_fit(sc, body, vs.y * max_h)
	K.pop_in(panel)
	return body


func _fit(sc: ScrollContainer, body: Control, max_h: float) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	if is_instance_valid(sc) and is_instance_valid(body):
		sc.custom_minimum_size.y = min(body.get_combined_minimum_size().y + 2, max_h)


var _talk_dialog := false      # 퀘스트 창이 말하는 중 (창이 사라지면 바로 멈춤)
func _clear_dialog() -> void:
	if _talk_dialog:
		_talk_dialog = false
		Snd.hush()
	for c in dialog_layer.get_children():
		c.queue_free()
		dialog_layer.remove_child(c)


func close_dialog() -> void:
	if dialog_layer.get_child_count() > 0:
		Snd.play("close", -6.0)
		_closed_ms = Time.get_ticks_msec()
	_clear_dialog()
	if not advisor.visible and not advisor_queue.is_empty():
		next_advisor()


func _section(t: String) -> Label:
	return K.label(t, 22, K.GOLD)


## 막힌 이유가 있으면 회색 버튼 + 이유, 없으면 누를 수 있는 버튼
## 막혀 있으면 회색 버튼. 까닭은 눌렀을 때만 알림으로 (창에 설명 글을 늘어놓지 않음)
func _action(t: String, block: String, kind: String, cb: Callable, size: int = 20) -> Control:
	if block == "":
		return K.button(t, kind, size, cb)
	return K.button(t, "gray", size, func(): show_msg(block))


# ---------------------------------------------------------------- 건물 창
# ---------------------------------------------------------------- 건물 창 (원작 배치 그대로)
# 수치는 원작 스크린샷(1080 높이)에서 잰 값 × S. 카드 그림(card_deal 330×214)은 비율 그대로 깔고
# 그 위 정해진 칸(왼쪽 칸 29%, 비용 띠 0~10%, 수입 띠 34~43%, 아래 버튼 칸 65~100%)에 내용을 얹음
const S := 720.0 / 1080.0
const CARD_W := 555.0 * S
const CARD_H := CARD_W * 214.0 / 330.0
const CREAM_TXT := Color8(255, 248, 232)
const GOLD_HEAD := Color8(240, 196, 96)


## 글자 크기를 원작 그대로 (작은 글씨 단계 올림 없이)
func _t(t: String, size: int, color: Color = K.INK) -> Label:
	var l := K.label(t, size, color)
	l.add_theme_font_size_override("font_size", size)
	if color.get_luminance() > 0.5:
		l.add_theme_constant_override("outline_size", max(3, int(size / 6.0)))
	return l


func _place(parent: Control, c: Control, pos: Vector2, sz: Vector2 = Vector2.ZERO) -> Control:
	parent.add_child(c)
	c.position = pos
	if sz != Vector2.ZERO:
		c.size = sz
		c.custom_minimum_size = sz
	return c


## 아이콘+숫자 한 칸
func _item(key: String, n: int, size: int = 21, color: Color = CREAM_TXT) -> HBoxContainer:
	var h := K.hbox(4)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ic := K.icon_for(key)
	var txt := Data.fmt_num(n)
	if ic == "" and Data.res_by_id.has(key):
		txt = str(Data.res_by_id[key]["name"]) + " " + txt
	if ic != "":
		var r := K.icon(ic, int(size * 1.3))
		r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(r)
	var l := _t(txt, size, color)
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(l)
	return h


const SHORT_TXT := Color8(255, 138, 112)   # 모자란 값은 숫자만 붉게


func _short(key: String, n: int) -> bool:
	return Game.free_workers() < n if key == "workers" else not Game.missing({key: n}).is_empty()


## 2열 격자 (원작: 비용·수입 칸 안에 두 개씩)
func _item_grid(items: Array, cols: int, size: int = 21, is_cost: bool = false) -> GridContainer:
	var g := GridContainer.new()
	g.columns = clampi(items.size(), 1, cols)
	g.add_theme_constant_override("h_separation", 14 if cols == 3 else 26)
	g.add_theme_constant_override("v_separation", 0)
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for it in items:
		g.add_child(_item(str(it[0]), int(it[1]), size, SHORT_TXT if is_cost and _short(str(it[0]), int(it[1])) else CREAM_TXT))
	return g


## 원작풍 창: 양피지 바탕 + 위 가운데 작은 제목 + 오른쪽 위 둥근 X
func _window(title: String, w: float, move_cb: Callable = Callable()) -> VBoxContainer:
	_clear_dialog()
	Snd.play("open", -5.0)
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.35)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dialog_layer.add_child(dim)
	dim.self_modulate.a = 0.0
	dim.create_tween().tween_property(dim, "self_modulate:a", 1.0, 0.15)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.gui_input.connect(func(e): _click(e, close_dialog))
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.add_child(cc)
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", K.parchment())
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.custom_minimum_size = Vector2(w, 0)
	var v := K.vbox(10)
	var trow := K.hbox(0)
	const SIDE := 104.0
	var left := Control.new(); left.custom_minimum_size = Vector2(SIDE, 52)
	if move_cb.is_valid():
		var mb := K.button("옮기기", "teal", 16, move_cb)
		mb.custom_minimum_size = Vector2(SIDE, 48)
		_place(left, mb, Vector2(0, 2), Vector2(SIDE, 48))
	trow.add_child(left)
	var tl := _t(title, 26, K.INK)
	tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	trow.add_child(tl)
	var rsp := Control.new(); rsp.custom_minimum_size = Vector2(SIDE, 52)
	trow.add_child(rsp)
	v.add_child(trow)
	var body := K.vbox(10)
	v.add_child(body)
	panel.add_child(v)
	cc.add_child(panel)
	_fit_scale(panel)
	K.pop_in(panel)
	return body


## 화면보다 크면 비율 그대로 줄임 (늘리거나 찌그러뜨리지 않음)
func _fit_scale(panel: Control) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	if not is_instance_valid(panel):
		return
	var host := panel.get_parent() as Control
	host.grow_vertical = Control.GROW_DIRECTION_BOTH
	host.grow_horizontal = Control.GROW_DIRECTION_BOTH
	var full: Vector2 = (host.get_parent() as Control).size
	var need := panel.get_combined_minimum_size()
	var k: float = minf(1.0, minf((full.x - 40.0) / need.x, (full.y - 36.0) / need.y))
	if k < 1.0:
		host.pivot_offset = host.size / 2.0
		host.scale = Vector2(k, k)


## 정해진 칸 한가운데에 놓기 (내용 크기가 얼마든)
func _mid(parent: Control, c: Control, r: Rect2) -> void:
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cc.use_top_left = false
	_place(parent, cc, r.position, r.size)
	cc.add_child(c)


## 화면에 놓기 전에 어림하는 폭 (글자 폭은 글꼴로 직접 잼)
func _item_w(key: String, n: int, size: int) -> float:
	var t := Data.fmt_num(n)
	if K.icon_for(key) == "" and Data.res_by_id.has(key):
		t = str(Data.res_by_id[key]["name"]) + " " + t
	return K.face(t).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + (size * 1.3 + 4.0 if K.icon_for(key) != "" else 0.0)


## 카드 하나 (원작 거래·업그레이드 카드 공통 틀)
func _card(w: float, time_s: float, pic: Control, cost: Array, gain: Array, btn: Control, extra: Control = null) -> Control:
	var h := w * 214.0 / 330.0
	var c := Control.new()
	c.custom_minimum_size = Vector2(w, h)
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	var bg := TextureRect.new()
	bg.texture = Spr.tex("ui2/card_deal")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_SCALE   # 카드 크기를 그림 비율 그대로 잡았으므로 찌그러지지 않음
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_place(c, bg, Vector2.ZERO, Vector2(w, h))
	var px := w / 330.0
	var lw := 105.0 * px
	var rx := 107.0 * px
	var rw := 220.0 * px
	var fs: int = int(round(w / 18.0))   # 카드 폭에 맞춘 글자 크기 (원작 비율)
	# 왼쪽 칸: 위에 모래시계 + 시간, 아래 큰 그림. 둘 다 칸 가운데
	var tr := K.hbox(5)
	tr.alignment = BoxContainer.ALIGNMENT_CENTER
	tr.add_child(K.icon("hourglass", int(fs * 1.25)))
	var tl := _t(Data.fmt_time(time_s), fs if Data.fmt_time(time_s).length() <= 5 else int(fs * 0.85), CREAM_TXT)
	tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	tr.add_child(tl)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mid(c, tr, Rect2(0, 8.0 * px, lw, 30.0 * px))
	if pic != null:
		var ps := Vector2(80.0 * px, 92.0 * px)
		_place(c, pic, Vector2((lw - ps.x) / 2.0, 48.0 * px), ps)
	var no_gain: bool = gain.is_empty() and extra == null
	if no_gain:
		var at := AtlasTexture.new()   # 카드의 띠 없는 부분(위쪽)으로 덮어 이음새가 없게
		at.atlas = bg.texture
		at.region = Rect2(0, 28, 330, 38)
		var cover := TextureRect.new()
		cover.texture = at
		cover.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		cover.stretch_mode = TextureRect.STRETCH_SCALE
		cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_place(bg, cover, Vector2(0, h * 67.0 / 214.0), Vector2(w, h * 38.0 / 214.0))
	for hd in [["비용", 4.0, 20.0], ["수입" if extra == null else "효과", 79.0, 22.0]]:
		if hd[1] > 10.0 and no_gain:
			continue
		_mid(c, _t(hd[0], fs - 3, GOLD_HEAD), Rect2(rx, float(hd[1]) * px + 1.5, rw, float(hd[2]) * px))
	var cells: Array = [[cost, 25.0, 128.0 if no_gain else 54.0]]
	if not gain.is_empty():
		cells.append([gain, 102.0, 51.0])
	for gd in cells:   # 칸 한가운데. 두 줄이라 넘치면 글자를 조금 줄임
		var items: Array = gd[0]
		var gs := fs
		var cols := 2 if items.size() != 3 else 3
		var rows := ceili(items.size() / float(cols))
		while gs > 13:
			var tw := 0.0
			for it in items:
				tw = maxf(tw, _item_w(str(it[0]), int(it[1]), gs))
			if rows * gs * 1.35 + 2.0 <= float(gd[2]) * px and tw * mini(cols, items.size()) + 14.0 * cols <= rw:
				break
			gs -= 1
		_mid(c, _item_grid(items, cols, gs, gd[1] == 25.0), Rect2(rx, float(gd[1]) * px, rw, float(gd[2]) * px))
	if extra != null:
		_mid(c, extra, Rect2(rx, 102.0 * px, rw, 51.0 * px))
	# 아래 칸 (155~213) 한가운데 버튼
	var bs := Vector2(w * 0.67, maxf(48.0, h * 0.2))
	if not btn is HBoxContainer:
		btn.custom_minimum_size = bs
	_mid(c, btn, Rect2(0, 155.0 * px, w, 57.0 * px))
	return c


func _btn(t: String, block: String, kind: String, cb: Callable, size: int) -> Button:
	if block != "":
		return K.button(t, "gray", size, func(): show_msg(block))
	return K.button(t, kind, size, cb)


func _pic(tex: Texture2D) -> TextureRect:
	var r := TextureRect.new()
	r.texture = tex
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


func _pairs(r: Dictionary) -> Array:
	var out: Array = []
	for k in r.keys():
		out.append([str(k), int(r[k])])
	return out


## 일하는 중인 건물: 무엇을 얼마나 만드는지, 얼마나 남았는지만
func _progress_dialog(b: Dictionary) -> void:
	var d := Game.bdef(b)
	var lv := int(b["level"])
	var w := CARD_W * 1.35 + 40
	var body := _window("%s%s" % [d["name"], ("  레벨 %d" % lv) if lv > 0 else ""], w, _seq(close_dialog, func(): island.start_move(b)))
	var what := ""
	var tex: Texture2D = null
	var gain: Array = []
	if b["state"] == "deal":
		var dl := Game.current_deal(b)
		gain = _pairs(dl.get("reward", {}))
		tex = Spr.tex("items/crop_" + str(dl.get("id", "")))
		if tex != null:
			what = "%s 키우는 중" % dl["name"]
		else:
			for g in gain:
				if str(g[0]) != "xp":
					tex = Spr.tex("ui/icon_" + K.icon_for(str(g[0])))
					what = "%s %s 중" % [{"gold": "금화"}.get(str(g[0]), str(Data.res_by_id[g[0]]["name"])), "버는" if g[0] == "gold" else "만드는"]
					break
	elif b["state"] == "construct":
		what = "짓는 중"; tex = Spr.building(b["type"], 1); gain = _pairs(d["levels"][0]["reward"])
	else:
		what = "레벨 %d로 올리는 중" % (lv + 1); tex = Spr.building(b["type"], lv + 1); gain = _pairs(d["levels"][lv]["reward"])
	var row := K.hbox(22)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	var pc := Panel.new()
	pc.add_theme_stylebox_override("panel", K.box2("card_wood", 22, 22, 22, 22, 0, 0, 0, 0))
	pc.custom_minimum_size = Vector2(132, 132)
	if tex != null:
		_place(pc, _pic(tex), Vector2(14, 14), Vector2(104, 104))
	row.add_child(pc)
	var v := K.vbox(10)
	v.custom_minimum_size = Vector2(w - 230, 0)
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.add_child(_t(what, 26, K.INK))
	var g := K.hbox(20)
	for it in gain:
		g.add_child(_item(str(it[0]), int(it[1]), 24, K.INK))
	v.add_child(g)
	row.add_child(v)
	body.add_child(row)
	var bar := Control.new()
	bar.custom_minimum_size = Vector2(w - 40, 46)
	bar.draw.connect(func():
		var r := Rect2(Vector2(2, 2), bar.size - Vector2(4, 4))
		K.draw_wood(bar, r, 12)
		var wait: bool = Game.is_waiting(b)
		var p := 0.0 if wait else clampf((Game.clock - float(b["jobStart"])) / maxf(0.001, float(b["jobEnd"]) - float(b["jobStart"])), 0.0, 1.0)
		if p > 0.0:
			K.draw_fill(bar, Rect2(r.position + Vector2(6, 6), Vector2(maxf(r.size.y - 12, (r.size.x - 12) * p), r.size.y - 12)), Color8(122, 186, 62))
		K.draw_num(bar, "일꾼이 가는 중" if wait else "%s 남음" % Data.fmt_time(float(b["jobEnd"]) - Game.clock), bar.size / 2.0, 22))
	body.add_child(bar)
	var tm := Timer.new()
	tm.wait_time = 0.2
	tm.autostart = true
	tm.timeout.connect(func():
		if b["state"] in ["construct", "upgrade", "deal"]:
			bar.queue_redraw()
		else:
			close_dialog())
	bar.add_child(tm)


func building_dialog(b: Dictionary) -> void:
	if b["state"] in ["construct", "upgrade", "deal"]:
		_progress_dialog(b)
		return
	var d := Game.bdef(b)
	var lv := int(b["level"])
	var has_deals: bool = d["deals"].size() > 0 and lv >= 1
	var port: bool = d["id"] == "zeppelin_harbor" and lv >= 1
	var w := (CARD_W * 2 + 24 * S + 40) if has_deals or port else (CARD_W * 1.25 + 40)
	var title := "%s%s" % [d["name"], ("  레벨 %d" % lv) if lv > 0 and d["levels"].size() > 1 else ""]
	var body := _window(title, w, _seq(close_dialog, func(): island.start_move(b)))
	# 효과 줄 (주민·용량·행복·세금)
	var info := K.hbox(26)
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	if lv >= 1:
		var l: Dictionary = d["levels"][lv - 1]
		if int(d["levels"][0]["villagers"]) > 0: info.add_child(_item("villagers", int(d["levels"][0]["villagers"]), 22, K.INK))
		if int(l["capacity"]) > 0: info.add_child(_t("저장 용량 %d" % int(l["capacity"]), 22, K.INK))
		if int(l["happiness"]) > 0: info.add_child(_item("happiness", int(l["happiness"]), 22, K.INK))
		if d["tax"].size() > 0:
			var t: Dictionary = d["tax"][lv - 1]
			for k in t["reward"].keys():
				info.add_child(_item(str(k), int(t["reward"][k]), 22, K.INK))
			var left_s := float(b["taxAt"]) - Game.clock   # 다음 세금까지 남은 시간
			info.add_child(K.chip("hourglass", Data.fmt_time(left_s if b["state"] == "idle" and left_s >= 1.0 else float(t["time"])), 20, K.INK))
	if info.get_child_count() > 0:
		body.add_child(info)
	if d["category"] == "decor":
		var rc := CenterContainer.new()
		rc.add_child(_small("치우기", "orange", _seq(close_dialog, func(): Game.remove_decor(b))))
		body.add_child(rc)
	if port:
		_harbor_panel(body, b)
		if lv < d["levels"].size():
			body.add_child(_upgrade_band(b, d, lv, w))
	elif has_deals:
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation", int(24 * S))
		grid.add_theme_constant_override("v_separation", 8)   # 이름이 위 카드보다 자기 카드에 가깝게
		for deal in d["deals"]:
			grid.add_child(_deal_card(b, deal))
		var gc := CenterContainer.new()
		gc.add_child(grid)
		body.add_child(gc)
		if lv < d["levels"].size():
			body.add_child(_upgrade_band(b, d, lv, w))
	elif lv >= 1 and lv < d["levels"].size():
		var cc := CenterContainer.new()
		cc.add_child(_upgrade_card(b, d, lv, CARD_W * 1.25))
		body.add_child(cc)


## 비행선 선착장: 자원과 양을 고르고 보냄. 떠 있는 비행선은 남은 시간 표시
var _ship_res := "food"
var _ship_to := ""
var _ship_n := 200


func _harbor_panel(body: VBoxContainer, b: Dictionary) -> void:
	var dest: Array = Data.islands.filter(func(e): return str(e["id"]) != Data.island and Game.island_open(str(e["id"])))
	if dest.is_empty():
		var nl := _t("아직 보낼 수 있는 섬이 없어요", 22, K.INK)
		nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(nl)
		return
	var to: Dictionary = dest[0]
	for e in dest:
		if str(e["id"]) == _ship_to: to = e
	if dest.size() > 1:      # 섬이 셋부터는 어디로 보낼지 고름
		var dr := K.hbox(12)
		dr.alignment = BoxContainer.ALIGNMENT_CENTER
		for e in dest:
			var db := K.button(str(e["name"]), "teal" if e == to else "gray", 21, func(): _ship_to = str(e["id"]); building_dialog(b))
			db.custom_minimum_size = Vector2(200, 48)
			if e != to: _tag(db, ["shipto:" + str(e["id"])], false)
			dr.add_child(db)
		body.add_child(dr)
	var ships := K.hbox(30)
	ships.alignment = BoxContainer.ALIGNMENT_CENTER
	for i in Game.free_ships(b):
		ships.add_child(_t("비행선 쉬는 중", 21, K.INK))
	for s in Game.shipments:
		if int(s["b"]) == int(b["uid"]) and Game.clock < float(s["at"]):
			var h := K.hbox(10)
			h.add_child(_item(str(s["res"]), int(s["n"]), 21, K.INK))
			h.add_child(K.chip("hourglass", Data.fmt_time(float(s["at"]) - Game.clock), 21, K.INK))
			ships.add_child(h)
	body.add_child(ships)
	var again := func(): building_dialog(b)
	var rr := K.hbox(14)
	rr.alignment = BoxContainer.ALIGNMENT_CENTER
	for r in Game.SHIP_TIME.keys():
		if not Game.res_open(r): continue
		var rb := K.square(Spr.tex("ui/icon_" + K.icon_for(r)), 78, func(): _ship_res = r; again.call())
		if r != _ship_res: _tag(rb, ["shipres:" + str(r)], false)
		var v := K.vbox(2)
		var cc := CenterContainer.new()
		cc.add_child(rb)
		v.add_child(cc)
		var al := _t(Data.fmt_num(Game.amount(r)), 20, K.INK)
		al.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(al)
		if r != _ship_res: v.modulate = Color(1, 1, 1, 0.55)
		rr.add_child(v)
	body.add_child(rr)
	var nr := K.hbox(12)
	nr.alignment = BoxContainer.ALIGNMENT_CENTER
	for n in Game.SHIP_AMOUNTS:
		var nb := K.button(str(n), "orange" if n == _ship_n else "gray", 22, func(): _ship_n = n; again.call())
		nb.custom_minimum_size = Vector2(104, 52)
		nr.add_child(nb)
	body.add_child(nr)
	var gr := K.hbox(22)
	gr.alignment = BoxContainer.ALIGNMENT_CENTER
	gr.add_child(K.chip("hourglass", Data.fmt_time(_ship_n * float(Game.SHIP_TIME[_ship_res])), 24, K.INK))
	var sb := _btn("%s으로 보내기" % to["name"], Game.ship_block(b, str(to["id"]), _ship_res, _ship_n), "green", _seq(func(): Game.send_ship(b, str(to["id"]), _ship_res, _ship_n), close_dialog), 22)
	sb.custom_minimum_size = Vector2(270, 56)
	_tag(sb, ["shipgo"], false)
	gr.add_child(sb)
	body.add_child(gr)


func _deal_card(b: Dictionary, deal: Dictionary) -> Control:
	var block := Game.deal_block(b, deal)
	var v := K.vbox(0)
	var tt := _t(str(deal["name"]), 21, K.INK)
	tt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(tt)
	var tex: Texture2D = Spr.tex("items/crop_" + str(deal.get("id", "")))
	if tex == null:
		for k in deal["reward"].keys():
			if str(k) != "xp":
				tex = Spr.tex("ui/icon_" + K.icon_for(str(k)))
				break
	var cost := _pairs(deal["cost"])
	cost.append(["workers", int(deal["workers"])])
	var btn := _btn("시작", block, "teal", _seq(func(): Game.start_deal(b, deal), close_dialog), 22)
	var tags := ["deal:%s:%s" % [b["type"], deal["id"]]]
	if block == "": tags.append("deal:%s" % b["type"])
	_tag(btn, tags, block == "")
	var card := _card(CARD_W, float(deal["time"]), _pic(tex) if tex != null else null, cost, _pairs(deal["reward"]), btn)
	_whole(card, btn)
	v.add_child(card)
	return v


## 카드 어디를 눌러도 안의 버튼을 누른 것과 같게. 눌린 느낌도 카드 전체로
func _whole(card: Control, btn: Button) -> void:
	var o := Button.new()
	o.flat = true
	o.focus_mode = Control.FOCUS_NONE
	o.mouse_filter = btn.mouse_filter
	for st in ["normal", "hover", "pressed", "focus"]: o.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	card.add_child(o)
	o.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sc := func(v: float) -> void:
		card.pivot_offset = card.size / 2.0
		card.create_tween().tween_property(card, "scale", Vector2(v, v), 0.08)
	o.button_down.connect(func(): sc.call(0.96))
	o.button_up.connect(func(): sc.call(1.0))
	o.pressed.connect(func(): btn.pressed.emit())


func _upgrade_card(b: Dictionary, d: Dictionary, lv: int, w: float) -> Control:
	var l2: Dictionary = d["levels"][lv]
	var cost := _pairs(l2["cost"])
	cost.append(["workers", int(l2["workers"])])
	var gain := _pairs(l2["reward"])
	var extra: Control = null
	if int(l2["capacity"]) > 0:
		extra = _t("용량 %d" % int(l2["capacity"]), int(round(w / 18.0)), CREAM_TXT)
		gain = []
	if d["id"] == "main":      # 본관을 올리면 새로 지을 수 있는 건물
		var nw: Array = Data.buildings.filter(func(e): return Game.req_main(e) == lv + 1 and e["buildable"] and Game.island_has(e)).map(func(e): return str(e["name"]))
		if not nw.is_empty():
			extra = _t(K.kr(", ".join(nw)), 21 if nw.size() < 3 else 17, CREAM_TXT)
			extra.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			extra.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			extra.custom_minimum_size.x = w * 0.6
			gain = []
	var pic := _pic(Spr.tex("ui/s_up"))
	var btn := _btn("레벨 %d로" % (lv + 1), Game.upgrade_block(b), "teal", _seq(func(): Game.upgrade(b), close_dialog), 22)
	_tag(btn, ["upgrade:%s:%d" % [b["type"], lv + 1]], Game.upgrade_block(b) == "")
	return _card(w, float(l2["time"]), pic, cost, gain, btn, extra)


## 거래 건물 아래 빨간 띠 (원작: 왼쪽 건물 그림 + 설명 + 오른쪽 주황 버튼)
func _upgrade_band(b: Dictionary, d: Dictionary, lv: int, w: float) -> Control:
	var l2: Dictionary = d["levels"][lv]
	var v := K.vbox(0)
	var gap := Control.new(); gap.custom_minimum_size = Vector2(0, 22 * S)   # 건물 그림이 띠 위로 나오는 자리
	v.add_child(gap)
	var bw := CARD_W * 2 + 24 * S
	var bh := 135.0 * S
	var band := Control.new()
	band.custom_minimum_size = Vector2(bw, bh)
	var bg := Panel.new()
	bg.add_theme_stylebox_override("panel", K.box2("card_wood", 22, 22, 22, 22, 0, 0, 0, 0))
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_place(band, bg, Vector2.ZERO, Vector2(bw, bh))
	var bt: Texture2D = Spr.building(d["id"], lv + 1)
	if bt != null:
		_place(band, _pic(bt), Vector2(14.0, -40 * S), Vector2(170.0 * S, bh + 30 * S))   # 원작처럼 띠 위로 살짝 튀어나옴
	var ub := Game.upgrade_block(b)
	var mid := K.vbox(2)
	mid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var r1 := K.hbox(14 if l2["cost"].size() < 3 else 10)
	for it in _pairs(l2["cost"]):
		r1.add_child(_item(it[0], it[1], 22, SHORT_TXT if _short(it[0], it[1]) else CREAM_TXT))
	var tc := K.hbox(5)
	tc.add_child(K.icon("hourglass", 28)); tc.add_child(_t(Data.fmt_time(l2["time"]), 22, CREAM_TXT))
	r1.add_child(tc)
	r1.add_child(_item("workers", int(l2["workers"]), 22, SHORT_TXT if _short("workers", int(l2["workers"])) else CREAM_TXT))
	mid.add_child(r1)
	var bs := Vector2(164.0, 54.0)
	var bx := bw - bs.x - (bh - bs.y) / 2.0   # 오른쪽 여백 = 위아래 여백
	_mid(band, mid, Rect2(14.0 + 170.0 * S, 0, bx - 14.0 - 170.0 * S, bh))
	var btn := _btn("레벨 %d로" % (lv + 1), ub, "orange", _seq(func(): Game.upgrade(b), close_dialog), 24)
	_tag(btn, ["upgrade:%s:%d" % [b["type"], lv + 1]], ub == "")
	_place(band, btn, Vector2(bx, (bh - bs.y) / 2.0), bs)
	v.add_child(band)
	return v


# ---------------------------------------------------------------- 상점 (원작처럼 아래쪽 카드 패널)
const STORE_TABS := [["house", "house"], ["production", "production"], ["trade", "trade"], ["social", "social"],
	["storage", "storage"], ["decor", "decor"]]


func open_store(tab: String) -> void:
	close_dialog()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.25)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dialog_layer.add_child(dim)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.gui_input.connect(func(e): _click(e, close_dialog))
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", K.parchment())
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	var v := K.vbox(8)
	var top := K.hbox(6)
	var tsc := ScrollContainer.new()
	tsc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	tsc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tsc.custom_minimum_size = Vector2(0, 62)
	var tabs := K.hbox(2)
	for t in STORE_TABS:
		var id: String = t[0]
		var tb := K.tab(t[1], id == tab, func(): open_store(id))
		if id != tab: _tag(tb, ["tab:" + id], false)
		tabs.add_child(tb)
	tsc.add_child(tabs)
	top.add_child(tsc)
	v.add_child(top)
	var sc := ScrollContainer.new()
	sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	K.touch_scroll(sc)
	sc.custom_minimum_size = Vector2(0, 312)
	var cards := K.hbox(14)
	cards.alignment = BoxContainer.ALIGNMENT_CENTER
	cards.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var list: Array = []
	for d in Data.buildings:
		if d["category"] == tab and d["buildable"] and Game.island_has(d):
			list.append(d)
	if list.size() > 1:   # 몇 픽셀 차이로 끝 카드가 잘리면 사이를 좁혀 다 보이게
		var room := (root.get_viewport().get_visible_rect().size.x - 72.0 - 238.0 * list.size()) / (list.size() - 1)
		if room >= 4.0:
			cards.add_theme_constant_override("separation", int(minf(14.0, room)))
	for d in list:
		cards.add_child(_store_card(d))
	sc.add_child(cards)
	v.add_child(sc)
	panel.add_child(v)
	dim.add_child(panel)
	panel.anchor_left = 0; panel.anchor_right = 1; panel.anchor_top = 1; panel.anchor_bottom = 1
	panel.offset_left = 10; panel.offset_right = -10; panel.offset_bottom = -8
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	panel.offset_top = -410
	K.slide_up(panel)


func _store_card(d: Dictionary) -> Control:
	var block := Game.build_block(d)
	if not d["implemented"]:
		block = "준비 중이에요"
	var l: Dictionary = d["levels"][0]
	const CW := 238.0
	const CH := 304.0
	const LOW := 73.0   # 그림의 아래 회색 칸 높이
	var p := Panel.new()
	p.add_theme_stylebox_override("panel", K.box2("store_card", 24, 24, 24, 84, 0, 0, 0, 0))
	p.custom_minimum_size = Vector2(CW, CH)
	p.mouse_filter = Control.MOUSE_FILTER_STOP
	_tag(p, ["build:" + str(d["id"])], false)
	_mid(p, K.label(d["name"], 22, K.INK_DARK), Rect2(0, 8, CW, 32))
	var mc := Game.max_count(d)
	var full: bool = mc >= 0 and Game.owned(d["id"]) >= mc
	var pt := Spr.building(d["id"], 1)
	if pt != null:
		var pic := _pic(pt)
		_place(p, pic, Vector2((CW - 190.0) / 2.0, 47), Vector2(190, 141))
		if not d["implemented"]:   # 아직 못 짓는 건물은 그림자 그림으로 궁금하게
			pic.modulate = Color(0.32, 0.2, 0.12, 0.75)
	# 그림 아래 한 줄: 왼쪽 지은 수, 오른쪽 효과 (주민·행복). 하나뿐이면 가운데
	var line := K.hbox(20)
	if mc >= 0 and not full and d["implemented"]:
		var cl := K.label("%d/%d" % [Game.owned(d["id"]), mc], 22, K.SUB)
		cl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		line.add_child(cl)
	if int(l["villagers"]) > 0:
		line.add_child(K.chip("worker", "+%d" % int(l["villagers"]), 22, K.INK_DARK))
	elif int(l["happiness"]) > 0:
		line.add_child(K.chip("smile", "+%d" % int(l["happiness"]), 22, K.INK_DARK))
	_mid(p, line, Rect2(0, 191, CW, CH - LOW - 193))
	if block != "":
		p.modulate = Color(0.85, 0.85, 0.85)
	var pr := K.hbox(12)
	if not d["implemented"]:
		pr.add_child(K.tex_rect(Spr.tex("ui/s_lock"), 40, 40))
	elif Game.level < int(d["reqLevel"]):
		pr.add_child(K.chip("star", str(int(d["reqLevel"])), 24, K.INK_DARK))
	elif full:
		pr.add_child(K.label("%d/%d" % [Game.owned(d["id"]), mc], 26, K.INK_DARK))
	elif Game.happy_need(d) > 0:      # 행복 레벨이 모자라면 필요한 레벨을 붉게
		pr.add_child(K.chip("smile", "레벨 %d" % Game.happy_need(d), 24, K.RED_TXT))
	else:   # 값은 그림으로만, 모자란 것은 붉은 숫자
		var n: int = l["cost"].size()
		var cs := 26 if n < 3 else 21
		var tot := 999.0
		while cs > 15:   # 카드 양옆에 여백이 남을 때까지만 크게
			tot = 0.0
			for k in l["cost"].keys():
				var probe := _item(str(k), int(l["cost"][k]), cs)
				tot += probe.get_combined_minimum_size().x + 12.0
				probe.free()
			if tot <= 200.0: break
			cs -= 1
		for k in l["cost"].keys():
			pr.add_child(_item(str(k), int(l["cost"][k]), cs, K.RED_TXT if _short(str(k), int(l["cost"][k])) else K.INK_DARK))
	_mid(p, pr, Rect2(0, CH - LOW, CW, LOW))
	p.gui_input.connect(func(e):
		_click(e, func():
			if block != "":
				if Game.happy_need(d) > 0 and Game.level >= int(d["reqLevel"]) and not full: open_store("decor")      # 행복을 올리는 장식으로 안내
				show_msg(block)
			else:
				close_dialog()
				island.start_ghost(d)))
	return p

# ---------------------------------------------------------------- 퀘스트 (원작의 파란 창)
func quest_dialog(q: Dictionary) -> void:
	_clear_dialog()
	var quit_ := func():      # 그냥 닫아도 할 곳에 화살표는 띄워 둠 (화면은 옮기지 않음)
		close_dialog()
		_guide_quest(q, false)
	Snd.play("open", -5.0)
	var vs := root.size
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.6)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dialog_layer.add_child(dim)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var cc := CenterContainer.new()
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.add_child(cc)
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var w: float = min(vs.x - 60.0, 1020.0)
	var col := K.vbox(14)
	col.custom_minimum_size = Vector2(w, 0)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE      # 말풍선·할 일 줄 사이 빈 곳을 눌러도 닫힘
	# 위: 초상 + 이름표 / 말풍선(제목 + 설명)
	var head := K.hbox(10)
	var fc := K.vbox(-16)
	var face := _ring_portrait(150, str(q["giver"]))
	face.mouse_filter = Control.MOUSE_FILTER_STOP      # 얼굴을 누르면 다시 말함
	face.gui_input.connect(func(e): _click(e, func(): Snd.say(str(q["id"]) + "_d")))
	fc.add_child(face)
	var g: Dictionary = Data.givers.get(q["giver"], {})
	var np := PanelContainer.new()
	np.add_theme_stylebox_override("panel", K.box2("plate_dark", 20, 14, 20, 14, 14, 2, 14, 4))
	np.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var nl := K.label(str(g.get("name", "오로라")), 20, Color.WHITE)
	nl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nl.custom_minimum_size = Vector2(120, 0)
	np.add_child(nl)
	fc.add_child(np)
	head.add_child(fc)
	var bubble := PanelContainer.new()
	bubble.add_theme_stylebox_override("panel", K.speech2())
	bubble.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bubble.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var bv := K.vbox(4)
	bv.add_child(K.label(q["title"], 24, K.GOLD))
	bv.add_child(K.label(K.kr(q["desc"]), 22, K.INK_DARK, true))
	bubble.add_child(bv)
	head.add_child(bubble)
	col.add_child(head)
	# 가운데: 보상
	var rv := K.vbox(4)
	var rt := K.shadow_label("보상", 26)
	rt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	rv.add_child(rt)
	var rr := K.res_row(q["reward"], 34, Color.WHITE, true)
	rr.alignment = BoxContainer.ALIGNMENT_CENTER
	rv.add_child(rr)
	col.add_child(rv)
	# 아래: 할 일 막대
	for i in q["steps"].size():
		var s: Dictionary = q["steps"][i]
		var pr := Game.step_progress(q, i)
		var ok := pr >= int(s["count"])
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", K.box2("card_cream", 22, 22, 22, 22, 12, 7, 16, 7))
		var h := K.hbox(22)
		var slot := K.vbox(0)
		slot.custom_minimum_size = Vector2(98, 82)
		slot.alignment = BoxContainer.ALIGNMENT_CENTER
		slot.add_child(K.tex_rect(_step_tex(s), 92, 60))
		var cnt := K.label("%d/%d" % [min(pr, int(s["count"])), int(s["count"])], 19, Color8(66, 130, 40) if ok else K.INK_DARK)
		cnt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		slot.add_child(cnt)
		h.add_child(slot)
		var tl := K.label(s["text"], 22, Color8(66, 130, 40) if ok else K.INK_DARK, true)
		tl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var tm := MarginContainer.new()   # 왼쪽 그림 칸과 글자 사이 숨 쉴 틈
		tm.add_theme_constant_override("margin_left", 14)
		tm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tm.add_child(tl)
		h.add_child(tm)
		if not ok and q["implemented"]:
			var fb := K.button("찾기", "green", 20, func(): _find(s, q, i))
			fb.custom_minimum_size = Vector2(104, 52)
			fb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(fb)
		row.add_child(h)
		if not ok and q["implemented"]:      # 줄 아무 데나 눌러도 찾아감
			row.mouse_filter = Control.MOUSE_FILTER_STOP
			row.gui_input.connect(func(e): _click(e, func(): _find(s, q, i)))
		col.add_child(row)
	if not q["implemented"]:
		var cr := CenterContainer.new()
		cr.add_child(K.button("건너뛰기 (보상 없음)", "orange", 20, _seq(func(): Game.complete_quest(q, false), close_dialog)))
		col.add_child(cr)
	cc.add_child(col)
	dim.gui_input.connect(func(e): _click(e, quit_))
	K.pop_in(col)
	Snd.say(str(q["id"]) + "_d")
	_talk_dialog = true


## 금테 원 안에 초상
func _ring_portrait(size: int, giver: String) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(size, size)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var fp := "res://assets/sprites2d/faces/%s.png" % str(PORTRAITS.get(giver, "girl"))
	if ResourceLoader.exists(fp):
		var face := K.tex_rect(load(fp), size, size)
		face.custom_minimum_size = Vector2.ZERO   # 여백 안쪽에 딱 맞게 (최소 크기 때문에 밀려나지 않게)
		c.add_child(face)
		face.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var m := size * 0.085
		face.offset_left = m; face.offset_top = m; face.offset_right = -m; face.offset_bottom = -m
	var ring := K.tex_rect(load("res://assets/sprites2d/ui2/portrait_ring.png"), size, size)
	c.add_child(ring)
	ring.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return c

const MAKES := {"lumber": "lumber_mill", "stone": "quarry", "cut_stone": "stone_mill", "marble": "marble_pit", "sand": "sand_pit", "cut_marble": "marble_shop", "food": "patch", "wood": "forester"}


## 돋보기: 지금 손대야 하는 바로 그것들을 화살표로 (예: 2레벨로 올릴 퀘스트면 아직 2레벨이 아닌 건물 전부)
func _find(s: Dictionary, q: Dictionary = {}, i: int = -1) -> void:
	close_dialog()
	_g_quest = q; _g_i = i
	_g_until = Time.get_ticks_msec() / 1000.0 + 600.0
	_point(s, true)


## 길잡이가 따라가는 퀘스트: 그 할 일이 끝날 때까지 화살표를 새로 고치고, 끝나면 다음 할 일로 넘어감
var _g_quest: Dictionary = {}
var _g_i := -1
var _g_until := 0.0
var _g_t := 0.0


func _guide_quest(q: Dictionary, go: bool) -> void:
	for i in q["steps"].size():
		if Game.step_progress(q, i) < int(q["steps"][i]["count"]):
			_g_quest = q; _g_i = i
			_g_until = Time.get_ticks_msec() / 1000.0 + 600.0
			_point(q["steps"][i], go)
			return
	_guide_stop()


func _guide_stop() -> void:
	_g_quest = {}; guide = []
	island.pointers.clear()


func _guide_step(d: float) -> void:
	if _g_quest.is_empty(): return
	_g_t += d
	if _g_t < 0.5: return
	_g_t = 0.0
	if not Game.active_quests.has(_g_quest["id"]) or not Game.quest_here(_g_quest) or Time.get_ticks_msec() / 1000.0 > _g_until:
		_guide_stop(); return
	if dialog_layer.get_child_count() > 0 or not island.ghost.is_empty() or island.edit: return
	if _g_i < 0 or Game.step_progress(_g_quest, _g_i) >= int(_g_quest["steps"][_g_i]["count"]):
		_guide_quest(_g_quest, false)
	else:
		_point(_g_quest["steps"][_g_i], false)


## 할 일 하나를 가리킴. go: 화면을 옮기고 필요한 창·안내말까지 띄움 / 아니면 화살표만 조용히
func _point(s: Dictionary, go: bool) -> void:
	var r := _targets(s)
	_guide_start(r.get("step", s), r)
	var list: Array = r.get("list", [])
	if go and r.has("ship"): _ship_to = str(r["ship"][0]); _ship_res = str(r["ship"][1]); _ship_n = int(r["ship"][2])
	if list.is_empty(): island.pointers.clear()
	else: island.show_targets(list, go)
	if not go: return
	if str(r.get("msg", "")) != "": show_msg(str(r["msg"]))
	if r.has("store"): open_store(str(r["store"]))
	elif r.has("map"): island_dialog()


## 할 일 → 어디를 가리킬지. list: 섬 위 대상, store: 열 상점 탭, map: 섬 지도, msg: 안내말
func _targets(s: Dictionary) -> Dictionary:
	var kind := str(s["type"])
	if kind == "have":          # 모아 두기: 그 자원을 만드는 건물의 거래로 안내
		var res_ := str(s["target"]); var mk: String = MAKES.get(res_, "patch")
		if Game.count(mk) == 0:      # 이 섬에 없으면 그 자원이 나오는 다른 건물로 (눈 섬의 음식 = 식당·돼지 농장)
			for b in Game.buildings:
				if Game.bdef(b)["deals"].any(func(d): return d["reward"].has(res_)): mk = str(b["type"]); break
		if Game.count(mk) == 0 and not Game.island_has(Data.building_defs[mk]):      # 아직 하나도 없으면 이 섬 상점에서 살 수 있는 것
			for d in Data.buildings:
				if d["buildable"] and Game.island_has(d) and d["deals"].any(func(x): return x["reward"].has(res_)): mk = str(d["id"]); break
		var r0 := _targets({"type": "deal", "target": mk, "deal": "", "count": 1, "level": 1, "from": "", "text": ""})
		r0["step"] = {"type": "deal", "target": mk, "deal": ""}
		return r0
	var tgt := str(s["target"])
	var list: Array = []
	match kind:
		"visit":
			return {"map": tgt}
		"receive":
			for sh in Game.shipments:
				if str(sh["to"]) == Data.island:
					return {"msg": "비행선이 오는 중이에요 (%s)" % Data.fmt_time(maxf(1.0, float(sh["at"]) - Game.clock)), "list": _find_b("zeppelin_harbor", func(_b): return true)}
			var fr: String = str(s.get("fromIsland", "marble_fjord" if Data.island == Data.HOME else Data.HOME))
			return {"map": fr, "msg": "%s 선착장에서 보내야 해요" % str(Data.island_info(fr)["name"])}
		"send":
			var h := _find_pref("zeppelin_harbor", func(b): return b["state"] == "idle" and int(b["level"]) >= 1)
			if h.is_empty(): return _need("zeppelin_harbor", s)
			return {"list": h, "ship": [str(s.get("to", "marble_fjord" if Data.island == Data.HOME else Data.HOME)), tgt, _ship_n]}
		"build":
			return _need(tgt, s)
		"clear", "gather":
			list = _find_obs(tgt.split("|"))
		"chicken":
			list = _find_obs(["murlod"])
			if list.is_empty() and Game.count("chicken_lair") == 0: return _need("chicken_lair", s)
		"expand":
			return _to_land(tgt)
		"upgrade":
			list = _find_b(tgt, func(b): return int(b["level"]) < int(s["level"]) and b["state"] == "idle")
			if list.is_empty(): list = _find_b(tgt, func(b): return int(b["level"]) < int(s["level"]))
			if list.is_empty(): return _need(tgt, s)      # 올릴 게 없으면 더 지어야 함
		"find":
			var spare: Array = []      # 지금 당장은 안 되지만 기다리면 되는 곳
			for src in str(s["from"]).split("|"):
				var p := src.split(":")
				if p.size() < 2: continue
				match p[0]:
					"tax":
						list += _find_b(p[1], func(b): return Game.tax_ready(b)); spare += _find_b(p[1], func(_b): return true)
					"dealdone", "deal":
						list += _find_b(p[1], func(b): return b["state"] in ["idle", "ready"]); spare += _find_b(p[1], func(_b): return true)
					"upgrade": list += _find_b(p[1], func(b): return int(b["level"]) < Game.bdef(b)["levels"].size())
					"clear", "gather": list += _find_obs([p[1]])
			if list.is_empty(): list = spare
		"wish":
			for w in _find_b(tgt, func(b): return Game.wish_ready(b)): list.append(["w", w[1]])
			if list.is_empty(): list = _find_b(tgt, func(_b): return true)
		"tax":
			list = _find_pref(tgt, func(b): return Game.tax_ready(b))
		"deal":
			list = _find_pref(tgt, func(b): return b["state"] == "idle")
		"dealdone":      # 다 된 것부터 거두고, 없으면 새로 시킬 곳
			list = _find_b(tgt, func(b): return b["state"] == "ready")
			if list.is_empty(): list = _find_pref(tgt, func(b): return b["state"] == "idle")
	if not list.is_empty(): return {"list": list.slice(0, 12)}
	if Data.building_defs.has(tgt): return _need(tgt, s)
	return _find_locked(s)


## 건물이 있어야 할 때: 짓는 중이면 그 건물을, 아니면 상점에서 그 카드를
func _need(id: String, s: Dictionary) -> Dictionary:
	if not Data.building_defs.has(id): return {}
	var making := _find_b(id, func(b): return b["state"] == "construct")
	if not making.is_empty() and Game.count(id) >= int(s["count"]) and s["type"] == "build": return {"list": making}
	return {"store": Data.building_defs[id]["category"], "build": id}


## 땅 열기: 바로 열 수 있으면 그 팻말, 아니면 그쪽으로 가는 길에 있는 팻말
func _to_land(id: String) -> Dictionary:
	var t := Game.territory_by_id(id)
	if t.is_empty(): return {}
	if island.sign_sprites.has(id): return {"list": [["s", id]]}
	var c := Vector2(t["area"][0], t["area"][1]) if t["area"] is Array and t["area"].size() >= 2 and not t["area"][0] is Array else Vector2(island._sign_tile(t))
	var best := ""; var bd := 1e12
	for k in island.sign_sprites.keys():
		var tt := Game.territory_by_id(str(k))
		var d := Vector2(island._sign_tile(tt)).distance_squared_to(c)
		if d < bd: bd = d; best = str(k)
	return {"list": [["s", best]], "msg": "먼저 옆 땅을 열어야 해요", "land": best} if best != "" else {"msg": "아직 갈 수 없는 땅이에요"}


## 찾을 것이 이 섬에 없을 때: 아직 안 연 땅에 있으면 그 땅의 팻말을, 거기서만 나오는 건물이 없으면 상점을 보여 줌
func _find_locked(s: Dictionary) -> Dictionary:
	var types: Array = str(s["target"]).split("|")
	var need := ""
	for src in str(s["from"]).split("|"):
		var p := src.split(":")
		if p.size() < 2: continue
		types.append(p[1])
		if need == "" and p[0] in ["tax", "deal", "dealdone", "upgrade"] and Data.building_defs.has(p[1]) and Game.count(p[1]) == 0: need = p[1]
	if need != "": return _need(need, s)
	var busy: Array = []; var land: Dictionary = {}
	for o in Game.obstacles.values():
		if not (o["type"] in types): continue
		if Game.is_unlocked(int(o["x"]), int(o["y"])): busy.append(["o", int(o["uid"])]); continue
		if land.is_empty() or not Game.territory_adjacent(land):
			var t := Game.territory_at(int(o["x"]), int(o["y"]))
			if not t.is_empty() and not Game.territory_open(t): land = t
	if not busy.is_empty(): return {"list": busy.slice(0, 3), "msg": "준비되면 다시 할 수 있어요"}      # 일하는 중이거나 다시 자라는 중
	if not land.is_empty():
		var r := _to_land(str(land["id"]))
		r["msg"] = "%s 땅을 열면 있어요" % str(land["name"])
		if not r.has("land"): r["land"] = str(land["id"])
		return r
	return {"msg": "곧 나타날 거예요. 조금만 기다려요" if str(s["target"]) in Game.WALKERS or "clear:" + Game.walker_kind() in str(s["from"]) or s["type"] == "chicken" else "근처에 대상이 없어요"}


## 돋보기 길잡이: 건물을 누른 뒤에도 마지막으로 눌러야 하는 버튼까지 화살표가 따라감
var guide: Array = []        # 지금 가리킬 버튼 이름표들 (앞의 것부터)
var guide_until := 0.0


func _guide_start(s: Dictionary, r: Dictionary = {}) -> void:
	var tgt := str(s["target"])
	guide = []
	match s["type"]:
		"deal", "dealdone": guide = ["deal:" + tgt + (":" + str(s["deal"]) if str(s.get("deal", "")) != "" else "")]
		"upgrade":
			for l in range(2, int(s["level"]) + 1): guide.append("upgrade:%s:%d" % [tgt, l])
		"clear", "gather":
			for t in tgt.split("|"): guide.append("clear:" + t)
		"expand": guide = ["expand:" + tgt]
		"visit", "receive": pass
		"send":
			if r.has("ship"): guide = ["shipto:" + str(r["ship"][0]), "shipres:" + str(r["ship"][1]), "shipgo"]
		"find":
			for src in str(s["from"]).split("|"):
				var p := src.split(":")
				match p[0]:
					"deal", "dealdone": guide.append("deal:" + ":".join(p.slice(1)))
					"upgrade":
						for l in range(2, 9): guide.append("upgrade:%s:%d" % [p[1], l])
					"clear", "gather": guide.append("clear:" + p[1])
	if r.has("map"): guide.append_array(["sail:" + str(r["map"]), "map"])
	if r.has("land"): guide.append("expand:" + str(r["land"]))
	if r.has("build") and str(r["build"]) != tgt:
		guide.append_array(["build:" + str(r["build"]), "tab:" + str(Data.building_defs[r["build"]]["category"]), "store", "place"])
	if Data.building_defs.has(tgt):      # 아직 없으면 짓는 데까지: 상점 → 탭 → 카드 → 놓기
		guide.append_array(["build:" + tgt, "tab:" + str(Data.building_defs[tgt]["category"])])
		if s["type"] == "build" or _find_b(tgt, func(_b): return true).is_empty():
			guide.append_array(["store", "place"])
	guide_until = Time.get_ticks_msec() / 1000.0 + 120.0


func _tag(c: Control, tags: Array, last: bool) -> Control:
	c.set_meta("guide", tags)
	c.add_to_group("guide")
	if last and c.has_signal("pressed"):
		c.connect("pressed", func():
			if tags.any(func(t): return t in guide): guide = [])
	return c


## 지금 화면에서 화살표가 가리킬 버튼
func guide_target() -> Control:
	if guide.is_empty() or Time.get_ticks_msec() / 1000.0 > guide_until or advisor.visible:
		return null
	var open := dialog_layer.get_child_count() > 0
	var placing: bool = not island.ghost.is_empty()
	var nodes := get_tree().get_nodes_in_group("guide")
	for g in guide:
		if (g == "place") != placing or (g in ["store", "map"] and open):
			continue
		for c in nodes:
			if g in c.get_meta("guide") and c.is_visible_in_tree() and not c.is_queued_for_deletion():
				return c
	return null


class GuideArrow extends Control:
	var hud: Node
	var last: Control
	var since := 0.0
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _process(d: float) -> void:
		var c: Control = hud.guide_target()
		if not is_same(c, last):
			last = c; since = 0.0
		var was := since
		since += d
		if c != null and was < 0.2 and since >= 0.2:      # 옆으로 밀려 안 보이는 카드면 보이는 데까지 밀어 줌
			var p := c.get_parent()
			while p != null and not (p is ScrollContainer): p = p.get_parent()
			if p != null: (p as ScrollContainer).ensure_control_visible(c)
		queue_redraw()
	func _draw() -> void:
		if last == null or not is_instance_valid(last) or since < 0.25:
			return
		var r := last.get_global_rect()
		var sz := 62.0
		var y := r.position.y + 10.0 - (0.5 - 0.5 * cos(Time.get_ticks_msec() / 1000.0 * 3.2)) * 14.0
		draw_texture_rect(Spr.tex("ui/s_down"), Rect2(r.get_center().x - sz / 2.0 - global_position.x, maxf(y - sz, 2.0) - global_position.y, sz, sz), false)


func _find_b(type: String, ok: Callable) -> Array:
	var out: Array = []
	for b in Game.buildings:
		if b["type"] == type and ok.call(b):
			out.append(["b", int(b["uid"])])
	return out


## 바로 할 수 있는 건물이 있으면 그것만, 없으면 그 종류 전부
func _find_pref(type: String, ok: Callable) -> Array:
	var l := _find_b(type, ok)
	return l if not l.is_empty() else _find_b(type, func(_b): return true)


## 보고 있는 곳에서 가까운 것 3개까지
func _find_obs(types: Array) -> Array:
	var c := Data.to_tile(island.cam.position)
	var l: Array = []
	for o in Game.obstacles.values():
		if o["type"] in types and o["state"] == "idle" and Game.is_unlocked(int(o["x"]), int(o["y"])):
			l.append(o)
	l.sort_custom(func(a, b): return Vector2(a["x"], a["y"]).distance_squared_to(c) < Vector2(b["x"], b["y"]).distance_squared_to(c))
	return l.slice(0, 3).map(func(o): return ["o", int(o["uid"])])


var book_tab := "story"

func quest_book(tab: String = "") -> void:
	if tab == "" and Game.daily_ready_count() > 0: tab = "daily"      # 받을 보상이 있으면 그쪽부터
	book_tab = tab if tab != "" else "story"
	var vs := root.get_viewport().get_visible_rect().size
	var w := maxf(vs.x * 0.6, 760.0)
	var body := open_dialog("퀘스트", w / vs.x, true)
	if not Game.daily.get("list", []).is_empty():
		var sc: ScrollContainer = body.get_parent()
		var tabs := K.hbox(12)
		tabs.alignment = BoxContainer.ALIGNMENT_CENTER
		for t in [["이야기", "story"], ["오늘의 부탁", "daily"]]:
			var tb := K.button(t[0], "teal" if t[1] == book_tab else "gray", 21, func(): if t[1] != book_tab: quest_book(t[1]))
			tb.custom_minimum_size = Vector2(200, 48)
			tabs.add_child(tb)
		sc.get_parent().add_child(tabs)
		sc.get_parent().move_child(tabs, sc.get_index())
		if book_tab == "daily":
			for i in Game.daily["list"].size():
				body.add_child(_daily_card(i, w - 52.0))
			body.add_child(_daily_card(-1, w - 52.0))
			return
	if Game.quest_order.is_empty():
		var pc := CenterContainer.new()
		pc.add_child(_ring_portrait(120, "aurora"))
		body.add_child(pc)
		var el := K.label("지금은 부탁할 일이 없어요!", 22, K.INK, true)
		el.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(el)
	for qid in Game.quest_order:
		var q: Dictionary = Data.quest_by_id[qid]
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", K.box2("card_cream", 22, 22, 22, 22, 12, 7, 16, 7))
		row.mouse_filter = Control.MOUSE_FILTER_STOP
		var h := K.hbox(22)
		h.add_child(K.tex_rect(_quest_tex(q), 98, 66))
		var sp := Control.new(); sp.custom_minimum_size = Vector2(1, 0); h.add_child(sp)   # 그림 칸과 글자 사이 틈
		var tl := K.label(q["title"], 22, K.INK_DARK if q["implemented"] else K.SUB, true)
		tl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		h.add_child(tl)
		row.add_child(h)
		row.gui_input.connect(func(e): _click(e, func(): quest_dialog(q)))
		body.add_child(row)


## 오늘의 부탁 한 칸. i가 -1이면 셋을 모두 했을 때 받는 선물
func _daily_card(i: int, w: float) -> Control:
	var bonus := i < 0
	var t: Dictionary = {} if bonus else Game.daily["list"][i]
	var e: Dictionary = {} if bonus else Game.daily_def(str(t["id"]))
	var need: int = Game.daily["list"].size() if bonus else int(e.get("count", 1))
	var have: int = Game.daily_done_count() if bonus else mini(int(t["have"]), need)
	var got: bool = bool(Game.daily["bonus"]) if bonus else bool(t["got"])
	var ready: bool = Game.daily_bonus_ready() if bonus else Game.daily_ready(i)
	var c := Panel.new()
	c.custom_minimum_size = Vector2(w, 100)
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.add_theme_stylebox_override("panel", K.card_box(got))
	_mid(c, K.tex_rect(Spr.tex("items/gift") if bonus else _ach_tex(str(e["icon"])), 78, 78), Rect2(10, 0, 84, 100))
	var bw := 118.0; var rw := 236.0   # 오른쪽부터 버튼, 보상
	var tw := w - 104.0 - rw - bw - 26.0
	var nm := K.label("세 가지 모두" if bonus else str(e["title"]), 21, K.INK_DARK)
	_place(c, nm, Vector2(104, 8), Vector2(tw, 28))
	nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var ds := K.label("부탁을 다 들어주면 받는 선물" if bonus else str(e["text"]) % need, 17, K.INK)
	_place(c, ds, Vector2(104, 35), Vector2(tw, 24))
	ds.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var br := Bar.new()
	br.fraction = float(have) / float(need)
	br.text = "%d / %d" % [have, need]
	br.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_place(c, br, Vector2(104, 63), Vector2(tw, 28))
	var pay := K.hbox(12)
	pay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pay.alignment = BoxContainer.ALIGNMENT_CENTER
	var it := str(Data.daily["bonusItem"]) if bonus else str(t["item"])
	var ip := K.tex_rect(Spr.tex("items/" + it), 58, 58)
	ip.mouse_filter = Control.MOUSE_FILTER_STOP
	ip.gui_input.connect(func(ev): _click(ev, func(): show_msg("%s: %s" % [Data.items[it]["name"], Data.items[it]["desc"]])))
	pay.add_child(ip)
	var nums := K.vbox(0)
	nums.alignment = BoxContainer.ALIGNMENT_CENTER
	nums.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var r := Game.daily_reward(bonus)
	for k in r: nums.add_child(_item(k, int(r[k]), 19, K.INK_DARK))
	pay.add_child(nums)
	_mid(c, pay, Rect2(w - bw - rw - 14.0, 0, rw, 100))
	if got:
		var ok := K.label("받았어요", 19, K.INK)
		_mid(c, ok, Rect2(w - bw - 10.0, 0, bw, 100))
	elif ready:
		var b := K.button("받기", "green", 20, func():
			if Game.claim_daily_bonus() if bonus else Game.claim_daily(i): quest_book("daily"))
		b.custom_minimum_size = Vector2(108, 50)
		_mid(c, b, Rect2(w - bw - 10.0, 0, bw, 100))
	return c


## 소비 아이템 쓰기
func item_dialog(id: String) -> void:
	var body := open_dialog(str(Data.items[id]["name"]), 0.42)
	var pc := CenterContainer.new()
	pc.add_child(K.tex_rect(Spr.tex("items/" + id), 112, 112))
	body.add_child(pc)
	for l in ["가진 수 %d" % int(Game.bag.get(id, 0)), str(Data.items[id]["desc"])]:
		var lb := K.label(l, 21, K.INK_DARK, true)
		lb.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(lb)
	if id == "feast_drum" and Game.drum_on():
		var lt := K.label("%s 남음" % Data.fmt_time(Game.drum_until - Game.clock), 21, Color8(66, 130, 40))
		lt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(lt)
	var cr := K.hbox(16)
	cr.alignment = BoxContainer.ALIGNMENT_CENTER
	for b in [K.button("가방으로", "teal", 21, func(): bag_dialog("use")), _action("쓰기", Game.item_block(id), "green", func():
		if Game.use_item(id): close_dialog(), 21)]:
		b.custom_minimum_size = Vector2(150, 52)
		cr.add_child(b)
	body.add_child(cr)


func quest_done_dialog(q: Dictionary) -> void:
	if q["id"] in ["q_depart", "s_home"]: advisor_queue.push_front({"ending": str(q["id"])})
	_queue_talk(q.get("talkDone", []), true, str(q["id"]) + "_e")
	var body := open_dialog("퀘스트 완료!", 0.46, true)
	var pr := CenterContainer.new()
	pr.add_child(_ring_portrait(132, str(q.get("giver", "aurora"))))
	body.add_child(pr)
	var t := K.label(q["title"], 28, K.GOLD)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(t)
	var praise := K.label(["정말 잘했어요!", "마을이 점점 멋져져요!", "모두 기뻐하고 있어요!", "역시 믿고 있었어요!"][randi() % 4], 20, K.INK)
	praise.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(praise)
	var r := K.res_row(q["reward"], 32, K.INK_DARK)
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	body.add_child(r)
	var cr := CenterContainer.new()
	cr.add_child(K.button("받기", "green", 24, close_dialog))
	body.add_child(cr)
	_celebrate()
	get_tree().create_timer(0.35).timeout.connect(func():
		if is_instance_valid(r):
			K.pulse(r, 1.25))


## 한 섬 이야기를 마치고 다음 섬으로 넘어가는 창 (끝이 아님)
func ending_dialog(which: String = "q_depart") -> void:
	var last := which == "s_home"
	var body := open_dialog("다음 바다로" if last else "눈꽃 섬으로", 0.5, true)
	var pc := CenterContainer.new()
	pc.add_child(K.tex_rect(Spr.obstacle("leaf_ship" if last else "raft", 1), 260, 184))
	body.add_child(pc)
	var homes := 0
	for b in Game.buildings:
		if Game.bdef(b)["category"] != "decor" and int(b["level"]) >= 1: homes += 1
	for t in [["함께한 주민 %d명 · 세운 건물 %d채 · 이룬 이야기 %d개" % [Game.population(), homes, Game.done_quests.size()], 22, K.INK_DARK],
			["지도 버튼을 누르면 안개 해안으로 떠나요" if last else "뗏목이나 지도 버튼을 누르면 눈꽃 섬으로 떠나요", 20, K.INK]]:
		var l := K.label(t[0], t[1], t[2], true)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(l)
	var cr := CenterContainer.new()
	cr.add_child(K.button("마을로", "green", 24, close_dialog))
	body.add_child(cr)
	Snd.play("quest")
	_celebrate()


## 꽃잎과 별이 쏟아지고 주민들이 앞을 보고 박수
func _celebrate() -> void:
	island.cheer(6.0)
	if dialog_layer.get_child_count() > 0:
		var pe := Petals.new()
		dialog_layer.add_child(pe)
		pe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func level_up_dialog(lv: int) -> void:
	var body := open_dialog("새 레벨!", 0.46, true)
	var cs := CenterContainer.new()
	var st := StarBadge.new()
	st.level = lv
	st.custom_minimum_size = Vector2(120, 120)
	cs.add_child(st)
	body.add_child(cs)
	K.pulse(star, 1.4)
	_celebrate()
	get_tree().create_timer(0.3).timeout.connect(func():
		if is_instance_valid(st):
			_star_burst(st.get_global_rect().get_center())
			K.pulse(st, 1.35))
	var opened := K.hbox(18)
	opened.alignment = BoxContainer.ALIGNMENT_CENTER
	for d in Data.buildings:
		if int(d["reqLevel"]) == lv and d["buildable"] and d["implemented"] and Game.island_has(d):
			var bx := K.vbox(0)
			var bt := Spr.building(d["id"], 1)
			if bt != null:
				bx.add_child(K.tex_rect(bt, 110, 90))
			var bn := K.label(d["name"], 18, K.INK)
			bn.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			bx.add_child(bn)
			opened.add_child(bx)
	if opened.get_child_count() > 0:
		body.add_child(opened)
	var deals := PackedStringArray()
	for d in Data.buildings:
		for dl in d["deals"]:
			if int(dl["reqLevel"]) == lv:
				deals.append("%s: %s" % [d["name"], dl["name"]])
	if deals.size() > 0:
		var c := K.label("\n".join(deals), 19, K.INK, true)
		c.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(c)
	var cr := CenterContainer.new()
	cr.add_child(K.button("좋아요", "green", 22, close_dialog))
	body.add_child(cr)


# ---------------------------------------------------------------- 기타 창
## 가방: 소비 / 퀘스트 / 완료 탭. 탭과 페이지 버튼은 제자리에 있고 가운데 칸만 스크롤
const BAG_COLS := 7
const BAG_PAGE := 42   # 한 페이지 칸 수 (6줄). 넘으면 다음 페이지로
var bag_tab := "quest"

func bag_dialog(tab: String = "") -> void:
	if tab != "": bag_tab = tab
	var vs := root.get_viewport().get_visible_rect().size
	var body := open_dialog("가방", 928.0 / vs.x, false, 0.5)
	var sc: ScrollContainer = body.get_parent()
	var v: Control = sc.get_parent()
	body.custom_minimum_size.y = vs.y * 0.5 - 2.0   # 탭을 바꿔도 창 크기가 그대로
	var tabs := K.hbox(12)
	tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(tabs)
	v.move_child(tabs, sc.get_index())
	var pager := K.hbox(18)
	pager.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(pager)
	_bag_fill(body, tabs, pager, 0)


## 가방 칸에 들어갈 것들 [아이템, 가진 수, 필요한 수(0 = 세기만), 퀘스트]
func _bag_list(tab: String) -> Array:
	var out: Array = []
	var later: Array = []   # 아직 못 찾은 것은 뒤로
	for id in Data.items.keys():
		if Data.items[id].get("use", false):
			if tab == "use" and int(Game.bag.get(id, 0)) > 0: out.append([id, int(Game.bag[id]), 0, {}])
			continue
		var quest: Dictionary = {}
		var have := 0; var need := 0; var finished := false
		for q in Data.quests:
			for i in q["steps"].size():
				var s: Dictionary = q["steps"][i]
				if s["type"] != "find" or s["target"] != id or not quest.is_empty(): continue
				need = int(s["count"])
				if Game.active_quests.has(q["id"]):
					have = Game.step_progress(q, i); quest = q; finished = false
				elif q["id"] in Game.done_quests: have = need; finished = true
		if finished:
			if tab == "done": out.append([id, have, need, {}])
		elif tab == "quest":
			(later if quest.is_empty() else out).append([id, have, need, quest])
	return out + later


func _bag_fill(body: VBoxContainer, tabs: HBoxContainer, pager: HBoxContainer, page: int) -> void:
	for box in [body, tabs, pager]:
		for c in box.get_children():
			box.remove_child(c); c.queue_free()
	var sc: ScrollContainer = body.get_parent()
	sc.scroll_vertical = 0
	for t in [["소비", "use"], ["퀘스트", "quest"], ["완료", "done"]]:
		var tb := K.button(t[0], "teal" if t[1] == bag_tab else "gray", 21, func():
			if t[1] == bag_tab: return
			bag_tab = t[1]
			_bag_fill.call_deferred(body, tabs, pager, 0))
		tb.custom_minimum_size = Vector2(180, 48)
		tabs.add_child(tb)
	var list := _bag_list(bag_tab)
	var pages := maxi(1, ceili(float(list.size()) / BAG_PAGE))
	page = clampi(page, 0, pages - 1)
	if list.is_empty():
		var el := K.label("아직 없어요", 21, K.INK)
		el.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		el.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		el.size_flags_vertical = Control.SIZE_EXPAND_FILL
		body.add_child(el)
	else:
		var g := GridContainer.new()
		g.columns = BAG_COLS
		g.custom_minimum_size.x = BAG_COLS * 122 - 10   # 몇 개 없어도 왼쪽부터
		g.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		g.add_theme_constant_override("h_separation", 10)
		g.add_theme_constant_override("v_separation", 10)
		for e in list.slice(page * BAG_PAGE, (page + 1) * BAG_PAGE):
			g.add_child(_bag_cell(e[0], e[1], e[2], e[3]))
		body.add_child(g)
	pager.visible = pages > 1
	if pages > 1:
		for step in [-1, 1]:
			var to: int = page + step
			var ok := to >= 0 and to < pages
			var pb := K.button("이전" if step < 0 else "다음", "teal" if ok else "gray", 20, func(): if ok: _bag_fill.call_deferred(body, tabs, pager, to))
			pb.custom_minimum_size = Vector2(110, 44)
			pager.add_child(pb)
			if step < 0:
				var pl := K.label("%d / %d" % [page + 1, pages], 22, K.INK_DARK)
				pl.custom_minimum_size = Vector2(90, 44)
				pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
				pl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
				pager.add_child(pl)


func _bag_cell(id: String, have: int, need: int, quest: Dictionary) -> Control:
	var known := need == 0 or have >= need or not quest.is_empty()
	var c := Panel.new()
	c.custom_minimum_size = Vector2(112, 112)
	c.mouse_filter = Control.MOUSE_FILTER_PASS   # 칸 위에서도 스크롤이 밀리게
	c.add_theme_stylebox_override("panel", K.card_box(not known))
	var pic := K.tex_rect(_step_tex({"type": "find", "target": id, "text": ""}), 72, 66)
	if not known: pic.modulate = Color(0.25, 0.17, 0.12, 0.35)
	_mid(c, pic, Rect2(0, 8, 112, 66 if known else 96))
	if known:
		_mid(c, K.label("×%d" % have if need == 0 else "%d/%d" % [have, need], 20, K.INK_DARK if have < need or need == 0 else Color8(66, 130, 40)), Rect2(0, 76, 112, 30))
		c.gui_input.connect(func(e): _click(e, (func(): quest_dialog(quest)) if not quest.is_empty() else (func(): item_dialog(id) if Data.items[id].get("use", false) else show_msg(str(Data.items[id]["name"])))))
	return c


## 업적: 받을 것 → 진행 중 → 다 한 것 순서
func achievements_dialog() -> void:
	var vw := root.get_viewport().get_visible_rect().size.x
	var w: float = minf(1180.0, vw - 60.0)
	var body := open_dialog("업적", w / vw)
	var cw := floorf((w - 52.0 - 14.0) / 2.0)
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 14)
	g.add_theme_constant_override("v_separation", 10)
	var list: Array = []
	for a in Data.achievements:
		var i := int(Game.claimed.get(a["id"], 0))
		var n: int = a["tiers"].size()
		var f := 0.0 if i >= n else clampf(float(Game.ach_value(a["id"])) / float(a["tiers"][i]["count"]), 0.0, 1.0)
		list.append([-1.0 if i >= n else (2.0 if f >= 1.0 else f), a, mini(i, n - 1), i >= n])
	list.sort_custom(func(x, y): return x[0] > y[0])
	for e in list:
		g.add_child(_ach_card(e[1], e[2], e[3], cw))
	if Game.ach_ready_count() > 0:
		var n := 0; var gold := 0; var xp := 0
		for a in Data.achievements:
			for t in Game.ach_all(a):
				n += 1; gold += int(t["gold"]); xp += int(t["xp"])
		var row := K.hbox(18)
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_child(_item("gold", gold, 24, K.INK_DARK))
		row.add_child(_item("xp", xp, 24, K.INK_DARK))
		var ab := K.button("%d개 모두 받기" % n, "orange", 23, func():
			Game.claim_all_ach()
			achievements_dialog())
		ab.custom_minimum_size = Vector2(230, 54)
		row.add_child(ab)
		body.get_parent().get_parent().add_child(row)      # 목록을 내려도 늘 보이게 목록 밖 위쪽에
		body.get_parent().get_parent().move_child(row, body.get_parent().get_index())
	body.add_child(g)


func _ach_tex(ic: String) -> Texture2D:
	if ic == "murlod": return _step_tex({"type": "clear", "target": "murlod", "text": ""})
	var own := Spr.tex("qicon/" + str({"ui/ic_hammer": "ic_hammer", "ui/ic_gear": "ic_gear", "ui/sign_explore": "ic_sign"}.get(ic, ic.substr(2) if ic.substr(1, 1) == ":" else "")))
	if own != null: return own
	if ic.begins_with("b:"): return Spr.building(ic.substr(2), 1)
	if ic.begins_with("o:"): return Spr.obstacle(ic.substr(2), 1)
	var t := Spr.tex(ic)
	return t if t != null else load("res://assets/sprites/%s.png" % ic)


func _ach_card(a: Dictionary, i: int, all_done: bool, w: float) -> Control:
	var t: Dictionary = a["tiers"][i]
	var need := int(t["count"]); var have: int = mini(Game.ach_value(a["id"]), need)
	var ready := not all_done and have >= need
	var c := Panel.new()
	c.custom_minimum_size = Vector2(w, 100)
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	c.add_theme_stylebox_override("panel", K.card_box(all_done))
	_mid(c, K.tex_rect(_ach_tex(str(a["icon"])), 72, 72), Rect2(10, 0, 84, 100))
	var rw := 146.0
	var tw := w - 104.0 - rw - 14.0
	var nm := K.label(str(t["name"]), 21, K.INK_DARK)
	_place(c, nm, Vector2(104, 8), Vector2(tw, 28))
	nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var num: String = Data.fmt_num(need) if str(a["text"]).contains("%s") else ""
	var ds := K.label(str(a["text"]) % (num if num != "" else need), 17, K.INK)
	_place(c, ds, Vector2(104, 35), Vector2(tw, 24))
	ds.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	if all_done:
		_mid(c, K.tex_rect(load("res://assets/sprites/ui/ic_trophy.png"), 60, 60), Rect2(w - rw - 6, 0, rw, 100))
	else:
		var br := Bar.new()
		br.fraction = float(have) / float(need)
		br.text = "%s / %s" % [Data.fmt_num(have), Data.fmt_num(need)]
		br.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_place(c, br, Vector2(104, 63), Vector2(tw, 28))
		var pay := K.hbox(8)
		pay.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pay.add_child(_item("gold", int(t["gold"]), 19, K.INK_DARK))
		pay.add_child(_item("xp", int(t["xp"]), 19, K.INK_DARK))
		_mid(c, pay, Rect2(w - rw - 6, 8 if ready else 0, rw, 30 if ready else 100))
		if ready:
			var b := K.button("받기", "green", 19, func():
				if Game.claim_ach(a): achievements_dialog())
			b.custom_minimum_size = Vector2(108, 46)
			_mid(c, b, Rect2(w - rw - 6, 42, rw, 50))
	for i2 in a["tiers"].size():   # 몇 단계째인지 작은 점
		var st := Panel.new()
		var on: bool = i2 < i or all_done
		st.add_theme_stylebox_override("panel", K.box(Color8(255, 196, 40) if on else Color8(228, 212, 176), Color8(176, 120, 30) if on else Color8(196, 176, 136), 6, 2, 0))
		st.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_place(c, st, Vector2(104 + tw - 16 * (5 - i2), 17), Vector2(12, 12))
	return c


## 섬 지도: 바다 위에 섬 그림이 떠 있음. 갈 수 있는 섬은 누르면 바로 가고, 못 가는 섬은 안개에 싸여 있음
const MAP_AT := {"ancients": Vector2(0.0, 0.34), "marble_fjord": Vector2(0.27, 0.12), "mystery_shore": Vector2(0.36, 0.72), "ancestors_atoll": Vector2(0.56, 0.36), "murlod_island": Vector2(0.72, 0.92),
	"alien_shore": Vector2(1.0, 0.60), "piedmont_lands": Vector2(0.72, 0.0), "farmers_bay": Vector2(1.0, 0.10), "fishermans_cove": Vector2(0.12, 1.0)}


func island_dialog() -> void:
	var vs := root.size
	var w := minf(vs.x * 0.86, 1120.0)
	var body := open_dialog("섬 지도", w / vs.x * root.scale.x, false, 0.8)
	var sea := Control.new()
	var sz := Vector2(w - 52.0, minf(vs.y * 0.74, 520.0))
	sea.custom_minimum_size = sz
	sea.clip_contents = true
	body.add_child(sea)
	var bg := ColorRect.new()
	bg.material = ShaderMaterial.new()
	bg.material.shader = load("res://shaders/mapsea.gdshader")
	bg.material.set_shader_parameter("size", sz)
	bg.material.set_shader_parameter("tex_sea", load("res://assets/bake/ground_b.png"))
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sea.add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for isl in Data.islands:
		var id := str(isl["id"])
		var here: bool = id == Data.island
		var open := here or Game.island_open(id)
		var t: Texture2D = Spr.tex("islands/" + id)
		if t == null: continue
		var b := TextureButton.new()
		b.texture_normal = t
		b.ignore_texture_size = true
		b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
		var iw := t.get_width() * 0.8      # 모두 같은 비율: 섬마다 크기가 조금씩 다름
		var ih := iw * t.get_height() / t.get_width()
		b.size = Vector2(iw, ih)
		var at := Vector2(MAP_AT.get(id, Vector2(0.5, 0.5))) * (sz - Vector2(230, 214)) + Vector2(115, 96)
		b.position = at - b.size / 2.0
		sea.add_child(b)
		if not open: b.self_modulate = Color(0.74, 0.8, 0.88, 0.92)
		else:      # 물에 떠서 아주 천천히 오르내림
			var tw := b.create_tween().set_loops()
			tw.tween_property(b, "position:y", b.position.y - 4.0, 1.9 + 0.3 * sz.x / 1000.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
			tw.tween_property(b, "position:y", b.position.y, 1.9).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		var why := "" if open else ("이야기를 더 진행하면 갈 수 있어요" if isl.get("implemented", false) else "아직 안개에 싸여 있어요")
		b.pressed.connect(func():
			K._click_sfx()
			if here: close_dialog()
			elif open:
				close_dialog(); island.sail(id)
			else: show_msg(why))
		if open and not here: _tag(b, ["sail:" + id], true)
		if not open:
			var lk := K.tex_rect(Spr.tex("ui/s_lock"), 36, 36)
			b.add_child(lk); lk.position = Vector2(b.size.x / 2.0 - 18.0, b.size.y - 48.0)
		var np := PanelContainer.new()
		np.add_theme_stylebox_override("panel", K.box2("plate_dark", 20, 14, 20, 14, 14, 2, 14, 4))
		np.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var nl := K.label(str(isl["name"]), 19, Color8(255, 226, 120) if here else Color.WHITE if open else Color8(190, 200, 214))
		np.add_child(nl)
		b.add_child(np)
		np.reset_size()
		np.position = Vector2((b.size.x - np.get_combined_minimum_size().x) / 2.0, b.size.y - 16.0)
		if here:
			var pin := K.tex_rect(Spr.tex("ui/s_down"), 46, 46)
			b.add_child(pin)
			pin.position = Vector2(b.size.x / 2.0 - 23.0, -34.0)
		elif open and Game.quests_on(id) > 0:
			var cb := CountBadge.new()
			cb.mouse_filter = Control.MOUSE_FILTER_IGNORE
			cb.size = Vector2(32, 32)
			b.add_child(cb)
			cb.position = Vector2(b.size.x - 40.0, 8.0)
			cb.n = Game.quests_on(id)


func expansion_dialog(t: Dictionary) -> void:
	if t.is_empty():
		show_msg("아직 잠긴 땅이에요")
		return
	var body := _window(str(t["name"]), CARD_W * 1.25 + 40)
	if not Game.explore.is_empty() and Game.explore["tid"] == t["id"]:
		var left := "일꾼이 가는 중" if Game.is_waiting(Game.explore) else Data.fmt_time(float(Game.explore["jobEnd"]) - Game.clock)
		var row := K.hbox(28)
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_child(K.chip("hourglass", left, 26, K.INK))
		body.add_child(row)
		return
	var btns := K.hbox(14)
	var eb := _btn("탐험하기", Game.explore_block(t), "green", _seq(func(): Game.start_explore(t), close_dialog), 20)
	eb.custom_minimum_size = Vector2(170, 52)
	_tag(eb, ["expand:" + str(t["id"])], Game.explore_block(t) == "")
	btns.add_child(eb)
	body.add_child(_card(CARD_W * 1.25, float(t["time"]), _pic(Spr.tex("ui/sign_explore")), [["gold", int(t["gold"])], ["workers", int(t["workers"])]], [], btns))


## 설정: 큰 아이콘 메뉴 → 소리·화면·치트가 각자 자기 창으로 열림
func settings_dialog() -> void:
	var body := open_dialog("설정", 0.62)
	var row := K.hbox(10)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	for m in [["소리", "set_sound", sound_dialog], ["화면", "set_screen", screen_dialog], ["치트", "set_cheat", cheat_dialog],
			["업데이트", "set_update", func(): _update_manual = true; Updater.check()], ["저장하기", "set_save", _save_now]]:
		row.add_child(_menu_tile(m[0], m[1], m[2]))
	body.add_child(row)
	var ver := K.label("버전 " + Updater.version_text(), 17, K.INK)
	ver.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(ver)


func _menu_tile(t: String, ic: String, cb: Callable) -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(132, 142)
	for st in ["normal", "hover", "pressed", "focus"]: b.add_theme_stylebox_override(st, K.card_box())
	var pic := K.tex_rect(Spr.tex("qicon/" + ic), 84, 84)
	b.add_child(pic); pic.position = Vector2(24, 14); pic.size = Vector2(84, 84)
	var l := K.label(t, 21, K.INK_DARK)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.add_child(l); l.position = Vector2(0, 102); l.size = Vector2(132, 30)
	b.pressed.connect(K._click_sfx)
	K.press_fx(b)
	b.pressed.connect(cb)
	return b


## 설정에서 들어간 창: 제목 줄 왼쪽에 설정으로 돌아가는 화살표
func _sub_dialog(t: String, w: float, back: Callable = settings_dialog) -> VBoxContainer:
	var body := open_dialog(t, w)
	var col := K.vbox(10)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_child(col)
	var bk := TextureButton.new()
	bk.texture_normal = Spr.tex("qicon/set_back")
	bk.ignore_texture_size = true; bk.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	bk.focus_mode = Control.FOCUS_NONE
	_title_lsp.add_child(bk)
	bk.size = Vector2(54, 54)
	bk.pressed.connect(K._click_sfx)
	K.press_fx(bk)
	bk.pressed.connect(back)
	return col


func sound_dialog() -> void:
	var col := _sub_dialog("소리", 0.56)
	for v in [["배경음악", "music", "", "set_music"], ["목소리", "voice", "q_hut1_d", "set_voice"], ["효과음", "sfx", "coins", "set_sfx"], ["파도·바람", "amb", "", "set_wave"]]:
		var sr := VolSlider.new()
		sr.kind = v[1]; sr.sample = v[2]
		sr.custom_minimum_size = Vector2(390, 54)
		col.add_child(_set_row(v[0], sr, v[3]))


func screen_dialog() -> void:
	var col := _sub_dialog("화면", 0.5)
	col.add_child(_set_row("빛과 그림자", K.toggle(_cfg_get("display", "light", true), func(on): _cfg_set("display", "light", on); island.set_light(on)), "set_light"))
	col.add_child(_set_row("전체 화면", K.toggle(_cfg_get("display", "fullscreen", true), _set_fullscreen), "set_screen"))
	col.add_child(_set_row("더 멀리 보기", K.toggle(Game.allow_max_zoom, _set_max_zoom), "set_far"))
	var st := K.hbox(6)
	var sl := K.label("%d%%" % int(round(ui_scale * 100)), 22)
	sl.custom_minimum_size = Vector2(76, 0)
	sl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var step := func(dv: float) -> void:
		_set_ui_scale(clampf(snappedf(ui_scale + dv, 0.1), UI_SCALES[0], UI_SCALES[-1]))
		sl.text = "%d%%" % int(round(ui_scale * 100))
	for q in [["-", -0.1], ["+", 0.1]]:
		var sb := K.button(q[0], "teal", 24, func(): step.call(q[1]))
		sb.custom_minimum_size = Vector2(66, 48)
		st.add_child(sb)
		if q[0] == "-":
			st.add_child(sl)
	col.add_child(_set_row("글자 크기", st, "set_text"))


func cheat_dialog() -> void:
	var col := _sub_dialog("치트", 0.58)
	var sp := K.hbox(6)
	for v in Game.SPEEDS:
		var n: int = v
		var b := K.button("x%d" % n, "orange" if Game.speed == n else "gray", 18, func(): _set_speed(n))
		b.custom_minimum_size = Vector2(82, 48)
		sp.add_child(b)
	col.add_child(_set_row("시간 빠르게", sp, "set_time"))
	col.add_child(_set_row("자원·레벨 넣기", _small("고르기", "green", cheat_pick_dialog), "set_pick"))
	col.add_child(_set_row("처음부터 다시 하기", _small("새 게임", "orange", _confirm_new_game), "set_new"))


func _commas(n: int) -> String:
	var t := str(n)
	for i in range(t.length() - 3, 0, -3): t = t.insert(i, ",")
	return t


func _save_now() -> void:
	show_msg("저장했어요" if Game.save_game() else "저장하지 못했어요")


## 치트: 왼쪽에서 무엇을, 오른쪽에서 얼마나 넣을지 고름
const CHEAT_RES := ["gold", "food", "wood", "stone", "lumber", "cut_stone", "marble", "sand", "cut_marble", "xp", "level"]
var _cheat_res := "gold"
var _cheat_n := 0

func cheat_pick_dialog() -> void:
	var col := _sub_dialog("자원·레벨 넣기", 0.74, cheat_dialog)
	var h := K.hbox(16)
	col.add_child(h)
	var g := GridContainer.new()
	g.columns = 4
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	h.add_child(g)
	var side := K.vbox(10)
	side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	side.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_child(side)
	var tiles := {}
	var nums := {}
	var name_l := K.label("", 24, K.INK_DARK)
	name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var num_p := PanelContainer.new()
	num_p.add_theme_stylebox_override("panel", K.box2("plate_dark", 20, 14, 20, 14, 16, 6, 16, 6))
	var num_l := K.label("0", 34, Color.WHITE)
	num_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	num_p.custom_minimum_size = Vector2(250, 0)
	num_p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	num_p.add_child(num_l)
	var unit := HBoxContainer.new()
	unit.alignment = BoxContainer.ALIGNMENT_CENTER
	unit.add_theme_constant_override("separation", 6)
	var minus := _small("빼기", "orange", func(): pass)
	var have := func(k: String) -> int: return Game.level if k == "level" else Game.amount(k)
	var nm := func(k: String) -> String: return "레벨" if k == "level" else str(Data.res_by_id[k]["name"])
	var show := func() -> void:
		name_l.text = nm.call(_cheat_res)
		num_l.text = _commas(_cheat_n)
		minus.visible = not _cheat_res in ["xp", "level"]
		for k in tiles:
			tiles[k].modulate = Color.WHITE if k == _cheat_res else Color(1, 1, 1, 0.86)
			for st in ["normal", "hover", "pressed", "focus"]: tiles[k].add_theme_stylebox_override(st, K.card_box(k != _cheat_res))
			nums[k].text = Data.fmt_num(have.call(k))
	var fill := func() -> void:      # 레벨은 한 자리씩, 자원은 크게
		for c in unit.get_children(): unit.remove_child(c); c.queue_free()
		for v in ([1, 5, 10] if _cheat_res == "level" else [10, 100, 1000, 10000]):
			var n: int = v
			var b := K.button("+" + _commas(n), "teal", 20, func():
				_cheat_n = mini(_cheat_n + n, 100 if _cheat_res == "level" else 9999999); show.call())
			b.custom_minimum_size = Vector2(92, 50)
			unit.add_child(b)
	for k in CHEAT_RES:
		var key: String = k
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(106, 98)
		var pic := K.tex_rect(Spr.tex("qicon/set_level") if key == "level" else Spr.tex("ui/icon_" + K.icon_for(key)), 54, 54)
		b.add_child(pic); pic.position = Vector2(26, 8); pic.size = Vector2(54, 54)
		var l := K.label("", 19, K.INK_DARK)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_child(l); l.position = Vector2(4, 65); l.size = Vector2(98, 26)
		b.pressed.connect(K._click_sfx)
		K.press_fx(b)
		b.pressed.connect(func():
			if (key == "level") != (_cheat_res == "level"): _cheat_n = 0
			_cheat_res = key; fill.call(); show.call())
		tiles[key] = b; nums[key] = l
		g.add_child(b)
	minus.pressed.connect(func(): Game.cheat_add(_cheat_res, -_cheat_n); show.call())
	var acts := K.hbox(10)
	acts.alignment = BoxContainer.ALIGNMENT_CENTER
	acts.add_child(_small("지우기", "gray", func(): _cheat_n = 0; show.call()))
	acts.add_child(minus)
	acts.add_child(_small("넣기", "green", func():
		if _cheat_res in ["level", "xp"]:      # 레벨업 축하 창이 뜰 수 있어 먼저 닫음
			close_dialog(); Game.cheat_add(_cheat_res, _cheat_n)
		else: Game.cheat_add(_cheat_res, _cheat_n); show.call()))
	for c in [name_l, num_p, unit, acts]: side.add_child(c)
	fill.call(); show.call()


## 설정 한 줄: 왼쪽 이름, 오른쪽 끝을 맞춘 버튼
func _set_row(t: String, c: Control, ic: String = "") -> Control:
	var p := PanelContainer.new()
	var bx := K.card_box(false, true)
	bx.content_margin_left = 12; bx.content_margin_right = 14; bx.content_margin_top = 5; bx.content_margin_bottom = 5
	p.add_theme_stylebox_override("panel", bx)
	p.mouse_filter = Control.MOUSE_FILTER_PASS
	var h := K.hbox(12)
	p.add_child(h)
	if ic != "":
		var tr := K.tex_rect(Spr.tex("qicon/" + ic), 46, 46)
		tr.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(tr)
	var l := K.label(t, 21, K.INK_DARK)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(l)
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(c)
	return p


func _small(t: String, kind: String, cb: Callable) -> Button:
	var b := K.button(t, kind, 20, cb)
	b.custom_minimum_size = Vector2(112, 50)
	return b


func _confirm_new_game() -> void:
	var body := open_dialog("정말 처음부터 시작할까요?", 0.42)
	var row := K.hbox(12)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(K.button("새 게임", "orange", 21, _seq(close_dialog, Game.reset_game)))
	row.add_child(K.button("취소", "teal", 21, close_dialog))
	body.add_child(row)


func not_impl(name_: String) -> void:
	show_msg("%s 준비 중" % name_)
