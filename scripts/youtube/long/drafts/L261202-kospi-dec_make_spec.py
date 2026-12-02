import json, os, re, subprocess
# 코스피 반등 믿어도 되나 — 12월에 남은 날짜들 (2026-12-02 대표 01:08·01:33)
# 한 줄: 사흘 11% 반등은 기대로 올랐다. 그 앞에 12/4 청문회 · 12/10 연준 · 12/15 앤트로픽 물량이 있다. 날짜를 알고 들어가라.
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
OUT = HJ + '/scripts/youtube/long/specs/L261202-kospi-dec.json'
HERE = os.path.dirname(os.path.abspath(__file__))
PENDING = set()

def G(stem):
    for ext in ('.png', '.jpg', '.jpeg', '.webp', '.mp4'):
        if os.path.exists(LIB + stem + ext): return stem + ext
    PENDING.add(stem); return stem + '.png'

CROP = {"fh_fed_vintage": "crop=iw*0.50:ih*0.52:iw*0.31:ih*0.18,", "fh_trump_powell17": "crop=iw*0.88:ih*0.88:iw*0.12:0,",  "fh_volcker_pbs": "crop=iw*0.84:ih*0.84:iw*0.16:0,", "fh_greenspan_ap": "crop=iw*0.84:ih*0.84:0:ih*0.16,", "fh_greenspan_cbs": "crop=iw*0.84:ih*0.84:iw*0.16:0,","ws_swear_a": "crop=iw:ih*0.64:0:ih*0.12,split[a][b];[a]scale=1280:720,boxblur=24[bg];[b]scale=1280:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,", "ws_swear_tr": "crop=iw:ih*0.76:0:0,split[a][b];[a]scale=1280:720,boxblur=24[bg];[b]scale=1280:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"}   # RSBN 아래 뉴스 띠·로고 빼고 위아래는 흐린 배경
def V(name, start, dur):   # 실제 영상(소리 없이)에서 구간만 — 같은 원본도 구간마다 다른 파일
    out = f"{name}__{int(start)}_{int(dur)}{'c' if name in CROP else ''}.mp4"
    if not os.path.exists(LIB + out):
        if not os.path.exists(LIB + name + ".mp4"):
            PENDING.add(name + ".mp4"); PENDING.add(out); return out
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", LIB + name + ".mp4", "-t", str(dur), "-an",
                        "-vf", CROP.get(name, "") + "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", LIB + out], check=True)
    return out

def cut(*names):
    r = []
    for n in names:
        n = n if '.' in n else G(n)
        if not any(p in n for p in PENDING): assert os.path.exists(LIB + n), ('missing', n)
        r.append({"lib": n})
    return r

def S(cuts, lines, sketch=None, src="", note="", **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": cut(*cuts), "wash_amt": 0.85, "cine": True, "doc_cine": True}
    v.update(kw.pop('v', {}))
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw)
    return d

def CH(scene, chapter):
    scene["chapter"] = chapter; return scene

SOTS = json.load(open(os.path.join(HERE, 'L261202-kospi-dec_sots.json'))) if os.path.exists(os.path.join(HERE, 'L261202-kospi-dec_sots.json')) else {}
def SOT(key, clip, start, dur, lines, name, sub, src, note):
    c = SOTS.get(key, {})
    clip = c.get('clip', clip); start = c.get('start', start); dur = c.get('dur', dur); lines = c.get('lines', lines) or ["(받아쓰기 뒤 채움)"]
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    s = {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip, "start": start}], "wash_amt": 0.85, "cine": True, "doc_cine": True, "news_scale": 0.66},
         "sketch_add": [], "asof": False, "src": src,
         "sketch": [dict({"kind": "lower", "text": name, "sub": sub, "line": 0, "at": 0.3}, **({"t0": c["lower_t0"]} if "lower_t0" in c else {}))],
         "lines": lines, "note": note, "news": True,
         "sot": {"clip": clip, "start": start, "dur": dur, "rms": 0.085}}
    if c.get('at'): s["sot"]["at"] = c['at']
    return s

def PRES(clip, line, note):
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": False},
            "sketch_add": [], "asof": False, "src": "", "sketch": [], "lines": [line], "note": note}

def P(t, s="", line=0, at=0.4, color="red"): return {"kind": "punch", "text": t, "sub": s, "line": line, "at": at, "color": color, "hold": 2.6}
def quote(rows, by, line=0, at=0.2): return {"kind": "quote", "rows": rows, "by": by, "line": line, "at": at}
def lower(t, sub, line=0, at=0.15): return {"kind": "lower", "text": t, "sub": sub, "line": line, "at": at}

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261202-kospi-dec_fx.sh ──
GL = HJ + '/scripts/youtube/long/globe/cfg_L261202k/'
os.makedirs(GL, exist_ok=True)
def _hl(lines, hl):
    ch = [len(l.replace(' ', '')) for l in lines]; rate = 6.1; out = []
    for frag, idx in hl:
        li = next(i for i, l in enumerate(lines) if frag in l)
        before = sum(ch[:li]) + len(lines[li][:lines[li].index(frag)].replace(' ', ''))
        out.append([round(before / rate + .2 * li - .15, 2), idx])
    return out
def FX(name, mode, cfg, lines, src="", note="", hl=None, at=None, sketch=None, at_scale=1.0):
    if hl: cfg = dict(cfg, hl=_hl(lines, hl))
    if at: cfg = dict(cfg, at=[round(t * at_scale, 2) for t, _ in _hl(lines, at)])
    sec = sum(len(l.replace(' ', '')) for l in lines) / 6.1 + 0.6 * len(lines) + 1.2
    json.dump({"page": "fx_bw.html", "mode": mode, "secs": round(sec + 1.5), "cfg": cfg}, open(GL + name + '.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_L261202k_fx_{name}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": True, "doc_cine": True},
            "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}

W16 = "ws_fomc0916_a"; W29 = "ws_fomc0729_a"; W28 = "ws_fomc1028_a"; SW = "ws_swear_a"; TRS = "ws_swear_tr"; TRF = "ws_tr0916_fullc"
JK = "fh_jekyll_a"; JK2 = "fh_jekyll_b"; PJ = "fh_powell_jh22_a"; PJ2 = "fh_powell_jh22_b"; GS = "fh_greenspan96"; GA = "fh_greenspan_ap"
VC = "fh_volcker_carter"; VP = "fh_volcker_pbs"; TP = "fh_trump_powell17"; FV = "fh_fed_vintage"; CL = "fh_cleveland1950"; MT = "fh_martin"; NX = "fh_nixon_tapes"
def INS(img=None, head=None, src="", cap="", line=0, at=0.1, pos="right", w=600, rot=-1.5, until=None, crop=None, dur=4.0, y="low"):
    """2026-11-30 대표: 이야기하는 인물·사건의 사진·보도를 장면 위에 얹는다(docfx inset).
    21:03 대표 "화면을 가리면 안 되지, 좀 낮게 / 너무 오래 띄우지 마" → 기본 아래쪽(y=low)·4초(dur)."""
    if img and not os.path.exists(LIB + img): PENDING.add(img)
    b = {"kind": "inset", "line": line, "at": at, "pos": pos, "w": w, "rot": rot, "dur": dur, "y": y}
    if img: b.update(img=img, cap=cap)
    else: b.update(head=head, src=src)
    if crop: b["crop"] = crop
    if until is not None: b["until"] = until
    return b
def FR(clip, t, name):
    """옛 영상의 한 장면을 사진으로(인화 사진 얹기용)"""
    out = f"{name}.png"
    if not os.path.exists(LIB + out):
        if not os.path.exists(LIB + clip + ".mp4"): PENDING.add(out); return out
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", LIB + clip + ".mp4", "-frames:v", "1", LIB + out], check=True)
    return out

W16 = "ws_fomc0916_a"; W28 = "ws_fomc1028_a"; W29 = "ws_fomc0729_a"
CL = {"v": {"cut_by_line": True}}
def T(lines, frag): return _hl(lines, [(frag, 0)])[0][0]

# 2026-12-02 대표 07:55 "네 가지가 블러 처리가 되어야 … 하나씩 보여줘야지" — 가린 카드 네 장, 장마다 한 장씩 연다
CARDS = [
    {"no": "①", "tag": "증안펀드", "title": "사는 날은 비공개", "date": "떨어질 때 사는 돈", "hint": "10조 7,600억 원"},
    {"no": "②", "tag": "12월 4일 0시", "title": "젠슨 황 청문회", "date": "말 한마디에 6%", "hint": "12월 4일"},
    {"no": "③", "tag": "12월 10일 새벽 4시", "title": "미국 금리 결정", "date": "내년에 몇 번 더 올리나", "hint": "새벽 4시"},
    {"no": "④", "tag": "12월 15일", "title": "앤트로픽 매도 제한 해제", "date": "2월 2일까지 최대 13억 주", "hint": "13억 주"}]
def FOUR(k, lines, frag, note, src=""):
    """k=이번에 여는 카드 번호(0이면 전부 가림)"""
    docs = []
    for i, c in enumerate(CARDS, 1):
        d = dict(c)
        if i < k: d["done"] = True
        elif i == k: d.update(lock=True, open_at=T(lines, frag))
        else: d["lock"] = True
        docs.append(d)
    return FX(f"four{k}", "docs", {"kicker": "12월 2일 기준 · 코스피 반등 앞에", "title": "조심할 것 네 가지", "cols": 2, "cw": 780, "ch": 140, "y0": 290,
                                   "compact": True, "fs": 2.0, "step": 0.35, "docs": docs}, lines, src, note)

sc = []
# ───────── 훅 ─────────
sc.append(S(["il_L261107m_kospi_board_red", "commons_krxboard_1"],
    ["오늘 코스피가 장중 3% 넘게 뛰며 5,400선을 되찾았습니다.",
     "5거래일 연속 상승. 바닥에서 16% 가까이 올랐습니다."],
    [P("+16%", "11월 25일 종가 → 12월 2일 오전", line=1, at=0.0)],
    "한국거래소(아주경제 2026-12-02 10:09 · 연합뉴스 2026-12-02)", "[훅] 오늘 장중 5,400 · 5거래일 16%", **CL))
_l = ["증안펀드가 돈을 걷기 시작했고, 외국인도 돌아왔습니다.",
      "그럼 이제, 안심해도 될까요?"]
sc.append(FX("vchart", "lchart", {"fixed_box": [150, 284, 1770, 864], "ky": 150, "kicker": "코스피 · 11월 18일 ~ 12월 2일 오전 10시", "title": "5거래일 만에 16% 가까이",
        "t0": 0.6, "dur": 3.2, "xl": [["2026-11-18", "11월 18일"], ["2026-11-25", "11월 25일"], ["2026-12-02", "12월 2일"]],
        "ser": [["2026-11-18", 5067.44], ["2026-11-19", 5137.89], ["2026-11-20", 4869.96], ["2026-11-23", 4708.54], ["2026-11-24", 5006.03], ["2026-11-25", 4697.51],
                ["2026-11-26", 4711.21], ["2026-11-27", 4915.68], ["2026-11-30", 5221.17], ["2026-12-01", 5284.58], ["2026-12-02", 5443.83]],
        "marks": [{"d": "2026-11-25", "label": "4,697", "sub": "11월 25일", "up": False, "at": 2.6, "color": "ivory"},
                  {"d": "2026-12-02", "label": "5,443", "sub": "12월 2일 장중", "at": 3.9}]},
    _l, "한국거래소(인베스팅닷컴 과거 데이터 · 아주경제 2026-12-02 10:09)", "[훅] 반등 그래프 · 질문"))
sc.append(S(["il_L261202k_trap_arrow", "il_L261202k_bull_ice", "il_L261202k_four_doors"],
    ["아직 아닙니다. 이 반등에 속으면 안 됩니다.",
     "지수를 올린 건 들어온 돈이 아니라, 들어올 거라는 기대이기 때문입니다.",
     "그리고 12월에는 그 기대를 시험할 것이 네 가지 남아 있습니다."],
    [P("속으면 안 됩니다", "지수를 올린 건 돈보다 기대", line=0, at=0.0)],
    "한국경제 2026-12-01(증안펀드 가동 기대감) · 문화일보 2026-12-01(매입은 미결정)", "[훅] 속으면 안 됩니다 · 네 가지", pause_after={"0": 0.5}, **CL))
_l = ["첫 번째는, 지금 지수를 떠받치는 바로 그 펀드 안에 있습니다.",
      "두 번째와 세 번째는 날짜와 시간까지 정해져 있습니다.",
      "네 번째는 주식 수가 정해져 있습니다. 13억 주입니다."]
sc.append(FOUR(0, _l, "", "[훅] 가린 카드 네 장", "금융위원회 2026-11-30 · 연준 2026-12-09 회의 일정 · 앤트로픽 최종 투자설명서 2026-11-18"))
sc.append(S([V("fh_powell_jh22_b", 60, 8)], ["금리를 올리던 2022년, 미국 연준 의장은 이렇게 말했습니다."], [], "캔자스시티 연준 2022-08-26", "[훅] 원음 앞"))
sc.append(SOT("pain", "fh_powell_jh22_a.mp4", 101.4, 8.0, [],
    "제롬 파월", "당시 연준 의장 · 잭슨홀 2022.8.26", "캔자스시티 연준 잭슨홀 심포지엄 2022-08-26(공식 영상)", "[훅] 원음① 고통"))
sc.append(S(["il_L261202k_fuse", "il_L261107s_subway_phones"],
    ["그 금리가, 다음 주에 또 오를 것으로 예상됩니다.",
     "네 가지가 무엇인지, 그날 무엇을 봐야 하는지. 하나씩 열어 보겠습니다."],
    [], "와이드경제 2026-12-01", "[훅] [약속] 하나씩 연다", **CL))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})
sc.append(PRES("pres4_a_front_calm.mp4", "첫 번째 경고부터 열겠습니다. 지금 지수를 떠받치는 돈입니다.", "[진행자①] 첫 번째"))

# ───────── 1장 ① 증안펀드 ─────────
_l = ["첫 번째 경고를 열겠습니다.",
      "증권시장안정펀드. 줄여서 증안펀드입니다.",
      "이 펀드가 주식을 샀는지, 언제 얼마나 사는지는 공개되지 않습니다."]
sc.append(CH(FOUR(1, _l, "증권시장안정펀드", "[1장] ① 공개", "금융위원회 2026-11-30 회의(매일일보·테크M)"), "① 떠받치는 돈"))
sc.append(S(["commons_krxboard_2", "il_L261202k_dominoes", "commons_yeouido_1"],
    ["코스피는 올해 6월 2일, 9,114로 꼭대기를 찍었습니다.",
     "11월 25일에는 4,697. 6달이 안 돼 48%가 빠졌습니다.",
     "거의 반 토막입니다."],
    [P("-48%", "6월 2일 9,114 → 11월 25일 4,697 · 종가", line=1, at=0.3)],
    "한국거래소 종가(농민신문 2026-12-01 · 인베스팅닷컴 과거 데이터)", "[1장] 9,114 → 4,697", **CL))
_l = ["그러자 정부와 금융권이 꺼낸 것이 증안펀드입니다.",
      "은행과 증권사, 보험사 같은 민간 금융회사가 8조 원.",
      "산업은행이 2조 원, 증권 유관기관이 7,600억 원.",
      "합쳐서 10조 7,600억 원을 내기로 약정했습니다.",
      "이 돈은 개별 종목이 아니라, 코스피200과 코스닥150 지수 상품을 삽니다."]
sc.append(FX("fund", "stake", {"kicker": "증권시장안정펀드 · 2020년 조성", "title": "누가 내고, 무엇을 사나", "plain": False, "fs": 1.25, "fs2": 1.6, "nodes": [
        {"id": "p", "name": "민간 금융회사 8조 원", "x": 400, "y": 360, "t": T(_l, "은행과 증권사")},
        {"id": "k", "name": "산업은행 2조 원", "x": 1010, "y": 360, "t": T(_l, "산업은행이")},
        {"id": "e", "name": "유관기관 7,600억 원", "x": 1540, "y": 360, "t": T(_l, "증권 유관기관")},
        {"id": "f", "name": "증안펀드 10조 7,600억 원", "x": 960, "y": 590, "main": True, "t": T(_l, "합쳐서")},
        {"id": "i", "name": "코스피200 · 코스닥150 지수 상품", "x": 960, "y": 810, "t": T(_l, "코스피200과")}],
      "edges": [{"a": "p", "b": "f", "t": T(_l, "합쳐서") - 0.6}, {"a": "k", "b": "f", "t": T(_l, "합쳐서") - 0.4}, {"a": "e", "b": "f", "t": T(_l, "합쳐서") - 0.2},
                {"a": "f", "b": "i", "label": "필요할 때 걷어서 산다", "hot": True, "t": T(_l, "코스피200과") - 0.5}]},
    _l, "씨티 분석(더리포트 2026-11-30) · 한국경제 2026-11-26 · 문화일보 2026-12-01", "[1장] 증안펀드 구조"))
_l = ["그런데 약정은 약속일 뿐입니다.",
      "돈은 필요할 때마다 걷습니다. 캐피탈콜이라는 방식입니다.",
      "11월 30일부터 걷기 시작한 첫 납입은 약정의 10%. 1조 원 남짓입니다."]
sc.append(FX("call", "vs2", {"hl_style": "spot", "kicker": "약정과 납입은 다르다", "title": "지금 실제로 걷는 돈", "items": [
        {"k": "약정", "big": "10.76조 원", "unit": "", "sub": "내기로 약속한 돈", "bs": 92},
        {"k": "첫 납입", "big": "10%", "unit": "약 1조 760억 원", "sub": "11월 30일부터 납입", "bs": 120, "color": "red"}]},
    _l, "금융위원회 2026-11-30 회의(매일일보·테크M) · 더리포트 2026-11-30", "[1장] 약정과 납입",
    hl=[("그런데 약정은", 0), ("11월 30일부터", 1)]))
sc.append(S(["commons_krxboard_3", "il_L261202k_mirage"],
    ["그리고 걷은 돈으로 언제, 얼마나 사는지는 공개하지 않습니다.",
     "2020년에는 만든다는 발표만으로, 코스피가 하루에 8.6% 올랐습니다."],
    [P("+8.6%", "2020년 3월 25일 · 발표 다음 날", line=1, at=0.6)],
    "스마트비즈 2026-12-01 · 비즈워치 2022-07-14", "[1장] 말의 힘", **CL))
_l = ["이런 펀드는 1990년부터 여러 번 만들어졌습니다.",
      "실제로 주식을 산 건 세 번. 1990년, 2003년, 2008년입니다.",
      "수익률은 모두 플러스였습니다. 쌀 때 샀다는 뜻입니다.",
      "증안펀드는 오를 때 사는 돈이 아니라, 떨어질 때 사는 돈입니다."]
sc.append(FX("hist", "board", {"kicker": "증시안정 펀드의 역사 · 수익률", "title": "실제로 산 건 세 번", "cols": 2, "th": 170, "y0": 300, "step": 1.6, "tiles": [
        {"name": "1990년 · 4조 원 넘게 매입", "v": "+43.1%", "up": True},
        {"name": "2003년 · 카드 사태", "v": "약 +30%", "up": True},
        {"name": "2008년 · 금융위기", "v": "약 +57%", "up": True},
        {"name": "2020년 · 코로나 때 조성", "v": "이번에 재가동"}]},
    _l, "문화일보 2026-12-01(10문10답) · 스마트비즈 2026-12-01", "[1장] 역사 표"))
sc.append(FX("flow", "vs2", {"hl_style": "spot", "kicker": "11월 30일 코스피", "title": "그날 산 사람, 판 사람", "items": [
        {"k": "외국인", "big": "+3조 원", "unit": "가까이", "sub": "3달여 만에 최대 순매수", "bs": 92},
        {"k": "개인", "big": "-2.7조 원", "unit": "", "sub": "순매도", "bs": 92, "color": "red"}]},
    ["그럼 6% 오른 날, 실제로 주식을 산 건 누구였을까요.",
     "외국인이 3조 원 가까이 샀습니다. 3달여 만에 가장 큰 규모입니다.",
     "개인은 2조 7,000억 원 넘게 팔았습니다."],
    "한국거래소(한국면세뉴스 2026-12-01 · 파이낸셜뉴스 2026-11-30)", "[1장] [R1] 누가 샀나",
    hl=[("외국인이 3조", 0), ("개인은 2조", 1)]))
sc.append(S(["commons_seoulnight_2", "il_L261202k_net", "il_L261202k_sandbags", "il_L261116p_bank_boardroom"],
    ["증권가의 평가는 이렇습니다.",
     "지수를 끌어올리는 돈이 아니라, 급락을 막는 안전판이다.",
     "20조 원으로 늘려도 시가총액의 0.5% 안팎입니다.",
     "외국인이 파는 물량을 받아 주는 데 쓰일 수 있다는 우려도 나옵니다."],
    [P("0.5% 안팎", "20조 원으로 늘렸을 때 시가총액 대비", line=2, at=0.2)],
    "키움증권·자본시장연구원 논평(세이프머니·공감신문 2026-12-01) · 파이낸셜뉴스 2026-11-29 · 2026-11-30 보도(매물받이 우려)", "[1장] 안전판 · 매물받이 우려", **CL))
_l = ["돈을 내는 은행 쪽도 보겠습니다. 뉴스에서 BIS 비율이라고 부르는 숫자가 있습니다.",
      "은행의 자기자본비율입니다. 그 가운데 가장 엄격하게 보는 것이 보통주자본비율입니다.",
      "쉽게 말해, 위험한 자산 100원당 은행의 자기 돈이 얼마나 있느냐입니다.",
      "증안펀드에 약정하면, 돈을 내기 전에도 약정액의 40%가 분모에 더해집니다.",
      "분모가 커지면 비율은 내려갑니다. 2조 원을 모두 내면 최대 0.09%포인트입니다.",
      "비율을 지키려면 은행은 대출을 줄이거나, 대출 금리를 올려 받게 될 수 있습니다.",
      "5대 금융이 2조 원씩 약정하면, 기업대출 여력이 4조 원 넘게 준다는 계산도 있습니다."]
sc.append(FX("cet1", "ratio", {"kicker": "BIS 자기자본비율의 핵심", "title": "약정만 해도 내려가는 비율", "name": "보통주자본비율", "name_sub": "BIS 비율의 핵심",
        "num": {"k": "보통주자본", "sub": "은행의 자기 돈"}, "den": {"k": "위험가중자산", "sub": "대출·투자 × 위험도"},
        "add": {"k": "+ 약정액의 40%", "sub": "돈을 내기 전에도"}, "drop": {"k": "최대 0.09%p", "sub": "2조 원 전액 납입 때"},
        "result": {"k": "비율을 지키려면", "big": "대출 축소 · 대출 금리 상승 가능"}},
    _l, "비즈워치 2026-11-30 · 서울파이낸스 2026-12-01(4대 금융지주 추산) · 한국경제 2026-12-01(취재수첩 계산)", "[1장] BIS 비율 설명",
    at=[("증안펀드에 약정하면", 0), ("분모가 커지면", 1), ("비율을 지키려면", 2)]))
sc.append(S(["il_L261113g_bank_vault_door", "il_L261105k_cin_seoulstreet", "il_L261202k_lifebuoy", "il_L261202k_vault_scale"],
    ["여기서부터는 밸류노트의 해석입니다.",
     "증안펀드는 떨어질 때만 들어오는 돈입니다.",
     "그래서 먼저 산 쪽에는, 내려가도 받아 줄 돈이 있다는 보험이 됩니다.",
     "보험료는 한국의 금융회사가 냅니다. 그 부담은 대출 금리로 넘어올 수 있습니다."],
    [], "비즈워치 2026-11-30 · 한국경제 2026-12-01", "[1장] 해석 분리 · 보험과 보험료", **CL))
sc.append(S(["il_L261114s_investor_night_phone", "il_L261202k_house_cards", "il_L261202k_hourglass"],
    ["그래서 첫 번째 경고는 이것입니다.",
     "지금 지수를 올린 건 펀드의 돈이 아니라, 펀드에 대한 기대입니다.",
     "그리고 기대는, 날짜 앞에서 시험받습니다."],
    [], "한국경제 2026-12-01", "[1장] [R2] 기대는 날짜 앞에서", **CL))

# ───────── 2장 ② 청문회 ─────────
_l = ["두 번째 경고를 열겠습니다. 내일 밤 12시입니다.",
      "한국 시간 12월 4일 0시. 엔비디아 젠슨 황 대표의 미국 상원 청문회입니다."]
sc.append(CH(FOUR(2, _l, "한국 시간 12월 4일", "[2장] ② 공개", "인베스팅닷컴 2026-11-30"), "② 말 한마디"))
sc.append(S(["il_L261202k_hearing_mic", "commons_jensenhuang_1", "il_L261110a_red_screens", "il_L261107m_trading_red", "il_L261202k_tug"],
    ["주제는 중국으로 가는 AI 반도체 수출 통제입니다.",
     "젠슨 황 대표가 단독 증인으로 나옵니다.",
     "11월에 그를 둘러싼 논란이 터졌을 때, 코스피는 10일 남짓에 11.9% 빠졌습니다.",
     "복귀 소식에 하루 6.3% 오르고, 다음 날 6.2% 내렸습니다.",
     "말 한마디에 그만큼 움직이는 시장입니다."],
    [P("-11.9%", "11월 13일 → 23일 코스피", line=2, at=0.3)],
    "인베스팅닷컴 2026-11-30 · 서울신문 2026-11-29", "[2장] 12월 4일 청문회", **CL))

# ───────── 3장 ③ 금리 ─────────
_l = ["세 번째 경고를 열겠습니다. 다음 주 목요일 새벽입니다.",
      "12월 10일 새벽 4시. 미국 연준의 금리 결정입니다."]
sc.append(CH(FOUR(3, _l, "12월 10일 새벽 4시", "[3장] ③ 공개", "연준 2026-12-09 회의 일정"), "③ 새벽 4시"))
sc.append(S([V(W16, 110, 9), "il_L261113g_fed_dusk", V(W16, 4, 9)],
    ["네 가지 가운데 시장이 가장 무겁게 보는 날입니다.",
     "미국 연준은 9월에 금리를 올렸고, 이번에도 올릴 것이라는 예상이 압도적입니다.",
     "10월 근원 물가는 3.3%. 3년 만에 가장 높았습니다."],
    [P("3.3%", "미국 10월 근원 개인소비지출 물가", line=2, at=0.2)],
    "연준 2026-09-16 · 와이드경제 2026-12-01", "[3장] 12월 10일", **CL))
sc.append(S([V(W16, 20, 9)], ["9월에 금리를 올리던 날, 케빈 워시 연준 의장은 이렇게 말했습니다."], [], "연준 2026-09-16", "[3장] 원음 앞"))
sc.append(SOT("hike", "ws_fomc0916_c.mp4", 30.0, 23.0, [],
    "케빈 워시", "연준 의장 · 2026.9.16 기자회견", "연준 FOMC 기자회견 2026-09-16(공식 영상)", "[3장] 원음② 기준 미충족"))
sc.append(S(["il_L261114t_phone_chart", "il_L261105g_cin_tradingfloor", "il_L261114s_korea_cleanroom", "il_L261113a3_s27_korea_fab"],
    ["금리가 오르면 주식은 왜 흔들릴까요.",
     "앞으로 벌 돈의 지금 가치가 줄어들기 때문입니다.",
     "먼 미래의 이익으로 평가받는 AI 주식이 먼저 반응합니다.",
     "그리고 코스피는 시가총액의 절반 이상이 반도체입니다."],
    [P("절반 이상", "코스피에서 반도체가 차지하는 비중", line=3, at=0.3)],
    "신한투자증권 2026-12-01(금융소비자뉴스)", "[3장] 금리와 AI 주식", **CL))
sc.append(S([V(W29, 60, 9)], ["물가 목표를 느슨하게 볼 생각도 없습니다. 7월의 발언입니다."], [], "연준 2026-07-29", "[3장] 원음 앞"))
sc.append(SOT("target", "ws_fomc0729_a.mp4", 100.0, 13.2, [],
    "케빈 워시", "연준 의장 · 2026.7.29 기자회견", "연준 FOMC 기자회견 2026-07-29(공식 영상)", "[3장] 원음③ 목표는 2%"))
sc.append(S(["il_L261107s_calendar_flip", "il_L261113g2_fed_winter", "il_L261202k_predawn", V(W28, 60, 9)],
    ["같은 10일, 한국에서는 선물과 옵션 만기가 겹칩니다.",
     "미국 소비자물가도 그날 나옵니다.",
     "봐야 할 건 금리 숫자보다 그다음입니다.",
     "내년에 몇 번 더 올리겠다고 하는가. 시장은 거기에 반응합니다."],
    [], "반론보도닷컴 2026-12-01 · 와이드경제 2026-12-01", "[3장] [R3] 숫자보다 그다음", **CL))
sc.append(S([V(W28, 20, 11)], ["그럼 언제까지 올릴까요. 10월에 나온 답은 이랬습니다."], [], "연준 2026-10-28", "[3장] 원음 앞"))
sc.append(SOT("why", "ws_fomc1028_why.mp4", 43.6, 18.4, [],
    "케빈 워시", "연준 의장 · 2026.10.28 기자회견", "연준 FOMC 기자회견 2026-10-28(공식 영상)", "[3장] 원음④ 날짜의 문제가 아니다"))

# ───────── 4장 ④ 앤트로픽 ─────────
sc.append(S(["il_L261110a_midnight_phones", "il_L261117n_calendar_cash"],
    ["처음에 들으신 그 말, 고통. 금리가 오르는 동안에는 계속 유효한 말입니다.",
     "그래도 금리만 넘기면 될 것 같습니다. 그런데 하나가 더 남았습니다."],
    [], "", "[3장] [가짜 결말] [콜백] 고통 · 금리만 넘기면", **CL))
sc.append(PRES("pres4_a_front_nc.mp4", "네 번째를 열겠습니다. 네 가지 가운데 가장 낯선 변수입니다.", "[진행자②] 네 번째"))
_l = ["네 번째 경고를 열겠습니다. 13일 뒤입니다.",
      "12월 15일. 앤트로픽 주식의 매도 제한이 풀리기 시작합니다."]
sc.append(CH(FOUR(4, _l, "12월 15일. 앤트로픽", "[4장] ④ 공개", "앤트로픽 최종 투자설명서 2026-11-18"), "④ 13억 주"))
sc.append(S(["ai_amodei_steeple2_169", "il_L261110a_server_aisle", "commons_datacenter_1", "il_L261113a3_s29_wallstreet"],
    ["앤트로픽은 11월 19일 나스닥에 상장했습니다.",
     "813억 달러를 모은, 역사상 가장 큰 기업공개였습니다.",
     "공모가는 83달러. 첫날 115달러까지 올랐다가 공모가 아래로 내려갔고,",
     "11월 30일에는 하루에 16% 올라 106달러. 어제도 4% 넘게 올랐습니다."],
    [P("813억 달러", "역대 최대 기업공개", line=1, at=0.0)],
    "CNBC·로이터(2026-11-19) · 야후 파이낸스 2026-11-30 · 더페어 2026-12-02", "[4장] 사상 최대 IPO", **CL))
_l = ["그런데 지금 시장에서 거래되는 건, 공모로 판 9억 8,000만 주 정도입니다.",
      "나머지 주식은 팔지 못하게 묶여 있었습니다.",
      "그 묶인 주식이 2월 2일까지 최대 13억 1,200만 주 풀립니다. 공모 주식보다 많습니다."]
sc.append(FX("float", "vs2", {"hl_style": "spot", "kicker": "앤트로픽 · 팔 수 있는 주식", "title": "지금보다 많은 주식이 풀린다", "items": [
        {"k": "공모로 판 주식", "big": "9.8억 주", "unit": "", "sub": "지금 거래되는 물량", "bs": 96},
        {"k": "2월 2일까지 풀리는 주식", "big": "13.12억 주", "unit": "", "sub": "최대 · 매도 제한 해제", "bs": 96, "color": "red"}]},
    _l, "앤트로픽 최종 투자설명서(한화투자증권 정리 · 경제타임스 2026-11-20)", "[4장] 공모 주식보다 많다",
    hl=[("그런데 지금", 0), ("그 묶인 주식이", 1)]))
_l = ["일정은 이렇습니다. 12월 15일, 최대 3억 300만 주.",
      "1월 5일에 같은 양이 한 번 더.",
      "1월 19일에 3억 5,300만 주.",
      "2월 2일에 다시 3억 5,300만 주. 합쳐서 13억 1,200만 주입니다."]
sc.append(FX("sched", "timeline", {"kicker": "앤트로픽 매도 제한 해제 · 누적(최대)", "title": "네 번에 걸쳐 풀린다", "fs": 1.25, "points": [
        {"date": "12월 15일", "v": 3.03, "big": "3억 300만 주", "sub": "첫 해제", "up": True},
        {"date": "1월 5일", "v": 6.06, "big": "6억 600만 주", "sub": "누적", "up": True},
        {"date": "1월 19일", "v": 9.59, "big": "9억 5,900만 주", "sub": "누적", "up": True},
        {"date": "2월 2일", "v": 13.12, "big": "13억 1,200만 주", "sub": "누적", "up": True, "color": "red"}],
        "at": [0, T(_l, "1월 5일에"), T(_l, "1월 19일에"), T(_l, "2월 2일에")]},
    _l, "앤트로픽 최종 투자설명서(한화투자증권 정리 · 경제타임스 2026-11-20)", "[4장] 해제 일정"))
_l = ["금액으로 보겠습니다. 11월 30일 종가 106달러로 계산하면,",
      "12월 15일에 풀리는 물량만 320억 달러 규모입니다.",
      "2월 2일까지는 1,400억 달러 가까이 됩니다."]
sc.append(FX("money", "vs2", {"hl_style": "spot", "kicker": "11월 30일 종가 106.45달러 기준 · 최대", "title": "풀리는 주식, 금액으로는", "items": [
        {"k": "12월 15일", "big": "약 320억 달러", "unit": "", "sub": "3억 300만 주", "bs": 84},
        {"k": "2월 2일까지", "big": "약 1,400억 달러", "unit": "", "sub": "13억 1,200만 주", "bs": 84, "color": "red"}]},
    _l, "앤트로픽 최종 투자설명서 2026-11-18 · 야후 파이낸스 2026-11-30 종가로 밸류노트 계산", "[4장] 금액 환산",
    hl=[("12월 15일에", 0), ("2월 2일까지는", 1)]))
sc.append(S(["il_L261113a_phone_vs_chart", "il_L261107s_phone_red", "il_L261110a_analyst_desk", "il_L261116p_yeouido_dawn_2026"],
    ["먼저 겪은 회사가 있습니다. 6월에 상장한 스페이스X입니다.",
     "최고 225달러였던 주가가, 첫 해제를 앞두고 108달러까지 내려갔습니다.",
     "정작 풀린 당일에는 9% 올랐습니다.",
     "시장은 풀리는 날보다 먼저 움직인다는 뜻입니다."],
    [P("225 → 108달러", "스페이스X · 첫 매도 제한 해제 직전", line=1, at=0.2)],
    "한국경제 2026-08-05 · 2026-08-07 · CNBC 2026-08-06", "[4장] 스페이스X 선례", **CL))
sc.append(S(["il_L261202k_floodgate", "ai_p1117_amodei_arms_smile", "commons_datacenter_2"],
    ["풀린다고 다 파는 건 아닙니다. 팔 수 있게 된다는 뜻입니다.",
     "앤트로픽도 이 물량이 주가에 미칠 영향은 예측할 수 없다고 적었습니다.",
     "다만 팔 수 있는 주식이 늘어나는 건 정해진 일정입니다."],
    [], "앤트로픽 최종 투자설명서 2026-11-18(토큰포스트)", "[4장] 예측할 수 없다", **CL))
sc.append(S(["commons_datacenter_3", "il_L261109p_dots_city", "commons_datacenter_4"],
    ["해제는 2월로 끝나지 않습니다. 내년 11월까지 23번에 걸쳐 풀립니다.",
     "대상 주식은 모두 155억 주 안팎입니다.",
     "증권가에서는 지수 편입으로 들어오던 매수가 끝난 뒤를 조심하라고 합니다."],
    [P("23차례 · 약 155억 주", "2027년 11월까지 매도 제한 해제", line=1, at=0.0)],
    "앤트로픽 최종 투자설명서(위키트리 2026-11-25) · 한화투자증권(경제타임스 2026-11-20)", "[4장] 23번", **CL))
sc.append(S(["il_L261107m_wallst_cheer", "ai_amodei_arms_right", "il_L261119u_analyst_screens"],
    ["11월 30일의 급등에는 AI 보안 이슈도 있었습니다.",
     "앤트로픽이 다음 모델 학습을 최소 6주 늦추고 보안을 강화하겠다고 했습니다.",
     "그러자 보안주가 함께 뛰었습니다. 기대 하나에 시장 전체가 움직인 겁니다."],
    [], "테크크런치·악시오스 2026-11-30 · 마켓워치 2026-11-30", "[4장] AI 보안", **CL))
sc.append(S(["il_L261116p_red_investor", "commons_nvidiahq_2"],
    ["여기까지 들으면 미국 얘기 같습니다.",
     "그런데 이 날짜들에 가장 크게 흔들리는 시장은 따로 있습니다."],
    [], "", "[4장] [R4] 미국 얘기 같지만", **CL))

# ───────── 5장 왜 한국이 더 흔들리나 ─────────
_l = ["6월 2일부터 11월 27일까지, 미국 나스닥은 7.8% 빠졌습니다.",
      "같은 기간 코스피는 46.1% 빠졌습니다."]
sc.append(CH(FX("gap", "vs2", {"hl_style": "spot", "kicker": "6월 2일 ~ 11월 27일", "title": "같은 기간, 다른 낙폭", "items": [
        {"k": "미국 나스닥", "big": "-7.8%", "sub": "", "bs": 130},
        {"k": "코스피", "big": "-46.1%", "sub": "", "bs": 130, "color": "red"}]},
    _l, "한국거래소·나스닥(서울신문 2026-11-29)", "[5장] [콜백] 낙폭 비교",
    hl=[("6월 2일부터", 0), ("같은 기간 코스피", 1)]), "왜 한국이 더 흔들리나"))
_l = ["11월 20일부터 코스피의 하루 등락률입니다.",
      "마이너스 5%, 마이너스 3%, 플러스 6%, 마이너스 6%.",
      "그리고 플러스 4%, 플러스 6%.",
      "8거래일 가운데 4번, 하루에 5% 넘게 움직였습니다."]
sc.append(FX("days", "board", {"kicker": "코스피 하루 등락률 · 종가", "title": "8거래일 가운데 4번, 5% 넘게", "cols": 4, "th": 170, "y0": 300, "step": 0.9, "tiles": [
        {"name": "11월 20일", "v": "-5.21%"}, {"name": "11월 23일", "v": "-3.31%"}, {"name": "11월 24일", "v": "+6.32%", "up": True}, {"name": "11월 25일", "v": "-6.16%"},
        {"name": "11월 26일", "v": "+0.29%", "up": True}, {"name": "11월 27일", "v": "+4.34%", "up": True}, {"name": "11월 30일", "v": "+6.21%", "up": True}, {"name": "12월 1일", "v": "+1.21%", "up": True}]},
    _l, "한국거래소 종가(인베스팅닷컴 과거 데이터 · 디지털타임스 2026-12-01)", "[5장] 하루 등락률 표"))
_l = ["급락할 때를 다시 보겠습니다. 11월 첫 주, 외국인은 5일 동안 10조 4,000억 원을 팔았습니다.",
      "그 물량을 개인과 기관이 8조 원 넘게 받았습니다.",
      "그 주에 코스피는 11.7% 빠졌고, 개인이 많이 산 종목은 평균 17.6% 떨어졌습니다."]
sc.append(FX("nov", "vs2", {"hl_style": "spot", "kicker": "11월 2일 ~ 6일 코스피 · 그 주 -11.7%", "title": "판 쪽과 받은 쪽", "items": [
        {"k": "외국인", "big": "-10.4조 원", "unit": "", "sub": "순매도", "bs": 88, "color": "red"},
        {"k": "개인 + 기관", "big": "+8.5조 원", "unit": "", "sub": "순매수 · 개인 선호 종목 평균 -17.6%", "bs": 88}]},
    _l, "한국거래소(서울신문 2026-11-09)", "[5장] 급락 때 판 쪽과 받은 쪽",
    hl=[("급락할 때를", 0), ("그 물량을", 1)]))
_l = ["반등할 때는 반대입니다. 어제까지 3거래일 동안 외국인이 5조 원 넘게 샀고,",
      "오늘 오전에도 8,000억 원 넘게 사고 있습니다. 개인과 기관은 팔고 있습니다.",
      "올해 외국인이 산 날과 판 날, 코스피가 같은 방향으로 간 날이 75.6%였습니다.",
      "내릴 때도 오를 때도 방향을 정한 건 외국인입니다. 그들이 다시 팔면 같은 일이 반복되기 쉽습니다."]
sc.append(FX("back", "vs2", {"hl_style": "spot", "kicker": "12월 2일 오전 10시 9분 코스피", "title": "오늘도 사는 쪽, 파는 쪽", "items": [
        {"k": "외국인", "big": "+8,247억 원", "unit": "", "sub": "직전 3거래일 약 +5.1조 원", "bs": 80},
        {"k": "개인 · 기관", "big": "-9,359억 원", "unit": "", "sub": "개인 -2,819억 · 기관 -6,540억", "bs": 80, "color": "red"}]},
    _l, "한국거래소(아주경제 2026-12-02 10:09 · 경제타임스 2026-12-02 · 서울신문 2026-11-09)", "[5장] [R5] 방향을 정하는 쪽",
    hl=[("반등할 때는", 0), ("개인과 기관은", 1)]))
sc.append(S(["il_L261113g3_won_desk", "il_L261108p_sales_office", "il_L261110a_office_exit", "il_L261202k_exit", "il_L261107s_empty_city_2020"],
    ["그리고 11월 30일, 외국인은 주식을 3조 원 가까이 사면서",
     "같은 날 코스피200 선물을 1조 2,840억 원 규모로 팔았습니다.",
     "선물을 판다는 건, 지수가 내리면 돈을 버는 쪽에 섰다는 뜻입니다.",
     "주식은 샀지만, 내릴 때 손실을 줄일 장치도 함께 걸어 둔 셈입니다.",
     "여기까지는 밸류노트의 해석입니다."],
    [P("-1조 2,840억 원", "11월 30일 외국인 코스피200 선물", line=1, at=0.2)],
    "한국거래소(한국면세뉴스 2026-12-01)", "[5장] 현물은 사고 선물은 팔았다 · 해석 분리", **CL))
sc.append(S(["commons_seouldept_1", "il_L261107m_subway_phone", "il_L261202k_coaster"],
    ["왜 한국이 더 흔들릴까요.",
     "지수의 절반이 반도체이고, 그 주가는 미국 AI 주식을 따라 움직이기 때문입니다.",
     "코스피200 변동성지수는 과거의 세 배 수준에 머물러 있습니다."],
    [P("과거의 3배", "코스피200 변동성지수", line=2, at=0.3)],
    "신한투자증권 2026-12-01(금융소비자뉴스)", "[5장] 반도체 쏠림 · 변동성", **CL))
sc.append(S(["il_L261119u_red_board", "il_L261119u_trader_calm"],
    ["KB증권이 내놓은 12월 코스피 범위는 4,300에서 6,200입니다.",
     "위아래 폭이 1,900포인트. 그만큼 변동성을 크게 본다는 뜻입니다."],
    [P("4,300 ~ 6,200", "KB증권 12월 코스피 예상 범위", line=0, at=0.8)],
    "재경일보 2026-12-01", "[5장] 1,900포인트", **CL))

# ───────── 결말 ─────────
_l = ["정리합니다. 네 가지를 다시 하나씩 놓겠습니다.",
      "첫째, 증안펀드. 실제로 사기 시작하는 날, 외국인이 사는지 파는지를 보십시오.",
      "둘째, 4일 청문회. 수출 통제에 대한 한마디입니다.",
      "셋째, 10일 새벽 연준. 금리보다 내년 계획을 보십시오.",
      "넷째, 15일 앤트로픽. 물량이 풀린 뒤에도 주가가 버티는지입니다.",
      "이 밖에 12월 셋째 주 마이크론 실적과, 18일 일본은행도 있습니다."]
sc.append(CH(FX("watch4", "docs", {"kicker": "2026년 12월 · 한국 시간", "title": "그날, 이것을 보십시오", "cols": 2, "cw": 780, "ch": 140, "y0": 290, "compact": True, "fs": 2.0, "docs": [
        {"no": "①", "tag": "증안펀드가 사는 날", "title": "외국인은 사나, 파나", "date": "날짜 미정"},
        {"no": "②", "tag": "4일 0시 청문회", "title": "수출 통제 발언", "date": "젠슨 황 · 미 상원"},
        {"no": "③", "tag": "10일 새벽 4시 연준", "title": "내년에 몇 번 더", "date": "금리보다 계획"},
        {"no": "④", "tag": "15일 앤트로픽", "title": "풀린 뒤 버티나", "date": "최대 3억 300만 주"}]},
    _l, "금융위원회 · 인베스팅닷컴 2026-11-30 · 연준 일정 · 앤트로픽 최종 투자설명서 · 이비엔 2026-12-01", "[볼 것] 네 가지 · 그날 볼 것",
    at=[("첫째", 0), ("둘째", 1), ("셋째", 2), ("넷째", 3)], at_scale=0.9), "그날 볼 것"))
sc.append(S(["il_L261116p_blue_board", "il_L261118a_storm_city", "il_L261114t_calendar_desk"],
    ["5일 만에 16% 오른 시장은, 5일 만에 16% 내릴 수도 있는 시장입니다.",
     "반등이 가짜라는 말이 아닙니다. 숫자만 보고 안심하면 안 된다는 말입니다.",
     "오늘, 달력에 이 날짜들부터 표시해 두십시오."],
    [], "", "[마무리] [북엔드] [콜백] 5일 16%", **CL))
sc.append(S(["il_L261119t_kr_investor_night"], ["여러분은 네 가지 가운데 무엇이 가장 걱정되십니까. 댓글로 남겨 주세요."], [], "", "[마무리] 질문"))
sc.append(S(["il_L261123s_fed_dawn"],
    ["여러분의 구독, 좋아요, 댓글은 영상 제작에 큰 힘이 됩니다."], [], "", "[마무리] 구독"))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

for _i, _s in enumerate(sc):
    if _s['v'].get('cut_by_line') and len(_s['v'].get('cuts', [])) != len(_s['lines']): raise SystemExit(f"줄 수≠컷 수: 장면 {_i} {_s['note']} 컷 {len(_s['v']['cuts'])} 줄 {len(_s['lines'])}")
ph = [c["lib"] for x in sc for c in x["v"].get("cuts", []) if str(c["lib"]).startswith(("il_", "ai_", "commons_"))]
dups = sorted({l for l in ph if ph.count(l) > 1})
if dups: raise SystemExit(f"같은 사진 두 번: {dups}")
for _i, _s in enumerate(sc):
    _k = [(b.get("kind"), b.get("line", 0), b.get("at", 0)) for b in (_s.get("sketch") or []) if b.get("kind") in ("punch", "lower", "quote", "steps", "tl", "stamp")]
    _lines = [l for _, l, _ in _k]
    if len(_lines) != len(set(_lines)): raise SystemExit(f"겹침: 장면 {_i} 같은 줄에 강조 2개 {_k}")

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "코스피 반등에 속으면 안 되는 이유 | 증안펀드 10조의 실체, 12월에 남은 경고 4가지"
spec.update({
 "id": "L261202-kospi-dec", "company": "KOSPI", "no_data": True, "series": "", "plan": "P261202-kospi-dec",
 "scheduled_at": "2026-12-02T11:45:00+09:00", "asof_date": "2026-12-02", "manual": True, "qa_rev": 4,
 "opening": "코스피 하루 6%·4거래일 12.5% 반등 → 안심해도 될까? 아직 아닙니다 → 조심할 것 네 가지(가린 카드) → 파월 원음 → 하나씩 연다",
 "hook_type": "큰 숫자 + 질문·부정 + 가린 카드 네 장 + 원음",
 "endscreen_target": "L261205-warsh", "endscreen_also": "L261204-rate",
 "title": TITLE,
 "doc_title": "반등에 속으면 안 되는 이유",
 "title_en": "Can you trust the KOSPI rebound? Dec 10 Fed decision, Dec 15 Anthropic lock-up, and four dates to watch",
 "description_head": "코스피가 5거래일 연속 올라 12월 2일 장중 5,400선을 되찾았습니다. 증안펀드가 돈을 걷기 시작했고 외국인이 돌아왔습니다. 그런데 이 반등 앞에는 날짜가 남아 있습니다. 12월 4일 젠슨 황 청문회, 12월 10일 새벽 4시 미국 연준의 금리 결정, 12월 15일 역대 최대 기업공개 앤트로픽의 매도 제한 해제(최대 3억 300만 주, 내년 2월 2일까지 최대 13억 1,200만 주)입니다.\n증안펀드가 실제로 무엇을 했는지, 11월 30일에 누가 사고 누가 팔았는지, 왜 미국 일정에 한국 증시가 더 크게 흔들리는지, 그리고 12월에 꼭 봐야 할 네 가지를 정리했습니다.\n\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 일부 장면은 AI로 생성한 이미지입니다. 2026년 12월 2일 오전 10시 기준. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "description_en": "KOSPI rebounded 11% in three sessions as Korea's stock stabilization fund began collecting capital and foreign buyers returned. But December still holds the Jensen Huang Senate hearing, the Dec 9 FOMC decision and the first Anthropic lock-up release on Dec 15. Some stills are AI-generated. Not investment advice.",
 "pinned_comment": "네 가지 경고 가운데 여러분이 가장 걱정하는 건 무엇인가요?\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 원음: 연준 FOMC 기자회견 2026.7·9·10, 잭슨홀 2022. 숫자 기준 2026년 12월 1일. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["조심할 것 네 가지를 하나씩 연다", "그날 무엇을 봐야 하는지"],
 "viewer_question": "코스피 반등을 믿어도 되나, 12월에 무엇을 조심해야 하나",
 "tags": ["코스피", "코스피 전망", "증안펀드", "12월 증시", "FOMC", "금리 인상", "앤트로픽", "보호예수", "젠슨 황", "외국인 순매수", "삼성전자", "SK하이닉스"],
 "search_keywords": ["코스피 전망", "증안펀드", "12월 FOMC", "앤트로픽 보호예수", "코스피 반등"],
 "sources": ["한국거래소 수급·지수(파이낸셜뉴스 2026-11-30, 한국면세뉴스·영남경제·재경일보 2026-12-01, 서울신문 2026-11-29)", "금융위원회 금융권 시장안정 긴급 점검회의 2026-11-30(매일일보·테크M)", "스마트비즈 2026-12-01", "비즈워치 2022-07-14·2026-11-30", "세이프머니·공감신문 2026-12-01", "인베스팅닷컴 2026-11-30", "와이드경제·반론보도닷컴·금융소비자뉴스 2026-12-01", "연준 FOMC 기자회견 2026-07-29·09-16·10-28", "서울파이낸스·한국경제·문화일보·디지털타임스·강원도민일보·농민신문 2026-12-01", "인베스팅닷컴 코스피 과거 데이터", "캔자스시티 연준 잭슨홀 2022-08-26", "앤트로픽 최종 투자설명서 2026-11-18(경제타임스 2026-11-20, 토큰포스트)", "CNBC·로이터 2026-11-19", "야후 파이낸스 2026-11-30", "테크크런치·악시오스·마켓워치 2026-11-30"],
 "format_note": "2026-12-02 07:55 대표 '후킹 약함 · 네 가지 블러 후 하나씩 공개 · 증안펀드·자본비율을 표와 코드 그래픽으로 정확히 · 초반 원음' 반영(qa_rev 3). 2026-12-02 01:33 대표 '증안펀드만 얘기하지 말고, 남은 변동성 이벤트(금리 인상·앤트로픽 대규모 물량) 위주로 조심하라는 내용' — 원음 자막만, 진행자 컷 2회, 해석 분리, 매수·매도 권유 없음",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 워시 편에서 받아쓰기로 확정한 구간 재사용.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb": {"photo": G("il_L261202k_thumb_trap"), "focus_x": 0.65, "l1": "코스피 반등", "l2": "속으면 안 된다", "pos": "left"},
 "scenes": sc,
})
for _s in spec['scenes']:
    _v = _s.get('v') or {}; _cs = _v.get('cuts') or []
    if len(_cs) < 2 or _v.get('cut_by_line') or any(str(c.get('lib', '')).endswith('.mp4') for c in _cs): continue
    _sec = sum(len(l.replace(' ', '')) for l in _s.get('lines', []) if isinstance(l, str)) / 6.1 + 0.6 * len(_s.get('lines', []))
    _d = round(max(2.5, _sec / len(_cs)), 2)
    for c in _cs[:-1]: c['d'] = _d
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
long_ = [(i, len(l.replace(' ', ''))) for i, s in enumerate(sc) if not s.get('sot') and s['v'].get('cut_by_line') for l in s['lines'] if len(l.replace(' ', '')) > 48]
print('긴 줄(사진 7초 위험):', long_)
