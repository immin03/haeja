#!/usr/bin/env python3
"""롱폼 렌더에 필요한 자료만 받는다 (2026-11-30 대표 "하나 만들 때 해당 영상 외에 모든 걸 내려받는 구조야?").

yt-long 렌더 작업은 저장소 전체(약 12GB: 자료 라이브러리 5GB·사이드 채널 3.4GB·docs 2.4GB)를 매번 받아 6~8분을 썼다.
이제 체크아웃은 자료 라이브러리(scripts/blog/media/lib)·docs·naver·social/side 를 빼고 받고,
이 스크립트가 이번에 렌더할 원고(spec)와 렌더러 코드가 이름으로 부르는 라이브러리 파일만 골라 추가로 받는다.

사용:  python3 scripts/ci/lib_fetch.py [롱폼 id ...]      (id 없음 또는 --all-upcoming → 공개 예정 12시간 전 이후의 원고 전부)
환경:  TARGETS="id id"  (매시 점검이 고른 대상)
실패(종료 코드 ≠ 0)하면 워크플로가 전체 받기로 되돌아간다. 받은 뒤 렌더 전 관문으로 빠진 파일이 없는지 다시 확인한다.
"""
import datetime as dt, glob, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LIB = "scripts/blog/media/lib"
SPECS = os.path.join(ROOT, "scripts", "youtube", "long", "specs")


def sh(*a, **k): return subprocess.run(a, cwd=ROOT, text=True, capture_output=True, **k)


def targets(argv):
    ids = [a for a in argv if not a.startswith("--")] + os.environ.get("TARGETS", "").split()
    if ids and "--all-upcoming" not in argv: return sorted(set(ids))
    now = dt.datetime.now(dt.timezone.utc); out = set(ids)
    for f in glob.glob(os.path.join(SPECS, "*.json")):
        if f.endswith(".data.json"): continue
        try:
            s = json.load(open(f, encoding="utf-8")); t = dt.datetime.fromisoformat(str(s["scheduled_at"]).replace("Z", "+00:00"))
            if t.tzinfo is None: t = t.replace(tzinfo=dt.timezone.utc)
            if t >= now - dt.timedelta(hours=12): out.add(s["id"])
        except Exception: continue
    return sorted(out)


def main():
    ids = targets(sys.argv[1:])
    names = [n.split("/")[-1] for n in sh("git", "ls-tree", "--name-only", "HEAD", LIB + "/").stdout.split("\n") if n.strip()]
    if not names: print("라이브러리 목록을 읽지 못함"); return 1
    text = []
    for i in ids:
        p = os.path.join(SPECS, i + ".json")
        if os.path.exists(p): text.append(open(p, encoding="utf-8").read())
        else: print("원고 없음(건너뜀):", i)
    for pat in ("scripts/youtube/long/*.py", "scripts/reels/*.py", "scripts/youtube/long/*.mjs", "scripts/youtube/long/*.js"):
        for f in glob.glob(os.path.join(ROOT, pat)):
            try: text.append(open(f, encoding="utf-8", errors="ignore").read())
            except Exception: pass
    text = "\n".join(text)
    stem = lambda n: n.rsplit(".", 1)[0] if "." in n else n
    need_stems = set()
    for n in names:
        st = stem(n)
        if n in text or (len(st) >= 6 and st in text): need_stems.add(st)
    # 같은 이름의 다른 확장자(.json 등)와 _wide 변환본도 같이
    need = sorted(n for n in names if stem(n) in need_stems or any(stem(n) == s + "_wide" for s in need_stems))
    print(f"대상 {ids} · 라이브러리 {len(names)}개 중 {len(need)}개만 받음", flush=True)
    esc = lambda n: re.sub(r"([\[\]*?!#\\])", r"\\\1", n)
    r = subprocess.run(["git", "sparse-checkout", "add", "--stdin"], cwd=ROOT, text=True, input="".join(f"/{LIB}/{esc(n)}\n" for n in need))
    if r.returncode != 0: print("sparse-checkout add 실패"); return 1
    # 확인: 렌더 전 관문이 '파일 없음'을 내면 빠뜨린 것 → 전체 받기로
    for i in ids:
        p = os.path.join(SPECS, i + ".json")
        if not os.path.exists(p): continue
        g = sh(sys.executable, os.path.join(ROOT, "scripts", "youtube", "long", "prerender_gate.py"), p, "--no-db")
        miss = [l for l in (g.stdout + g.stderr).split("\n") if "파일 없음" in l]
        if miss: print("빠진 파일이 있어 전체 받기로 되돌아감:", *miss[:5], sep="\n  "); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
