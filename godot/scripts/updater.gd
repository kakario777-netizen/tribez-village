extends Node
## 앱 안 업데이트: 다시 설치하지 않고 게임 데이터(그림·스크립트·자료)만 새로 받아 바꿈.
## 맨 먼저 뜨는 자동 로드라서, 받아 둔 묶음(user://update.pck)을 다른 스크립트보다 먼저 덮어씌움.
## 새 묶음이 두 번 연속 제대로 안 켜지면 지우고 설치본으로 돌아감.

const PACK := "user://update.pck"
const CFG := "user://update.cfg"
## 업데이트 파일은 공개 릴리스 저장소(tribez-village-release)의 최신 릴리스에서 받음 (코드 저장소는 비공개, 토큰 없음)
const BASE := "https://github.com/kakario777-netizen/tribez-village-release/releases/latest/download/"

signal checked(latest: int)          # 새 버전 번호 (없으면 0)
signal progress(done: int, total: int)
signal finished(ok: bool, msg: String)

var base_build := 0     # 설치한 앱의 빌드 번호
var cur_build := 0      # 지금 돌아가는 데이터의 빌드 번호
var latest := 0
var ready_build := 0    # 받아 두었고 다시 켜면 적용될 번호
var _http: HTTPRequest
var _busy := ""


func _init() -> void:
	base_build = _read_build()
	cur_build = base_build
	var c := ConfigFile.new()
	c.load(CFG)
	var pv := int(c.get_value("pack", "build", 0))
	var fails := int(c.get_value("pack", "fails", 0))
	if pv <= base_build or not FileAccess.file_exists(PACK):
		return
	if fails >= 2:                       # 계속 실패하면 설치본으로
		DirAccess.remove_absolute(PACK)
		c.set_value("pack", "build", 0); c.set_value("pack", "fails", 0); c.save(CFG)
		return
	c.set_value("pack", "fails", fails + 1); c.save(CFG)
	if ProjectSettings.load_resource_pack(PACK, true):
		cur_build = max(_read_build(), pv)


func _read_build() -> int:
	var f := FileAccess.open("res://data/build.json", FileAccess.READ)
	if f == null:
		return 0
	var d = JSON.parse_string(f.get_as_text())
	return int(d.get("build", 0)) if d is Dictionary else 0


## 게임 화면이 잘 떴으면 호출 → 실패 횟수 지움
func mark_ok() -> void:
	var c := ConfigFile.new()
	c.load(CFG)
	if int(c.get_value("pack", "fails", 0)) != 0:
		c.set_value("pack", "fails", 0); c.save(CFG)


func version_text() -> String:
	return "2.0.%d" % cur_build


func _ready() -> void:
	_http = HTTPRequest.new()
	_http.use_threads = true
	_http.timeout = 30.0
	add_child(_http)
	_http.request_completed.connect(_on_done)
	_http.max_redirects = 8   # 릴리스 파일 주소는 다른 주소로 넘겨줌


func check() -> void:
	if _busy != "":
		return
	_busy = "check"
	if _http.request(BASE + "version.json") != OK:
		_busy = ""; checked.emit(0)


func download() -> void:
	if _busy != "" or latest <= cur_build:
		return
	_busy = "pack"
	_http.download_file = PACK + ".part"
	if _http.request(BASE + "game.pck") != OK:
		_busy = ""; _http.download_file = ""; finished.emit(false, "받기를 시작하지 못했어요")


func _process(_d: float) -> void:
	if _busy == "pack":
		progress.emit(_http.get_downloaded_bytes(), _http.get_body_size())


func _on_done(result: int, code: int, _h: PackedStringArray, body: PackedByteArray) -> void:
	var what := _busy
	_busy = ""
	if what == "check":
		latest = 0
		if result == HTTPRequest.RESULT_SUCCESS and code == 200:
			var d = JSON.parse_string(body.get_string_from_utf8())
			if d is Dictionary:
				latest = int(d.get("build", 0))
		checked.emit(latest if latest > max(cur_build, ready_build) else 0)
	elif what == "pack":
		_http.download_file = ""
		var part := PACK + ".part"
		var ok := result == HTTPRequest.RESULT_SUCCESS and code == 200 and FileAccess.file_exists(part) \
			and FileAccess.open(part, FileAccess.READ).get_length() > 1000000
		if not ok:
			DirAccess.remove_absolute(part)
			finished.emit(false, "받기에 실패했어요 (인터넷 확인)")
			return
		DirAccess.remove_absolute(PACK)
		DirAccess.rename_absolute(part, PACK)
		var c := ConfigFile.new()
		c.load(CFG)
		c.set_value("pack", "build", latest); c.set_value("pack", "fails", 0); c.save(CFG)
		ready_build = latest
		finished.emit(true, "")
