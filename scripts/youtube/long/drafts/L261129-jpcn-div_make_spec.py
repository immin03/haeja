import json, os, re
# 일본·중국 배당 편 (2026-11-29 대표: 한국인은 모르는 일본·중국 배당주 · 일본 강조 · 엔화 · 세금 · 가린 표를 한 줄씩 공개 · 쉬운 말 · 밸류노트 점수 언급 최소)
# 원고·숫자 근거: drafts/L261129-jpcn-div-script.md
HJ = os.environ.get('HJ', '/home/claude/haeja')
ID = 'L261129-jpcn-div'
OUT = HJ + '/scripts/youtube/long/specs/' + ID + '.json'
CLIPS_OUT = HJ + '/scripts/youtube/long/drafts/' + ID + '_clips.json'
PRE = 'pov_L261129j_fx_'
IL = 'il_L261129j_'
CL = {}

def c(_n, **p):
    CL[PRE + _n] = p; return PRE + _n + '.mp4'

def ph(name): return IL + name + ('.jpeg' if name in ('tokyo_towers', 'shanghai_river') else '.png')   # 강조 컷(Grok)은 jpeg, 장면 사진(Z-Image)은 png

def S(cuts, lines, src='', note='', sketch=None, **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": x} for x in cuts], "wash_amt": 0.85, "cine": False, "doc_cine": False}
    if len(cuts) > 1: assert len(cuts) == len(lines), (note, len(cuts), len(lines)); v["cut_by_line"] = True
    v.update(kw.pop('v', {}))
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw)
    fx = []   # 화면 움직임에 맞춘 효과음
    for i, x in enumerate(cuts):
        q = CL.get(x[:-4]); li = i if len(cuts) > 1 else 0
        if not q: continue
        k = q['k']; E = lambda at, kind: fx.append({"line": li, "at": round(at, 2), "k": kind})
        if k == 'lock':
            for n in q['notis']: E(n['t'], 'buzz'); E(n['t'] + .04, 'ping')
        elif k == 'bank': E(.9, 'chime')
        elif k == 'acct':
            for h in q.get('hits', [.9, 1.7, 2.4]): E(h, 'thud')
        elif k == 'duo':
            if q.get('ta', .3) >= 0: E(q.get('ta', .3), 'tick')
            if q.get('tb', 1.6) >= 0: E(q.get('tb', 1.6), 'thud')
            if q.get('ratio'): E(q.get('tr', 3.0), 'ping')
        elif k == 'dots':
            for j in range(q['lit']): E(q.get('t1', 1.6) + j * .12, 'tick')
        elif k == 'cards':
            for j in range(len(q.get('fresh', []))): E(q.get('ft', .3) + j * q.get('gap', 1.2), 'pop')
        elif k == 'shrink':
            if not q.get('hold') and not q.get('done'): E(q.get('t1', 1.8), 'thud')
        elif k == 'vs':
            for j in range(len(q.get('fresh', []))): E(.3 + j * q.get('gap', 1.4), 'tick')
        elif k == 'cal':
            if q.get('hi'): E(q.get('ht', 1.6), 'ping')
        elif k == 'board':
            fr = q.get('fresh'); fr = [] if fr is None else (fr if isinstance(fr, list) else [fr])
            for j in range(len(fr)): E(q.get('ft', 1.2) + j * q.get('gap', .9), 'ping')
        elif k == 'table':
            fr = q.get('fresh', q.get('vis', list(range(len(q['rows'])))))
            for j in range(len(fr)): E(.25 + j * q.get('gap', .12), 'tick')
        elif k == 'bars':
            fr = q.get('fresh', q.get('vis', list(range(len(q['items'])))))
            for j in range(len(fr)): E(.3 + j * q.get('gap', .35), 'tick')
    if fx: d["sfx"] = fx
    return d

def CH(scene, chapter): scene["chapter"] = chapter; return scene

SRC_DIV = '각 회사 결산 자료(2021년 3월~2026년 3월 결산, 2027년 3월 예상) · 분할 반영'
SRC_SCR = '밸류노트 배당 기록 조사 2026-11-29 (681곳 · 배당락일 기준 달력 연도)'
SRC_5 = '자체 계산: 2021-10-01 매수 · 2026-10-25 기준 · 원화 환산 · 세금 떼기 전'
SRC_FX = '원/100엔 환율 2021-11-30 · 2025-11-28 · 2026-11-26 종가'
SRC_TAX = '국세청·증권사 해외주식 세금 안내 (2026년 11월 기준 일반적인 경우)'
SO = lambda n: 'il_L261129s_' + n
H = ['회사', '배당률', '5년 배당', '주가 5년']
R = [['일본', '미쓰비시UFJ', '3.0%', '3.4배', '+431%'], ['일본', 'MS&AD', '3.2%', '3.1배', '+387%'], ['일본', '다이이치 라이프', '4.0%', '3.5배', '+212%'], ['일본', '덴소', '3.8%', '1.9배', '-7%'],
     ['중국', '초상은행', '4.7%', '1.6배', '-14%'], ['중국', '메이디그룹', '4.1%', '2.7배', '+37%'], ['중국', '이리실업', '4.2%', '1.7배', '-17%']]
BD = dict(k='board', title='기준 4개를 통과한 7곳', sub='681곳 가운데', head=H, rows=R, split=4)
V = dict(style='vn')
sc = []
# ───────── 훅 ─────────
sc.append(S([SO('older_hands.png'),
     c('acct', k='duo', dark=1, a=['5년 전 넣은 돈', 5, '5억 원'], b=['지금 주식 가치', 20, '20억 원'], ratio='5년 만에 [4배]'),
     c('duo0', k='duo', dark=1, a=['5년 전 배당', 167, '월 167만 원'], b=['지금 배당', 510, '월 510만 원'], ratio='주식은 그대로, 배당은 [3배]')],
    ["5년 전, 일본 은행 한 곳에 5억 원을 넣은 사람이 있다고 해 보겠습니다.", "그 5억 원은 지금 20억 원이 되어 있습니다.",
     "한 달에 167만 원꼴이던 배당은, 지금 510만 원꼴이 됐습니다."], SRC_5, "[훅] 5억 원 계산"))
sc.append(S([c('who', k='big', **V, pre='일본에서 가장 큰 은행', l1='이 은행의 이름', l2='[미쓰비시UFJ]', s2=104),
     ph('tokyo_towers'),
     c('n681', k='big', **V, pre='한국 · 미국 · 일본 · 중국', l1='대표 기업', l2='[681곳] 조사', s2=110)],
    ["이 은행은 일본에서 가장 큰 은행, 미쓰비시UFJ입니다.", "일본에는 이런 배당주가 또 있을까요? 한국 투자자는 잘 모르는 회사들입니다.",
     "오늘은 한국, 미국, 일본, 중국의 대표 기업 681곳을 숫자 4개로 걸렀습니다."], SRC_SCR, "[훅] 이름 공개"))
CNT = [['한국 171곳', '0곳'], ['미국 234곳', '0곳'], ['일본 106곳', '4곳'], ['중국·홍콩 170곳', '3곳']]
sc.append(S([c('board0', **BD),
     c('cnt', k='table', plain=1, title='기준 4개를 모두 통과한 회사', sub='나라별', rows=CNT, gap=.9, hi=[2, 3]),
     c('prom', k='cards', title='오늘 보실 내용', items=[['7곳의 배당 기록', '5년 동안 얼마나 늘었나'], ['엔화 환율', '지금 100엔 843원'], ['해외 배당 세금', '한국과 비교']], on=[0, 1, 2], fresh=[0, 1, 2], gap=1.3)],
    ["기준 4개를 모두 통과한 회사는 7곳뿐입니다.", "한국 171곳과 미국 234곳 가운데 통과한 회사는 한 곳도 없습니다.",
     "7곳의 배당 기록과 엔화 환율, 세금까지 차례로 보겠습니다."], SRC_SCR, "[훅] [약속] 가린 표"))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장: 기준 4개 ─────────
CR = [['10년 무삭감', '배당을 깎은 적 없음'], ['5년 배당 증가', '해마다 평균 10% 이상'], ['배당률', '3% 이상'], ['버는 돈', '5년 동안 증가']]
crit = lambda i: c('cr%d' % i, k='table', plain=1, title='좋은 배당주를 고르는 기준 4개', rows=CR, vis=list(range(i + 1)), fresh=[i], hi=[i])
sc.append(CH(S([crit(0), crit(1), crit(2), crit(3)],
    ["첫째, 최근 10년 동안 배당을 한 번도 깎지 않은 회사입니다.", "둘째, 최근 5년 동안 배당이 해마다 평균 10% 넘게 늘어난 회사입니다.",
     "셋째, 지금 배당률이 3% 이상인 회사입니다.", "넷째, 회사가 버는 돈도 같은 기간에 늘어난 회사입니다."], SRC_SCR, "[1장] 기준 4개"), "기준 4개"))
sc.append(S([c('y3', k='big', **V, pre='배당률 3%', l1='1억 원 투자', l2='1년 배당 [300만 원]', s2=92),
     'il_base_dividend_envelope.jpeg',
     c('kr0', k='big', **V, pre='한국 171곳', l1='대부분 탈락한 기준', l2='[10년 무삭감]', s2=104),
     SO('trading_desk.png')],
    ["배당률 3%는 1억 원을 넣으면 1년에 300만 원을 받는다는 뜻입니다.", "넷째 기준이 가장 중요합니다. 버는 돈이 줄면 배당은 오래가지 못합니다.",
     "한국 회사는 대부분 첫째 기준에서 탈락했습니다.", "한국 회사는 최근 10년 사이 배당을 한 번 이상 깎은 곳이 많았습니다."], SRC_SCR, "[1장] [R1] 한국은 왜 0곳"))

# ───────── 2장: 미쓰비시UFJ ─────────
DV = lambda nm, a, b, f, u='엔': [['2021년', a, f'{a:g}{u}'], ['2026년', b, f'{b:g}{u}'], ['예상', f, f'{f:g}{u}']]
def divs(key, nm, a, b, f):
    return (c(key + 'a', k='bars', title='한 주에 주는 배당', sub=nm + ' · 3월 결산 기준', items=DV(nm, a, b, f)[:2], hi=[1], gap=1.4),
            c(key + 'b', k='bars', title='한 주에 주는 배당', sub=nm + ' · 3월 결산 기준', items=DV(nm, a, b, f), vis=[0, 1, 2], fresh=[2], hi=[2]))
m1, m2 = divs('mu', '미쓰비시UFJ', 25, 86, 96)
sc.append(CH(S([c('board1', **BD, fresh=0, ft=1.0), m1, m2,
     c('mueps', k='bars', title='한 주가 벌어들인 이익', sub='미쓰비시UFJ · 3월 결산 기준', items=[['2021년', 60, '60엔'], ['2026년', 213, '213엔']], hi=[1], gap=1.4)],
    ["첫 번째 회사는 처음에 본 미쓰비시UFJ입니다.", "한 주에 주는 배당은 5년 전 25엔에서 86엔이 됐습니다.",
     "회사가 내놓은 올해 예상 배당은 96엔입니다.", "한 주가 벌어들인 이익도 60엔에서 213엔으로 늘었습니다."], SRC_DIV, "[2장] 미쓰비시UFJ 배당과 이익"), "일본 ① 미쓰비시UFJ"))
WHY = [['해외 사업 · 엔화 약세', '첫 번째 이유'], ['일본은행 금리 인상', '2024년부터']]
sc.append(S(['il_L261028j_th_port.jpeg',
     c('why2', k='cards', title='이익이 늘어난 이유', items=WHY, on=[0, 1], fresh=[0, 1], hi=[1], ft=.5, gap=1.4),
     ph('bank_hall'),
     c('h1', k='big', **V, pre='미쓰비시UFJ · 2026년 4월~9월', l1='상반기 순이익', l2='1년 전보다 [+26%]', s2=96),
     c('myld', k='big', **V, pre='미쓰비시UFJ', l1='5년 동안 주가 5배', l2='지금 배당률 [3%]', s2=96),
     c('mucum', k='big', **V, pre='5억 원을 넣은 사람이 5년 동안 받은 배당', l1='모두 더하면', l2='약 [1억 9,500만 원]', s2=92)],
    ["이익이 늘어난 첫 번째 이유는 해외 사업과 엔화 약세입니다.", "2024년부터는 일본은행의 금리 인상이 더해졌습니다.",
     "은행은 금리가 오르면 대출에서 남기는 돈이 커집니다.", "올해 상반기 순이익도 1년 전보다 26% 늘었습니다.",
     "다만 주가가 5년 동안 크게 올라, 지금 배당률은 3% 정도입니다.",
     "5억 원을 넣은 사람이 5년 동안 받은 배당을 모두 더하면 약 1억 9,500만 원입니다."], '미쓰비시UFJ 2027년 3월기 중간 결산 2026-11-13', "[2장] 이익이 늘어난 이유"))

# ───────── 3장: MS&AD ─────────
s1, s2_ = divs('ms', 'MS&AD', 52, 160, 170)
sc.append(CH(S([c('board2', **BD, open=[0], fresh=1, ft=1.0, dimOpen=1), ph('insurance_office'), s1, s2_],
    ["두 번째 회사는 한국에서 이름이 거의 알려지지 않은 MS&AD입니다.", "MS&AD는 일본 3대 손해보험 그룹 가운데 하나입니다.",
     "한 주에 주는 배당은 5년 전 52엔에서 160엔으로, 3배가 됐습니다.", "올해 예상 배당은 170엔이고, 배당률은 3.2%입니다."], SRC_DIV, "[3장] MS&AD"), "일본 ② MS&AD"))
MSW = [['보험료 인상', '본업에서 버는 돈 증가'], ['보유 주식 매각', '다른 회사 주식을 파는 중']]
sc.append(S(['il_L261111h_tokyo_contract.jpeg',
     c('msw2', k='cards', title='배당이 빠르게 늘어난 이유', items=MSW, on=[0, 1], fresh=[1], hi=[1], ft=1.0),
     'il_L261111h_dividend_env.jpeg'],
    ["배당이 빠르게 늘어난 이유는 2가지입니다. 첫째는 보험료 인상입니다.", "둘째로, MS&AD는 오래 들고 있던 다른 회사 주식을 팔기로 했습니다.",
     "MS&AD는 그 주식을 판 돈을 주주에게 배당으로 돌려주고 있습니다."], 'MS&AD 중기 경영 계획 2024-05 · 2026년 3월 결산 자료 2026-05', "[3장] 배당이 늘어난 이유"))
sc.append(S(['il_L261105g_cin_omaha.jpeg',
     ph('port_cargo'),
     c('bf1', k='big', **V, pre='버크셔 해서웨이 · 2026년 3월', l1='도쿄해상 지분 2.5%', l2='약 [18억 달러]', s2=104),
     'il_L261129s_boardroom.png',
     c('bf3', k='big', **V, pre='버크셔 해서웨이가 산 회사', l1='도쿄해상', l2='MS&AD는 [아님]', s2=96)],
    ["이 업종을 고른 유명한 투자자가 있습니다. 워렌 버핏입니다.", "버크셔 해서웨이는 2019년부터 일본 5대 종합상사 주식을 사 모았습니다.",
     "버크셔 해서웨이는 올해 3월, 일본 손해보험 1위 도쿄해상 지분도 샀습니다.", "MS&AD는 도쿄해상과 같은 업종의 경쟁 회사입니다.",
     "버크셔 해서웨이가 MS&AD를 산 것은 아닙니다. 업종이 같을 뿐입니다."], '버크셔 해서웨이·도쿄해상 발표 2026-03-23', "[3장] [R2] 워렌 버핏이 고른 업종"))

# ───────── 4장: 다이이치 라이프 · 덴소 ─────────
d1, d2 = divs('dl', '다이이치 라이프', 15.5, 54.5, 72)
sc.append(CH(S([c('board3', **BD, open=[0, 1], fresh=2, ft=1.0, dimOpen=1),
     'il_L261129j_salarymen_cross.png', d1, d2, 'il_base_won_wallet.jpeg',
     'il_L261114s_japan_office_2012.jpeg',
     c('dl4', k='big', **V, pre='다이이치 라이프 · 2026년 3월 결산', l1='약점', l2='순이익 [-5%]', s2=110)],
    ["세 번째 회사는 일본의 대형 생명보험 회사, 다이이치 라이프입니다.", "회사 이름은 올해 4월에 다이이치생명에서 다이이치 라이프로 바뀌었습니다.", "한 주에 주는 배당은 5년 전 약 16엔에서 약 55엔으로 늘었습니다.",
     "올해 예상 배당은 72엔이고, 배당률은 4%입니다.", "생명보험 회사는 고객이 맡긴 돈을 수십 년 동안 채권에 넣어 둡니다.",
     "그래서 금리가 오르면 생명보험 회사가 버는 돈도 늘어납니다.", "약점도 있습니다. 올해 3월 결산에서 순이익은 5% 줄었습니다."], SRC_DIV, "[4장] 다이이치 라이프"), "일본 ③ 다이이치 라이프 ④ 덴소"))
e1, e2 = divs('dn', '덴소', 35, 67, 74)
sc.append(S([c('board4', **BD, open=[0, 1, 2], fresh=3, ft=1.0, dimOpen=1), e1, e2, ph('parts_factory'),
     c('dn3', k='table', title='덴소의 약점', sub='7곳 가운데 가장 조심할 회사', rows=[['주가 5년', '-7%'], ['올해 순이익 예상', '-14%']], gap=1.6, hi=[1])],
    ["네 번째 회사는 도요타 그룹의 자동차 부품 회사, 덴소입니다.", "한 주에 주는 배당은 5년 전 35엔에서 67엔으로 늘었습니다.",
     "올해 예상 배당은 74엔이고, 배당률은 3.8%입니다.", "덴소는 7곳 가운데 가장 조심해서 봐야 하는 회사입니다.",
     "덴소 주가는 5년 전보다 7% 낮고, 올해 순이익도 14% 줄 전망입니다."], SRC_DIV, "[4장] [R3] 덴소 — 약점이 보이는 회사"))

# ───────── 5장: 일본 전망과 엔화 ─────────
sc.append(CH(S(['il_L261129s_holders_hall.png',
     c('j23', k='big', **V, pre='일본 상장사 · 올해 배당 예상', l1='약 23조 엔', l2='우리 돈 약 [190조 원]', s2=92),
     'il_L261113a_cash_count.jpeg',
     ph('boj_building'),
     c('boj', k='big', **V, pre='일본은행 기준금리', l1='2024년부터 6번 인상', l2='지금 [1.25%]', s2=110)],
    ["일본 회사 전체로 봐도 배당은 늘고 있습니다.", "일본 상장사의 올해 배당은 약 23조 엔, 우리 돈 약 190조 원입니다.",
     "이 금액은 6년 연속으로 가장 큰 기록입니다.", "일본은행도 금리를 올리고 있습니다.",
     "일본은행은 2024년부터 금리를 6번 올렸고, 지금 기준금리는 1.25%입니다."], '니혼게이자이신문 2026-08-13 · 일본은행 2026-10-30', "[5장] 일본 전체 흐름"), "일본 전망과 엔화"))
YEN = [['5년 전', 1046, '1,046원'], ['1년 전', 935, '935원'], ['지금', 843, '843원']]
sc.append(S([ph('exchange_counter'),
     c('yen1', k='bars', title='100엔을 사는 데 드는 돈', sub='원/100엔 환율', items=YEN, hi=[2], gap=1.2),
     c('yen2', k='bars', title='미쓰비시UFJ 주가 · 5년', sub='같은 주식, 다른 결과', items=[['엔화로 계산', 5.3, '5배 이상'], ['원화로 계산', 4.1, '약 4배']], hi=[1], gap=1.6),
     c('yen3', k='big', **V, pre='엔화가 1년 전 수준(935원)으로 돌아가면', l1='주가가 그대로여도', l2='원화 금액 [+11%]', s2=104),
     'il_L261108p_hands_exchange.jpeg',
     'il_L261107s_scale_coins.jpeg',
     c('yen6', k='big', **V, pre='밸류노트 환율 화면', l1='엔화가 평균으로 돌아올 때', l2='[계산 정리]', s2=104)],
    ["일본 배당주에는 변수가 하나 더 있습니다. 엔화 환율입니다.", "지금 환율은 100엔에 843원입니다. 5년 전에는 1,046원이었습니다.",
     "미쓰비시UFJ 주가는 엔화로는 5배 넘게 올랐지만, 원화로는 4배였습니다.", "엔화가 1년 전 수준으로 돌아가면, 원화로 바꾼 금액은 11% 늘어납니다.",
     "반대로 엔화가 더 약해지면, 원화로 바꾼 금액은 그만큼 줄어듭니다.", "엔화가 지금 바닥이라는 보장은 없습니다.",
     "밸류노트 환율 화면에 엔화가 평균으로 돌아올 때의 계산을 정리해 두었습니다."], SRC_FX, "[5장] [R4] 엔화 환율"))

# ───────── 6장: 중국 3곳 ─────────
sc.append(CH(S([c('boardall', **BD, open=[0, 1, 2, 3], fresh=[4, 5, 6], ft=.8, gap=1.3), 'il_L261113g_beijing_dusk.jpeg',
     c('cmb', k='table', title='초상은행의 약점', rows=[['버는 돈 증가', '해마다 3% 미만'], ['주가 5년', '-14%']], gap=1.6, hi=[1]),
     ph('aircon_factory'),
     c('md', k='table', title='메이디그룹 · 5년', rows=[['한 주 배당', '1.6위안 → 4.3위안'], ['주가', '+37%']], gap=1.6, hi=[0]),
     ph('milk_shelf'),
     c('yl', k='table', title='이리실업', rows=[['배당률', '4.2%'], ['주가 5년', '-17%']], gap=1.6, hi=[1])],
    ["같은 기준을 중국에 적용하면 3곳이 남습니다.", "초상은행은 10년 동안 해마다 배당을 늘렸고, 배당률은 4.7%입니다.",
     "다만 초상은행이 버는 돈은 거의 늘지 않았고, 주가는 5년 전보다 14% 낮습니다.", "메이디그룹은 에어컨과 냉장고를 만드는 가전 회사입니다.",
     "메이디그룹의 배당은 5년 사이 2.7배가 됐고, 주가도 37% 올랐습니다.", "이리실업은 중국 우유 시장 1위이고, 번 돈의 75%를 배당으로 줍니다.",
     "이리실업의 배당률은 4.2%이지만, 주가는 5년 전보다 17% 낮습니다."], SRC_SCR + ' · 각 회사 2025년 연간 보고서', "[6장] 중국 3곳"), "중국 3곳"))
CMP = [['중국 3곳', '배당률 4%대 · 2곳 주가 하락'], ['일본 4곳', '배당률 3%대 · 3곳 주가 2배 이상']]
sc.append(S([ph('shanghai_river'),
     c('cnr', k='bars', title='중국에서 1년에 받는 비율', sub='큰 은행 1년 예금 · 국채 · 배당주', items=[['은행 예금', 0.95, '0.95%'], ['10년 국채', 1.6, '1.6%'], ['배당주', 4.3, '4%대']], hi=[2], gap=1.1),
     'il_L261113a3_s35_china_shop.png',
     c('cmp1', k='table', plain=1, title='중국 3곳과 일본 4곳', rows=CMP, vis=[0], hi=[0]),
     c('cmp2', k='table', plain=1, title='중국 3곳과 일본 4곳', rows=CMP, vis=[0, 1], fresh=[1], hi=[1])],
    ["중국 배당주에 돈이 몰리는 이유는 낮은 금리입니다.", "중국 큰 은행의 1년 예금 금리는 1%가 안 되고, 10년 국채 금리는 1.6%입니다.",
     "다만 중국은 부동산 침체와 소비 부진이 아직 끝나지 않았습니다.", "중국 3곳은 배당률이 높지만, 2곳은 5년 동안 주가가 떨어졌습니다.",
     "일본 4곳은 배당률이 3%대이지만, 3곳은 주가가 2배 넘게 올랐습니다."], '중국 재정부 국채 수익률 2026-11-26 · 중국 은행 예금 금리 2026-11', "[6장] 중국 전망과 비교"))

# ───────── 가짜 결말: 오량액 ─────────
sc.append(CH(S([c('fk0', k='big', **V, l1='배당률이 높은 회사를', l2='고르면 [될까]', s2=104),
     ph('liquor_shelf'),
     c('wl1', k='table', plain=1, title='오량액 · 기준 4개', sub='중국 고급 술 회사', rows=[['10년 무삭감', '통과'], ['5년 배당 증가', '통과'], ['배당률 3% 이상', '통과'], ['버는 돈 증가', '미달']], gap=.8, hi=[3]),
     c('wl2', k='table', title='오량액이 통과하지 못한 기준', rows=[['버는 돈', '감소'], ['주가 5년', '-67%']], gap=1.6, hi=[1]),
     c('wl3', k='big', **V, pre='오량액 배당률 7%', l1='배당이 늘어서가 아니라', l2='[주가가 떨어져서]', s2=84)],
    ["여기까지 보면 배당률이 높은 회사를 고르면 될 것 같습니다. 그렇지 않습니다.", "중국의 고급 술 회사 오량액은 배당률이 7%입니다.",
     "오량액은 배당도 10년 연속으로 늘렸고, 기준 3개를 통과했습니다.", "그런데 오량액이 버는 돈은 줄고 있고, 주가는 5년 동안 67% 떨어졌습니다.",
     "배당률 7%는 배당이 늘어서가 아니라, 주가가 떨어져서 나온 숫자입니다."], SRC_SCR, "[가짜 결말] [R5] 배당률 7%인데 탈락한 회사"), "배당률만 보면 안 되는 이유"))

# ───────── 7장: 세금 ─────────
TAX = [['일본 주식', '일본 15.3% · 한국 추가 없음'], ['중국 주식', '중국 10% + 한국 4.4%'], ['한국 주식', '15.4%']]
tx = lambda i: c('tx%d' % i, k='table', plain=1, title='배당에서 떼는 세금', rows=TAX, vis=list(range(i + 1)), fresh=[i], hi=[i])
sc.append(CH(S([ph('tax_desk'), tx(0), tx(1), tx(2),
     c('net', k='bars', title='배당 100만 원을 받으면', sub='세금을 떼고 통장에 들어오는 돈', items=[['일본 주식', 84.7, '84만 7천 원'], ['중국 주식', 85.6, '85만 6천 원'], ['한국 주식', 84.6, '84만 6천 원']], gap=.9, bw=560)],
    ["해외 주식이라서 세금이 더 나올까 걱정하시는 분이 많습니다.", "일본 주식의 배당은 일본에서 15.3%를 떼고, 한국에서 더 내는 세금은 없습니다.",
     "중국 주식의 배당은 중국에서 10%, 한국에서 4.4%를 떼서 합계 14.4%입니다.", "한국 주식의 배당 세금은 15.4%입니다. 3개 나라가 거의 같습니다.",
     "배당 100만 원을 받으면 일본 주식은 약 84만 7천 원이 통장에 들어옵니다."], SRC_TAX, "[7장] 배당 세금 비교"), "해외 배당 세금"))
sc.append(S(['il_L261109p_calc_notebook.jpeg',
     c('t2', k='big', **V, pre='이자 + 배당', l1='1년에 2,000만 원 초과', l2='세금 [다시 계산]', s2=96),
     c('t3', k='big', **V, pre='해외 주식을 팔아서 번 돈', l1='1년 250만 원까지 세금 없음', l2='넘는 금액에 [22%]', s2=92),
     SO('laptop_shoulder.png'),
     c('t4', k='big', **V, pre='미쓰비시UFJ 100주', l1='약 32만 엔', l2='우리 돈 약 [270만 원]', s2=96)],
    ["증권사가 세금을 알아서 떼기 때문에, 따로 신고할 일은 없습니다.", "다만 이자와 배당이 1년에 2,000만 원을 넘으면 세금을 다시 계산합니다.",
     "주식을 팔아서 번 돈은 1년에 250만 원까지 세금이 없고, 넘으면 22%입니다.", "일본과 중국 본토 주식은 보통 100주 단위로 삽니다.",
     "미쓰비시UFJ 100주는 약 32만 엔, 우리 돈 약 270만 원입니다."], SRC_TAX, "[7장] 그 밖에 알아둘 점"))

# ───────── 8장: 앞으로 ─────────
FW = [['금리', '일본은행 12월 17~18일'], ['환율', '엔화의 방향'], ['배당 확대', '일본 회사들의 흐름']]
fw = lambda i, **k: c('fw%d' % i, k='cards', title='앞으로 볼 3가지', items=FW, on=list(range(i + 1)), fresh=[i], hi=[i], ft=k.get('ft', 1.0))
sc.append(CH(S([ph('laptop_night'),
     fw(0, ft=.6),
     c('fwp', k='big', **V, pre='시장이 보는 가능성 · 11월 27일', l1='일본은행 12월 금리 인상', l2='약 [75%]', s2=110),
     'il_L261129s_dealing_room.png'],
    ["지금까지 본 숫자는 지난 5년의 기록입니다. 앞으로는 3가지를 보면 됩니다.", "첫째는 금리입니다. 일본은행의 다음 회의는 12월 17일과 18일입니다.",
     "시장은 일본은행이 이 회의에서 금리를 올릴 가능성을 75% 정도로 봅니다.", "금리가 오르는 동안에는 일본 은행과 보험사가 돈을 벌기 좋습니다."],
    '일본은행 회의 일정 · 금리 스와프 시장 2026-11-27', "[8장] 앞으로 — 금리"), "앞으로 볼 3가지"))
sc.append(S([fw(1),
     c('fwu', k='big', **V, pre='미국도 12월 금리 인상 가능성', l1='엔화 약세', l2='더 [이어질 수 있음]', s2=92),
     fw(2),
     c('view', k='big', **V, pre='밸류노트의 판단', l1='3가지 조건이 유리한 업종', l2='일본 [은행 · 보험]', s2=96),
     c('sig', k='big', **V, pre='조건이 바뀌는 신호', l1='일본은행이 인상을 멈추면', l2='계산이 [달라진다]', s2=96)],
    ["둘째는 환율입니다. 일본 금리가 오르면 엔화가 강해질 힘이 생깁니다.", "다만 미국도 12월에 금리를 올릴 가능성이 커서, 엔화 약세가 이어질 수 있습니다.",
     "셋째는 일본 회사들의 배당 확대 흐름입니다. 거래소의 요구에서 시작됐습니다.", "밸류노트는 이 3가지 조건이 일본 은행과 보험 업종에 유리하다고 봅니다.",
     "일본은행이 금리 인상을 멈추면, 이 계산은 달라집니다."], '일본은행 · 도쿄증권거래소 · 금리 스와프 시장 2026-11-27', "[8장] 앞으로 — 환율과 흐름"))

# ───────── 북엔드 ─────────
sc.append(CH(S([SO('pov_morning.jpeg'),
     c('duo1', k='duo', dark=1, a=['5년 전 배당', 167, '월 167만 원'], b=['지금 배당', 510, '월 510만 원'], ta=-9, tb=-9, tr=9),
     c('b4', k='big', **V, pre='5년 전 미쓰비시UFJ', l1='배당률', l2='약 [4%]', s2=110),
     'il_L261129s_pov_evening.jpeg'],
    ["처음에 본 5억 원 이야기로 돌아가겠습니다.", "월 167만 원이 510만 원이 된 이유는 높은 배당률이 아니었습니다.",
     "5년 전 미쓰비시UFJ의 배당률은 4% 정도였습니다.", "차이를 만든 것은 해마다 늘어난 이익과, 이익을 따라 늘어난 배당이었습니다."], SRC_5, "[북엔드] [콜백] 처음의 5억 원"), "마무리"))
sc.append(S([c('boardend', **BD, open=[0, 1, 2, 3, 4, 5, 6]),
     c('weak', k='table', plain=1, title='통과했지만 약점이 보이는 회사', rows=[['덴소', '올해 순이익 감소 예상'], ['초상은행', '버는 돈이 거의 늘지 않음']], gap=1.5),
     c('pg1', k='big', **V, pre='밸류노트 배당 페이지', l1='한국 · 일본 · 중국 · 미국', l2='배당주 [한눈에 비교]', s2=92),
     c('pg2', k='big', **V, pre='고정 댓글', l1='배당 페이지 · 환율 화면', l2='[주소 안내]', s2=104)],
    ["오늘 본 7곳은 매수 추천이 아니라, 기준 4개를 지금 통과한 회사들입니다.", "덴소와 초상은행처럼 통과는 했지만 약점이 보이는 회사도 있습니다.", "한국, 일본, 중국, 미국 배당주는 밸류노트 배당 페이지에서 비교할 수 있습니다.",
     "배당 페이지와 환율 화면의 주소는 고정 댓글에 있습니다."], SRC_SCR, "[마무리] 배당 페이지 안내"))
sc.append(S(['il_L261124g_fed_stone_dawn.jpeg'], ["여러분의 구독, 좋아요, 댓글은 영상 제작에 큰 힘이 됩니다."], '', "[마무리] 구독", v={"cine": True, "doc_cine": True}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})


# 표·그래프 뒤에 실사 사진을 깐다 (2026-11-29 대표: 숫자·표가 많아도 사진을 배경으로 써서 딱딱하지 않게)
J = lambda n: IL + n + ('.jpeg' if n in ('tokyo_towers', 'shanghai_river') else '.png')
BGMAP = [(r'acct|duo0|duo1|b4', 'il_L261129s_older_hands.png'), (r'who|n681|cnt|prom|board0|boardend|weak|pg1|pg2', J('tokyo_towers')),
         (r'cr\d|y3|kr0', 'il_base_dividend_envelope.jpeg'), (r'board1|mua|mub|mueps|why2|h1|myld|mucum', J('bank_hall')),
         (r'board2|msa|msb|msw2', J('insurance_office')), (r'bf1|bf3', J('port_cargo')),
         (r'board3|dla|dlb|dl4', 'il_L261114s_japan_office_2012.jpeg'), (r'board4|dna|dnb|dn3', J('parts_factory')),
         (r'j23|boj|fw\d|fwp|fwu|view|sig', J('boj_building')), (r'yen\d', J('exchange_counter')),
         (r'boardall|cmb', 'il_L261113g_beijing_dusk.jpeg'), (r'md', J('aircon_factory')), (r'yl', J('milk_shelf')), (r'cnr|cmp\d', J('shanghai_river')),
         (r'fk0|wl\d', J('liquor_shelf')), (r'tx\d|net|t\d', J('tax_desk'))]
for k, q in CL.items():
    n = k[len(PRE):]
    for pat, photo in BGMAP:
        if re.fullmatch(pat, n): q['bg'] = photo; q.pop('dark', None); break
    else: print('배경 없음:', n)
base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json', encoding='utf-8'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
spec.update({
  "id": ID, "company": "일본·중국 배당주", "no_data": True, "series": "배당", "plan": "L261129-jpcn-div-script",
 "scheduled_at": "2026-11-29T19:00:00+09:00", "manual": True,
 "opening": "5년 전 일본 은행에 5억 원 → 20억 원, 배당 월 167만→510만 원 → 681곳 중 7곳 → 가린 표",
 "hook_type": "숫자 계산 + 가린 표 공개",
 "endscreen_target": "L261204-rate", "endscreen_also": "L261126-son",
 "title": "한국인은 모르는 일본의 미친 배당주 4곳 | 100엔 843원, 지금 엔화로 받는 배당",
 "doc_title": "일본·중국 배당주 7곳",
 "title_en": "Japanese dividend stocks Korean investors overlook: 7 of 681 companies passed four dividend tests",
 "description_head": "한국·미국·일본·중국의 대표 기업 681곳을 공개된 숫자 4개(10년 무삭감, 5년 배당 증가, 배당률 3% 이상, 이익 증가)로 걸렀습니다. 4개를 모두 통과한 회사는 7곳이고, 일본 4곳과 중국 3곳입니다.\n미쓰비시UFJ, MS&AD, 다이이치 라이프, 덴소, 초상은행, 메이디그룹, 이리실업의 배당 기록과 약점, 엔화 환율이 수익에 주는 영향, 해외 배당 세금을 쉽게 정리했습니다.\n\n▶ 배당주 한눈에 비교: https://www.valuenote.co.kr/dividend?utm_source=youtube\n\n※ 681곳은 밸류노트가 추적하는 회사이며, 통과 여부는 배당락일 기준 달력 연도 배당 기록으로 계산했습니다. 회사별 배당 금액은 각 회사 결산 자료(주식 분할 반영) 기준입니다. '5억 원' 계산은 2021년 10월 1일 매수, 2026년 10월 25일 기준 원화 환산, 세금 떼기 전 금액입니다. 세율은 일반적인 경우이며 개인 사정에 따라 다를 수 있습니다. 과거의 배당이 앞으로의 배당을 보장하지 않습니다. 매수·매도 권유가 아닙니다.",
 "description_en": "We screened 681 large companies in Korea, the US, Japan and China with four public dividend tests. Seven passed all four: four in Japan and three in China. Covers dividend records, weak points, the yen exchange rate and withholding tax for Korean investors. Not investment advice.",
 "pinned_comment": "배당주 한눈에 비교 (한국·일본·중국·미국, 세금 계산 포함)\nhttps://www.valuenote.co.kr/dividend?utm_source=youtube\n\n엔화 환율 화면\nhttps://www.valuenote.co.kr/?tab=fx&utm_source=youtube\n\n※ 오늘 본 7곳은 매수 추천이 아니라 기준 4개를 지금 통과한 회사입니다. 681곳은 밸류노트가 추적하는 회사 기준입니다.",
 "hook_promises": ["7곳의 배당 기록", "엔화 환율", "해외 배당 세금"],
 "viewer_question": "한국 투자자가 잘 모르는 일본·중국 배당주 가운데 배당을 꾸준히 늘려 온 회사는 어디인가",
 "tags": ["일본 배당주", "일본 주식", "중국 배당주", "배당주", "해외 배당주", "미쓰비시UFJ", "MS&AD", "다이이치 라이프", "덴소", "초상은행", "메이디그룹", "엔화 환율", "엔저", "배당 세금", "워렌 버핏 일본"],
 "search_keywords": ["일본 배당주 추천", "일본 주식 배당", "엔화 투자", "해외 주식 배당 세금", "중국 배당주"],
 "sources": ["각 회사 결산 자료: 미쓰비시UFJ(2026-11-13 중간 결산), MS&AD, 다이이치 라이프, 덴소(2026년 3월 결산·2027년 3월 예상)", "메이디그룹·이리실업·초상은행 2025년 연간 보고서", "밸류노트 배당 기록 조사(2026-11-29, 681곳)",
             "버크셔 해서웨이·도쿄해상 발표(2026-03-23)", "니혼게이자이신문(2026-08-13)", "일본은행 금융정책결정회의(2026-10-30)·금리 스와프 시장(2026-11-27)", "중국 재정부 국채 수익률(2026-11-26)", "국세청·증권사 해외주식 세금 안내"],
 "format_note": "v1 2026-11-29 대표 — 일본 강조·쉬운 말·볼거리·가린 표를 한 줄씩 공개·엔화·세금 안내·밸류노트 점수 언급 없음. 표·그래프는 미리 만든 영상(pov_L261129j_fx_*).",
 "voice_speed": base.get("voice_speed", 1.03), "photo_lift": 1.25,
 "thumb_fixed": "2026-11-29 — 썸네일은 drafts/L261129-jpcn-div_thumbs.py에서 따로 만든다",
 "thumb": {"photo": IL + "tokyo_towers.jpeg", "focus_x": 0.5, "l1": "한국인은 모르는", "l2": "일본 배당주 4곳", "pos": "left"},
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(CL, open(CLIPS_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
used = sorted(set(re.findall(r'"(' + PRE + r'[^"]+)\.mp4"', json.dumps(sc, ensure_ascii=False))))
assert set(used) == set(CL), (set(used) ^ set(CL))
est = lambda l: round(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) / 6.1 + .35, 1)
longl = [(est(l), l[:30]) for s in sc if len(s['v'].get('cuts', [])) > 1 or any(str(x.get('lib', '')).startswith(PRE) for x in s['v'].get('cuts', [])) for l in s['lines']]
print('7.6초 넘는 줄:', [x for x in longl if x[0] > 7.6])
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc for l in s['lines'])
nl = sum(len(s['lines']) for s in sc)
print('scenes', len(sc), 'clips', len(CL), 'lines', nl, 'est_sec', round(narr / 6.1 + .35 * nl), 'min', round((narr / 6.1 + .35 * nl) / 60, 2))
t = 0
for s in sc:
    d = sum(est(l) for l in s['lines']); print(f"{int(t//60)}:{int(t%60):02d}", s['note']); t += d
