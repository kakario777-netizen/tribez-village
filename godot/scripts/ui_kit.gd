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


static func parchment(radius: int = 18) -> StyleBoxFlat:
	return box(PARCH, PARCH_EDGE, radius, 4, 16)


static func blue_panel(radius: int = 18) -> StyleBoxFlat:
	return box(BLUE, GOLD, radius, 4, 16)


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
	var c: Array = BTN.get(kind, BTN["teal"])
	var n := box(c[0], c[1], 14, 3, 12)
	var p := box(c[1], c[1].darkened(0.25), 14, 3, 12)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", n)
	b.add_theme_stylebox_override("focus", n)
	b.add_theme_stylebox_override("pressed", p)
	b.add_theme_stylebox_override("disabled", n)
	b.focus_mode = Control.FOCUS_NONE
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
	var n := box(Color8(78, 140, 148), Color8(214, 178, 96), 12, 3, 4)
	var p := box(Color8(38, 84, 92), Color8(214, 178, 96), 12, 3, 4)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", n)
	b.add_theme_stylebox_override("focus", n)
	b.add_theme_stylebox_override("pressed", p)
	b.focus_mode = Control.FOCUS_NONE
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
