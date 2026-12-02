import json, os, re
# SOXL "많이 빠졌을 때 더 넣은 적립" 편 (2026-12-01 대표 01:28~01:48) — 기획안: 프로젝트 문서 claude/youtube/drafts/P2612-dca-soxl-soxs-plan.md v3
# 대표 방향: 단순 적립식 영상은 너무 많다 → "고점에서 얼마나 빠졌을 때 2배 이상 넣은 계좌가 회복이 어땠나"를 수천 번 백테스트로. SOXS는 끝에 맛보기만, 마지막에 계기판 미끼.
# 구조: [훅] 2022년 10월 2인칭 계좌 → 질문·약속 → 로고 → 단순 적립 16년 → 더 넣는 규칙 114가지 → 얕은 구간은 손해 → 2022년 반 토막(반대 장면)
#       → 80% 구간 → 빠진 폭별 1년 뒤 표 → 회복까지 걸린 날 → 검증(2019년까지 1등 → 107등) → 닷컴 가상 계좌 → 지금 → SOXS → 계기판 → 정리 → 북엔드
# 화면: POV 편(L261207-soxl-pov)과 같은 도구. drafts/L261203-soxl-dca_fx.html 로 8초 영상(dca_L261203_fx_*.mp4)을 미리 만든다. 영상 한 컷 = 내레이션 한 줄(7초 안쪽).
# 숫자: Supabase 함수 vn-dca-lab · vn-dca-lab2 (야후 파이낸스 일별 수정 주가, 원화 환산). app_config dca_lab · dca_lab2 에 원본. 2026-11-30 조회 → 2026-12-02 08:47 D-1 단계에서 12월 1일 종가로 다시 계산(vn-dca-lab-asof, buy_until 2026-11-30 → app_config.dca_lab_asof: 매수는 11월까지 201개월·시작 달 165개 그대로, 평가는 12/1 종가 45.67달러).
HJ = os.environ.get('HJ', '/home/claude/haeja')
OUT = HJ + '/scripts/youtube/long/specs/L261203-soxl-dca.json'
CLIPS_OUT = HJ + '/scripts/youtube/long/drafts/L261203-soxl-dca_clips.json'
PRE = 'dca_L261203_fx_'
SRC = '밸류노트 계산 · 야후 파이낸스 SOXL 일별 수정 주가 2010-03~' + json.load(open(HJ + '/scripts/youtube/long/drafts/L261203-soxl-dca_now.json', encoding='utf-8'))['date'] + ' 종가 · 원화 환산'
SRCD = '밸류노트 가상 계산 · 필라델피아 반도체 지수 일별 1994-05~2010-03 (하루 등락 3배, 보수 연 0.95%, 차입 비용 제외)'
CL = {}
GRAPH = ('path', 'bars', 'table', 'tline', 'gauge')

def c(name, **p):
    CL[PRE + name] = p; return PRE + name + '.mp4'

def S(cuts, lines, src='', note='', sketch=None, **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": x} for x in cuts], "wash_amt": 0.85, "cine": False, "doc_cine": False}
    if len(cuts) > 1: assert len(cuts) == len(lines), (note, len(cuts), len(lines)); v["cut_by_line"] = True
    v.update(kw.pop('v', {}))
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw)
    fx = []   # 2026-11-28 대표 "카톡 올라갈 때 띵띵 — 효과음이 군데군데": 화면 움직임에 맞춰 자동으로 붙인다
    for i, x in enumerate(cuts):
        q = CL.get(x[:-4]); li = i if len(cuts) > 1 else 0
        if not q: continue
        k = q['k']; E = lambda at, kind: fx.append({"line": li, "at": round(at, 2), "k": kind})
        if k == 'lock':
            for n in q['notis']: E(n['t'], 'buzz'); E(n['t'] + .04, 'ping')
        elif k == 'chat':
            for j, m in enumerate(q['msgs']): E(.35 + j * q.get('gap', .75), 'pop' if m.get('me') else 'ping')
        elif k == 'acct':
            for h in q.get('hits', [.9, 1.7, 2.4]): E(h, 'thud')
        elif k == 'mon': E(q.get('bt', 1.0), 'alert')
        elif k == 'plunge': E(.3, 'thud')
        if q.get('flip'):
            for j in range(9): E(.08 + j * .09, 'tick')
            E(.9, 'thud')
        if q.get('rew'):
            for j in range(14): E(.06 + j * .09, 'tick')
        if q.get('heart'):
            tt = .2   # 하락이 깊어질수록 점점 빠르고 크게 (11/28 대표)
            for j in range(9): E(tt, 'heart' if j < 4 else 'heart2'); tt += max(.5, .95 - j * .07)
        elif k == 'choice':
            for j, at in (q.get('at') or {}).items(): E(at, 'pop')   # 11/28 11:12 대표: 버튼은 말에 맞춰 하나씩 → 나올 때마다 한 번
        elif k == 'table':
            fr = q.get('fresh', q.get('vis', list(range(len(q['rows'])))))
            for j in range(len(fr)): E(.25 + j * q.get('gap', .12), 'tick')
        elif k == 'gauge':
            if not q.get('still'):
                for j in range(len(q['sig'])): E(.3 + j * q.get('gap', .5), 'tick')
            if q.get('on'): E(q.get('ont', 1.4), 'ping')
        elif k == 'redact' and q.get('mode') == 'reveal':
            for j in range(6): E(1.0 + j * .35, 'tick')
            E(3.3, 'chime')
    if fx: d["sfx"] = fx
    # 2026-12-01 11:29 대표 "그래프 보여줄 때 너무 빨리 넘어가지 않게 1초 정도 더 여유": 그래프·표 컷 뒤에 1초 쉰다(같은 표가 이어지는 중간 컷은 0.4초)
    if len(cuts) > 1:
        pa = {}
        for i, x in enumerate(cuts):
            q = CL.get(x[:-4])
            if not q or q['k'] not in GRAPH: continue
            nx = CL.get(cuts[i + 1][:-4]) if i + 1 < len(cuts) else None
            cont = bool(nx and nx['k'] == q['k'] and nx.get('title') == q.get('title') and q['k'] in ('table', 'bars'))
            pa[str(i)] = .4 if cont else 1.0
        if pa: d["pause_after"] = pa
    return d

def SOT(clip, start, dur, lines, at, name, sub, src, note):   # 원음 + 한국어 자막(더빙 없음, orig_mode sot_test)
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip, "start": start}], "wash_amt": 0.85, "cine": True, "doc_cine": True, "news_scale": 0.66},
            "sketch_add": [], "asof": False, "src": src, "sketch": [{"kind": "lower", "text": name, "sub": sub, "line": 0, "at": 0.3}],
            "lines": lines, "note": note, "news": True, "sot": {"clip": clip, "start": start, "dur": dur, "rms": 0.085, "at": at}}

def CH(scene, chapter): scene["chapter"] = chapter; return scene


N = lambda t, col, i, app, ttl: dict(t=t, c=col, i=i, app=app, ttl=ttl)
# 2026-12-03 00:32 대표 "12월 3일 현재 시점으로 한 번 더 업데이트": '지금' 숫자는 전부 drafts/L261203-soxl-dca_now.json 에서 읽는다(갱신은 그 파일만 고친다)
NOW = json.load(open(HJ + '/scripts/youtube/long/drafts/L261203-soxl-dca_now.json', encoding='utf-8'))
P = int(NOW['price'])                                  # 41.72 → 41달러대
DD = int(round(-NOW['dd']))                            # 86
EOK = round(NOW['val'] / 1e8)                          # 28억
pct = lambda v: int(round(v))
BM, BMIN = pct(NOW['base_med']), pct(NOW['base_min'])
RM = {k: pct(v) for k, v in NOW['r'].items()}
SXM = round(NOW['soxs_val'] / 1e4)                     # 만 원
LOW, PK2 = NOW['low'], NOW['peak2']
UP2 = int(round((PK2['price'] / LOW['price'] - 1) * 100))            # 저점 → 12/1 종가 상승률
BACK = int(round((NOW['price'] / PK2['price'] - 1) * 100))           # 12/1 → 지금
DATE_SRC = NOW['date']
BL, RD, YL = '#2f6bff', '#e0262b', '#f7c600'
D22 = dict(day='2022년 10월'); D22J = dict(day='2022년 1월'); DNOW = dict(day='오늘', today=1)
OPTS = ['이번 달은 쉰다', '평소대로 50만 원', '2배로 넣는다', '3배 이상 넣는다']
sc = []

# ───────── 훅 ─────────
sc.append(S(['il_L261203d_kitchen_phone.jpeg', c('lock', k='lock', wake=1, dow='금요일', dtext='10월 14일 금요일', time='6:40', clock='오전 6:40', **D22, notis=[
        N(.8, BL, '증', '증권', 'SOXL 고점 대비 <b>-90%</b>'), N(1.5, RD, 'N', '뉴스', '[속보] 미 물가 또 예상 상회'), N(2.2, BL, '증', '증권', '보유 종목 <b>-88%</b> 손실 중')]),
     c('acct88', k='acct', label='수익률 · 고점에 매수', **{'from': -84.0}, to=-88.5, sub='3,000만 원 → 345만 원', clock='오전 6:41', **D22)],
    ["2022년 10월의 새벽입니다. 손에 쥔 휴대폰이 울립니다.", "SOXL이 고점 대비 90% 떨어졌다는 알림입니다.",
     "10개월 전 고점에서 3,000만 원을 넣은 당신의 계좌에는, 345만 원이 남아 있습니다."], SRC, "[훅] 시점 화면 — 알림·계좌"))
sc.append(S([c('payday', k='big', pre='매달 첫 거래일', l1='오늘은', l2='[50만 원] 넣는 날', s2=84, clock='오전 6:42', **D22),
     c('choice0', k='choice', q='당신이라면 이번 달', opts=OPTS, at={0: .4, 1: 1.3, 2: 2.6, 3: 3.6}, clock='오전 6:43', **D22)],
    ["그리고 오늘은, 매달 50만 원씩 넣기로 한 날입니다.", "쉬시겠습니까, 평소대로 넣으시겠습니까. 아니면 2배, 3배로 더 넣으시겠습니까?"], SRC, "[훅] 질문"))
sc.append(S([c('myth', k='big', style='vn', pre='3배 레버리지 상품', l1='적립은', l2='[말이 안 된다]?', s2=92),
     c('runs', k='big', style='vn', pre='SOXL 투자 시나리오', l1='돌려 본 횟수', l2='[18,975번]', s2=128),
     c('promise', k='big', style='vn', pre='이 영상이 끝날 때쯤', l1='수익률', l2='[1위 시나리오] 공개', s2=92)],
    ["3배 레버리지 상품을 적립하는 건 말이 안 된다고들 합니다.", "그래서 SOXL 투자 시나리오를 1만 8,975번 돌려 봤습니다.",
     "이 영상이 끝날 때쯤, 수익률 1위 시나리오가 무엇이었는지 확인하시게 됩니다."], SRC, "[훅] [약속]"))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 밸류노트의 입장 (2026-12-01 11:29 대표) ─────────
sc.append(S([c('stance1', k='big', style='vn', l1='밸류노트는', l2='[가치투자]를 중시합니다', s2=80),
     c('stance2', k='big', style='vn', pre='SOXL은 3배 레버리지 상품', l1='적립을', l2='[권하지 않습니다]', s2=92),
     c('stance3', k='big', style='vn', pre='그래도 적립한다면', l1='어떤 결과가 나왔는지', l2='[시나리오]로 분석', s2=84)],
    ["밸류노트는 가치투자를 중시합니다.", "그래서 레버리지 상품인 SOXL의 적립을 권하지 않습니다.", "다만 적립했을 경우 어떤 결과가 나왔는지, 시나리오로 분석해 봤습니다."], SRC, "[입장] 가치투자 · 적립을 권하지 않음"))

# ───────── 1막: 단순 적립 16년 ─────────
SETUP = [['시작', '2010년 3월', 'SOXL 상장'], ['방법', '매달 첫 거래일 50만 원'], ['기간', '201개월'], ['넣은 돈', '1억 50만 원']]
sc.append(CH(S(['il_L261203d_calendar_desk.png', c('setup1', k='table', plain=1, title='계산 조건', rows=SETUP, vis=[0, 1], gap=.9),
     c('setup2', k='table', plain=1, title='계산 조건', rows=SETUP, vis=[0, 1, 2, 3], fresh=[2, 3], hi=[3], gap=.9)],
    ["먼저 가장 단순한 시나리오부터 보겠습니다.", "SOXL이 상장한 2010년 3월부터, 매달 첫 거래일에 50만 원씩 삽니다.", "지금까지 201개월, 넣은 돈은 모두 1억 50만 원입니다."], SRC, "[단순 적립] 조건"), "16년의 계좌"))
UP = [['2013', .36, '0.4억'], ['2015', .94, '0.9억'], ['2017', 4.7, '4.7억'], ['2019', 8.0, '8억'], ['2021.12', 42.1, '42억']]
sc.append(S([c('up', k='path', title='매달 50만 원 계좌의 평가액', sub='단위 억 원', pts=UP, hi=[4]),
     c('fall22', k='bars', title='10개월 사이', sub='매달 50만 원 계좌 · 억 원', items=[['2021년 12월', 42.1, '42억 원'], ['2022년 10월', 4.9, '4억 9천만 원']], hi=[1], gap=2.0),
     c('acct_full', k='acct', label='평가액 · 10개월 전 대비', **{'from': -62.0}, to=-88.5, sub='42억 원 → 4억 9천만 원', ref='2021년 12월', clock='오전 6:44', **D22)],
    ["이 계좌는 2021년 12월, 42억 원까지 불어났습니다.", "그리고 10개월 뒤인 2022년 10월에는 4억 9천만 원이 됩니다. 37억 원이 사라졌습니다.",
     "당신이 이 계좌의 주인이라면, 그달에도 50만 원을 넣을 수 있었을까요?"], SRC, "[단순 적립] 2021 → 2022"))
WAVE = [['2021.12', 42.1, '42억'], ['2022.10', 4.9, '4.9억', 'b'], ['2024.7', 47.5, '47억'], ['2025.4', 6.2, '6억', 'b'], ['2026.6', 235.9, '236억'], ['지금', round(NOW['val'] / 1e8, 1), f'{EOK}억', 'b']]
sc.append(S([c('wave1', k='bars', title='계속 넣었다면', sub='매달 50만 원 계좌 · 억 원', items=[['2022년 10월', 4.9, '4억 9천만 원'], ['2024년 7월', 47.5, '47억 원']], hi=[1], gap=1.8),
     c('wave2', k='bars', title='9개월 뒤', sub='매달 50만 원 계좌 · 억 원', items=[['2024년 7월', 47.5, '47억 원'], ['2025년 4월', 6.2, '6억 원']], hi=[1], gap=1.8),
     c('wave3', k='path', title='2021년 12월 ~ 지금', sub='매달 50만 원 계좌 · 억 원', pts=WAVE, hi=[4, 5]),
     c('three', k='big', style='vn', pre=f'1억 원을 넣어 {EOK}억 원', l1='그 사이 세 번', l2='[85% 넘게] 줄었다', s2=84)],
    ["계속 넣었다면, 계좌는 2024년 7월에 47억 원으로 돌아옵니다.", "2025년 4월에는 다시 6억 원으로 내려갑니다.",
     f"올해 6월에는 236억 원. 그리고 5개월이 지난 지금은 {EOK}억 원입니다.", f"1억 원을 넣은 계좌가 {EOK}억 원이 됐지만, 그 사이 세 번, 평가액이 85% 넘게 줄었습니다."], SRC, "[단순 적립] 세 번의 추락"))
sc.append(S([c('surprise', k='big', style='vn', l1='여기서', l2='[뜻밖의 숫자] 하나', s2=84),
     c('starts', k='big', style='vn', pre='투자를 시작한 시점을 바꿔서', l1='서로 다른 시작 달', l2='[165개]로 다시 계산', s2=88),
     c('allplus', k='big', style='vn', pre='3년 넘게 매달 넣은 계좌', l1='165개 중', l2='[165개]가 플러스', s2=92),
     c('worst13', k='bars', title='시작한 달에 따른 지금 수익률', sub='3년 넘게 넣은 계좌 165개', items=[['가장 나쁜 달', BMIN, f'+{BMIN}%'], ['가운데', BM, f'+{BM}%']], hi=[0], gap=1.8),
     c('q1', k='big', style='vn', l1='그렇다면 빠질 때', l2='[더 넣으면] 얼마나 좋아질까?', s2=64)],
    ["여기서 뜻밖의 숫자가 하나 나옵니다.", "투자를 시작한 시점을, 서로 다른 165개의 달로 바꿔서 다시 계산했습니다.", "3년 넘게 매달 넣은 계좌는, 어느 달에 시작했든 지금 전부 플러스였습니다.",
     f"고점 대비 {DD}% 빠진 지금 기준으로도 그렇습니다. 가장 나쁜 달에 시작한 계좌가 플러스 {BMIN}%입니다.", "그렇다면 빠질 때 더 넣으면, 얼마나 더 좋아질까요?"], SRC, "[단순 적립] 시작 달 165가지 + [R1]"))

# ───────── 2막: 더 넣는 규칙 ─────────
RULES = [['더 넣기 시작하는 낙폭', '-30% ~ -80%', '6단계'], ['넣는 금액', '평소의 2 ~ 5배'], ['두 단계 조합', '예: -50%에 2배, -70%에 3배'], ['시나리오 수', '114가지']]
sc.append(CH(S(['il_L261203d_notebook_calc_c.jpeg', c('rules1', k='table', plain=1, title='더 넣는 시나리오', rows=RULES, vis=[0, 1, 2], gap=.8),
     c('rules2', k='table', plain=1, title='더 넣는 시나리오', rows=RULES, vis=[0, 1, 2, 3], fresh=[3], hi=[3]),
     c('mult', k='big', style='vn', pre='시나리오 115가지 × 시작 시점 165개', l1='계산 횟수', l2='[18,975번]', s2=128)],
    ["이제 시나리오를 바꿔 봅니다.", "고점에서 30% 빠지면 2배, 50% 빠지면 3배.", "이런 식으로 더 넣는 시나리오 114가지를 만들었습니다.",
     "단순 적립까지 115가지 시나리오에 시작 시점 165개를 곱하면, 1만 8,975번의 계산이 됩니다."], SRC, "[시나리오] 114가지"), "115가지 시나리오"))
SHAL = [['단순 적립', BM, f'+{BM}%']] + [[f'{x}%에 2배', RM[f'{x}:2'], f"+{RM[f'{x}:2']}%"] for x in (-30, -40, -50, -60)]
sc.append(S([c('unexpected', k='big', style='vn', l1='결과는', l2='[예상과 달랐다]', s2=92),
     c('shallow', k='bars', title='시나리오별 수익률', sub='시작 시점 165개의 가운데 값', items=SHAL, hi=[0], gap=.7, lw=230),
     c('why1', k='big', style='vn', pre='더 넣기 시작한 뒤에도', l1='가격은', l2='[한참 더] 빠졌다', s2=88)],
    ["결과는 예상과 달랐습니다.", "고점에서 30%에서 60% 빠졌을 때 더 넣은 시나리오는, 단순 적립보다 수익률이 낮았습니다.", "더 넣기 시작한 뒤에도 가격이 한참 더 빠졌기 때문입니다."], SRC, "[시나리오] 얕은 구간은 단순 적립보다 낮았다"))
sc.append(S([c('half', k='big', style='vn', pre='상장 뒤 16년 가운데', l1='30% 넘게 빠져 있던 기간', l2='[55%]', s2=128),
     c('third', k='big', style='vn', pre='상장 뒤 16년 가운데', l1='50% 넘게 빠져 있던 기간', l2='[3분의 1]', s2=120),
     c('more21', k='big', style='vn', pre='반 토막 근처에서 산 물량', l1='그 뒤 1년 안에 보통', l2='[21% 더] 하락', s2=92)],
    ["SOXL은 상장 뒤 전체 기간의 절반 넘게, 고점보다 30% 넘게 빠져 있었습니다.", "전체 기간의 3분의 1은, 50% 넘게 빠져 있었습니다. SOXL에서 반 토막은 흔한 일이었습니다.",
     "실제로 반 토막 근처에서 산 물량은, 그 뒤 1년 안에 보통 21% 더 떨어졌습니다."], SRC, "[시나리오] 반 토막은 흔했다"))

# ───────── 반대 장면: 2022년 ─────────
sc.append(CH(S(['il_L261203d_sofa_3am_c.jpeg', c('mon22', k='mon', head='SOXL,<br>고점에서 반 토막', tick='2022년 1월 27일 · 고점 대비 -50%', **{'from': -44.0}, to=-50.2, clock='새벽 3:00', **D22J),
     c('double', k='big', pre='바닥이라고 보고', l1='이번 달부터', l2='[2배씩] 넣는다', s2=88, clock='새벽 3:05', **D22J),
     c('plunge22', k='plunge', heart=1, cap='2022년 1월 → 10월 · 고점 대비', **{'from': -50.2}, to=-90.5, clock='새벽 3:06', day='2022년 10월'),
     c('tl22', k='tline', title='반 토막에 산 가격을 되찾기까지', items=[[0, '2022.1.27', '-50% 돌파'], [.36, '2022.10.14', '저점 · 260일 뒤'], [1, '2024.1.23', '726일 뒤 회복']], hi=[2])],
    ["2022년 1월로 가 보겠습니다. 새벽 3시, 잠이 오지 않습니다.", "SOXL이 고점에서 반 토막이 났습니다.", "당신은 바닥이라고 보고, 그달부터 2배씩 넣기 시작합니다.",
     "그런데 가격은 거기서 81% 더 떨어집니다. 바닥까지 260일이 걸렸습니다.", "반 토막에 산 가격을 되찾은 건 726일 뒤, 2024년 1월이었습니다."], SRC, "[2022] 반 토막에서 2배 + [R2]"), "2022년"))
X50 = [['2010', '36일'], ['2011', '86일'], ['2015', '7일'], ['2016', '49일'], ['2018', '77일'], ['2020', '72일'], ['2022', '726일'], ['2024.4', '6일'], ['2024.8', '425일'], ['2026.7', '진행 중']]
sc.append(S([c('x50a', k='table', plain=1, title='반 토막을 지난 10번 · 앞의 5번', sub='그 가격을 되찾기까지', rows=X50[:5], gap=.35),
     c('x50b', k='table', plain=1, title='반 토막을 지난 10번 · 뒤의 5번', sub='그 가격을 되찾기까지', rows=X50[5:], hi=[1, 3], gap=.35),
     c('x50c', k='big', style='vn', pre='7월 16일 반 토막 통과', l1='10번째가', l2='바로 [지금]', s2=96)],
    ["SOXL이 고점 대비 반 토막을 지나간 건 지금까지 10번입니다.", "7번은 3개월 안에 그 가격을 되찾았습니다. 하지만 2번은 1년 넘게 걸렸습니다.", "그리고 10번째가 바로 지금입니다."], SRC, "[2022] 반 토막 10번"))

# ───────── 80% 구간 ─────────
DEEP = [['단순 적립', BM, f'+{BM}%']] + [[f'{a}%에 {b}배', RM[f'{a}:{b}'], f"+{RM[f'{a}:{b}']}%"] for a, b in ((-70, 3), (-80, 3), (-80, 5))]
sc.append(CH(S([c('notyet', k='big', style='vn', l1='그럼 더 넣는 건', l2='[소용없었을까?]', s2=88),
     c('deep0', k='big', style='vn', pre='더 넣는 기준을', l1='고점 대비', l2='[-80%]로', s2=128),
     c('deep', k='bars', title='시나리오별 수익률', sub='시작 시점 165개의 가운데 값', items=DEEP, hi=[2, 3], gap=.8, lw=230),
     c('top8', k='big', style='vn', pre='115가지 시나리오 가운데', l1='수익률 상위 8개', l2='전부 [-80% 구간]', s2=88),
     c('rank1', k='big', style='vn', pre='수익률 1위 시나리오', l1='80% 넘게 빠졌을 때만', l2='[5배] 넣기', s2=112),
     c('small', k='big', style='vn', pre='차이는 크지 않다', l1=f'{BM}%', l2=f"→ [{RM['-80:5']}%]", s2=120)],
    ["그럼 더 넣는 건 소용이 없었을까요? 아직 아닙니다.", "더 넣는 기준을 고점 대비 80%로 내리자 결과가 달라졌습니다.", "80% 넘게 빠졌을 때만 더 넣은 시나리오가 단순 적립을 앞섰습니다.",
     "115가지 시나리오 가운데 수익률 상위 8개가, 전부 80% 구간에서 더 넣는 시나리오였습니다.", "수익률 1위는, 80% 넘게 빠졌을 때만 5배를 넣는 시나리오였습니다.", f"다만 차이는 크지 않습니다. {BM}%와 {RM['-80:5']}%입니다."], SRC, "[80%] 깊은 구간만 앞섰다"), "80% 구간"))
LOT = [['-30 ~ -50%', '65%'], ['-50 ~ -70%', '81%'], ['-70 ~ -80%', '95%'], ['-80% 이하', '100%']]
LT = dict(title='그날 산 물량의 1년 뒤', sub='플러스였던 비율')
sc.append(S([c('lot0', k='big', style='vn', pre='상장 뒤 모든 거래일', l1='빠진 폭에 따라', l2='[1년 뒤]를 세어 봤다', s2=76),
     c('lot1', k='table', plain=1, rows=LOT, vis=[0], hi=[0], **LT), c('lot2', k='table', plain=1, rows=LOT, vis=[0, 1, 2], fresh=[1, 2], hi=[2], gap=1.6, **LT),
     c('lot3', k='table', plain=1, rows=LOT, vis=[0, 1, 2, 3], fresh=[3], hi=[3], **LT)],
    ["이유는 이 표에 있습니다. 빠진 폭에 따라, 그날 산 물량이 1년 뒤 어떻게 됐는지 전부 세어 봤습니다.", "30%에서 50% 빠진 날 샀다면, 1년 뒤 플러스일 확률은 65%였습니다.",
     "50%에서 70% 구간은 81%, 70%에서 80% 구간은 95%로 올라갑니다.", "80% 넘게 빠진 날은 159일 있었는데, 1년 뒤 전부 플러스였습니다."], SRC, "[80%] 빠진 폭별 1년 뒤"))
sc.append(S([c('three80', k='tline', title='고점 대비 -80%를 넘은 때', items=[[0, '2020.3', '첫 번째'], [.4, '2022.6', '두 번째'], [.85, '2025.4', '세 번째']], hi=[0, 1, 2], note='16년 동안 3번'),
     c('more52', k='bars', title='-80% 아래에서 물탄 뒤 1년 안 추가 하락', sub='159일', items=[['보통', 14, '-14%'], ['최악', 52, '-52%']], hi=[1], gap=1.8)],
    ["다만 80% 넘게 빠진 건 16년 동안 세 번뿐입니다. 2020년, 2022년, 2025년입니다.", "그리고 그날 물타고도, 보통 14%, 최악의 경우 52% 더 빠졌습니다."], SRC, "[80%] 세 번뿐 · 사고도 더 빠졌다"))

# ───────── 회복까지 걸린 날 ─────────
REC = [['방치', 900, '900일'], ['매달 50만 원', 754, '754일'], ['-50%부터 2배', 714, '714일'], ['-70%부터 3배', 564, '564일'], ['-80%에만 5배', 530, '530일']]
RT = dict(title='원금을 되찾기까지', sub='2021년 12월 고점에 3,000만 원 · 원화 평가액', lw=270)
SRCR = SRC + ' · 원금 회복은 원화로 환산한 평가액이 넣은 돈을 넘은 날'
sc.append(CH(S([c('back0', k='acct', label='수익률 · 고점에 매수', **{'from': -84.0}, to=-88.5, sub='3,000만 원 → 345만 원', clock='오전 6:41', **D22),
     c('rec1', k='bars', items=REC[:1], hi=[0], **RT), c('rec2', k='bars', items=REC[:2], hi=[1], fresh=[1], gap=1.2, **RT), c('rec3', k='bars', items=REC[:3], hi=[2], fresh=[2], gap=1.0, **RT),
     c('rec4', k='bars', items=REC[:4], hi=[3], fresh=[3], gap=.8, **RT), c('rec5', k='bars', items=REC, hi=[4], fresh=[4], gap=.7, **RT)],
    ["이제 맨 처음의 계좌로 돌아가겠습니다. 2021년 12월 고점에 3,000만 원을 넣은 계좌입니다.", "아무것도 하지 않았다면, 원금을 되찾는 데 900일이 걸렸습니다.", "매달 50만 원씩 넣었다면 754일입니다.",
     "50% 빠진 뒤부터 2배씩 넣었다면 714일. 큰 차이가 없습니다.", "70% 빠진 뒤부터 3배씩 넣었다면 564일로 줄어듭니다.", "80% 빠진 뒤에만 5배씩 넣었다면 530일. 방치한 계좌보다 1년 빨랐습니다."], SRCR, "[회복] 2021년 고점 계좌 + 콜백 + [R3]"), "회복까지 걸린 날"))
REC24 = [['방치', 559, '559일'], ['매달 50만 원', 475, '475일'], ['-80%에만 5배', 454, '454일']]
sc.append(S([c('r24a', k='big', style='vn', pre='같은 계산을', l1='2024년 7월 고점', l2='[3,000만 원] 계좌로', s2=76),
     c('r24b', k='bars', title='원금을 되찾기까지', sub='2024년 7월 고점에 3,000만 원 · 원화 평가액', items=REC24, hi=[2], gap=.9, lw=270),
     c('r24c', k='big', style='vn', pre='이번엔 차이가', l1='단', l2='[3주]', s2=128),
     c('deeplong', k='big', style='vn', l1='깊이 빠지고 오래 머물수록', l2='더 넣은 [효과가 컸다]', s2=72)],
    ["2024년 7월 고점에 넣은 계좌로도 해 봤습니다.", "방치는 559일, 단순 적립은 475일, 80%에서 5배는 454일이었습니다.", "이번엔 차이가 3주뿐입니다. 80% 아래에 머문 기간이 짧았기 때문입니다.",
     "깊이 빠지고, 그 구간에 오래 머물수록, 더 넣은 효과가 컸습니다."], SRCR, "[회복] 2024년 고점 계좌"))

# ───────── 검증 (가짜 결말) ─────────
sc.append(CH(S([c('answer', k='big', style='vn', l1='그럼 1위 시나리오가', l2='[정답]일까?', s2=96),
     c('fit', k='big', style='vn', pre='이 시나리오들은', l1='과거에 맞춰', l2='[고른] 것', s2=92),
     c('split', k='tline', title='테스트', items=[[0, '2010', '여기까지로 고르고'], [.6, '2019', ''], [1, '2026', '여기에 써 본다']], hi=[2]),
     c('best19', k='big', style='vn', pre='2019년까지의 1위', l1='30% 빠지면', l2='[5배] 넣는 시나리오', s2=84),
     c('rank107', k='big', style='vn', pre='2020년 이후 · 115가지 시나리오 가운데', l1='그 시나리오의 순위', l2='[107위]', s2=128),
     c('nomemo', k='big', style='vn', l1='과거의 1위 시나리오', l2='다음 구간에선 [거의 꼴찌]', s2=64)],
    ["그럼 이 1위 시나리오가 정답일까요? 아직 남았습니다.", "이 시나리오들은 과거에 맞춰 고른 것입니다. 그래서 테스트를 하나 했습니다.", "2019년까지의 기록만으로 1위 시나리오를 고르고, 2020년 이후에 그대로 써 봤습니다.",
     "2019년까지의 1위는, 30% 빠지면 5배 넣는 시나리오였습니다.", "이 시나리오는 2020년 이후, 115가지 시나리오 가운데 107위였습니다.", "과거의 1위 시나리오가 다음 구간에서는 거의 꼴찌였습니다. 공식처럼 외우면 안 되는 이유입니다."], SRC, "[검증] 가짜 결말 · 2019년까지 1등 → 107등"), "검증"))

# ───────── 닷컴 가상 계좌 ─────────
DOT = [['2000년 3월', 64.0, '64만 달러'], ['2008년 11월', .38, '3,809달러']]
sc.append(CH(S(['il_L261203d_crt_office_2000_c.jpeg', c('nodot', k='big', style='vn', pre='SOXL 상장 2010년', l1='닷컴 버블은', l2='[겪은 적 없다]', s2=96),
     c('synth', k='table', plain=1, title='가상 상품', rows=[['따라가는 지수', '필라델피아 반도체 지수'], ['움직임', '하루 등락의 3배'], ['넣는 돈', '1995년부터 매달 500달러']], gap=.9),
     c('dot1', k='bars', title='가상 계좌 · 2000년 3월', sub='만 달러', items=[['넣은 돈', 3.15, '3만 1,500달러'], ['평가액', 64.0, '64만 달러']], hi=[1], gap=1.6),
     c('dot2', k='bars', title='가상 계좌 · 8년 뒤', sub='만 달러', items=DOT, hi=[1], gap=1.8),
     c('dot3', k='acct', label='수익률 · 넣은 돈 8만 3,500달러', **{'from': -40.0}, to=-95.4, sub='8만 3,500달러 → 3,809달러', ref='넣은 돈', tk='가상 3배 상품', tkd='지수 등락의 3배', day='2008년 11월', clock='밤 11:00')],
    ["테스트를 하나 더 했습니다.", "SOXL은 2010년에 나와서, 닷컴 버블을 겪은 적이 없습니다.", "그래서 반도체 지수를 3배로 따라가는 가상 상품에, 1995년부터 매달 500달러씩 넣어 봤습니다.",
     "2000년 3월, 넣은 돈 3만 1,500달러는 64만 달러가 됩니다. 20배입니다.", "8년 뒤인 2008년 11월, 이 계좌에는 3,809달러가 남습니다.", "넣은 돈은 8만 3,500달러였습니다. 95%가 사라졌습니다."], SRCD, "[닷컴] 가상 계좌 + [R4]"), "2000년에 있었다면"))
sc.append(S([c('dot4', k='bars', title='빠질 때 더 넣는 시나리오도', sub='가상 계좌 최악의 손실률', items=[['단순 적립', 97.6, '-97.6%'], ['-50%에 2배, -70%에 3배', 97.2, '-97.2%']], hi=[1], gap=1.6),
     c('dot5', k='big', style='vn', pre='2000년 12월부터', l1='원금 아래에 있던 기간', l2='[9년] 넘게', s2=112),
     c('because', k='big', style='vn', pre='지난 16년의 숫자는', l1='반도체가 결국', l2='[다시 올랐기 때문]', s2=80)],
    ["빠질 때 더 넣는 시나리오도 같았습니다. 더 넣은 만큼 더 잃었습니다.", "계좌는 2000년 12월부터 9년 넘게 원금 아래에 있었습니다.", "지난 16년의 숫자는, 반도체가 결국 다시 올랐기 때문에 나온 숫자입니다."], SRCD, "[닷컴] 규칙도 통하지 않았다"))

# ───────── 지금 ─────────
FALL = [['2021년 12월 → 2022년 10월', '10개월 · -90.5%'], ['2024년 7월 → 2025년 4월', '9개월 · -88.4%'], ['2026년 6월 → 11월', '5개월 · -89.7%']]
FT = dict(title='고점에서 저점까지', sub='걸린 기간 · 고점 대비 최대 낙폭 (종가)')
# 2026-12-03 00:32 대표 "저점이 20몇 불이었는데, 저점 대비 지금 얼마 상승했고 다시 좀 하락했다 — 현재 상황을 한 번만": 장중 저점 → 12/1 반등 → 다시 밀림
RB = [[f"{LOW['date_ko']} 장중 저점", LOW['price'], f"{LOW['price']:.2f}달러"], [f"{PK2['date_ko']} 종가 · +{UP2}%", PK2['price'], f"{PK2['price']:.2f}달러"],
      [f"{NOW['date_ko']} 종가 · {BACK}%", NOW['price'], f"{NOW['price']:.2f}달러"]]
RBT = dict(title='11월 저점 뒤', sub='SOXL 주가', lw=300)
sc.append(CH(S(['il_L261203d_bus_morning_c.jpeg', c('now_lock', k='lock', dow='', dtext='오늘', time='7:10', notis=[N(.8, BL, '증', '증권', f'SOXL <b>300달러 → {P}달러</b>'), N(1.6, BL, '증', '증권', f'고점 대비 <b>-{DD}%</b>')], **DNOW),
     c('low24', k='big', style='vn', pre=f"{LOW['date_ko']} 장중", l1=f"{int(LOW['price'])}달러대", l2=f"고점 대비 [{LOW['dd']:.0f}%]", s2=104),
     c('reb1', k='bars', items=RB, vis=[0, 1], fresh=[1], hi=[1], gap=1.2, **RBT),
     c('reb2', k='bars', items=RB, vis=[0, 1, 2], fresh=[2], hi=[2], **RBT),
     c('reb3', k='big', style='vn', l1='반등의 시작인지는', l2='[아무도 모른다]', s2=92),
     c('fall1', k='table', plain=1, rows=FALL, vis=[0, 1], gap=1.4, **FT), c('fall2', k='table', plain=1, rows=FALL, vis=[0, 1, 2], fresh=[2], hi=[2], **FT),
     c('fourth', k='tline', title='고점 대비 -80%를 넘은 때', items=[[0, '2020.3', ''], [.36, '2022.6', ''], [.76, '2025.4', ''], [1, '2026.11.5', '네 번째']], hi=[3]),
     c('two', k='table', plain=1, title='-80% 아래에서 산 뒤', rows=[['지난 16년 · 세 번', '1년 뒤 전부 플러스'], ['닷컴 가상 계좌', '9년 넘게 원금 아래']], hi=[1], gap=1.6),
     c('nobody', k='big', style='vn', l1='이번이 어느 쪽인지는', l2='[누구도 모른다]', s2=84)],
    ["이제 오늘입니다.", f"SOXL은 6월 300달러에서 {NOW['date_ko']} {P}달러대, 고점 대비 마이너스 {DD}%입니다.",
     f"{LOW['date_ko']} 장중에는 {int(LOW['price'])}달러대까지 떨어졌습니다. 고점 대비 마이너스 {-LOW['dd']:.0f}%입니다.",
     f"그리고 {PK2['date_ko']}, {int(PK2['price'])}달러대로 마감했습니다. 저점에서 {UP2}% 오른 겁니다.",
     f"그런데 바로 다음 날, 다시 {P}달러대로 밀렸습니다.", "이것이 반등의 시작인지는 아무도 모릅니다.",
     "앞선 두 번의 큰 하락은 9개월에서 10개월에 걸쳐 천천히 내려갔고, 고점 대비 최대 90%까지 빠졌습니다.", "이번에는 5개월 만에 같은 깊이까지 내려왔습니다.", "80% 선을 넘은 건 11월 5일입니다. 16년 동안 네 번째입니다.",
     "아까 본 표에서, 지난 세 번은 이 구간에서 산 물량이 1년 뒤 모두 플러스였습니다.", "닷컴 때의 가상 계좌는 달랐습니다. 이번이 어느 쪽인지는 누구도 모릅니다."], SRC + ' · 장중 저점은 야후 파이낸스 일별 저가 · ' + SRCD, "[지금] 장중 저점 → 반등 → 다시 밀림 · 네 번째 -80%"), "지금"))

# ───────── SOXS 맛보기 ─────────
sc.append(CH(S([c('soxs0', k='big', style='vn', pre='하나만 더', l1='내릴 때 버는', l2='[SOXS]를 적립하면?', s2=84),
     c('soxs1', k='bars', title='SOXS 매달 50만 원 · 16년', sub='만 원', items=[['넣은 돈', 10050, '1억 50만 원'], ['지금 평가액', SXM, f'{SXM}만 원']], hi=[1], gap=1.8),
     c('soxs2', k='big', style='vn', pre='2010 ~ 2026년 17개 연도 가운데', l1='SOXS가 오른 해', l2='[2022년] 한 번', s2=96),
     c('soxs3', k='big', style='vn', l1='SOXS는', l2='[적립하는 상품이 아니다]', s2=72)],
    ["하나만 더 보겠습니다. 내릴 때 버는 SOXS를 적립하면 어떨까요?", f"같은 방법으로 16년을 넣은 계좌에는, 1억 50만 원 가운데 {SXM}만 원이 남았습니다.", "17개 연도 가운데 SOXS가 오른 해는 2022년 한 번뿐입니다.", "SOXS는 적립하는 상품이 아닙니다."],
    '밸류노트 계산 · 야후 파이낸스 SOXS 일별 수정 주가 2010-03~' + DATE_SRC + ' 종가 · 원화 환산', "[SOXS] 맛보기"), "SOXS"))

# ───────── 계기판 ─────────
GSRC = '밸류노트 반도체 바닥 계기판 과거 대입 2026-11-24 · 계기판 ' + NOW['gauge']['date'] + ' · 야후 파이낸스 SOXL 2011~2026'
SIG = [['실적', '악재에도<br>안 빠질 때'], ['가격', '예상 PER<br>12배 이하'], ['기간', '고점 뒤<br>253일'], ['공포', '공포 지수<br>30 넘긴 뒤 진정'], ['금리', '10년물 금리<br>정점 뒤 하락']]
G2 = [['2011년', '-22%'], ['2016년', '+365%'], ['2018년', '+232%'], ['2022년', '+88%']]
sc.append(CH(S([c('g0', k='big', style='vn', pre='마지막으로', l1='빠진 폭 말고', l2='[다른 기준] 하나', s2=84),
     c('g_intro', k='gauge', title='반도체 바닥 신호', sub='매일 자동 갱신', sig=SIG, gap=.55, intro=1),
     c('g2', k='table', title='신호 2개가 처음 켜진 날 샀다면', sub='SOXL 1년 뒤 · 과거에 대입한 결과', rows=G2, hi=[0], gap=.9),
     c('gcave', k='big', style='vn', pre='과거 바닥을 보고 만든 신호', l1='과거 성적이', l2='[좋게 나오는 건 당연]', s2=72),
     c('g_now', k='gauge', title='반도체 바닥 신호, 지금', sub=NOW['gauge']['date_ko'] + ' 기준', sig=SIG, still=1, on=NOW['gauge']['on'], ont=1.2)],
    ["마지막으로, 빠진 폭 말고 다른 기준을 하나 보여 드리겠습니다.", "밸류노트가 매일 확인하는 반도체 바닥 신호 5가지입니다.", "과거에 대입해 보면, 신호가 2개 켜진 날 산 물량은 4번 중 3번, 1년 뒤 플러스였습니다.",
     "다만 과거 바닥을 보고 만든 신호라, 과거 성적이 좋게 나오는 점은 감안하셔야 합니다.", f"{NOW['gauge']['date_ko']}에는 5개 중 {len(NOW['gauge']['on'])}개가 켜졌습니다. 2011년처럼 그 뒤 더 빠진 적도 있습니다."], GSRC, "[계기판] 미끼 + [R5]"), "바닥 신호"))
sc.append(S(['app_semi_L261207.mp4'], ["신호가 바뀔 때 알림을 받고 싶은 분은 설명란의 링크를 확인해 주세요."], '', "[계기판] 안내 1회"))

# ───────── 정리 · 북엔드 ─────────
SUM = [['-30 ~ -60%에서 더 넣기', '단순 적립보다 낮았다'], ['1위 · -80%에서만 5배', '회복도 최대 1년 빨랐다'], ['닷컴 버블 가상 계좌', '어떤 시나리오도 -95%']]
# ───────── 2026년 상승은 달랐다 (2026-12-01 11:34 대표 "반드시 넣어 줘") ─────────
BOOM = [['2022년 10월 → 2024년 7월', 9.7, '약 10배'], ['2025년 4월 → 2026년 6월', 38.0, '약 38배']]
BT = dict(title='저점에서 고점까지 계좌가 불어난 폭', sub='매달 50만 원 계좌 평가액', lw=400)
sc.append(CH(S([c('boom0', k='big', style='vn', pre='정리하기 전에', l1='반드시 짚을 것', l2='[2026년의 상승]', s2=92),
     c('boom1', k='bars', items=BOOM[:1] + [['', 38.0, '']], vis=[0], **BT), c('boom2', k='bars', items=BOOM, hi=[1], fresh=[1], **BT),
     c('boom3', k='big', style='vn', pre='오늘 본 수익률에는', l1='이 상승이', l2='[들어 있습니다]', s2=92),
     c('boom4', k='big', style='vn', l1='같은 폭이 반복된다고', l2='[보면 안 됩니다]', s2=88)],
    ["정리하기 전에, 한 가지는 반드시 짚어야 합니다.", "2022년 저점에서 2024년 고점까지, 이 계좌는 약 10배가 됐습니다.", "그런데 2025년 저점에서 올해 6월 고점까지는 약 38배였습니다.",
     "오늘 본 수익률에는 2026년의 이 상승이 들어 있습니다.", "그동안의 상승과는 폭이 달랐습니다. 같은 폭이 반복된다고 보면 안 됩니다."], SRC, "[주의] 2026년 상승은 그간의 상승과 달랐다"), "2026년의 상승"))

sc.append(CH(S([c('sum1', k='table', plain=1, title='계산 결과', rows=SUM, vis=[0], hi=[0]), c('sum2', k='table', plain=1, title='계산 결과', rows=SUM, vis=[0, 1], fresh=[1], hi=[1]),
     c('sum3', k='table', plain=1, title='계산 결과', rows=SUM, vis=[0, 1, 2], fresh=[2], hi=[2]),
     c('view', k='big', style='vn', pre='여기서부터는 밸류노트의 해석', l1='얼마를 더 넣을지보다', l2='[9년 묶여도 되는 돈]인가', s2=68)],
    ["정리하겠습니다. 30%에서 60% 빠졌을 때 더 넣은 시나리오는 단순 적립보다 못했습니다.", "수익률 1위는 80% 넘게 빠졌을 때만 5배를 넣는 시나리오였고, 회복도 최대 1년 빨랐습니다.", "그리고 닷컴 버블 같은 장에서는 어떤 시나리오도 통하지 않았습니다.",
     "여기서부터는 밸류노트의 해석입니다. 얼마를 더 넣을지보다, 그 돈이 9년 묶여도 되는 돈인지가 먼저입니다."], SRC + ' · ' + SRCD, "[정리] 사실과 해석"), "정리"))
sc.append(S(['il_L261203d_window_night.png', c('today', k='big', pre='매달 첫 거래일', l1='오늘은', l2='[50만 원] 넣는 날', s2=84, **DNOW),
     c('acct_now', k='acct', label='SOXL · 고점 대비', **{'from': -80.0}, to=NOW['dd'], sub=f'300달러 → {P}달러', ref='6월 고점', **DNOW),
     c('choice9', k='choice', q='당신이라면 오늘', opts=OPTS, at={0: .3, 1: .7, 2: 1.1, 3: 1.5}, **DNOW)],
    ["다시 처음의 질문입니다.", "오늘은 매달 50만 원씩 넣기로 한 날입니다.", f"계좌는 고점 대비 마이너스 {DD}%입니다.", "당신이라면 오늘, 얼마를 넣으시겠습니까?"], SRC, "[북엔드] 다시 1인칭 화면 — 첫 질문으로"))
sc.append(S([c('ask', k='big', style='vn', l1='여러분의 선택은?', l2='[댓글]로 남겨 주세요')],
    ["여러분의 선택을 댓글로 남겨 주세요."], '', "[마무리] 질문"))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

TITLE = "SOXL 투자 시나리오 18,975번 돌려 봤습니다 | 수익률 1위 물타기 시나리오"
base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json', encoding='utf-8'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
# 2026-12-03 00:32 대표 "인트로하고 메인이 조금 지루해서 맨날 하는 것 같아서 — 우리가 직접 만든 것 중 더 긴박한 거": 자체 제작(Suno) 곡으로 바꾼다
#  인트로 = own/intro_conspiracy (금리 편에서 쓴 큰 베이스 시각 그대로), 본편 = own/bed_tension b1 → b2 → a (본편에서 처음 씀, M4 보다 2.5dB 작아 +3dB)
spec['music'] = {"intro": "social/music/own/intro_conspiracy.mp3", "intro_offset": 0.0, "end_on_logo": True,
                 "bed": ["social/music/own/bed_tension_b1.mp3@0", "social/music/own/bed_tension_b2.mp3@0", "social/music/own/bed_tension_a.mp3@0"],
                 "hits": [0.09, 5.85, 11.31, 16.9, 23.75, 26.91, 31.46, 34.97, 38.13, 41.1, 44.93, 49.48, 55.05, 58.4, 63.99, 67.29, 70.1, 75.91, 81.2, 86.26],
                 "bed_gain_db": 3.5, "bed_hp": 120,
                 "note": "2026-12-03 대표 '맨날 하는 것 같다, 더 긴박하게' → 인트로 intro_conspiracy · 본편 bed_tension_b1·b2·a (모두 자체 제작)",
                 "intro_by_owner": "2026-12-03 00:32 대표: 인트로하고 메인이 조금 지루해서 맨날 하는 것 같아서 조금 더 우리가 직접 만들었던 것 중에 조금 더 긴박하게 할 만한 거 있나?"}
spec.update({
 "id": "L261203-soxl-dca", "company": "SOXL", "no_data": True, "series": "SOXL", "plan": "P261203-soxl-dca",
 "scheduled_at": "2026-12-03T11:30:00+09:00", "manual": True,
 "opening": "2022년 10월 새벽 알림 → 3,000만 원이 345만 원 → 오늘은 50만 원 넣는 날 → 쉴까, 평소대로, 2배, 3배?",
 "hook_type": "시점 화면(2인칭) + 되돌려 보기",
 "endscreen_target": "L261123-soxl-3", "endscreen_also": "L261126-son",
 "title": TITLE, "doc_title": "SOXL 투자 시나리오 18,975번",
 "title_en": "We ran 18,975 SOXL investing scenarios. The best-performing buy-the-dip scenario over 16 years",
 "description_head": "SOXL 투자 시나리오를 1만 8,975번 돌려 봤습니다. 상장 뒤 16년 치 기록에, 빠질 때 더 넣는 시나리오 115가지와 서로 다른 시작 시점 165개를 대입했습니다.\n수익률 1위 시나리오는 무엇이었는지, 더 넣고도 더 빠진 2022년, 닷컴 버블에 이 상품이 있었다면 어땠을지까지 숫자로 보여 드립니다.\n밸류노트는 가치투자를 중시합니다. 레버리지 상품인 SOXL의 적립을 권하지 않으며, 적립했을 경우의 시나리오를 분석한 영상입니다. 예측하지 않고, 있었던 숫자만 보여 드립니다.\n\n📟 반도체 바닥 신호(매일 자동 갱신) 👉 valuenote.co.kr/semi",
 "description_en": "SOXL has fallen " + str(DD) + "% from its peak (" + NOW['date'] + " close). We ran 18,975 backtests over its 16-year history (115 scenarios x 165 start months) to see when buying more on the way down actually shortened the recovery, when it did not, and what a simulated 3x semiconductor product would have done through the dot-com crash. No forecasts, only recorded numbers. Not investment advice. Account and phone screens are reconstructions.",
 "pinned_comment": "여러분이라면 오늘 얼마를 넣으시겠습니까? 댓글로 남겨 주세요.\n📟 반도체 바닥 신호(매일 자동 갱신) 👉 valuenote.co.kr/semi\n\n※ 계좌·휴대폰 화면은 재구성 화면입니다. 숫자는 야후 파이낸스 일별 수정 주가를 원화로 환산해 밸류노트가 계산했습니다(적립은 2026년 11월까지, 평가는 " + NOW['date_ko'] + " 종가 기준, 세금·수수료·환전 비용 제외). 닷컴 구간은 반도체 지수로 만든 가상 계산입니다. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["수익률 1위 시나리오", "더 넣고도 더 빠진 경우", "닷컴 버블에 있었다면"],
 "viewer_question": "SOXL 물타기, 어떤 시나리오의 수익률이 가장 높았나",
 "tags": ["SOXL", "SOXL 주가", "SOXL 전망", "SOXL 적립식", "SOXL 물타기", "SOXS", "반도체", "레버리지 ETF", "적립식 투자", "TQQQ", "엔비디아", "삼성전자", "SK하이닉스"],
 "search_keywords": ["SOXL 적립식", "SOXL 물타기", "SOXL 주가 전망", "레버리지 ETF 적립", "SOXS"],
 "sources": ["밸류노트 계산(Supabase vn-dca-lab · vn-dca-lab2 2026-11-30, vn-dca-lab-asof " + NOW['date'] + " 종가)", "야후 파이낸스 SOXL·SOXS·SOXX·필라델피아 반도체 지수·원/달러 일별 시세(" + NOW['date'] + " 종가, 장중 저점은 일별 저가)", "밸류노트 반도체 바닥 계기판(" + NOW['gauge']['date'] + ") · 과거 대입(2026-11-24)"],
 "format_note": "v1 2026-12-01 대표 — 되돌려 보기 형식 1호. 단순 적립이 아니라 '얼마나 빠졌을 때 더 넣었나'를 18,975번 계산. 2인칭 시점 화면은 훅·2022년·닷컴·오늘 네 곳. SOXS는 끝에 맛보기, 마지막에 계기판. 원음 없음(1차).",
 "voice_speed": base.get("voice_speed", 1.03), "photo_lift": 1.25,
 "thumb": {"photo": "il_base_trader_red.jpeg", "focus_x": 0.5, "l1": "SOXL 18,975번", "l2": "물타기 1위 시나리오", "pos": "left"},
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(CL, open(CLIPS_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
used = sorted(set(re.findall(r'"(' + PRE + r'[^"]+)\.mp4"', json.dumps(sc, ensure_ascii=False))))
assert set(used) == set(CL), (set(used) ^ set(CL))
longl = [(round(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) / 6.1 + .35, 1), l[:26]) for s in sc if len(s['v'].get('cuts', [])) > 1 or any(str(x.get('lib', '')).startswith(PRE) for x in s['v'].get('cuts', [])) for l in s['lines']]
print('7.6초 넘는 줄:', [x for x in longl if x[0] > 7.6])
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc for l in s['lines'])
nl = sum(len(s['lines']) for s in sc)
print('scenes', len(sc), 'clips', len(CL), 'lines', nl, 'est_sec', round(narr / 6.1 + .35 * nl), 'min', round((narr / 6.1 + .35 * nl) / 60, 2))
