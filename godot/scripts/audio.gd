extends Node
## 배경음악·환경음·효과음 (자동 로드 이름: Snd). 음원은 전부 무료(CC0) — assets/audio/CREDITS.txt
## 설정(배경음악/효과음 켜기)은 user://settings.cfg 에 따로 저장

## 시작할 때 인트로 한 번 → 그다음부터는 마을 배경음악만 계속 반복 (둘 다 Suno로 만든 곡)
const INTRO := "intro_sunrise"
const MUSIC := ["bgm_village"]
const MUSIC_DB := -9.0
const AMB_DB := -26.0   # 새소리·휘파람 거슬려서 크게 줄임(고음도 깎아 둠)
const POOL := 10
const VOICE_DB := 1.0
const DUCK_DB := -9.0   # 말하는 동안 배경음악을 이만큼 줄임

var music_on := true
var sfx_on := true
var voice_on := true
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
	_music = AudioStreamPlayer.new()
	_music.volume_db = MUSIC_DB
	_music.finished.connect(_next_track)
	add_child(_music)
	_amb = AudioStreamPlayer.new()
	_amb.volume_db = AMB_DB
	add_child(_amb)
	_sea = AudioStreamPlayer.new()
	add_child(_sea)
	_voice = AudioStreamPlayer.new()
	_voice.volume_db = VOICE_DB
	_voice.finished.connect(_duck.bind(false))
	add_child(_voice)
	for i in POOL:
		var p := AudioStreamPlayer.new()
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
	if not music_on or _order.is_empty():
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
		if music_on and not _snow and not _amb.playing and _amb.stream != null:
			_amb.play())


## 섬에 들어올 때: 고향 섬은 파도와 가끔 새소리, 눈 섬은 바람
func place(snowy: bool) -> void:
	_snow = snowy
	if snowy: _amb.stop()
	if DisplayServer.get_name() != "headless": _apply()


func _apply_sea() -> void:
	var s := _stream("res://assets/audio/music/%s.ogg" % ("amb_wind" if _snow else "amb_waves"))
	if not music_on or s == null:
		_sea.stop()
	elif _sea.stream != s or not _sea.playing:
		if s is AudioStreamOggVorbis: (s as AudioStreamOggVorbis).loop = true
		_sea.stream = s
		_sea.play()


func _apply() -> void:
	_apply_sea()
	if music_on:
		if not _music.playing:
			_next_track()
		if not _amb.playing:
			var a := _stream("res://assets/audio/music/amb_birds.ogg")
			if a != null:
				if a is AudioStreamOggVorbis:
					(a as AudioStreamOggVorbis).loop = false
				_amb.stream = a
				if not _amb.finished.is_connected(_amb_rest):
					_amb.finished.connect(_amb_rest)
				_amb_rest()
	else:
		_music.stop()
		_amb.stop()


## 긴 소리·자주 겹치는 소리는 이만큼(ms) 지나야 다시 남
const GAP := {"hotel": 7000, "show": 4200, "potion": 2600, "bath": 2600, "trade": 2600, "pour": 1600, "feed": 1400, "ready": 6000, "murlod": 5000, "yeti": 6000, "tiger": 6000, "chicken": 5000, "cheer": 5000, "saw": 900, "work": 400}

## 효과음: name = assets/audio/sfx/<name>.ogg. 여러 장(이름2)이 있으면 섞어 씀. 파일이 없으면 alt 를 대신 냄
func play(id: String, vol_db: float = 0.0, pitch_jitter: float = 0.06, alt: String = "") -> void:
	if alt != "" and not ResourceLoader.exists("res://assets/audio/sfx/%s.ogg" % id):
		id = alt
	if not sfx_on or _pool.is_empty():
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
	p.volume_db = vol_db
	p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	p.play()


## 인물 목소리: key = 퀘스트_자리 (t0 시작 대화, d 설명, e0 끝 대화). 파일이 없으면 조용히 지나감
func say(key: String) -> void:
	hush()
	if not voice_on or key == "":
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


func set_voice(on: bool) -> void:
	voice_on = on
	if not on: hush()
	_save_cfg()


func set_music(on: bool) -> void:
	music_on = on
	_apply()
	_save_cfg()


func set_sfx(on: bool) -> void:
	sfx_on = on
	_save_cfg()


func _load_cfg() -> void:
	var c := ConfigFile.new()
	if c.load("user://settings.cfg") == OK:
		music_on = bool(c.get_value("audio", "music", true))
		sfx_on = bool(c.get_value("audio", "sfx", true))
		voice_on = bool(c.get_value("audio", "voice", true))


func _save_cfg() -> void:
	var c := ConfigFile.new()
	c.load("user://settings.cfg")
	c.set_value("audio", "music", music_on)
	c.set_value("audio", "sfx", sfx_on)
	c.set_value("audio", "voice", voice_on)
	c.save("user://settings.cfg")
