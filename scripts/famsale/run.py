#!/usr/bin/env python3
"""패밀리세일 모음 매일 취합 (2026-12-10 사장님 "하루에 한번 취합해주고. 오피스앱에 추가해줘").

launchd com.brightbeed.famsale 가 30분마다 부르지만, 하루 한 번(07:30 KST 뒤)만 실제로 돈다 → 재부팅 · 잠자기 뒤에도 그날 안에 이어 돈다.
1) crawl.mjs  어미새 새 글 · 열린 세일 글 다시 받기 · 세일 주소 살아 있는지 (headless, 코드는 넣어 보지 않음)
2) parse.py   본문 · 링크 칸 · 댓글 뽑기, 새 글 사진 3장 받기
3) 클로드(Opus) 가 state/sales.json 을 고침 — 새 세일 넣기, 끝난 것 표시, 코드 상태 바꾸기. 명품 병행 · 리셀 · 단순 특가는 넣지 않음
4) build.py 로 공홈 beaduniverse.kr/famsale/ 를 만들어 main 에 push (오피스 '패밀리세일 모음' 은 이 주소를 띄울 뿐)
실패하면 그날 3번까지 다시 해 보고, state/status.json 에 남긴다. 끄기: 이 폴더에 OFF 파일.
"""
import os, sys, json, re, time, subprocess, tempfile, datetime, shutil, fcntl

F = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(F, "work")
ST = os.path.join(F, "state")
SITE = os.path.join(F, "site")
NODE = "/Users/beulaiteubideu/.local/node/bin/node"
MODEL = os.environ.get("FAMSALE_MODEL", "claude-opus-5-5")
KST = datetime.timezone(datetime.timedelta(hours=9))
LOG = os.path.expanduser("~/Library/Logs/brightbeed-famsale.log")


def log(*a):
    line = datetime.datetime.now(KST).strftime("%m-%d %H:%M:%S ") + " ".join(str(x) for x in a)
    print(line, flush=True)


def jload(p, d=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


def jsave(p, v):
    tmp = p + ".tmp"
    json.dump(v, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def claude_bin():
    root = os.path.expanduser("~/Library/Application Support/Claude/claude-code")
    num = lambda v: sum(int(x) * 1000 ** (3 - i) for i, x in enumerate(v.split(".")[:4]) if x.isdigit())
    try:
        vers = sorted((v for v in os.listdir(root) if v[:1].isdigit()), key=num, reverse=True)
    except FileNotFoundError:
        vers = []
    for v in vers:
        for h in os.listdir(os.path.join(root, v)):
            p = os.path.join(root, v, h, "claude.app/Contents/MacOS/claude")
            if os.path.exists(p):
                return p
    return os.path.expanduser("~/.local/bin/claude")


def claude(system, prompt, cwd, timeout=1500):
    fd, sp = tempfile.mkstemp(prefix="sys.", suffix=".txt", dir=ST)
    with os.fdopen(fd, "w") as f:
        f.write(system)
    env = {"HOME": os.path.expanduser("~"), "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "en_US.UTF-8",
           "USER": os.environ.get("USER", "beulaiteubideu"), "LOGNAME": os.environ.get("USER", "beulaiteubideu"),
           "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    t0 = time.time()
    try:
        p = subprocess.run([claude_bin(), "-p", "--model", MODEL, "--system-prompt-file", sp,
                            "--tools", "Read", "--allowedTools", "Read",
                            "--setting-sources", "", "--strict-mcp-config", "--disable-slash-commands",
                            "--no-session-persistence", "--output-format", "json"],
                           input=prompt, capture_output=True, text=True, timeout=timeout, cwd=cwd, env=env)
    finally:
        os.unlink(sp)
    out = p.stdout or ""
    if re.search(r"(session|usage|weekly) limit|hit your[^\"]{0,20}limit", out, re.I):
        raise RuntimeError("클로드 사용 한도")
    j = json.loads(out)
    if j.get("is_error"):
        raise RuntimeError(str(j.get("result"))[:200])
    log(f"클로드 {int(time.time() - t0)}초")
    return str(j.get("result") or "").strip()


SYSTEM = """너는 '패밀리세일 모음' 페이지 편집자다. 지인에게 나눠 주는 페이지로, 어미새(eomisae.co.kr) 커뮤니티에 올라온
브랜드 패밀리세일 · 임직원 세일 · 시크릿 세일 · 폐쇄몰 정보를 정리한다. 받은 자료만 근거로 쓰고, 지어내지 않는다.

넣는 것: 브랜드 본사 · 공식 유통사 · 공식 판매점이 여는 패밀리세일, 임직원몰, 입장코드가 있는 시크릿 세일 · 폐쇄몰, 브랜드 B급 · 창고 세일.
절대 넣지 않는 것: 명품 병행수입 · 리퍼 · 리셀 모음(몽클레어 · 스톤아일랜드 · 버버리 등을 섞어 파는 곳, 크림플러스 같은 리셀 재고) — 사장님 지시 "명품 병행 이런건 하지마 짝퉁이니까".
'패밀리 사이즈' 같은 이름만 비슷한 단순 특가, 카드 · 페이 할인 꿀팁 글도 넣지 않는다. 같은 세일이 글 여러 개로 오면 한 항목으로 합친다.

항목 모양(JSON 객체):
{"id":"어미새 글 번호(대표 글)","brand":"브랜드 (영문)","who":"운영사 · 성격 한 줄","cats":["패션"|"신발"|"스포츠 · 러닝"|"뷰티"|"생활 · 주방"|"키즈"|"식품"|"잡화 · 시계" 중 1~3개],
 "start":"YYYY-MM-DD 또는 null","end":"YYYY-MM-DD 또는 null","ended":true/false(종료 안내가 뜨거나 확실히 끝났을 때 true),
 "where":"온라인 · 로그인 필요 등","discount":"최대 80% 등 또는 빈 글자","main":["주력 상품 1~3"],"items":["그 밖의 상품"],
 "highlights":["가격 예시 · 꿀템 · 주의할 점 2~4줄, 짧게"],"codes":[{"code":"코드 또는 '코드 없음'","state":"ok|warn|dead|none|unk","note":"짧은 근거"}],
 "url":"세일 들어가는 주소","tip":"(선택) 한 줄 팁"}
코드 state: ok=세일 페이지가 열리고 막혔다는 말 없음 · warn=최근 댓글에 '안 된다 · 막혔다' 가 있음 · dead=종료 안내 · 기간 지남 · none=코드 없이 입장 · unk=확인할 수 없음.
글에 기간이 없으면 start 는 글 올린 날, end 는 null. 날짜는 올해(글 올린 해) 기준.
주력 상품은 본문 · 댓글 · 사진을 보고 고른다. 사진 파일은 Read 로 직접 열어 본다.

답은 고친 뒤의 전체 목록 하나만, ```json 블록 안에 JSON 배열로 낸다. 설명 글은 쓰지 않는다.
기존 항목의 id · img · src · posted 는 바꾸지 않는다(필요 없는 칸은 빼도 된다). 끝난 지 60일 넘은 항목은 빼도 된다."""


def digest(x, imgs):
    b = re.sub(r"https?://\S+", "[링크]", x.get("body", ""))[:1500]
    return {"id": x["id"], "url": "https://eomisae.co.kr" + x["url"], "posted": x["date"][:10], "title": x["title"],
            "board_category": x.get("cat"), "likes": x.get("likes"), "bought": x.get("bought"), "link_fields": x.get("extra"),
            "body": b, "links": [l for l in x.get("links", [])[:8]], "comments": x.get("comments", [])[:40], "image_files": imgs}


def fetch_imgs(x):
    out = []
    for k, u in enumerate(x.get("imgs", [])[:3]):
        fn = os.path.join(W, "img", f"{x['id']}_{k}.jpg")
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        subprocess.run(["curl", "-s", "-m", "30", "-A", "Mozilla/5.0 (Macintosh) Chrome/142", "-e", "https://eomisae.co.kr/", "-o", fn + ".raw", u])
        if os.path.exists(fn + ".raw"):
            subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "1100", fn + ".raw", "--out", fn], capture_output=True)
            os.unlink(fn + ".raw")
        if os.path.exists(fn):
            out.append(os.path.relpath(fn, W))
    return out


def thumb(src_url, pid):
    d = os.path.join(SITE, "famsale", "img")
    fn = os.path.join(d, f"{pid}.jpg")
    if os.path.exists(fn):
        return f"img/{pid}.jpg"
    raw = os.path.join(W, f"_t_{pid}")
    subprocess.run(["curl", "-s", "-m", "30", "-A", "Mozilla/5.0 (Macintosh) Chrome/142", "-e", "https://eomisae.co.kr/", "-o", raw, src_url])
    if os.path.exists(raw):
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "70", "-Z", "720", raw, "--out", fn], capture_output=True)
        os.unlink(raw)
    return f"img/{pid}.jpg" if os.path.exists(fn) else ""


def parse_json(t):
    m = re.search(r"```json\s*(.*?)```", t, re.S)
    return json.loads(m.group(1) if m else t)


CATS = {"패션", "신발", "스포츠 · 러닝", "뷰티", "생활 · 주방", "키즈", "식품", "잡화 · 시계"}
STATES = {"ok", "warn", "dead", "none", "unk"}


def check(new, old, parsed_ids):
    if not isinstance(new, list) or not new:
        raise ValueError("빈 목록")
    oldids = {s["id"] for s in old}
    ids = set()
    for s in new:
        for k in ("id", "brand", "codes"):
            if k not in s:
                raise ValueError(f"{s.get('id')} {k} 없음")
        if s["id"] in ids:
            raise ValueError(f"겹침 {s['id']}")
        ids.add(s["id"])
        if s["id"] not in oldids and s["id"] not in parsed_ids:
            raise ValueError(f"모르는 글 번호 {s['id']}")
        s["cats"] = [c for c in s.get("cats", []) if c in CATS] or ["패션"]
        for c in s["codes"]:
            if c.get("state") not in STATES:
                c["state"] = "unk"
    if len(ids & oldids) < len(oldids) * 0.6:
        raise ValueError(f"기존 항목이 너무 많이 빠짐 {len(ids & oldids)}/{len(oldids)}")


def git(*a):
    return subprocess.run(["git", "-C", SITE, *a], capture_output=True, text=True)


def main():
    if os.path.exists(os.path.join(F, "OFF")):
        return
    now = datetime.datetime.now(KST)
    today = now.strftime("%Y-%m-%d")
    stt = jload(os.path.join(ST, "status.json"), {}) or {}
    force = "--now" in sys.argv
    if not force:
        if now.strftime("%H:%M") < "07:30" or stt.get("ok_day") == today:
            return
        if stt.get("try_day") == today and stt.get("tries", 0) >= 3:
            return
    lockf = open(os.path.join(ST, "lock"), "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return
    stt["tries"] = (stt.get("tries", 0) + 1) if stt.get("try_day") == today else 1
    stt["try_day"] = today
    jsave(os.path.join(ST, "status.json"), stt)
    log("시작", stt["tries"], "번째")
    try:
        shutil.rmtree(os.path.join(W, "img"), ignore_errors=True)
        r = subprocess.run([NODE, os.path.join(F, "crawl.mjs")], cwd=F, capture_output=True, text=True, timeout=3000)
        log("수집", (r.stdout or "").strip().splitlines()[-1:] , (r.stderr or "")[-300:])
        cr = jload(os.path.join(W, "crawl.json"))
        if r.returncode != 0 or not cr or cr.get("day") != today:
            raise RuntimeError("수집 실패")
        old = jload(os.path.join(ST, "sales.json"), [])
        # 본문 뽑기
        lst = [{"title": x["title"], "url": x["url"], "mid": x.get("mid", "")} for x in cr["fresh"]]
        known = {s["src"]: s for s in old if s.get("src")}
        for u in cr["refetched"]:
            if u not in {x["url"] for x in lst}:
                lst.append({"title": (known.get(u) or {}).get("brand", ""), "url": u, "mid": u.split("/")[1]})
        jsave(os.path.join(W, "list.json"), lst)
        subprocess.run([sys.executable, "-I", os.path.join(F, "parse.py"), os.path.join(W, "list.json"), os.path.join(W, "posts"), os.path.join(W, "parsed.json")], check=True, capture_output=True)
        parsed = {x["id"]: x for x in jload(os.path.join(W, "parsed.json"), [])}
        fresh_ids = [x["url"].split("/")[-1] for x in cr["fresh"]]
        fresh = [digest(parsed[i], fetch_imgs(parsed[i])) for i in fresh_ids if i in parsed and int(i) >= 205000000]
        refresh = [{"id": i, "comments_latest": parsed[i].get("comments", [])[-15:], "link_fields": parsed[i].get("extra")}
                   for i in (u.split("/")[-1] for u in cr["refetched"]) if i in parsed and i not in fresh_ids]
        opened = [s for s in old if not s.get("ended") and not (s.get("end") and s["end"] < today)]
        if not fresh and not cr["alive"]:
            log("새 글 없음 · 열린 세일 없음")
        prompt = json.dumps({
            "today": today,
            "current_list": old,
            "new_posts": fresh,
            "open_sales_recheck": {"latest_comments": refresh, "sale_page_check": cr["alive"]},
            "note": "sale_page_check: 세일 주소를 오늘 열어 본 결과(status · 팝업 dialog · 화면 글 일부 hits). '종료' 안내 · 404 · 메인으로 튕김이면 ended=true, 코드 state=dead.",
        }, ensure_ascii=False)
        txt = claude(SYSTEM, prompt, cwd=W)
        new = parse_json(txt)
        check(new, old, set(parsed))
        # 칸 채우기 · 사진
        oldmap = {s["id"]: s for s in old}
        git("fetch", "-q", "origin", "main"); git("reset", "-q", "--hard", "origin/main")
        for s in new:
            o = oldmap.get(s["id"], {})
            p = parsed.get(s["id"], {})
            s["src"] = o.get("src") or p.get("url") or f"/fs/{s['id']}"
            s["posted"] = o.get("posted") or (p.get("date", "")[:10])
            s["likes"] = p.get("likes", o.get("likes", 0))
            s["img"] = o.get("img") or (thumb(p["imgs"][0], s["id"]) if p.get("imgs") else "")
        subprocess.run([sys.executable, "-I", os.path.join(F, "build.py"), "-", os.path.join(SITE, "famsale", "index.html")],
                       input=json.dumps(new, ensure_ascii=False), text=True, check=True, capture_output=True)
        add_ids = sorted(set(s["id"] for s in new) - set(oldmap))
        gone = sorted(set(oldmap) - set(s["id"] for s in new))
        git("add", "famsale")
        if git("diff", "--cached", "--quiet").returncode != 0:
            msg = f"famsale 매일 취합 {today} — 새 {len(add_ids)} · 뺌 {len(gone)}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
            c = git("commit", "-q", "-m", msg)
            pu = git("push", "-q", "origin", "HEAD:main")
            if pu.returncode != 0:
                git("pull", "-q", "--rebase", "origin", "main")
                pu = git("push", "-q", "origin", "HEAD:main")
                if pu.returncode != 0:
                    raise RuntimeError("push 실패 " + pu.stderr[-200:])
        jsave(os.path.join(ST, "sales.json"), new)
        if os.path.exists(os.path.join(W, "seen_next.json")):
            shutil.copy(os.path.join(W, "seen_next.json"), os.path.join(ST, "seen.json"))
        opened_n = sum(1 for s in new if not s.get("ended") and not (s.get("end") and s["end"] < today))
        stt.update(ok_day=today, ok_at=now.isoformat(), last={"new": add_ids, "gone": gone, "total": len(new), "open": opened_n, "fresh_posts": len(fresh)}, err=None)
        jsave(os.path.join(ST, "status.json"), stt)
        log("끝", stt["last"])
    except Exception as e:
        stt["err"] = f"{type(e).__name__}: {e}"[:300]
        jsave(os.path.join(ST, "status.json"), stt)
        log("실패", stt["err"])


if __name__ == "__main__":
    main()
