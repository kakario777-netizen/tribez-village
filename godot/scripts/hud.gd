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
var workers_lbl: CountPill
var pills: Dictionary = {}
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
		_lbl.add_theme_font_override("font", K.bold())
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
	func _draw() -> void:
		K.draw_wood(self, Rect2(Vector2.ZERO, size), int(size.y * 0.42))
		var f := clampf(fraction, 0.0, 1.0)
		var inr := Rect2(Vector2(6, 6), size - Vector2(12, 12))
		if f > 0.03:
			var fg := StyleBoxFlat.new()
			fg.bg_color = col
			fg.border_color = col.darkened(0.28)
			fg.border_width_bottom = 4
			fg.set_corner_radius_all(int(inr.size.y * 0.42))
			var rr := Rect2(inr.position, Vector2(maxf(inr.size.y, inr.size.x * f), inr.size.y))
			draw_style_box(fg, rr)
			var hi := StyleBoxFlat.new()
			hi.bg_color = Color(1, 1, 1, 0.35)
			hi.set_corner_radius_all(3)
			draw_style_box(hi, Rect2(rr.position + Vector2(6, 3), Vector2(maxf(0.0, rr.size.x - 12), 3)))
		var fs := int(size.y * 0.56)
		if icon_tex != null:
			var isz := size.y * 0.86
			var tw := K.bold().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			var x0 := (size.x - tw - isz - 4) / 2.0
			draw_texture_rect(icon_tex, Rect2(x0, (size.y - isz) / 2.0, isz, isz), false)
			K.draw_num(self, text, Vector2(x0 + isz + 4, size.y / 2.0), fs, Color8(255, 244, 214), true)
			return
		K.draw_num(self, text, size / 2.0, fs, Color8(255, 244, 214))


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
		while fs > 15 and K.bold().get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > 100.0:
			fs -= 1
		K.draw_num(self, text, Vector2(114, 35), fs)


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


# ---------------------------------------------------------------- 만들기
func _ready() -> void:
	layer = 5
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
	var body := open_dialog("새 버전 있음", 0.5)
	body.add_child(K.label("새 버전 2.0.%d 이 나왔어요.\n다시 설치하지 않고 게임 안에서 바로 받아 바꿀 수 있어요.\n(지금 %s · 저장한 진행은 그대로)" % [v, Updater.version_text()], 21, K.INK, true))
	_update_lbl = K.label("", 20, K.GOLD)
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
	body.add_child(K.label("새 버전을 받았어요. 게임을 다시 켜면 적용돼요.\n(진행은 방금 저장했어요)", 21, K.INK, true))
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
	var box := K.hbox(0)
	star = StarBadge.new()
	star.custom_minimum_size = Vector2(100, 100)
	star.mouse_filter = Control.MOUSE_FILTER_STOP
	star.gui_input.connect(func(e): _click(e, func(): show_msg("레벨 %d · 경험치 %d" % [Game.level, Game.xp])))
	box.add_child(star)
	var bars := K.vbox(3)
	xp_bar = Bar.new()
	xp_bar.custom_minimum_size = Vector2(230, 38)
	xp_bar.col = Color8(84, 182, 246)
	bars.add_child(xp_bar)
	happy_bar = Bar.new()
	happy_bar.custom_minimum_size = Vector2(230, 38)
	happy_bar.icon_tex = Spr.tex("ui/icon_smile")
	happy_bar.col = Color8(250, 196, 64)
	happy_bar.mouse_filter = Control.MOUSE_FILTER_STOP
	happy_bar.gui_input.connect(func(e): _click(e, func(): show_msg("행복도 %d · 새 집은 (주민 + 늘어날 주민) 이상 필요" % Game.happiness())))
	bars.add_child(happy_bar)
	var wp := CountPill.new()
	wp.custom_minimum_size = Vector2(132, 36)
	wp.icon_tex = K.icon("worker", 30).texture
	workers_lbl = wp
	wp.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	wp.mouse_filter = Control.MOUSE_FILTER_STOP
	wp.gui_input.connect(func(e): _click(e, func(): show_msg("주민 %d명 중 %d명 작업 중" % [Game.population(), Game.busy_workers()])))
	bars.add_child(wp)
	box.add_child(bars)
	_corner(box, Control.PRESET_TOP_LEFT, 8, Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_END)


func _click(e: InputEvent, cb: Callable) -> void:
	if _is_click(e):
		cb.call()


## 두 동작을 차례로 하는 콜백
func _seq(a: Callable, b: Callable) -> Callable:
	return func():
		a.call()
		b.call()


func _buy(q: Dictionary, i: int) -> void:
	if Game.buy_step(q, i):
		close_dialog()


func _set_max_zoom(on: bool) -> void:
	Game.allow_max_zoom = on
	island.update_zoom_limits()
	Game.save_game()


func _cycle_zoom() -> void:
	K.set_caption(zoom_btn, "%d%%" % island.cycle_zoom())


func _set_speed(sp: int) -> void:
	Game.speed = sp
	settings_dialog()


func _on_world_reset() -> void:
	quest_sig = "-"
	advisor_queue.clear()


## 손을 뗄 때 한 번만 (터치는 마우스로 흉내 내서 들어옴 — 두 번 눌리지 않게 마우스만 봄)
func _is_click(e: InputEvent) -> bool:
	return e is InputEventMouseButton and not e.pressed and e.button_index == MOUSE_BUTTON_LEFT


var _closed_ms := 0


## 창이 떠 있거나 방금 닫혔으면 섬 탭을 무시
func input_blocked() -> bool:
	return dialog_layer.get_child_count() > 0 or Time.get_ticks_msec() - _closed_ms < 450


func _build_top_right() -> void:
	var row := K.hbox(2)
	for spec in [["gems", "gem"], ["gold", "coin"], ["food", "food"], ["wood", "wood"], ["stone", "stone"]]:
		var k: String = spec[0]
		var p := ResPill.new()
		p.custom_minimum_size = Vector2(202, 64)
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ic := K.icon(spec[1], 40)
		p.add_child(ic)
		ic.position = Vector2(13.5, 15)
		pill_icons[k] = ic
		var plus := K.tex_button("btn_plus", func():
			if k == "gems" or k == "gold":
				not_impl("보석 상점")
			else:
				show_msg("창고 용량 %d · 창고를 짓거나 올리면 늘어나요" % Game.capacity()), 36)
		p.add_child(plus)
		plus.position = Vector2(166, 17)
		row.add_child(p)
		pills[k] = p
	_corner(row, Control.PRESET_TOP_RIGHT, 10, Control.GROW_DIRECTION_BEGIN, Control.GROW_DIRECTION_END)


func _build_quest_column() -> void:
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	quest_col = K.vbox(8)
	sc.add_child(quest_col)
	root.add_child(sc)
	sc.anchor_left = 0; sc.anchor_right = 0; sc.anchor_top = 0; sc.anchor_bottom = 1
	sc.offset_left = 10; sc.offset_right = 86; sc.offset_top = 130; sc.offset_bottom = -108


func _build_bottom_left() -> void:
	var row := K.hbox(6)
	row.add_child(K.square("ic:scroll", 84, quest_book))
	row.add_child(K.square("ic:map", 84, island_dialog))
	row.add_child(K.square("ic:people", 84, func(): not_impl("이웃")))
	row.add_child(K.square("ic:bag", 84, func(): not_impl("가방(보관함)")))
	row.add_child(K.square("ic:trophy", 84, func(): not_impl("업적")))
	_corner(row, Control.PRESET_BOTTOM_LEFT, 10, Control.GROW_DIRECTION_END, Control.GROW_DIRECTION_BEGIN)


func _build_bottom_right() -> void:
	var row := K.hbox(6)
	row.alignment = BoxContainer.ALIGNMENT_END
	var small := K.hbox(6)
	small.size_flags_vertical = Control.SIZE_SHRINK_END
	zoom_btn = K.square("ic:magnifier", 72, _cycle_zoom, 0, "100%")
	speed_btn = K.square("ic:hourglass", 72, settings_dialog, 0, "x10")
	small.add_child(zoom_btn)
	small.add_child(speed_btn)
	small.add_child(K.square("ic:tools", 72, progress_dialog))
	small.add_child(K.square("ic:gear", 72, settings_dialog))
	row.add_child(small)
	var hammer := K.square("ic:hammer", 112, func(): open_store("house"))
	row.add_child(hammer)
	_corner(row, Control.PRESET_BOTTOM_RIGHT, 10, Control.GROW_DIRECTION_BEGIN, Control.GROW_DIRECTION_BEGIN)


func _build_build_bar() -> void:
	build_bar = PanelContainer.new()
	build_bar.add_theme_stylebox_override("panel", K.parchment(18))
	var h := K.hbox(10)
	var hl := K.label("끌거나 탭해서 옮기세요", 19)
	hl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(hl)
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
	h.add_child(K.tex_button("btn_ok", func(): island.confirm_ghost(), 58))
	h.add_child(K.tex_button("btn_no", func(): island.cancel_ghost(), 58))
	build_bar.add_child(h)
	build_bar.visible = false
	root.add_child(build_bar)
	build_bar.grow_horizontal = Control.GROW_DIRECTION_BOTH
	build_bar.grow_vertical = Control.GROW_DIRECTION_BEGIN
	build_bar.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 110)


## 원작 왼쪽 아래 오로라 안내 말풍선
func _build_advisor() -> void:
	var h := K.hbox(6)
	h.alignment = BoxContainer.ALIGNMENT_END
	var face_col := K.vbox(-14)
	var face := _portrait(104)
	adv_face = Label.new()
	face_col.add_child(face)
	var np := PanelContainer.new()
	np.add_theme_stylebox_override("panel", K.box2("nameplate", 14, 12, 14, 12, 14, 2, 14, 4))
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
	var more := K.label("탭해서 계속", 15, Color8(40, 120, 40))
	more.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	bv.add_child(more)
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
	root.add_child(toast)
	toast.grow_horizontal = Control.GROW_DIRECTION_BOTH
	toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 96)


# ---------------------------------------------------------------- 갱신
func _process(delta: float) -> void:
	if toast.visible and Time.get_ticks_msec() / 1000.0 > toast_until:
		toast.visible = false
	hud_timer += delta
	if hud_timer > 0.1:
		hud_timer = 0.0
		update_hud()
	build_bar.visible = not island.ghost.is_empty()


func update_hud() -> void:
	star.level = Game.level
	star.queue_redraw()
	var cur := Game.xp_for_cur()
	var nx := Game.xp_for_next()
	if nx > 0:
		xp_bar.fraction = float(Game.xp - cur) / max(1, nx - cur)
		xp_bar.text = "%d / %d" % [Game.xp, nx]
	else:
		xp_bar.fraction = 1.0
		xp_bar.text = str(Game.xp)
	xp_bar.queue_redraw()
	var need := Game.population() + 1
	happy_bar.fraction = float(Game.happiness()) / max(1, need)
	happy_bar.text = "%d / %d" % [Game.happiness(), need]
	happy_bar.queue_redraw()
	workers_lbl.text = "%d / %d" % [Game.free_workers(), Game.population()]
	pills["gems"].text = "%d" % _shown("gems", Game.gems)
	pills["gold"].text = "%s" % Data.fmt_num(_shown("gold", Game.gold))
	pills["food"].text = "%d/%d" % [_shown("food", Game.food), Game.capacity()]
	pills["wood"].text = "%d/%d" % [_shown("wood", Game.wood), Game.capacity()]
	pills["stone"].text = "%d/%d" % [_shown("stone", Game.stone), Game.capacity()]
	K.set_caption(speed_btn, "x%d" % Game.speed)
	K.set_caption(zoom_btn, "%d%%" % int(round(island.cam.zoom.x * 100)))
	var sig := ",".join(PackedStringArray(Game.quest_order))
	if sig != quest_sig:
		quest_sig = sig
		_rebuild_quest_column()
		for qid in Game.quest_order:
			if not (qid in Game.seen_quests):
				Game.seen_quests.append(qid)
				advisor_queue.append(Data.quest_by_id[qid])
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
const PORTRAITS := {"aurora": "girl", "professor": "explorer", "shaman": "shaman", "jamboa": "jamboa"}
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
		return Spr.tex("ui/sign_explore")
	if str(s["target"]) == "murlod":
		for mn in ["npc/murlod_s0", "npc/murlod_idle0", "people/murlod", "obstacles/murlod"]:
			if ResourceLoader.exists("res://assets/sprites2d/%s.png" % mn):
				return Spr.tex(mn)
	var t: String = str(s["target"]).split("|")[0]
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


func _rebuild_quest_column() -> void:
	for c in quest_col.get_children():
		c.queue_free()
	for qid in Game.quest_order:
		var q: Dictionary = Data.quest_by_id[qid]
		var b := K.square(_quest_tex(q), 68, func(): quest_dialog(q))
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


func next_advisor() -> void:
	if advisor_queue.is_empty():
		advisor.visible = false
		return
	var q: Dictionary = advisor_queue.pop_front()
	var g: Dictionary = Data.givers.get(q["giver"], {})
	adv_name.text = g.get("name", "오로라")
	if adv_portrait != null and adv_portrait.has_meta("portrait"):
		var fp := "res://assets/sprites2d/faces/%s.png" % str(PORTRAITS.get(str(q["giver"]), "girl"))
		if ResourceLoader.exists(fp):
			adv_portrait.texture = load(fp)
	adv_title.text = q["title"]
	adv_text.text = K.kr(q["desc"])
	var was := advisor.visible
	advisor.visible = true
	if not was:
		K.pop_in(advisor, 0.8)


# ---------------------------------------------------------------- 섬에서 탭
func on_building_tap(b: Dictionary) -> void:
	if b["state"] == "ready":
		Game.collect(b)
	elif Game.wish_ready(b):
		Game.grant_wish(b)
	elif Game.tax_ready(b):
		Game.collect_tax(b)
	else:
		building_dialog(b)


func on_obstacle_tap(o: Dictionary) -> void:
	var d := Game.odef(o)
	if not Game.is_unlocked(int(o["x"]), int(o["y"])):
		expansion_dialog(Game.territory_at(int(o["x"]), int(o["y"])))
		return
	if not d["implemented"]:
		not_impl("%s 치우기" % d["name"])
		return
	if d["cost"].is_empty() and int(d["workers"]) <= 1:
		Game.work_obstacle(o)
		return
	var dlg := open_dialog(str(d["name"]), 0.46)
	var first := not bool(o.get("done1", false))
	var rw: Dictionary = d["firstReward"] if (first and not d["firstReward"].is_empty()) else d["reward"]
	if first and float(d["firstTime"]) > 0.0:
		dlg.add_child(K.label("처음 탐험", 18, K.GOLD))
	var pic := Spr.obstacle(str(o["type"]), int(o.get("uid", 0)))
	var top := K.hbox(18)
	top.alignment = BoxContainer.ALIGNMENT_CENTER
	if pic != null:
		top.add_child(K.tex_rect(pic, 120, 110))
	var info := K.vbox(6)
	info.add_child(K.label("비용", 18, K.SUB))
	var cr := K.res_row(Game._first_cost(o, d), 22)
	cr.add_child(K.chip("worker", str(int(d["workers"])), 22))
	cr.add_child(K.chip("hourglass", Data.fmt_time(Game._first_time(o, d)), 22))
	info.add_child(cr)
	info.add_child(K.label("얻는 것", 18, K.SUB))
	info.add_child(K.res_row(rw, 22))
	top.add_child(info)
	dlg.add_child(top)
	var ac := _action(d["action"], Game.obstacle_block(o), "teal", _seq(func(): Game.work_obstacle(o), close_dialog))
	ac.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	dlg.add_child(ac)


# ---------------------------------------------------------------- 창 공통
## 가운데 창을 열고 내용 상자(VBox)를 돌려줌
func open_dialog(title: String, width_frac: float = 0.56, blue: bool = false) -> VBoxContainer:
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
	trow.add_child(K.close_button(close_dialog, 54))
	v.add_child(trow)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size = Vector2(w - 40, 120)
	var body := K.vbox(10)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	v.add_child(sc)
	panel.add_child(v)
	cc.add_child(panel)
	_fit(sc, body, vs.y * 0.66)
	K.pop_in(panel)
	return body


func _fit(sc: ScrollContainer, body: Control, max_h: float) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	if is_instance_valid(sc) and is_instance_valid(body):
		sc.custom_minimum_size.y = min(body.size.y + 4, max_h)


func _clear_dialog() -> void:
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
func _action(t: String, block: String, kind: String, cb: Callable, size: int = 20, show_block: bool = true) -> Control:
	if block == "":
		return K.button(t, kind, size, cb)
	if not show_block:
		return K.button(t, "gray", size, func(): show_msg(block))
	var v := K.vbox(2)
	v.add_child(K.button(t, "gray", size, func(): show_msg(block)))
	var l := K.label(block, 17, K.RED_TXT, true)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	return v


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


## 2열 격자 (원작: 비용·수입 칸 안에 두 개씩)
func _item_grid(items: Array, w: float, size: int = 21) -> GridContainer:
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 0)
	g.add_theme_constant_override("v_separation", 0)
	g.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for it in items:
		var c := _item(str(it[0]), int(it[1]), size)
		c.custom_minimum_size = Vector2(w / 2.0, 0)
		g.add_child(c)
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
	panel.add_theme_stylebox_override("panel", K.box2("win_info", 24, 24, 24, 24, int(18 * S * 1.5), int(8 * S * 1.5), int(18 * S * 1.5), int(14 * S * 1.5)))
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.custom_minimum_size = Vector2(w, 0)
	var v := K.vbox(int(4))
	var trow := K.hbox(0)
	var left := Control.new(); left.custom_minimum_size = Vector2(110, 0)
	if move_cb.is_valid():
		var mb := K.button("옮기기", "teal", 16, move_cb)
		mb.custom_minimum_size = Vector2(100, 34)
		mb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		left.add_child(mb)
		mb.position = Vector2(0, 2)
	trow.add_child(left)
	var tl := _t(title, 22, K.INK)
	tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	trow.add_child(tl)
	var rsp := Control.new(); rsp.custom_minimum_size = Vector2(110, 40)
	var xb := K.close_button(close_dialog, 56)
	rsp.add_child(xb)
	xb.position = Vector2(110 - 30, -26)   # 원작처럼 창 모서리에 걸침
	trow.add_child(rsp)
	v.add_child(trow)
	var body := K.vbox(int(2))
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
	var k: float = minf(1.0, minf((full.x - 40.0) / need.x, (full.y - 62.0) / need.y))   # 위로 걸친 X 자리까지 뺌
	if k < 1.0:
		host.pivot_offset = host.size / 2.0
		host.scale = Vector2(k, k)
		host.position.y += 12.0


## 카드 하나 (원작 거래·업그레이드 카드 공통 틀)
func _card(w: float, time_s: float, pic: Control, cost: Array, gain: Array, btn: Control, extra: Control = null) -> Control:
	var h := w * 214.0 / 330.0
	var c := Control.new()
	c.custom_minimum_size = Vector2(w, h)
	c.mouse_filter = Control.MOUSE_FILTER_PASS
	var bg := TextureRect.new()
	bg.texture = load("res://assets/sprites2d/ui2/card_deal.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_SCALE   # 카드 크기를 그림 비율 그대로 잡았으므로 찌그러지지 않음
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_place(c, bg, Vector2.ZERO, Vector2(w, h))
	var lw := w * 97.0 / 330.0
	var rx := lw + w * 0.035
	var rw := w - rx - w * 0.02
	var fs: int = int(round(w / 18.0))   # 카드 폭에 맞춘 글자 크기 (원작 비율)
	# 왼쪽 칸: 모래시계 + 시간, 아래 큰 그림
	var tr := K.hbox(6)
	tr.add_child(K.icon("hourglass", int(fs * 1.3)))
	var tl := _t(Data.fmt_time(time_s), fs if Data.fmt_time(time_s).length() <= 5 else int(fs * 0.9), CREAM_TXT)
	tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	tr.add_child(tl)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_place(c, tr, Vector2(w * 0.03, h * 0.035))
	if pic != null:
		var ps := Vector2(lw * 0.8, h * 0.4)
		_place(c, pic, Vector2((lw - ps.x) / 2.0, h * 0.22), ps)
	# 비용 띠 + 칸
	for hd in [["비용", 0.0, 0.103], ["수입" if extra == null else "효과", 0.336, 0.435]]:
		if hd[0] == "수입" and gain.size() == 0 and extra == null:
			continue
		var hl := _t(hd[0], fs - 4, GOLD_HEAD)
		var bh: float = h * (float(hd[2]) - float(hd[1]))
		var lh: float = hl.get_combined_minimum_size().y
		_place(c, hl, Vector2(rx + w * 0.02, h * float(hd[1]) + (bh - lh) / 2.0 + (1.0 if hd[1] == 0.0 else 0.0)))
	for gd in [[cost, 0.105, 0.336], [gain, 0.437, 0.645]]:   # 띠 사이 칸 안에 딱 맞게 (두 줄이면 글자를 조금 줄임), 세로 가운데
		if gd[0].is_empty():
			continue
		var room: float = h * (float(gd[2]) - float(gd[1]))
		var gs := fs
		var gr := _item_grid(gd[0], rw, gs)
		while gr.get_combined_minimum_size().y > room and gs > 13:
			gr.free(); gs -= 1
			gr = _item_grid(gd[0], rw, gs)
		_place(c, gr, Vector2(rx + w * 0.01, h * float(gd[1]) + (room - gr.get_combined_minimum_size().y) / 2.0))
	if extra != null:
		_place(c, extra, Vector2(rx + w * 0.02, h * 0.46), Vector2(rw, h * 0.18))
	# 아래 칸 가운데 넓은 버튼
	var bs := Vector2(w * 0.67, h * 0.205)
	btn.custom_minimum_size = bs
	_place(c, btn, Vector2((w - bs.x) / 2.0, h * 0.655 + (h * 0.345 - bs.y) / 2.0), bs)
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


func building_dialog(b: Dictionary) -> void:
	var d := Game.bdef(b)
	var lv := int(b["level"])
	var has_deals: bool = d["deals"].size() > 0 and lv >= 1
	var w := (CARD_W * 2 + 24 * S + 40 * S) if has_deals else (CARD_W * 1.25 + 60 * S)
	var title := "%s%s" % [d["name"], ("  레벨 %d" % lv) if lv > 0 else ""]
	var body := _window(title, w, _seq(close_dialog, func(): island.start_move(b)))
	# 진행 중
	if b["state"] in ["construct", "upgrade", "deal"]:
		var what := "건설 중" if b["state"] == "construct" else ("업그레이드 중" if b["state"] == "upgrade" else "%s 진행 중" % Game.current_deal(b).get("name", "작업"))
		var row := K.hbox(12)
		row.alignment = BoxContainer.ALIGNMENT_CENTER
		row.add_child(K.icon("hourglass", 34))
		var l := _t("%s · %s 남음" % [what, Data.fmt_time(float(b["jobEnd"]) - Game.clock)], 22, K.INK)
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(l)
		var sb := K.button("즉시 완료 · 보석 %d" % Game.speed_up_cost(b), "orange", 18, _seq(func(): Game.speed_up(b), close_dialog))
		sb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(sb)
		body.add_child(row)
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
			info.add_child(_t("/ %s" % Data.fmt_time(t["time"]), 22, K.SUB))
			if b["state"] == "idle":
				var tl := float(b["taxAt"]) - Game.clock
				info.add_child(_t("다음 세금 " + Data.fmt_time(tl) if tl >= 1.0 else "곧 세금이 나와요", 20, K.SUB))
	if info.get_child_count() > 0:
		body.add_child(info)
	if has_deals:
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation", int(24 * S))
		grid.add_theme_constant_override("v_separation", 0)
		for deal in d["deals"]:
			grid.add_child(_deal_card(b, deal))
		var gc := CenterContainer.new()
		gc.add_child(grid)
		body.add_child(gc)
		if lv < d["levels"].size():
			body.add_child(_upgrade_band(b, d, lv, w))
	elif lv >= 1 and lv < d["levels"].size():
		var ut := _t("업그레이드: 레벨 %d" % (lv + 1), 22, K.INK)
		ut.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(ut)
		var cc := CenterContainer.new()
		cc.add_child(_upgrade_card(b, d, lv, CARD_W * 1.25))
		body.add_child(cc)
		var ub := Game.upgrade_block(b)
		if ub != "":
			var bl := _t(K.kr(ub), 22, K.RED_TXT)
			bl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			bl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			bl.custom_minimum_size = Vector2(CARD_W * 1.25, 0)
			var bc := CenterContainer.new(); bc.add_child(bl)
			body.add_child(bc)
	elif lv >= d["levels"].size() and lv > 0:
		var mx := _t("최대 레벨이에요", 20, K.SUB)
		mx.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(mx)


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
	v.add_child(_card(CARD_W, float(deal["time"]), _pic(tex) if tex != null else null, cost, _pairs(deal["reward"]), btn))
	return v


func _upgrade_card(b: Dictionary, d: Dictionary, lv: int, w: float) -> Control:
	var l2: Dictionary = d["levels"][lv]
	var cost := _pairs(l2["cost"])
	cost.append(["workers", int(l2["workers"])])
	var gain := _pairs(l2["reward"])
	var extra: Control = null
	if int(l2["capacity"]) > 0:
		extra = _t("용량 %d" % int(l2["capacity"]), int(round(w / 18.0)), CREAM_TXT)
		gain = []
	elif gain.is_empty():
		extra = _t("%s 레벨 %d" % [d["name"], lv + 1], int(round(w / 18.0)), CREAM_TXT)
	var pic := _pic(Spr.tex("ui/s_up"))
	var btn := _btn("업그레이드: 레벨 %d" % (lv + 1), Game.upgrade_block(b), "teal", _seq(func(): Game.upgrade(b), close_dialog), 22)
	return _card(w, float(l2["time"]), pic, cost, gain, btn, extra)


## 거래 건물 아래 빨간 띠 (원작: 왼쪽 건물 그림 + 설명 + 오른쪽 주황 버튼)
func _upgrade_band(b: Dictionary, d: Dictionary, lv: int, w: float) -> Control:
	var l2: Dictionary = d["levels"][lv]
	var v := K.vbox(0)
	var ut := _t("업그레이드 - 레벨 %d" % (lv + 1), 22, K.INK)
	ut.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(ut)
	var bw := w - 40 * S
	var bh := 135.0 * S
	var band := Control.new()
	band.custom_minimum_size = Vector2(bw, bh)
	var bg := Panel.new()
	bg.add_theme_stylebox_override("panel", K.box2("band_upgrade", 18, 18, 18, 18, 0, 0, 0, 0))
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_place(band, bg, Vector2.ZERO, Vector2(bw, bh))
	var bt: Texture2D = Spr.building(d["id"], lv + 1)
	if bt != null:
		var pw := 210.0 * S
		_place(band, _pic(bt), Vector2(12 * S, -40 * S), Vector2(pw, bh + 36 * S))   # 원작처럼 띠 위로 살짝 튀어나옴
	var ub := Game.upgrade_block(b)
	var mid := K.vbox(2)
	mid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var r1 := K.hbox(9)
	for it in _pairs(l2["cost"]):
		r1.add_child(_item(it[0], it[1], 19))
	r1.add_child(K.icon("hourglass", 24)); r1.add_child(_t(Data.fmt_time(l2["time"]), 19, CREAM_TXT))
	r1.add_child(_item("workers", int(l2["workers"]), 19))
	mid.add_child(r1)
	var desc := ("필요: " + ub) if ub != "" else ("다음 레벨에서 거래가 더 좋아져요")
	var dl := _t(K.kr(desc), 18, Color8(255, 226, 170))
	dl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dl.custom_minimum_size = Vector2(bw * 0.46, 0)
	mid.add_child(dl)
	_place(band, mid, Vector2(250 * S, 14 * S))
	var bs := Vector2(320 * S, 88 * S)
	var btn := _btn("업그레이드", ub, "orange", _seq(func(): Game.upgrade(b), close_dialog), 24)
	_place(band, btn, Vector2(bw - bs.x - 14 * S, (bh - bs.y) / 2.0), bs)
	v.add_child(band)
	return v


# ---------------------------------------------------------------- 상점 (원작처럼 아래쪽 카드 패널)
const STORE_TABS := [["house", "house"], ["production", "production"], ["trade", "trade"], ["social", "social"],
	["storage", "storage"], ["decor", "decor"], ["special", "special"]]


func open_store(tab: String) -> void:
	close_dialog()
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.25)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	dialog_layer.add_child(dim)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.gui_input.connect(func(e): _click(e, close_dialog))
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", K.box2("store_panel", 24, 40, 24, 20, 16, 4, 16, 10))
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
		tabs.add_child(K.tab(t[1], id == tab, func(): open_store(id)))
	tsc.add_child(tabs)
	top.add_child(tsc)
	top.add_child(K.close_button(close_dialog, 50))
	v.add_child(top)
	var sc := ScrollContainer.new()
	sc.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size = Vector2(0, 312)
	var cards := K.hbox(14)
	cards.alignment = BoxContainer.ALIGNMENT_CENTER
	cards.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var list: Array = []
	for d in Data.buildings:
		if d["category"] == tab and d["buildable"]:
			list.append(d)
	if tab == "special" or list.is_empty():
		var l := K.label("준비 중이에요", 24, K.SUB)
		l.custom_minimum_size = Vector2(300, 200)
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		cards.add_child(l)
	for d in list:
		cards.add_child(_store_card(d))
	sc.add_child(cards)
	v.add_child(sc)
	panel.add_child(v)
	dim.add_child(panel)
	var rs := StyleBoxFlat.new()   # 다른 창과 같은 놋쇠 테두리 (창 가장자리에)
	rs.draw_center = false; rs.set_border_width_all(5); rs.border_color = Color8(216, 171, 74); rs.set_corner_radius_all(26)
	rs.shadow_color = Color8(100, 63, 4, 200); rs.shadow_size = 2
	panel.draw.connect(func(): panel.draw_style_box(rs, Rect2(Vector2.ZERO, panel.size)))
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
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", K.box2("store_card", 18, 18, 18, 84, 10, 8, 10, 8))
	p.custom_minimum_size = Vector2(220, 300)
	p.mouse_filter = Control.MOUSE_FILTER_STOP
	var v := K.vbox(2)
	var nm := K.label(d["name"], 22, K.INK_DARK)
	nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(nm)
	var picbox := Control.new()
	picbox.custom_minimum_size = Vector2(200, 168)
	picbox.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	picbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pt := Spr.building(d["id"], 1)
	if pt != null:
		var pic := K.tex_rect(pt, 196, 150)
		picbox.add_child(pic)
		pic.position = Vector2(2, 0); pic.size = Vector2(196, 150)
		if not d["implemented"]:   # 아직 못 짓는 건물은 그림자 그림으로 궁금하게
			pic.modulate = Color(0.32, 0.2, 0.12, 0.75)
	# 그림 오른쪽 아래 큰 숫자 (원작: 주민·행복 같은 효과)
	var eff := ""
	var eff_ic := ""
	if int(l["villagers"]) > 0:
		eff = "+%d" % int(l["villagers"]); eff_ic = "worker"
	elif int(l["happiness"]) > 0:
		eff = "+%d" % int(l["happiness"]); eff_ic = "smile"
	var mc := Game.max_count(d)
	if eff != "":
		var ch := K.chip(eff_ic, eff, 26, Color.WHITE, true)
		picbox.add_child(ch)
		ch.position = Vector2(110, 128)
	if mc >= 0:
		var cl := K.label("%d/%d" % [Game.count(d["id"]), mc], 18, K.SUB)
		picbox.add_child(cl)
		cl.position = Vector2(4, 140)
	v.add_child(picbox)
	var price := CenterContainer.new()
	price.custom_minimum_size = Vector2(0, 80)
	if block != "":
		var bl := K.label(block, 17, K.RED_TXT, true)
		bl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		bl.custom_minimum_size = Vector2(196, 0)
		price.add_child(bl)
		p.modulate = Color(0.85, 0.85, 0.85)
	else:
		price.add_child(K.res_row(l["cost"], 24, K.INK_DARK))
	v.add_child(price)
	p.add_child(v)
	p.gui_input.connect(func(e):
		_click(e, func():
			if block != "":
				show_msg(block)
			else:
				close_dialog()
				island.start_ghost(d)))
	return p

# ---------------------------------------------------------------- 퀘스트 (원작의 파란 창)
func quest_dialog(q: Dictionary) -> void:
	_clear_dialog()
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
	col.mouse_filter = Control.MOUSE_FILTER_STOP
	# 위: 초상 + 이름표 / 말풍선(제목 + 설명)
	var head := K.hbox(10)
	var fc := K.vbox(-16)
	fc.add_child(_ring_portrait(150, str(q["giver"])))
	var g: Dictionary = Data.givers.get(q["giver"], {})
	var np := PanelContainer.new()
	np.add_theme_stylebox_override("panel", K.box2("nameplate", 14, 12, 14, 12, 14, 2, 14, 4))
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
		row.add_theme_stylebox_override("panel", K.box2("quest_bar", 118, 18, 18, 18, 8, 6, 16, 6))
		var h := K.hbox(22)
		var slot := K.vbox(0)
		slot.custom_minimum_size = Vector2(98, 78)
		slot.add_child(K.tex_rect(_step_tex(s), 84, 56))
		var cnt := K.label("%d/%d" % [min(pr, int(s["count"])), int(s["count"])], 18, K.GREEN_TXT if ok else K.INK_DARK)
		cnt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		slot.add_child(cnt)
		h.add_child(slot)
		var tl := K.label(s["text"], 22, Color8(170, 240, 120) if ok else Color.WHITE, true)
		tl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var tm := MarginContainer.new()   # 왼쪽 그림 칸과 글자 사이 숨 쉴 틈
		tm.add_theme_constant_override("margin_left", 14)
		tm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tm.add_child(tl)
		h.add_child(tm)
		if not ok and q["implemented"]:
			if s["type"] != "upgrade":
				var gb := K.button("", "orange", 18, func(): _buy(q, i))
				var gc := K.chip("gem", str(Game.step_gem_cost(q, i)), 22, Color.WHITE, true)
				gb.add_child(gc)
				gc.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
				gc.grow_horizontal = Control.GROW_DIRECTION_BOTH; gc.grow_vertical = Control.GROW_DIRECTION_BOTH
				gc.offset_top = -2; gc.offset_bottom = -2
				gb.custom_minimum_size = Vector2(110, 52)
				gb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
				h.add_child(gb)
			var fb := K.tex_button2("btn_find", func(): _find(s), 84, 64)
			fb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(fb)
		row.add_child(h)
		col.add_child(row)
	if not q["implemented"]:
		var cr := CenterContainer.new()
		cr.add_child(K.button("건너뛰기 (보상 없음)", "orange", 20, _seq(func(): Game.complete_quest(q, false), close_dialog)))
		col.add_child(cr)
	cc.add_child(col)
	var close := K.close_button(close_dialog, 56)
	close.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	head.add_child(close)
	dim.gui_input.connect(func(e): _click(e, close_dialog))
	K.pop_in(col)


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

func _find(s: Dictionary) -> void:
	close_dialog()
	var targets := str(s["target"]).split("|")
	match s["type"]:
		"build":
			if Data.building_defs.has(s["target"]):
				open_store(Data.building_defs[s["target"]]["category"])
		"clear", "gather":
			var best: Dictionary = {}
			var bd := 1e9
			var sa := Data.start_area
			for o in Game.obstacles.values():
				if o["type"] in targets and Game.is_unlocked(int(o["x"]), int(o["y"])):
					var dd: float = abs(int(o["x"]) - (sa.position.x + 12)) + abs(int(o["y"]) - (sa.position.y + 12))
					if dd < bd:
						bd = dd; best = o
			if not best.is_empty():
				island.center_on(int(best["x"]) + 0.5, int(best["y"]) + 0.5)
				island.point_at("o", int(best["uid"]))
			else:
				show_msg("근처에 대상이 없어요")
		_:
			for b in Game.buildings:
				if b["type"] == s["target"]:
					var d := Game.bdef(b)
					island.center_on(int(b["x"]) + d["w"] / 2.0, int(b["y"]) + d["h"] / 2.0)
					island.point_at("b", int(b["uid"]))
					return
			if Data.building_defs.has(s["target"]):
				open_store(Data.building_defs[s["target"]]["category"])


func quest_book() -> void:
	var body := open_dialog("퀘스트", 0.6, true)
	if Game.quest_order.is_empty():
		var pc := CenterContainer.new()
		pc.add_child(_ring_portrait(120, "aurora"))
		body.add_child(pc)
		var el := K.label("지금은 부탁할 일이 없어요. 마을을 마음껏 꾸며 보세요!", 22, K.INK, true)
		el.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(el)
	for qid in Game.quest_order:
		var q: Dictionary = Data.quest_by_id[qid]
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", K.box2("quest_bar", 118, 18, 18, 18, 8, 6, 16, 6))
		row.mouse_filter = Control.MOUSE_FILTER_STOP
		var h := K.hbox(22)
		h.add_child(K.tex_rect(_quest_tex(q), 98, 62))
		var tl := K.label(q["title"], 22, Color.WHITE if q["implemented"] else Color8(190, 200, 210), true)
		tl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		h.add_child(tl)
		row.add_child(h)
		row.gui_input.connect(func(e): _click(e, func(): quest_dialog(q)))
		body.add_child(row)


func quest_done_dialog(q: Dictionary) -> void:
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


## 꽃잎과 별이 쏟아지고 주민들이 폴짝폴짝
func _celebrate() -> void:
	island.cheer(4.0)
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
	var names := PackedStringArray()
	for d in Data.buildings:
		if int(d["reqLevel"]) == lv and d["buildable"]:
			names.append(str(d["name"]))
	if names.size() > 0:
		var a := K.label("새로 열린 건물", 18, K.GOLD)
		a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(a)
		var b := K.label("   ".join(names), 20, K.INK, true)
		b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		body.add_child(b)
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
func island_dialog() -> void:
	var body := open_dialog("섬 지도", 0.5)
	for isl in Data.islands:
		var here: bool = isl.get("id", "") == "ancients"
		var open: bool = isl.get("implemented", false)
		body.add_child(_action("%s  ·  %s" % [isl.get("name", ""), "지금 있는 섬" if here else ("갈 수 있어요" if open else "준비 중")],
			"" if open else "아직 갈 수 없는 섬이에요", "teal" if here else "gray", close_dialog, 20, false))


func expansion_dialog(t: Dictionary) -> void:
	var body := open_dialog("영토 확장", 0.5)
	if t.is_empty():
		body.add_child(K.label("아직 구름에 가려진 땅이에요", 22))
		return
	var tn := K.label("%s  (%s)" % [t["name"], t["size"]], 26)
	tn.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body.add_child(tn)
	var exploring: bool = not Game.explore.is_empty() and Game.explore["tid"] == t["id"]
	if exploring:
		var left := "일꾼이 가는 중" if Game.is_waiting(Game.explore) else Data.fmt_time(float(Game.explore["jobEnd"]) - Game.clock) + " 남음"
		var ec := K.chip("magnifier", "탐험 중 · " + left, 21, K.GOLD)
		ec.alignment = BoxContainer.ALIGNMENT_CENTER
		body.add_child(ec)
	else:
		var er := K.res_row({"gold": int(t["gold"])}, 22)
		er.alignment = BoxContainer.ALIGNMENT_CENTER
		er.add_child(K.chip("worker", str(int(t["workers"])), 22))
		er.add_child(K.chip("hourglass", Data.fmt_time(t["time"]), 22))
		body.add_child(er)
		body.add_child(_action("탐험하기", Game.explore_block(t), "green", _seq(func(): Game.start_explore(t), close_dialog)))
	var gem_block := ""
	if not Game.territory_adjacent(t):
		gem_block = "연 땅과 맞닿은 영토부터 탐험할 수 있어요"
	elif Game.gems < int(t["gems"]):
		gem_block = "보석 %d개 필요" % int(t["gems"])
	body.add_child(_action("바로 열기  보석 %d" % int(t["gems"]), gem_block, "orange", _seq(func(): Game.explore_now(t), close_dialog)))


func progress_dialog() -> void:
	var body := open_dialog("개발 현황")
	for f in Data.features:
		var ok: bool = f.get("implemented", false)
		body.add_child(K.label("%s  %s" % ["완료" if ok else "준비 중", f.get("name", "")], 19, K.GREEN_TXT if ok else K.SUB))
	body.add_child(_section("자원"))
	var parts := PackedStringArray()
	for r in Data.resources:
		parts.append("%s%s" % [r["name"], "" if r["implemented"] else "(준비 중)"])
	body.add_child(K.label("  ".join(parts), 18, K.INK, true))
	body.add_child(K.label("고도(Godot 4.3)판 · 예전 안드로이드판은 legacy-android 브랜치", 15, Color.GRAY, true))


func settings_dialog() -> void:
	var body := open_dialog("설정")
	body.add_child(_section("시간 배속 (테스트용)"))
	var row := K.hbox(8)
	for s in Game.SPEEDS:
		var sp: int = s
		row.add_child(K.button("x%d" % sp, "orange" if Game.speed == sp else "brown", 20, func(): _set_speed(sp)))
	body.add_child(row)
	body.add_child(_section("화면"))
	body.add_child(K.switch_row("더 멀리까지 축소하기", Game.allow_max_zoom, _set_max_zoom))
	body.add_child(K.switch_row("전체 화면 (위아래 시스템 줄 숨김)", _cfg_get("display", "fullscreen", true), _set_fullscreen))
	var ur0 := K.hbox(8)
	ur0.add_child(K.label("UI 크기", 20))
	for v in UI_SCALES:
		var vb := K.button("%d%%" % int(round(v * 100)), "green" if abs(v - ui_scale) < 0.01 else "brown", 18)
		vb.pressed.connect(func():
			_set_ui_scale(v)
			for ch in ur0.get_children():
				if ch is Button:
					ch.modulate = Color.WHITE
			vb.modulate = Color(0.7, 1.0, 0.7))
		ur0.add_child(vb)
	body.add_child(ur0)
	body.add_child(_section("업데이트"))
	var ur := K.hbox(12)
	ur.add_child(K.label("지금 버전 " + Updater.version_text(), 20))
	ur.add_child(K.button("새 버전 확인", "teal", 18, func():
		_update_manual = true
		Updater.check()))
	body.add_child(ur)
	body.add_child(_section("소리"))
	for spec in [["배경음악", Snd.music_on, "music"], ["효과음", Snd.sfx_on, "sfx"]]:
		body.add_child(K.switch_row(spec[0], spec[1], Snd.set_music if spec[2] == "music" else Snd.set_sfx))
	body.add_child(_section("테스트 도구"))
	body.add_child(K.button("금화 500 · 음식 100 · 나무 100 받기", "teal", 20, _seq(func(): Game.give({"gold": 500, "food": 100, "wood": 100}), close_dialog)))
	body.add_child(K.button("보석 20 받기", "teal", 20, _seq(func(): Game.give({"gems": 20}), close_dialog)))
	body.add_child(K.button("다음 레벨까지 경험치", "teal", 20, func():
		var nx := Game.xp_for_next()
		if nx > 0:
			Game.give({"xp": nx - Game.xp})
		close_dialog()))
	body.add_child(_section("저장"))
	body.add_child(K.button("새 게임 (진행 삭제)", "orange", 20, _confirm_new_game))


func _confirm_new_game() -> void:
	var body := open_dialog("정말 처음부터 시작할까요?", 0.42)
	var row := K.hbox(12)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(K.button("새 게임", "orange", 21, _seq(close_dialog, Game.reset_game)))
	row.add_child(K.button("취소", "teal", 21, close_dialog))
	body.add_child(row)


func not_impl(name_: String) -> void:
	var body := open_dialog("아직 준비 중", 0.46)
	body.add_child(K.label(K.kr("%s 기능은 아직 준비 중이에요. 조금만 기다려 주세요!" % name_), 20, K.INK, true))
	(body.get_child(0) as Label).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
