extends Node
## 배경음악·환경음·효과음 (자동 로드 이름: Snd). 음원은 전부 무료(CC0) — assets/audio/CREDITS.txt
## 설정(배경음악/효과음 켜기)은 user://settings.cfg 에 따로 저장

## 시작할 때 인트로 한 번 → 그다음부터는 마을 배경음악만 계속 반복 (둘 다 Suno로 만든 곡)
const INTRO := "intro_sunrise"
const MUSIC := ["bgm_village"]
const MUSIC_DB := -4.5
const AMB_DB := -20.0   # 새소리·휘파람 거슬려서 크게 줄임(고음도 깎아 둠)
const SEA_DB := -13.0   # 파도·바람: 있는 듯 없는 듯
const POOL := 10
const DUCK_DB := -5.0   # 말하는 동안 배경음악을 이만큼 줄임

## 설정의 네 막대 (0~1). 0이면 꺼짐. 70%가 권장 크기, 100%는 그보다 조금 크게
const KINDS := ["music", "amb", "sfx", "voice"]
const MID := 0.7
var vol := {"music": MID, "amb": MID, "sfx": MID, "voice": MID}
var _gain := {}            # 효과음마다 크기 맞춤 (data/sfx_gain.json, 파일을 재서 만든 값)
var _voice: AudioStreamPlayer      # 인물 목소리: 한 번에 한 사람만
var _music: AudioStreamPlayer
var _amb: AudioStreamPlayer
var _sea: AudioStreamPlayer        # 섬마다 깔리는 소리: 파도(고향 섬) / 바람(눈 섬)
var _snow := false
var _pool: Array[AudioStreamPlayer] = []
var _cache := {}
var _last := {}            # 같은 소리 너무 촘촘히 안 나게
var _track := -1
var _order: Array = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_load_cfg()
	for k in KINDS:      # 소리 종류마다 길을 따로 두고 설정 막대가 그 길의 크기를 바꿈
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, k); AudioServer.set_bus_send(i, "Master")
		if k == "voice":      # 말소리는 작은 말도 또렷하게 키우고, 넘치는 것만 눌러 줌
			var lm := AudioEffectHardLimiter.new()
			lm.pre_gain_db = 7.0; lm.ceiling_db = -1.0
			AudioServer.add_bus_effect(i, lm)
		_apply_vol(k)
	var ml := AudioEffectHardLimiter.new(); ml.ceiling_db = -0.5      # 한꺼번에 울려도 찢어지지 않게
	AudioServer.add_bus_effect(0, ml)
	var gd: Variant = Data.read_json("res://data/sfx_gain.json")
	if gd is Dictionary: _gain = gd
	_music = AudioStreamPlayer.new()
	_music.volume_db = MUSIC_DB; _music.bus = "music"
	_music.finished.connect(_next_track)
	add_child(_music)
	_amb = AudioStreamPlayer.new()
	_amb.volume_db = AMB_DB; _amb.bus = "amb"
	add_child(_amb)
	_sea = AudioStreamPlayer.new()
	_sea.volume_db = SEA_DB; _sea.bus = "amb"
	add_child(_sea)
	_voice = AudioStreamPlayer.new()
	_voice.bus = "voice"
	_voice.finished.connect(_duck.bind(false))
	add_child(_voice)
	for i in POOL:
		var p := AudioStreamPlayer.new()
		p.bus = "sfx"
		add_child(p)
		_pool.append(p)
	if DisplayServer.get_name() == "headless":
		return
	_order = [INTRO] + MUSIC
	_apply()


func _stream(path: String) -> AudioStream:
	if _cache.has(path):
		return _cache[path]
	var s: AudioStream = load(path) if ResourceLoader.exists(path) else null
	_cache[path] = s
	return s


func _next_track() -> void:
	if vol["music"] <= 0.0 or _order.is_empty():
		return
	_track = _track + 1
	if _track >= _order.size():
		_track = 1 if _order.size() > 1 else 0   # 인트로는 처음 한 번만
	var s := _stream("res://assets/audio/music/%s.ogg" % _order[_track])
	if s == null:
		return
	if s is AudioStreamOggVorbis:
		(s as AudioStreamOggVorbis).loop = false
	_music.stream = s
	_music.volume_db = -40.0
	_music.play()
	create_tween().tween_property(_music, "volume_db", MUSIC_DB, 2.5)


## 새소리는 가끔만: 한 번 울리고 2~5분 쉼
func _amb_rest() -> void:
	get_tree().create_timer(randf_range(120.0, 300.0)).timeout.connect(func():
		if vol["amb"] > 0.0 and not _snow and not _amb.playing and _amb.stream != null:
			_amb.play())


## 섬에 들어올 때: 고향 섬은 파도와 가끔 새소리, 눈 섬은 바람
func place(snowy: bool) -> void:
	_snow = snowy
	if snowy: _amb.stop()
	if DisplayServer.get_name() != "headless": _apply()


func _apply_sea() -> void:
	var s := _stream("res://assets/audio/music/%s.ogg" % ("amb_wind" if _snow else "amb_waves"))
	if vol["amb"] <= 0.0 or s == null:
		_sea.stop()
	elif _sea.stream != s or not _sea.playing:
		if s is AudioStreamOggVorbis: (s as AudioStreamOggVorbis).loop = true
		_sea.stream = s
		_sea.play()


func _apply() -> void:
	_apply_sea()
	if vol["music"] <= 0.0:
		_music.stop()
	elif not _music.playing:
		_next_track()
	if vol["amb"] <= 0.0 or _snow:
		_amb.stop()
	elif _amb.stream == null:
		var a := _stream("res://assets/audio/music/amb_birds.ogg")
		if a != null:
			if a is AudioStreamOggVorbis: (a as AudioStreamOggVorbis).loop = false
			_amb.stream = a
			_amb.finished.connect(_amb_rest)
			_amb_rest()


## 긴 소리·자주 겹치는 소리는 이만큼(ms) 지나야 다시 남
const GAP := {"hotel": 7000, "show": 4200, "potion": 2600, "bath": 2600, "trade": 2600, "pour": 1600, "feed": 1400, "ready": 6000, "murlod": 5000, "yeti": 6000, "tiger": 6000, "chicken": 5000, "cheer": 5000, "saw": 900, "work": 400}

## 효과음: name = assets/audio/sfx/<name>.ogg. 여러 장(이름2)이 있으면 섞어 씀. 파일이 없으면 alt 를 대신 냄
const SFX_DB := -5.0      # 음악·목소리보다 한 걸음 뒤에
var quiet := false        # 밀린 시간을 한꺼번에 계산할 때는 조용히

func play(id: String, vol_db: float = 0.0, pitch_jitter: float = 0.06, alt: String = "") -> void:
	if alt != "" and not ResourceLoader.exists("res://assets/audio/sfx/%s.ogg" % id):
		id = alt
	if quiet or vol["sfx"] <= 0.0 or _pool.is_empty():
		return
	var now := Time.get_ticks_msec()
	if _last.has(id) and now - int(_last[id]) < int(GAP.get(id, 70)):
		return
	_last[id] = now
	var nm := id
	if randf() < 0.5 and ResourceLoader.exists("res://assets/audio/sfx/%s2.ogg" % id):
		nm = id + "2"
	var s := _stream("res://assets/audio/sfx/%s.ogg" % nm)
	if s == null:
		return
	var p: AudioStreamPlayer = null
	for q in _pool:
		if not q.playing:
			p = q
			break
	if p == null:
		return
	p.stream = s
	p.volume_db = vol_db + SFX_DB + float(_gain.get(nm, 0.0))
	p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	p.play()


## 인물 목소리: key = 퀘스트_자리 (t0 시작 대화, d 설명, e0 끝 대화). 파일이 없으면 조용히 지나감
func say(key: String) -> void:
	hush()
	if vol["voice"] <= 0.0 or key == "":
		return
	var path := "res://assets/audio/voice/%s.ogg" % key
	if not ResourceLoader.exists(path):
		return
	_voice.stream = load(path)
	_voice.play()
	_duck(true)


func hush() -> void:
	if _voice != null and _voice.playing:
		_voice.stop()
		_duck(false)


func _duck(on: bool) -> void:
	if _music != null and _music.playing:
		create_tween().tween_property(_music, "volume_db", MUSIC_DB + (DUCK_DB if on else 0.0), 0.25 if on else 0.8)


func _apply_vol(k: String) -> void:
	var i := AudioServer.get_bus_index(k)
	var v := float(vol[k])
	AudioServer.set_bus_mute(i, v <= 0.0)
	# 귀에는 두 배로 줄여야 반쯤 작아진 듯 들리므로 곡선으로. 70%에서 0dB, 100%에서 +6dB
	AudioServer.set_bus_volume_db(i, linear_to_db(pow(maxf(v, 0.01) / MID, 2.0)))


func set_vol(k: String, v: float) -> void:
	var was := float(vol[k])
	vol[k] = clampf(v, 0.0, 1.0)
	_apply_vol(k)
	if (was <= 0.0) != (float(vol[k]) <= 0.0) and DisplayServer.get_name() != "headless":
		if k == "voice": hush()
		elif k != "sfx": _apply()


func save_vol() -> void:
	var c := ConfigFile.new()
	c.load("user://settings.cfg")
	for k in KINDS: c.set_value("volume", k, vol[k])
	c.save("user://settings.cfg")


func _load_cfg() -> void:
	var c := ConfigFile.new()
	if c.load("user://settings.cfg") != OK: return
	for k in KINDS:      # 예전에 꺼 둔 것은 그대로 0
		var old := bool(c.get_value("audio", "music" if k == "amb" else k, true))
		vol[k] = clampf(float(c.get_value("volume", k, MID if old else 0.0)), 0.0, 1.0)
