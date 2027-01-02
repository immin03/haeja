import json, os
# [2027-01-02 13시 — 대표 "네모칸으로 왔다 갔다 하는 건 투박하다, 그려지는 그래픽으로 · 움직이는 화면 비중을 최대한": vs2 카드 7곳 → bars·wfall·frac·lchart spans, 사진 44컷 → 실사 영상(저장소 Mixkit 무료 소재 + 일본은행 12/18·연준 12/9 기자회견 화면), 못 구한 곳만 AI 사진]
# [2027-01-02 재검수 — 대표 "한 번 더 검수한 다음 렌더링 다시(재미·기획·개연성·전개 속도)": 해가 바뀌어 올해/내년 표현 정리, 값은 12월 31일 마지막 거래일 816원(연중 최저 12월 14일 811원), 1장 첫 그래프 반복 줄임, 1,000만원 환산 2곳, 4장 첫 카드 결론 한 줄, 볼 숫자에 지금 값]
# [2026-12-31 개편 — 대표 12/31 "엔화 편을 더 디테일하게 개선": 11분 → 8분대, 순서 = 19년 전 14개월 → 그때 오른 건 원화 → 지금 빠진 것도 원화 → 37년 3번 → 볼 숫자 3가지. 개월 표기, 12월 30일 종가 820원, 도입은 사진 + 숫자 한 줄]
# (처음 기획) 엔화 전망 — 100엔 817원(19년 만의 최저) · 엔화 예금 11조원 → 금리를 올려도 안 오르는 이유 → 빠진 건 엔화가 아니라 원화 쪽 → 19년 전 14달(금융위기) → 37년간 3번 → 지금 볼 숫자 3가지
# 대표 2026-12-29 00:46 "지금까지 한 것 전부 분석하고 경쟁자 벤치마킹해서 적정선으로 제안" → 01:08 "엔화로 계획안 디테일하게 쓰고 렌더링 바로 진행" → 01:10 "엄청 빠르게 넘기는 건 우리 영상에 안 어울린다"
# 기획: 프로젝트 문서 claude/youtube/drafts/P261229-yen-plan.md · 분석 claude/youtube/strategy-review-2026-12-29.md · yt_plans P261229-yen
# 원칙: 매수·매도 권유 없음 · 과거 사례는 3번뿐이라는 한계 명시 · 환율 계산은 FRED 고시 환율(서울 재정환율과 몇 원 차이)임을 표기 · 큰따옴표는 실제 발언에만 · 화면은 기존 호흡(빠른 넘김 없음)
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261229-yen'; TAG = 'L261229y'
OUT = HJ + '/scripts/youtube/long/' + os.environ.get('SPEC_DIR', 'staging') + f'/{ID}.json'
GL = HJ + f'/scripts/youtube/long/globe/cfg_{TAG}/'
os.makedirs(GL, exist_ok=True)
PENDING = set()
RATE = 6.1 * 1.03
DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{ID}_data.json')))

def P_(stem):
    if not stem.startswith(('il_', 'commons_')): stem = f'il_{TAG}_' + stem
    for ext in ('.jpeg', '.png', '.jpg'):
        if os.path.exists(LIB + stem + ext): return stem + ext
    if os.environ.get('DRAFT'): PENDING.add(stem); return stem + '.jpeg'
    raise SystemExit('missing photo ' + stem)

def S(cuts, lines, sketch=None, src="", note="", **kw):
    for c in cuts:
        if c.endswith('.mp4'): assert os.path.exists(LIB + c), 'missing clip ' + c
    v = {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": P_(c) if not c.endswith('.mp4') else c} for c in cuts], "wash_amt": 0.85, "cine": True, "doc_cine": True}
    v.update(kw.pop('v', {}))
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw); return d
def CH(scene, chapter): scene["chapter"] = chapter; return scene
def HOLD(scene, sec=1.0):
    scene["pause_after"] = dict(scene.get("pause_after") or {}, **{str(len(scene["lines"]) - 1): sec}); return scene
def P(t, line=0, at=0.4, color="red"): return {"kind": "punch", "text": t, "sub": "", "line": line, "at": at, "color": color, "hold": 2.6}
def steps(title, rows, line=0, at=0.3): return {"kind": "steps", "title": title, "rows": rows, "on": None, "line": line, "at": at}

def lsec(l): return len(l.replace(" ", "")) / RATE + 0.35
def _t(lines, frag):
    li = next(i for i, l in enumerate(lines) if frag in l)
    return round(sum(lsec(l) for l in lines[:li]) + len(lines[li][:lines[li].index(frag)].replace(' ', '')) / RATE - 0.15, 2)
def FX(name, mode, cfg, lines, src="", note="", hl=None, secs=None):
    if hl: cfg = dict(cfg, hl=[[_t(lines, f), i] for f, i in hl])
    sec = secs or round(sum(lsec(l) for l in lines) + 6)
    json.dump({"page": "fx_bw.html", "mode": mode, "secs": sec, "cfg": cfg}, open(GL + name + '.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_{TAG}_fx_{name}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return HOLD({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": True, "doc_cine": True},
                 "sketch_add": [], "asof": False, "src": src, "sketch": [], "lines": lines, "note": note})
def V4(kicker, title, items, foot): return dict(kicker=kicker, title=title, y0=340, hl_style="pop", items=items, foot=foot)
def I_(k, big, unit="", color=None, bs=96):   # 숫자와 단위는 big 한 덩어리로 붙여 쓴다(대표 12/28 18:18 "0명처럼 붙여서")
    d = {"k": k, "big": big, "unit": unit, "bs": bs}
    if color: d["color"] = color
    return d
def LCH(name, kick, title, ser, marks, xl, lines, src, note, foot):
    return FX(name, "lchart", dict(kicker=kick, title=title, ser=ser, xl=xl, t0=0.8, dur=2.4, y0=250, ch=640,
        marks=[dict(d=d, label=lb, color=col, up=up, at=_t(lines, fr)) for d, lb, col, up, fr in marks], foot=foot), lines, src, note)

FOOT = "밸류노트 계산 · 미국 연준 고시 환율(원·달러 ÷ 엔·달러) · 서울 재정환율과는 몇 원 차이가 납니다"
SRC_NOW = "한국경제TV 2026-12-31(2026년 마지막 거래일 원·엔 재정환율 100엔당 816.33원, 2007-12-27 819.83원 이후 최저 · 연중 최저 12월 14일 811.62원 · 연중 최고 6월 5일 974.06원 · 원·달러 1,325.9원) · 머니투데이방송 2026-12-13(6월 말 950원대) · 데일리안 2026-12-08(2007-12-17 818.62원 이후 최저) · 토큰포스트 2026-12-24(100엔당 825원)"
SRC_DEP = "허핑턴포스트코리아 2026-12-21(5대 은행 엔화 예금: 2025년 말 1조 721억 엔 · 2026년 5월 말 8,796억 엔 · 12월 10일 1조 3,276억 엔, 약 11조 950억원 · 6월 이후 약 4,480억 엔, 약 3조 7,440억원 증가)"
SRC_FRED = "밸류노트 계산: 미국 연준 고시 환율 FRED DEXKOUS · DEXJPUS(1990-01-03~2026-12-18, 9,241거래일), 100엔당 원 = 원·달러 ÷ 엔·달러 × 100. 서울 재정환율과 몇 원 차이"
SRC_BOJ = "파이낸셜뉴스 2026-12-18(일본은행 1.25% → 1.5%, 1995년 이후 31년 만에 최고 · 6월·9월에 이어 올해 3번째, 1989년 이후 37년 만 · 찬성 7 반대 2, 반대 2명은 다카이치 내각 임명) · 일본은행 2026-12-18 총재 기자회견(THE PAGE 중계)"
SRC_GAP = "미국 연준 2026-12-09(기준금리 4.00% → 4.25%, 경제전망: 위원 18명 중 2027년 2번 인상 9명 · 3번 8명) · " + SRC_BOJ
SRC_JP = "중앙일보 2026-11-12(다카이치 내각 재정 지출과 재정 악화 우려 · 일본은행 10월 수입물가지수 전년 대비 +24.8%) · 데일리안 2026-12-08(일본 외환시장 개입 15조 엔 이상, 100엔당 820원 기준 약 123조원)"
SRC_KR = "머니투데이방송 2026-12-13(한국 11월 무역수지 486억 달러 흑자 · 일본 6개월 연속 적자, 환율 1,335원 기준 약 65조원) · 파이낸셜뉴스 2026-12-14(iM증권: 경상수지 흑자 GDP 대비 20% 육박 · 내년 100엔당 700원대 가능성)"
SRC_08 = "연합뉴스 2008-10(원·엔 고시환율 사상 최고, 엔화 대출 기업 원금 2배 가까이) · 한국거래소(코스피 종가 2007-10-31 2,064.85 · 2008-10-24 938.75) · " + SRC_FRED
SRC_ETF = "뉴시스 2026-08-03(7월 한 달 개인, 국내 유일 엔화 선물 ETF 626억원 순매수 · 한 달 수익률 -5.86%)"

# ───────── 실제 영상(우에다 가즈오 총재 12월 18일 기자회견, THE PAGE 중계 youtu.be/8EtPgcigCBc) ─────────
# at = [클립 안 시작 초, 길이] — 받아쓰기·무음 구간으로 맞춘 값
SOTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{ID}_sots.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{ID}_sots.json')) else {}
def SOT(key, note):
    c = SOTS.get(key)
    if not c:
        assert os.environ.get('DRAFT'), 'SOT 없음 ' + key
        return None
    clip = c['clip']; assert os.path.exists(LIB + clip), clip
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip, "start": 0}], "wash_amt": 0.85, "cine": True, "doc_cine": True, "news_scale": 0.66},
            "sketch_add": [], "asof": False, "src": "일본은행 2026-12-18 총재 기자회견(THE PAGE 중계)", "sketch": [{"kind": "lower", "text": "우에다 가즈오", "sub": "일본은행 총재 · 12월 18일 기자회견", "line": 0, "at": 0.3}],
            "lines": c['lines'], "note": note, "news": True, "sot": {"clip": clip, "start": 0, "dur": c['dur'], "rms": 0.085, "at": c['at']}}

sc = []
def add(s):
    if s is not None: sc.append(s)


# ───────── 훅 (45초 안) — 사진 + 숫자 한 줄(기존 방식) ─────────
add(S(["tokyo_4231.mp4"], ["100엔이 816원입니다. 19년 만에 가장 낮은 수준입니다."], [P("100엔 816원 · 19년 만의 최저", line=0, at=0.4)], SRC_NOW, "[훅0] 결론 숫자로 시작"))
_l = ["그런데 은행의 엔화 예금은 줄지 않았습니다. 5월 말 8,796억 엔에서 12월 10일 1조 3,276억 엔으로 늘었습니다. 우리 돈으로 약 11조원입니다."]
add(FX("dep", "bars", dict(kicker="5대 은행 엔화 예금 잔액 · 2026년", title="값이 내려갈수록 더 샀다", vmax=14500,
    bars=[dict(k="5월 말", v=8796, txt="8,796억 엔", ts=68, at=_t(_l, "5월 말")), dict(k="12월 10일", sub="약 11조원", v=13276, txt="1조 3,276억 엔", ts=68, color="pink", at=_t(_l, "12월 10일"))],
    bracket={"from": 0, "to": 1, "label": "+4,480억 엔", "ts": 64, "at": _t(_l, "우리 돈으로")},
    foot="허핑턴포스트코리아 2026.12.21 · 5대 은행 집계"), _l, SRC_DEP, "[훅] 엔화 예금은 늘었다(막대가 자라는 그래픽)", secs=round(lsec(_l[0]) + 4)))
add(S(["hk_buy_more"], ["값이 내려갈수록 더 샀다는 뜻입니다. 기다리는 숫자가 있기 때문입니다."], [], SRC_DEP, "[훅] 기다리는 숫자"))
_l = ["19년 전 12월에도 100엔은 818원이었습니다. 그리고 14개월 뒤, 1,600원을 넘었습니다."]
add(LCH("tease", "100엔 값 · 2007년 9월 ~ 2009년 3월", "818원 → 14개월 뒤 1,618원",
    [q for q in DATA["y2005"] if "2007-09-01" <= q[0] <= "2009-03-31"],
    [("2007-12-17", "2007년 12월 · 818원", "ivory", True, "19년 전 12월에도"), ("2009-02-20", "2009년 2월 · 1,618원", "pink", True, "그리고 14개월")],
    [["2007-09-07", "2007년 9월"], ["2009-03-27", "2009년 3월"]], _l, SRC_FRED + " · 데일리안 2026-12-08(2007-12-17 재정환율 818.62원)", "[훅] 19년 전 같은 값 → 14개월 뒤", FOOT))
add(S(["vcalculator_47415.mp4", "vcharts_41201.mp4"],
    ["이번에도 그렇게 될까요? 37년 동안의 환율을 직접 계산했습니다.",
     "그때 실제로 무엇이 올랐는지, 그리고 지금 봐야 할 숫자 3가지를 보여 드리겠습니다."],
    [], SRC_FRED, "[훅] 질문 + [약속] 그때 무엇이 올랐는지 · 볼 숫자 3가지 (답은 가림)"))
add({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": P_("c2_tokyo_dusk")}], "wash_amt": 0.85, "cine": True, "ident": True},
     "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장 19년 전의 14개월 ─────────
_l = ["그 14개월을 다시 보겠습니다. 2007년 12월 818원이던 100엔은, 2009년 2월 1,618원이 됩니다. 약 2배입니다."]
add(CH(LCH("y07", "100엔 값 · 2005년 7월 ~ 2009년 6월", "818원 → 14개월 뒤 1,618원", DATA["y2005"],
    [("2007-12-17", "2007년 12월 · 818원", "ivory", True, "2007년 12월 818원"), ("2009-02-20", "2009년 2월 · 1,618원", "pink", True, "2009년 2월 1,618원")],
    [["2005-07-01", "2005년 7월"], ["2009-06-30", "2009년 6월"]], _l,
    SRC_FRED + " · 데일리안 2026-12-08(2007-12-17 재정환율 818.62원) · 허핑턴포스트코리아 2026-12-21(2009년 3월 1,620원)", "[1장] 19년 전 그래프 [콜백] 훅의 820원 → 1,600원", FOOT), "19년 전의 14개월"))
add(S(["voldman_46776.mp4", "c2_yen_wall"], ["이 숫자만 보면 답은 간단해 보입니다. 1,000만원을 엔화로 바꿔 기다리기만 하면, 14개월 뒤 2,000만원 가까이 되는 겁니다."], [P("1,000만원 → 약 1,980만원", line=0, at=0.55, color="gold")], SRC_FRED + "(818원 → 1,618.73원, 1.98배)", "[1장] [가짜 결말]"))
add(S(["vwallstreet_24515.mp4", "vfinance_47792.mp4", "vstockmarket_47012.mp4"],
    ["그런데 그 14개월은 세계 금융위기였습니다. 2008년 9월 미국 투자은행 리먼브러더스가 파산했습니다.",
     "코스피는 2007년 10월 2,064에서 2008년 10월 938까지 내려갔습니다. 1년 만에 절반 아래가 됐습니다."],
    [P("코스피 2,064 → 938", line=1, at=0.35)], SRC_08, "[1장] 뒤집기 ① 그 14개월은 금융위기"))
_l = ["100엔에 몇 원인지는 두 가지 환율로 정해집니다. 1달러에 몇 원인지, 그리고 1달러에 몇 엔인지입니다.",
      "그래서 100엔 값이 오르는 경우도 둘입니다. 엔화가 강해지거나, 원화가 약해지거나입니다."]
add(FX("form", "frac", dict(kicker="100엔 값이 정해지는 방법", title="100엔 값이 오르는 2가지 경우", res="100엔 값",
    num=dict(k="원·달러 환율", sub="1달러에 몇 원"), den=dict(k="엔·달러 환율", sub="1달러에 몇 엔"),
    at=[_t(_l, "1달러에 몇 원인지"), _t(_l, "그리고 1달러에 몇 엔인지")],
    cases=[dict(which="bot", txt="엔화 강세", at=_t(_l, "엔화가 강해지거나")), dict(which="top", txt="원화 약세", at=_t(_l, "원화가 약해지거나"))],
    sum=dict(txt="둘 중 하나만 일어나도 100엔 값은 오른다", at=_t(_l, "원화가 약해지거나") + 1.3)),
    _l, SRC_FRED, "[1장] 원·엔은 두 환율로 정해진다(분수로 그려지는 그래픽)"))
_l = ["그 14개월을 둘로 나눠 보겠습니다. 엔화는 달러에 대해 21% 올랐습니다.",
      "같은 기간 1달러는 933원에서 1,520원이 됐습니다. 원·달러 환율이 63% 뛰었습니다.",
      "100엔 값이 2배가 된 힘의 대부분은, 원화 가치가 떨어진 데서 나왔습니다."]
add(FX("d07", "wfall", dict(kicker="2007년 12월 17일 → 2009년 2월 20일", title="2배를 만든 건 대부분 원화였다", vmax=1850,
    start=dict(k="2007년 12월", v=818, txt="818원"),
    steps=[dict(k="엔화 강세", sub="달러 대비", dv=168, txt="+21%", at=_t(_l, "엔화는 달러에")), dict(k="원화 약세", sub="933원 → 1,520원", dv=632, txt="+63%", color="pink", at=_t(_l, "같은 기간"))],
    end=dict(k="2009년 2월", v=1618, txt="1,618원", at=_t(_l, "100엔 값이 2배")), foot=FOOT),
    _l, SRC_FRED + "(2007-12-17 원·달러 933.4 · 엔·달러 113.2 → 2009-02-20 1,519.5 · 93.87)", "[1장] 14개월 분해(단계별로 쌓이는 그래픽) — 약속 ①의 답"))
add(S(["vdocuments_45923.mp4", "vfactory_17675.mp4"],
    ["피해도 컸습니다. 당시 엔화로 대출을 받았던 국내 기업들은, 갚아야 할 원금이 2배 가까이 불었습니다."],
    [], SRC_08, "[1장] 엔화 대출 기업"))
add(S(["c4_won_fall", "vseoul_30161.mp4"],
    ["그때 오른 건 엔화라기보다, 무너진 원화였습니다.",
     "그럼 지금 100엔 값이 내려간 건, 엔화가 약해져서일까요?"],
    [P("오른 건 엔화가 아니라 무너진 원화", line=0, at=0.4, color="gold")], SRC_FRED, "[1장] 핵심 한 줄 + 리후킹 [R1]"))

# ───────── 2장 지금 빠진 것도 엔화가 아니었다 ─────────
_l = ["2026년을 보겠습니다. 100엔은 6월 말까지 950원 안팎이었습니다.",
      "7월부터 내려가 12월 14일 811원을 찍었습니다. 반년 만에 14% 빠졌고, 마지막 거래일인 12월 31일에도 816원이었습니다."]
add(CH(LCH("y26", "100엔 값 · 2026년", "950원대 → 816원, 반년 만에 -14%", DATA["y2026"],
    [("2026-06-25", "6월 말 · 950원대", "ivory", True, "6월 말까지"), ("2026-12-14", "12월 14일 · 811원", "pink", False, "12월 14일")],
    [["2026-01-02", "1월"], ["2026-06-25", "6월"]], _l, SRC_NOW + " · " + SRC_FRED, "[2장] 올해 100엔 값(그래프)", FOOT), "지금 빠진 것도 엔화가 아니었다"))
add(S(["c6_wallet", "vfinance_47735.mp4", "c1_safe_notes", "vsmartphone_4915.mp4"],
    ["6월 말에 1,000만원으로 엔화를 샀다면, 지금은 약 860만원입니다. 반년 만에 140만원이 줄었습니다.",
     "그런데도 같은 기간 5대 은행의 엔화 예금은 4,480억 엔 늘었습니다. 우리 돈으로 약 3조 7천억원이 새로 들어온 겁니다. 내려갈 때마다 싸다고 본 겁니다."],
    [P("1,000만원 → 약 860만원", line=0, at=0.4), P("반년 동안 약 3조 7천억원", line=1, at=0.5, color="gold")], SRC_DEP + " · " + SRC_NOW + "(950원 안팎 → 816.33원, 1,000만원 × 816.33 ÷ 950 = 약 859만원)", "[2장] 보유자 환산 + 엔화 예금 흐름"))
_l = ["6월 말부터 12월 중순까지 두 환율을 따로 보겠습니다. 1달러는 163엔에서 162엔이 됐습니다. 엔화는 달러에 대해 거의 그대로였습니다.",
      "같은 기간 1달러는 1,549원에서 1,324원이 됐습니다. 원화가 달러에 대해 크게 오른 겁니다."]
add(FX("h2", "wfall", dict(kicker="2026년 6월 30일 → 12월 14일", title="엔화는 그대로, 원화가 올랐다", vmax=1150,
    start=dict(k="6월 말", v=952, txt="950원대"),
    steps=[dict(k="엔·달러 환율", sub="163엔 → 162엔", dv=5, txt="거의 그대로", ts=60, at=_t(_l, "1달러는 163엔")), dict(k="원·달러 환율", sub="1,549원 → 1,324원", dv=-139, txt="-14.5%", color="pink", at=_t(_l, "같은 기간"))],
    end=dict(k="12월 중순", v=818, txt="810원대", at=_t(_l, "원화가 달러에")), foot=FOOT),
    _l, SRC_FRED + "(2026-06-30 원·달러 1,548.78 · 엔·달러 162.61 → 2026-12-14 1,324.03 · 161.79)", "[2장] 하반기 분해(단계별 그래픽)"))
add(S(["c3_scale", "vseoul_20093.mp4", "vkorea_30146.mp4"],
    ["지난 반년 동안 100엔 값이 14% 빠진 건, 엔화가 더 약해져서가 아니라 원화가 강해졌기 때문입니다.",
     "엔화 예금의 평가액을 줄인 건, 일본이 아니라 한국 쪽 숫자였습니다."],
    [P("엔화가 아니라 원화", line=0, at=0.55, color="gold")], SRC_FRED, "[2장] 핵심 한 줄 [콜백] 1장의 원화"))
add(S(["ship_30979.mp4", "vsemiconductor_1140.mp4", "containership_30467.mp4"],
    ["원화가 강해진 배경은 수출입니다. 지난해 11월 한국의 무역수지는 486억 달러, 우리 돈으로 약 65조원 흑자였습니다. 같은 달 일본은 6개월 연속 적자였습니다."],
    [P("11월 무역수지 +486억 달러", line=0, at=0.4, color="gold")], SRC_KR, "[2장] 원화 강세의 배경"))
add(S(["broll_L261229y_ueda_in.mp4"], ["그럼 일본은 무엇을 했을까요? 12월 18일, 일본은행 기자회견입니다."], [], SRC_BOJ, "[2장] 실제 영상 ① 소개"))
add(SOT("dec", "[2장] 실제 영상 ① 1.25% → 1.5% 결정"))
add(S(["vanalytics_46746.mp4", "c6_boj_gate", "vunitedstates_19414.mp4"],
    ["31년 만에 가장 높은 금리이고, 2026년에만 3번째 인상이었습니다. 그런데 그날에도 엔화는 1달러에 161엔대 그대로였습니다.",
     "이유로 가장 많이 꼽히는 건 미국과의 금리 차이입니다."],
    [P("금리를 올린 날에도 161엔대", line=0, at=0.55)], SRC_BOJ + " · " + SRC_FRED + "(엔·달러 12월 17일 161.64 · 12월 18일 161.67)", "[2장] 인상한 날 엔화"))
_l = ["미국 기준금리는 12월 9일 인상으로 4.25%가 됐습니다. 일본이 1.5%로 올려도 차이는 2.75%포인트입니다.",
      "게다가 미국 연준 위원 18명 중 17명은 올해에도 금리를 2번 이상 더 올려야 한다고 봅니다. 일본이 따라가도 차이가 좁혀지지 않는 겁니다."]
add(FX("gap", "bars", dict(kicker="기준금리 · 2026년 12월", title="올려도 좁혀지지 않는 차이", vmax=5.0,
    bars=[dict(k="미국", sub="12월 9일 인상", v=4.25, txt="4.25%", at=_t(_l, "미국 기준금리는")), dict(k="일본", sub="12월 18일 인상", v=1.5, txt="1.5%", at=_t(_l, "일본이 1.5%로"))],
    bracket={"from": 0, "to": 1, "label": "2.75%포인트", "sub": "금리 차이", "ts": 68, "at": _t(_l, "차이는")},
    foot="미국 연준 2026.12.9 · 일본은행 2026.12.18"), _l, SRC_GAP, "[2장] 금리 차이(막대 그래픽)"))
add(S(["broll_L261229y_ueda_q.mp4"], ["우에다 가즈오 총재도 엔화 약세에 대한 질문을 받았습니다. 답은 이랬습니다."], [], SRC_BOJ, "[2장] 실제 영상 ② 소개"))
add(SOT("abroad", "[2장] 실제 영상 ② 해외 정책도 함께 봐야"))
add(S(["broll_L261229y_ueda_b.mp4", "vdocuments_24632.mp4"],
    ["일본만 봐서는 답이 안 나온다는 뜻입니다.",
     "그럼 엔화는 언제 올랐을까요? 1990년부터 전부 확인해 봤습니다."],
    [], SRC_BOJ, "[2장] 정리 + 리후킹 [R2]"))

# ───────── 3장 37년 동안 엔화가 크게 오른 3번 ─────────
add(CH(S(["vcalculator_34126.mp4", "vstockmarket_47016.mp4", "vcharts_45706.mp4"],
    ["밸류노트는 1990년 1월부터 2026년 12월까지 37년, 9,241일의 환율로 100엔 값을 계산했습니다.",
     "100엔 값이 1년 반 넘게 내려가며 고점에서 25% 이상 빠진 뒤 바닥을 찍은 때는, 3번이었습니다."],
    [P("37년 · 9,241일", line=0, at=0.5, color="gold")], SRC_FRED, "[3장] 계산 방법"), "37년 동안 엔화가 크게 오른 3번"))
_l = ["1997년 2월, 2007년 7월, 2015년 6월입니다. 그리고 지금이 4번째입니다."]
add(LCH("long", "100엔 값 · 1990년 ~ 2026년", "긴 하락 뒤 바닥은 3번, 지금이 4번째", DATA["quarter"],
    [("1997-03-31", "1997년", "ivory", False, "1997년 2월"), ("2007-06-29", "2007년", "ivory", False, "2007년 7월"), ("2015-06-30", "2015년", "ivory", False, "2015년 6월"), ("2026-12-18", "지금", "pink", False, "그리고 지금")],
    [["1990-03-30", "1990년"], ["2008-03-31", "2008년"], ["2026-12-18", "2026년"]], _l, SRC_FRED, "[3장] 37년 그래프", FOOT + " · 분기 말 값"))
_l = ["첫 번째는 1997년입니다. 바닥 694원에서 1년 뒤 1,326원, 91% 올랐습니다. 아시아 외환위기였습니다.",
      "두 번째가 방금 본 2007년입니다. 바닥 746원에서 1년 7개월 뒤 1,618원, 117% 올랐습니다. 세계 금융위기였습니다.",
      "세 번째는 2015년입니다. 바닥 890원에서 1년 뒤 1,093원, 23% 올랐습니다. 중국 증시가 급락하고, 영국이 유럽연합 탈퇴를 결정한 때였습니다."]
add(FX("c3", "bars", dict(kicker="100엔 값이 바닥에서 오른 폭", title="3번 모두 시장이 흔들릴 때", vmax=135,
    bars=[dict(k="1997년", sub="아시아 외환위기", v=91, txt="+91%", at=_t(_l, "첫 번째는")), dict(k="2007년", sub="세계 금융위기", v=117, txt="+117%", color="pink", at=_t(_l, "두 번째가")), dict(k="2015년", sub="중국 급락 · 브렉시트", v=23, txt="+23%", at=_t(_l, "세 번째는"))],
    foot=FOOT), _l, SRC_FRED + "(1997-02-19 693.89 → 1998-02-19 1,325.94 · 2007-07-06 745.84 → 2009-02-20 1,618.73 · 2015-06-03 890.16 → 2016-06-03 1,092.62)", "[3장] 3번의 반등(막대 그래픽) — 약속 ①"))
add(S(["vstorm_45239.mp4", "c5_seoul_1997", "c5_queue2", "vstorm_9704.mp4", "c5_dawn"],
    ["3번에는 공통점이 있습니다. 일본 경제가 좋아져서 엔화가 오른 적은 없었습니다. 3번 모두 세계 금융시장이 크게 흔들릴 때였습니다.",
     "그리고 크게 오른 2번은, 원화 가치가 급락한 위기였습니다. 1997년에는 원·달러 환율이 1년 만에 94% 뛰었습니다.",
     "엔화 예금은 값이 싸서 오른 자산이 아니라, 위기 때 오른 자산이었습니다. 다만 사례가 3번뿐이고, 같은 일이 반복된다는 보장은 없습니다."],
    [P("3번 모두 위기 때 올랐다", line=0, at=0.6, color="gold")], SRC_FRED + "(1997년 원·달러 862.5 → 1,674)", "[3장] 공통점과 한계 [콜백] 원화"))
add(S(["vshanghai_31043.mp4", "vshanghai_31061.mp4", "c5_london_2016"],
    ["가장 덜 오른 2015년은 반대였습니다. 원화는 6% 약해지는 데 그쳤고, 엔화가 달러에 대해 16% 올랐습니다. 원화가 버틴 해에는, 오른 폭도 가장 작았습니다."],
    [], SRC_FRED + "(원·달러 1,104.33 → 1,167.79 · 엔·달러 124.06 → 106.88)", "[3장] 2015 분해"))
_l = ["하나 더 있습니다. 100엔이 지금과 같은 816원까지 처음 내려온 건 2006년 2월이었습니다.",
      "그때 싸다고 엔화를 샀다면, 1년 5개월 동안 더 내려가는 걸 지켜봐야 했습니다. 2007년 7월 바닥은 746원이었습니다."]
add(LCH("y06", "100엔 값 · 2005년 7월 ~ 2008년 3월", "816원에서도 1년 5개월 더 내려갔다",
    [q for q in DATA["y2005"] if q[0] <= "2008-03-31"],
    [("2006-02-01", "2006년 2월 · 816원", "ivory", True, "2006년 2월"), ("2007-07-06", "2007년 7월 · 746원", "pink", False, "2007년 7월 바닥")],
    [["2005-07-01", "2005년 7월"], ["2008-03-28", "2008년 3월"]], _l,
    SRC_FRED + "(2006-02-01 816.29원 · 2007-07-06 745.84원)", "[3장] 뒤집기 ② 싸다고 산 뒤 1년 5개월", FOOT))
add(S(["c4_hourglass", "voldman_49020.mp4"],
    ["816원에서 9% 더 내려간 값입니다. 가장 싸다는 사실이, 바닥이라는 뜻은 아니었습니다.",
     "그럼 지금은 무엇을 봐야 할까요?"],
    [P("싸다고 바닥은 아니었다", line=0, at=0.4, color="gold")], SRC_FRED, "[3장] 정리 + 리후킹 [R3]"))

# ───────── 4장 지금 볼 숫자 3가지 ─────────
_l = ["과거 3번의 하락은 각각 1년 10개월, 7년 10개월, 3년 8개월 이어졌습니다.",
      "이번 하락은 2020년 3월 1,174원에서 시작해 6년 9개월째이고, 30% 빠졌습니다.",
      "기간도 폭도 과거 3번의 범위 안에 들어와 있습니다. 하지만 이것만으로는 바닥인지 알 수 없습니다."]
add(CH(FX("dur", "lchart", dict(kicker="100엔 값이 내려간 기간과 폭 · 1990년 ~ 2026년", title="이번은 6년 9개월째, -30%", ser=DATA["quarter"], t0=0.6, dur=2.0, y0=250, ch=660,
    xl=[["1990-03-30", "1990년"], ["2008-03-31", "2008년"], ["2026-12-18", "2026년"]],
    spans=[dict(d0="1995-04-19", d1="1997-02-19", label="1년 10개월", sub="-27%", at=_t(_l, "1년 10개월")), dict(d0="1999-09-24", d1="2007-07-06", label="7년 10개월", sub="-36%", at=_t(_l, "7년 10개월")),
           dict(d0="2011-10-04", d1="2015-06-03", label="3년 8개월", sub="-43%", at=_t(_l, "3년 8개월")), dict(d0="2020-03-09", d1="2026-12-18", label="6년 9개월째", sub="-30%", color="pink", at=_t(_l, "이번 하락은"))],
    foot=FOOT + " · 분기 말 값"), _l, SRC_FRED + "(고점 1995-04-19 950 · 1999-09-24 1,165 · 2011-10-04 1,558 · 2020-03-09 1,174)", "[4장] 지금 위치(37년 그래프에 하락 구간을 칠하는 그래픽)"), "지금 볼 숫자 3가지"))
add(S(["vcharts_24057.mp4", "vcharts_17435.mp4", "c6_wall"],
    ["전망은 갈립니다. iM증권은 올해 100엔이 700원대까지 내려갈 수 있다고 봤습니다.",
     "반대로 지난해 9월에는 850원 선이 지켜질 거라는 은행권 전망이 나왔지만, 한 달여 뒤 그 선은 깨졌습니다."],
    [], SRC_KR + " · 토큰포스트 2026-09-03(은행권: 18년간 굳건한 850원 장벽) · 시대 2026-10-13(10월 12일 843.29원)", "[4장] 엇갈리는 전망"))
add(S(["vtrading_45708.mp4", "vcash_23524.mp4", "vmoney_18296.mp4", "broll_L261229y_fed1.mp4", "broll_L261229y_fed2.mp4", "vstorm_44981.mp4", "vfinance_47214.mp4"],
    ["그래서 전망 대신 볼 숫자를 3가지로 정리했습니다. 첫째는 원·달러 환율입니다. 지난해 마지막 날 1,326원이었습니다. 100엔 값을 끌어내린 건 원화였기 때문에, 원화 강세가 멈추는지가 먼저입니다.",
     "둘째는 미국과 일본의 금리 차이입니다. 지금은 2.75%포인트이고, 미국 연준의 다음 회의는 1월 26일과 27일입니다.",
     "셋째는 세계 금융시장의 불안입니다. 과거 3번 모두, 엔화가 오른 건 시장이 크게 흔들릴 때였습니다."],
    [steps("전망 대신 볼 숫자 3가지", [["첫째", "원·달러 환율"], ["둘째", "미국과 일본의 금리 차이"], ["셋째", "세계 금융시장의 불안"]], line=0, at=0.3)],
    "미국 연준 2027년 회의 일정(1월 26~27일) · " + SRC_NOW + " · " + SRC_GAP, "[4장] 볼 숫자 3가지 — 약속 ②"))
add(S(["c6_two_env", "vairplane_27988.mp4", "vairplane_4204.mp4", "tokyo_30137.mp4", "th_yen_stack"],
    ["마지막으로, 쓸 엔화와 기다리는 엔화는 다른 문제입니다. 여행 경비로 쓸 엔화라면, 지금 값이 19년 만에 가장 낮다는 사실만으로 충분합니다. 10만 엔을 바꾸는 데 100엔이 1,000원일 때는 100만원이 들었지만, 지금은 약 82만원이면 됩니다.",
     "하지만 오르기를 기다리는 엔화라면, 방금 본 3가지 숫자가 바뀌는지를 봐야 합니다."],
    [], SRC_NOW + " · 한국경제 2026-12-03(10만 엔 환전: 100엔당 1,000원이면 100만원, 824원이면 82만 4천원 · 816원이면 81만 6천원)", "[4장] 쓸 엔화와 기다리는 엔화"))
add(S(["e_booth_dawn", "vcoins_18263.mp4", "vseoul_20089.mp4", "vsilhouette_4839.mp4", "e_planner"],
    ["처음 숫자로 돌아가겠습니다. 100엔 816원. 19년 전 이 값에서 14개월 뒤 1,600원이 된 건 사실입니다.",
     "하지만 그 14개월은, 코스피가 절반 아래로 내려간 기간이었습니다. 여러분은 올해 말 100엔이 얼마일 것으로 보십니까? 댓글로 남겨 주세요.",
     "밸류노트는 숫자 뒤에 숨은 이야기를 같이 펼쳐 보는 곳입니다. 좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다."],
    [], SRC_NOW + " · " + SRC_08, "[엔딩] [북엔드] 처음 숫자 [콜백] 820원 · 14개월 + 질문"))
add({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
           "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
     "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
     "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

ph = [c["lib"] for x in sc for c in x["v"].get("cuts", [])]
dups = sorted({l for l in ph if ph.count(l) > 1}); assert not dups, dups

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261124-gold-3.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "엔화 전망, 100엔 816원 지금 사도 될까? | 19년 전 이 값에서 14개월 뒤 1,600원, 그때 오른 건 엔화가 아니었다"
spec.update({
 "id": ID, "company": "JPY", "no_data": True, "plan": "P261229-yen",
 "scheduled_at": "2027-01-04T19:30:00+09:00", "manual": True,
 "opening": "100엔 816원(19년 만의 최저) → 그런데 엔화 예금은 11조원으로 늘었다 → 19년 전 같은 값에서 14개월 뒤 1,600원 → 이번에도 그럴까, 그때 무엇이 올랐는지 보여 드리겠다",
 "hook_type": "보유자 숫자 + 과거의 2배 사례 → 그 사례의 진짜 이유를 가리고 질문",
 "endscreen_target": "L261113-gold-2", "endscreen_also": "L261204-rate",
 "title": TITLE,
 "doc_title": "엔화 전망과 100엔 816원",
 "title_en": "Yen outlook: 100 yen at 816 won, a 19-year low. What really rose when it doubled in 14 months",
 "description_head": "100엔이 816원입니다(2026년 12월 31일 마지막 거래일). 12월 14일에는 811원까지 내려와 19년 만에 가장 낮았습니다. 그런데 5대 은행의 엔화 예금은 약 11조원으로 늘었습니다.\n19년 전 같은 값에서 14개월 뒤 1,600원이 됐을 때 실제로 무엇이 올랐는지, 지난 37년 동안 엔화가 크게 오른 3번에 있었던 일, 그리고 지금 봐야 할 숫자 3가지를 정리했습니다.",
 "description_en": "100 yen closed 2026 at 816 won after touching 811 on Dec 14, the lowest in 19 years, while yen deposits at Korea's five big banks rose to about 11 trillion won. We split the won-yen rate into its two legs, look at the three big rebounds since 1990 and list three numbers to watch. Not investment advice.",
 "pinned_comment": "여러분은 올해 말 100엔이 얼마일 것으로 보십니까?\n\n※ 환율 계산은 미국 연준 고시 환율(원·달러 ÷ 엔·달러)로 한 밸류노트 계산이며, 서울 외환시장 재정환율과 몇 원 차이가 납니다. 816원(2026년 12월 31일)·811원(12월 14일)·818원(2007년 12월 17일)은 재정환율입니다.\n※ 과거 사례는 3번뿐이며 같은 일이 반복된다는 보장은 없습니다. 매수·매도 권유가 아닙니다.\n\n환율·금리 지표는 밸류노트에서 매일 확인할 수 있습니다 👉 valuenote.co.kr",
 "hook_promises": ["19년 전 14개월 동안 실제로 무엇이 올랐는지", "지금 봐야 할 숫자 3가지"],
 "hook_hide": ["금융위기", "원화가 강해", "외환위기", "원화 가치"],
 "visual_review": {"photos_viewed": "2026-12-29 01:20~02:00 모음 시트 5장으로 쓰는 사진 전부 확인. 글자가 깨져 나온 사진·얼굴이 보이는 사진 14장은 빼고 11장 다시 만듦", "line_map": "2026-12-29: 모든 장면 화면을 문장별로 직접 지정, 자동 채움 없음. 사진은 한 장 6~10초(빠른 넘김 없음, 대표 12/29 01:10)", "ai_person_ok": []},
 "viewer_question": "엔화가 19년 만에 가장 싼데 지금 사도 되나, 들고 있는 엔화는 언제 오르나",
 "tags": ["엔화전망", "엔화", "엔화환율", "엔화 환율 전망", "엔테크", "엔화예금", "원엔환율", "100엔", "일본은행 금리", "엔저"],
 "search_keywords": ["엔화전망", "엔화 환율 전망", "엔화 지금 사도 될까", "엔테크", "엔화예금"],
 "sources": ["머니투데이방송 2026-12-13", "허핑턴포스트코리아 2026-12-21", "파이낸셜뉴스 2026-12-18 · 2026-12-14", "밸류노트 계산(FRED 고시 환율 1990~2026)"],
 "voice_rebuy_ok": "2027-01-02 대표: 엔화 편 한 번 더 검수한 다음 렌더링 다시(재미·기획·개연성·전개 속도) — 해가 바뀐 표현과 12월 31일 값 반영, 바뀐 문장만 다시 녹음 / 2026-12-31 대표: 엔화 편을 더 디테일하게 개선(순서 재배치·8분대로 줄임·개월 표기) — 대본 대부분 다시 녹음", "format_note": "2026-12-31 개편(11분 → 8분대, 19년 전 사례를 앞으로, 원음 2곳) · 2026-12-29 대표: 전편 분석(strategy-review-2026-12-29) 뒤 '보유자 대응' 틀을 새 자산(엔화)에 적용. 빠른 넘김 편집은 쓰지 않음. 장 끝 문장은 다음 장 질문으로. 실제 영상 3곳(우에다 가즈오 총재 12월 18일 기자회견)",
 "voice_speed": 1.03, "orig_mode": "sot_test",
 "thumb_fixed": "2026-12-31: 금값 전망 2027 최종 틀(핑크 칩 + 작은 윗줄 + 큰 두 줄, 흰색 + 핑크) — drafts/L261229-yen_thumbs.py",
 "thumb": {"photo": P_("th_yen_stack"), "focus_x": 0.6, "l1": "엔화 전망", "l2": "지금 사도 될까?", "pos": "left"},
 "ab_sets": [
  {"key": "a", "default": True, "title": TITLE, "file": "thumb_a.jpg", "type": "A 100엔 816원 / 엔화 전망 / 지금 사도 될까?"},
  {"key": "b", "title": TITLE, "file": "thumb_b.jpg", "type": "B 19년 전 이 값, 14개월 뒤 / 엔화 전망 / 816원 → 1,600원?"},
  {"key": "c", "title": TITLE, "file": "thumb_c.jpg", "type": "C 엔화 예금 11조원 / 엔화 전망 / 왜 안 오를까?"}],
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for _s in spec['scenes']:
    _v = _s.get('v') or {}; _cs = _v.get('cuts') or []
    if len(_cs) < 2 or _v.get('cut_by_line') or any(str(c.get('lib', '')).startswith(('globe_', 'sot_')) for c in _cs): continue
    _sec = sum(lsec(l) for l in _s.get('lines', []))
    _d = round(max(2.5, _sec / len(_cs)), 2)
    for c in _cs[:-1]: c['d'] = _d
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
tot = sum(lsec(l) for s in sc for l in s['lines'])
print('scenes', len(sc), 'est_min', round(tot / 60, 2), 'pending', len(PENDING), sorted(PENDING)[:80])
long_cuts = []
for _s in spec['scenes']:
    _cs = (_s.get('v') or {}).get('cuts') or []
    if not _cs or str(_cs[0].get('lib', '')).endswith('.mp4'): continue
    _sec = sum(lsec(l) for l in _s.get('lines', [])); per = _sec / len(_cs)
    if per > 7.0 or per < 3.5: long_cuts.append((round(per, 1), len(_cs), _s['note'][:30]))
print('사진 한 장 길이 범위 밖:', long_cuts)
