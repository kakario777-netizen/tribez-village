extends Node2D
## 가만히 봐도 심심하지 않게: 굴뚝 연기, 불빛, 나비, 새, 길가 소품, 주민 말풍선 (보기만 하는 것, 규칙에는 영향 없음)

const K := preload("res://scripts/ui_kit.gd")
## 연기 나는 자리: 그림 안 위치 (가로 0~1, 위에서부터 0~1), 색, 세기
const SMOKE := {
	"hut": [0.5, 0.04, Color(1, 1, 1, 0.8), 0.6], "nice_hut": [0.5, 0.04, Color(1, 1, 1, 0.8), 0.6], "house": [0.5, 0.06, Color(1, 1, 1, 0.8), 0.6],
	"cafeteria": [0.41, 0.05, Color(1, 1, 1, 0.95), 1.0], "cauldron": [0.5, 0.2, Color(1, 0.98, 0.93, 0.9), 0.9], "bonfire": [0.5, 0.12, Color(0.94, 0.92, 0.9, 0.85), 1.0],
	"shaman_shop": [0.47, 0.76, Color(0.75, 1.0, 0.65, 0.9), 0.8]}
const GLOW := {"bonfire": [0.5, 0.55, 1.5], "cauldron": [0.5, 0.75, 1.0], "shaman_shop": [0.47, 0.85, 0.7]}
const EMOTE_ICON := {"food": "ui/icon_food", "smile": "ui/icon_smile", "star": "ui/icon_star", "coin": "ui/icon_coin"}

var isl: Node2D
var puffs: Array = []
var bugs: Array = []
var flock := {"next": 6.0, "t": -1.0, "from": Vector2.ZERO, "dir": Vector2.RIGHT}
var lights: Node2D
var props: Dictionary = {}
var prop_sig := ""
var tick := 0
var emit_t := 0.0
var emote_box: StyleBoxFlat
var flutter: ShaderMaterial


func _ready() -> void:
	isl = get_parent()
	lights = Node2D.new()
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	lights.material = m
	lights.draw.connect(_draw_lights)
	add_child(lights)
	emote_box = StyleBoxFlat.new()
	emote_box.bg_color = Color8(255, 246, 222)
	emote_box.border_color = Color8(122, 78, 38)
	emote_box.set_border_width_all(1)
	emote_box.set_corner_radius_all(8)
	flutter = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = "shader_type canvas_item;\nvoid fragment(){ float k = smoothstep(0.12, 0.5, UV.y) * (1.0 - smoothstep(0.7, 0.85, UV.y)); vec2 u = UV + vec2(sin(TIME * 3.0 + UV.y * 9.0) * 0.022 * k, 0.0); COLOR = texture(TEXTURE, u); }"
	flutter.shader = sh
	for i in 9:
		bugs.append({"p": Vector2.ZERO, "goal": Vector2.ZERO, "seed": i, "rest": 0.0, "ang": 0.0, "on": false})


func _process(delta: float) -> void:
	var dt := minf(delta, 0.1)
	tick += 1
	visible = isl.objects_layer.visible
	if not visible:
		return
	if tick % 20 == 1:
		_sync_props()
	_step_smoke(dt)
	_step_bugs(dt)
	_step_flock(dt)
	queue_redraw()
	lights.queue_redraw()


# ---------------------------------------------------------------- 연기
func _at(s: Sprite2D, fx: float, fy: float) -> Vector2:
	var sz := s.texture.get_size() * s.scale
	return s.position + Vector2((fx - 0.5) * sz.x, -(1.0 - fy) * sz.y)


func _step_smoke(dt: float) -> void:
	emit_t += dt
	if emit_t > 0.6:
		emit_t = 0.0
		var view: Rect2 = isl._view_rect().grow(80)
		for b in Game.buildings:
			var s: Sprite2D = isl.b_sprites.get(int(b["uid"]))
			if s == null or not is_instance_valid(s) or not view.has_point(s.position):
				continue
			if b["state"] in ["construct", "upgrade"] and not Game.is_waiting(b):   # 공사장 먼지
				var w := s.texture.get_width() * s.scale.x
				puffs.append({"p": s.position + Vector2(randf_range(-0.35, 0.35) * w, -w * randf_range(0.05, 0.3)), "a": 0.0, "life": 1.1, "c": Color(0.95, 0.85, 0.65, 0.5), "s": 9.0, "v": Vector2(randf_range(-6, 6), -5)})
				continue
			if not SMOKE.has(b["type"]) or int(b["level"]) < 1 or b["state"] == "construct":
				continue
			var d: Array = SMOKE[b["type"]]
			if d[3] < 0.7 and int(b["uid"]) % 3 == 0:   # 집은 셋 중 둘만 밥 짓는 중
				continue
			puffs.append({"p": _at(s, d[0], d[1]) + Vector2(randf_range(-1.5, 1.5), 0), "a": 0.0, "life": 3.2 + randf(), "c": d[2], "s": 10.0 + 6.0 * float(d[3]), "v": Vector2(5.0 + randf() * 3.0, -14.0 * float(d[3]) - 9.0)})
	for i in range(puffs.size() - 1, -1, -1):
		var p: Dictionary = puffs[i]
		p["a"] += dt
		p["p"] += p["v"] * dt
		p["v"].y *= 1.0 - 0.25 * dt
		if p["a"] >= p["life"]:
			puffs.remove_at(i)


# ---------------------------------------------------------------- 나비: 꽃 근처를 팔랑팔랑, 가끔 앉아 쉼
func _step_bugs(dt: float) -> void:
	var view: Rect2 = isl._view_rect()
	for b in bugs:
		if not b["on"] or not view.grow(160).has_point(b["p"]):
			b["p"] = view.position + Vector2(randf(), randf()) * view.size
			b["goal"] = b["p"]
			var t0 := Data.to_tile(b["p"])
			b["on"] = Game.is_unlocked(int(t0.x), int(t0.y))
			continue
		if b["rest"] > 0.0:
			b["rest"] -= dt
			continue
		var to: Vector2 = b["goal"] - b["p"]
		if to.length() < 4.0:
			if randf() < 0.35:
				b["rest"] = randf_range(1.0, 3.0)
			b["goal"] = b["p"] + Vector2(randf_range(-90, 90), randf_range(-55, 55))
			continue
		var tm := Time.get_ticks_msec() / 1000.0
		var dir := to.normalized().rotated(sin(tm * 3.1 + b["seed"]) * 0.9)
		b["ang"] = lerp_angle(b["ang"], dir.angle() + PI / 2.0, minf(1.0, dt * 6.0))
		b["p"] += dir * dt * 24.0


func _step_flock(dt: float) -> void:
	if flock["t"] < 0.0:
		flock["next"] -= dt
		if flock["next"] <= 0.0:
			var v: Rect2 = isl._view_rect()
			var ltr := randf() < 0.5
			flock["from"] = Vector2(v.position.x - 40 if ltr else v.end.x + 40, v.position.y + v.size.y * randf_range(0.2, 0.8))
			flock["dir"] = Vector2(1 if ltr else -1, randf_range(-0.35, 0.35)).normalized()
			flock["len"] = v.size.x * 1.35 + 80
			flock["t"] = 0.0
		return
	flock["t"] += dt
	if flock["t"] * 85.0 > float(flock["len"]):
		flock["t"] = -1.0
		flock["next"] = randf_range(14.0, 30.0)


func _draw() -> void:
	var tm := Time.get_ticks_msec() / 1000.0
	var pt := Spr.tex("fog/puff_1")
	if pt != null:
		for p in puffs:
			var f: float = p["a"] / p["life"]
			var c: Color = p["c"]
			c.a *= minf(1.0, f * 6.0) * (1.0 - f)
			var w: float = p["s"] * (0.7 + 1.5 * f)
			var h := w * pt.get_height() / pt.get_width()
			draw_texture_rect(pt, Rect2(p["p"] - Vector2(w, h) / 2.0, Vector2(w, h)), false, c)
	for b in bugs:
		if not b["on"]:
			continue
		var t := Spr.tex("deco/butterfly" if int(b["seed"]) % 2 == 0 else "deco/butterfly_blue")
		if t == null:
			break
		var fl: float = absf(sin(tm * (2.2 if b["rest"] > 0.0 else 13.0) + b["seed"] * 1.7)) * 0.75 + 0.25
		draw_set_transform(b["p"] + Vector2(0, sin(tm * 4.0 + b["seed"]) * 2.5), b["ang"], Vector2(fl, 1.0))
		draw_texture_rect(t, Rect2(-6, -6, 12, 12), false)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if flock["t"] >= 0.0:
		var bt := Spr.tex("deco/bird")
		if bt != null:
			for i in 5:
				var side := (i + 1) / 2 * (1 if i % 2 == 0 else -1)
				var d: Vector2 = flock["dir"]
				var p: Vector2 = flock["from"] + d * (flock["t"] * 85.0 - absf(side) * 20.0) + d.orthogonal() * side * 17.0
				var fy := 0.7 + 0.3 * sin(tm * 8.0 + i * 1.3)
				draw_set_transform(p + Vector2(0, sin(tm * 2.0 + i) * 3.0), 0.0, Vector2(1.0 if d.x > 0.0 else -1.0, fy))
				var bh := 20.0 * bt.get_height() / bt.get_width()
				draw_texture_rect(bt, Rect2(-10, -bh / 2.0, 20, bh), false)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	for w in isl.walkers:
		if float(w.get("emote_until", 0.0)) > tm and float(w.get("emote_from", 0.0)) <= tm:
			_draw_emote(w, tm)


func _draw_emote(w: Dictionary, tm: float) -> void:
	var t := Spr.tex(EMOTE_ICON.get(w.get("emote", "smile"), "ui/icon_smile"))
	var s: Sprite2D = w["sprite"]
	if t == null or not is_instance_valid(s) or s.texture == null:
		return
	var age: float = tm - float(w["emote_from"])
	var k := minf(1.0, age * 5.0)
	var at := s.position + Vector2(7, -isl.VILLAGER_H * 0.86 - 9 + sin(tm * 3.0) * 1.2)
	draw_set_transform(at, 0.0, Vector2(k, k))
	draw_colored_polygon(PackedVector2Array([Vector2(-5, 5), Vector2(0, 6), Vector2(-7, 12)]), Color8(122, 78, 38))
	draw_style_box(emote_box, Rect2(-9, -9, 18, 17))
	draw_texture_rect(t, Rect2(-6.5, -7, 13, 13), false)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_lights() -> void:
	var t := Spr.tex("deco/shadow_blob")
	if t == null:
		return
	var tm := Time.get_ticks_msec() / 1000.0
	var view: Rect2 = isl._view_rect().grow(80)
	for b in Game.buildings:
		if not GLOW.has(b["type"]) or int(b["level"]) < 1:
			continue
		var s: Sprite2D = isl.b_sprites.get(int(b["uid"]))
		if s == null or not is_instance_valid(s) or not view.has_point(s.position):
			continue
		var g: Array = GLOW[b["type"]]
		_light(t, _at(s, g[0], g[1]), 60.0 * float(g[2]), tm + int(b["uid"]))
	for k in props.keys():
		var p: Sprite2D = props[k]
		if p.has_meta("lamp") and p.visible and view.has_point(p.position):
			_light(t, p.position + Vector2(0, -p.texture.get_height() * p.scale.y * 0.82), 30.0, tm + k.x)


func _light(t: Texture2D, at: Vector2, r: float, tm: float) -> void:
	var f := 0.8 + 0.12 * sin(tm * 9.0) + 0.08 * sin(tm * 23.0)
	var sz := Vector2(r * 2.0, r * 1.5) * (0.94 + 0.06 * f)
	lights.draw_texture_rect(t, Rect2(at - sz / 2.0, sz), false, Color(1.0, 0.62, 0.2, 0.34 * f))


# ---------------------------------------------------------------- 길가 소품: 건물·나무가 있는 칸에선 숨고, 비면 다시 보임
func _sync_props() -> void:
	var sig := str(Game.areas)
	if sig != prop_sig:
		prop_sig = sig
		for a in Game.areas:
			var r: Rect2i = a
			for y in range(r.position.y, r.end.y):
				for x in range(r.position.x, r.end.x):
					var key := Vector2i(x, y)
					if not props.has(key):
						_try_prop(key)
	for k in props.keys():
		var p: Sprite2D = props[k]
		var ok := Game.obstacle_at(k.x, k.y).is_empty()
		for dy in range(-1, 2):   # 건물에 붙은 자리는 가려지거나 삐져나와 보이니 비움
			for dx in range(-1, 2):
				ok = ok and Game.building_at(k.x + dx, k.y + dy).is_empty()
		p.visible = ok


func _try_prop(k: Vector2i) -> void:
	var c := Data.tile(k.x, k.y)
	if c != "," and c != "f" and c != "*":
		return
	var by_path := false
	for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		if Data.tile(k.x + d.x, k.y + d.y) == "=":
			by_path = true
	for dy in range(-1, 2):   # 다닥다닥 붙지 않게
		for dx in range(-1, 2):
			if props.has(k + Vector2i(dx, dy)):
				return
	var h: float = isl._h01(k.x, k.y, 171)
	var pick := ""
	if by_path:
		if posmod(k.x * 2 + k.y, 7) == 0:
			pick = "lamp" if posmod(k.x + k.y, 2) == 0 else "banner"
		elif h < 0.24:
			pick = ["garden_1", "garden_2", "garden_1", "garden_2", "seat"][int(isl._h01(k.x, k.y, 173) * 5.0) % 5]
	elif h < 0.035:
		pick = "garden_1" if isl._h01(k.x, k.y, 175) < 0.4 else "garden_2"
	if pick == "":
		return
	var t := Spr.tex("deco/" + pick)
	if t == null:
		return
	var s := Sprite2D.new()
	var w: float = {"lamp": 13.0, "banner": 24.0, "garden_1": 34.0, "garden_2": 21.0, "seat": 34.0}[pick]
	isl._place_sprite(s, t, Vector2(Data.bx(k.x + 0.5, k.y + 0.5), Data.by(k.x + 0.5, k.y + 0.5) + (6.0 if pick in ["lamp", "banner"] else 12.0)), w)
	if pick == "banner":
		s.material = flutter
	if pick == "lamp":
		s.set_meta("lamp", true)
	elif pick != "banner":
		s.set_meta("solid", true)
		s.flip_h = isl._h01(k.x, k.y, 177) < 0.5
	isl._chunk_for(k.x, k.y).add_child(s)
	props[k] = s


func solid(x: int, y: int) -> bool:
	var p: Variant = props.get(Vector2i(x, y))   # 지도를 새로 그리면 이미 지워진 그림일 수 있음
	return is_instance_valid(p) and p.visible and p.has_meta("solid")


func reset() -> void:
	for k in props.keys():
		if is_instance_valid(props[k]):
			props[k].queue_free()
	props.clear()
	prop_sig = ""
	puffs.clear()
