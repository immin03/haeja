import json, os, re
# 일본 S등급 배당주 편 (2026-11-29 대표: 한국인은 모르는 일본 S등급 배당주 · 기준 5개 · S등급 3개 · 엔화 · 세금 · 가린 표 · 쉬운 말 · 사진 고정)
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
SRC_SCR = '밸류노트 배당 기록 조사 2026-11-29 (681개 회사 · 배당락일 기준 달력 연도)'
SRC_5 = '자체 계산: 2021-10-01 매수 · 2026-10-25 기준 · 원화 환산 · 세금 떼기 전 · 1년 배당을 12달로 나눈 금액'
SRC_FX = '원/100엔 환율 2021-11-30 ~ 2026-11-26 월말 종가(5년 평균 935.7원)'
SRC_TAX = '국세청·증권사 해외주식 세금 안내 (2026년 11월 기준 일반적인 경우)'
SO = lambda n: 'il_L261129s_' + n
H = ['회사', '배당률', '5년 배당', '주가 5년']
R = [['일본', '미쓰비시UFJ', '3.1%', '3.4배', '+431%'], ['일본', 'MS&AD', '3.2%', '3.1배', '+387%'], ['일본', '다이이치 라이프', '4.0%', '3.5배', '+212%']]
BD = dict(k='board', title='배당 S등급 회사 3개', sub='681개 회사 가운데 · 기준 5개 모두 통과', head=H, rows=R, rh=70, y0=220)
V = dict(style='vn')
CR = [['10년 무삭감', '배당을 깎은 적 없음'], ['5년 배당 증가', '해마다 평균 10% 이상'], ['배당률', '3% 이상'], ['버는 돈', '5년 동안 증가'], ['주가', '5년 동안 2배 이상']]
sc = []
# ───────── 훅 ─────────
sc.append(S([SO('older_hands.png'),
     c('acct', k='duo', a=['5년 전 넣은 돈', 5, '5억 원'], b=['지금 주식 가치', 20, '20억 원'], ratio='5년 만에 [4배]', ta=.1, tb=.5, tr=2.2),
     c('duo0', k='duo', a=['5년 전 배당', 167, '월 167만 원'], b=['지금 배당', 510, '월 510만 원'], ratio='주식은 그대로, 배당은 [3배]')],
    ["5년 전, 일본 은행 한 곳에 5억 원을 넣은 사람이 있다고 해 보겠습니다.", "그 5억 원은 지금 20억 원이 되어 있습니다. 5년 만에 4배가 됐습니다.",
     "한 달에 167만 원이던 배당은, 지금 510만 원이 됐습니다."], SRC_5, "[훅] 5억 원 계산"))
sc.append(S([ph('tokyo_towers'),
     c('n681', k='big', **V, pre='한국 · 일본 · 중국 · 미국', l1='밸류노트가 분석한 회사', l2='[681개]', s2=120),
     c('crall', k='table', plain=1, title='좋은 배당주를 고르는 기준 5개', rows=CR, gap=.8)],
    ["한국에는 잘 알려지지 않은 이런 배당주가 또 있을까요?", "밸류노트는 한국, 일본, 중국, 미국의 681개 회사를 샅샅이 분석했습니다.",
     "기준은 5개입니다. 배당을 깎지 않았는지, 늘렸는지, 이익과 주가도 올랐는지 봤습니다."], SRC_SCR, "[훅] 681개 회사 · 기준 5개"))
sc.append(S([c('board0', **BD),
     c('sgrade', k='big', **V, pre='기준 5개를 모두 통과한 회사', l1='밸류노트 배당 등급', l2='[S등급] 3개', s2=120),
     c('prom', k='big', **V, pre='오늘 보실 내용', l1='한국인이 잘 모르는 일본의', l2='[S등급] 배당 회사 3개', s2=88)],
    ["기준 5개를 모두 통과한 회사는 681개 가운데 3개뿐입니다.", "밸류노트는 이 3개 회사를 배당 S등급으로 분류했습니다.",
     "오늘은 한국인이 잘 모르는 일본의 S등급 배당 회사 3개를 소개하겠습니다."], SRC_SCR, "[훅] [약속] S등급 3개"))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장: 기준 5개와 등급 ─────────
crit = lambda i: c('cr%d' % i, k='table', plain=1, title='좋은 배당주를 고르는 기준 5개', rows=CR, vis=list(range(i + 1)), fresh=[i], hi=[i])
sc.append(CH(S([crit(0), crit(1), crit(2)],
    ["첫째, 최근 10년 동안 배당을 한 번도 깎지 않은 회사입니다.", "둘째, 최근 5년 동안 배당이 해마다 평균 10% 넘게 늘어난 회사입니다.",
     "셋째, 지금 배당률이 3% 이상인 회사입니다."], SRC_SCR, "[1장] 기준 1~3"), "기준 5개와 S등급"))
GR = [['S등급', '5개 통과 · 3개 회사'], ['A등급', '4개 통과 · 57개 회사'], ['B등급', '3개 통과 · 165개 회사']]
CNT = [['한국 171개 회사', 'S등급 0개'], ['미국 234개 회사', 'S등급 0개'], ['일본 106개 회사', 'S등급 3개'], ['중국·홍콩 170개 회사', 'S등급 0개']]
sc.append(S([crit(3), crit(4), 'il_base_dividend_envelope.jpeg',
     c('grade', k='table', plain=1, title='밸류노트 배당 등급', sub='배당을 주는 582개 회사', rows=GR, gap=1.1, hi=[0]),
     c('cnt', k='table', plain=1, title='나라별 S등급 회사', rows=CNT, gap=.8, hi=[2]),
     SO('trading_desk.png')],
    ["넷째, 회사가 버는 돈도 같은 기간에 늘어난 회사입니다.", "다섯째, 주가도 5년 동안 2배 넘게 오른 회사입니다.",
     "배당을 많이 줘도 주가가 떨어지면, 투자자는 손해를 봅니다.", "5개를 모두 통과하면 S등급, 4개를 통과하면 A등급입니다.",
     "한국 171개 회사와 미국 234개 회사 가운데 S등급은 없었습니다.", "한국 회사는 최근 10년 사이 배당을 한 번 이상 깎은 곳이 많았습니다."], SRC_SCR, "[1장] [R1] 기준 4~5 · 등급 · 한국은 0개"))

# ───────── 2장: 미쓰비시UFJ ─────────
def divs(key, nm, a, b, f, u='엔'):
    I = [['2021년', a, f'{a:g}{u}'], ['2026년', b, f'{b:g}{u}'], ['예상', f, f'{f:g}{u}']]
    return (c(key + 'a', k='bars', title='한 주에 주는 배당', sub=nm + ' · 3월 결산 기준', items=I[:2], hi=[1], gap=1.4),
            c(key + 'b', k='bars', title='한 주에 주는 배당', sub=nm + ' · 3월 결산 기준', items=I, vis=[0, 1, 2], fresh=[2], hi=[2]))
m1, m2 = divs('mu', '미쓰비시UFJ', 25, 86, 100)
sc.append(CH(S([c('board1', **BD, fresh=0, ft=1.0), ph('bank_hall'), m1, m2,
     c('mueps', k='bars', title='한 주가 벌어들인 이익', sub='미쓰비시UFJ · 3월 결산 기준', items=[['2021년', 60, '60엔'], ['2026년', 213, '213엔']], hi=[1], gap=1.4)],
    ["첫 번째 S등급 회사는 처음에 본 미쓰비시UFJ입니다.", "미쓰비시UFJ는 일본에서 가장 큰 은행입니다.",
     "한 주에 주는 배당은 5년 전 25엔에서 86엔이 됐습니다.", "회사는 이번 달에 올해 예상 배당을 100엔으로 올렸습니다.",
     "한 주가 벌어들인 이익도 60엔에서 213엔으로 늘었습니다."], SRC_DIV + ' · 미쓰비시UFJ 배당 예상 수정 2026-11-13', "[2장] 미쓰비시UFJ 배당과 이익"), "S등급 ① 미쓰비시UFJ"))
WHY = [['해외 사업 · 엔화 약세', '첫 번째 이유'], ['일본은행 금리 인상', '2024년부터']]
sc.append(S(['il_L261028j_th_port.jpeg',
     c('why2', k='cards', title='이익이 늘어난 이유', items=WHY, on=[0, 1], fresh=[0, 1], hi=[1], ft=.5, gap=1.4),
     SO('dealing_room.png'),
     c('h1', k='big', **V, pre='미쓰비시UFJ · 2026년 4월~9월', l1='상반기 순이익', l2='1년 전보다 [+26%]', s2=96)],
    ["이익이 늘어난 첫 번째 이유는 해외 사업과 엔화 약세입니다.", "2024년부터는 일본은행의 금리 인상이 더해졌습니다.",
     "은행은 금리가 오르면 대출에서 남기는 돈이 커집니다.", "올해 상반기 순이익도 1년 전보다 26% 늘었습니다."], '미쓰비시UFJ 2027년 3월기 중간 결산 2026-11-13', "[2장] 이익이 늘어난 이유"))
sc.append(S([c('mu40', k='big', **V, pre='미쓰비시UFJ 배당 방침', l1='번 돈 가운데', l2='약 [40%]를 배당으로', s2=96),
     'il_L261111h_dividend_env.jpeg',
     c('myld', k='big', **V, pre='미쓰비시UFJ', l1='5년 동안 주가 5배', l2='지금 배당률 [3%]', s2=96),
     c('mucum', k='big', **V, pre='5억 원을 넣은 사람이 5년 동안 받은 배당', l1='모두 더하면', l2='약 [1억 9,500만 원]', s2=92)],
    ["미쓰비시UFJ는 번 돈의 40% 정도를 배당으로 주겠다고 밝혔습니다.", "이익이 늘면 배당도 같이 늘어나는 구조입니다.",
     "다만 주가가 5년 동안 5배가 돼서, 지금 배당률은 3% 정도입니다.", "5억 원을 넣은 사람이 5년 동안 받은 배당을 모두 더하면 약 1억 9,500만 원입니다."],
    '미쓰비시UFJ 2026-11-13 발표 · ' + SRC_5, "[2장] 배당 방침"))

# ───────── 3장: MS&AD ─────────
s1, s2_ = divs('ms', 'MS&AD', 52, 160, 170)
sc.append(CH(S([c('board2', **BD, open=[0], fresh=1, ft=1.0, dimOpen=1), ph('insurance_office'), SO('holders_hall.png'), s1, s2_],
    ["두 번째 S등급 회사는 한국에서 거의 알려지지 않은 MS&AD입니다.", "MS&AD는 일본 3대 손해보험 그룹 가운데 하나입니다.",
     "MS&AD의 두 손해보험 회사는 2027년 4월에 하나로 합칩니다.",
     "한 주에 주는 배당은 5년 전 52엔에서 160엔으로, 3배가 됐습니다.", "올해 예상 배당은 170엔이고, 배당률은 3.2%입니다."], SRC_DIV + ' · MS&AD 중간 결산 2026-11-19', "[3장] MS&AD"), "S등급 ② MS&AD"))
MSW = [['보험료 인상', '본업에서 버는 돈 증가'], ['보유 주식 매각', '다른 회사 주식을 파는 중']]
sc.append(S(['il_L261111h_tokyo_contract.jpeg',
     c('msw2', k='cards', title='배당이 빠르게 늘어난 이유', items=MSW, on=[0, 1], fresh=[1], hi=[1], ft=1.0),
     c('ms30', k='big', **V, pre='MS&AD가 들고 있는 다른 회사 주식', l1='2030년 3월까지', l2='[모두 매각]', s2=110),
     SO('boardroom.png'),
     c('msweak', k='big', **V, pre='MS&AD의 약점 · 회사 예상', l1='올해 순이익', l2='작년보다 [-4%]', s2=110)],
    ["배당이 빠르게 늘어난 이유는 2가지입니다. 첫째는 보험료 인상입니다.", "둘째로, MS&AD는 오래 들고 있던 다른 회사 주식을 팔고 있습니다.",
     "MS&AD는 2030년 3월까지 이 주식을 모두 팔겠다고 발표했습니다.", "MS&AD는 주식을 판 돈을 주주에게 배당으로 돌려주고 있습니다.",
     "약점도 있습니다. 회사는 올해 순이익이 작년보다 4% 줄어든다고 예상했습니다."], 'MS&AD 중기 경영 계획 2024-05 · 중간 결산 2026-11-19', "[3장] 배당이 늘어난 이유와 약점"))
sc.append(S(['il_L261105g_cin_omaha.jpeg', ph('port_cargo'),
     c('bf1', k='big', **V, pre='버크셔 해서웨이 · 2026년 3월', l1='도쿄해상 지분 2.5%', l2='약 [18억 달러]', s2=104),
     c('bf3', k='big', **V, pre='버크셔 해서웨이가 산 회사', l1='도쿄해상', l2='MS&AD는 [아님]', s2=96)],
    ["이 업종을 고른 유명한 투자자가 있습니다. 워렌 버핏입니다.", "버크셔 해서웨이는 2019년부터 일본 5대 종합상사 주식을 사 모았습니다.",
     "버크셔 해서웨이는 올해 3월, 일본 손해보험 1위 도쿄해상 지분도 샀습니다.", "버크셔 해서웨이가 MS&AD를 산 것은 아닙니다. 두 회사는 같은 업종의 경쟁 회사입니다."],
    '버크셔 해서웨이·도쿄해상 발표 2026-03-23', "[3장] [R2] 워렌 버핏이 고른 업종"))

# ───────── 4장: 다이이치 라이프 ─────────
d1, d2 = divs('dl', '다이이치 라이프', 15.5, 54.5, 72)
sc.append(CH(S([c('board3', **BD, open=[0, 1], fresh=2, ft=1.0, dimOpen=1), ph('salarymen_cross'), 'il_L261113a_cash_count.jpeg', d1, d2, 'il_base_won_wallet.jpeg', 'il_L261114s_japan_office_2012.jpeg'],
    ["세 번째 S등급 회사는 일본의 대형 생명보험 회사, 다이이치 라이프입니다.", "회사 이름은 올해 4월에 다이이치생명에서 다이이치 라이프로 바뀌었습니다.", "다이이치 라이프는 미국과 호주에도 보험 회사를 갖고 있습니다.",
     "한 주에 주는 배당은 5년 전 약 16엔에서 약 55엔으로 늘었습니다.", "올해 예상 배당은 72엔이고, 배당률은 4%입니다.",
     "생명보험 회사는 고객이 맡긴 돈을 수십 년 동안 채권에 넣어 둡니다.", "그래서 금리가 오르면 생명보험 회사가 버는 돈도 늘어납니다."], SRC_DIV, "[4장] 다이이치 라이프"), "S등급 ③ 다이이치 라이프"))
sc.append(S([c('dl50', k='big', **V, pre='다이이치 라이프 배당 방침 · 올해부터', l1='번 돈 가운데', l2='[50% 이상]을 배당으로', s2=92),
     c('dlno', k='big', **V, pre='다이이치 라이프 배당 방침', l1='배당은 원칙적으로', l2='[깎지 않는다]', s2=104),
     c('dlh1', k='big', **V, pre='다이이치 라이프 · 2026년 4월~9월', l1='상반기 순이익', l2='1년 전보다 [+40%]', s2=96),
     c('dl4', k='big', **V, pre='다이이치 라이프 · 2026년 3월 결산', l1='약점', l2='순이익 [-5%]', s2=110)],
    ["다이이치 라이프는 올해부터 번 돈의 50% 이상을 배당으로 주기로 했습니다.", "다이이치 라이프는 배당을 깎지 않는 것을 원칙으로 한다고 밝혔습니다.",
     "올해 상반기 순이익은 1년 전보다 40% 늘었습니다.", "약점도 있습니다. 올해 3월 결산에서는 순이익이 5% 줄었습니다."],
    '다이이치 라이프 결산·주주 환원 방침 2026-05-15 · 중간 결산 2026-11-13', "[4장] [R3] 배당 방침과 약점"))

# ───────── 가짜 결말: 이름난 회사가 왜 A등급인가 ─────────
AG = [['미쓰비시상사 · 이토추상사', '배당률 3% 미만'], ['KB금융 · 하나금융지주', '10년 사이 배당 삭감'], ['초상은행 · 이리실업', '주가 5년 하락'], ['메이디그룹', '주가 5년 +37%']]
ag = lambda i: c('ag%d' % i, k='table', plain=1, title='기준 4개만 통과한 A등급 회사', rows=AG, vis=list(range(i + 1)), fresh=[i], hi=[i])
sc.append(CH(S([c('fk0', k='big', **V, l1='이름난 회사들은', l2='왜 [A등급]일까', s2=104), ag(0), ag(1), ag(2), ag(3), ph('aircon_factory'),
     c('fk1', k='big', **V, pre='S등급의 조건', l1='높은 배당률이 아니라', l2='배당 · 이익 · 주가가 [같이 상승]', s2=72)],
    ["S등급이 아닌 회사 가운데에도 이름난 회사가 많습니다. 왜 A등급일까요?", "워렌 버핏이 산 미쓰비시상사와 이토추상사는 배당률이 3%에 못 미칩니다.",
     "KB금융과 하나금융지주는 최근 10년 사이 배당을 깎은 적이 있습니다.", "중국의 초상은행과 이리실업은 배당률이 4%를 넘지만, 주가가 5년 전보다 낮습니다.",
     "중국의 가전 회사 메이디그룹은 주가가 5년 동안 37% 오르는 데 그쳤습니다.", "중국은 부동산 침체와 소비 부진으로 가전 시장의 성장이 느려졌습니다.",
     "S등급은 배당률이 높은 회사가 아니라, 배당과 이익과 주가가 같이 오른 회사입니다."], SRC_SCR, "[가짜 결말] [R4] 이름난 회사가 A등급인 이유"), "A등급에 머문 회사들"))

# ───────── 6장: 엔화 ─────────
YEN = [['5년 전', 1046, '1,046원'], ['5년 평균', 936, '936원'], ['지금', 843, '843원']]
sc.append(CH(S([ph('exchange_counter'),
     c('yen1', k='bars', title='100엔을 사는 데 드는 돈', sub='원/100엔 환율 · 최근 5년', items=YEN, hi=[2], gap=1.2),
     c('yen2', k='bars', title='미쓰비시UFJ 주가 · 5년', sub='같은 주식, 다른 결과', items=[['엔화로 계산', 5.3, '5배 이상'], ['원화로 계산', 4.1, '약 4배']], hi=[1], gap=1.6),
     c('yen3', k='big', **V, pre='엔화가 5년 평균(936원)으로 돌아가면', l1='주가가 그대로여도', l2='원화 금액 [+11%]', s2=104),
     c('yenb', k='big', **V, pre='밸류노트의 판단', l1='엔화의 환율 여지', l2='S등급 회사의 [추가 점수]', s2=84)],
    ["S등급 3개 회사는 모두 일본 회사라서, 엔화 환율을 같이 봐야 합니다.", "지금 환율은 100엔에 843원이고, 최근 5년 가운데 가장 낮은 수준입니다.",
     "미쓰비시UFJ 주가는 엔화로는 5배 넘게 올랐지만, 원화로는 4배였습니다.", "엔화가 5년 평균인 936원으로 돌아가면, 원화로 바꾼 금액은 11% 늘어납니다.",
     "밸류노트는 이 환율 여지를 S등급 3개 회사의 추가 점수로 봅니다."], SRC_FX, "[6장] 엔화 환율"), "엔화 환율"))
sc.append(S([c('yen7', k='big', **V, pre='엔화가 강해지면', l1='회사가 버는 돈도', l2='[달라진다]', s2=110),
     ph('port_cargo') if False else 'il_L261108p_hands_exchange.jpeg',
     c('yen8', k='big', **V, pre='엔화가 강해질 때', l1='해외 사업이 큰 회사', l2='이익이 [더 감소]', s2=96),
     'il_L261107s_scale_coins.jpeg',
     c('yen5', k='big', **V, pre='지금 엔화', l1='달러당 160엔 근처', l2='[바닥이라는 보장 없음]', s2=72)],
    ["그런데 엔화가 강해지면 회사가 버는 돈도 달라집니다.", "미쓰비시UFJ는 해외에서 버는 돈이 많아서, 엔화로 계산한 이익이 줄어듭니다.",
     "해외 사업이 큰 회사일수록 엔화가 강해질 때 이익이 더 많이 줄어듭니다.", "반대로 엔화가 더 약해지면, 원화로 바꾼 금액은 그만큼 줄어듭니다.",
     "엔화가 지금 바닥이라는 보장은 없습니다."], SRC_FX, "[6장] [R5] 엔화와 회사 이익"))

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
sc.append(CH(S([ph('laptop_night'), fw(0, ft=.6),
     c('fwp', k='big', **V, pre='시장이 보는 가능성 · 11월 27일', l1='일본은행 12월 금리 인상', l2='약 [75%]', s2=110),
     ph('boj_building'), fw(1),
     c('fwu', k='big', **V, pre='미국도 12월 금리 인상 가능성', l1='엔화 약세', l2='더 [이어질 수 있음]', s2=92)],
    ["지금까지 본 숫자는 지난 5년의 기록입니다. 앞으로는 3가지를 보면 됩니다.", "첫째는 금리입니다. 일본은행의 다음 회의는 12월 17일과 18일입니다.",
     "시장은 일본은행이 이 회의에서 금리를 올릴 가능성을 75% 정도로 봅니다.", "금리가 오르는 동안에는 일본 은행과 보험사가 돈을 벌기 좋습니다.",
     "둘째는 환율입니다. 일본 금리가 오르면 엔화가 강해질 힘이 생깁니다.", "다만 미국도 12월에 금리를 올릴 가능성이 커서, 엔화 약세가 이어질 수 있습니다."],
    '일본은행 회의 일정 · 금리 스와프 시장 2026-11-27', "[8장] 앞으로 — 금리와 환율"), "앞으로 볼 3가지"))
sc.append(S([fw(2),
     c('j23', k='big', **V, pre='일본 상장사 · 올해 배당 예상', l1='약 23조 엔', l2='[6년 연속] 최고 기록', s2=92),
     c('view', k='big', **V, pre='밸류노트의 판단', l1='3가지 조건이 유리한 업종', l2='일본 [은행 · 보험]', s2=96),
     c('sig0', k='big', **V, pre='지난 5년', l1='일본 금융 회사의 좋은 실적', l2='[금리 인상] 덕이 컸다', s2=92),
     c('sig', k='big', **V, pre='금리가 정점을 지나 내려가면', l1='은행 · 보험사의 이익', l2='[줄어들 수 있다]', s2=96),
     c('sig2', k='big', **V, pre='그때는', l1='S등급에 오르는 업종', l2='[달라질 수 있다]', s2=96),
     c('rc1', k='cards', title='금리가 내려갈 때 대체로 유리한 배당주', items=[['통신', '수입이 일정'], ['전력 · 가스', '빚이 많은 업종'], ['리츠', '부동산 임대']], on=[0, 1, 2], fresh=[0, 1, 2], gap=1.0, ft=.6),
     c('rc2', k='big', **V, pre='빚이 많은 회사', l1='금리가 내려가면', l2='이자 비용 [감소]', s2=104),
     c('rc3', k='big', **V, pre='예금 이자가 줄어들면', l1='꾸준한 배당의 가치', l2='상대적으로 [상승]', s2=96)],
    ["셋째는 일본 회사들의 배당 확대 흐름입니다. 거래소의 요구에서 시작됐습니다.", "일본 상장사의 올해 배당은 약 23조 엔으로, 6년 연속 최고 기록입니다.",
     "밸류노트는 이 3가지 조건이 일본 은행과 보험 업종에 유리하다고 봅니다.", "지난 5년 동안 일본 금융 회사의 실적이 좋았던 데에는 금리 인상의 덕이 컸습니다.",
     "금리가 정점을 지나 다시 내려가면, 은행과 보험사의 이익은 줄어들 수 있습니다.", "그때는 S등급에 오르는 업종이 달라질 수 있습니다.",
     "반대로 금리가 내려갈 때는 통신, 전력, 리츠 같은 배당주가 대체로 유리합니다.", "이 회사들은 빚이 많아서, 금리가 내려가면 이자로 나가는 돈이 줄어듭니다.",
     "예금 이자가 줄어들면, 꾸준히 나오는 배당의 가치도 상대적으로 커집니다."],
    '니혼게이자이신문 2026-08-13 · 일본은행 · 도쿄증권거래소', "[8장] 앞으로 — 배당 확대 흐름"))

# ───────── 9장: 이 등급의 강점과 한계 ─────────
ST_ = [['공개된 숫자', '누구나 확인할 수 있음'], ['3가지를 함께', '배당 · 이익 · 주가']]
LM_ = [['과거의 기록', '앞날을 보장하지 않음'], ['금리가 오른 시기', '금융 회사에 유리']]
sc.append(CH(S([c('slm', k='big', **V, pre='밸류노트 배당 등급', l1='강점과', l2='[한계]', s2=120),
     c('st0', k='table', plain=1, title='밸류노트 배당 등급의 강점', rows=ST_, vis=[0], hi=[0]),
     c('st1', k='table', plain=1, title='밸류노트 배당 등급의 강점', rows=ST_, vis=[0, 1], fresh=[1], hi=[1]),
     c('lm0', k='table', plain=1, title='밸류노트 배당 등급의 한계', rows=LM_, vis=[0], hi=[0]),
     c('lmb', k='big', **V, pre='한계', l1='지난 기록은', l2='앞날을 [보장하지 않는다]', s2=88),
     c('lm1', k='table', plain=1, title='밸류노트 배당 등급의 한계', rows=LM_, vis=[0, 1], fresh=[1], hi=[1])],
    ["그렇다면 이 등급을 어디까지 믿어도 될까요? 강점과 한계를 말씀드리겠습니다.", "강점은 누구나 확인할 수 있는 숫자만 썼다는 점입니다.",
     "그리고 배당률 하나가 아니라 배당과 이익과 주가를 같이 봤습니다.", "한계도 분명합니다. 이 등급은 지난 5년에서 10년의 기록입니다.",
     "지난 기록이 앞으로의 배당과 주가를 보장하지는 않습니다.", "또 금리가 오른 시기의 기록이라, 금융 회사에 유리하게 나왔습니다."], SRC_SCR, "[9장] [R6] 등급의 강점과 한계"), "등급의 강점과 한계"))

# ───────── 북엔드 ─────────
sc.append(CH(S([SO('pov_morning.jpeg'),
     c('duo1', k='duo', a=['5년 전 배당', 167, '월 167만 원'], b=['지금 배당', 510, '월 510만 원'], ta=-9, tb=-9, tr=9),
     c('b4', k='big', **V, pre='5년 전 미쓰비시UFJ', l1='배당률', l2='약 [4%]', s2=110),
     SO('pov_evening.jpeg')],
    ["처음에 본 5억 원 이야기로 돌아가겠습니다.", "월 167만 원이 510만 원이 된 이유는 높은 배당률이 아니었습니다.",
     "5년 전 미쓰비시UFJ의 배당률은 4% 정도였습니다.", "차이를 만든 것은 해마다 늘어난 이익과, 이익을 따라 늘어난 배당이었습니다."], SRC_5, "[북엔드] [콜백] 처음의 5억 원"), "마무리"))
sc.append(S([c('boardend', **BD, open=[0, 1, 2]),
     c('pg1', k='big', **V, pre='밸류노트 배당 페이지', l1='한국 · 일본 · 중국 · 미국', l2='배당 [등급] 한눈에 비교', s2=84),
     c('pg2', k='big', **V, pre='고정 댓글', l1='배당 페이지', l2='[주소 안내]', s2=110)],
    ["S등급은 배당 기록으로 매긴 등급이고, 매수 추천이 아닙니다.", "다른 회사의 배당 등급은 밸류노트 배당 페이지에서 확인할 수 있습니다.",
     "배당 페이지 주소는 고정 댓글에 있습니다."], SRC_SCR, "[마무리] 배당 페이지 안내"))
sc.append(S([SO('two_towers.png'), SO('hq_towers.png'),
     c('bye', k='big', **V, pre='밸류노트', l1='현명한 배당주 선택', l2='든든한 [인생 설계]', s2=104)],
    ["배당은 하루아침에 커지지 않습니다.", "좋은 회사를 고르고 기다린 시간이 배당을 키웁니다.",
     "현명한 배당주 선택이 여러분의 인생 설계에 든든한 힘이 되기를 바랍니다."], '', "[마무리] 맺음말"))
sc.append(S(['il_L261124g_fed_stone_dawn.jpeg'], ["여러분의 구독, 좋아요, 댓글은 영상 제작에 큰 힘이 됩니다."], '', "[마무리] 구독", v={"cine": True, "doc_cine": True}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

# 표·그래프 뒤에 실사 사진을 깐다 (2026-11-29 대표: 숫자·표가 많아도 사진을 배경으로 써서 딱딱하지 않게)
J = lambda n: IL + n + ('.jpeg' if n in ('tokyo_towers', 'shanghai_river') else '.png')
BGMAP = [(r'acct|duo0|duo1|b4|bye', 'il_L261129s_older_hands.png'), (r'n681|crall|board0|sgrade|prom|boardend|pg1|pg2', J('tokyo_towers')),
         (r'cr\d|grade|cnt', 'il_base_dividend_envelope.jpeg'), (r'board1|mua|mub|mueps|why2|h1|mu40|myld|mucum', J('bank_hall')),
         (r'board2|msa|msb|msw2|ms30|msweak', J('insurance_office')), (r'bf1|bf3', J('port_cargo')),
         (r'board3|dla|dlb|dl4|dl50|dlno|dlh1', 'il_L261114s_japan_office_2012.jpeg'),
         (r'fk0|fk1|ag\d', J('shanghai_river')),
         (r'j23|fw\d|fwp|fwu|view|sig|sig0|sig2|rc\d', J('boj_building')), (r'st\d|lm\w|slm', 'il_L261109p_calc_notebook.jpeg'), (r'yen\w', J('exchange_counter')), (r'tx\d|net|t\d', J('tax_desk'))]
for k, q in CL.items():
    n = k[len(PRE):]
    for pat, photo in BGMAP:
        if re.fullmatch(pat, n): q['bg'] = photo; q.pop('dark', None); break
    else: print('배경 없음:', n)

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json', encoding='utf-8'))
MUS = json.load(open(HJ + '/scripts/youtube/long/specs/L261119-tesla-spacex2.json', encoding='utf-8'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
spec.update({
  "id": ID, "company": "일본·중국 배당주", "no_data": True, "series": "배당", "plan": "L261129-jpcn-div-script",
 "scheduled_at": "2026-11-29T19:00:00+09:00", "manual": True,
 "opening": "5년 전 일본 은행에 5억 원 → 20억 원, 배당 월 167만→510만 원 → 681개 회사 분석 → 기준 5개 → S등급 3개 → 가린 표",
 "hook_type": "숫자 계산 + 가린 표 공개",
 "endscreen_target": "L261204-rate", "endscreen_also": "L261126-son",
 "title": "한국인은 모르는 일본 S등급 배당주",
 "title_by_owner": "2026-11-29 17:06 대표: 한국인은 모르는 일본 S등급 배당주 — 이건 좋아 제목",
 "doc_title": "일본 S등급 배당주 3개",
 "title_en": "S-grade dividend stocks Korean investors overlook: 3 of 681 companies passed five dividend tests",
 "description_head": "밸류노트가 한국·일본·중국·미국의 681개 회사를 공개된 숫자 5개(10년 무삭감, 5년 배당 증가, 배당률 3% 이상, 이익 증가, 5년 주가 2배 이상)로 분석했습니다. 5개를 모두 통과한 배당 S등급 회사는 3개이고, 모두 일본 회사입니다.\n미쓰비시UFJ, MS&AD, 다이이치 라이프의 배당 기록과 배당 방침, 약점, 엔화 환율이 수익과 회사 이익에 주는 영향, 해외 배당 세금을 쉽게 정리했습니다.\n\n▶ 배당 등급 한눈에 비교: https://www.valuenote.co.kr/dividend?utm_source=youtube\n\n※ S·A·B 등급은 공개된 배당 기록과 주가로 매긴 밸류노트의 분류이며 매수 추천이 아닙니다. 681개는 밸류노트가 추적하는 회사이고, 통과 여부는 배당락일 기준 달력 연도 배당 기록으로 계산했습니다. 회사별 배당 금액은 각 회사 결산 자료(주식 분할 반영) 기준입니다. '5억 원' 계산은 2021년 10월 1일 매수, 2026년 10월 25일 기준 원화 환산, 세금 떼기 전 금액이고 월 배당은 1년 배당을 12달로 나눈 값입니다. 세율은 일반적인 경우이며 개인 사정에 따라 다를 수 있습니다. 과거의 배당이 앞으로의 배당을 보장하지 않습니다.",
 "description_en": "We screened 681 large companies in Korea, the US, Japan and China with four public dividend tests. Seven passed all four: four in Japan and three in China. Covers dividend records, weak points, the yen exchange rate and withholding tax for Korean investors. Not investment advice.",
 "pinned_comment": "배당 등급 한눈에 비교 (한국·일본·중국·미국, 세금 계산 포함)\nhttps://www.valuenote.co.kr/dividend?utm_source=youtube\n\n엔화 환율 화면\nhttps://www.valuenote.co.kr/?tab=fx&utm_source=youtube\n\n※ S등급은 배당 기록과 주가로 매긴 분류이고 매수 추천이 아닙니다. 681개는 밸류노트가 추적하는 회사 기준입니다.",
 "hook_promises": ["S등급 배당 회사 3개", "엔화 환율", "해외 배당 세금"],
 "viewer_question": "한국 투자자가 잘 모르는 일본·중국 배당주 가운데 배당을 꾸준히 늘려 온 회사는 어디인가",
 "tags": ["일본 배당주", "일본 주식", "중국 배당주", "배당주", "해외 배당주", "미쓰비시UFJ", "MS&AD", "다이이치 라이프", "메이디그룹", "S등급 배당주", "엔화 환율", "엔저", "배당 세금", "워렌 버핏 일본"],
 "search_keywords": ["일본 배당주 추천", "일본 주식 배당", "엔화 투자", "해외 주식 배당 세금", "중국 배당주"],
 "sources": ["각 회사 결산 자료: 미쓰비시UFJ(2026-11-13 중간 결산·배당 예상 수정), MS&AD(2026-11-19 중간 결산), 다이이치 라이프(2026-11-13 중간 결산)", "메이디그룹 2025년 연간 보고서(2026-03-30)", "밸류노트 배당 기록 조사(2026-11-29, 681곳)",
             "버크셔 해서웨이·도쿄해상 발표(2026-03-23)", "니혼게이자이신문(2026-08-13)", "일본은행 금융정책결정회의(2026-10-30)·금리 스와프 시장(2026-11-27)", "중국 재정부 국채 수익률(2026-11-26)", "국세청·증권사 해외주식 세금 안내"],
 "format_note": "v1 2026-11-29 대표 — 일본 강조·쉬운 말·가린 표를 한 줄씩 공개·엔화·세금 안내. v2 16:20 대표 — 기준 5개(주가 5년 2배 이상)·S등급 3개(일본)·메이디그룹은 A등급·사진 고정·형광펜만 강조·오량액 삭제·말 속도 1.0·편안한 음악·표 뒤 실사 사진. 표·그래프는 미리 만든 영상(pov_L261129j_fx_*).",
 "voice_speed": 1.0, "photo_still": True,
 "thumb_fixed": "2026-11-29 — 썸네일은 drafts/L261129-jpcn-div_thumbs.py에서 따로 만든다",
 "thumb": {"photo": IL + "tokyo_towers.jpeg", "focus_x": 0.5, "l1": "한국인은 모르는", "l2": "일본 S등급 배당주", "pos": "left"},
 "scenes": sc,
})
spec["music"] = dict(MUS["music"], intro_by_owner="2026-11-29 16:17 대표: 먼저 메인 음악을 우리가 만든 음악에서 좀 더 편안한 음악으로. 이건 음모론 음악은 안어울려서", note="2026-11-29 대표 지정 — 자체 제작 곡(인트로 intro_business · 본편 기업 분석 A·B)"); spec["hook"] = MUS["hook"]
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
