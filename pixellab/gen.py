# PixelLab 생성기: job.json의 작업을 순서대로 요청 → 완료까지 대기 → 그림을 out/<이름>/ 에 저장
import json, os, sys, time, urllib.request, urllib.error, base64
API = "https://api.pixellab.ai/v2"
T = os.environ.get("PIXELLAB_TOKEN", "")
if not T: sys.exit("토큰 없음")

def req(method, path, body=None, auth=True, _retry=0):
    url = path if path.startswith("http") else API + path
    h = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36", "Accept": "*/*"}
    if auth and url.startswith(API): h["Authorization"] = "Bearer " + T
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=120) as f:
            d = f.read()
            return json.loads(d) if f.headers.get_content_type() == "application/json" else d
    except urllib.error.HTTPError as e:
        msg = e.read()[:800].decode(errors="replace")
        if e.code == 423 and _retry < 60:   # 아직 생성 중
            time.sleep(20); return req(method, path, body, auth, _retry + 1)
        if e.code == 429 and method == "POST" and _retry < 60:   # 동시 작업 한도(다른 게임과 계정 공유) → 기다렸다 다시
            print("한도 대기", path); time.sleep(30); return req(method, path, body, auth, _retry + 1)
        print("HTTP", e.code, method, path, msg); return None
    except OSError as e:   # 연결 끊김: 조회는 다시, 생성 요청은 이중 차감을 피하려고 건너뜀
        print("연결 끊김", method, path[:80], e)
        if method == "GET" and _retry < 8: time.sleep(10); return req(method, path, body, auth, _retry + 1)
        return None

def wait(job):
    for _ in range(400):
        j = req("GET", f"/background-jobs/{job}")
        st = (j or {}).get("status")
        if st not in ("processing", "pending", "queued", None): return j
        time.sleep(5)
    return None

def save(obj, out, pre=""):
    # 응답 안의 이미지(URL·base64)를 모두 찾아 저장
    n = 0
    if isinstance(obj, dict):
        if obj.get("base64") and obj.get("type", "base64") == "base64":
            open(f"{out}/{pre or 'img'}.png", "wb").write(base64.b64decode(obj["base64"])); return 1
        for k, v in obj.items(): n += save(v, out, f"{pre}_{k}" if pre else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj): n += save(v, out, f"{pre}_{i}")
    elif isinstance(obj, str) and obj.startswith("http") and any(x in obj.lower() for x in (".png", ".gif", "image", "storage", "blob")):
        d = req("GET", obj, auth=False)
        if isinstance(d, bytes) and d[:4] == b"\x89PNG":
            open(f"{out}/{pre}.png", "wb").write(d); return 1
    return n

job = json.load(open(sys.argv[1])); root = sys.argv[2]; ids = {}
print("잔액:", json.dumps(req("GET", "/balance")))
for t in job["tasks"]:
    out = f"{root}/{t['name']}"; os.makedirs(out, exist_ok=True)
    print("==", t["name"], t.get("path", "fetch"))
    b = t.get("body", {})
    if str(b.get("character_id", "")).startswith("@"): b["character_id"] = ids.get(b["character_id"][1:], "")
    if t.get("poll_id"): r = {t["poll_key"]: t["poll_id"]}   # 이미 만든 것 결과만 받기
    else: r = {"character_id": t["fetch"]} if t.get("fetch") else req("POST", t["path"], t["body"])
    if not r: continue
    if not t.get("fetch") and not t.get("poll_id"): print("응답:", {k: v for k, v in r.items() if k != "usage"}, "사용:", r.get("usage"))
    # 폴링형(타일·맵 오브젝트): 완료될 때까지 상태 조회
    if t.get("poll"):
        pid = r.get(t["poll_key"]) or r.get("id")
        for _ in range(200):
            pr = req("GET", t["poll"].format(id=pid)) or {}
            if str(pr.get("status", "completed")) not in ("processing", "pending", "queued"): break
            time.sleep(5)
        print("폴링", pid, pr.get("status"), "저장", save(pr, out, "p"))
        def strip(o):
            if isinstance(o, dict): return {k: strip(v) for k, v in o.items() if k != "base64"}
            if isinstance(o, list): return [strip(v) for v in o]
            return o
        json.dump(strip(pr), open(f"{out}/poll.json", "w"), ensure_ascii=False, indent=1)
    print("직접 저장", save({k: v for k, v in r.items() if k != "usage"}, out, "r"))
    jobs = r.get("background_job_ids") or ([r["background_job_id"]] if r.get("background_job_id") else [])
    for jb in jobs:
        j = wait(jb); print("작업", jb, (j or {}).get("status"))
        if j: save(j.get("last_response"), out, "job")
    cid = r.get("character_id") or t.get("body", {}).get("character_id")
    if cid: ids[t["name"]] = cid
    if cid:
        c = req("GET", f"/characters/{cid}")
        if c:
            json.dump({k: v for k, v in c.items()}, open(f"{out}/info.json", "w"), ensure_ascii=False, indent=1)
            print("캐릭터:", c.get("id"), c.get("width"), c.get("height"), c.get("status"), "저장", save(c, out, "c"))
print("잔액:", json.dumps(req("GET", "/balance")))
