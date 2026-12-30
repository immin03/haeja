import json, os, re
# 금값 전망 2027 — 1년 전 월가 전망은 빗나갔다 → 2027년 은행 숫자 뜯어보기 → 세계금협회 세 갈래 → 금 바닥 계기판(금 레이더)으로 마무리
# 대표 2026-12-27 12:10 "최근 1~3일 소재로 기획" → 12:18 "1·2편 간단 요약, 3·4장은 2027년 전망 디테일, 후킹 좋게" → 16:43 "마지막은 우리 금 레이더로 마무리" → 16:44 "개연성 점검하고 기획·렌더 진행"
# 기획: 프로젝트 문서 claude/youtube/drafts/P261228-gold-worst-year-plan.md · yt_plans P261228-gold-2027
# 원칙: 매수·매도 권유 없음 · 방안 제시 없음(계기판 숫자 확인까지만) · 은행 숫자는 보도 2곳 대조 · 환산은 가정 명시 · 큰따옴표는 실제 발언에만(이 편엔 없음)
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261228-gold-2027'; TAG = 'L261228g'
OUT = HJ + '/scripts/youtube/long/' + os.environ.get('SPEC_DIR', 'staging') + f'/{ID}.json'
GL = HJ + f'/scripts/youtube/long/globe/cfg_{TAG}/'
os.makedirs(GL, exist_ok=True)
PENDING = set()
RATE = 6.1 * 1.03

def P_(stem):
    for ext in ('.jpeg', '.png', '.jpg'):
        if os.path.exists(LIB + stem + ext): return stem + ext
    raise SystemExit('missing photo ' + stem)

def S(cuts, lines, sketch=None, src="", note="", **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": P_(c) if not c.endswith('.mp4') else c} for c in cuts], "wash_amt": 0.85, "cine": True, "doc_cine": True}
    v.update(kw.pop('v', {}))
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw); return d
def CH(scene, chapter): scene["chapter"] = chapter; return scene
def HOLD(scene, sec=1.0):
    scene["pause_after"] = dict(scene.get("pause_after") or {}, **{str(len(scene["lines"]) - 1): sec}); return scene
def P(t, line=0, at=0.4, color="red"): return {"kind": "punch", "text": t, "sub": "", "line": line, "at": at, "color": color, "hold": 2.4}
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

BOX = {"fixed_box": [150, 284, 1770, 864], "ky": 150}
# ───────── 금 바닥 계기판(밸류노트 gold-gauge, 2026-12-24 미국 마감) ─────────
ROWS = [{"name": "① 실질금리", "now": "2.87%", "goal": "2.66% 아래", "state": "off", "p": 0.28},
        {"name": "② 연준", "now": "인상 85%", "goal": "인상 멈춤", "state": "off"},
        {"name": "③ 달러", "now": "106.79", "goal": "최고 -3%", "state": "off"},
        {"name": "④ 금 ETF", "now": "미확인", "goal": "유입 전환", "state": "off"},
        {"name": "⑤ 공포(VIX)", "now": "15.55", "goal": "30 아래", "state": "on"}]
GBASE = dict(kicker="밸류노트 금 바닥 계기판 · 12월 29일 마감", title="금 바닥 신호 5가지", foot="흰 글자는 지금 값 · 분홍 글자는 켜지는 기준", rows=ROWS)
def GAUGE(key, secs, **kw):
    json.dump({"page": "fx_bw.html", "mode": "gauge5", "secs": secs, "cfg": dict(GBASE, **kw)}, open(GL + f'gauge_{key}.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_{TAG}_fx_gauge_{key}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return clip

# ───────── 단위: 전부 금 한 돈(3.75g)·원 (2026-12-27 23:48 대표 "달러 나왔다 원화 나왔다 하지 말고 단위를 다 똑같이") ─────────
# 실제 값 = 한국거래소 금시장 종가 × 3.75g: 2025년 말 206,190원(77만) · 2026-01-29 269,810원(101만) · 2026-12-30 153,790원(58만)
# 전망 값 = 은행이 낸 달러 전망의 상승률을 국내 가격에 그대로 옮긴 값(환율이 그대로라는 가정)
#   1년 전 전망(2025년 말 4,341달러 기준): JP모건 5,055 +16.4% → 90만 · 골드만삭스 4,900 +12.9% → 87만 · UBS 5,400 +24.4% → 96만
#   2027년 말(2026-12-24 3,646.7달러 기준): UBS 5,000 +37.1% → 80만 · 골드만삭스 4,650 +27.5% → 74만 · JP모건 4,500 +23.4% → 72만 · 코메르츠방크 4,100 +12.4% → 66만
#   연평균 4,100~4,600 → 66만~74만 · UBS 장기 4,000 +9.7% → 64만 · 세계금협회 ±5% 55만~61만 / +10~20% 64만~70만 / -10~15% 50만~53만 · 금 ETF 400억 달러 × 1,340원 ≈ 54조원
CONV = "한 돈 환산은 밸류노트 계산: 은행의 달러 전망 상승률을 한국거래소 금시장 가격(12월 30일 1g 153,790원, 한 돈 약 58만원)에 그대로 옮긴 값, 환율이 그대로라는 가정"
SRC_KRX = "경북매일 2026-12-13(한국거래소 금시장 1g: 2025년 말 206,190원 · 1월 29일 269,810원 · 올해 -24%, 개장 이후 최대 낙폭) · 톱스타뉴스 2026-12-30(12월 30일 1g 153,790원, 한 돈 약 57만 7천 원 · 1월 29일 대비 -43.0% · 작년 말 대비 -25.4%)"
SRC_1Y = "한국경제 2026-01-01(JP모건 4분기 5,055달러 · 골드만삭스 4,900달러 · 미국 대형 은행 5곳 전부 상승 전망) · TheStreet 2026-01-20(UBS 5,400달러 · 2025년 종가 4,341달러) · " + CONV
SRC_27 = "인베스팅라이브 2026-12(UBS 5,000 · 골드만삭스 4,650 · JP모건 4,500달러, 연평균 4,100~4,600달러, 은행 7곳 하향) · SMM 2026-12-23(코메르츠방크 4,100달러 · 연준 1월 26~27일 회의) · " + CONV
SRC_WGC = "세계금협회 「2027년 금 전망」 2026-12-10(횡보 ±5% · 반등 10~20% · 하락 10~15%, 예측이 아닌 시나리오 · 1~3분기 중앙은행 675톤 · 금 ETF 유입 약 400억 달러 = 환율 1,340원 기준 약 54조원)"
SRC_G = "밸류노트 금 바닥 계기판 2026-12-29 미국 마감(FRED DFII10 2.87% · 달러지수 106.79 · VIX 3일 평균 15.27) · 블록미디어 2026-12-30(CME 페드워치 1월 인상 확률 85%, 3월 추가 인상 약 64%)"
SRC_BT = "밸류노트 백테스트(gold-backtest 2026-11-24, 금 선물 종가·FRED·달러지수·VIX, 금 ETF 신호는 과거 일별 자료가 없어 제외): 바닥일 2008-11-13 · 2015-12-17 · 2020-03-19 · 2022-11-03, 신호 2개가 된 날 2008-11-25(+16.1%) · 2016-02-05(+10.2%) · 2020-03-26(+11.6%) · 2022-11-09(+5.1%)"
SRC_FED = "미국 연준 2026-12-09 경제전망(위원 18명: 2027년 2번 인상 9명 · 3번 8명 · 인하 1명, 뉴스쿽·찰스슈왑) · 연준 2026-11-12 발표 2027년 회의 일정(1월 26~27일 · 3월 16~17일 · 4월 27~28일 · 6월 8~9일) · 블록미디어 2026-12-30 · 뉴스1 2026-12-30(CME 페드워치 1월 85% · 3월 약 64%)"

import subprocess
SOTS = {"hike": {"clip": "ad_fomc1209_hike.mp4", "start": 9.9, "dur": 14.2, "at": [[0.1, 3.2], [3.5, 10.5]],
                 "lines": ["“오늘 오전, 연방공개시장위원회는 만장일치로”", "“기준금리를 0.25%포인트 올려 4%에서 4.25%로 정했습니다.”"]}}
def SOT(key, name, sub, src, note):
    c = SOTS[key]; clip = c['clip'].rsplit('.', 1)[0] + f"_{key}.mp4"
    assert os.path.exists(LIB + clip), clip
    s = {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip, "start": 0}], "wash_amt": 0.85, "cine": True, "doc_cine": True, "news_scale": 0.66},
         "sketch_add": [], "asof": False, "src": src, "sketch": [{"kind": "lower", "text": name, "sub": sub, "line": 0, "at": 0.3}],
         "lines": c['lines'], "note": note, "news": True, "sot": {"clip": clip, "start": 0, "dur": c['dur'], "rms": 0.085, "at": c['at']}}
    return s
def V4(kicker, title, items, foot): return dict(kicker=kicker, title=title, y0=340, hl_style="pop", items=items, foot=foot)
def I_(k, big, unit="원", color=None, bs=96):
    if unit.startswith("원"):   # 2026-12-28 18:25 대표 "단위 끊어 쓰지 말고 90만원 이렇게 이어서" → 큰 숫자에 '원'을 붙인다
        big, unit = big + "원", unit[1:].lstrip(" ·")
    d = {"k": k, "big": big, "unit": unit, "bs": bs}
    if color: d["color"] = color
    return d

sc = []
# ───────── 훅 ─────────
# 2026-12-30 15:49 대표: 시작하자마자 숫자가 바뀌는 화면은 정신없다 — 도입은 기존 방식(사진 + 숫자 한 줄)으로 되돌림
sc.append(S(["il_L261124g_ring_box_macro", "il_L261113g2_ring_hand"],
    ["올해 1월, 금 한 돈은 101만원이었습니다. 지금은 58만원입니다.",
     "그런데 1년 전 월가는 올해 금값을 얼마로 봤을까요?"],
    [P("한 돈 101만 → 58만원", line=0, at=0.5)],
    SRC_KRX, "[훅0] 돌반지 숫자 → 질문"))
_l = ["한 돈 값으로 바꾸면 JP모건은 90만원, 골드만삭스는 87만원, UBS는 96만원을 봤습니다.",
      "실제는 58만원입니다. 미국 대형 은행 5곳의 연말 전망은 한 곳도 맞지 않았습니다."]
sc.append(FX("miss", "vs2", V4("1년 전 월가가 본 2026년 말 금값 · 금 한 돈", "실제는 58만원",
    [I_("JP모건", "90만"), I_("골드만삭스", "87만"), I_("UBS", "96만"), I_("12월 실제", "58만", color="red")],
    "한국경제 2026.1.1 · TheStreet 2026.1.20 · 달러 전망의 상승률을 국내 금값(작년 말 한 돈 77만원)에 옮긴 값"), _l, SRC_1Y, "[훅] 1년 전 전망 3개 → 실제",
    hl=[("JP모건은", 0), ("골드만삭스는", 1), ("UBS는", 2), ("실제는", 3)]))
sc.append(S(["il_base_wallstreet_bull", "il_base_analyst_report", "il_base_trader_green"],
    ["그 은행들이 지금 내년 전망을 내놓고 있습니다. 이번에는 한 돈 72만원에서 80만원입니다.",
     "이 영상에서는 이 숫자를 믿어도 되는지 확인하고, 전망 대신 볼 수 있는 지표를 보여 드리겠습니다."],
    [P("내년 말 한 돈 72만~80만원", line=0, at=0.55, color="gold")],
    SRC_27, "[훅] 같은 은행의 2027 전망 + [약속]"))
_g = ["밸류노트는 금값이 바닥을 지날 때마다 바뀐 지표 5개를 금 바닥 신호라고 부릅니다.",
      "지금 몇 개가 켜져 있는지, 과거에 켜졌을 때 금값이 어떻게 움직였는지 끝에서 보여 드리겠습니다."]
sc.append(HOLD(S([GAUGE("all", round(sum(lsec(x) for x in _g) + 5), focus=-1, badge="켜진 신호 ?/5", cont=True, badge_at=0.3)],
    _g, [], "밸류노트 금 바닥 계기판 2026-12-29", "[훅] 금 바닥 신호가 무엇인지 설명 + 맛보기(개수는 가림)")))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ═════════ 2026-12-30 17:44 대표: 지루하다 — 서론과 계기판 설명을 줄이고, "신호가 무엇인지 + 지금 켜졌는지"를 한 번에 → "과거 이 신호가 켜졌을 때 그래프는?" → 마무리 ═════════
# ───────── 1장 지금까지 ─────────
_l = ["작년 말 한 돈 77만원이던 금은 올해 1월 29일 101만원까지 올랐습니다.",
      "그리고 11개월 동안 58만원까지 내려왔습니다. 1월 최고가에서 43% 빠졌습니다."]
sc.append(CH(FX("year", "vs2", V4("금 한 돈 값 · 한국거래소 금시장", "1월 최고가에서 43% 아래",
    [I_("작년 말", "77만"), I_("1월 29일", "101만", color="pink"), I_("12월 30일", "58만", color="red")],
    "한국거래소 금시장 종가 × 3.75g · 2025년 말 206,190원 · 2026.1.29 269,810원 · 2026.12.30 153,790원"), _l, SRC_KRX, "[1장] 1년의 값 3개(코드 그래픽)",
    hl=[("작년 말", 0), ("올해 1월 29일", 1), ("그리고 11개월", 2)]), "지금까지"))
sc.append(S(["il_L261113g3_jongno_street", "il_base_yield_monitor", "il_L261113g2_rain_goldshop", "il_L261105g_cin_storm"],
    ["한국거래소 금시장이 2014년에 개장한 뒤 가장 큰 연간 하락입니다.",
     "미국 10년 만기 국채 금리가 5% 근처까지 오르면서, 이자가 없는 금을 보유하는 부담이 커졌기 때문입니다. 그럼 은행들은 내년을 어떻게 보고 있을까요?"],
    [], SRC_KRX + " · 비인크립토 2026-12(미국 10년물 5%)", "[1장] 올해 성적 + 리후킹 [R1]"))

# ───────── 2장 내년, 월가의 숫자 ─────────
_l = ["내년 말 금값 목표를 한 돈 값으로 바꾸면 이렇습니다. UBS 80만원, 골드만삭스 74만원, JP모건 72만원, 코메르츠방크 66만원.",
      "전부 지금 58만원보다 높습니다."]
sc.append(CH(FX("t27", "vs2", V4("주요 은행의 2027년 말 금값 목표 · 금 한 돈", "전부 지금 58만원보다 높다",
    [I_("UBS", "80만", color="pink"), I_("골드만삭스", "74만"), I_("JP모건", "72만"), I_("코메르츠방크", "66만")],
    "인베스팅라이브 · SMM 2026.12 · 달러 목표의 상승률을 12월 23일 한 돈 값에 옮긴 값, 환율이 그대로라는 가정"), _l, SRC_27, "[2장] 은행별 연말 목표",
    hl=[("UBS 80만", 0), ("골드만삭스 74만", 1), ("JP모건 72만", 2), ("코메르츠방크 66만", 3)]), "내년, 월가의 숫자"))
sc.append(S(["il_L261113g3_meeting_room", "il_base_earnings_call", "il_L261113g3_report_desk"],
    ["그런데 이 숫자에는 조건이 3개 붙어 있습니다.",
     "첫째, 은행 7곳이 최근에 전망을 낮췄습니다. 지금 숫자는 낮춘 뒤의 숫자입니다.",
     "둘째, 연말 목표와 연평균 전망이 다릅니다."],
    [P("은행 7곳이 전망을 내렸다", line=1, at=0.3)], SRC_27, "[2장] 조건 ① 하향"))
_l = ["은행들의 내년 연평균 전망은 한 돈 66만원에서 74만원입니다. 연말 목표보다 낮습니다.",
      "은행들도 상반기는 약하고, 오름폭은 연말에 몰린다고 본다는 뜻입니다."]
sc.append(FX("avg27", "vs2", V4("같은 은행, 두 가지 숫자 · 2027년 · 금 한 돈", "연평균은 더 낮다",
    [I_("연말 목표", "66만~80만", bs=84), I_("연평균 전망", "66만~74만", color="red", bs=84)],
    "인베스팅라이브 2026.12 · 달러 전망의 상승률을 한 돈 값에 옮긴 값"), _l, SRC_27, "[2장] 조건 ② 연말 vs 연평균",
    hl=[("연말 목표보다", 0), ("은행들의 내년", 1)]))
_l = ["셋째는 1월에 금을 산 분들의 본전입니다. 지금 한 돈은 58만원입니다. 가장 낮은 전망이 맞으면 66만원, 가장 높은 전망이 맞으면 80만원입니다.",
      "가장 높은 전망이 맞아도, 1월의 101만원에는 못 미칩니다."]
sc.append(FX("don", "vs2", V4("내년 말 전망이 맞는다면 · 금 한 돈", "80만원이어도 1월 값은 아니다",
    [I_("지금", "58만"), I_("가장 낮은 전망", "66만"), I_("가장 높은 전망", "80만", color="pink"), I_("올해 1월", "101만", color="red")],
    "밸류노트 계산 · 달러 목표의 상승률을 한 돈 값에 옮긴 값 · 환율이 바뀌면 달라집니다"), _l, SRC_27 + " · " + SRC_KRX, "[2장] 조건 ③ 1월 매수자의 본전",
    hl=[("지금 한 돈은", 0), ("가장 낮은 전망이", 1), ("가장 높은 전망이 맞으면", 2), ("1월의 101만", 3)]))
sc.append(S(["il_L261113g3_won_desk", "il_L261113g3_price_glow", "il_base_seoul_finance_night"],
    ["가장 높은 숫자를 낸 UBS도, 한 돈 80만원까지 오른 뒤에는 장기적으로 64만원 안팎에 머물 것으로 봤습니다.",
     "그럼 은행이 아닌 금 업계는 내년을 얼마로 볼까요?"],
    [], "인베스팅라이브 2026-12(UBS 조니 테베스, 장기 약 4,000달러 = 한 돈 약 64만원 환산) · " + CONV, "[2장] UBS 장기 + 리후킹 [R2]"))

# ───────── 3장 세계금협회의 시나리오 3가지 ─────────
_l = ["세계금협회는 12월 10일에 낸 2027년 전망 보고서에서 시나리오를 3가지로 나눴습니다.",
      "지금 조건이 그대로 이어지면 위아래 5%, 한 돈 55만원에서 61만원입니다. 경기가 나빠지고 금리가 내려가면 10%에서 20% 반등해 64만원에서 70만원. 반대로 높은 금리와 강한 달러가 이어지면 10%에서 15% 더 내려 50만원에서 53만원입니다."]
sc.append(CH(FX("wgc", "vs2", V4("세계금협회 2027년 전망 · 12월 10일 · 금 한 돈", "2027년 시나리오 3가지",
    [I_("지금 그대로", "55만~61만", "원 · ±5%", bs=72), I_("금리 하락 때", "64만~70만", "원 · +10~20%", "pink", 72), I_("고금리 지속 때", "50만~53만", "원 · -10~15%", "red", 72)],
    "세계금협회 「2027년 금 전망」 2026.12.10 · 변동률을 한 돈 58만원에 옮긴 값 · 가격 예측 아님"), _l, SRC_WGC + " · " + CONV, "[3장] 시나리오 3가지",
    hl=[("지금 조건이", 0), ("경기가 나빠지고", 1), ("반대로 높은", 2)]), "세계금협회의 시나리오 3가지"))
sc.append(S(["il_L261113g_bars_stack", "il_L261124g_goldbars_desk", "il_L261113g3_vault_winter", "il_L261113g3_insurance_bar"],
    ["세계금협회의 가장 좋은 시나리오가 한 돈 70만원입니다. UBS와 골드만삭스, JP모건의 목표인 72만원에서 80만원은 그보다도 높습니다.",
     "그럼 은행 말대로 오르는 걸까요? 아직은 알 수 없습니다."],
    [P("가장 좋은 시나리오 70만원", line=0, at=0.3, color="gold")],
    SRC_WGC + " · " + SRC_27, "[3장] 은행 목표 vs 가장 좋은 시나리오 + [가짜 결말]"))
_l = ["은행들이 믿는 건 사는 쪽입니다. 세계 중앙은행들은 올해 3분기까지 금을 675톤 샀습니다.",
      "금값이 빠지는 동안에도 전 세계 금 ETF에는 올해 약 54조원이 들어왔습니다.",
      "한국에서도 금통장 잔액은 1조원 줄었지만, 계좌 수는 7.6% 늘었습니다."]
sc.append(FX("buyers", "vs2", V4("값이 빠지는 동안 사들인 쪽 · 2026년", "값이 빠져도 계속 샀다",
    [I_("중앙은행 매입", "675톤", "1~3분기", "pink"), I_("금 ETF 유입", "54조", "원 · 전 세계"), I_("금통장 계좌", "+7.6%", "국내 · 잔액은 감소")],
    "세계금협회 2026.12.10(약 400억 달러, 환율 1,340원 환산) · 헤럴드경제 2026.12.12"), _l,
    SRC_WGC + " · 헤럴드경제 2026-12-12(금통장 잔액 1조원 감소, 계좌 수 7.6% 증가)", "[3장] 사는 쪽",
    hl=[("세계 중앙은행들은", 0), ("금값이 빠지는", 1), ("한국에서도", 2)]))
sc.append(S(["il_L261105g_cin_cbvault_bright", "il_base_dollar_stack", "il_L261113g3_bond_vs_bar", "il_base_trader_red", "il_L261113g_scale_ring"],
    ["그런데 중앙은행이 계속 사는데도 값은 내려갔습니다. 세계금협회는 강한 달러와 높은 국채 금리가 금값을 끌어내렸다고 분석했습니다.",
     "맨 처음에 본 1년 전 전망도 여기서 빗나갔습니다. 1년 전 시장은 금리 인하를 기대했지만, 올해 연준은 금리를 올렸습니다.",
     "그래서 밸류노트는 연말 숫자를 맞히려 하지 않고, 금리와 달러가 실제로 바뀌는지를 매일 확인합니다. 그게 처음에 말씀드린 금 바닥 신호 5개입니다."],
    [], "한국경제 2025-11-27(CME 페드워치 2025년 12월 인하 확률 84.9%) · MTN 2026-12-10(2026년 9월·12월 인상) · " + SRC_WGC, "[3장] 정리 → 금 바닥 신호 [콜백] 훅의 1년 전 전망 + 리후킹 [R3]"))

# ───────── 4장 금 바닥 신호: 무엇인지 + 지금 켜졌는지(한 번에) → 과거 4번 그래프 → 마무리 ─────────
def G1(key, focus, lines, src, note, badge="켜진 신호 0/5", **kw):
    return HOLD(S([GAUGE(key, round(sum(lsec(x) for x in lines) + 5), focus=focus, step=0.18, cont=True, badge=badge, badge_at=-1)], lines, [], src, note, **kw))
sc.append(CH(G1("1", 0, ["신호 5개가 각각 무엇이고, 지금 켜져 있는지 하나씩 보겠습니다.",
    "첫째는 실질금리입니다. 금리에서 물가 상승률을 뺀 값입니다. 금에는 이자가 없어서, 실질금리가 오르면 사람들은 금 대신 채권을 삽니다.",
    "실질금리가 정점에서 충분히 내려오면 켜집니다. 지금은 2.87%로 꺼져 있습니다. 2.66% 아래로 내려와야 합니다."],
    SRC_G, "[4장] ① 실질금리: 뜻 + 지금"), "금 바닥 신호 5개, 지금과 과거"))
sc.append(G1("2", 1, ["둘째는 미국 중앙은행인 연준입니다. 연준이 금리 인상을 멈추겠다고 밝히면 켜집니다. 지금은 꺼져 있습니다. 12월 9일에도 금리를 올렸기 때문입니다."],
    SRC_G, "[4장] ② 연준: 뜻 + 지금"))
sc.append(SOT("hike", "케빈 워시", "미국 연준 의장 · 12월 9일 기자회견", "미국 연방준비제도 2026-12-09 기자회견(공식 영상)", "[4장] 원음: 12월 9일 만장일치 인상"))
sc.append(S(["ad_fomc1209_dots__28_6.mp4", "il_L261105g_cin_fedbuilding", "il_L261113g3_dc_dusk", "ad_fomc1209_dots__2_6.mp4", "il_L261124g_fed_stone_dawn"],
    ["이날 연준 위원 18명 중 17명이 내년에도 금리를 2번 이상 더 올려야 한다고 봤습니다. 시장은 1월 27일 회의에서 금리를 올릴 확률을 85%로 봅니다.",
     "이 경로라면 연준 신호는 빨라야 내년 4월에서 6월 사이 회의에서 켜질 수 있습니다. 이 부분은 밸류노트의 추정입니다."],
    [P("1월 인상 확률 85%", line=0, at=0.6)],
    SRC_FED, "[4장] 연준 신호는 언제 켜질 수 있나", v={"cut_by_line": False}))
sc.append(G1("3", 2, ["셋째는 달러입니다. 금은 달러로 거래되기 때문에, 달러 가치가 오르면 금값은 내려갑니다. 달러가 최고점에서 3% 내려오면 켜집니다. 지금 달러지수는 106.8로 6개월 사이 가장 높습니다. 꺼져 있습니다."],
    SRC_G, "[4장] ③ 달러: 뜻 + 지금"))
sc.append(G1("4", 3, ["넷째는 금 ETF입니다. 주식처럼 사고파는 금 펀드입니다. 빠져나가던 돈이 다시 들어오면 켜집니다. 아직 확인되지 않았습니다."],
    SRC_G + " · 벤징가 2026-11-21(GLD 30일 순유출)", "[4장] ④ 금 ETF: 뜻 + 지금"))
_c = ["다섯째는 공포 지수입니다. 주식 시장이 급락하면 현금을 마련하려고 금도 같이 팔립니다. 30을 넘었던 공포 지수가 30 아래로 내려오면 켜집니다. 지금은 15입니다. 5개 중 이 신호만 켜져 있습니다.",
      "지금 켜진 금 바닥 신호는 5개 중 1개입니다. 그럼 과거에 이 신호가 켜졌을 때, 금값은 실제로 어떻게 움직였을까요? 금값이 바닥이던 4번을 그래프로 보겠습니다."]
sc.append(HOLD(S([GAUGE("5", round(lsec(_c[0]) + 5), focus=4, step=0.18, cont=True, badge="켜진 신호 1/5", badge_at=-1), GAUGE("final", round(lsec(_c[1]) + 5), focus=None, cont=True, badge="켜진 신호 1/5")],
    _c, [], SRC_G, "[4장] ⑤ 공포 지수 + 1/5 + 다리 문장 [R4]", v={"cut_by_line": True})))
BT = {o["nm"]: o for o in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{ID}_bt.json')))["out"]}
def CASE(nm, kick, title, lines, f_low, f_two, low_label, two_label, two_sub, xl, note):
    o = BT[nm]
    return FX("c" + nm, "lchart", dict(kicker=kick, title=title, ser=o["ser"], xl=xl, t0=0.8, dur=2.2, y0=250, ch=640,
        marks=[{"d": o["low"][0], "label": low_label, "color": "ivory", "up": False, "at": _t(lines, f_low)},
               {"d": o["first2"]["d"], "label": two_label + " · " + two_sub, "color": "pink", "at": _t(lines, f_two)}],
        foot="금 선물 종가 · 밸류노트 계산 · 금 ETF 신호는 과거 일별 자료가 없어 제외"), lines, SRC_BT, note)
_l = ["2008년 금융위기입니다. 금값은 11월 13일이 바닥이었습니다. 그날 켜진 신호는 1개였습니다.",
      "신호가 2개가 된 건 12일 뒤였고, 그때 금값은 이미 바닥에서 16% 올라 있었습니다. 그 뒤로도 이듬해 5월까지 13% 더 올랐습니다."]
sc.append(CASE("2008", "2008년 금융위기 · 금값 1년", "바닥 날 1개 · 12일 뒤 2개", _l, "11월 13일이", "신호가 2개가", "바닥 · 신호 1개", "신호 2개", "12일 뒤 · 이미 +16%",
    [["2008-06-02", "2008년 6월"], ["2009-04-01", "2009년 4월"]], "[4장] 과거 ① 2008 (그래프)"))
_l = ["2015년입니다. 12월 17일 바닥 날에는 켜진 신호가 하나도 없었습니다.",
      "신호 2개가 켜진 건 50일 뒤였고, 금값은 바닥에서 10% 오른 뒤였습니다. 그 뒤로도 이듬해 6월까지 7% 더 올랐습니다."]
sc.append(CASE("2015", "2015년 금리 인상기 · 금값 1년", "바닥 날 0개 · 50일 뒤 2개", _l, "12월 17일", "신호 2개가", "바닥 · 신호 0개", "신호 2개", "50일 뒤 · 이미 +10%",
    [["2015-07-01", "2015년 7월"], ["2016-05-02", "2016년 5월"]], "[4장] 과거 ② 2015 (그래프)"))
_l = ["2020년 코로나 때입니다. 3월 19일 바닥 날 켜진 신호는 1개였습니다.",
      "7일 뒤 2개가 됐을 때, 금값은 이미 12% 올라 있었습니다. 그 뒤로도 9월까지 21% 더 올랐습니다."]
sc.append(CASE("2020", "2020년 코로나 · 금값 1년", "바닥 날 1개 · 7일 뒤 2개", _l, "3월 19일", "7일 뒤", "바닥 · 신호 1개", "신호 2개", "7일 뒤 · 이미 +12%",
    [["2019-10-01", "2019년 10월"], ["2020-08-03", "2020년 8월"]], "[4장] 과거 ③ 2020 (그래프)"))
_l = ["가장 최근인 2022년입니다. 11월 3일 바닥 날 켜진 신호는 1개였습니다.",
      "6일 뒤 2개가 됐고, 금값은 5% 오른 뒤였습니다. 그 뒤로도 이듬해 5월까지 15% 더 올랐습니다."]
sc.append(CASE("2022", "2022년 금리 인상기 · 금값 1년", "바닥 날 1개 · 6일 뒤 2개", _l, "11월 3일", "6일 뒤", "바닥 · 신호 1개", "신호 2개", "6일 뒤 · 이미 +5%",
    [["2022-06-01", "2022년 6월"], ["2023-04-03", "2023년 4월"]], "[4장] 과거 ④ 2022 (그래프) + 리후킹 [R5]"))
_l = ["4번 모두 같았습니다. 바닥이던 날 켜진 신호는 0개 아니면 1개였고, 2개가 된 건 금값이 5%에서 16% 오른 뒤였습니다. 그리고 4번 모두, 그 뒤에도 금값은 7%에서 21% 더 올랐습니다."]
sc.append(FX("bt", "vs2", V4("과거 4번의 금 바닥 · 바닥이던 날 켜진 신호", "바닥 날엔 0~1개 · 2개 땐 이미 +5~16%",
    [I_("2008년 11월", "1개", "12일 뒤 2개", bs=84), I_("2015년 12월", "0개", "50일 뒤 2개", bs=84),
     I_("2020년 3월", "1개", "7일 뒤 2개", bs=84), I_("2022년 11월", "1개", "6일 뒤 2개", bs=84)],
    "밸류노트 계산 · 금 선물 종가 · FRED · 달러지수 · VIX · 금 ETF 신호는 과거 일별 자료가 없어 제외"), _l, SRC_BT, "[4장] 과거 4번 정리",
    hl=[("4번 모두", 0), ("바닥이던 날", 1), ("2개가 된 건", 2), ("그리고 4번", 3)]))
sc.append(S(["il_L261113g3_three_marks", "il_L261113g3_one_gram", "il_L261105g_cin_vaultclose", "il_L261113g2_gold_2015", "il_L261124g_gold_certificate", "il_L261105g_cin_tradingfloor", "il_L261124g_thumb_goldbars"],
    ["그래서 이 신호는 바닥을 미리 알려 주지 않습니다. 바닥을 지난 뒤에 확인해 주는 지표입니다.",
     "신호만 기다리면 바닥에서 5%에서 16%는 놓칩니다. 반대로 신호 없이 미리 사면 더 내려갈 수 있습니다. 2015년 7월에도 신호는 1개였는데, 금값은 그 뒤 5개월 동안 10% 더 내려갔습니다.",
     "그래서 밸류노트 계기판 페이지에는 돈을 3번에 나눠 사는 예시를 올려 두었습니다.",
     "신호가 1개 이하일 때 3분의 1을 사고, 신호가 2개나 3개로 늘면 다시 3분의 1을 사고, 4개 이상이 되면 나머지를 사는 방식입니다.",
     "과거 사례를 정리한 예시일 뿐, 권유는 아닙니다."],
    [P("신호 2개 때는 이미 +5~16%", line=1, at=0.15, color="gold")],
    SRC_BT + " · 2015-07-01 1,169달러 → 2015-12-17 1,050.8달러(-10.1%) · 밸류노트 금 바닥 계기판 '판단 틀 예시'(valuenote.co.kr/gold)", "[4장] 신호의 뜻 + 3번 나눠 사기 예시"))
sc.append(S(["il_L261105g_cin_guards", "il_L261105g_cin_deposit", "il_L261124g_goldvault_wide", "il_L261124g_vault_door_open"],
    ["지금은 신호가 1개입니다. 과거 바닥이던 날과 같은 개수이지만, 2015년처럼 1개인 채로 더 내려간 적도 있어서 지금이 바닥이라고 말할 수는 없습니다.",
     "이 신호 5개는 밸류노트 금 바닥 계기판에서 매일 확인하실 수 있습니다. 링크는 고정 댓글에 있습니다."],
    [], SRC_BT, "[4장] 지금 1개의 뜻 + 계기판 안내"))
sc.append(S(["il_L261113g2_rings_velvet", "il_L261113g_coin_hand", "il_L261124g_ring_palm", "il_L261124g_jewelry_window"],
    ["처음 숫자로 돌아가겠습니다. 한 돈 101만원이 58만원이 된 1년 동안, 월가의 연말 전망은 빗나갔습니다. 내년 숫자가 맞을지는 1년 뒤에야 알 수 있습니다.",
     "하지만 신호가 켜지는지는 매일 확인할 수 있습니다. 여러분은 2027년 말 금값을 얼마로 보십니까? 댓글로 남겨 주세요.",
     "좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다."],
    [], SRC_KRX, "[엔딩] [북엔드] 처음 숫자 [콜백] 101만 → 58만 + 질문"))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

ph = [c["lib"] for x in sc for c in x["v"].get("cuts", [])]
dups = sorted({l for l in ph if ph.count(l) > 1}); assert not dups, dups

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261124-gold-3.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "2027년 금값 전망, 지금 사도 될까? | 한 돈 96만원 본 월가, 실제는 58만원"
spec.update({
 "id": ID, "company": "GOLD", "no_data": True, "series": "금값 전망 시리즈", "plan": "P261228-gold-2027",
 "scheduled_at": "2026-12-30T20:00:00+09:00", "manual": True,
 "opening": "한 돈 101만 → 58만 → 1년 전 월가 전망(한 돈 90만·87만·96만원) vs 실제 58만원 → 같은 은행의 내년 전망 72만~80만원 → 금 바닥 신호 5개가 무엇인지 설명하고 끝에서 확인 약속",
 "hook_type": "보유자 숫자 + 권위의 빗나간 전망 → 같은 권위의 새 전망을 믿어도 되나",
 "endscreen_target": "L261113-gold-2", "endscreen_also": "L261124-gold-3",
 "title": TITLE,
 "doc_title": "2027년 금값 전망과 금 바닥 계기판",
 "title_en": "Gold outlook 2027: Wall Street says $5,000 again after every year-end call for 2026 missed",
 "description_head": "1년 전 월가는 올해 말 금값을 한 돈 87만~96만원(달러 전망을 국내 가격으로 옮긴 값)으로 봤습니다. 실제는 58만원입니다. 그 은행들이 지금 내년 말 66만~80만원을 말합니다.\n은행 숫자에 붙은 조건 3가지, 세계금협회의 시나리오 3가지, 그리고 금 바닥 신호 5개가 과거 4번의 바닥에서 언제 켜졌는지, 지금은 몇 개인지, 연준 신호는 언제쯤 켜질 수 있는지 정리합니다.\n\n📟 금 바닥 계기판(신호 5개, 매일 자동 갱신) 👉 valuenote.co.kr/gold",
 "description_en": "A year ago big banks saw gold at $4,700-5,400 by end-2026; it is $3,647. The same banks now target $4,100-5,000 for end-2027. We look at the conditions attached to those numbers, the World Gold Council's three scenarios, and the five bottom signals we track daily (one of five is on). Not investment advice.",
 "pinned_comment": "📟 금 바닥 계기판(신호 5개, 매일 자동 갱신) 👉 valuenote.co.kr/gold\n신호가 켜지거나 꺼지는 날 알림으로 알려 드립니다.\n※ 신호는 늦게 켜집니다. 가격은 신호보다 먼저 움직일 수 있습니다.\n\n여러분은 2027년 말 금값을 얼마로 보십니까?\n\n※ 단위는 전부 금 한 돈(3.75g)·원입니다. 실제 값은 한국거래소 금시장 종가(12월 30일 기준 약 58만원), 전망 값은 은행의 달러 전망 상승률을 국내 가격에 그대로 옮긴 계산으로 환율이 바뀌면 달라집니다. 연준 신호 시점은 밸류노트의 추정이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["은행 숫자를 믿어도 되는지", "지금 켜진 신호 개수", "과거에 신호가 켜졌을 때 금값이 어떻게 움직였는지"],
 "hook_hide": ["1/5", "5개 중 1개"],
 "visual_review": {"photos_viewed": "2026-12-27 16:50~17:15 KST — 후보 사진 105장을 모음 시트 5장으로 직접 확인. 수채화풍 18장(drawer_ring·fed_winter 등)은 실사 톤과 섞이지 않게 제외, 실사 톤 60여 장만 사용. 글자·얼굴 정면 사진 없음", "line_map": "2026-12-27: 모든 장면 화면을 문장별로 직접 지정, 자동 채움 없음", "ai_person_ok": []},
 "viewer_question": "금값이 1년 내내 빠졌는데 내년 전망을 믿어도 되나, 지금 바닥 신호는 몇 개인가",
 "tags": ["금값전망", "금값", "금시세", "금시세전망", "2027년 금값", "금값 전망 2027", "금 ETF", "KRX 금현물", "금 투자", "돌반지"],
 "search_keywords": ["금값전망", "2027년 금값 전망", "금시세전망", "금 지금 사도 될까", "금값 바닥"],
 "sources": ["한국경제 2026-01-01", "TheStreet 2026-01-20", "인베스팅라이브 2026-12", "SMM 2026-12-23", "세계금협회 2027년 금 전망 2026-12-10", "SBS Biz 2026-12-13 · 2026-11-04", "이투데이 2026-12-23", "헤럴드경제 2026-12-12", "블록미디어 2026-11-08", "밸류노트 금 바닥 계기판 2026-12-29", "블록미디어 2026-12-30"],
 "format_note": "2026-12-27 대표: 1·2편 간단 요약 → 2027년 전망 디테일 → 금 레이더(금 바닥 계기판)로 마무리. 23:48 검수: 단위 통일(한 돈·원), 훅에서 신호 설명, 과거 4번 바닥 사례와 3번 나누기 논리, 신호별 시점 추정, 원음 1곳(케빈 워시 12월 9일)",
 "voice_speed": 1.03, "orig_mode": "sot_test", "voice_rebuy_ok": "2026-12-30 17:44 대표 검수: 지루하다 — 서론·계기판 설명 줄이고 신호의 뜻과 지금 상태를 한 번에, 3분의 1 문장 다시 — 원고 수정 지시 / 2026-12-30 15:49 대표 검수: 도입 원복, 개월 표기 등 표현 교정, 4장 순서(신호 5개의 뜻 → 과거 4번), 오늘 기준 숫자 반영 — 원고 수정 지시 / 2026-12-28 18:25 대표 검수: 훅 신호 설명 줄이기, 4장 순서 변경(원리 → 과거 4번 그래프 → 지금) — 원고 수정 지시",
 "thumb_fixed": "2026-12-27 16:59 대표: 기존 금 편(금값 + 숫자 + 질문) 참고, 모호한 말 금지 — drafts/L261228-gold-2027_thumbs.py",
 "thumb": {"photo": "gold_2862_a.jpg", "focus_x": 0.6, "l1": "금값 1월보다 -43%", "l2": "지금 사야 할까?", "pos": "left"},
 "ab_sets": [
  {"key": "a", "default": True, "title": TITLE, "file": "thumb_a.jpg", "type": "A 금 1·2편 틀: 금값 1월보다 -43% / 지금 사야 할까? (대표 12/30 17:44)"},
  {"key": "b", "title": TITLE, "file": "thumb_b.jpg", "type": "B 바닥 신호 틀: 금값 바닥 신호 5개 / 지금 몇 개 켜졌나?"},
  {"key": "c", "title": TITLE, "file": "thumb_c.jpg", "type": "C 2027년 금값 전망 / 101만 → 58만원 (내려가는 화살표)"}],
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for _s in spec['scenes']:
    _v = _s.get('v') or {}; _cs = _v.get('cuts') or []
    if len(_cs) < 2 or _v.get('cut_by_line') or any(str(c.get('lib', '')).endswith('.mp4') for c in _cs): continue
    _sec = sum(lsec(l) for l in _s.get('lines', []))
    _d = round(max(2.5, _sec / len(_cs)), 2)
    for c in _cs[:-1]: c['d'] = _d
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
tot = sum(lsec(l) for s in sc for l in s['lines'])
print('scenes', len(sc), 'est_min', round(tot / 60, 2), 'pending', sorted(PENDING))
