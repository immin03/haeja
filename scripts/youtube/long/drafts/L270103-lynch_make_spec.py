import json, os, subprocess
# 피터 린치 일대기 — 캐디 소년 → 마젤란 13년(연 29.2%) → 1987년 아일랜드 → 46세 은퇴 → 2025년 "AI 주식 0주"
# 대표 2026-12-29 "투자 거장 인물편" → "인지도 있는 사람 먼저, 피터 린치" → 2027-01-02 10:53 "너 생각에 최적의 형태로 기획하고 렌더링까지"
# 기획: 프로젝트 문서 claude/youtube/drafts/P270103-lynch-plan.md
# 원칙: 매수·매도 권유 없음 · 큰따옴표는 실제 발언에만 · 실제 영상 + 한국어 자막 · 화면은 기존 호흡(3D 세트 없음, 대표 1/2) · 확인 안 된 숫자는 쓰지 않음
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L270103-lynch'; TAG = 'L270103p'
OUT = HJ + '/scripts/youtube/long/' + os.environ.get('SPEC_DIR', 'staging') + f'/{ID}.json'
GL = HJ + f'/scripts/youtube/long/globe/cfg_{TAG}/'
os.makedirs(GL, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
PENDING = set()
RATE = 6.1 * 1.03

def P_(stem):
    if not stem.startswith(('il_', 'commons_')): stem = f'il_{TAG}_' + stem
    for ext in ('.jpeg', '.png', '.jpg'):
        if os.path.exists(LIB + stem + ext): return stem + ext
    if os.environ.get('DRAFT'): PENDING.add(stem); return stem + '.jpeg'
    raise SystemExit('missing photo ' + stem)
def V(name, start, dur=6):   # 인터뷰·강연 화면(소리 없이)
    out = f"{name}__{int(start)}_{int(dur)}.mp4"
    if not os.path.exists(LIB + out):
        if not os.path.exists(LIB + name + ".mp4"):
            assert os.environ.get('DRAFT'), name; PENDING.add(out); return out
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", LIB + name + ".mp4", "-t", str(dur), "-an",
                        "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", LIB + out], check=True)
    return out
def S(cuts, lines, sketch=None, src="", note="", **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": P_(c) if not c.endswith('.mp4') else c} for c in cuts], "wash_amt": 0.85, "cine": True, "doc_cine": True}
    v.update(kw.pop('v', {}))
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw); return d
def CH(scene, chapter): scene["chapter"] = chapter; return scene
def HOLD(scene, sec=1.0):
    scene["pause_after"] = dict(scene.get("pause_after") or {}, **{str(len(scene["lines"]) - 1): sec}); return scene
def P(t, line=0, at=0.4, color="red"): return {"kind": "punch", "text": t, "sub": "", "line": line, "at": at, "color": color, "hold": 2.6}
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
def I_(k, big, unit="", color=None, bs=96):   # 숫자와 단위는 big 한 덩어리
    d = {"k": k, "big": big, "unit": unit, "bs": bs}
    if color: d["color"] = color
    return d

SRC_REC = "위키백과 Peter Lynch · Fidelity Magellan Fund(1977~1990 연평균 29.2%, 자산 1,800만 달러 → 140억 달러) · 타임 1990-04(자산 133억 달러, 세계 최대 펀드, 46세 퇴임) · PBS 프런트라인 인터뷰(13년간 2,700% 이상)"
SRC_BIO = "PBS 프런트라인 피터 린치 인터뷰 · 위키백과 Peter Lynch(1944-01-19 뉴턴 출생, 보스턴 칼리지 1965, 와튼 MBA 1968, 육군 1967~1969) · 더 컴파운드 2025-10-03 인터뷰(캐디·인턴 지원자 75명 중 3명·한국 복무는 본인 회고)"
SRC_CMP = "더 컴파운드(The Compound and Friends) 2025-10-03 피터 린치 인터뷰 youtu.be/YIlurDigZcY"
SRC_94 = "피터 린치 1994년 내셔널 프레스 클럽 강연 youtu.be/2GqVXPtx9Rw"
KRW = "원화 환산은 1달러 1,320원 안팎 기준의 어림값"
SRC_87 = KRW + " · 타임 1987-11(2거래일 동안 마젤란 자산 107억 달러 → 77억 달러, -28%, 아일랜드 킬라니 골프장) · 크리스천 사이언스 모니터 1987-12-08 · 다우지수 1987-10-19 -22.6%(508포인트), 1987년 연간 +2%"
SRC_PICK = "와튼 매거진(아내가 산 레그스 스타킹 → 헤인스, 마젤란 최대 보유 종목) · 위키백과 Peter Lynch(던킨도너츠: 보스턴 매장이 늘 붐비는 것을 보고 조사) · " + SRC_94 + "(던킨도너츠로 10~15배)"

# ───────── 실제 영상 + 한국어 자막 ─────────
_sp = os.path.join(HERE, f'{ID}_sots.json')
SOTS = json.load(open(_sp)) if os.path.exists(_sp) else {}
WHO = {"cmp": ("피터 린치", "전 마젤란 펀드 매니저 · 2025년 10월 인터뷰", SRC_CMP), "l94": ("피터 린치", "1994년 내셔널 프레스 클럽 강연", SRC_94)}
def SOT(key, who, note):
    c = SOTS.get(key)
    if not c:
        assert os.environ.get('DRAFT'), 'SOT 없음 ' + key
        return {"v": {"type": "media", "cuts": []}, "lines": ["(원음 " + key + ")" * 1], "sketch": [], "note": note, "_sot_stub": True}
    clip = c['clip']; assert os.path.exists(LIB + clip), clip
    n, sub, src = WHO[who]
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip, "start": 0}], "wash_amt": 0.85, "cine": True, "doc_cine": True, "news_scale": 0.66},
            "sketch_add": [], "asof": False, "src": src, "sketch": [{"kind": "lower", "text": n, "sub": sub, "line": 0, "at": 0.3}],
            "lines": c['lines'], "note": note, "news": True, "sot": {"clip": clip, "start": 0, "dur": c['dur'], "rms": 0.085, "at": c['at']}}

sc = []
def add(s):
    if s is not None: sc.append(s)

# ───────── 훅 (45초 안) ─────────
add(S(["c5_studio", "c5_chip"], ["2025년 10월, 81세의 투자자가 한 인터뷰에서 AI 주식을 얼마나 갖고 있느냐는 질문을 받았습니다. 피터 린치입니다."], [], SRC_CMP, "[훅0] 누가·어디서 한 말인지 먼저"))
add(SOT("ai", "cmp", "[훅] 원음 ① AI 주식 0주"))
_l = ["이 사람은 13년 동안 펀드를 운용하며 해마다 평균 29.2%를 벌었습니다. 1977년에 맡긴 1억원이 1990년에는 28억원이 됐다는 뜻입니다."]
add(FX("rec", "vs2", V4("마젤란 펀드 · 1977년 ~ 1990년", "13년 동안 연평균 29.2%",
    [I_("1977년에 맡긴 돈", "1억원", bs=92), I_("1990년", "28억원", "28배", "pink", 92)],
    "1,000달러 → 28,000달러를 같은 비율로 옮긴 값"), _l, SRC_REC, "[훅] 기록", hl=[("1977년에 맡긴", 0), ("1990년에는", 1)], secs=round(lsec(_l[0]) + 4)))
add(S(["hk_empty_desk", "hk_revolving"], ["그런데 그는 펀드가 세계에서 가장 커졌을 때, 46세의 나이로 스스로 자리에서 내려왔습니다. 왜였을까요?"], [P("46세 · 정점에서 은퇴", line=0, at=0.5)], SRC_REC, "[훅] 수수께끼"))
add(S(["hk_fund_office", "hk_pad_phone"],
    ["골프장 캐디였던 소년이 어떻게 이런 기록을 만들었는지, 왜 정점에서 그만뒀는지,",
     "그리고 왜 지금 AI 주식을 1주도 갖고 있지 않은지 보여 드리겠습니다."], [], "", "[약속] 기록의 방법 · 은퇴 이유 · AI 0주의 이유 (답은 가림)"))
add({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": P_("hk_boston_dusk")}], "wash_amt": 0.85, "cine": True, "ident": True},
     "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장 캐디 소년 ─────────
add(CH(S(["c1_newton_house", "c1_hospital", "c1_mother_work", "c1_caddie_boy"],
    ["피터 린치는 1944년 미국 보스턴 근처 뉴턴에서 태어났습니다. 아버지는 대학에서 수학을 가르쳤습니다.",
     "그가 7살 때 아버지가 뇌암 진단을 받았고, 그가 10살 때 세상을 떠났습니다.",
     "어머니가 일을 시작했고, 그도 11살부터 골프장에서 캐디로 일했습니다."],
    [P("11살 · 골프장 캐디", line=2, at=0.5, color="gold")], SRC_BIO, "[1장] 아버지의 죽음과 캐디"), "캐디 소년"))
add(S(["c1_paperboy", "c1_clubhouse", "c1_golfers2", "c1_newspaper"],
    ["친구들이 새벽 신문 배달로 일주일 동안 버는 것보다 캐디가 더 많이 벌었다고 그는 말합니다.",
     "그 골프장의 손님은 보스턴의 기업인과 투자자였습니다. 소년은 골프 가방을 메고 걸으면서 그들이 주고받는 주식 이야기를 들었습니다.",
     "피터 린치는 그때를 이렇게 기억합니다."], [], SRC_BIO, "[1장] 골프장에서 들은 주식 이야기"))
add(SOT("caddy1", "cmp", "[1장] 원음 ② 손님들의 주식을 찾아봤다"))
add(S(["c1_campus", "c1_cargo_plane"],
    ["대학 2학년이던 1963년, 그는 모은 돈으로 항공 화물 회사 플라잉 타이거 주식을 1주에 7달러에 샀습니다.",
     "주가는 몇 배로 올랐고, 그 돈은 대학원 학비가 됐습니다."], [], SRC_BIO + " · 플라잉 타이거 매수가 7달러는 본인 회고(자료에 따라 8달러)", "[1장] 첫 주식"))
add(S(["c1_office2", "c1_waiting", "c1_army_kit", "c1_korea"],
    ["캐디로 모시던 손님 가운데에는 자산운용사 피델리티의 사장도 있었습니다. 1966년 여름, 그는 피델리티의 인턴이 됩니다. 그의 기억으로는 3명을 뽑는 자리에 75명이 지원했습니다.",
     "대학원을 마친 뒤에는 2년 동안 육군 장교로 복무했습니다. 근무지 가운데 한 곳이 한국이었습니다."],
    [P("1967 ~ 1969년 · 한국에서 군 복무", line=1, at=0.6, color="gold")], SRC_BIO, "[1장] 인턴 · 한국 복무"))
add(SOT("caddy2", "cmp", "[1장] 원음 ③ 모든 게 캐디 덕분"))

# ───────── 2장 마젤란 13년 ─────────
add(CH(S(["c1_return", "c1_intern_desk", "c2_boston_1977", "c2_small_fund", "c2_legal_pad", "c2_mall"],
    ["1969년 피델리티에 입사한 그는 8년 뒤인 1977년, 33살에 마젤란이라는 펀드를 맡습니다.",
     "규모는 1,800만 달러, 지금 환율로 약 240억원이었습니다. 회사 밖에서는 이름도 잘 모르는 작은 펀드였습니다.",
     "이 작은 펀드가 어떻게 세계에서 가장 큰 펀드가 됐을까요? 그의 방법은 단순했습니다. 자기가 이해할 수 있는 회사만 산다는 것입니다.",
     "그는 좋은 주식이 월스트리트보다 쇼핑몰과 일터에서 먼저 보인다고 믿었습니다."],
    [P("1977년 · 1,800만 달러(약 240억원)", line=1, at=0.4, color="gold")], SRC_REC + " · " + KRW + " · PBS 프런트라인 인터뷰", "[2장] [R1] 작은 펀드가 어떻게 세계 최대가 됐나 · 원칙"), "마젤란 펀드의 13년"))
add(S(["c2_hosiery", "c2_minivan", "c2_donuts", "c2_baseball"],
    ["아내 캐럴린이 슈퍼마켓에서 산 스타킹이 마음에 든다고 하자, 그는 그 스타킹을 만든 회사 헤인스를 조사했습니다. 헤인스는 그의 펀드에서 가장 큰 종목이 됩니다.",
     "던킨도너츠는 보스턴 매장이 늘 붐비는 것을 보고 조사했습니다. 그는 이 주식으로 10배 넘게 벌었다고 말했습니다.",
     "10배가 되는 주식을 그는 텐배거라고 불렀습니다. 야구에서 가져온 말입니다."],
    [P("텐배거 · 10배가 되는 주식", line=2, at=0.5, color="gold")], SRC_PICK, "[2장] 헤인스 · 던킨도너츠 · 텐배거"))
add(S(["c2_reports2", "c2_factory2", "c2_plane2", "c2_houses2"],
    ["눈으로 본 것만 믿지는 않았습니다. 마음에 드는 회사를 찾으면 재무제표를 읽었고, 회사를 직접 찾아갔습니다.",
     "그에게 가장 큰돈을 벌어 준 종목은 화려한 기술주가 아니라 주택금융회사 패니메이였습니다. 이 한 종목에서 5억 달러, 약 6,600억원을 벌었습니다."],
    [], SRC_PICK + " · 위키백과 Peter Lynch(『이기는 투자』: 마젤란에서 가장 많이 번 종목 패니메이 5억 달러) · " + KRW, "[2장] 조사 · 패니메이"))
add(S(["c2_podium"], ["1994년 내셔널 프레스 클럽 강연에서 그는 가장 중요한 원칙을 이렇게 말했습니다."], [], SRC_94, "[2장] 원음 소개"))
add(SOT("know1", "l94", "[2장] 원음 ④ 가진 것을 알아라"))
add(SOT("know2", "l94", "[2장] 원음 ⑤ 10살 아이에게 2분"))
_l = ["13년 뒤 마젤란 펀드는 1,800만 달러에서 140억 달러가 됩니다. 약 18조원입니다.",
      "세계에서 가장 큰 주식형 펀드였고, 가입자는 100만 명을 넘었습니다."]
add(FX("size", "vs2", V4("마젤란 펀드 자산 · 1977년 → 1990년", "13년 만에 약 780배",
    [I_("1977년", "1,800만 달러", "약 240억원", bs=72), I_("1990년", "140억 달러", "약 18조원", "pink", 72)],
    "원화는 1달러 1,320원 안팎 기준 어림값 · 새로 들어온 가입자의 돈이 포함된 규모입니다"), _l, SRC_REC + " · " + KRW, "[2장] 펀드 규모(코드 그래픽) — 약속 ①의 답", hl=[("1,800만 달러에서", 0), ("140억 달러가", 1)]))

# ───────── 3장 1987년 아일랜드 ─────────
add(CH(S(["c3_airport", "c3_ireland", "c3_floor3", "c3_trader_head"],
    ["그런 그에게도 최악의 날이 있었습니다. 1987년 10월, 그는 아내와 아일랜드로 골프 여행을 떠났습니다.",
     "10월 19일 월요일, 미국 다우지수가 하루에 22.6% 떨어집니다. 지금까지도 깨지지 않은 하루 최대 하락률입니다.",
     "그는 이 날을 강연에서 이렇게 돌아봤습니다."],
    [P("1987년 10월 19일 · 다우 -22.6%", line=1, at=0.5)], SRC_87, "[3장] [R2] 최악의 날 · 검은 월요일 → 원음 소개"), "1987년 아일랜드의 골프장"))
add(SOT("y87a", "l94", "[3장] 원음 ⑥ 120억 달러 → 80억 달러"))
_l = ["당시 타임지의 집계로는 107억 달러에서 77억 달러였습니다. 2거래일 만에 28%, 지금 환율로 약 4조원이 사라졌습니다."]
add(FX("crash", "vs2", V4("마젤란 펀드 자산 · 1987년 10월 · 타임 집계", "2거래일 만에 -28%",
    [I_("여행 전", "107억 달러", bs=84), I_("2거래일 뒤", "77억 달러", "-30억 달러 · 약 4조원", "pink", 84)],
    "타임 1987년 11월 보도 기준 · 본인은 강연에서 120억 → 80억 달러로 기억"), _l, SRC_87, "[3장] 이틀의 손실(코드 그래픽)", hl=[("107억 달러에서", 0), ("77억 달러였습니다", 1)], secs=round(lsec(_l[0]) + 4)))
add(SOT("y87b", "l94", "[3장] 원음 ⑦ 6번 홀"))
add(S(["c3_sixth_hole", "c3_hotel_phone", "c3_plane_home"],
    ["펀드의 4분의 1이 넘게 사라지는 동안 매니저는 골프장에 있었던 셈입니다. 그는 여행을 중단하고 돌아왔습니다.",
     "이 일로 그의 방법이 틀렸다고 봐야 할까요? 그가 꺼낸 결론은 공포가 아니라 숫자였습니다."], [], SRC_87, "[3장] [가짜 결말] 공포가 아니라 숫자"))
_l = ["그가 세어 본 미국 증시의 93년입니다. 10% 넘게 떨어진 적이 50번 있었습니다. 2년에 1번입니다.",
      "25% 넘게 떨어진 적은 15번, 6년에 1번이었습니다."]
add(FX("hist", "vs2", V4("미국 증시 93년 · 피터 린치 1994년 강연", "하락은 예외가 아니라 일정",
    [I_("10% 넘는 하락", "50번", "2년에 1번", bs=92), I_("25% 넘는 하락", "15번", "6년에 1번", "pink", 92)],
    "1994년 강연 시점까지의 집계"), _l, SRC_94, "[3장] 하락의 빈도(코드 그래픽)", hl=[("10% 넘게", 0), ("25% 넘게", 1)]))
add(SOT("corr", "l94", "[3장] 원음 ⑧ 준비가 안 됐다면"))
add(S(["c3_calendar", "c3_newsstand2", "c3_clearing"],
    ["하락은 예외가 아니라 일정에 가깝다는 뜻입니다.",
     "그는 이런 말도 남겼습니다. 하락을 피하려다 잃은 돈이, 하락 자체로 잃은 돈보다 훨씬 많다는 것입니다.",
     "실제로 다우지수는 1987년 한 해를 2% 오른 채로 마쳤습니다."], [], SRC_94 + " · " + SRC_87 + " · 위키백과 Peter Lynch(조정을 대비하다 잃은 돈이 조정으로 잃은 돈보다 많다)", "[3장] 하락은 일정"))

# ───────── 4장 46세의 결정 ─────────
add(CH(S(["c4_tower_1990", "c4_mailroom", "c4_box_leave"],
    ["1990년 봄, 마젤란은 세계 최대의 펀드였습니다. 그런데 5월 31일, 그는 펀드를 떠납니다. 46세였습니다.",
     "가장 높은 자리를 왜 스스로 내려놨을까요? 35년 뒤 그는 그 이유를 이렇게 설명했습니다."],
    [P("1990년 5월 31일 · 46세 은퇴", line=0, at=0.8)], SRC_REC + " · " + SRC_CMP, "[4장] [R3] 왜 내려놨나 → 원음 소개 [콜백] 훅의 수수께끼"), "46세의 결정"))
add(SOT("retire1", "cmp", "[4장] 원음 ⑨ 아버지가 46세에 돌아가셨다 — 약속 ②의 답"))
add(SOT("retire2", "cmp", "[4장] 원음 ⑩ 아내와 세 딸"))
add(S(["c4_saturday", "c4_crowd", "c4_letters2", "c4_home_phone"],
    ["아버지가 세상을 떠난 나이에, 그는 토요일에도 사무실에 있었던 겁니다.",
     "부담도 커져 있었습니다. 그의 표현으로는 미국인 100명 가운데 1명이 이 펀드에 돈을 넣고 있었습니다. 누군가에게는 아주 큰돈이었습니다."],
    [], SRC_CMP, "[4장] 100명 중 1명"))
add(S(["c4_daughters", "c4_bookshelf", "e_old_walk"],
    ["그는 돈을 더 버는 대신, 아버지가 갖지 못한 시간을 골랐습니다.",
     "이후에는 피델리티에 남아 젊은 분석가와 펀드매니저를 도왔습니다.",
     "은퇴 1년 전에 쓴 책은 한국에서 월가의 영웅이라는 제목으로 지금도 읽힙니다."], [], SRC_REC + " · " + SRC_CMP + " · 『One Up on Wall Street』(1989, 한국어판 『전설로 떠나는 월가의 영웅』)", "[4장] 시간을 골랐다"))

# ───────── 5장 AI 주식 0주 ─────────
add(CH(S(["c5_datacenter", "c5_red_desk", "c5_phone_chart"],
    ["그리고 2025년, 처음의 그 장면입니다. AI 주식이 시장을 끌고 가던 때에 그는 1주도 없다고 했습니다.",
     "AI가 거품이라고 한 건 아닙니다. 1999년과 닮았느냐는 질문에 그는 모르겠다고 답했습니다. 그가 든 이유는 다른 것이었습니다."],
    [P("AI 주식 0주", line=0, at=1.2)], SRC_CMP, "[5장] [콜백] 훅의 원음 · 거품이라 한 게 아니다"), "AI 주식 0주"))
add(SOT("lowtech", "cmp", "[5장] 원음 ⑪ 노란 메모지와 전화기"))
add(S(["c5_old_hands", "c5_investor_home"],
    ["마젤란 시절과 같은 이유입니다. 자기가 이해하지 못하는 회사는 사지 않는다는 것입니다.",
     "같은 자리에서 그는 이렇게 물었습니다."], [], SRC_CMP, "[5장] 이유 → 원음 소개 — 약속 ③의 답"))
add(SOT("toast", "cmp", "[5장] 원음 ⑫ 50% 떨어지면"))
add(S(["c5_half", "c5_child", "c5_timer", "e_list"],
    ["이 말은 AI 주식을 사지 말라는 뜻이 아닙니다.",
     "지금 갖고 있는 주식이 절반이 됐을 때, 왜 갖고 있는지 스스로 설명할 수 있느냐는 질문입니다.",
     "설명할 수 있다면 하락은 견딜 수 있는 일정이 됩니다. 설명할 수 없다면 공포가 됩니다."],
    [], SRC_CMP, "[5장] 보유자에게 남는 질문"))
add(S(["e_caddie_sunset", "e_fairway", "e_boston_morning", "e_notebook", "th_golf_bag"],
    ["캐디로 시작해 13년 동안 해마다 29%를 벌고, 46세에 스스로 내려온 사람. 82세가 된 지금도 그가 하는 말은 같습니다. 가진 것을 알라는 것입니다.",
     "여러분이 가진 주식 가운데, 10살 아이에게 2분 안에 설명할 수 있는 종목은 몇 개입니까? 댓글로 남겨 주세요.",
     "밸류노트는 숫자 뒤에 숨은 이야기를 같이 펼쳐 보는 곳입니다. 좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다."],
    [], SRC_REC + " · " + SRC_94, "[엔딩] [북엔드] 캐디 · 29% · 46세 + 질문"))
add({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
           "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
     "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
     "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

STUBS = [s for s in sc if s.get('_sot_stub')]
ph = [c["lib"] for x in sc for c in x["v"].get("cuts", [])]
dups = sorted({l for l in ph if ph.count(l) > 1}); assert not dups, dups

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261124-gold-3.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "피터 린치 일대기 | 13년 동안 연 29%, 46세에 정점에서 그만둔 이유"
spec.update({
 "id": ID, "company": "LYNCH", "no_data": True, "plan": "P270103-lynch",
 "scheduled_at": "2027-01-04T11:30:00+09:00", "manual": True,
 "opening": "81세 피터 린치의 원음(AI 주식 0주) → 13년 연 29.2%, 1억원이 28억원 → 46세 정점에서 은퇴 → 캐디 소년의 방법·은퇴 이유·AI 0주의 이유를 보여 드리겠다",
 "hook_type": "유명 투자자의 뜻밖의 발언(원음) + 기록 숫자 + 수수께끼 하나(정점에서 왜 그만뒀나)",
 "endscreen_target": "L261202-buffett", "endscreen_also": "L261126-son",
 "title": TITLE,
 "doc_title": "피터 린치 일대기",
 "title_en": "Peter Lynch: 29% a year for 13 years, and why he walked away at 46",
 "description_head": "피터 린치는 1977년부터 1990년까지 마젤란 펀드를 운용하며 연평균 29.2%를 기록했습니다. 1,800만 달러였던 펀드는 140억 달러가 됐습니다. 그리고 46세에 스스로 물러났습니다.\n골프장 캐디였던 소년이 어떻게 이 기록을 만들었는지, 1987년 폭락 때 무엇을 했는지, 왜 정점에서 그만뒀는지, 그리고 왜 지금 AI 주식을 1주도 갖고 있지 않은지를 본인의 말과 함께 정리했습니다.",
 "description_en": "Peter Lynch ran Fidelity's Magellan Fund from 1977 to 1990, averaging 29.2% a year, then retired at 46. From caddie to fund manager, the 1987 crash, why he left at the top, and why he owns zero AI stocks, in his own words. Not investment advice.",
 "pinned_comment": "여러분이 가진 주식 가운데, 10살 아이에게 2분 안에 설명할 수 있는 종목은 몇 개입니까?\n\n※ 인용은 피터 린치의 2025년 10월 인터뷰(The Compound and Friends)와 1994년 내셔널 프레스 클럽 강연의 실제 발언입니다.\n※ 원화 금액은 1달러 1,320원 안팎으로 어림한 값입니다. 매수·매도 권유가 아닙니다.\n\n밸류노트 👉 valuenote.co.kr",
 "hook_promises": ["캐디 소년이 기록을 만든 방법", "정점에서 그만둔 이유", "AI 주식을 1주도 갖지 않는 이유"],
 "hook_hide": ["아버지가 46세", "이해하지 못하는 회사"],
 "visual_review": {"photos_viewed": "2027-01-02 11:10~11:50 모음 시트 8장으로 85장 전부 확인. 글자가 깨져 나오거나 얼굴이 보이는 사진은 쓰지 않음(1차 7장 교체, 2차 6장 제외)", "line_map": "모든 장면 화면을 문장별로 직접 지정, 자동 채움 없음", "ai_person_ok": []},
 "viewer_question": "피터 린치는 어떤 사람이고, 그의 방법은 지금 AI 주식을 가진 나에게 무슨 의미인가",
 "tags": ["피터린치", "피터 린치", "마젤란펀드", "월가의 영웅", "가치투자", "투자 거장", "투자 대가", "AI 주식", "엔비디아", "주식 투자"],
 "search_keywords": ["피터 린치", "피터린치 일대기", "피터 린치 투자 철학", "마젤란 펀드", "월가의 영웅"],
 "sources": ["The Compound and Friends 2025-10-03 인터뷰", "1994년 내셔널 프레스 클럽 강연", "타임 1987-11 · 1990-04", "PBS 프런트라인 인터뷰", "와튼 매거진"],
 "format_note": "2027-01-02 대표: 투자 거장 인물편 1편(인지도 있는 인물 먼저) · 화면은 기존 방식(생성 실사 사진 + 코드 그래픽 + 실제 영상 자막), 3D 세트는 쓰지 않음 · 실제 영상 12곳(2025년 인터뷰 7 · 1994년 강연 5)",
 "voice_speed": 1.03, "orig_mode": "sot_test",
 "thumb_fixed": "금값 전망 2027 최종 틀(핑크 칩 + 작은 윗줄 + 큰 두 줄, 흰색 + 핑크) — drafts/L270103-lynch_thumbs.py",
 "thumb": {"photo": "th_L270103p_lynch.png", "focus_x": 0.5, "l1": "피터 린치", "l2": "46세에 은퇴한 이유", "pos": "left"},
 "ab_sets": [
  {"key": "a", "default": True, "title": TITLE, "file": "thumb_a.jpg", "type": "A 13년 연 29% / 피터 린치 / 46세에 은퇴한 이유"},
  {"key": "b", "title": TITLE, "file": "thumb_b.jpg", "type": "B 월가의 영웅 / 피터 린치 / AI 주식 0주"},
  {"key": "c", "title": TITLE, "file": "thumb_c.jpg", "type": "C 1억원 → 28억원 / 피터 린치 / 캐디 소년의 13년"}],
 "scenes": [s for s in sc if not s.get('_sot_stub')] if not os.environ.get('DRAFT') else sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
for _s in spec['scenes']:
    _v = _s.get('v') or {}; _cs = _v.get('cuts') or []
    _v.pop('cut_by_line', None) if _v.get('cut_by_line') is False else None
    if len(_cs) < 2 or _v.get('cut_by_line') or any(str(c.get('lib', '')).endswith('.mp4') for c in _cs): continue
    _sec = sum(lsec(l) for l in _s.get('lines', []))
    _d = round(max(2.5, _sec / len(_cs)), 2)
    for c in _cs[:-1]: c['d'] = _d
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(lsec(l) for s in sc if not s.get('_sot_stub') and not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_min', round(narr / 60, 2), 'sot_sec', sot, 'stubs', len(STUBS), 'pending', len(PENDING), sorted(PENDING)[:80])
bad = []
for _s in spec['scenes']:
    _cs = (_s.get('v') or {}).get('cuts') or []
    if not _cs or str(_cs[0].get('lib', '')).endswith('.mp4'): continue
    _sec = sum(lsec(l) for l in _s.get('lines', [])); per = _sec / len(_cs)
    if per > 7.0 or per < 3.5: bad.append((round(per, 1), len(_cs), _s['note'][:30]))
print('사진 한 장 길이 범위 밖:', bad)
