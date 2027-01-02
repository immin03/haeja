"""롱폼 내용 겹침 검사기 (2026-12-06 대표 지시: "내용이 너무 많이 겹친다, 뒤에는 이런 일 생기지 않게")

쓰는 법
  python3 overlap_check.py ledger            # 지금까지 롱폼 인용 장부 + 편별 겹침률 표
  python3 overlap_check.py check lf07.py     # 새 대본 검사. 통과 못 하면 종료 코드 1 → 녹음·그림 요청 금지
  python3 overlap_check.py copy "<제목>" "<t1 문구>" "<t2 문구>" "<t3 문구>"   # 썸네일 문구 검사(12/10)
  python3 overlap_check.py thumbs a.jpg b.jpg c.jpg   # 새 썸네일 3장 검사(서로·지난 롱폼 썸네일 전부와 비교). 실패면 업로드 금지

규칙 (프로젝트 문서 LONGFORM-NO-OVERLAP-2026-12-06)
  1. 새 대본 인용 중 이전 롱폼에 나온 절이 30% 를 넘으면 실패
  2. 은퇴 구절(RETIRED)은 편당 1개까지
  3. 바로 앞 편과 주인공 권(가장 많이 인용한 권)이 같으면 실패
  4. 여는 말(대본 첫 300자)에 금지 오프닝(BANNED_OPENERS)이 있으면 실패
  5. 결론 한 줄(대본 안 THESIS = "...")이 이전 편 결론과 같으면 실패 — 새 대본은 THESIS 변수를 반드시 둔다
새 편이 공개되면 EPISODES 에 파일 이름을 더한다(검사 대상 = 이미 나간 편 전부).
"""
import re, sys, json, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
# 공개 순서. ep01~03 은 권·절 표기가 없는 실화극 초기 편이라 장부에서 빠진다.
EPISODES = ["ep04", "lf01", "lf02", "lf03", "lfc", "lf04", "lf05", "lf06", "lf07", "lf08", "lf09", "lf10", "lf11", "lf12", "lf13", "lf14", "lf15", "lf16", "lf17", "lf18", "lf19", "lf20", "lf21", "lf22", "lf23", "lf24"]
RETIRED = {"12.4", "2.1", "4.3", "4.7", "6.6", "6.48", "7.8", "8.47", "10.16", "4.49", "4.43", "4.18"}
BANNED_OPENERS = ["지친 당신", "오늘 하루도 애쓰셨", "걱정", "끝까지 들으시면", "흔들리지 마"]
MAX_OVERLAP = 0.30
# 이전 편 결론(편마다 한 줄). 새 편이 나가면 THESIS 를 여기에 더한다.
PAST_THESES = {
    "lf01": "나이 들수록 사람을 줄여라",
    "lf02": "무례한 사람에게 흔들리지 마라",
    "lf03": "걱정은 내 판단이 만든다, 판단을 내려놓아라",
    "lfc": "지친 당신, 오늘 하루만 살아라",
    "lf04": "곁에 둘 사람을 골라라",
    "lf05": "착함을 남의 손에 맡기지 마라",
    "lf06": "다 내려놓고 편히 쉬어라",
    "lf07": "잠 못 드는 밤에는 고마운 사람을 하나씩 세어라",
    "lf08": "죽음은 자연의 일이니, 등잔이 꺼질 때까지 오늘을 밝혀라",
    "lf09": "변하지 않고 이루어지는 일은 없으니, 도움을 청하며 하루에 하나씩 배우면 된다",
    "lf10": "보여 주려고 쌓은 것은 남의 눈과 함께 사라지니, 남이 보지 않아도 좋은 일을 내 기준으로 하라",
    "lf11": "누구나 우주 앞에서는 작으니, 남과 재지 말고 내 자리에서 내 몫을 다하면 그것으로 온전하다",
    "lf12": "일어난 일은 나에게 내려진 처방이니, 왜 나냐고 묻는 대신 내 몫으로 받아 그 안에서 할 일을 하라",
    "lf13": "약속과 양심을 깨게 하는 이익은 이익이 아니니, 숨길 곳이 필요한 일은 하지 말고 손해보다 옳은지를 먼저 물어라",
    "lf14": "통장의 숫자가 사람의 크기를 정하지 못하니, 밤의 계산을 멈추고 얼마면 충분한지 정한 뒤 할 줄 아는 일과 가진 몫으로 오늘을 살아라",
    "lf15": "나중에라는 날은 달력에 없으니, 미뤄 둔 일 하나에 오늘 날짜를 적고 가장 작은 조각부터 손을 대라",
    "lf16": "되감아도 끝은 바뀌지 않으니, 고칠 수 있는 일은 오늘 고치고 고칠 수 없는 일은 그때 아는 만큼 한 나를 용서해 내려놓아라",
    "lf17": "하루는 내가 마음에 적은 판단이 붙잡고 있으니, 거꾸로 한 장면씩 되짚어 나를 나무라지 말고 지우고, 지금 이 숨 하나만 남겨라",
    "lf18": "몸이 약해지는 것은 고를 수 없어도 마음이 먼저 주저앉을지는 내가 고르니, 아픔은 몸에 맡기고 상상·비교·병 이야기를 덜어 남은 몸으로 오늘 좋은 일 하나를 하라",
    "lf19": "깔보는 말은 그 사람의 생각일 뿐이니 받아 들지도 맞받아치지도 말고, 마음을 먼저 가다듬어 그 속을 측은히 본 뒤 조용히 비켜서서 내 걸음으로 가라",
    "lf20": "식구 싸움은 늘 같은 장면의 되풀이이니, 나부터 지키고 한 번 가르친 뒤엔 너그러이, 몰라서인지 먼저 묻고, 먼저 화해의 말을 건네며, 다 큰 자식의 몫은 자식에게 맡겨라",
    "lf21": "말이 안 통하는 사람 앞에서는 끝까지 듣고 그가 두려워하는 것을 보며, 놀라지도 화난 때 설명하지도 말고, 원칙만 지킨 채 나부터 돌아본 뒤, 끝내 안 통하면 내 할 일만 하고 놓아 주라",
    "lf22": "남과 비교돼 쓰린 것은 그의 한 장면과 내 전부를 견주고, 겉옷만 보고, 한 가지 앞선 것을 전부로 여기고, 그가 치른 값을 안 보고, 내 기쁨을 잊고, 모두 곧 지나간다는 걸 잊어서이니, 전부를 전부와 견주고 내 기쁨으로 돌아가라",
    "lf23": "큰일 앞의 망설임은 상상과 남의 소문과 묻지 못한 질문과 정하지 않은 날짜가 키우니, 상상은 지우고 질문은 적고 날짜를 정하고, 자리를 옮겨도 바뀐 삶도 내 몫으로 살면 된다",
    "lf24": "몸은 누워도 마음이 방마다 켜 둔 판단의 불이 머리를 깨워 두니, 방의 이름을 불러 주고 하나씩 끄면 모든 방을 고루 비추는 하나의 고요한 빛만 남는다",
}

PAT = re.compile(r"\[((?:1[0-2]|[1-9])\.\d{1,2})\]|(?<!\d)((?:1[0-2]|[1-9])) ?권 ?(\d{1,2}) ?절")


def quotes(path):
    t = open(path, encoding="utf-8").read()
    out = []
    for m in PAT.finditer(t):
        q = m.group(1) or f"{m.group(2)}.{m.group(3)}"
        if q not in out:
            out.append(q)
    return out, t


def main_book(qs):
    c = Counter(q.split(".")[0] for q in qs)
    return c.most_common(1)[0][0] if c else None


def ledger():
    seen, rows = set(), []
    for ep in EPISODES:
        qs, _ = quotes(os.path.join(HERE, ep + ".py"))
        rep = [q for q in qs if q in seen]
        rows.append({"ep": ep, "n": len(qs), "overlap": round(len(rep) / len(qs), 2) if qs else 0,
                     "repeated": rep, "main_book": main_book(qs), "quotes": qs})
        seen |= set(qs)
    return rows, seen


def check(path):
    rows, seen = ledger()
    qs, text = quotes(path)
    fails = []
    if not qs:
        fails.append("인용 표기([권.절] 또는 '권 절')가 하나도 없음")
    rep = [q for q in qs if q in seen]
    ov = len(rep) / len(qs) if qs else 1
    if ov > MAX_OVERLAP:
        fails.append(f"이전 롱폼과 겹치는 절 {len(rep)}/{len(qs)} = {ov:.0%} (기준 30%): {' '.join(rep)}")
    ret = [q for q in qs if q in RETIRED]
    if len(ret) > 1:
        fails.append(f"은퇴 구절 {len(ret)}개(편당 1개까지): {' '.join(ret)}")
    mb, prev = main_book(qs), rows[-1]["main_book"]
    if mb and mb == prev:
        fails.append(f"주인공 권이 바로 앞 편({rows[-1]['ep']})과 같음: {mb}권")
    body = re.sub(r'"""[\s\S]*?"""', "", text)
    first = "".join(re.findall(r'"([^"\n]{2,})"', body))[:300]
    bad = [w for w in BANNED_OPENERS if w in first]
    if bad:
        fails.append(f"여는 말에 금지 표현: {', '.join(bad)}")
    m = re.search(r'^THESIS\s*=\s*"([^"]+)"', text, re.M)
    if not m:
        fails.append("THESIS = \"결론 한 줄\" 변수가 없음")
    elif m.group(1).strip() in PAST_THESES.values():
        fails.append(f"결론이 이전 편과 같음: {m.group(1)}")
    print(f"인용 {len(qs)}개 · 겹침 {ov:.0%} · 주인공 {mb}권 · 새 절 {len(qs) - len(rep)}개")
    if fails:
        print("실패:\n- " + "\n- ".join(fails))
        return 1
    print("통과")
    return 0


def _dhash(path, n=16):
    from PIL import Image
    im = Image.open(path).convert("L").resize((n + 1, n))
    px = list(im.getdata())
    return [px[r * (n + 1) + c] > px[r * (n + 1) + c + 1] for r in range(n) for c in range(n)]


def _layout(path):
    """구도 지문: 6x4 칸 평균 밝기·색 — 얼굴 위치·색감이 같은지 본다."""
    from PIL import Image
    im = Image.open(path).convert("RGB").resize((6, 4))
    return [v for p in im.getdata() for v in p]


def thumbs(new_files, past_glob=None):
    """썸네일 검사 (2026-12-06 대표: "썸네일도 너무 똑같이 하지 말고 이미지 다 다르게, 똑같은 거 쓰지 말고").
    실패 조건: ① 같은 그림(dHash 거리 < 40/256) 재사용 ② 구도·색감이 거의 같음(6x4 지문 평균 차 < 22)
    — 새 3장끼리, 그리고 지난 롱폼 썸네일 전부와 비교."""
    import glob
    past_glob = past_glob or os.path.join(HERE, "../../../docs/emperor/long/*_t[0-9].jpg")
    past = [p for p in sorted(glob.glob(past_glob)) if os.path.abspath(p) not in map(os.path.abspath, new_files)]
    past = past[-12:]   # 12/28 대표 결정: 최근 12장하고만 비교(밝기를 올려 넘기지 말고 구도·배경색을 바꾼다)
    fails = []
    hs = {f: (_dhash(f), _layout(f)) for f in new_files + past}
    for i, a in enumerate(new_files):
        for b in new_files[i + 1:] + past:
            d = sum(x != y for x, y in zip(hs[a][0], hs[b][0]))
            l = sum(abs(x - y) for x, y in zip(hs[a][1], hs[b][1])) / len(hs[a][1])
            if d < 40:
                fails.append(f"같은 그림: {os.path.basename(a)} ↔ {os.path.basename(b)} (거리 {d})")
            elif l < 22:
                fails.append(f"구도·색감이 거의 같음: {os.path.basename(a)} ↔ {os.path.basename(b)} (차 {l:.0f})")
    print(f"새 썸네일 {len(new_files)}장 · 비교한 지난 썸네일 {len(past)}장")
    if fails:
        print("실패:\n- " + "\n- ".join(fails))
        return 1
    print("통과")
    return 0


def copy_check(title, texts):
    """썸네일 문구 검사 (2026-12-10 대표: "황제가 귀중품을 팔았다, 이걸 사람들이 뭘 보고 클릭해야겠니?").
    썸네일 글자는 시청자의 문제·욕구를 찌르는 말이어야 한다. 역사 이야기·황제 이야기로 시작하는 문구, 제목 핵심어가 없는 문구는 실패."""
    import re as _re
    core = _re.sub(r"\s*\|.*$", "", title)
    words = [w for w in _re.findall(r"[가-힣]{2,}", core) if w not in ("가지", "기억할", "때", "사람들의", "사람의")]
    fails = []
    hit_any = False
    for i, t in enumerate(texts, 1):
        flat = _re.sub(r"\s", "", t)
        if _re.match(r"(황제|마르쿠스|로마|이천\s*년|아우렐리우스|명상록은)", t.strip()):
            fails.append(f"t{i}「{t}」: 황제·역사 이야기로 시작 — 시청자의 문제·결과로 시작할 것")
        if len(flat) > 22:
            fails.append(f"t{i}「{t}」: {len(flat)}자 — 22자 이하(두 줄, 줄당 8~11자)")
        if any(w[:2] in flat for w in words):
            hit_any = True
        if not _re.search(r"\d|왜|\?|마라|마세요|하지|말고|된다|진다|않는|없다|이유|착각|순간|때", t):
            fails.append(f"t{i}「{t}」: 숫자·질문·명령·결론이 없는 설명문 — 왜 눌러야 하는지 안 보임")
    if not hit_any:
        fails.append(f"3장 어디에도 제목 핵심어({' '.join(words[:4])})가 없음")
    print(f"썸네일 문구 {len(texts)}장 검사")
    if fails:
        print("실패:\n- " + "\n- ".join(fails))
        return 1
    print("통과")
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "copy":
        sys.exit(copy_check(sys.argv[2], sys.argv[3:]))
    if len(sys.argv) >= 3 and sys.argv[1] == "thumbs":
        sys.exit(thumbs(sys.argv[2:]))
    if len(sys.argv) >= 2 and sys.argv[1] == "ledger":
        rows, seen = ledger()
        for r in rows:
            print(f"{r['ep']:5} 인용 {r['n']:2} · 겹침 {r['overlap']:.0%} · 주인공 {r['main_book']}권 · 반복 {' '.join(r['repeated'])}")
        c = Counter()
        for r in rows:
            c.update(r["quotes"])
        print(f"사용한 절 {len(seen)}개 / 약 488절")
        print("3편 이상 반복:", " ".join(f"{q}({n})" for q, n in c.most_common() if n >= 3))
        if "--json" in sys.argv:
            print(json.dumps(rows, ensure_ascii=False))
    elif len(sys.argv) >= 3 and sys.argv[1] == "check":
        sys.exit(check(sys.argv[2]))
    else:
        print(__doc__)
