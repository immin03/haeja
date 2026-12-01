#!/usr/bin/env python3
"""클립 창고에서 Storage 로 빼 둔 파일을 렌더 직전에 되받는다. (2026-12-01)
(lib_fetch.py 는 렌더 작업이 저장소에서 필요한 파일만 고르는 다른 도구다. 그 도구가 고른 뒤 렌더 전 관문이 이 스크립트를 불러 Storage 에 있는 것을 채운다.)

배경: 저장소가 커져 예약 작업 실행 환경이 시작도 못 하는 일이 생겨(11/29), 공개가 끝난 롱폼만 쓰던 원음·영상 클립과
일주일 넘게 아무 원고도 쓰지 않은 클립을 scripts/blog/media/lib 에서 빼고 Supabase Storage(media 버킷, 같은 경로)에 두었다.
뺀 파일 목록과 크기는 scripts/blog/media/lib_stored.json 에 있다.

사용:
  python3 scripts/ci/lib_restore.py <원고 json>...     # 원고에 이름이 나오는 뺀 파일만 받는다(확장자 있는 이름·없는 이름 모두)
  python3 scripts/ci/lib_restore.py --name <파일 이름>... # 이름을 직접 주어 받는다

받지 못한 파일이 있으면 종료 코드 1. 목록에 없는 이름은 건드리지 않는다.
"""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LIB = os.path.join(ROOT, "scripts", "blog", "media", "lib")
MAN = os.path.join(ROOT, "scripts", "blog", "media", "lib_stored.json")
sys.path.insert(0, os.path.dirname(__file__))


def stored():
    try: return json.load(open(MAN, encoding="utf-8"))
    except Exception: return {}


def wanted(texts, man):
    toks = set()
    for t in texts: toks |= set(re.findall(r"[A-Za-z0-9_.\-]{3,}", t))
    stems = {n.rsplit(".", 1)[0]: n for n in man}
    out = {n for n in man if n in toks}
    out |= {stems[t] for t in toks if t in stems}
    return sorted(out)


PUB = "https://msjbrwyzkiueqnzjeicm.supabase.co/storage/v1/object/public/media/scripts/blog/media/lib/"


def _curl(n, p):
    """curl 로 받는다(빠름). 실패하면 False."""
    import shutil, subprocess
    if not shutil.which("curl"): return False
    r = subprocess.run(["curl", "-sfL", "--retry", "3", "--max-time", "600", "-o", p + ".part", PUB + n])
    if r.returncode == 0 and os.path.exists(p + ".part"):
        os.replace(p + ".part", p); return True
    if os.path.exists(p + ".part"): os.remove(p + ".part")
    return False


def fetch(names, man):
    import media_store
    bad = []
    os.makedirs(LIB, exist_ok=True)
    for n in names:
        p = os.path.join(LIB, n)
        if os.path.exists(p) and os.path.getsize(p) == man.get(n, -1): continue
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        cwd = os.getcwd(); os.chdir(ROOT)
        ok = False
        for attempt in range(3):   # 받다가 끊기면(크기 다름) 지우고 다시
            try:
                if not _curl(n, p): media_store.get(rel)
            except Exception as e:
                print("  받기 실패", n, e, flush=True)
            got = os.path.getsize(p) if os.path.exists(p) else -1
            if got == man.get(n, -2): ok = True; break
            print("  크기 다름", n, got, man.get(n), "— 다시 받음" if attempt < 2 else "", flush=True)
            if os.path.exists(p): os.remove(p)   # 잘린 파일이 남으면 관문이 '있음'으로 보고 렌더가 깨진다
        os.chdir(cwd)
        if ok: print("  받음", n, got, flush=True)
        else: bad.append(n)
    return bad


def main(argv):
    man = stored()
    if not man: return 0
    if argv[:1] == ["--name"]: names = [n for n in argv[1:] if n in man]
    else: names = wanted([open(f, encoding="utf-8", errors="ignore").read() for f in argv if os.path.exists(f)], man)
    if not names: return 0
    print(f"클립 창고에서 뺀 파일 {len(names)}개를 Storage 에서 받습니다", flush=True)
    bad = fetch(names, man)
    if bad: print("✗ 받지 못한 파일:", " ".join(bad)); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
