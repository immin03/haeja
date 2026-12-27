#!/usr/bin/env python3
"""명상록 전체 소재 풀 — 2026-12-07 대표 "명상록의 모든 내용을 풍부하게 사용해서 소재 절대 안 겹치도록"

원칙
  - 한국 쇼츠·롱폼이 같은 장부를 쓴다: Supabase ed_verse_use(book, sec, cycle PK) · ed_subject_use(subject_key PK).
  - 구절이 소재를 정한다: 아직 안 쓴 절(meditations_long.json, George Long 번호 489절)에서 고르고,
    그 절이 실제로 말하는 상황을 오늘 소재로 삼는다. 소재를 먼저 정하고 구절을 끼워 맞추지 않는다.
  - 같은 절은 한 바퀴(cycle) 안에서 한 번만. 같은 소재 키는 영원히 한 번만. 제목은 지난 모든 편과 비슷하면 안 된다.

쓰는 법 (scripts/side/emperor 에서)
  1) 장부 내려받기 — Supabase execute_sql 결과를 파일로:
       select json_agg(json_build_object('b',book,'s',sec,'k',kind,'p',post_id)) from ed_verse_use where cycle=(select coalesce(max(cycle),1) from ed_verse_use);  → /tmp/used.json
       select json_agg(json_build_object('key',subject_key,'ko',subject_ko,'p',post_id,'at',at)) from ed_subject_use;  → /tmp/subjects.json
  2) python3 verse_pool.py pool --used /tmp/used.json [--book 7] [--kw "pain|sick"] [--n 30]   # 안 쓴 절 목록(앞 160자)
     python3 verse_pool.py stats --used /tmp/used.json                                         # 권별 남은 절
     python3 verse_pool.py show 7.33                                                           # 한 절 전문
  3) python3 verse_pool.py title "<제목>" --subjects /tmp/subjects.json   # 지난 모든 편 제목과 55% 이상 비슷하거나, 큰 소재 묶음(돈·후회·무시 등)이 60일 안 편과 같으면 실패(종료 1)
  4) python3 verse_pool.py verses <대본 파일> --used /tmp/used.json        # 대본에 적힌 [권.절]·'N권 M절' 중 쓴 절이 있으면 실패
  5) 녹음 전에 장부에 먼저 적는다(선점). 충돌(duplicate key)이면 다른 절·다른 소재로 바꾼다:
       insert into ed_verse_use(book,sec,cycle,kind,post_id,subject) values (...), ... ;   -- cycle = 위 max(cycle)
       insert into ed_subject_use(subject_key,subject_ko,kind,post_id,verses) values ('<소재 키>','<제목>','kr_short|kr_long','<id>','7.33,8.28');
     소재 키 = 그 편의 구체적 상황을 6~20자로(예: '오래 아픈 몸의 통증', '궁전 살림 경매'). 제목이 아니라 상황이다.
  남은 절이 한 편에 필요한 수보다 적으면 그때만 cycle+1 로 새 바퀴를 연다(대표에게 알림).
"""
import json, os, re, sys, difflib

HERE = os.path.dirname(os.path.abspath(__file__))
MED = json.load(open(os.path.join(HERE, "meditations_long.json"), encoding="utf-8"))
SIM = 0.55
SUBJ_GROUP_DAYS = 14   # 12/28 대표 승인 60→14일 · 돈·후회 같은 큰 소재는 60일 안 재사용 금지 (구체적 소재 키는 영구 1회)


def arg(name, default=None):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else default
    return default


def used_set():
    p = arg("--used")
    if not p:
        return set()
    data = json.load(open(p, encoding="utf-8")) or []
    return {(int(x["b"]), int(x["s"])) for x in data}


def all_secs():
    for b in range(1, 13):
        for s, t in sorted(MED[str(b)].items(), key=lambda x: int(x[0])):
            yield b, int(s), t


def cites(text):
    out = []
    for m in re.finditer(r"\[((?:1[0-2]|[1-9]))\.(\d{1,2})\]|(?<!\d)((?:1[0-2]|[1-9])) ?권 ?(\d{1,2}) ?절", text):
        b, s = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        k = (int(b), int(s))
        if k not in out:
            out.append(k)
    return out


def norm(s):
    s = (s or "").split("|")[0]
    return re.sub(r"[\s,.'\"“”‘’!?·…\-]|진짜|이유|방법|가지|\d|황제가|한 일|절대|반드시", "", s)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pool":
        used, book, kw, n = used_set(), arg("--book"), arg("--kw"), int(arg("--n", "40"))
        c = 0
        for b, s, t in all_secs():
            if (b, s) in used or (book and b != int(book)) or (kw and not re.search(kw, t, re.I)):
                continue
            print(f"{b}.{s}\t{t[:160]}")
            c += 1
            if c >= n:
                break
        return 0
    if cmd == "stats":
        used = used_set()
        tot = left = 0
        for b in range(1, 13):
            secs = MED[str(b)]
            l = sum(1 for s in secs if (b, int(s)) not in used)
            tot += len(secs); left += l
            print(f"{b}권: 남은 절 {l}/{len(secs)}")
        print(f"전체 남은 절 {left}/{tot}")
        return 0
    if cmd == "show":
        b, s = sys.argv[2].split(".")
        print(MED[b][s])
        return 0
    if cmd == "title":
        title = sys.argv[2]
        subs = json.load(open(arg("--subjects"), encoding="utf-8")) or []
        bad = []
        for x in subs:
            r = difflib.SequenceMatcher(None, norm(title), norm(x["ko"])).ratio()
            if r >= SIM:
                bad.append(f"{x['p']}「{x['ko']}」와 {r:.0%} 비슷함")
        # 큰 소재 묶음(돈·후회·무시·미루기 …, content_check.SUBJECTS)이 60일 안 어느 편과 같아도 실패
        import datetime as dt
        from content_check import subjects as subj_of
        mine = subj_of(title)
        now = dt.datetime.now()
        for x in subs:
            try:
                age = (now - dt.datetime.fromisoformat(str(x.get("at", ""))[:10])).days
            except Exception:
                age = 0
            hit = mine & subj_of(x["ko"])
            if hit and age < SUBJ_GROUP_DAYS:
                bad.append(f"소재 '{'·'.join(sorted(hit))}'를 {x['p']}「{x['ko']}」에서 {SUBJ_GROUP_DAYS}일 안에 이미 씀")
        if bad:
            print("실패: 지난 편과 소재·제목이 겹침\n- " + "\n- ".join(bad[:5]))
            return 1
        print("통과: 지난 모든 편과 겹치지 않음")
        return 0
    if cmd == "verses":
        used = used_set()
        cs = cites(open(sys.argv[2], encoding="utf-8").read())
        bad = [f"{b}.{s}" for b, s in cs if (b, s) in used]
        missing = [f"{b}.{s}" for b, s in cs if str(s) not in MED.get(str(b), {})]
        if missing:
            print("실패: 없는 권·절 표기 " + " ".join(missing))
            return 1
        if bad:
            print(f"실패: 이미 쓴 절 {len(bad)}개 — " + " ".join(bad) + " (verse_pool.py pool 로 안 쓴 절을 고른다)")
            return 1
        print(f"통과: 인용 {len(cs)}절 모두 처음 쓰는 절")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
