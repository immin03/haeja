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
ROWS = [{"name": "① 실질금리", "now": "2.86%", "goal": "정점 뒤 2.66% 아래로", "state": "off", "p": 0.31},
        {"name": "② 연준", "now": "1월 인상 확률 83%", "goal": "인상 멈춤 신호", "state": "off"},
        {"name": "③ 달러", "now": "106.06", "goal": "최고 대비 -3%", "state": "off"},
        {"name": "④ 금 ETF", "now": "유입 전환 미확인", "goal": "유출 멈추고 유입", "state": "off"},
        {"name": "⑤ 공포(VIX)", "now": "3일 평균 15.95", "goal": "30 위 → 30 아래로", "state": "on"}]
GBASE = dict(BOX, kicker="밸류노트 금 바닥 계기판 · 12월 24일 마감", title="금 바닥 신호 5가지", foot="과거 바닥의 평균적인 모습일 뿐, 항상 맞지는 않습니다", rows=ROWS)
def GAUGE(key, secs, **kw):
    json.dump({"page": "fx_bw.html", "mode": "gauge5", "secs": secs, "cfg": dict(GBASE, **kw)}, open(GL + f'gauge_{key}.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_{TAG}_fx_gauge_{key}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return clip

SRC_KRX = "SBS Biz 2026-12-13(한국거래소 금시장 1월 1g 27만 원선 · 올해 -24% · 개장 이후 최대 낙폭) · 이투데이 2026-12-23(12월 22일 1g 155,900원) · 한 돈 3.75g 환산"
SRC_1Y = "한국경제 2026-01-01(JP모건 4분기 5,055달러 · 골드만삭스 4,900달러 · 미국 대형 은행 5곳 중 최저 4,700달러) · TheStreet 2026-01-20(UBS 5,400달러) · 금 선물 종가 2026-12-24 3,646.7달러"
SRC_27 = "인베스팅라이브 2026-12(UBS 5,000 · 골드만삭스 4,650 · JP모건 4,500달러, 연평균 4,100~4,600달러, 은행 7곳 하향) · SMM 2026-12-23(코메르츠방크 4,100달러 · 연준 1월 26~27일 회의)"
SRC_WGC = "세계금협회 「2027년 금 전망」 2026-12-10(횡보 ±5% · 반등 10~20% · 하락 10~15%, 예측이 아닌 시나리오 · 1~3분기 중앙은행 675톤 · 금 ETF 유입 약 400억 달러)"
SRC_G = "밸류노트 금 바닥 계기판 2026-12-24 미국 마감(FRED DFII10 · 달러지수 · VIX) · 이투데이 2026-12-23(CME 페드워치 1월 인상 확률 83%)"

sc = []
# ───────── 훅 ─────────
sc.append(S(["il_L261124g_ring_box_macro", "il_L261113g2_ring_hand"],
    ["올해 1월, 금 한 돈은 약 101만 원이었습니다. 지금은 약 58만 원입니다.",
     "그런데 1년 전 월가는 올해 금값을 얼마로 봤을까요?"],
    [P("한 돈 101만 → 58만 원", line=0, at=0.5)],
    SRC_KRX, "[훅0] 돌반지 숫자 → 질문"))
_l = ["JP모건 5,055달러, 골드만삭스 4,900달러, UBS 5,400달러. 미국 대형 은행 5곳 가운데 가장 낮은 전망도 4,700달러였습니다.",
      "실제 금값은 12월 24일 3,647달러입니다. 연말 전망은 한 곳도 맞지 않았습니다."]
sc.append(FX("miss", "vs2", dict(kicker="1년 전 월가가 본 2026년 말 금값", title="실제는 3,647달러", y0=340, hl_style="pop",
    items=[{"k": "JP모건", "big": "5,055", "unit": "달러", "bs": 96}, {"k": "골드만삭스", "big": "4,900", "unit": "달러", "bs": 96},
           {"k": "UBS", "big": "5,400", "unit": "달러", "bs": 96}, {"k": "12월 24일 실제", "big": "3,647", "unit": "달러", "bs": 96, "color": "red"}],
    foot="한국경제 2026.1.1 · TheStreet 2026.1.20 · 금 선물 종가 2026.12.24"), _l, SRC_1Y, "[훅] 1년 전 전망 3개 → 실제",
    hl=[("JP모건", 0), ("골드만삭스", 1), ("UBS", 2), ("실제 금값", 3)]))
sc.append(S(["il_base_wallstreet_bull", "il_base_analyst_report", "il_base_trader_green"],
    ["그 은행들이 지금 2027년 전망을 내놓고 있습니다. 이번에도 숫자는 4,500달러에서 5,000달러입니다.",
     "이 영상에서는 은행들의 숫자에 붙은 조건을 하나씩 확인하고, 끝에서는 전망이 아니라 지금 실제로 켜진 신호를 확인하겠습니다."],
    [P("내년 말 4,500~5,000달러", line=0, at=0.55, color="gold")],
    SRC_27, "[훅] 같은 은행의 2027 전망 + [약속] 끝에서 신호 확인"))
sc.append(HOLD(S([GAUGE("all", 12, focus=-1, badge="켜진 신호 ?/5", cont=True, badge_at=0.3)],
    ["밸류노트가 매일 확인하는 금 바닥 신호 5개입니다. 지금 몇 개가 켜져 있는지, 끝에서 보여 드리겠습니다."],
    [], "밸류노트 금 바닥 계기판 2026-12-24", "[훅] 계기판 맛보기(개수는 가림)")))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장 지금까지 ─────────
sc.append(CH(S(["il_L261113g_price_board", "il_L261113g2_rate_board", "il_L261113g3_cb_vault", "il_L261113g_vault_hidden"],
    ["먼저 지금까지를 짧게 정리하겠습니다. 1편에서 본 것처럼, 1월에 사상 최고가를 찍은 금을 끌어내린 건 금리였습니다.",
     "2편에서는 금리가 오르는데도 세계 중앙은행들이 3분기에 금을 1년 전보다 42% 더 샀다는 걸 확인했습니다.",
     "그리고 3편에서 금 바닥 신호 5개를 처음 대 봤을 때, 켜진 신호는 1개였습니다."],
    [steps("금값 전망, 지금까지", [["1편", "금리가 금을 끌어내렸다"], ["2편", "중앙은행은 42% 더 샀다"], ["3편", "바닥 신호 5개 중 1개"]], line=0, at=0.3)],
    "밸류노트 금값 전망 1편(2026-10-29)·2편(2026-11-13)·3편(2026-11-24) · 세계금협회 3분기 금 수요 동향(중앙은행 321톤, +42%)", "[1장] 1·2·3편 요약"), "지금까지"))
_l = ["그 뒤 한 달, 금은 더 내려왔습니다. 12월 9일 연준은 기준금리를 0.25%포인트 올렸고, 12월 22일 금값은 3주 만의 최저를 기록했습니다.",
      "종가 기준으로 1월 최고가보다 31% 낮습니다."]
SPARK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{ID}_spark.json')))
sc.append(FX("g1y", "lchart", dict(BOX, kicker="금 선물 종가 · 최근 1년", title="1월 최고가에서 31% 아래", badge="-31%", badge_at=_t(_l, "종가 기준") + 1.0, ser=SPARK,
    xl=[["2026-01-06", "1월"], ["2026-04-01", "4월"], ["2026-07-07", "7월"], ["2026-10-07", "10월"], ["2026-12-24", "12월"]],
    marks=[{"d": "2026-01-28", "label": "1월 사상 최고", "color": "ivory", "at": 2.4}, {"d": "2026-12-24", "label": "12월 24일", "sub": "3,647달러", "color": "pink", "up": False, "at": _t(_l, "12월 22일")}],
    foot="금 선물(GC=F) 주간 종가 · 2025.12 ~ 2026.12.24"), _l,
    "코인페이퍼 2026-12(연준 12월 9일 0.25%포인트 인상, 4~4.25%) · 이투데이 2026-12-23(12월 22일 3주여 만의 최저) · 밸류노트 금 바닥 계기판(종가 고점 5,318.4 → 3,646.7달러, -31.4%)", "[1장] 그 뒤 한 달(코드 그래프)"))
sc.append(S(["il_L261105g_cin_storm", "il_L261105g_cin_tradingfloor", "il_base_kospi_board", "il_L261113g3_shadow_buyer"],
    ["사실 1년 전 전망은 한 달 만에 이뤄졌습니다. 금값은 1월 말 5,500달러를 넘었습니다. 은행들이 연말 숫자로 내놓은 값을 1월에 이미 지나간 겁니다.",
     "그리고 남은 11달 동안 금값은 그 최고가에서 31% 내려왔습니다. 세계금협회에 따르면 올해 금값의 변동성은 2008년의 최고 기록에 가까웠습니다."],
    [P("1월 말 5,500달러 돌파", line=0, at=0.45, color="gold")],
    SRC_WGC + "(1월 말 5,500달러 돌파, 11월 말 연초 대비 -16%, 변동성 2008년 기록 근접)", "[1장] 전망은 1월에 이뤄졌다가 무너졌다"))
sc.append(S(["il_L261113g3_jongno_street", "il_L261113g_jongno_night", "il_base_yield_monitor", "il_L261113g2_rain_goldshop"],
    ["한국거래소 금시장 기준으로는 올해 24% 빠졌습니다. 2014년 금시장이 문을 연 뒤 가장 큰 연간 하락입니다.",
     "미국 10년 만기 국채 금리가 5% 근처까지 오르면서, 이자가 없는 금을 들고 있는 비용이 커졌기 때문입니다.",
     "국제 금값도 이대로 끝나면 2013년 이후 최악의 해가 됩니다. 그럼 은행들은 내년을 어떻게 보고 있을까요?"],
    [P("올해 -24%", line=0, at=0.4)],
    SRC_KRX + " · 비인크립토 2026-12(미국 10년물 5%, 2013년 이후 최악의 해)", "[1장] 올해 성적 + 리후킹 [R1]"))

# ───────── 2장 2027년, 월가의 숫자 ─────────
_l = ["2027년 말 금값 목표입니다. UBS 5,000달러, 골드만삭스 4,650달러, JP모건 4,500달러, 코메르츠방크 4,100달러.",
      "가장 낮은 코메르츠방크의 숫자도 지금보다 12% 높습니다. UBS의 5,000달러는 37% 높습니다."]
sc.append(CH(FX("t27", "vs2", dict(kicker="주요 은행의 2027년 말 금값 목표", title="전부 지금보다 높다", y0=340, hl_style="pop",
    items=[{"k": "UBS", "big": "5,000", "unit": "달러 · +37%", "bs": 96, "color": "pink"}, {"k": "골드만삭스", "big": "4,650", "unit": "달러", "bs": 96},
           {"k": "JP모건", "big": "4,500", "unit": "달러 · 4분기", "bs": 96}, {"k": "코메르츠방크", "big": "4,100", "unit": "달러 · +12%", "bs": 96}],
    foot="인베스팅라이브 · SMM 2026.12 · 지금 = 12월 24일 3,647달러"), _l, SRC_27, "[2장] 은행별 연말 목표",
    hl=[("UBS 5,000", 0), ("골드만삭스 4,650", 1), ("JP모건 4,500", 2), ("코메르츠방크 4,100", 3)]), "2027년, 월가의 숫자"))
sc.append(S(["il_L261105g_cin_cbvault", "il_base_bond_certs", "il_base_capitol_dawn"],
    ["은행들이 내세우는 근거부터 보겠습니다. UBS는 중앙은행의 외환보유액 다변화, 늘어나는 국가 부채, 지정학적 불확실성, 그리고 중국의 수요를 꼽았습니다.",
     "동시에 UBS는 높은 실질금리와 강한 달러가 지금 금값을 누르고 있다는 점도 인정했습니다."],
    [],
    "인베스팅라이브 2026-12(UBS 글로벌 자산관리: 2027년 12월 5,000달러 유지, 근거와 부담 요인)", "[2장] 은행의 근거"))
sc.append(S(["il_L261113g3_meeting_room", "il_base_earnings_call", "il_L261113g3_report_desk"],
    ["그런데 이 숫자에는 조건이 3개 붙어 있습니다.",
     "첫째, 대부분 최근에 낮춘 숫자입니다. 모건스탠리, JP모건, 골드만삭스, UBS, ING, 씨티, 뱅크오브아메리카가 모두 2027년 전망을 내렸습니다.",
     "둘째, 연말 목표와 연평균 전망이 다릅니다."],
    [P("은행 7곳이 전망을 내렸다", line=1, at=0.5)],
    SRC_27, "[2장] 조건 ① 하향"))
_l = ["은행들의 2027년 연평균 전망은 4,100달러에서 4,600달러입니다. 연말 목표보다 낮습니다.",
      "연평균이 연말보다 낮다는 건, 은행들도 상반기는 약하고 오름폭은 연말에 몰린다고 본다는 뜻입니다."]
sc.append(FX("avg27", "vs2", dict(kicker="같은 은행, 두 가지 숫자 · 2027년", title="연평균은 더 낮다", y0=340, hl_style="pop",
    items=[{"k": "연말 목표", "big": "4,100~5,000", "unit": "달러", "bs": 84}, {"k": "연평균 전망", "big": "4,100~4,600", "unit": "달러", "bs": 84, "color": "red"}],
    foot="인베스팅라이브 2026.12 · 연평균: UBS 4,600 · 뱅크오브아메리카 4,438 · 모건스탠리 4,375 · 씨티 4,275 · ING 4,200달러"), _l, SRC_27, "[2장] 조건 ② 연말 vs 연평균",
    hl=[("연말 목표보다", 0), ("연평균 전망은", 1)]))
sc.append(S(["il_L261113g3_dc_dusk", "il_L261124g_fed_stone_dawn", "il_base_rate_hike_room", "il_L261113g2_fed_winter"],
    ["가장 먼저 확인할 날짜는 한 달 뒤입니다. 1월 26일과 27일 연준 회의입니다. 시장은 연준이 금리를 한 번 더 올릴 확률을 83%로 봅니다.",
     "골드만삭스는 연준이 3월에도 금리를 올릴 것으로 예상합니다. 금리가 높은 동안에는 금값이 눌릴 수 있다는 걸 은행들도 인정한 겁니다.",
     "그럼 셋째 조건은 뭘까요? 달러를 원화로 바꿔 보면 드러납니다."],
    [P("1월 인상 확률 83%", line=0, at=0.6)],
    "SMM 2026-12-23(연준 1월 26~27일 회의) · 이투데이 2026-12-23(CME 페드워치 1월 인상 83%) · 더팩트 2026-11(골드만삭스 12월·3월 인상 전망)", "[2장] 첫 고비 1월 연준 + 리후킹 [R2]"))
_l = ["환율이 지금과 같다고 가정하고 한 돈 값으로 바꿔 보겠습니다. 지금 약 58만 원. 코메르츠방크의 4,100달러면 약 66만 원, UBS의 5,000달러면 약 81만 원입니다.",
      "가장 낙관적인 전망이 맞아도, 1월의 101만 원에는 못 미칩니다."]
sc.append(FX("don", "vs2", dict(kicker="금 한 돈 값으로 바꾸면 · 환율이 지금과 같다는 가정", title="5,000달러여도 1월 값은 아니다", y0=340, hl_style="pop",
    items=[{"k": "지금", "big": "58만", "unit": "원", "bs": 96}, {"k": "4,100달러면", "big": "66만", "unit": "원", "bs": 96},
           {"k": "5,000달러면", "big": "81만", "unit": "원", "bs": 96, "color": "pink"}, {"k": "올해 1월", "big": "101만", "unit": "원", "bs": 96, "color": "red"}],
    foot="밸류노트 계산 · 12월 22일 3,607달러 = 한국거래소 1g 155,900원 기준 단순 비례 · 환율·국내외 가격차가 바뀌면 달라집니다"), _l,
    "밸류노트 계산(12월 22일 금 선물 3,607.3달러 ↔ 한국거래소 1g 155,900원, 한 돈 3.75g 약 58만 원 기준 비례 환산 · 환율 고정 가정) · " + SRC_KRX, "[2장] 조건 ③ 원화 환산",
    hl=[("지금 약 58만", 0), ("코메르츠방크의", 1), ("UBS의 5,000", 2), ("1월의 101만", 3)]))
sc.append(S(["il_L261113g3_won_desk", "il_L261113g3_price_glow", "il_L261113g3_odds_phone", "il_base_seoul_finance_night", "il_L261113g3_coins_rise"],
    ["게다가 가장 높은 숫자를 낸 UBS조차, 5,000달러 이후에는 금값이 내려와 장기적으로 4,000달러 안팎에 자리 잡을 것으로 봤습니다.",
     "국내에서도 LS증권 홍성기 연구원은 올해 12월에서 내년 1월 사이에 저점이 만들어질 것으로 봤고, NH투자증권 황병진 부장은 2027년에 장기 강세가 다시 시작될 것으로 전망했습니다.",
     "그런데 은행이 아닌 금 업계는 내년을 조금 다르게 봅니다."],
    [],
    "인베스팅라이브 2026-12(UBS 조니 테베스, 장기 약 4,000달러) · SBS Biz 2026-12-13(LS증권 홍성기 연구원 · NH투자증권 황병진 부장)", "[2장] UBS 장기 4,000 + 국내 증권가 + 리후킹 [R3]"))

# ───────── 3장 세계금협회의 세 갈래 ─────────
_l = ["세계금협회는 12월 10일에 낸 2027년 전망 보고서에서 시나리오를 3가지로 나눴습니다.",
      "지금 조건이 그대로 이어지면 위아래 5% 안에서 횡보. 경기가 나빠지고 금리가 내려가면 10%에서 20% 반등. 반대로 높은 금리와 강한 달러가 이어지면 10%에서 15% 추가 하락입니다.",
      "세계금협회는 이 숫자가 가격 예측이 아니라 가정에 따른 시나리오라고 밝혔습니다."]
sc.append(CH(FX("wgc", "vs2", dict(kicker="세계금협회 2027년 전망 · 12월 10일", title="2027년 시나리오 3가지", y0=340, hl_style="pop",
    items=[{"k": "지금 조건 그대로", "big": "±5%", "unit": "횡보", "bs": 96}, {"k": "경기 악화 · 금리 하락", "big": "+10~20%", "unit": "반등", "bs": 84, "color": "pink"},
           {"k": "고금리 · 강달러 지속", "big": "-10~15%", "unit": "추가 하락", "bs": 84, "color": "red"}],
    foot="세계금협회 「2027년 금 전망」 2026.12.10 · 11월 말 가격 기준 시나리오, 가격 예측 아님"), _l, SRC_WGC, "[3장] 시나리오 3가지",
    hl=[("지금 조건이", 0), ("경기가 나빠지고", 1), ("반대로 높은", 2)]), "세계금협회의 시나리오 3가지"))
sc.append(S(["il_L261113g_bars_stack", "il_L261124g_goldbars_desk", "il_L261113g3_vault_winter", "il_L261113g3_reasons", "il_L261113g3_insurance_bar"],
    ["여기서 계산을 하나 해 보겠습니다. 11월 말 금값 3,640달러에, 가장 좋은 시나리오인 20% 반등을 적용하면 약 4,370달러입니다.",
     "월가 은행들의 연말 목표 4,500달러에서 5,000달러는, 세계금협회의 가장 좋은 시나리오보다도 높은 숫자입니다.",
     "다만 세계금협회는 금융시장에 심한 충격이 오면 더 큰 반등도 가능하다고 덧붙였습니다. 그럼 은행들이 맞다는 걸까요? 아직 아닙니다."],
    [P("+20%여도 약 4,370달러", line=0, at=0.6, color="gold")],
    "밸류노트 계산(금 선물 2026-11-27 종가 3,639.6달러 × 1.2 = 4,367.5달러) · " + SRC_WGC, "[3장] 은행 목표 vs 가장 좋은 갈래 + [가짜 결말]"))
_l = ["은행들이 믿는 건 사는 쪽입니다. 세계 중앙은행들은 올해 3분기까지 금을 675톤 샀습니다.",
      "금값이 빠지는 동안에도 전 세계 금 ETF에는 올해 약 400억 달러가 들어왔습니다.",
      "한국에서도 금통장 잔액은 1조 원 줄었지만, 계좌 수는 7.6% 늘었습니다."]
sc.append(FX("buyers", "vs2", dict(kicker="값이 빠지는 동안 사들인 쪽 · 2026년", title="값이 빠져도 계속 샀다", y0=340, hl_style="pop",
    items=[{"k": "세계 중앙은행 · 1~3분기", "big": "675", "unit": "톤", "bs": 96, "color": "pink"}, {"k": "전 세계 금 ETF 유입", "big": "400억", "unit": "달러 안팎", "bs": 96},
           {"k": "국내 금통장 계좌 수", "big": "+7.6%", "unit": "잔액은 1조 원 감소", "bs": 96}],
    foot="세계금협회 2026.12.10 · 헤럴드경제 2026.12.12"), _l,
    SRC_WGC + " · 헤럴드경제 2026-12-12(금통장 잔액 1조 원 감소, 계좌 수 7.6% 증가)", "[3장] 사는 쪽",
    hl=[("세계 중앙은행들은", 0), ("금값이 빠지는", 1), ("한국에서도", 2)]))
sc.append(S(["il_L261113g_beijing_dusk", "il_L261105g_cin_cbvault_bright", "il_L261113g3_night_crates", "il_L261105g_cin_goldload", "il_L261113g_etf_screens"],
    ["3분기에만 중앙은행들은 321톤을 샀고, 그중 중국이 63톤, 폴란드가 41톤이었습니다. 중국 인민은행은 10월까지 24개월 연속으로 금을 늘렸습니다.",
     "한국은행도 올해 13년 만에 금 투자를 다시 시작했습니다.",
     "사는 쪽은 버티는데 값은 내려갑니다. 세계금협회는 올해 금값을 가장 크게 움직인 건 투자 심리였고, 강한 달러와 높은 국채 금리가 금을 눌렀다고 분석했습니다."],
    [P("중국 24개월 연속 매입", line=0, at=0.7, color="gold")],
    "SBS Biz 2026-11-04(세계금협회: 3분기 321톤, 중국 63톤 · 폴란드 41톤) · 국내 보도 2026-11(인민은행 24개월 연속 매입, 1~10월 약 129톤) · 블록미디어 2026-11-08(한국은행 13년 만에 금 투자 재개) · " + SRC_WGC, "[3장] 중앙은행 상세 + 왜 값은 내리나"))
sc.append(S(["il_L261113g3_jongno_counter", "il_L261113g3_sell_counter", "il_base_won_wallet", "il_base_retail_investor_morning"],
    ["국내 개인 투자자의 성적도 숫자로 남아 있습니다. 국내 금 펀드 13개의 올해 평균 수익률은 12월 3일 기준 마이너스 24%입니다.",
     "한국거래소 금시장의 하루 평균 거래량은 1월 1,046킬로그램에서 10월 161킬로그램으로 줄었습니다. 거래량은 줄었는데, 금통장 계좌는 늘어난 겁니다."],
    [P("금 펀드 평균 -24%", line=0, at=0.6)],
    "헤럴드경제 2026-12-12(에프앤가이드: 국내 금 펀드 13개 연초 이후 -24.47% · 한국거래소 금시장 일평균 거래량 1월 1,045.9kg → 10월 160.7kg)", "[3장] 국내 개인"))
sc.append(S(["il_base_dollar_stack", "il_L261113g3_bond_vs_bar", "il_base_trader_red", "il_L261113g3_drop_dawn"],
    ["정리하면, 3가지 시나리오 중 어느 쪽이 될지는 금리와 달러, 그리고 금 ETF로 돈이 들어오는지가 정합니다.",
     "맨 처음에 본 1년 전 전망도 여기서 빗나갔습니다. 1년 전 시장은 금리 인하를 기대했지만, 올해 연준은 금리를 올렸습니다.",
     "그래서 밸류노트는 연말 숫자를 맞히려 하지 않고, 이 세 가지가 실제로 바뀌는지를 매일 확인합니다. 지금은 어떨까요?"],
    [],
    "한국경제 2025-11-27(CME 페드워치 2025년 12월 인하 확률 84.9%) · 코인페이퍼 2026-12(2026년 12월 9일 인상) · " + SRC_WGC, "[3장] 정리 → 계기판으로 [콜백] 훅의 1년 전 전망 + 리후킹 [R4]"))

# ───────── 4장 금 바닥 계기판 ─────────
_a = ["밸류노트 금 바닥 계기판입니다. 과거 금 바닥마다 반복된 신호 5개를 매일 같은 기준으로 확인합니다. 첫째 실질금리. 지금 2.86%입니다. 정점을 지나 2.66% 아래로 내려와야 켜집니다. 대기.",
      "둘째 연준. 인상을 멈춘다는 신호가 나와야 켜집니다. 시장은 1월 회의에서 인상 확률을 83%로 봅니다. 대기."]
sc.append(CH(HOLD(S([GAUGE("1", round(lsec(_a[0]) + 5), focus=0, step=0.18, cont=True, badge="켜진 신호 0/5", badge_at=-1), GAUGE("2", round(lsec(_a[1]) + 5), focus=1, step=0.18, cont=True, badge="켜진 신호 0/5", badge_at=-1)],
    _a, [], SRC_G, "[4장] 계기판 ①②", v={"cut_by_line": True})), "금 바닥 계기판, 지금 몇 개"))
_b = ["셋째 달러. 달러지수는 106으로, 6개월 최고에서 0.5%밖에 내려오지 않았습니다. 3% 내려와야 켜집니다. 대기.",
      "넷째 금 ETF. 미국 대표 금 ETF에서 돈이 빠져나가는 흐름이 멈추고, 다시 들어오는 게 확인돼야 켜집니다. 대기."]
sc.append(HOLD(S([GAUGE("3", round(lsec(_b[0]) + 5), focus=2, step=0.18, cont=True, badge="켜진 신호 0/5", badge_at=-1), GAUGE("4", round(lsec(_b[1]) + 5), focus=3, step=0.18, cont=True, badge="켜진 신호 0/5", badge_at=-1)],
    _b, [], SRC_G + " · 벤징가 2026-11-21(GLD 30일 순유출)", "[4장] 계기판 ③④", v={"cut_by_line": True})))
_c = ["다섯째 공포 지수 VIX. 3일 평균 16으로 30 아래입니다. 5개 중 이 신호만 켜져 있습니다.",
      "지금 켜진 금 바닥 신호는 5개 중 1개입니다. 한 달 전 3편 때와 같습니다."]
sc.append(HOLD(S([GAUGE("5", round(lsec(_c[0]) + 5), focus=4, step=0.18, cont=True, badge="켜진 신호 1/5", badge_at=-1), GAUGE("final", round(lsec(_c[1]) + 5), focus=None, cont=True, badge="켜진 신호 1/5")],
    _c, [], SRC_G + " · 밸류노트 금값 전망 3편(2026-11-24, 1/5)", "[4장] 계기판 ⑤ + 1/5 [콜백] 3편", v={"cut_by_line": True})))
sc.append(S(["il_L261113g3_three_marks", "il_L261113g3_one_gram", "il_base_retail_investor_night", "il_L261105g_cin_vaultclose"],
    ["밸류노트가 과거 4번의 금 바닥에 같은 신호를 대 봤을 때, 바닥이던 날 켜진 신호는 0개에서 1개였습니다. 신호는 가격보다 늦게 켜집니다.",
     "그래서 신호 1개는 바닥이라는 뜻도, 아직 멀었다는 뜻도 아닙니다. 다만 금리와 달러가 꺾이면 연말 전망보다 먼저 이 계기판에서 보입니다."],
    [P("과거 바닥 날 신호 0~1개", line=0, at=0.5, color="gold")],
    "밸류노트 백테스트(gold-backtest 2026-11-24): 바닥일 2008-11-13 · 2015-12-17 · 2020-03-19 · 2022-11-03, 금 ETF 신호 제외", "[4장] 신호 1개의 뜻"))
sc.append(S(["il_L261124g_goldvault_wide", "il_L261124g_vault_door_open", "il_L261113g_bank_vault_door"],
    ["같은 신호 5개를 밸류노트 금 바닥 계기판에 올려 두었습니다. 매일 자동으로 바뀌고, 신호가 켜지거나 꺼지는 날 알림으로 받아 보실 수 있습니다. 링크는 고정 댓글에 있습니다."],
    [], "", "[4장] 계기판 안내"))
sc.append(S(["il_L261113g2_rings_velvet", "il_L261113g_coin_hand", "il_L261113g3_coin_jar", "il_L261124g_ring_palm", "il_L261124g_jewelry_window", "il_base_piggy_coins"],
    ["처음 숫자로 돌아가겠습니다. 한 돈 101만 원이 58만 원이 된 1년 동안, 월가의 연말 전망은 빗나갔습니다. 내년 숫자가 맞을지는 1년 뒤에야 알 수 있습니다.",
     "하지만 금리와 달러, 그리고 신호가 켜지는지는 매일 확인할 수 있습니다. 여러분은 2027년 말 금값을 얼마로 보십니까? 댓글로 남겨 주세요.",
     "밸류노트는 숫자 뒤에 숨은 이야기를 같이 펼쳐 보는 곳입니다. 좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다."],
    [], SRC_KRX, "[엔딩] [북엔드] 처음 숫자 [콜백] 101만 → 58만 + 질문"))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

ph = [c["lib"] for x in sc for c in x["v"].get("cuts", [])]
dups = sorted({l for l in ph if ph.count(l) > 1}); assert not dups, dups

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261124-gold-3.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "금값 전망 2027, 지금 사도 될까? | 1년 전 5,055달러 본 월가, 실제는 3,647달러"
spec.update({
 "id": ID, "company": "GOLD", "no_data": True, "series": "금값 전망 시리즈", "plan": "P261228-gold-2027",
 "scheduled_at": "2026-12-28T11:30:00+09:00", "manual": True,
 "opening": "한 돈 101만 → 58만 → 1년 전 월가 전망(5,055·4,900·5,400달러) vs 실제 3,647달러 → 같은 은행의 2027 전망 → 끝에서 금 바닥 계기판 확인 약속",
 "hook_type": "보유자 숫자 + 권위의 빗나간 전망 → 같은 권위의 새 전망을 믿어도 되나",
 "endscreen_target": "L261113-gold-2", "endscreen_also": "L261124-gold-3",
 "title": TITLE,
 "doc_title": "2027년 금값 전망과 금 바닥 계기판",
 "title_en": "Gold outlook 2027: Wall Street says $5,000 again after every year-end call for 2026 missed",
 "description_head": "1년 전 월가는 2026년 말 금값을 4,700~5,400달러로 봤습니다. 실제는 3,647달러(12월 24일)입니다. 그 은행들이 지금 2027년 말 4,100~5,000달러를 말합니다.\n은행 숫자에 붙은 조건 3가지(최근 하향 · 연평균은 더 낮다 · 원화로 바꾸면), 세계금협회의 시나리오 3가지, 그리고 밸류노트 금 바닥 계기판에 지금 켜진 신호 1개를 정리합니다.\n\n📟 금 바닥 계기판(신호 5개, 매일 자동 갱신) 👉 valuenote.co.kr/gold",
 "description_en": "A year ago big banks saw gold at $4,700-5,400 by end-2026; it is $3,647. The same banks now target $4,100-5,000 for end-2027. We look at the conditions attached to those numbers, the World Gold Council's three scenarios, and the five bottom signals we track daily (one of five is on). Not investment advice.",
 "pinned_comment": "📟 금 바닥 계기판(신호 5개, 매일 자동 갱신) 👉 valuenote.co.kr/gold\n신호가 켜지거나 꺼지는 날 알림으로 알려 드립니다.\n※ 신호는 늦게 켜집니다. 가격은 신호보다 먼저 움직일 수 있습니다.\n\n여러분은 2027년 말 금값을 얼마로 보십니까?\n\n※ 숫자 기준: 2026년 12월 24일 미국 종가(한국거래소 금시장은 12월 22일). 한 돈 환산은 환율이 지금과 같다는 가정의 단순 계산입니다. 은행 전망은 각 은행 보고서를 인용한 보도 기준이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["은행 숫자에 붙은 조건 3가지", "세계금협회의 시나리오 3가지", "금 바닥 계기판에 지금 켜진 신호 개수"],
 "hook_hide": ["1/5", "5개 중 1개"],
 "visual_review": {"photos_viewed": "2026-12-27 16:50~17:15 KST — 후보 사진 105장을 모음 시트 5장으로 직접 확인. 수채화풍 18장(drawer_ring·fed_winter 등)은 실사 톤과 섞이지 않게 제외, 실사 톤 60여 장만 사용. 글자·얼굴 정면 사진 없음", "line_map": "2026-12-27: 모든 장면 화면을 문장별로 직접 지정, 자동 채움 없음", "ai_person_ok": []},
 "viewer_question": "금값이 1년 내내 빠졌는데 내년 전망을 믿어도 되나, 지금 바닥 신호는 몇 개인가",
 "tags": ["금값전망", "금값", "금시세", "금시세전망", "2027년 금값", "금값 전망 2027", "금 ETF", "KRX 금현물", "금 투자", "돌반지"],
 "search_keywords": ["금값전망", "2027년 금값 전망", "금시세전망", "금 지금 사도 될까", "금값 바닥"],
 "sources": ["한국경제 2026-01-01", "TheStreet 2026-01-20", "인베스팅라이브 2026-12", "SMM 2026-12-23", "세계금협회 2027년 금 전망 2026-12-10", "SBS Biz 2026-12-13 · 2026-11-04", "이투데이 2026-12-23", "헤럴드경제 2026-12-12", "블록미디어 2026-11-08", "밸류노트 금 바닥 계기판 2026-12-24"],
 "format_note": "2026-12-27 대표: 1·2편 간단 요약 → 2027년 전망 디테일 → 금 레이더(금 바닥 계기판)로 마무리, 후킹 강하게. 원음 없이 코드 그래픽 중심(금 3편 틀)",
 "voice_speed": 1.03, "voice_rebuy_ok": "2026-12-27 16:59 대표 \"모호하고 추상적인 거 쓰지 말자\" — 갈래·고비 등 비유 표현 8문장만 고침(약 700자)", "photo_lift": 1.25,
 "thumb_fixed": "2026-12-27 16:59 대표: 기존 금 편(금값 + 숫자 + 질문) 참고, 모호한 말 금지 — drafts/L261228-gold-2027_thumbs.py",
 "thumb": {"photo": "il_L261124g_goldvault_wide.jpeg", "focus_x": 0.6, "l1": "금값 1월보다 -31%", "l2": "내년엔 오를까?", "pos": "left"},
 "ab_sets": [
  {"key": "a", "default": True, "title": TITLE, "file": "thumb_a.jpg", "type": "A 2027년 금값 전망 / 금값 1월보다 -31% / 내년엔 오를까?"},
  {"key": "b", "title": TITLE, "file": "thumb_b.jpg", "type": "B 1년 전 월가 전망은 빗나갔다 / 월가 금값 5,000달러 / 이번엔 맞을까?"},
  {"key": "c", "title": TITLE, "file": "thumb_c.jpg", "type": "C 금 한 돈, 1월엔 101만 원 / 지금 58만 원 / 2027년 금값은?"}],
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
