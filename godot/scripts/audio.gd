extends Node
## 배경음악·환경음·효과음 (자동 로드 이름: Snd). 음원은 전부 무료(CC0) — assets/audio/CREDITS.txt
## 설정(배경음악/효과음 켜기)은 user://settings.cfg 에 따로 저장

const MUSIC := ["happy_african_village", "forest_frolic", "west_in_africa", "ambient_bongos", "le_grand_village"]
const MUSIC_DB := -9.0
const AMB_DB := -26.0   # 새소리·휘파람 거슬려서 크게 줄임(고음도 깎아 둠)
const POOL := 10

var music_on := true
var sfx_on := true
var _music: AudioStreamPlayer
var _amb: AudioStreamPlayer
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
	for i in POOL:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_pool.append(p)
	if DisplayServer.get_name() == "headless":
		return
	_order = MUSIC.duplicate()
	_order.shuffle()
	# 첫 곡은 원작처럼 밝은 마을 곡으로
	_order.erase("happy_african_village")
	_order.push_front("happy_african_village")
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
	_track = (_track + 1) % _order.size()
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
		if music_on and not _amb.playing and _amb.stream != null:
			_amb.play())


func _apply() -> void:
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


## 효과음: name = assets/audio/sfx/<name>.ogg. 여러 장(이름2)이 있으면 섞어 씀
func play(id: String, vol_db: float = 0.0, pitch_jitter: float = 0.06) -> void:
	if not sfx_on or _pool.is_empty():
		return
	var now := Time.get_ticks_msec()
	if _last.has(id) and now - int(_last[id]) < 70:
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


func _save_cfg() -> void:
	var c := ConfigFile.new()
	c.load("user://settings.cfg")
	c.set_value("audio", "music", music_on)
	c.set_value("audio", "sfx", sfx_on)
	c.save("user://settings.cfg")
