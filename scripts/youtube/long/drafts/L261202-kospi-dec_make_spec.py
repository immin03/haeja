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

W16 = "ws_fomc0916_a"; W28 = "ws_fomc1028_a"
CL = {"v": {"cut_by_line": True}}
sc = []
# ───────── 훅 ─────────
sc.append(S(["il_L261107m_kospi_board_red", "commons_krxboard_1", "il_L261107m_dealing_room"],
    ["11월 30일, 코스피가 하루에 6% 넘게 올랐습니다.",
     "3거래일 동안 11%. 5,000선도 되찾았습니다.",
     "뉴스는 증안펀드 덕분이라고 했습니다."],
    [P("+6.21%", "11월 30일 코스피", line=0, at=0.0)],
    "한국거래소(파이낸셜뉴스 2026-11-30)", "[훅] 3거래일 11% 반등", **CL))
sc.append(S(["il_L261116p_yeouido_dawn_2026", "il_L261107s_phone_red", "il_L261114t_calendar_desk", "il_L261107s_seoul_bed_phone", "il_L261107s_subway_phones"],
    ["이 반등, 믿어도 될까요?",
     "그 앞에 날짜 세 개가 기다리고 있습니다.",
     "12월 4일, 12월 10일, 그리고 12월 15일.",
     "무엇이 남았는지, 무엇을 조심해야 하는지.",
     "12월에 꼭 봐야 할 날짜와 숫자를 끝까지 정리해 드리겠습니다."],
    [P("12.4 · 12.10 · 12.15", "남은 날짜 세 개", line=2, at=0.0)],
    "인베스팅닷컴 2026-11-30 · 연준 일정 · 앤트로픽 최종 투자설명서", "[훅] [약속] 날짜 세 개 · 끝까지 정리", pause_after={"2": 0.8}, **CL))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})
sc.append(PRES("pres4_a_front_calm.mp4", "먼저, 이 반등이 무엇으로 올라왔는지부터 보겠습니다.", "[진행자①] 이야기 시작"))

# ───────── 1장 기대로 오른 지수 ─────────
sc.append(CH(S(["commons_krxboard_2", "commons_yeouido_1", "il_L261105h_seoul"],
    ["코스피는 올해 6월, 9,100선을 넘었습니다.",
     "그리고 11월 27일, 4,915까지 내려왔습니다. 46% 하락입니다.",
     "같은 기간 미국 나스닥은 8%도 빠지지 않았습니다."],
    [P("-46%", "6월 2일 → 11월 27일 코스피", line=1, at=0.3)],
    "한국거래소(서울신문 2026-11-29)", "[1장] 9,100 → 4,915", **CL), "기대로 오른 지수"))
sc.append(S(["il_L261116p_bank_boardroom", "il_L261113g3_won_desk", "il_L261116p_yeouido_dawn_2020", "commons_seoulnight_1"],
    ["그러자 정부와 금융권이 증권시장안정펀드를 꺼냈습니다.",
     "은행과 증권사, 보험사가 돈을 모아 주식을 사 주는 펀드입니다.",
     "약정 규모는 10조 7,600억 원. 11월 30일부터 돈을 걷기 시작했습니다.",
     "다만 첫 납입은 약정의 10%입니다."],
    [P("10조 7,600억 원", "증안펀드 약정 규모", line=2, at=0.0)],
    "금융위원회 2026-11-30 회의(매일일보·테크M)", "[1장] 증안펀드란", **CL))
sc.append(S(["commons_krxboard_3", "il_L261114t_phone_chart"],
    ["그리고 실제로 주식을 언제, 얼마나 사는지는 공개하지 않습니다.",
     "2020년에도 그랬습니다. 만든다는 발표만으로 코스피가 하루에 8.6% 올랐습니다."],
    [P("+8.6%", "2020년 3월 25일 · 발표 다음 날", line=1, at=0.6)],
    "스마트비즈 2026-12-01 · 비즈워치 2022-07-14", "[1장] 말의 힘", **CL))
sc.append(S(["il_L261105g_cin_seoul1998_bright", "il_L261113g3_jongno_street", "il_L261114t_trading_2008", "il_L261113g3_bank_1980"],
    ["이런 펀드는 1990년, 2003년, 2008년, 2020년에 만들어졌습니다.",
     "이번에는 2020년에 만든 펀드를 6년 만에 꺼낸 겁니다.",
     "2008년에는 실제로 돈이 들어갔고 증시도 돌아섰습니다.",
     "다만 그때 시장을 돌려세운 건 미국 연준의 돈 풀기였다는 분석이 많습니다."],
    [], "KB증권 분석(뉴시스 2022-07-15) · 비즈워치 2022-07-27", "[1장] 네 번의 역사", **CL))
sc.append(FX("flow", "vs2", {"hl_style": "spot", "kicker": "11월 30일 코스피", "title": "그날 산 사람, 판 사람", "items": [
        {"k": "외국인", "big": "+3조", "unit": "원 가까이", "sub": "3달여 만에 최대 순매수", "bs": 96},
        {"k": "개인", "big": "-2.7조", "unit": "원", "sub": "순매도", "bs": 96, "color": "red"}]},
    ["그럼 6% 오른 날, 실제로 주식을 산 건 누구였을까요.",
     "외국인이 3조 원 가까이 샀습니다. 3달여 만에 가장 큰 규모입니다.",
     "개인은 2조 7,000억 원 넘게 팔았습니다."],
    "한국거래소(한국면세뉴스 2026-12-01 · 파이낸셜뉴스 2026-11-30)", "[1장] [R1] 누가 샀나",
    hl=[("외국인이 3조", 0), ("개인은 2조", 1)]))
sc.append(S(["commons_seoulnight_2", "il_L261113a_phone_vs_chart", "il_L261107m_seoul_halt"],
    ["증권가의 평가도 비슷합니다.",
     "증안펀드는 지수를 끌어올리는 돈이 아니라, 급락을 막는 안전판이라는 겁니다.",
     "20조 원으로 늘려도 시가총액의 0.45% 수준입니다."],
    [P("0.45%", "20조 원으로 늘렸을 때 시가총액 대비", line=2, at=0.2)],
    "키움증권·자본시장연구원 논평(세이프머니·공감신문 2026-12-01) · 스마트비즈 2026-12-01", "[1장] 안전판", **CL))
sc.append(S(["il_L261107m_loan_desk", "il_L261114s_investor_night_phone", "commons_seoulnight_3", "il_L261107s_dawn_phone"],
    ["돈을 내는 은행에도 부담이 생깁니다.",
     "금융지주들은 대출과 주주환원 여력이 줄 수 있다고 말합니다.",
     "지금 지수를 떠받치는 건 펀드의 돈보다 기대입니다.",
     "그리고 기대는, 날짜 앞에서 시험받습니다."],
    [], "테크M 2026-11-30 · 비즈워치 2026-11-30", "[1장] [R2] 기대는 날짜 앞에서", **CL))

sc.append(S(["il_L261113g_bank_vault_door", "il_L261105k_cin_seoulstreet", "il_L261110a_korea_door", "il_L261113g2_trading_1980"],
    ["여기서부터는 밸류노트의 해석입니다.",
     "증안펀드는 떨어질 때 사는 돈입니다. 오를 때는 들어오지 않습니다.",
     "그래서 먼저 산 쪽에는, 내려가도 받아 줄 돈이 있다는 보험이 됩니다.",
     "그 보험료를 내는 쪽은 한국의 금융회사입니다. 약정만 해도 은행의 자본비율이 내려갑니다."],
    [], "비즈워치 2026-11-30(약정액의 40% 위험가중자산 반영)", "[1장] 해석 분리 · 보험과 보험료", **CL))
# ───────── 2장 12월 달력 ─────────
sc.append(CH(FX("cal", "timeline", {"kicker": "2026년 12월 · 한국 시간", "title": "반등 앞에 놓인 날짜", "fs": 1.1, "points": [
        {"date": "12월 4일", "v": 2, "big": "12.4 청문회", "sub": "젠슨 황 · 미 상원", "up": True},
        {"date": "12월 10일", "v": 3, "big": "12.10 금리", "sub": "새벽 4시 연준", "up": False, "color": "red"},
        {"date": "12월 15일", "v": 3, "big": "12.15 물량", "sub": "앤트로픽 매도 제한 해제", "up": True, "color": "red"},
        {"date": "12월 18일", "v": 2, "big": "12.18 일본", "sub": "일본은행 금리", "up": False}]},
    ["12월 달력입니다.",
     "4일 0시, 엔비디아의 젠슨 황 대표가 미국 상원 청문회에 섭니다.",
     "10일 새벽 4시, 미국 연준이 금리를 결정합니다.",
     "15일, 앤트로픽 주식의 매도 제한이 풀리기 시작합니다.",
     "18일에는 일본은행이 금리를 정합니다."],
    "인베스팅닷컴 2026-11-30 · 연준 일정 · 앤트로픽 최종 투자설명서 · 스탠딩아웃 2026-11-30", "[2장] 달력",
    at=[("4일 0시", 0), ("10일 새벽", 1), ("15일,", 2), ("18일에는", 3)]), "12월 달력"))
sc.append(S(["commons_jensenhuang_1", "commons_nvidiahq_1", "il_L261110a_red_screens", "il_L261107m_trading_red", "il_L261110a_analyst_desk"],
    ["첫 번째, 4일 청문회입니다. 주제는 중국으로 가는 AI 반도체 수출 통제입니다.",
     "젠슨 황 대표가 단독 증인으로 나옵니다.",
     "11월에 그를 둘러싼 논란이 터졌을 때, 코스피는 10일 남짓에 11.9% 빠졌습니다.",
     "복귀 소식에 하루 6.3% 오르고, 다음 날 6.2% 내렸습니다.",
     "말 한마디에 그만큼 움직이는 시장입니다."],
    [P("-11.9%", "11월 13일 → 23일 코스피", line=2, at=0.3)],
    "인베스팅닷컴 2026-11-30 · 서울신문 2026-11-29", "[2장] 12월 4일 청문회", **CL))

sc.append(S(["il_L261113a2_phone_parts", "il_L261105k_cin_phone", "il_L261113a_mall_crowd"],
    ["12월 셋째 주에는 미국 메모리 반도체 회사 마이크론이 실적을 발표합니다.",
     "삼성전자와 SK하이닉스의 1월 실적에 앞서, 메모리 수요를 먼저 보여 주는 숫자입니다.",
     "18일에는 일본은행도 금리를 정합니다. 연준에 이어 큰 중앙은행 결정이 또 나옵니다."],
    [], "이비엔 2026-12-01 · 스탠딩아웃 2026-11-30", "[2장] 마이크론 · 일본은행", **CL))
# ───────── 3장 12월 10일 ─────────
sc.append(CH(S([V(W16, 110, 9), "il_L261113g_fed_dusk", V(W16, 4, 9)],
    ["가장 큰 날은 10일입니다.",
     "미국 연준은 9월에 금리를 올렸고, 이번에도 올릴 것이라는 예상이 압도적입니다.",
     "10월 근원 물가는 3.3%. 3년 만에 가장 높았습니다."],
    [P("3.3%", "미국 10월 근원 개인소비지출 물가", line=2, at=0.2)],
    "연준 2026-09-16 · 와이드경제 2026-12-01", "[3장] 12월 10일", **CL), "12월 10일 새벽 4시"))
sc.append(S([V(W16, 20, 9)], ["9월에 금리를 올리던 날, 케빈 워시 연준 의장은 이렇게 말했습니다."], [], "연준 2026-09-16", "[3장] 원음 앞"))
sc.append(SOT("hike", "ws_fomc0916_c.mp4", 30.0, 23.0, [],
    "케빈 워시", "연준 의장 · 2026.9.16 기자회견", "연준 FOMC 기자회견 2026-09-16(공식 영상)", "[3장] 원음① 기준 미충족"))
sc.append(S(["il_L261105g_cin_tradingfloor", "il_L261114s_korea_cleanroom", "il_L261113a3_s27_korea_fab"],
    ["금리가 오르면 주식은 왜 흔들릴까요. 앞으로 벌 돈의 지금 가치가 줄어들기 때문입니다.",
     "먼 미래의 이익으로 평가받는 AI 주식이 먼저 반응합니다.",
     "그리고 코스피는 시가총액의 절반 이상이 반도체입니다."],
    [P("절반 이상", "코스피에서 반도체가 차지하는 비중", line=2, at=0.3)],
    "신한투자증권 2026-12-01(금융소비자뉴스)", "[3장] 금리와 AI 주식", **CL))
sc.append(S([V(W28, 20, 11)], ["10월, 물가를 언제까지 잡을 거냐는 질문에 워시 의장의 답은 이랬습니다."], [], "연준 2026-10-28", "[3장] 원음 앞"))
sc.append(SOT("why", "ws_fomc1028_why.mp4", 43.6, 18.4, [],
    "케빈 워시", "연준 의장 · 2026.10.28 기자회견", "연준 FOMC 기자회견 2026-10-28(공식 영상)", "[3장] 원음② 날짜의 문제가 아니다"))
sc.append(S(["il_L261107s_calendar_flip", "il_L261113g2_fed_winter", V(W28, 60, 9)],
    ["같은 10일, 한국에서는 선물과 옵션 만기가 겹칩니다. 미국 소비자물가도 그날 나옵니다.",
     "봐야 할 건 금리 숫자보다 그다음입니다.",
     "내년에 몇 번 더 올리겠다고 하는가. 시장은 거기에 반응합니다."],
    [], "반론보도닷컴 2026-12-01 · 와이드경제 2026-12-01", "[3장] [R3] 숫자보다 그다음", **CL))
sc.append(S([V("fh_powell_jh22_b", 60, 8)], ["2022년, 당시 연준 의장은 금리 인상의 대가를 이렇게 말했습니다."], [], "캔자스시티 연준 2022-08-26", "[3장] 원음 앞"))
sc.append(SOT("powell22", "fh_powell_jh22_a.mp4", 95.8, 18.0, [],
    "제롬 파월", "당시 연준 의장 · 잭슨홀 2022.8.26", "캔자스시티 연준 잭슨홀 심포지엄 2022-08-26(공식 영상)", "[3장] 원음③ 고통"))

# ───────── 4장 12월 15일 ─────────
sc.append(S(["il_L261110a_midnight_phones"],
    ["금리만 넘기면 될 것 같습니다. 그런데 12월에는 더 낯선 변수가 하나 남아 있습니다."],
    [], "", "[3장] [가짜 결말] 금리만 넘기면"))
sc.append(PRES("pres4_a_front_nc.mp4", "두 번째로 큰 날짜는 15일입니다. 주인공은 앤트로픽입니다.", "[진행자②] 앤트로픽"))
sc.append(CH(S(["ai_amodei_steeple2_169", "il_L261110a_server_aisle", "commons_datacenter_1", "il_L261113a3_s29_wallstreet"],
    ["앤트로픽은 11월 19일 나스닥에 상장했습니다.",
     "813억 달러를 모은, 역사상 가장 큰 기업공개였습니다.",
     "공모가는 83달러. 첫날 115달러까지 올랐다가 공모가 아래로 내려갔고,",
     "11월 30일에는 하루에 16% 올라 106달러로 마감했습니다."],
    [P("813억 달러", "역대 최대 기업공개", line=1, at=0.0)],
    "CNBC·로이터(2026-11-19) · 야후 파이낸스 2026-11-30", "[4장] 사상 최대 IPO", **CL), "12월 15일, 풀리는 주식"))
sc.append(FX("unlock", "vs2", {"hl_style": "spot", "kicker": "앤트로픽 · 팔 수 있게 되는 주식(최대)", "title": "매도 제한이 풀린다", "items": [
        {"k": "12월 15일", "big": "3억 300만", "unit": "주", "sub": "공모 주식의 약 31%", "bs": 84},
        {"k": "내년 2월 2일까지", "big": "13억 1,200만", "unit": "주", "sub": "공모 주식 9억 8,000만 주보다 많다", "bs": 84, "color": "red", "hi": True}]},
    ["그런데 지금 시장에서 거래되는 앤트로픽 주식은 전체의 일부입니다.",
     "12월 15일, 최대 3억 300만 주의 매도 제한이 풀립니다.",
     "내년 2월 2일까지 네 번에 걸쳐 최대 13억 1,200만 주. 공모로 판 주식보다 많습니다."],
    "앤트로픽 최종 투자설명서(한화투자증권 정리 · 경제타임스 2026-11-20)", "[4장] 풀리는 물량",
    hl=[("12월 15일, 최대", 0), ("내년 2월 2일", 1)]))
sc.append(S(["commons_datacenter_2", "ai_p1117_amodei_arms_smile", "il_L261113a3_s24_datacenter"],
    ["풀린다고 다 파는 건 아닙니다. 팔 수 있게 된다는 뜻입니다.",
     "앤트로픽도 이 물량이 주가에 미칠 영향은 예측할 수 없다고 적었습니다.",
     "다만 팔 수 있는 주식이 늘어나는 건 정해진 일정입니다."],
    [], "앤트로픽 최종 투자설명서 2026-11-18(토큰포스트)", "[4장] 예측할 수 없다", **CL))
sc.append(S(["commons_datacenter_3", "il_L261109p_dots_city", "commons_datacenter_4"],
    ["해제는 한 번으로 끝나지 않습니다. 내년 11월까지 스물세 번에 걸쳐 풀립니다.",
     "대상 주식은 모두 155억 주 안팎입니다.",
     "증권가에서는 지수 편입으로 들어오던 매수가 끝난 뒤를 조심하라는 의견이 나옵니다."],
    [P("23차례 · 약 155억 주", "2027년 11월까지 매도 제한 해제", line=1, at=0.0)],
    "앤트로픽 최종 투자설명서(위키트리 2026-11-25) · 한화투자증권(경제타임스 2026-11-20)", "[4장] 스물세 번", **CL))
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
sc.append(CH(S(["il_L261107s_empty_city_2020", "il_L261114s_calendar_desk", "il_L261116p_calendar_cash"],
    ["나스닥이 8% 빠질 때 코스피는 46% 빠졌습니다.",
     "외국인은 11월까지 7개월 연속 순매도였습니다.",
     "그 외국인이 이번 3거래일 동안 4조 6,000억 원 넘게 샀습니다."],
    [P("7개월 연속", "외국인 코스피 순매도", line=1, at=0.2)],
    "한국거래소(서울신문 2026-11-29 · 영남경제 2026-12-01)", "[5장] [콜백] 46%", **CL), "왜 한국이 더 흔들리나"))
sc.append(S(["il_L261117n_calendar_cash", "il_L261108p_sales_office", "il_L261110a_office_exit"],
    ["그런데 11월 30일, 외국인은 주식을 사면서",
     "코스피200 선물은 1조 2,840억 원 규모로 팔았습니다.",
     "여기서부터는 밸류노트의 해석입니다. 내릴 때를 함께 대비한 것으로 볼 수 있습니다."],
    [P("-1조 2,840억 원", "11월 30일 외국인 코스피200 선물", line=1, at=0.2)],
    "한국거래소(한국면세뉴스 2026-12-01)", "[5장] 현물은 사고 선물은 팔았다 · 해석 분리", **CL))
sc.append(S(["commons_seouldept_1", "il_L261107m_subway_phone", "il_L261108p_analyst_desk"],
    ["왜 한국이 더 흔들릴까요.",
     "지수의 절반이 반도체이고, 그 반도체 주가는 미국 AI 주식을 따라 움직이기 때문입니다.",
     "코스피200 변동성지수는 과거의 세 배 수준에 머물러 있습니다."],
    [P("과거의 3배", "코스피200 변동성지수", line=2, at=0.3)],
    "신한투자증권 2026-12-01(금융소비자뉴스)", "[5장] 반도체 쏠림 · 변동성", **CL))
sc.append(S(["il_L261119u_red_board", "il_L261119u_trader_calm"],
    ["증권사들이 내놓은 12월 코스피 범위는, KB증권 기준 4,300에서 6,200입니다.",
     "위아래 폭이 1,900포인트입니다. 그만큼 변동성을 크게 본다는 뜻입니다."],
    [P("4,300 ~ 6,200", "KB증권 12월 코스피 예상 범위", line=0, at=0.8)],
    "재경일보 2026-12-01", "[5장] 1,900포인트", **CL))

# ───────── 결말 ─────────
sc.append(CH(FX("watch4", "docs", {"kicker": "2026년 12월 · 한국 시간", "title": "꼭 볼 것 네 가지", "cols": 2, "cw": 780, "ch": 140, "y0": 290, "compact": True, "fs": 2.0, "docs": [
        {"tag": "4일 0시", "title": "젠슨 황 청문회", "date": "수출 통제 발언"},
        {"tag": "10일 새벽 4시", "title": "미국 금리 결정", "date": "내년에 몇 번 더 올리나"},
        {"tag": "15일", "title": "앤트로픽 3억 300만 주", "date": "풀린 뒤 주가가 버티나"},
        {"tag": "날짜 미정", "title": "증안펀드가 사는 날", "date": "그날 외국인은 사나 파나"}]},
    ["정리합니다. 12월에 꼭 볼 것 네 가지입니다.",
     "첫째, 4일 젠슨 황 청문회.",
     "둘째, 10일 새벽 연준. 금리보다 내년 계획을 보십시오.",
     "셋째, 15일 앤트로픽. 물량이 풀린 뒤에도 주가가 버티는지.",
     "넷째, 증안펀드가 실제로 주식을 사는 날입니다. 그날 외국인이 사는지 파는지를 보십시오."],
    "인베스팅닷컴 2026-11-30 · 연준 일정 · 앤트로픽 최종 투자설명서", "[볼 것] 네 가지",
    at=[("첫째", 0), ("둘째", 1), ("셋째", 2), ("넷째", 3)], at_scale=0.9), "꼭 볼 것 네 가지"))
sc.append(S(["il_L261116p_blue_board", "il_L261118a_storm_city"],
    ["3일에 11% 오른 시장은, 3일에 11% 내릴 수도 있는 시장입니다.",
     "반등을 의심하라는 말이 아닙니다. 날짜를 알고 들어가라는 말입니다."],
    [], "", "[마무리] [북엔드] [콜백] 3일 11%", **CL))
sc.append(S(["il_L261119t_kr_investor_night"], ["여러분은 이 반등, 어떻게 보십니까. 생각을 댓글로 남겨 주세요."], [], "", "[마무리] 질문"))
sc.append(S(["il_L261123s_fed_dawn"],
    ["여러분의 구독, 좋아요, 댓글은 영상 제작에 큰 힘이 됩니다."], [], "", "[마무리] 구독"))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

ph = [c["lib"] for x in sc for c in x["v"].get("cuts", []) if str(c["lib"]).startswith(("il_", "ai_", "commons_"))]
dups = sorted({l for l in ph if ph.count(l) > 1})
if dups: raise SystemExit(f"같은 사진 두 번: {dups}")
for _i, _s in enumerate(sc):
    _k = [(b.get("kind"), b.get("line", 0), b.get("at", 0)) for b in (_s.get("sketch") or []) if b.get("kind") in ("punch", "lower", "quote", "steps", "tl", "stamp")]
    _lines = [l for _, l, _ in _k]
    if len(_lines) != len(set(_lines)): raise SystemExit(f"겹침: 장면 {_i} 같은 줄에 강조 2개 {_k}")

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "코스피 반등 믿어도 되나 | 12월 10일 금리, 12월 15일 앤트로픽 13억 주… 꼭 볼 날짜 4가지"
spec.update({
 "id": "L261202-kospi-dec", "company": "KOSPI", "no_data": True, "series": "", "plan": "P261202-kospi-dec",
 "scheduled_at": "2026-12-02T18:00:00+09:00", "manual": True, "qa_rev": 2,
 "opening": "코스피 하루 6%·3거래일 11% 반등 → 뉴스는 증안펀드 덕분이라 했다 → 그런데 날짜 세 개가 남았다(12/4·12/10·12/15)",
 "hook_type": "큰 숫자 + 남은 날짜 예고",
 "endscreen_target": "L261205-warsh", "endscreen_also": "L261204-rate",
 "title": TITLE,
 "doc_title": "반등 앞의 날짜들",
 "title_en": "Can you trust the KOSPI rebound? Dec 10 Fed decision, Dec 15 Anthropic lock-up, and four dates to watch",
 "description_head": "코스피가 3거래일 만에 11% 반등했습니다. 증안펀드가 돈을 걷기 시작했고 외국인이 돌아왔습니다. 그런데 이 반등 앞에는 날짜가 남아 있습니다. 12월 4일 젠슨 황 청문회, 12월 10일 새벽 4시 미국 연준의 금리 결정, 12월 15일 역대 최대 기업공개 앤트로픽의 매도 제한 해제(최대 3억 300만 주, 내년 2월 2일까지 최대 13억 1,200만 주)입니다.\n증안펀드가 실제로 무엇을 했는지, 11월 30일에 누가 사고 누가 팔았는지, 왜 미국 일정에 한국 증시가 더 크게 흔들리는지, 그리고 12월에 꼭 봐야 할 네 가지를 정리했습니다.\n\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 일부 장면은 AI로 생성한 이미지입니다. 숫자 기준 2026년 12월 1일. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "description_en": "KOSPI rebounded 11% in three sessions as Korea's stock stabilization fund began collecting capital and foreign buyers returned. But December still holds the Jensen Huang Senate hearing, the Dec 9 FOMC decision and the first Anthropic lock-up release on Dec 15. Some stills are AI-generated. Not investment advice.",
 "pinned_comment": "이 반등, 믿어도 될까요? 여러분이 가장 걱정하는 날짜는 언제인가요?\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 원음: 연준 FOMC 기자회견 2026.9·10, 잭슨홀 2022. 숫자 기준 2026년 12월 1일. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["이 반등이 무엇으로 올랐나", "12월에 남은 날짜", "꼭 볼 것 네 가지"],
 "viewer_question": "코스피 반등을 믿어도 되나, 12월에 무엇을 조심해야 하나",
 "tags": ["코스피", "코스피 전망", "증안펀드", "12월 증시", "FOMC", "금리 인상", "앤트로픽", "보호예수", "젠슨 황", "외국인 순매수", "삼성전자", "SK하이닉스"],
 "search_keywords": ["코스피 전망", "증안펀드", "12월 FOMC", "앤트로픽 보호예수", "코스피 반등"],
 "sources": ["한국거래소 수급·지수(파이낸셜뉴스 2026-11-30, 한국면세뉴스·영남경제·재경일보 2026-12-01, 서울신문 2026-11-29)", "금융위원회 금융권 시장안정 긴급 점검회의 2026-11-30(매일일보·테크M)", "스마트비즈 2026-12-01", "비즈워치 2022-07-14·2026-11-30", "세이프머니·공감신문 2026-12-01", "인베스팅닷컴 2026-11-30", "와이드경제·반론보도닷컴·금융소비자뉴스 2026-12-01", "연준 FOMC 기자회견 2026-09-16·10-28", "캔자스시티 연준 잭슨홀 2022-08-26", "앤트로픽 최종 투자설명서 2026-11-18(경제타임스 2026-11-20, 토큰포스트)", "CNBC·로이터 2026-11-19", "야후 파이낸스 2026-11-30", "테크크런치·악시오스·마켓워치 2026-11-30"],
 "format_note": "2026-12-02 01:33 대표 '증안펀드만 얘기하지 말고, 남은 변동성 이벤트(금리 인상·앤트로픽 대규모 물량) 위주로 조심하라는 내용' — 원음 자막만, 진행자 컷 2회, 해석 분리, 매수·매도 권유 없음",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 워시 편에서 받아쓰기로 확정한 구간 재사용.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb": {"photo": "il_L261107m_kospi_board_red.jpeg", "focus_x": 0.6, "l1": "코스피 11% 반등", "l2": "믿어도 되나", "pos": "left"},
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
