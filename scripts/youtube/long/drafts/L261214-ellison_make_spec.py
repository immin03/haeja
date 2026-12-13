import json, os, re, subprocess
# 래리 엘리슨 — 담보로 잡힌 세계 1위 부자 (2026-12-13 대표 13:56~13:58 "손정의 같은 인물 + AI 버블로 하나 더 · Just In Time처럼 한 명으로 쭉 · 렌더는 잔 실수 없이")
# 기획: 프로젝트 문서 claude/youtube/drafts/P261214-ellison-plan.md
# 원칙: 따옴표는 실제 발언만 · 강제 매도 단정 금지(대출 조건 비공개, 이사회 설명 포함) · 실제 영상+한국어 자막 · 매수·매도 판단 없음 · 원화는 1달러 1,328원(12/11 종가)
# 주의: 원고 작성자(Claude)는 앤트로픽이 만든 모델 — 오픈AI·오라클 관련 내용은 보도된 사실만(설명란 고지)
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261214-ellison'
OUT = HJ + f'/scripts/youtube/long/' + os.environ.get('SPEC_DIR', 'staging') + f'/{ID}.json'   # 실제 영상 도착 전에는 staging, 도착·관문 통과 뒤 SPEC_DIR=specs
HERE = os.path.dirname(os.path.abspath(__file__))
PENDING = set()

def G(stem):
    for ext in ('.png', '.jpg', '.jpeg', '.webp', '.mp4'):
        if os.path.exists(LIB + stem + ext): return stem + ext
    PENDING.add(stem); return stem + '.png'

CROP = {}
def V(name, start, dur):   # 실제 영상(소리 없이) 구간 — 같은 원본도 구간마다 다른 파일
    out = f"{name}__{int(start)}_{int(dur)}.mp4"
    if not os.path.exists(LIB + out):
        if not os.path.exists(LIB + name + ".mp4"):
            PENDING.add(name + ".mp4"); PENDING.add(out); return out
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", LIB + name + ".mp4", "-t", str(dur), "-an",
                        "-vf", CROP.get(name, "") + "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2" + (",split[a][b];[b]crop=150:90:1112:30,boxblur=14[bl];[a][bl]overlay=1112:30" if False else ""), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", LIB + out], check=True)
    return out

def cut(*names):
    r = []
    for n in names:
        n = n if '.' in n else G(n)
        if not any(p in n for p in PENDING): assert os.path.exists(LIB + n), ('missing', n)
        r.append({"lib": n}); USED.add(n)
    return r

POOLS = {"story": []}   # 자동 채움 없음 — 화면은 아래 CUTS 로 문장마다 직접 지정
USED = set()
NOTE_POOL = []
# 청문회 화면(소리 없이) 조각: 요청한 원음 클립에서 원음으로 쓰는 구간을 뺀 나머지를 6초씩 — 같은 조각은 한 번만
CLIP_DUR = {}
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261214-ellison_sots.json')))
_BUSY = {}
for _c in _SOTS0.values(): _BUSY.setdefault(_c['clip'][:-4], []).append((_c['start'] - 1, _c['start'] + _c['dur'] + 1))
BR_USED = set()
DEFAULT_BR = [[]]
EXPLICIT = set(re.findall(r'"((?:il|ai|commons)_[A-Za-z0-9_]+\.(?:png|jpe?g))"', open(os.path.abspath(__file__), encoding='utf-8').read().split('\nsc = []')[1]))
def BR(names):
    for n in names:
        t = 2
        while t + 6 <= CLIP_DUR[n] - 1:
            if (n, t) not in BR_USED and all(not (t < b and t + 6 > a) for a, b in _BUSY.get(n, [])):
                BR_USED.add((n, t)); return V(n, t, 6)
            t += 7
    return None
def VX(n, t, d=6):   # 장면에 직접 지정한 청문회 화면 — BR와 겹치지 않게 기록
    BR_USED.add((n, t)); return V(n, t, d)

def S(cuts, lines, sketch=None, src="", note="", pool=None, **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": cut(*cuts), "wash_amt": 0.85, "cine": True, "doc_cine": True}
    v.update(kw.pop('v', {}))
    sec = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for l in lines) / 6.1 + 0.6 * len(lines) + sum(float(x) for x in (kw.get('pause_after') or {}).values()) + kw.get('hold', 0)
    need = int(-(-sec // 4.2))
    if pool is None:
        pool = next((v_ for k_, v_ in NOTE_POOL if k_ in note), ["story"])
    pools = [pool] if isinstance(pool, str) else pool
    k = 0; br = kw.pop('br', None) or DEFAULT_BR[0]
    while len(v["cuts"]) < need and k < 60:
        k += 1
        seg = BR(br) if (br and k % 3 != 0) else None      # 청문회 화면 2 : 사진 1 (JIT 방식 — 사진보다 영상)
        if seg: v["cuts"].append({"lib": seg}); continue
        pl = POOLS[pools[k % len(pools)]]
        cand = next((x for x in pl if x not in USED and x not in EXPLICIT and all(c["lib"] != x for c in v["cuts"])), None)
        if cand: v["cuts"].append({"lib": cand}); USED.add(cand)
        elif br:
            seg = BR(br)
            if seg: v["cuts"].append({"lib": seg})
    if len(v["cuts"]) > len(lines): v.pop("cut_by_line", None)
    if not v.get("cut_by_line") and len(v["cuts"]) > 1:
        d = round(max(2.0, sec / len(v["cuts"])), 2)
        for c in v["cuts"][:-1]: c["d"] = d
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw)
    return d

def HOLD(scene, sec=1.0):   # 그래픽은 마지막 말이 끝난 뒤 1초 더 (2026-12-05 대표)
    scene["pause_after"] = dict(scene.get("pause_after") or {}, **{str(len(scene["lines"]) - 1): sec}); return scene
def CH(scene, chapter):
    scene["chapter"] = chapter; return scene

SOTS = json.load(open(os.path.join(HERE, f'{ID}_sots.json')))
def SOT(key, name, sub, src, note):
    c = SOTS[key]; src_clip = c['clip']; clip = src_clip.rsplit('.', 1)[0] + f"_{key}.mp4"
    if not os.path.exists(LIB + clip):
        if not os.path.exists(LIB + src_clip): PENDING.add(src_clip); PENDING.add(clip)
        else: subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c['start']), "-i", LIB + src_clip, "-t", str(c['dur'] + 0.4),
                              "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", LIB + clip], check=True)
    s = {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip, "start": 0}], "wash_amt": 0.85, "cine": True, "doc_cine": True, "news_scale": 0.66},
         "sketch_add": [], "asof": False, "src": src,
         "sketch": [{"kind": "lower", "text": name, "sub": sub, "line": 0, "at": 0.3}],
         "lines": c['lines'], "note": note, "news": True,
         "sot": {"clip": clip, "start": 0, "dur": c['dur'], "rms": 0.085}}
    if c.get('at'): s["sot"]["at"] = c['at']
    return s

def PRES(clip, line, note):
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": False},
            "sketch_add": [], "asof": False, "src": "", "sketch": [], "lines": [line], "note": note}

def P(t, s="", line=0, at=0.4, color="red", **kw): return dict({"kind": "punch", "text": t, "sub": s, "line": line, "at": at, "color": color, "hold": 2.6}, **(dict(clock=True, **kw) if t[:1].isdigit() else kw))   # 숫자는 세어 올라가지 않게(중간 숫자가 잘못 읽힘 — 12/11 시안 검수)
def quote(rows, by, line=0, at=0.2, **kw): return dict({"kind": "quote", "rows": rows, "by": by, "line": line, "at": at}, **kw)
def INS(img=None, head=None, src="", cap="", line=0, at=0.1, pos="right", w=600, rot=-1.5, dur=4.0, y="low"):
    if img and not os.path.exists(LIB + img): PENDING.add(img)
    b = {"kind": "inset", "line": line, "at": at, "pos": pos, "w": w, "rot": rot, "dur": dur, "y": y}
    if img: b.update(img=img, cap=cap)
    else: b.update(head=head, src=src)
    return b

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261214-ellison_fx.py ──
TAG = 'L261214e'
GL = HJ + f'/scripts/youtube/long/globe/cfg_{TAG}/'
os.makedirs(GL, exist_ok=True)
def _hl(lines, hl):
    ch = [len(l.replace(' ', '')) for l in lines]; rate = 6.1; out = []
    for frag, idx in hl:
        li = next(i for i, l in enumerate(lines) if frag in l)
        before = sum(ch[:li]) + len(lines[li][:lines[li].index(frag)].replace(' ', ''))
        out.append([round(before / rate + .2 * li - .15, 2), idx])
    return out
def FX(name, mode, cfg, lines, src="", note="", hl=None, at=None, sketch=None, at_scale=1.0, at_abs=None):
    if hl: cfg = dict(cfg, hl=_hl(lines, hl))
    if at: cfg = dict(cfg, at=[round(t * at_scale, 2) for t, _ in _hl(lines, at)])
    if at_abs: cfg = dict(cfg, at=at_abs)   # 렌더본에서 잰 실제 말 시작 시각(초)
    sec = sum(len(l.replace(' ', '')) for l in lines) / 6.1 + 0.6 * len(lines) + 1.2
    json.dump({"page": "fx_bw.html", "mode": mode, "secs": round(sec + 2.5), "cfg": cfg}, open(GL + name + '.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_{TAG}_fx_{name}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": True, "doc_cine": True},
            "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}


SRC_RICH = "블룸버그 억만장자 지수 2025-09-10(포춘·아시아경제 2025-09-11) · 2026-12-07(야후 파이낸스)"
SRC_PX = "오라클 종가 2025-09-10 328.33달러(아시아경제) · 2026-12-04 97.52달러 · 2026-12-11 97.18달러"
SRC_PLEDGE = "오라클 주주총회 위임장(2026-09-21 기준, 야후 파이낸스 2026-12-02·인베스팅닷컴 인용)"
SRC_BIO = "비즈니스 인사이더 · CNN 인물 정리 · 바이오그래피닷컴 · 아카데미 오브 어치브먼트(2026-12 확인)"
SRC_1990 = "포브스 1998-09-30 · 아카데미 오브 어치브먼트"
SRC_SFC = "샌프란시스코 크로니클 2006(법원 공개 문서) · 인포월드 2005-09-12"
SRC_NOBU = "포춘 2024-09-16 · 오라클 애널리스트 행사 2024-09-12"
SRC_SG = "백악관 스타게이트 발표 2025-01-21"
SRC_SEP = "아이리시타임스 2025-09-18(오픈AI 3,000억 달러 계약) · 아시아경제 2025-09-11 · 포춘 2025-09-10"
SRC_WBD = "파라마운트 발표 2025-12-22(NBC·할리우드리포터) · CNBC 2026-10"
SRC_CAPEX = "24/7 월스트리트(더 베이 에어리어 브리프 2026-12-13 인용) · 야후 파이낸스 2026-12-02"
SRC_SP = "S&P 글로벌 2026-07-09(블룸버그 2026-07-16)"
SRC_NOV = "오라클 2026-11-20 발표(로이터) · 증권신고서 2026-11-02"
SRC_WSJ = "월스트리트저널 2026-12-03(CNBC·블룸버그 2026-12-04) · 뉴시스 2026-12-04 · 연합뉴스 2026-12-05"
SRC_CDS = "로이터 2026-12-04(마킷 집계) · 트레이드웹"
SRC_BURRY = "마이클 버리 엑스 2026-09(티커 2026-09-28) · 24/7 월스트리트 2026-12-04"
SRC_HEAR = "미국 하원 보훈위원회 청문회 2026-12-10(페드스쿠프·스타스 앤드 스트라이프스)"
SRC_BOARD = "오라클 위임장 2026 · 월스트리트저널 2026-04-27(파이낸셜뉴스 인용)"
SRC_ER = "오라클 투자자의 날 2026 공시 · 토큰포스트 2026-12-13·티커론 2026-12-12(실적 예상 집계) · 연합인포맥스 2026-12-13"
N_E = "래리 엘리슨"
HAVE = lambda k: (k in SOTS) and os.environ.get('NO_SOT') != '1'
sc = []

# ───────── 훅 ─────────
if HAVE("beg"):
    sc.append(SOT("beg", N_E, "오라클 창업자·회장 · 2024.9 애널리스트 행사", SRC_NOBU, "[훅] 실제 영상① 제발 우리 돈을"))
    sc.append(S([],
        ["미국 소프트웨어 회사 오라클의 창업자 래리 엘리슨이, 엔비디아의 젠슨 황에게 인공지능 칩을 더 달라며 한 말입니다.",
         "1년 뒤인 2025년 9월 10일, 그는 장중 한때 세계에서 가장 부유한 사람이 됐습니다. 재산은 우리 돈 약 522조 원이었습니다."],
        [P("522조 원", s="2025년 9월 10일 · 장중 세계 1위", line=1, at=0.6, sync=False)],
        SRC_NOBU + " · " + SRC_RICH, "[훅] 세계 1위"))
else:
    sc.append(S([],
        ["2024년 9월, 한 억만장자가 엔비디아의 젠슨 황에게 인공지능 칩을 더 달라며 이렇게 말했습니다. 제발 우리 돈을 가져가세요.",
         "미국 소프트웨어 회사 오라클의 창업자, 래리 엘리슨입니다. 1년 뒤인 2025년 9월 10일, 그는 장중 한때 세계에서 가장 부유한 사람이 됐습니다. 재산은 우리 돈 약 522조 원이었습니다."],
        [quote(["제발 우리 돈을", "가져가세요"], "래리 엘리슨 · 2024.9 애널리스트 행사", line=0, at=0.7)],
        SRC_NOBU + " · " + SRC_RICH, "[훅] 세계 1위(해설)"))
sc.append(S([],
    ["15개월이 지난 지금, 그 가운데 336조 원이 사라졌습니다. 그런데 그는 오라클 주식을 팔지 않았습니다.",
     "대신 4억 1,300만 주를 개인 대출의 담보로 맡겨 두었습니다. 그가 가진 주식의 3분의 1이 넘습니다."],
    [P("-336조 원", s="15개월 · 3,930억 → 1,400억 달러", line=0, at=0.25, sync=False),
     P("4억 1,300만 주", s="개인 대출 담보 · 보유 주식의 약 36%", line=1, at=0.1, sync=False)],
    SRC_RICH + " · " + SRC_PLEDGE, "[훅] 사라진 336조"))
sc.append(S([],
    ["82세의 창업자는 왜 주식을 팔지 않고 빌렸을까요?",
     "삼성전자와 SK하이닉스를 들고 계신 분이라면, 한국 시간 12월 15일 화요일 아침 오라클 실적에서 무엇을 봐야 할까요? 래리 엘리슨이라는 사람을 처음부터 따라가 보겠습니다."],
    [], "오라클 실적 발표 일정(연합인포맥스 2026-12-13)", "[훅] 왜 팔지 않고 빌렸나 · [약속] 12월 15일 아침", pause_after={"1": 0.4}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장 입양아, 중퇴생 ─────────
sc.append(CH(S([],
    ["래리 엘리슨은 1944년 뉴욕 브롱크스에서 태어났습니다. 어머니는 미혼모였고, 생후 9개월에 폐렴에 걸린 아이를 시카고의 이모 부부에게 보냈습니다.",
     "입양됐다는 사실은 12살에야 알았습니다. 양아버지는 러시아에서 온 이민자였고, 미국에 처음 발을 디딘 엘리스섬에서 성을 따와 엘리슨이 됐습니다."],
    [], SRC_BIO, "[1장] 브롱크스"), "입양아, 중퇴생"))
sc.append(S([],
    ["대학은 두 번 들어가 두 번 다 마치지 못했습니다. 일리노이대는 2학년 때 양어머니가 세상을 떠나자 그만뒀고, 그 뒤 들어간 시카고대도 졸업하지 않았습니다."],
    [], SRC_BIO, "[1장] 두 번의 중퇴"))
if HAVE("usc"):
    sc.append(S([], ["2016년 한 대학 졸업식 연단에서, 그는 그 시절을 이렇게 돌아봤습니다."], [], "서던캘리포니아대 졸업식 2016-05-13", "[1장] 졸업식 예고"))
    sc.append(SOT("usc", N_E, "오라클 창업자 · 2016.5 서던캘리포니아대 졸업식", "서던캘리포니아대 졸업식 2016-05-13(대학 공식 영상)", "[1장] 실제 영상② 졸업식 연설"))
sc.append(S([],
    ["캘리포니아로 건너간 그는 프로그래머로 일했습니다. 그리고 1977년, 동료 두 명과 회사를 세웁니다. 자본금은 2,000달러. 그 가운데 1,200달러가 그의 돈이었습니다.",
     "회사 이름은 전 직장에서 맡았던 미국 중앙정보국 프로젝트의 암호명에서 가져왔습니다. 오라클입니다."],
    [P("2,000달러", s="1977년 창업 자본금", line=0, at=0.62, sync=False)],
    SRC_BIO, "[1장] 2,000달러"))

# ───────── 2장 팔지 않는 남자 ─────────
sc.append(CH(S([],
    ["오라클은 1986년에 상장했고, 래리 엘리슨은 억만장자가 됐습니다. 그런데 1990년, 회사가 매출을 부풀려 잡아 온 사실이 드러납니다.",
     "첫 분기 적자가 났고, 시가총액은 37억 달러에서 7억 달러로 줄었습니다. 80%가 사라졌고, 회사는 파산 직전까지 갔습니다."],
    [P("-80%", s="1990년 · 시가총액 37억 → 7억 달러", line=1, at=0.5, sync=False)],
    SRC_1990, "[2장] 1990년"), "팔지 않는 남자"))
sc.append(S([],
    ["이때 래리 엘리슨 개인의 현금도 말랐습니다. 그래도 그는 오라클 주식을 헐값에 팔지 않았습니다. 가지고 있던 다른 회사 주식을 팔고, 은행에서 대출 한도를 받아 버텼습니다.",
     "2년 뒤 새 제품이 성공하면서 회사는 살아났습니다. 그리고 그의 방식이 굳어집니다. 오라클 주식은 팔지 않는다. 돈이 필요하면, 주식을 맡기고 빌린다."],
    [P("팔지 않고, 빌린다", s="래리 엘리슨의 방식", line=1, at=0.5, sync=False)],
    SRC_SFC + " · " + SRC_1990, "[2장] 방식이 굳어지다"))
sc.append(HOLD(FX("ledger", "vs2", {"kicker": "2000년 래리 엘리슨의 가계부 · 법원 공개 문서", "title": "빌려서 쓰는 억만장자", "y0": 340, "items": [
        {"k": "은행 5곳 대출", "big": "10억", "unit": "달러", "bs": 84, "color": "red"},
        {"k": "요트", "big": "1억 9,400만", "unit": "달러", "bs": 84},
        {"k": "한 해 이자", "big": "7,500만", "unit": "달러", "bs": 84}]},
    ["2000년, 법원에 제출된 그의 개인 가계부가 이 방식을 보여 줍니다. 은행 5곳에서 빌린 돈이 10억 달러를 넘었습니다.",
     "요트 한 척에 1억 9,400만 달러를 썼고,",
     "한 해 이자만 약 7,500만 달러였습니다."],
    SRC_SFC, "[2장] 가계부", hl=[("10억 달러", 0), ("1억 9,400만", 1), ("7,500만", 2)])))
sc.append(S([],
    ["회계사는 주식을 조금씩 팔아 빚을 줄이라고 권했습니다. 2001년 1월, 그는 약 9억 달러 규모의 주식을 팔았습니다. 그런데 몇 주 뒤 오라클이 실적 부진을 알렸고, 내부자 거래 소송이 붙었습니다.",
     "그는 잘못을 인정하지 않았고, 2005년 1억 달러를 기부하는 조건으로 합의했습니다. 이 일 뒤에도 그의 방식은 달라지지 않았습니다. 2012년에는 하와이 라나이섬의 98%를 약 3억 달러에 샀습니다."],
    [P("라나이섬 98%", s="2012년 · 약 3억 달러", line=1, at=0.68, sync=False)],
    SRC_SFC + " · 비즈니스 인사이더", "[2장] 9억 달러와 섬"))
if HAVE("frank"):
    sc.append(S([], ["2025년 9월, 미국 경제 방송 CNBC는 그가 돈을 쓰는 방법을 이렇게 설명했습니다."], [], "CNBC 2025-09", "[2장] CNBC 예고"))
    sc.append(SOT("frank", "로버트 프랭크", "CNBC 기자 · 2025.9", "CNBC 2025-09(로버트 프랭크 기자)", "[2장] 실제 영상③ 팔지 않고 빌린다"))
sc.append(S([],
    ["주식을 팔면 세금을 내야 하고 지분이 줄어듭니다. 맡기고 빌리면 둘 다 피할 수 있습니다. 다만 조건이 하나 있습니다. 주가가 버텨 줘야 합니다.",
     "그리고 그 주가를 걸고, 그는 인생에서 가장 큰 베팅을 시작합니다."],
    [], "", "[R1] 주가가 버텨야 한다", pause_after={"1": 0.5}))

# ───────── 3장 인공지능에 건 회사 ─────────
if HAVE("hundred"):
    sc.append(CH(S([],
        ["2024년 9월, 맨 처음 보신 그 말이 나온 자리입니다. 래리 엘리슨은 같은 자리에서 청중에게 이렇게 물었습니다."],
        [], SRC_NOBU, "[3장] [콜백] 그 자리"), "인공지능에 건 회사"))
    sc.append(SOT("hundred", N_E, "오라클 창업자·회장 · 2024.9 애널리스트 행사", SRC_NOBU + " · 톰스하드웨어 2024-09", "[3장] 실제 영상④ 참가비 1,000억 달러"))
    sc.append(S([],
        ["오라클은 원래 기업용 데이터베이스를 파는 회사입니다. 그 회사가 인공지능 회사에 데이터센터를 지어 빌려주는 사업에 전부를 걸기로 한 겁니다."],
        [P("1,000억 달러", s="래리 엘리슨이 말한 인공지능 경쟁 참가비", line=0, at=0.1, sync=False)],
        SRC_NOBU + " · 톰스하드웨어 2024-09", "[3장] 데이터베이스 회사의 베팅"))
else:
    sc.append(CH(S([],
        ["2024년 9월, 맨 처음 보신 그 말이 나온 자리입니다. 래리 엘리슨은 인공지능 경쟁에 뛰어들려면 앞으로 1,000억 달러가 든다고 했습니다.",
         "오라클은 원래 기업용 데이터베이스를 파는 회사입니다. 그 회사가 인공지능 회사에 데이터센터를 지어 빌려주는 사업에 전부를 걸기로 한 겁니다."],
        [P("1,000억 달러", s="래리 엘리슨이 말한 인공지능 경쟁 참가비", line=0, at=0.6, sync=False)],
        SRC_NOBU + " · 톰스하드웨어 2024-09", "[3장] [콜백] 참가비 1,000억 달러"), "인공지능에 건 회사"))
if HAVE("stargate"):
    sc.append(S([],
        ["2025년 1월 21일, 도널드 트럼프 대통령 취임 다음 날 백악관입니다. 래리 엘리슨은 손정의, 샘 올트먼과 나란히 서서 5,000억 달러 규모의 데이터센터 계획, 스타게이트를 발표했습니다."],
        [], SRC_SG, "[3장] 백악관"))
    sc.append(SOT("stargate", N_E, "오라클 회장 · 2025.1.21 백악관", SRC_SG, "[3장] 실제 영상④ 스타게이트"))
else:
    sc.append(S([],
        ["2025년 1월 21일, 도널드 트럼프 대통령 취임 다음 날 백악관입니다. 래리 엘리슨은 손정의, 샘 올트먼과 나란히 서서 5,000억 달러 규모의 데이터센터 계획, 스타게이트를 발표했습니다.",
         "그는 텍사스주 애빌린에서 이미 건물 10동을 짓고 있다고 말했습니다. 한 동의 넓이가 축구장 6개를 넘습니다."],
        [], SRC_SG + " · 모비헬스뉴스 2025-01-22", "[3장] 백악관(해설)"))
sc.append(S([],
    ["그해 9월, 챗GPT를 만든 오픈AI가 오라클과 5년 동안 3,000억 달러 규모의 계약을 맺은 사실이 알려졌습니다. 우리 돈 약 398조 원입니다.",
     "오라클이 받아 둔 주문, 수주 잔고는 4,550억 달러로 뛰었습니다. 9월 10일 주가는 하루에 36% 올랐습니다. 1992년 이후 가장 큰 상승이었습니다."],
    [P("398조 원", s="오픈AI · 오라클 계약 · 5년 3,000억 달러", line=0, at=0.5, sync=False),
     P("+36%", s="2025년 9월 10일 · 33년 만의 최대 상승", line=1, at=0.5, sync=False)],
    SRC_SEP, "[3장] 3,000억 달러 계약"))
if HAVE("richest"):
    sc.append(SOT("richest", "로버트 프랭크", "CNBC 기자 · 2025.9.10", "CNBC 2025-09-10", "[3장] 실제 영상⑤ 하루 1,000억 달러"))
sc.append(S([],
    ["그날 장중, 래리 엘리슨의 재산은 하루 만에 1,000억 달러 넘게 불어났습니다. 81세에 처음으로 세계 1위 부자에 오른 겁니다." if not HAVE("richest") else "81세에 처음으로 세계 1위 부자에 오른 날이었습니다.",
     "팔지 않고 빌리는 방식이 35년 만에 가장 크게 통한 날이었습니다. 그리고 3개월 뒤, 그는 이 방식을 한 번 더 씁니다. 이번에는 아들을 위해서였습니다."],
    [], SRC_SEP, "[R2] 81세의 세계 1위", pause_after={"1": 0.5}))

# ───────── 4장 아들의 할리우드 ─────────
sc.append(CH(S([],
    ["아들 데이비드 엘리슨은 영화사 스카이댄스를 세웠고, 2025년 파라마운트를 인수했습니다. 그리고 넷플릭스와 맞붙어, 해리 포터와 배트맨을 가진 워너브라더스 디스커버리 인수전에 뛰어듭니다.",
     "워너브라더스 이사회는 그 돈을 정말 낼 수 있느냐고 물었습니다. 2025년 12월, 답은 아버지가 냈습니다."],
    [], SRC_WBD, "[4장] 아들의 인수전"), "아들의 할리우드"))
sc.append(S([],
    ["래리 엘리슨이 인수 자금 가운데 404억 달러, 우리 돈 약 54조 원을 개인 자격으로 보증했습니다. 취소할 수 없는 보증이었습니다. 인수는 2026년 10월에 마무리됐습니다."],
    [P("54조 원", s="취소할 수 없는 개인 보증 · 404억 달러", line=0, at=0.3, sync=False)],
    SRC_WBD, "[4장] 404억 달러 보증"))
sc.append(HOLD(FX("three", "chain", {"kicker": "래리 엘리슨이 진 세 가지 짐", "title": "모두 오라클 주가 하나에", "links": False, "dx": 570, "cw": 520, "chh": 250, "ks": 64, "ss": 38, "koff": 52, "soff": 30,
    "nodes": [{"k": "회사의 빚", "sub": "데이터센터 건설|1,250억 달러 이상"},
              {"k": "개인 대출", "sub": "담보로 맡긴 주식|4억 1,300만 주"},
              {"k": "아들의 인수", "sub": "개인 보증|404억 달러"}]},
    ["정리하면 이렇습니다. 오라클은 빚을 내서 데이터센터를 짓고 있습니다.",
     "래리 엘리슨 개인은 오라클 주식을 맡기고 돈을 빌렸습니다.",
     "아들의 인수에는 보증을 섰습니다. 세 가지가 모두 오라클 주가 하나에 걸려 있습니다."],
    SRC_PLEDGE + " · " + SRC_WBD, "[4장] 세 가지 짐", at=[("오라클은 빚을", 0), ("래리 엘리슨 개인은", 1), ("아들의 인수에는", 2)])))
sc.append(S([],
    ["그리고 2026년, 그 주가가 무너지기 시작합니다."],
    [], "", "[R3] 주가가 무너진다", pause_after={"0": 0.6}))

# ───────── 5장 청구서 ─────────
sc.append(CH(HOLD(FX("capex", "vs2", {"kicker": "오라클 · 최근 12개월", "title": "번 돈보다 많이 쓴 돈", "y0": 340, "items": [
        {"k": "매출", "big": "718억", "unit": "달러", "bs": 84},
        {"k": "설비투자", "big": "757억", "unit": "달러", "bs": 84, "sub": "매출보다 많다", "color": "red"}]},
    ["데이터센터는 계약을 따낸 뒤에 짓고, 돈은 짓는 동안 먼저 나갑니다. 지난 12개월 오라클의 매출은 718억 달러였습니다.",
     "같은 기간 설비에 쓴 돈은 약 757억 달러. 번 돈보다 많이 썼습니다."],
    SRC_CAPEX, "[5장] 매출보다 큰 설비투자", hl=[("718억", 0), ("757억", 1)])), "청구서"))
sc.append(S([],
    ["모자란 돈은 빌렸습니다. 오라클의 빚은 1,250억 달러, 우리 돈 166조 원을 넘었습니다.",
     "7월 9일, 신용평가사 S&P는 오라클의 등급을 한 단계 내렸습니다. 투자 부적격, 이른바 정크 등급의 바로 한 칸 위입니다.",
     "S&P가 꼽은 핵심 위험은 오픈AI였습니다. 수주 잔고의 절반가량이 아직 적자인 이 한 회사에서 나온다고 봤기 때문입니다."],
    [P("166조 원", s="오라클의 빚 · 1,250억 달러 이상", line=0, at=0.4, sync=False),
     P("정크 바로 위", s="S&P · 2026년 7월 9일 강등", line=1, at=0.55, sync=False)],
    SRC_SP + " · " + SRC_CAPEX, "[5장] 정크 바로 위"))
sc.append(S([],
    ["11월, 오라클은 주식 100억 달러와 채권 100억 달러를 새로 발행했습니다. 그리고 11월 20일, 오픈AI와 맺은 계약을 이행할 돈은 모두 확보했다고 밝혔습니다.",
     "여기까지 보면 고비는 넘긴 것 같습니다. 정말 그럴까요?"],
    [], SRC_NOV, "[가짜 결말] 돈은 다 구했다", pause_after={"1": 0.6}))
sc.append(S([],
    ["2주 뒤인 12월 3일, 월스트리트저널이 오픈AI의 매출이 2개월째 제자리라고 보도했습니다. 1년 치로 환산한 매출이 약 500억 달러로, 회사 내부 목표보다 20% 가까이 낮았습니다.",
     "보도 직후 열린 12월 4일 한국 증시에서 삼성전자와 SK하이닉스가 6% 넘게 내렸습니다. 그날 밤 뉴욕에서 오라클은 9.4% 떨어져 97달러대, 3년 반 만에 가장 낮은 값이 됐습니다."],
    [P("-9.4%", s="12월 4일 오라클 · 3년 반 만의 최저", line=1, at=0.55, sync=False)],
    SRC_WSJ, "[5장] 오픈AI 매출 정체"))
sc.append(HOLD(FX("price", "lchart", {"kicker": "오라클 주가 · 주요 시점 종가(달러)", "title": "328달러에서 97달러로", "badge": "-70%", "badge_at": 6.2,
        "ser": [["2025-09-10", 328.33], ["2025-10-13", 308.01], ["2025-12-31", 194.8], ["2026-06-15", 250.25], ["2026-11-02", 116.0], ["2026-11-20", 101.19], ["2026-12-04", 97.52], ["2026-12-11", 97.18]],
        "marks": [{"d": "2025-09-10", "label": "328달러", "sub": "2025년 9월 10일", "color": "ivory", "at": 1.2, "up": False},
                  {"d": "2026-12-11", "label": "97달러", "sub": "2026년 12월 11일", "color": "pink", "at": 5.6, "up": True}],
        "t0": 1.4, "dur": 4.0},
    ["세계 1위 부자를 만든 328달러에서 15개월 만에 97달러. 70%가 빠졌습니다.",
     "그런데 주식 시장보다 먼저 움직인 곳이 있습니다. 채권 시장은 오라클을 어떻게 보고 있을까요?"],
    SRC_PX + " · 2025-10-13 308.01달러(헤드워터스 캐피털 서한) · 2026년 6월 고점 250.25달러 · 2026-11-02 신주 발행가 116달러 · 2026-11-20 101.19달러", "[R4] [5장] 주가 70% 하락 · 채권 시장은")))
sc.append(S([],
    ["오라클이 빚을 갚지 못할 때를 대비해 드는 보험료가 12월 4일 사상 최고로 뛰었습니다. 2036년에 만기가 오는 오라클 채권의 금리는 8.9%까지 올랐습니다. 돈을 빌려주는 쪽이 그만큼 불안해한다는 뜻입니다."],
    [P("8.9%", s="오라클 2036년 만기 채권 금리 · 12월 4일", line=0, at=0.55, sync=False)],
    SRC_CDS, "[5장] 채권 금리 8.9%"))
sc.append(S([],
    ["영화 빅쇼트의 실제 주인공 마이클 버리는 오라클을 2002년에 파산한 통신회사 월드컴에 견줬습니다. 다만 회계 부정이라는 뜻은 아니라고 했습니다.",
     "오라클은 사기를 치는 게 아니다. 드러내 놓고 하고 있는데, 사람들이 제대로 분석하지 않을 뿐이다."],
    [quote(["오라클은 사기를 치는 게 아니다", "드러내 놓고 하고 있는데", "사람들이 제대로 분석하지 않을 뿐이다"], "마이클 버리 · 2026.9 엑스", line=1, at=0.1)],
    SRC_BURRY, "[5장] 마이클 버리"))
if HAVE("hear"):
    sc.append(S([],
        ["그리고 12월 10일, 래리 엘리슨은 미국 하원 청문회 증인석에 앉았습니다. 오라클이 맡은 보훈부 전산 사업의 계약 한도가 약 270억 달러까지 불어난 문제였습니다."],
        [], SRC_HEAR, "[5장] 청문회"))
    sc.append(SOT("hear", N_E, "오라클 회장 · 2026.12.10 미국 하원 청문회", SRC_HEAR, "[5장] 실제 영상⑥ 청문회"))
    sc.append(S([],
        ["질의한 마크 타카노 의원은 부패처럼 보인다고 했습니다. 래리 엘리슨은 오라클이 인수하기 전에 만들어진 첫 시스템에 문제가 있어 돈이 더 필요했다고 답했습니다."],
        [], SRC_HEAR, "[5장] 의원과 증인의 답"))
else:
    sc.append(S([],
        ["그리고 12월 10일, 래리 엘리슨은 미국 하원 청문회 증인석에 앉았습니다. 오라클이 맡은 보훈부 전산 사업의 계약 한도가 약 270억 달러까지 불어난 문제였습니다.",
         "그는 문제가 있다는 건 알았지만, 고치는 데 2년을 멈추고 처음부터 다시 설계해야 할 줄은 몰랐다고 답했습니다."],
        [], SRC_HEAR, "[5장] 청문회(해설)"))
sc.append(HOLD(FX("pledge", "vs2", {"kicker": "래리 엘리슨이 개인 대출 담보로 맡긴 오라클 주식", "title": "주가가 빠지는 동안 담보는 늘었다", "y0": 340, "items": [
        {"k": "2025년 9월", "big": "3억 4,600만", "unit": "주", "bs": 84},
        {"k": "2026년 9월", "big": "4억 1,300만", "unit": "주", "bs": 84, "sub": "19% 증가", "color": "red"},
        {"k": "담보의 값", "big": "약 53조", "unit": "원", "bs": 84, "sub": "주가 97달러 기준"}]},
    ["여기서 맨 처음의 숫자로 돌아갑니다. 래리 엘리슨이 담보로 맡긴 주식은 2025년 9월 3억 4,600만 주였습니다.",
     "올해 9월에는 4억 1,300만 주로 19% 늘었습니다. 주가가 빠지는 동안 담보는 오히려 늘어난 겁니다.",
     "지금 주가로 이 담보의 값은 약 400억 달러, 우리 돈 53조 원 안팎입니다."],
    SRC_PLEDGE + " · 4억 1,300만 주 × 97.18달러 × 1,328원(밸류노트 계산)", "[5장] [콜백] 담보 4억 1,300만 주", hl=[("3억 4,600만", 0), ("4억 1,300만", 1), ("53조", 2)])))
sc.append(S([],
    ["오라클 이사회는 이 주식이 주가가 내리면 자동으로 팔리는 증거금 계좌에 걸린 것이 아니라고 밝혔습니다. 그가 담보에 손대지 않고도 갚을 재산이 충분하다고도 했습니다.",
     "대출이 얼마인지, 어떤 조건인지는 공개되지 않았습니다. 그래서 주식이 당장 강제로 팔린다고 단정할 수는 없습니다."],
    [], SRC_BOARD, "[5장] 이사회의 설명"))
sc.append(S([],
    ["다만 구조는 분명합니다. 래리 엘리슨은 주식을 안 파는 게 아니라, 팔기 어려운 자리에 있습니다.",
     "오라클 주식의 3분의 1 이상을 가진 창업자가 팔기 시작하면 주가가 먼저 흔들립니다. 주가가 흔들리면 담보의 값이 줄고, 오라클이 새 주식을 발행해 돈을 구하기도 어려워집니다.",
     "그래서 남은 방법은 하나입니다. 데이터센터가 빚보다 먼저 돈을 벌어 주는 것입니다."],
    [P("팔기 어려운 자리", s="창업자가 팔면 주가와 담보가 함께 흔들린다", line=0, at=0.62, sync=False)],
    SRC_PLEDGE + " · 밸류노트의 해석", "[반전] 팔기 어려운 자리"))
sc.append(HOLD(FX("flow", "chain", {"kicker": "인공지능에 들어가는 돈의 흐름", "title": "오픈AI에서 내 계좌까지", "dx": 440, "cw": 390, "chh": 250, "ks": 58, "ss": 36, "koff": 52, "soff": 28,
    "nodes": [{"k": "오픈AI", "sub": "5년 3,000억 달러|계약"},
              {"k": "오라클", "sub": "빚으로|데이터센터 건설"},
              {"k": "엔비디아", "sub": "인공지능 칩|판매"},
              {"k": "메모리", "sub": "SK하이닉스|삼성전자"}]},
    ["이 이야기가 내 계좌와 이어지는 지점입니다. 오픈AI가 내기로 한 돈을 믿고,",
     "오라클이 빚을 내 데이터센터를 짓습니다.",
     "그 데이터센터에 엔비디아의 칩이 들어가고,",
     "엔비디아의 칩에는 SK하이닉스와 삼성전자의 메모리가 들어갑니다. 12월 4일, 오픈AI 매출 보도 하나에 두 회사 주가가 6% 넘게 내린 이유입니다."],
    SRC_WSJ, "[5장] 내 계좌까지", at=[("오픈AI가 내기로", 0), ("오라클이 빚을", 1), ("그 데이터센터에", 2), ("엔비디아의 칩에는", 3)])))
sc.append(S([],
    ["그렇다면 데이터센터는 빚보다 먼저 돈을 벌 수 있을까요? 그 첫 번째 단서가 곧 나옵니다."],
    [], "", "[R5] 첫 번째 단서", pause_after={"0": 0.5}))

# ───────── 6장 12월 15일 아침 ─────────
sc.append(CH(S([],
    ["오라클은 미국 시간 12월 14일 장이 끝난 뒤 실적을 발표합니다. 한국 시간으로는 12월 15일 화요일 아침입니다. 시장이 예상하는 매출은 약 213억 달러, 1년 전보다 33% 많습니다.",
     "하지만 이번에 봐야 할 것은 매출이 아닙니다."],
    [], SRC_ER, "[6장] 실적 발표"), "12월 15일 아침"))
sc.append(HOLD(FX("watch", "chain", {"kicker": "12월 15일 아침 오라클 실적", "title": "확인할 것 세 가지", "links": False, "dx": 570, "cw": 520, "chh": 250, "ks": 64, "ss": 38, "koff": 52, "soff": 30,
    "nodes": [{"k": "수주 잔고", "sub": "지난 분기|6,640억 달러"},
              {"k": "현금흐름", "sub": "지난 분기|54억 달러 적자"},
              {"k": "추가 조달", "sub": "11월이|마지막이라는 약속"}]},
    ["첫째, 수주 잔고입니다. 지난 분기 6,640억 달러였습니다. 이 숫자가 줄었는지, 오픈AI 몫의 일정이 밀렸다는 말이 나오는지 봐야 합니다.",
     "둘째, 현금흐름입니다. 지난 분기에는 번 돈에서 설비투자를 빼면 54억 달러 적자였습니다. 오라클은 이 숫자가 2028 회계연도 하반기에 흑자로 돌아선다고 약속했습니다.",
     "셋째, 돈을 더 빌리는지입니다. 오라클은 11월의 200억 달러 조달이 이번 투자 주기의 마지막이라고 했습니다. 이 약속이 흔들리면 채권 시장이 먼저 반응합니다."],
    SRC_ER + " · " + SRC_NOV, "[볼 것] 세 가지", at=[("첫째", 0), ("둘째", 1), ("셋째", 2)])))
sc.append(HOLD(FX("scale", "scale", {"kicker": "이번에는 시간 싸움", "title": "어느 쪽이 먼저 무거워지나",
        "left": {"name": "빚과 이자", "items": [{"text": "빚 1,250억 달러 이상"}, {"text": "채권 금리 8.9%"}, {"text": "담보 4억 1,300만 주"}]},
        "right": {"name": "데이터센터가 버는 돈", "items": [{"text": "수주 잔고 6,640억 달러"}, {"text": "오픈AI의 매출"}, {"text": "2028 회계연도 흑자 전환"}]},
        "verdict": "데이터센터가 빚보다 먼저 돈을 버느냐", "fs": 1.6},
    ["1990년, 래리 엘리슨을 살린 것은 시간이었습니다. 버틴 2년 동안 새 제품이 나왔습니다.",
     "이번에는 버티는 동안 이자가 나갑니다. 그는 82세이고, 회사가 약속한 흑자 전환은 2028 회계연도입니다."],
    SRC_ER, "[6장] [콜백] 시간 싸움")))
sc.append(S([],
    ["밸류노트가 판단하는 기준은 하나입니다. 인공지능을 쓰겠다는 수요가 있느냐가 아니라, 그 수요를 누가 빚으로 받아 내고 있느냐입니다.",
     "내 종목의 큰 고객이 번 돈으로 짓는 회사인지, 빚으로 짓는 회사인지 확인해 보시기 바랍니다. 미국 시간 12월 17일에는 메모리 회사 마이크론의 실적이 이어집니다."],
    [P("누가 빚으로 짓는가", s="밸류노트가 판단하는 기준", line=0, at=0.62, sync=False)],
    "연합인포맥스 2026-12-13(마이크론 12월 17일 실적)", "[6장] 밸류노트의 판단"))
sc.append(S([],
    ["맨 처음 그 저녁 자리에서 래리 엘리슨은 말했습니다. 제발 우리 돈을 가져가 달라고. 2년이 지난 지금, 채권 시장은 그에게 돈을 빌려주는 값으로 8.9%를 부르고 있습니다.",
     "82세 래리 엘리슨의 마지막 베팅은 통할까요? 여러분의 생각을 댓글로 남겨 주세요."],
    [], SRC_NOBU + " · " + SRC_CDS, "[마무리] [북엔드] [콜백] 제발 우리 돈을", pause_after={"0": 0.5, "1": 0.8}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)

b = lambda n, t: (n, t)
I = lambda k: G(f"il_L261214e_{k}")
CUTS = {
 "[훅] 세계 1위": [["commons_ellison_2.jpg", I("dinner_three_backs")],
               [I("traders_applaud_v2"), I("campus_towers_lagoon"), I("yacht_sunset")]],
 "[훅] 사라진 336조": [[I("ticker_red_wall"), I("empty_vault_light")],
                 [I("share_certs_safe"), I("banker_folder_slide")]],
 "[훅] 왜 팔지 않고 빌렸나": [[I("old_man_window_back")],
                     [I("seoul_trader_morning"), I("memory_chip_macro"), I("calendar_dawn_desk")]],
 "[1장] 브롱크스": [[I("bronx_1940s_street"), I("hospital_crib_1940s"), I("train_chicago_1940s")],
              [I("chicago_southside_1950s"), I("boy_back_stoop"), I("ellis_island_hall")]],
 "[1장] 두 번의 중퇴": [[I("univ_quad_1960s"), I("empty_lecture_hall"), I("suitcase_bus_station")]],
 "[1장] 2,000달러": [[I("california_highway_1970s"), I("mainframe_room_1970s_v2"), I("three_desks_1977")],
                ["commons_cialangley_1.jpg", I("tape_reels_close")]],
 "[2장] 1990년": [[I("trading_floor_1986_v2"), I("office_park_1980s"), I("sales_floor_1989")],
              [I("auditors_boxes"), I("empty_cubicles_1990")]],
 "[2장] 방식이 굳어지다": [[I("man_back_empty_office_1990"), I("stock_cert_drawer"), I("credit_line_signing")],
                  [I("software_boxes_1992"), I("safe_deposit_key_v2"), I("handshake_banker_vault")]],
 "[2장] 9억 달러와 섬": [[I("accountant_crt_2000"), I("trading_screen_2001"), I("courthouse_steps")],
                 [I("gavel_settlement"), I("superyacht_aerial"), I("lanai_aerial"), I("lanai_resort_cliff")]],
 "[R1] 주가가 버텨야 한다": [[I("private_bank_lounge"), I("loan_papers_pen_v2"), I("stock_chart_tablet")],
                    ["commons_ellison_3.jpg"]],
 "[3장] 3,000억 달러 계약": [["commons_openaihq_2.jpg", "commons_altman_1.jpg", I("contract_signing_glass")],
                    [I("dc_hall_endless"), I("ticker_green_surge"), I("nyse_floor_green_v2")]],
 "[4장] 아들의 인수전": [[I("film_set_crane"), I("studio_gate_arch_v3"), I("streaming_tv_remote"), I("studio_water_tower")],
                 [I("boardroom_skeptic"), I("phone_call_night_office")]],
 "[4장] 404억 달러 보증": [[I("signature_close_v2"), I("bank_syndicate_table"), I("studio_handshake")]],
 "[R3] 주가가 무너진다": [[I("storm_over_campus")]],
 "[5장] 정크 바로 위": [[I("debt_papers_stack"), I("dc_cranes_many")],
                [I("rating_office"), I("bond_trader_amber")],
                ["commons_openaihq_1.jpg", I("startup_office_night")]],
 "[가짜 결말] 돈은 다 구했다": [[I("stock_exchange_bell_v2"), I("bond_roadshow_room"), I("laptop_statement_night")],
                     [I("empty_floor_dawn")]],
 "[5장] 오픈AI 매출 정체": [[I("newsroom_night_v2"), I("phone_chat_blur"), I("flat_line_monitor")],
                   [I("seoul_exchange_red"), I("korea_fab_night"), I("nyse_red_close_v3")]],
 "[5장] 채권 금리 8.9%": [[I("bond_desk_night"), I("cds_trader_phone"), I("yield_wall"), I("lender_pen_hesitate_v2")]],
 "[5장] 마이클 버리": [["thumbsrc_L261121e_burry_wv.jpg", I("telecom_cables_2002"), I("abandoned_telecom_office")],
                [I("fiber_trench_night"), I("analyst_spreadsheet_dark")]],
 "[5장] 이사회의 설명": [[I("board_table_docs"), I("broker_terminal_alert"), I("mansion_gate_garden")],
                 [I("sealed_envelope"), I("vault_door_closed")]],
 "[반전] 팔기 어려운 자리": [["commons_ellison_1.jpg", I("hand_hover_sell")],
                   [I("shareholder_hall"), I("ticker_fall_reflection_v2"), I("bankers_pitch")],
                   [I("dc_power_on_blue"), I("dc_control_room")]],
 "[R5] 첫 번째 단서": [[I("clock_market_close"), I("earnings_headset")]],
 "[6장] 실적 발표": [[I("austin_campus_dusk"), I("seoul_subway_phone"), I("earnings_room_screens")],
               [I("magnifier_cashflow")]],
 "[6장] 밸류노트의 판단": [[I("customers_queue_servers"), I("loan_desk_blueprints")],
                  [I("investor_tablet_home"), I("memory_fab_cleanroom"), I("hbm_stack_macro")]],
 "[마무리] [북엔드]": [[I("sushi_table_empty"), "commons_jensenhuang_1.jpg", I("bond_auction_board")],
                [I("old_man_pier_back"), I("island_dawn_wide")]],
}
if HAVE("hundred"):
    CUTS["[3장] [콜백] 그 자리"] = [[b("le_race_a", 22), I("sushi_counter_chef")]]
    CUTS["[3장] 데이터베이스 회사의 베팅"] = [[I("database_servers_old"), I("dc_construction_texas"), I("gpu_racks_install")]]
else:
    CUTS["[3장] [콜백] 참가비 1,000억 달러"] = [[I("japanese_restaurant_night"), I("sushi_counter_chef"), I("gpu_rack_gold")],
                           [I("database_servers_old"), I("dc_construction_texas"), I("gpu_racks_install")]]
CUTS["[R2] 81세의 세계 1위"] = [["commons_ellison_4.jpg"] if HAVE("richest") else ["commons_ellison_4.jpg", I("champagne_office_night")],
                    [I("yacht_deck_sunset"), I("father_son_back_studio"), I("hollywood_hills_dusk_v2")]]
if HAVE("beg"):
    pass
else:
    CUTS["[훅] 세계 1위(해설)"] = CUTS.pop("[훅] 세계 1위")
    CUTS["[훅] 세계 1위(해설)"][0] = [I("japanese_restaurant_dusk2"), "commons_ellison_2.jpg"]
if HAVE("usc"):
    CUTS["[1장] 졸업식 예고"] = [[I("commencement_crowd_v2"), b("le_usc_a", 3)]]
if HAVE("frank"):
    CUTS["[2장] CNBC 예고"] = [[I("tv_studio_monitors"), b("le_cnbc_frank_borrow", 1)]]
if HAVE("stargate"):
    CUTS["[3장] 백악관"] = [[I("washington_dusk_aerial"), I("podium_four_men_back"), I("press_cameras_row")]]
else:
    CUTS["[3장] 백악관(해설)"] = [[I("washington_dusk_aerial"), I("podium_four_men_back"), I("press_cameras_row")],
                             [b("son2_abilene_drone", 20), I("abilene_buildings_row")]]
if HAVE("hear"):
    CUTS["[5장] 청문회"] = [[I("capitol_morning"), I("hearing_room_back"), I("va_hospital_corridor")]]
    CUTS["[5장] 의원과 증인의 답"] = [[b("le_hear_super_a_crop", 0), I("hospital_computer_cart"), I("witness_microphone")]]
else:
    CUTS["[5장] 청문회(해설)"] = [[I("capitol_morning"), I("hearing_room_back"), I("va_hospital_corridor")],
                             [I("hospital_computer_cart"), I("witness_microphone")]]

_hit = set(); _LS = lambda l: len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) / 6.1 + 0.6
SPLIT = {}   # 인용 카드는 장면 끝까지 남는다 → 인용 문장을 장면의 마지막 줄로 (2026-12-05 검수)
def _word(lines, li, frac):
    """컷이 바뀔 낱말: 그 줄의 frac 지점 뒤 첫 어절. 앞에서 먼저 나오지 않는 길이까지 늘린다 (render2 낱말 컷 — 실제 음성 시각에 맞음)"""
    raw = lines[li]; start = 0
    if frac > 0:
        k = raw.find(' ', int(len(raw) * frac)); start = (k + 1) if k >= 0 else int(len(raw) * frac)
    for L in (6, 9, 12, 16, 22):
        w = raw[start:start + L].strip()
        if w and not any(w in lines[q] for q in range(li)) and raw.find(w) == raw.find(w, start) == start + (len(raw[start:start + L]) - len(raw[start:start + L].lstrip())): return w
    raise SystemExit(f"낱말 컷을 못 정함: {raw[start:start + 20]}")
_new_sc = []
for _s in sc:
    _new_sc.append(_s)
    _k = next((k for k in CUTS if k in _s.get("note", "")), None)
    if not _k or _s.get("sot"): continue
    _hit.add(_k); _v = _s["v"]; _v.pop("cut_by_line", None); _groups = []
    if len(CUTS[_k]) != len(_s["lines"]): raise SystemExit(f"문장 수와 화면 묶음 수가 다름: {_k} {len(CUTS[_k])} vs {len(_s['lines'])}")
    for _li, (_grp, _l) in enumerate(zip(CUTS[_k], _s["lines"])):
        _sec = _LS(_l) + float((_s.get('pause_after') or {}).get(str(_li), 0)); _d = round(_sec / len(_grp), 2); _g = []
        for _j, n in enumerate(_grp):
            if isinstance(n, tuple):
                if _d > 8.0: print("영상 길이 확인", _k, _li, n, _d)
                n = V(n[0], n[1], int(_d) + 3)
            else:
                pass
                if _d > 5.4 or _d < 1.9: print("사진 길이 확인", _k, _li, n, _d)
                if not os.path.exists(LIB + n): PENDING.add(n)
            _g.append({"lib": n, "d": _d, "_li": _li, "_fr": _j / len(_grp)})
        _groups.append(_g)
    def _fin(scene, groups, lines):
        cs = [c for g in groups for c in g]
        for q, c in enumerate(cs):
            li = c.pop("_li"); fr = c.pop("_fr")
            if q: c["word"] = _word(lines, li, fr)
        cs[-1].pop("d", None); scene["v"]["cuts"] = cs
    _sp = SPLIT.get(_k)
    if _sp:
        _b = json.loads(json.dumps({k: v for k, v in _s.items() if k != "chapter"}))
        _b["lines"] = _s["lines"][_sp:]; _b["note"] = _s["note"].split(" · ")[0] + " (이어서)"; _b["sketch"] = []
        _b["pause_after"] = {str(int(k) - _sp): v for k, v in (_s.get("pause_after") or {}).items() if int(k) >= _sp}
        _s["pause_after"] = {k: v for k, v in (_s.get("pause_after") or {}).items() if int(k) < _sp}
        if any(b_.get("line", 0) >= _sp for b_ in _s.get("sketch") or [] if b_.get("kind") != "lower"): raise SystemExit(f"나눈 뒤쪽에 강조가 있음: {_k}")
        _gb = json.loads(json.dumps(_groups[_sp:]))
        for g in _gb:
            for c in g: c["_li"] -= _sp
        _s["lines"] = _s["lines"][:_sp]; _fin(_s, _groups[:_sp], _s["lines"]); _fin(_b, _gb, _b["lines"]); _new_sc.append(_b)
    else: _fin(_s, _groups, _s["lines"])
sc[:] = _new_sc
if set(CUTS) - _hit: raise SystemExit(f"지정했는데 못 찾은 장면: {set(CUTS) - _hit}")
_un = [x.get("note") for x in sc if not x.get("sot") and x["v"].get("type") == "media" and not x["v"].get("ident") and not any("_fx_" in c["lib"] for c in x["v"].get("cuts", [])) and not any(k in x.get("note", "") for k in CUTS) and "(이어서)" not in x.get("note", "")]
if _un: raise SystemExit(f"화면을 직접 지정하지 않은 장면: {_un}")

# ── 같은 사진 두 번 금지 ──
ph = [c["lib"] for x in sc for c in x["v"].get("cuts", []) if str(c["lib"]).startswith(("il_", "ai_", "commons_"))]
dups = sorted({l for l in ph if ph.count(l) > 1})
if dups: raise SystemExit(f"같은 사진 두 번: {dups}")
for _i, _s in enumerate(sc):
    _k = [(b.get("kind"), b.get("line", 0), b.get("at", 0)) for b in (_s.get("sketch") or []) if b.get("kind") in ("punch", "lower", "quote", "steps", "tl", "stamp")]
    _lines = [l for _, l, _ in _k]
    if len(_lines) != len(set(_lines)): raise SystemExit(f"겹침: 장면 {_i} 같은 줄에 강조 2개 {_k}")



base = json.load(open(HJ + '/scripts/youtube/long/specs/L261209-ai-jobs.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "래리 엘리슨 \"제발 우리 돈을 가져가세요\" | 세계 1위 부자에서 15개월 만에 -336조 원, 주식 4억 주는 담보로 잡혀 있다"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261214-ellison",
 "scheduled_at": "2026-12-14T18:30:00+09:00", "manual": True, "qa_rev": 1,
 "opening": "래리 엘리슨 본인 발언 실제 영상('제발 우리 돈을 가져가세요', 2024.9) → 1년 뒤 장중 세계 1위(약 522조 원) → 15개월 만에 -336조 원 → 주식은 팔지 않고 4억 1,300만 주를 담보로 → 왜 팔지 않고 빌렸나 · 12월 15일 아침 실적에서 볼 것",
 "hook_type": "원음 콜드 오픈 + 숫자 반전 + 보유자 호명 질문",
 "endscreen_target": "L261126-son", "endscreen_also": "L261123-soxl-3",
 "title": TITLE,
 "doc_title": "래리 엘리슨, 담보로 잡힌 세계 1위 부자",
 "title_en": "Larry Ellison: \"Please take our money\" | From world's richest to minus $253 billion in 15 months, with 413 million Oracle shares pledged",
 "description_head": "2025년 9월 10일 장중 세계 1위 부자에 올랐던 오라클 창업자 래리 엘리슨. 15개월 뒤 그의 재산은 약 336조 원 줄었고, 오라클 주가는 328달러에서 97달러로 내려왔습니다. 그런데 그는 주식을 팔지 않고 4억 1,300만 주를 개인 대출의 담보로 맡겨 두었습니다.\n1990년 파산 위기 때 굳어진 '팔지 않고, 빌린다'는 방식, 오픈AI와 맺은 3,000억 달러 계약, 아들의 워너브라더스 인수에 선 404억 달러 보증까지 래리 엘리슨이라는 사람을 처음부터 따라갑니다.\n오라클 실적 발표는 미국 시간 12월 14일 장 마감 뒤, 한국 시간 12월 15일 화요일 아침입니다. 삼성전자·SK하이닉스 보유자가 확인할 세 가지(수주 잔고, 현금흐름, 추가 자금 조달)를 정리했습니다.\n\n※ 원화 환산은 1달러 1,328원 기준입니다. 담보 대출의 금액과 조건은 공개되지 않았고, 오라클 이사회는 이 주식이 증거금 계좌에 걸린 것이 아니라고 밝혔습니다.\n※ 해석 구간은 제작진의 의견입니다. 이 영상의 원고 작성에 쓰인 AI(Claude)는 앤트로픽이 만든 모델이며, 오픈AI·오라클 관련 내용은 공개된 보도만 옮겼습니다.\n※ 일부 화면은 AI로 생성한 이미지입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "Fifteen months ago Larry Ellison was briefly the richest person in the world. Since then his fortune has fallen by about $253 billion and Oracle shares have dropped from $328 to $97, yet he has not sold: 413 million shares are pledged for personal loans. We follow Ellison from 1990, when the habit of borrowing instead of selling began, to the OpenAI contract, his $40.4 billion guarantee for his son's Warner Bros. deal, and what to check in Oracle's earnings on Dec. 14. Real footage with Korean subtitles. Loan terms are not public and Oracle's board says the shares are not in margin accounts. Interpretation is ours. The script was written with Claude, made by Anthropic. Not investment advice.",
 "pinned_comment": "82세 래리 엘리슨의 마지막 베팅은 통할까요? 여러분의 생각을 남겨 주세요.\n12월 15일 아침 오라클 실적에서 가장 먼저 볼 숫자는 무엇이라고 보십니까? ① 수주 잔고 ② 현금흐름 ③ 추가 자금 조달\n더 보기 👉 www.valuenote.co.kr\n\n※ 해석은 제작진의 의견입니다. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["왜 주식을 팔지 않고 빌렸나", "12월 15일 아침 오라클 실적에서 볼 것", "래리 엘리슨이라는 사람을 처음부터"],
 "hook_hide": ["워너브라더스", "마이클 버리", "S&P", "라나이섬"],
 "viewer_question": "세계 1위 부자였던 래리 엘리슨은 왜 주식 4억 주를 담보로 맡겼고, 12월 15일 오라클 실적에서 무엇을 봐야 하나",
 "tags": ["래리 엘리슨", "오라클", "오라클 주가", "오라클 실적", "AI 버블", "오픈AI", "스타게이트", "삼성전자", "SK하이닉스", "엔비디아", "SOXL", "마이클 버리", "AI 데이터센터", "손정의", "미국 증시"],
 "search_keywords": ["래리 엘리슨", "오라클 주가", "오라클 실적", "AI 버블", "삼성전자 SK하이닉스 전망"],
 "sources": ["오라클 위임장·투자자의 날 공시 · 블룸버그 억만장자 지수 · 월스트리트저널 2026.12.3 · 로이터 2026.12.4 · 샌프란시스코 크로니클 2006", "실제 영상: 오라클 행사 2024.9 · 백악관 2025.1.21 · CBS 뉴스(2016 졸업식) · CNBC · 미국 하원 보훈위원회 2026.12.10"],
 "format_note": "2026-12-13 대표 13:56 '손정의처럼 인물 + AI 버블로 하나 더' · 13:58 'Just In Time처럼 한 명을 부각해 쭉 끌고 가고 손정의 방식과 엮어 기획안 탄탄하게, 렌더는 잔 실수 없이 꼼꼼하게, 기획안하고 렌더링 바로'",
 "orig_mode": "sot_test", "orig_mode_note": "실제 영상+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb": {"photo": "commons_ellison_2.jpg", "focus_x": 0.72, "l1": "래리 엘리슨 “제발 우리 돈을 가져가세요”", "l2": "15개월 만에 -336조", "pos": "left"},
 "visual_review": {"photos_viewed": "2026-12-13 22:40~23:10: 새로 만든 il_L261214e 사진 127장 전부를 모음 시트(/tmp/v/il0~il6)로 직접 확인. 깨진 글자가 보이는 사진(할리우드 간판·졸업식 현수막·거래소 전광판·서류 머리글 등)과 시대가 안 맞는 화면(1970년대 전산실의 평면 모니터) 15장을 _v2로, 그래도 글자가 남은 2장(스튜디오 정문·붉은 전광판)을 _v3로 다시 만들어 교체. 실제 영상 6개는 구간 화면을 직접 보고 워터마크가 있는 청문회 영상은 잘라 냄.",
  "line_map": "2026-12-13 23:10: CUTS에 문장마다 화면을 지정(자동 채움 없음). 생성기 검사에서 문장 수와 묶음 수 일치, 사진 중복 없음, 한 장 1.9~5.4초 확인."},
 "thumb_note": "3안은 drafts/L261214-ellison_thumbs.py 로 따로 만든다(대표 선택)",
 "scenes": sc,
})
if os.environ.get("DRAFT_SPEC") == "1": spec["draft"] = True; spec["draft_note"] = "시안(저화질) — 렌더 전 전 구간 검수용"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', len(PENDING), sorted(PENDING)[:12])
