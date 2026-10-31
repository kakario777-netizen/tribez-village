extends RefCounted
## 원작풍 UI 조각 모음 (양피지 창, 파란 퀘스트 창, 둥근 버튼, 네모 아이콘, 갈색 알약)

const PARCH := Color8(247, 232, 196)
const PARCH_DARK := Color8(232, 210, 160)
const PARCH_EDGE := Color8(140, 92, 44)
const INK := Color8(84, 50, 22)
const BLUE := Color8(30, 70, 110)
const BLUE_DARK := Color8(20, 48, 80)
const BLUE_ROW := Color8(36, 84, 128)
const GOLD := Color8(228, 182, 86)
const PILL := Color8(78, 48, 26)
const PILL_EDGE := Color8(40, 24, 10)
const GREEN_TXT := Color8(40, 110, 30)
const RED_TXT := Color8(170, 60, 40)

const BTN := {
	"teal": [Color8(64, 196, 186), Color8(18, 116, 118)],
	"green": [Color8(136, 214, 74), Color8(46, 130, 26)],
	"orange": [Color8(255, 196, 70), Color8(200, 100, 14)],
	"gray": [Color8(196, 190, 178), Color8(120, 114, 102)],
	"brown": [Color8(196, 140, 84), Color8(110, 70, 34)],
}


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


## 그림으로 된 9칸 늘이기 테두리 (원작풍 나무 테두리 양피지·금테 파란 창·버튼)
static func tex_box(name: String, margin: int, pad: int = 14, modulate: Color = Color.WHITE) -> StyleBox:
	var t: Texture2D = load("res://assets/sprites/ui/%s.png" % name) if ResourceLoader.exists("res://assets/sprites/ui/%s.png" % name) else null
	if t == null:
		return box(PARCH, PARCH_EDGE, 16, 3, pad)
	var sb := StyleBoxTexture.new()
	sb.texture = t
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


static func parchment(_radius: int = 18) -> StyleBox:
	return tex_box("panel_parch", 34, 26)


static func blue_panel(_radius: int = 18) -> StyleBox:
	return tex_box("panel_blue", 34, 26)


static func card() -> StyleBox:
	return tex_box("panel_card", 18, 12)


static func pill_box() -> StyleBox:
	var sb := tex_box("pill", 22, 10)
	sb.content_margin_top = 2
	sb.content_margin_bottom = 2
	return sb


static func icon(name: String, size: int = 32) -> TextureRect:
	var r := TextureRect.new()
	r.texture = load("res://assets/sprites/ui/icon_%s.png" % name)
	r.custom_minimum_size = Vector2(size, size)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


static func label(t: String, size: int = 20, color: Color = INK, wrap: bool = false) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


static func shadow_label(t: String, size: int = 20, color: Color = Color.WHITE) -> Label:
	var l := label(t, size, color)
	l.add_theme_color_override("font_outline_color", Color(0.15, 0.08, 0.02))
	l.add_theme_constant_override("outline_size", 6)
	return l


static func button(t: String, kind: String = "teal", size: int = 20, cb: Callable = Callable()) -> Button:
	var b := Button.new()
	b.text = t
	b.add_theme_font_size_override("font_size", size)
	b.add_theme_color_override("font_color", Color.WHITE)
	b.add_theme_color_override("font_hover_color", Color.WHITE)
	b.add_theme_color_override("font_pressed_color", Color(1, 1, 0.85))
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.55))
	b.add_theme_constant_override("outline_size", 5)
	var k2 := "green" if kind == "teal" else kind     # 원작처럼 기본 버튼은 초록
	var n := tex_box("btn_" + k2, 24, 16)
	var p := tex_box("btn_" + k2, 24, 16, Color(0.78, 0.78, 0.78))
	n.content_margin_top = 8; n.content_margin_bottom = 12
	p.content_margin_top = 10; p.content_margin_bottom = 10
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", n)
	b.add_theme_stylebox_override("focus", n)
	b.add_theme_stylebox_override("pressed", p)
	b.add_theme_stylebox_override("disabled", n)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_click_sfx)
	if cb.is_valid():
		b.pressed.connect(cb)
	return b


## 하단 메뉴·퀘스트용 돌·청록 테두리 네모 아이콘
static func square(icon: String, size: int = 60, cb: Callable = Callable(), font_size: int = 0) -> Button:
	var b := Button.new()
	b.text = icon
	b.custom_minimum_size = Vector2(size, size)
	b.add_theme_font_size_override("font_size", font_size if font_size > 0 else int(size * 0.46))
	b.add_theme_color_override("font_color", Color.WHITE)
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	b.add_theme_constant_override("outline_size", 5)
	var n := tex_box("slot", 24, 4)
	var p := tex_box("slot", 24, 4, Color(0.75, 0.75, 0.75))
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", n)
	b.add_theme_stylebox_override("focus", n)
	b.add_theme_stylebox_override("pressed", p)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_click_sfx)
	if cb.is_valid():
		b.pressed.connect(cb)
	return b


static func hbox(sep: int = 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	return h


static func vbox(sep: int = 8) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	return v


static func _click_sfx() -> void:
	var snd = Engine.get_main_loop().root.get_node_or_null("Snd")
	if snd:
		snd.play("click", -3.0, 0.03)


## 원작풍 빨간 동그라미 닫기 버튼
static func close_button(cb: Callable, size: int = 52) -> TextureButton:
	var b := TextureButton.new()
	b.texture_normal = load("res://assets/sprites/ui/btn_close.png")
	b.ignore_texture_size = true
	b.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED
	b.custom_minimum_size = Vector2(size, size)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(_click_sfx)
	b.pressed.connect(cb)
	b.button_down.connect(func(): b.modulate = Color(0.8, 0.8, 0.8))
	b.button_up.connect(func(): b.modulate = Color.WHITE)
	return b


## 창 제목: 끝이 깎인 나무 판자 위 흰 글씨
static func banner(t: String, size: int = 26) -> CenterContainer:
	var cc := CenterContainer.new()
	var pc := PanelContainer.new()
	var sb := StyleBoxTexture.new()
	sb.texture = load("res://assets/sprites/ui/banner.png")
	sb.texture_margin_left = 52; sb.texture_margin_right = 52
	sb.texture_margin_top = 12; sb.texture_margin_bottom = 12
	sb.content_margin_left = 46; sb.content_margin_right = 46
	sb.content_margin_top = 12; sb.content_margin_bottom = 14
	pc.add_theme_stylebox_override("panel", sb)
	var l := shadow_label(t, size)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pc.add_child(l)
	cc.add_child(pc)
	return cc
