extends RefCounted
## 원작풍 UI 조각 모음 — 원작 영상의 화풍(놋쇠 테 어두운 창, 광택 청록 타일, 베이지 말풍선, 손그림 아이콘)을
## 참고해 새로 그린 텍스처(tools/sprites/ui_html)를 씀

const INK := Color8(84, 54, 24)           # 밝은 양피지 창 위 글씨 (진한 갈색)
const INK_DARK := Color8(74, 50, 22)      # 베이지 말풍선 위 글씨
const SUB := Color8(132, 96, 52)          # 보조 글씨
const CREAM := Color8(250, 238, 210)      # 어두운 나무 카드 위 글씨
const PARCH := Color8(247, 232, 196)
const PARCH_DARK := Color8(232, 210, 160)
const PARCH_EDGE := Color8(140, 92, 44)
const BLUE := Color8(30, 70, 110)
const BLUE_DARK := Color8(20, 48, 80)
const BLUE_ROW := Color8(36, 84, 128)
const GOLD := Color8(178, 98, 20)
const GOLD_LIGHT := Color8(255, 214, 96)
const PILL := Color8(78, 48, 26)
const PILL_EDGE := Color8(40, 24, 10)
const GREEN_TXT := Color8(62, 132, 30)
const GREEN_LIGHT := Color8(160, 236, 100)
const RED_TXT := Color8(196, 56, 36)
const OUTLINE := Color8(52, 28, 14)


static func box(bg: Color, edge: Color, radius: int = 16, border: int = 3, pad: int = 12) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = edge
	sb.set_border_width_all(border)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = pad
	sb.content_margin_right = pad
	sb.content_margin_top = pad * 0.7
	sb.content_margin_bottom = pad * 0.7
	sb.shadow_color = Color(0, 0, 0, 0.25)
	sb.shadow_size = 4
	sb.shadow_offset = Vector2(0, 3)
	sb.anti_aliasing = true
	return sb


## 그림으로 된 9칸 늘이기 테두리
static func tex_box(name: String, margin: int, pad: int = 14, modulate: Color = Color.WHITE) -> StyleBox:
	var path := "res://assets/sprites/ui/%s.png" % name
	if not ResourceLoader.exists(path):
		return box(Color8(30, 24, 16, 230), Color8(180, 140, 70), 14, 3, pad)
	var sb := StyleBoxTexture.new()
	sb.texture = load(path)
	sb.texture_margin_left = margin
	sb.texture_margin_right = margin
	sb.texture_margin_top = margin
	sb.texture_margin_bottom = margin
	sb.content_margin_left = pad
	sb.content_margin_right = pad
	sb.content_margin_top = pad * 0.75
	sb.content_margin_bottom = pad * 0.75
	sb.modulate_color = modulate
	return sb


## 새 UI 그림(sprites2d/ui2) 9칸 상자: 가운데가 단색이라 늘려도 찌그러지지 않음
static func box2(name: String, ml: int, mt: int, mr: int, mb: int, pl: int, pt: int, pr: int, pb: int, scale: float = 1.0) -> StyleBox:
	var path := "res://assets/sprites2d/ui2/%s.png" % name
	if not ResourceLoader.exists(path):
		return box(Color8(233, 220, 184), Color8(201, 162, 74), 16, 3, 12)
	var sb := StyleBoxTexture.new()
	sb.texture = Spr.tex("ui2/" + name)
	sb.texture_margin_left = ml; sb.texture_margin_top = mt
	sb.texture_margin_right = mr; sb.texture_margin_bottom = mb
	sb.content_margin_left = pl; sb.content_margin_top = pt
	sb.content_margin_right = pr; sb.content_margin_bottom = pb
	return sb


## 새 창: 얇은 나무 테두리에 모서리만 잎과 끈. 잎은 창 밖으로 조금 나옴
static func _win() -> StyleBox:
	var sb := box2("win_info", 42, 42, 42, 42, 24, 14, 24, 20)
	if sb is StyleBoxTexture: sb.set_expand_margin_all(9.0)
	return sb


## 종이 칸 (목록 한 줄·작은 카드). dim: 아직이거나 끝난 것
static func card_box(dim := false, low := false) -> StyleBox:
	var sb := box2("card_cream_s" if low else "card_cream", 22, 22, 22, 22, 0, 0, 0, 0)
	if dim and sb is StyleBoxTexture: (sb as StyleBoxTexture).modulate_color = Color(0.86, 0.82, 0.75)
	return sb


## 큰 창: 놋쇠 테두리 + 어두운 반투명 안쪽
static func parchment(_radius: int = 18) -> StyleBox:
	return _win()


## 퀘스트 창 바탕 (테두리 없이 옅게)
static func blue_panel(_radius: int = 18) -> StyleBox:
	return _win()


## 베이지 말풍선 (글씨는 INK_DARK)
static func speech2() -> StyleBox:
	return box2("speech", 40, 18, 18, 18, 50, 12, 22, 12)


static func speech(pad: int = 16) -> StyleBox:
	var sb := tex_box("speech", 29, pad + 6)
	var st := sb as StyleBoxTexture
	if st != null:
		st.texture_margin_top = 52; st.texture_margin_right = 78; st.texture_margin_bottom = 48
		st.content_margin_right = pad + 44; st.content_margin_bottom = pad + 10
		st.content_margin_top = pad + 12; st.content_margin_left = pad + 8
	return sb


static func card() -> StyleBox:
	return tex_box("p_wood", 52, 30)


static func cream() -> StyleBox:
	return tex_box("p_cream", 52, 30)


static func card_green() -> StyleBox:
	return tex_box("card_green", 30, 16)


static func row_blue() -> StyleBox:
	return tex_box("row_blue", 30, 16)


## 위쪽 자원 칸: 왼쪽 동그란 홈에 아이콘
static func res_box() -> StyleBox:
	var path := "res://assets/sprites/ui/res_bar.png"
	if not ResourceLoader.exists(path):
		return pill_box()
	var sb := StyleBoxTexture.new()
	sb.texture = load(path)
	sb.texture_margin_left = 66; sb.texture_margin_right = 26
	sb.texture_margin_top = 20; sb.texture_margin_bottom = 20
	sb.content_margin_left = 12; sb.content_margin_right = 8
	sb.content_margin_top = 6; sb.content_margin_bottom = 6
	return sb


## 나무 테두리 칸: 어두운 테 + 주황 나무 테 + 짙은 속 (위쪽 자원 칸 그림과 같은 색). 글자 뒤에는 늘 이걸 깖
static var _wood_sb: Dictionary = {}
static func draw_wood(c: CanvasItem, r: Rect2, _rad: int) -> void:
	var k := "plate_dark" if r.size.y >= 36.0 and r.size.x >= 60.0 else "groove"
	if not _wood_sb.has(k): _wood_sb[k] = box2(k, 20, 14, 20, 14, 0, 0, 0, 0) if k == "plate_dark" else box2(k, 12, 11, 12, 11, 0, 0, 0, 0)
	c.draw_style_box(_wood_sb[k], r)


## 막대 속을 채우는 색: 위는 밝고 아래는 어두운 둥근 띠
static func draw_fill(c: CanvasItem, r: Rect2, col: Color) -> void:
	var sb := StyleBoxFlat.new()
	sb.bg_color = col; sb.border_color = col.darkened(0.22); sb.border_width_bottom = maxi(2, int(r.size.y * 0.2))
	sb.set_corner_radius_all(int(r.size.y * 0.5)); sb.anti_aliasing = true
	c.draw_style_box(sb, r)
	if r.size.x > r.size.y * 1.3:
		var hi := StyleBoxFlat.new()
		hi.bg_color = Color(1, 1, 1, 0.3); hi.set_corner_radius_all(3)
		c.draw_style_box(hi, Rect2(r.position + Vector2(r.size.y * 0.35, r.size.y * 0.16), Vector2(r.size.x - r.size.y * 0.7, maxf(2.0, r.size.y * 0.14))))


## 나무판에 파인 홈: 위쪽이 어둡고 아래쪽 가장자리가 살짝 밝음
static func draw_groove(c: CanvasItem, r: Rect2) -> void:
	for st in [[0.0, 1.5, Color8(132, 82, 56)], [0.0, 0.0, Color8(44, 20, 12)], [2.0, 1.0, Color8(62, 32, 22)]]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = st[2]
		sb.set_corner_radius_all(int(r.size.y * 0.42))
		c.draw_style_box(sb, Rect2(r.position + Vector2(st[0], st[0] + st[1]), r.size - Vector2(st[0], st[0]) * 2.0))


## 칸 한가운데에 숫자: 글자 높이 기준으로 진짜 가운데 (글꼴 여백 때문에 위로 뜨지 않게) + 아래 그림자로 나무에 새긴 느낌
static func draw_num(c: CanvasItem, t: String, mid: Vector2, size: int, col: Color = Color8(255, 240, 205), left := false) -> void:
	var f: Font = (face(t) as FontVariation).base_font   # 아래에서 직접 가운데를 맞추므로 원래 글꼴
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	var p := Vector2(mid.x if left else mid.x - w / 2.0, mid.y + size * 0.37)
	c.draw_string_outline(f, p + Vector2(0, 2), t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 5, Color8(48, 22, 12))
	c.draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 4, Color8(62, 30, 14))
	c.draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


static func pill_box() -> StyleBox:
	return box2("plate_dark", 20, 14, 20, 14, 16, 3, 16, 3)


static func icon(name: String, size: int = 32) -> TextureRect:
	if name == "hourglass": return tex_rect(Spr.tex("items/hourglass"), size, size)
	var r := TextureRect.new()
	var path := "res://assets/sprites/ui/icon_%s.png" % name
	if not ResourceLoader.exists(path):
		path = "res://assets/sprites/ui/ic_%s.png" % name
	r.texture = load(path) if ResourceLoader.exists(path) else null
	r.custom_minimum_size = Vector2(size, size)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


static func tex_rect(t: Texture2D, w: float, h: float) -> TextureRect:
	var r := TextureRect.new()
	r.texture = t
	r.custom_minimum_size = Vector2(w, h)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


## 글자 크기 단계: 폰에서 작게 보이던 작은 글씨를 한 단계씩 키움 (제목·큰 숫자는 그대로)
static func fs(size: int) -> int:
	if size <= 19:
		return 22
	if size <= 21:
		return 24
	if size <= 23:
		return 26
	if size <= 25:
		return 28
	return size


## 제목·숫자·버튼용 통통한 글꼴 (UI의 굵은 나무 테두리와 어울리게). 긴 설명은 읽기 쉬운 주아체
static var _bold: Font
static var _raw: Font
static var _soft: Font


## 글꼴마다 글자가 줄 가운데에서 치우친 만큼 되돌림 (주아체는 위로 6%, 베이글은 아래로 6% 치우쳐 있음).
## 이걸 안 하면 버튼 글자가 전부 위로 뜨고, 한글과 숫자가 나란히 있을 때 어긋남
static func _centered(path: String, off: float) -> Font:
	var v := FontVariation.new()
	v.base_font = load(path)
	v.baseline_offset = off
	return v


static func bold() -> Font:
	if _bold == null:
		_bold = _centered("res://assets/fonts/BagelFatOne-Regular.ttf", -0.045)
	return _bold


## 직접 자리를 재서 그리는 곳(draw_num)용 원래 글꼴
static func bold_raw() -> Font:
	if _raw == null:
		_raw = load("res://assets/fonts/BagelFatOne-Regular.ttf")
	return _raw


## 숫자·영문은 통통한 글꼴, 한글이 섞이면 또렷한 주아체 (작은 한글은 통통한 글꼴에서 뭉개짐)
static func face(t: String) -> Font:
	if _soft == null:
		_soft = _centered("res://assets/fonts/Jua-Regular.ttf", 0.063)
	if t == "":   # 나중에 글이 들어오는 칸(말풍선·알림)은 한글 글꼴로
		return _soft
	for i in t.length():
		if t.unicode_at(i) >= 0x1100:
			return _soft
	return bold()


## 손가락으로 어디를 잡아도 밀리는 스크롤. 안쪽 버튼·칸이 밀기를 가로채지 않게 하고, 밀면 누르기는 취소됨
static func touch_scroll(sc: ScrollContainer) -> void:
	sc.scroll_deadzone = 14
	var fix := func(n: Node, me: Callable) -> void:
		for c in n.get_children():
			if c is ScrollBar:
				continue
			if c is Control and (c as Control).mouse_filter == Control.MOUSE_FILTER_STOP:
				(c as Control).mouse_filter = Control.MOUSE_FILTER_PASS
			me.call(c, me)
	sc.ready.connect(func(): fix.call_deferred(sc, fix))
	if sc.is_inside_tree():
		fix.call_deferred(sc, fix)


static func label(t: String, size: int = 20, color: Color = INK, wrap: bool = false) -> Label:
	var l := Label.new()
	l.text = t
	size = fs(size)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_font_override("font", face(t))
	l.add_theme_color_override("font_color", color)
	# 어두운 창 위 밝은 글씨는 원작처럼 얇은 그림자
	if color.get_luminance() > 0.5:
		l.add_theme_color_override("font_outline_color", Color8(52, 30, 10, 220))
		l.add_theme_constant_override("outline_size", max(3, int(size / 6.0)))
		l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55))
		l.add_theme_constant_override("shadow_offset_x", 0)
		l.add_theme_constant_override("shadow_offset_y", 2)
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func shadow_label(t: String, size: int = 20, color: Color = Color8(255, 243, 216)) -> Label:
	var l := label(t, size, color)
	l.add_theme_color_override("font_outline_color", OUTLINE)
	l.add_theme_constant_override("outline_size", 6)
	return l


static func button(t: String, kind: String = "teal", size: int = 20, cb: Callable = Callable()) -> Button:
	var b := Button.new()
	b.text = t
	b.add_theme_font_override("font", face(t))
	b.add_theme_font_size_override("font_size", fs(size))
	b.add_theme_color_override("font_outline_color", Color8(40, 24, 8, 200))
	b.add_theme_constant_override("outline_size", max(3, int(fs(size) / 7.0)))
	b.add_theme_color_override("font_color", Color8(255, 248, 228))
	b.add_theme_color_override("font_hover_color", Color.WHITE)
	b.add_theme_color_override("font_pressed_color", Color(1, 1, 0.88))
	b.add_theme_color_override("font_disabled_color", Color(0.9, 0.9, 0.9))
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	b.add_theme_constant_override("outline_size", 6)
	var col: String = {"teal": "teal", "orange": "orange", "green": "green", "gray": "gray", "brown": "gray", "red": "orange"}.get(kind, "teal")
	var n := box2("btn_" + col, 32, 19, 32, 19, 20, 2, 20, 4)
	var p := box2("btn_" + col, 32, 19, 32, 19, 20, 4, 20, 2)
	if p is StyleBoxTexture:
		(p as StyleBoxTexture).modulate_color = Color(0.82, 0.82, 0.82)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", n)
	b.add_theme_stylebox_override("focus", n)
	b.add_theme_stylebox_override("pressed", p)
	b.add_theme_stylebox_override("disabled", n)
	b.add_theme_color_override("font_outline_color", Color8(52, 28, 14, 190))
	b.custom_minimum_size = Vector2(max(120.0, size * 5.5), max(50.0, size * 2.5))
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_click_sfx)
	press_fx(b)
	if cb.is_valid():
		b.pressed.connect(cb)
	return b


## 하단 메뉴·퀘스트용 청록 타일. icon: "ic:이름" 이면 손그림 아이콘, Texture2D 면 그 그림, 아니면 글자
static func square(icon_: Variant, size: int = 60, cb: Callable = Callable(), font_size: int = 0, caption: String = "") -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(size, size)
	b.add_theme_font_size_override("font_size", font_size if font_size > 0 else int(size * 0.42))
	b.add_theme_color_override("font_color", Color.WHITE)
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.7))
	b.add_theme_constant_override("outline_size", 6)
	var m := int(size * 0.3)
	# 정사각 타일은 그림 전체를 비율대로 늘림 (9칸 X)
	var n := tex_box("slot", 0, 4)
	var p := tex_box("slot", 0, 4, Color(0.78, 0.78, 0.78))
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", n)
	b.add_theme_stylebox_override("focus", n)
	b.add_theme_stylebox_override("pressed", p)
	b.focus_mode = Control.FOCUS_NONE
	var tex: Texture2D = null
	if icon_ is Texture2D:
		tex = icon_
	elif str(icon_).begins_with("ic:"):
		var path := "res://assets/sprites/ui/ic_%s.png" % str(icon_).substr(3)
		tex = load(path) if ResourceLoader.exists(path) else null
	else:
		b.text = str(icon_)
	if tex != null:
		var r := tex_rect(tex, size, size)
		b.add_child(r)
		r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		if str(icon_).begins_with("ic:"):   # 새 아이콘은 바탕까지 그려져 있음 → 타일 바탕 없이
			var e := StyleBoxEmpty.new()
			for st in ["normal", "hover", "focus", "pressed"]:
				b.add_theme_stylebox_override(st, e)
			b.button_down.connect(func(): r.modulate = Color(0.8, 0.8, 0.8))
			b.button_up.connect(func(): r.modulate = Color.WHITE)
			if caption != "":
				r.offset_bottom = -size * 0.12
		else:
			# 원작처럼 그림이 테두리를 살짝 넘어감
			r.offset_left = -size * 0.04; r.offset_right = size * 0.04
			r.offset_top = -size * 0.08; r.offset_bottom = -size * 0.02 if caption == "" else -size * 0.24
	if caption != "":
		var cl := shadow_label(caption, int(size * 0.27))
		cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		cl.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
		cl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(cl)
		cl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		cl.offset_bottom = -m * 0.12
		b.set_meta("caption", cl)
	b.pressed.connect(_click_sfx)
	press_fx(b)
	if cb.is_valid():
		b.pressed.connect(cb)
	return b


static func set_caption(b: Button, t: String) -> void:
	if b.has_meta("caption"):
		(b.get_meta("caption") as Label).text = t


## 상점 탭 (놋쇠 가죽): on = 고른 탭
static func tab(icon_id: String, on: bool, cb: Callable) -> Button:
	var b := Button.new()
	var w := 110.0 if on else 100.0
	var h := 58.0 if on else 52.0
	b.custom_minimum_size = Vector2(w, h)
	var sb := box2("card_cream_s" if on else "card_wood_s", 22, 22, 22, 22, 0, 0, 0, 0)
	for st in ["normal", "hover", "focus", "pressed"]:
		b.add_theme_stylebox_override(st, sb)
	var ic := tex_rect(load("res://assets/sprites2d/ui2/tab_%s.png" % icon_id) if ResourceLoader.exists("res://assets/sprites2d/ui2/tab_%s.png" % icon_id) else null, h * 0.8, h * 0.8)
	b.add_child(ic)
	ic.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ic.offset_top = 4; ic.offset_bottom = -4
	b.focus_mode = Control.FOCUS_NONE
	b.size_flags_vertical = Control.SIZE_SHRINK_END
	b.pressed.connect(_click_sfx)
	press_fx(b)
	b.pressed.connect(cb)
	return b


## 나무 스위치: 누르면 손잡이가 반대쪽으로
static func toggle(on: bool, cb: Callable) -> TextureButton:
	var b := TextureButton.new()
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	b.custom_minimum_size = Vector2(104, 42)
	b.focus_mode = Control.FOCUS_NONE
	var st := {"on": on}
	b.texture_normal = Spr.tex("ui2/tog_on" if on else "ui2/tog_off")
	b.pressed.connect(_click_sfx)
	b.pressed.connect(func():
		st["on"] = not st["on"]
		b.texture_normal = Spr.tex("ui2/tog_on" if st["on"] else "ui2/tog_off")
		cb.call(st["on"]))
	press_fx(b)
	return b


## 누르면 살짝 눌렸다가 손을 떼면 통 튀어 오름 (원작 버튼 느낌)
static func press_fx(b: BaseButton) -> void:
	b.button_down.connect(func():
		b.pivot_offset = b.size / 2.0
		var tw := b.create_tween()
		tw.tween_property(b, "scale", Vector2(0.9, 0.9), 0.06))
	b.button_up.connect(func():
		b.pivot_offset = b.size / 2.0
		var tw := b.create_tween()
		tw.tween_property(b, "scale", Vector2(1.06, 1.06), 0.08).set_ease(Tween.EASE_OUT)
		tw.tween_property(b, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))


## 숫자나 아이콘이 한 번 톡 커졌다 돌아옴
static func pulse(c: CanvasItem, amount: float = 1.25) -> void:
	if not is_instance_valid(c):
		return
	if c is Control:
		(c as Control).pivot_offset = (c as Control).size / 2.0
	var old: Variant = c.get_meta("pt") if c.has_meta("pt") else null
	if old is Tween and (old as Tween).is_valid() and (old as Tween).is_running():
		(old as Tween).kill()
		c.scale = c.get_meta("base_scale", c.scale)
	var base: Vector2 = c.scale
	c.set_meta("base_scale", base)
	var tw := c.create_tween()
	c.set_meta("pt", tw)
	tw.tween_property(c, "scale", base * amount, 0.07)
	tw.tween_property(c, "scale", base, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


static func _click_sfx() -> void:
	var snd = Engine.get_main_loop().root.get_node_or_null("Snd")
	if snd:
		snd.play("click", -3.0, 0.03)


## 그림 버튼 (닫기·+·확인·취소)
static func tex_button(name: String, cb: Callable, size: int = 52) -> TextureButton:
	var b := TextureButton.new()
	b.texture_normal = load("res://assets/sprites/ui/%s.png" % name)
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	b.custom_minimum_size = Vector2(size, size)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_click_sfx)
	b.pressed.connect(cb)
	b.button_down.connect(func(): b.modulate = Color(0.8, 0.8, 0.8))
	b.button_up.connect(func(): b.modulate = Color.WHITE)
	press_fx(b)
	return b


static func close_button(cb: Callable, size: int = 52) -> TextureButton:
	var b := tex_button("btn_close", cb, size)
	var p := "res://assets/sprites2d/ui2/btn_close.png"
	if ResourceLoader.exists(p):
		b.texture_normal = load(p)
	return b


## 그림 버튼 (sprites2d/ui2)
static func tex_button2(name: String, cb: Callable, w: float, h: float) -> TextureButton:
	var b := TextureButton.new()
	b.texture_normal = load("res://assets/sprites2d/ui2/%s.png" % name)
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	b.custom_minimum_size = Vector2(w, h)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_click_sfx)
	b.pressed.connect(cb)
	b.button_down.connect(func(): b.modulate = Color(0.8, 0.8, 0.8))
	b.button_up.connect(func(): b.modulate = Color.WHITE)
	press_fx(b)
	return b


## 창 제목: 원작처럼 창 위쪽에 굵은 이름만 (흰 글씨 + 진한 외곽선)
static func banner(t: String, size: int = 30) -> Control:
	var l := label(t, size, INK)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


## 한글 줄바꿈: 글자 중간에서 끊기지 않게(띄어쓰기에서만) 글자 사이에 보이지 않는 이음표
static func kr(t: String) -> String:
	var out := ""
	for i in t.length():
		var ch := t[i]
		out += ch
		if i + 1 < t.length() and ch != " " and t[i + 1] != " " and ch != "\n" and t[i + 1] != "\n":
			out += "\u2060"
	return out


## 자원 이름 → 아이콘 그림
const RES_ICON := {"gold": "coin", "food": "food", "wood": "wood", "stone": "stone", "lumber": "lumber", "cut_stone": "cut_stone", "marble": "marble", "sand": "sand", "cut_marble": "cut_marble",
	"xp": "star", "happiness": "smile", "workers": "worker", "villagers": "worker"}


static func icon_for(key: String) -> String:
	return RES_ICON.get(key, "")


## 아이콘 + 숫자 한 쌍 (이모지 대신 그림)
static func chip(icon_name: String, t: String, size: int = 22, color: Color = INK, outline: bool = false) -> HBoxContainer:
	var h := hbox(4)
	if icon_name != "":
		var r := icon(icon_name, int(size * 1.35))
		r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(r)
	var l := shadow_label(t, size, color) if outline else label(t, size, color)
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(l)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return h


## 비용·보상 줄: {gold: 20, wood: 5} → [동전 20] [나무 5]
static func res_row(r: Dictionary, size: int = 22, color: Color = INK, outline: bool = false) -> HBoxContainer:
	var h := hbox(14)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if r.is_empty():
		h.add_child(label("무료", size, color))
		return h
	var D = Engine.get_main_loop().root.get_node_or_null("Data")
	for k in r.keys():
		var ic := icon_for(str(k))
		var txt: String = D.fmt_num(int(r[k])) if D != null else str(r[k])
		if ic == "" and D != null and D.res_by_id.has(k):
			txt = str(D.res_by_id[k]["name"]) + " " + txt
		h.add_child(chip(ic, txt, size, color, outline))
	return h


static func hbox(sep: int = 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	return h


static func vbox(sep: int = 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	return v


## 원작처럼 창이 톡 튀어나오듯 커지며 나타남
static func pop_in(c: Control, from: float = 0.6) -> void:
	c.modulate.a = 0.0
	await c.get_tree().process_frame
	if not is_instance_valid(c):
		return
	c.pivot_offset = c.size / 2.0
	c.scale = Vector2.ONE * from
	var tw := c.create_tween().set_parallel(true)
	tw.tween_property(c, "scale", Vector2.ONE, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(c, "modulate:a", 1.0, 0.12)


## 아래에서 올라오며 나타남 (상점)
static func slide_up(c: Control) -> void:
	c.modulate.a = 0.0
	await c.get_tree().process_frame
	if not is_instance_valid(c):
		return
	var y := c.position.y
	c.position.y = y + 120.0
	var tw := c.create_tween().set_parallel(true)
	tw.tween_property(c, "position:y", y, 0.26).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(c, "modulate:a", 1.0, 0.12)
