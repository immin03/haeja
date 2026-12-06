import json, os, re, subprocess
# 누가 오픈AI의 장부를 꺼냈나 — 사라 프라이어(오픈AI 최고재무책임자) 실제 영상 한 사람으로 끝까지 (2026-12-06 대표 00:41~00:45 '저스트인타임처럼 원음 하나로 추리·범죄 느낌', '일단 제작해봐', 08:13 '빨리 작업해')
# 기획: 프로젝트 문서 claude/youtube/drafts/P261207-openai-leak-plan.md · 대본: L261207-openai-leak-script.md
# 한 축: 회사 안에서만 아는 숫자(4분기 내부 목표 대비 -20%)가 왜 8개월 동안 세 번 밖으로 나왔나 — 용의자: 앤트로픽 · 투자자 · 회사 안 · 머스크
# 원칙: 따옴표는 실제 발언만 · 유출자 단정 금지(해석 분리) · 용의자마다 맞지 않는 정황 · 원음+한국어 자막(더빙 없음) · 진행자 컷 없음 · 매수·매도 판단 없음
# 주의: 원고 작성자(Claude)는 앤트로픽이 만든 모델 — 앤트로픽 장은 대표 검토 필수(대표 00:40 '가장 수혜볼 곳이 앤트로픽')
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261207-openai-leak'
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
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261207-openai-leak_sots.json')))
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

def P(t, s="", line=0, at=0.4, color="red", **kw): return dict({"kind": "punch", "text": t, "sub": s, "line": line, "at": at, "color": color, "hold": 2.6}, **kw)
def quote(rows, by, line=0, at=0.2, **kw): return dict({"kind": "quote", "rows": rows, "by": by, "line": line, "at": at}, **kw)
def INS(img=None, head=None, src="", cap="", line=0, at=0.1, pos="right", w=600, rot=-1.5, dur=4.0, y="low"):
    if img and not os.path.exists(LIB + img): PENDING.add(img)
    b = {"kind": "inset", "line": line, "at": at, "pos": pos, "w": w, "rot": rot, "dur": dur, "y": y}
    if img: b.update(img=img, cap=cap)
    else: b.update(head=head, src=src)
    return b

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261207-openai-leak_fx.py ──
TAG = 'L261207o'
GL = HJ + f'/scripts/youtube/long/globe/cfg_{TAG}/'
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
    json.dump({"page": "fx_bw.html", "mode": mode, "secs": round(sec + 2.5), "cfg": cfg}, open(GL + name + '.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_{TAG}_fx_{name}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": True, "doc_cine": True},
            "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}


SRC_CNBC = "CNBC Squawk on the Street 2026-11-06(사라 프라이어, 시티 TMT 콘퍼런스)"
SRC_YF = "야후 파이낸스 2026-11-10(사라 프라이어 · 디어드리 보사)"
SRC_YF2 = "야후 파이낸스 2026-12-04(디어드리 보사 리포트)"
N_F = "사라 프라이어"
S_F1 = "오픈AI 최고재무책임자 · CNBC 2026.11.6"
S_F2 = "오픈AI 최고재무책임자 · 야후 파이낸스 2026.11.10"
S_F3 = "오픈AI 최고재무책임자 · 야후 파이낸스 2026.12.4 방송 중 다시보기"
WSJ = "월스트리트저널 2026-12-03(CNBC·블룸버그·로이터 인용)"

sc = []

# ───────── 훅 (실제 영상 콜드 오픈) ─────────
sc.append(SOT("hook", N_F, S_F1, SRC_CNBC, "[훅] 원음① 폭발적인 3분기"))
sc.append(S([],
    ["방금 보신 건 11월 6일, 미국 CNBC 생방송 실제 영상입니다. 말한 사람은 사라 프라이어, 오픈AI의 돈을 책임지는 최고재무책임자입니다.",
     "정확히 4주 뒤, 미국 월스트리트저널에 이런 숫자가 실립니다. 오픈AI 매출은 두 달째 제자리, 회사가 안에서 세운 목표보다 20% 가까이 낮다.",
     "이상하지 않습니까. 회사가 안에서 세운 목표는 바깥에서는 알 수 없는 숫자입니다. 누군가 그 숫자를 꺼내 기자에게 건넸다는 뜻입니다.",
     "그리고 이번이 처음이 아닙니다. 올해 4월에도 같은 신문에 오픈AI 내부 목표 미달이 실렸습니다.",
     "다음 날 서울에서는 코스피가 5% 빠졌고, 삼성전자와 SK하이닉스는 6% 넘게 떨어졌습니다.",
     "오늘은 한 가지만 묻겠습니다. 누가, 왜 지금, 오픈AI의 장부를 꺼냈을까요?"],
    [P("목표보다 20% 낮다", s="오픈AI 11월 말 연 환산 매출 · 월스트리트저널 12월 3일", line=1, at=0.55, sync=False),
     P("코스피 -5.01%", s="12월 4일 · 삼성전자 -6.07% · SK하이닉스 -6.28%", line=4, at=0.2, sync=False)],
    SRC_CNBC + " · " + WSJ + " · 한국거래소 2026-12-04", "[훅] 이상한 점 · 질문 · [약속]"))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 4주의 기록 ─────────
sc.append(CH(FX("weeks", "timeline", {"kicker": "2026년 11월 6일부터 12월 4일까지", "title": "4주 동안 생긴 일", "fs": 1.2, "ky": 190, "points": [
        {"date": "11.6", "v": 2.8, "big": "폭발적 분기", "up": False},
        {"date": "11.10", "v": 3.6, "big": "연 환산 500억", "up": True},
        {"date": "12.1", "v": 2.0, "big": "투자 유치 난항", "up": False},
        {"date": "12.3", "v": 1.4, "big": "목표 -20%", "up": True, "color": "red"},
        {"date": "12.4", "v": 0.4, "big": "코스피 -5%", "up": False, "color": "red"}]},
    ["날짜부터 짚겠습니다.",
     "11월 6일, 프라이어는 CNBC에 나와 3분기가 폭발적이었다고 말합니다.",
     "4일 뒤인 11월 10일, 야후 파이낸스에서도 같은 이야기를 합니다.",
     "12월 1일, 파이낸셜타임스가 오픈AI의 투자 유치가 막혀 있다고 보도합니다.",
     "그리고 12월 3일 밤 월스트리트저널 보도. 다음 날 코스피는 5% 빠졌습니다."],
    SRC_CNBC + " · " + SRC_YF + " · 파이낸셜타임스 2026-12-01 · " + WSJ, "[1장] 4주 연표",
    at=[("11월 6일", 0), ("11월 10일", 1), ("12월 1일", 2), ("12월 3일", 3), ("다음 날", 4)]), "4주 동안 생긴 일"))
sc.append(SOT("yfblock", N_F, S_F2, SRC_YF, "[1장] 원음② 아주 큰 분기"))
sc.append(S([],
    ["이때 프라이어가 밝힌 숫자는 이렇습니다. 3분기 매출 약 100억 달러, 연 환산 매출은 500억 달러에 가깝다.",
     "연 환산 매출은 최근 한 달 매출을 1년치로 늘려 잡은 숫자입니다. 지금 얼마나 빨리 크는지 보여 줘서, 비상장 회사가 투자자에게 즐겨 쓰는 숫자입니다."],
    [P("연 환산 매출", s="최근 한 달 매출 × 12", line=1, at=0.05, sync=False)],
    SRC_YF, "[1장] 연 환산 매출"))
sc.append(HOLD(FX("flat", "vs2", {"kicker": "오픈AI 연 환산 매출 · 월스트리트저널 보도", "title": "두 달 동안 제자리", "y0": 340, "items": [
        {"k": "9월 말", "big": "약 500억 달러", "sub": "프라이어가 밝힌 숫자"},
        {"k": "11월 말", "big": "약 500억 달러", "sub": "4분기 내부 목표보다 약 20% 낮음"}],
        "foot": "월스트리트저널 2026-12-03 · 내부 사정을 아는 사람들 인용"},
    ["그런데 12월 3일, 월스트리트저널이 내부 사정을 아는 사람들을 인용해 보도합니다. 11월 말 연 환산 매출은 약 500억 달러, 두 달 전과 거의 같다.",
     "회사가 4분기에 세운 목표보다 20% 가까이 낮고, 가장 큰 이유는 새 모델 GPT-6.2의 반응이 기대에 못 미친 것이라고 했습니다."],
    WSJ, "[1장] 두 달 제자리", hl=[("11월 말", 1), ("20% 가까이", 1)])))
sc.append(S([],
    ["한 문장만 기억해 주십시오. 내부 사정을 아는 사람들에 따르면.",
     "오픈AI는 상장사가 아니라서 매출을 공개할 의무가 없습니다. 이 숫자는 공시가 아니라, 누군가의 입에서 나왔습니다.",
     "그 숫자는 원래 누구 손에 있었을까요?"],
    [], WSJ, "[R1] 누군가의 입", pause_after={"2": 0.5}))

# ───────── 세 번째 보도 ─────────
sc.append(CH(S([],
    ["시간을 올해 4월 28일로 돌려 보겠습니다. 같은 월스트리트저널이, 오픈AI가 매출 목표와 이용자 목표를 여러 번 놓쳤다고 보도합니다.",
     "그 기사에는 숫자보다 민감한 내용이 있었습니다. 재무책임자 프라이어가, 매출이 이대로면 앞으로 낼 컴퓨터 사용 대금을 감당하지 못할 수 있다고 걱정한다는 것.",
     "그리고 그 문제로 올트먼 최고경영자와 생각이 갈린다는 것이었습니다."],
    [P("4월 28일", s="월스트리트저널 · 오픈AI 매출·이용자 목표 미달", line=0, at=0.2, sync=False, clock=True)],
    "월스트리트저널 2026-04-28(CNBC·포천·로이터 인용)", "[2장] 4월 보도"), "8개월 동안 세 번"))
sc.append(S([],
    ["보도가 나오자 올트먼과 프라이어는 함께 성명을 냅니다. 말도 안 되는 소리다, 우리는 컴퓨터를 최대한 많이 사는 데 완전히 같은 생각이다."],
    [quote(["“말도 안 되는 소리다.", "우리는 컴퓨터를 최대한 많이 사는 데", "완전히 같은 생각이다”"], "샘 올트먼 · 사라 프라이어 공동 성명 · 2026.4.28 로이터", line=0, at=0.2, hold=8.0)],
    "로이터·CNBC 2026-04-28(공동 성명)", "[2장] 공동 성명"))
sc.append(S([],
    ["최고경영자와 재무책임자가 우리 생각은 같다고 함께 성명을 내는 일은 흔하지 않습니다. 그 자체가 회사 안에 틈이 있다는 신호로 읽혔습니다.",
     "그리고 7개월 뒤인 12월 1일, 이번엔 영국 파이낸셜타임스입니다."],
    [], "모닝스타 2026-04 분석 · 파이낸셜타임스 2026-12-01", "[2장] 틈"))
sc.append(HOLD(FX("round", "vs2", {"kicker": "오픈AI 투자 유치 · 파이낸셜타임스 보도", "title": "목표를 낮춰도 안 찼다", "y0": 340, "items": [
        {"k": "9월 계획", "big": "300억 달러", "sub": "기업가치 1조 4천억 달러 이상"},
        {"k": "지금", "big": "200억 달러", "sub": "기업가치 1조 2,500억 달러 · 마감 연장"}],
        "foot": "파이낸셜타임스 2026-12-01 · 코인데스크·TFN 인용"},
    ["오픈AI가 투자금을 모으는 데 애를 먹고 있다. 처음엔 300억 달러를 모으려 했는데 200억 달러로, 기업가치도 1조 2,500억 달러로 낮췄다.",
     "그래도 다 차지 않아 마감을 미뤘고, 상장 목표는 2027년 상반기로 밀렸다는 보도였습니다."],
    "파이낸셜타임스 2026-12-01(코인데스크·TFN 인용)", "[2장] 투자 유치", hl=[("300억", 0), ("200억", 1)])))
sc.append(S([],
    ["그리고 2일 뒤, 12월 3일 매출 정체 보도가 나옵니다.",
     "한 번은 사고일 수 있습니다. 하지만 8개월 동안 세 번, 그것도 매번 오픈AI가 가장 아픈 순간에 나왔다면 이야기가 달라집니다.",
     "그렇다면 질문을 바꿔 보겠습니다. 이 숫자가 세상에 나와서, 누가 이득을 봤을까요?"],
    [P("8개월 · 3번", s="4월 28일 · 12월 1일 · 12월 3일", line=1, at=0.35, sync=False)],
    "월스트리트저널 2026-04-28·12-03 · 파이낸셜타임스 2026-12-01", "[R2] 세 번", pause_after={"2": 0.5}))

# ───────── 돈을 걷던 회사 ─────────
sc.append(CH(S([],
    ["11월 6일 같은 인터뷰에서, 프라이어는 투자 유치 이야기도 꺼냅니다."],
    [], SRC_CNBC, "[3장] 투자 유치 꺼냄"), "돈을 걷던 회사"))
sc.append(S([],
    ["좋은 재무책임자는 돈을 모을 수 있을 때 모은다. 그리고 투자 유치는 진행 중이라고 했습니다."],
    [quote(["“좋은 재무책임자는", "돈을 모을 수 있을 때 모은다”"], "사라 프라이어 · 2026.11.6 CNBC 인터뷰(시티 TMT 콘퍼런스)", line=0, at=0.1, hold=6.0)],
    SRC_CNBC + "(CNBC·인베스팅닷컴 보도)", "[3장] 모을 수 있을 때 모은다"))
sc.append(S([],
    ["바로 이 무렵, 오픈AI는 투자자들을 만나며 회사 가치를 1조 2,500억 달러로 봐 달라고 설득하고 있었습니다.",
     "투자를 받는 회사는 투자자에게 내부 실적과 전망을 보여 줘야 합니다. 그래야 투자자가 값을 매길 수 있으니까요.",
     "다시 말해, 투자금을 모으는 동안에는 회사 바깥에도 내부 숫자를 본 사람이 생깁니다."],
    [P("1조 2,500억 달러", s="오픈AI가 제시한 기업가치(투자 전) · 11월 6일", line=0, at=0.4)],
    SRC_CNBC + " · 테크타임스 2026-12-02", "[3장] 내부 숫자를 보는 사람"))
sc.append(S([],
    ["투자 협상 중에 매출이 목표에 못 미친다는 숫자가 신문에 실리면, 회사는 값을 지키기 어려워지고 사는 쪽은 값을 깎을 명분이 생깁니다.",
     "그런데 이 숫자로 가장 크게 웃은 쪽은, 투자자가 아닐 수도 있습니다."],
    [], "", "[R3] 가장 크게 웃은 쪽", pause_after={"1": 0.5}))

# ───────── 용의자 1 · 앤트로픽 ─────────
sc.append(CH(S([],
    ["첫 번째 용의자는 앤트로픽입니다. 오픈AI 출신들이 세운 회사, 그리고 지금 오픈AI와 가장 정면으로 싸우는 회사입니다.",
     "11월 10일 인터뷰에서 진행자는 프라이어에게, 기업 고객을 어떻게 붙잡아 두느냐고 물었습니다."],
    [P("앤트로픽", s="다리오 아모데이 대표 · 11월 19일 상장", line=0, at=0.1, sync=False)],
    SRC_YF, "[4장] 첫 번째 용의자"), "용의자 1 · 앤트로픽"))
sc.append(SOT("keepq", "디어드리 보사 · 사라 프라이어", "야후 파이낸스 진행자 · 오픈AI 최고재무책임자 · 2026.11.10", SRC_YF, "[4장] 원음③ 고객이 남아 있게 어떻게"))
sc.append(SOT("keep", N_F, S_F2, SRC_YF, "[4장] 원음④ 떠나기 어렵게 만드는 고리"))
sc.append(HOLD(FX("q3", "vs2", {"kicker": "2026년 3분기 매출", "title": "옮겨 간다면, 어디로", "y0": 340, "items": [
        {"k": "앤트로픽", "big": "약 170억 달러", "sub": "클라우드 판매분 통째로 집계"},
        {"k": "오픈AI", "big": "약 100억 달러", "sub": "자기 몫만 집계"}],
        "foot": "벤징가 2026-12-04 · 야후 파이낸스 2026-11-10 · 집계 방식이 달라 단순 비교 어려움"},
    ["옮겨 간다면 어디로 갈까요. 3분기 매출을 나란히 놓으면 앤트로픽이 약 170억 달러, 오픈AI가 약 100억 달러입니다.",
     "다만 앤트로픽은 클라우드 회사를 거쳐 판 매출을 통째로 잡고 오픈AI는 자기 몫만 잡아서, 그대로 비교하기는 어렵습니다."],
    "벤징가 2026-12-04 · " + SRC_YF, "[4장] 3분기 매출", hl=[("앤트로픽이", 0), ("오픈AI가", 1)])))
sc.append(S([],
    ["순서도 보십시오. 11월 19일 앤트로픽이 먼저 상장합니다. 파이낸셜타임스는 그 뒤 투자자들이 오픈AI 몸값을 앤트로픽과 견주기 시작했다고 썼습니다.",
     "그리고 바로 그 무렵, 오픈AI의 약점이 연달아 신문에 실립니다. 이번 주 앤트로픽 주가는 일주일 새 30% 넘게 올랐습니다.",
     "여기까지만 보면, 동기는 충분해 보입니다."],
    [P("+31.7%", s="이번 주 앤트로픽 주가 · 모틀리풀 12월 4일", line=1, at=0.6, sync=False)],
    "파이낸셜타임스 2026-12-01(테크이코노미 인용) · 모틀리풀 2026-12-04", "[4장] 순서와 동기"))
sc.append(S([],
    ["그런데 맞지 않는 부분이 있습니다. 앤트로픽은 오픈AI가 안에서 세운 목표치를 볼 수 있는 자리에 있지 않습니다.",
     "또 이번 주 앤트로픽 주가가 오른 이유로 미국 언론이 꼽은 건, 오픈AI 소식이 아니라 암호 보안 연구 성과와 증권사 매수 의견이었습니다.",
     "앤트로픽은 이 숫자로 이득을 본 쪽은 맞습니다. 하지만 숫자를 꺼낼 수 있었던 쪽인지는 다른 문제입니다.",
     "그렇다면 숫자를 실제로 볼 수 있었던 사람은 누구였을까요?"],
    [P("맞지 않는 정황", s="내부 목표치를 볼 수 없는 자리", line=0, at=0.1, sync=False)],
    "모틀리풀 2026-12-04", "[R4] [가짜 결말] [4장] 맞지 않는 정황", pause_after={"3": 0.5}))

# ───────── 숫자를 볼 수 있었던 사람 ─────────
sc.append(CH(HOLD(FX("access", "docs", {"kicker": "오픈AI 내부 목표치를 볼 수 있는 사람", "title": "장부를 본 사람들", "cols": 1, "cw": 1240, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "경영진", "title": "목표를 세운 사람들", "date": ""},
             {"tag": "이사회", "title": "목표를 보고받는 사람들", "date": ""},
             {"tag": "투자자", "title": "투자를 검토하며 자료를 받는 사람들", "date": ""}]},
    ["오픈AI 내부 목표치를 볼 수 있는 사람은 많지 않습니다.",
     "경영진, 이사회, 그리고 투자자입니다."],
    "", "[5장] 장부를 본 사람들", at=[("경영진", 1), ("이사회", 1), ("투자자", 1)])), "용의자 2·3·4"))
sc.append(S([],
    ["두 번째 용의자, 투자자입니다. 파이낸셜타임스는 오픈AI가 기존 투자자들에게 더 넣어 달라고 거세게 압박했다고 전했습니다.",
     "돈을 내야 하는 쪽에서는, 회사가 생각보다 덜 크고 있다는 숫자가 알려질수록 협상이 유리해집니다.",
     "하지만 투자자도 이미 지분을 들고 있습니다. 12월 4일 오픈AI의 큰 투자자인 소프트뱅크 주가는 7% 가까이 빠졌습니다. 숫자를 흘려 제 발등을 찍을 이유는 약합니다."],
    [P("소프트뱅크 약 -7%", s="12월 4일 · 오픈AI 투자자", line=2, at=0.45, sync=False)],
    "파이낸셜타임스 2026-12-01(TFN 인용) · 토큰타임스 2026-12-05", "[5장] 투자자"))
sc.append(S([],
    ["세 번째 용의자는 회사 안입니다. 컴퓨터를 얼마나 더 살 것인가를 두고, 오픈AI 안에서는 오래 긴장이 있었습니다.",
     "프라이어는 공개된 자리에서는 늘 같은 방향으로 말합니다."],
    [], "월스트리트저널 2026-04-28(CNBC 인용)", "[5장] 회사 안"))
sc.append(SOT("dc", N_F, S_F1, SRC_CNBC, "[5장] 원음⑤ 계속 투자, 계속 자금"))
sc.append(S([],
    ["하지만 4월 보도는, 회사 안에서 프라이어가 대금 걱정을 했다고 전했습니다. 더 사야 한다는 쪽과 돈이 감당 안 된다는 쪽이 회사 안에 함께 있다는 뜻입니다.",
     "회사 안에서 이대로는 안 된다고 생각하는 사람이 있다면, 숫자를 밖으로 꺼내는 건 회사를 멈춰 세우는 가장 빠른 방법일 수 있습니다.",
     "실제로 보도 직후 오픈AI는 직원들에게 이용자 수보다 당장의 매출을 먼저 챙기라는 내부 메모를 돌렸다고 블룸버그가 전했습니다. 회사의 방향이 바뀐 겁니다."],
    [P("내부 메모", s="이용자 수보다 당장의 매출 · 블룸버그 12월 4일", line=2, at=0.45, sync=False)],
    "월스트리트저널 2026-04-28 · 블룸버그 2026-12-04(캐피털브리프 인용)", "[5장] 내부의 저울"))
sc.append(S([],
    ["네 번째 이름도 빼놓을 수 없습니다. 일론 머스크입니다. 올해 5월 오픈AI를 상대로 낸 소송에서 배심원단은 오픈AI 손을 들어 줬고, 머스크는 항소하겠다고 했습니다.",
     "동기는 누구보다 오래됐습니다. 다만 머스크 역시 오픈AI 내부 목표치를 볼 수 있는 자리에 있지 않습니다.",
     "그렇다면 범인은 누구일까요? 여기서부터는 밸류노트의 해석입니다."],
    [P("5월 18일", s="머스크 소송 · 배심원단 오픈AI 승 · 항소 예고", line=0, at=0.35, sync=False, clock=True)],
    "알자지라·NBC 2026-05-18", "[R5] [5장] 머스크", pause_after={"2": 0.5}))

# ───────── 밸류노트의 해석 ─────────
sc.append(CH(S([],
    ["누가 숫자를 꺼냈는지, 증거는 없습니다. 월스트리트저널은 출처를 밝히지 않았고 오픈AI도 누가 흘렸는지 말한 적이 없습니다.",
     "다만 용의자를 두 줄로 세우면 그림이 보입니다. 숫자를 볼 수 있었던 사람, 그리고 숫자로 이득을 본 사람입니다."],
    [], "", "[해석] 증거는 없다", pause_after={"0": 0.5}), "밸류노트의 해석"))
sc.append(HOLD(FX("two", "vs2", {"kicker": "여기서부터는 밸류노트의 해석", "title": "두 줄이 겹치는 곳", "y0": 340, "items": [
        {"k": "볼 수 있었다", "big": "안쪽", "sub": "경영진 · 이사회 · 투자자"},
        {"k": "이득을 봤다", "big": "안팎 모두", "sub": "앤트로픽 · 투자자 · 회사 안"}],
        "foot": "밸류노트의 해석 · 유출자를 단정하지 않습니다"},
    ["두 줄이 겹치는 곳은 회사 바깥이 아니라 안쪽입니다. 값을 깎고 싶은 투자자, 혹은 회사의 방향을 바꾸고 싶은 안쪽 사람입니다.",
     "앤트로픽은 가장 큰 수혜자이지만, 방아쇠를 당긴 쪽이라기보다 방아쇠가 당겨진 뒤 그 자리에 서 있던 쪽에 가깝습니다."],
    "", "[해석] 두 줄", hl=[("안쪽입니다", 0), ("앤트로픽은", 1)])))
sc.append(S([],
    ["어쩌면 더 중요한 건 범인이 아닐지 모릅니다. 8개월 동안 같은 종류의 숫자가 세 번 밖으로 나왔다는 것, 회사 안에서 숫자를 둘러싼 긴장이 그만큼 크다는 뜻입니다."],
    [], "", "[해석] 범인보다 중요한 것"))

# ───────── 내 삼성전자 ─────────
sc.append(CH(S([],
    ["그런데 미국 비상장 회사 하나의 숫자에, 왜 서울이 더 크게 흔들렸을까요? 12월 4일 나스닥 선물은 2% 남짓 빠졌는데 코스피는 5% 빠졌습니다."],
    [P("나스닥 선물 -2% · 코스피 -5%", s="12월 4일", line=0, at=0.55, sync=False)],
    "TNW 2026-12-04 · 한국거래소 2026-12-04", "[6장] 왜 서울이 더"), "내 삼성전자는 왜"))
sc.append(HOLD(FX("chain", "chain", {"kicker": "오픈AI의 약속이 서울까지 오는 순서", "title": "맨 앞의 고객, 맨 뒤의 회사", "nodes": [
        {"k": "오픈AI 컴퓨팅 약정"}, {"k": "클라우드 서버 주문"}, {"k": "엔비디아 칩 주문"}, {"k": "한국 메모리 주문", "hi": True}],
        "step": 1.4, "dx": 430},
    ["오픈AI는 앞으로 몇 년 동안 수천억 달러 규모의 컴퓨터를 쓰겠다고 약속해 둔 회사입니다.",
     "그 약속이 클라우드 회사의 서버 주문이 되고, 엔비디아의 칩 주문이 되고, 그 칩에 붙는 메모리 주문이 됩니다.",
     "그 메모리를 만드는 곳이 삼성전자와 SK하이닉스입니다. 맨 앞의 고객이 멈칫하면, 맨 뒤의 회사는 숫자가 나오기도 전에 주가부터 흔들립니다."],
    "벤징가 2026-12-04(약정 규모 보도)", "[6장] 약속의 사슬", at=[("약속해", 0), ("서버 주문", 1), ("칩 주문", 1), ("메모리를", 2)])))
sc.append(HOLD(FX("watch", "docs", {"kicker": "앞으로 밸류노트가 볼 것", "title": "확인할 날짜와 신호", "cols": 1, "cw": 1240, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "수시", "title": "오픈AI 투자 유치 1조 2,500억 달러 마감 여부", "date": ""},
             {"tag": "12월 10일 06시", "title": "브로드컴 실적 · AI 칩 주문 전망", "date": ""},
             {"tag": "12월 10일 04시", "title": "미국 연준 금리 결정", "date": ""}]},
    ["그래서 앞으로 볼 것은 세 가지입니다.",
     "첫째, 오픈AI 투자 유치가 1조 2,500억 달러에 끝나는지, 더 낮아지는지입니다.",
     "둘째, 한국 시간 12월 10일 오전 6시쯤 나오는 브로드컴 실적입니다. 오픈AI의 자체 칩을 함께 만드는 회사라, AI 칩 주문 전망이 이번 걱정이 맞았는지 보여 줄 첫 숫자입니다.",
     "셋째, 같은 날 새벽 4시 미국 연준 금리 결정입니다. 금리가 오르면 큰 약정을 빚으로 버티는 회사들이 더 힘들어집니다."],
    "브로드컴 IR 2026-11-09(실적 발표일) · 나스닥 2026-09(브로드컴 3분기 콜)", "[볼 것] 날짜와 신호", at=[("첫째", 0), ("둘째", 1), ("셋째", 2)])))

# ───────── 마무리 ─────────
sc.append(S([],
    ["마지막으로, 처음의 그 인터뷰에서 프라이어가 가장 먼저 한 말을 들어 보겠습니다."],
    [], SRC_CNBC, "[콜백] 처음의 그 사람"))
sc.append(SOT("ending", N_F, S_F1, SRC_CNBC, "[콜백] 원음⑦ AI 수요는 진짜"))
sc.append(S([],
    ["한 달 전엔 자신감으로 들렸던 말이, 지금은 조금 다르게 들립니다.",
     "누가 오픈AI의 장부를 꺼냈는지는 아직 아무도 모릅니다. 다만 그 장부가 또 열린다면, 그날 가장 먼저 흔들리는 건 여러분의 계좌일 수 있습니다.",
     "여러분은 누가 꺼냈다고 보십니까? 생각을 댓글로 남겨 주세요."],
    [], "", "[마무리] [북엔드] [콜백] 누가 꺼냈나", pause_after={"0": 0.6}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

# ── 화면은 문장마다 직접 지정 (r190). 사진은 2026-12-06 모음 시트(/tmp/sheet0·1)로 직접 확인한 것만 ──
for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)
b = lambda n, t: (n, t)
CUTS = {
 "[훅] 이상한 점": [["oa_cnbc_friar_still_a.jpg", "commons_openaihq_1.jpg", "il_L261109p_file_network.jpeg"],
                ["il_L261202b_newspapers_dawn.png", "il_L261119u_leak_paper.png", "commons_openaihq_2.jpg"],
                ["il_L261109p_leak_screen.jpeg", "il_L261113g3_shadow_buyer.jpeg"],
                ["il_L261118a_lamp_document.png", "il_L261119u_intel_folder.png"],
                ["il_L261107m_kospi_board_red.jpeg", "commons_skhynix_3.jpg"],
                ["il_L261202b_ledger.png", "il_L261119u_padlock_crack.png"]],
 "[1장] 연 환산 매출": [["il_L261105k_cin_ledger.jpeg", "commons_datacenter_3.jpg"],
                   ["il_L261117n_night_desk_lamp.png", "il_L261119u_investor_desk.png", "il_L261129s_trading_desk.png"]],
 "[R1] 누군가의 입": [["il_L261114t_silhouette.png"], ["il_L261119u_press_room.png", "il_L261117n_phone_night_office.png", "il_L261123s_phone_red_night.png"], ["il_L261119u_three_doors.png"]],
 "[2장] 4월 보도": [["il_L261118a_office_tower_lights.png", "commons_datacenter_2.jpg", "il_L261119u_meeting_room.png"],
                ["il_L261118a_scale_dark.png", "il_L261117n_server_close.png", "il_L261119u_server_red.png"],
                ["commons_altman_1.jpg", "il_L261118a_tightrope.png"]],
 "[2장] 공동 성명": [["commons_altman_2.jpg", "il_L261202b_letter_desk.png", "il_L261121i_signing_desk.png"]],
 "[2장] 틈": [["il_L261202b_glass_meeting.png", "il_L261121j_vault_crack.png", "il_L261118a_boardroom_seven.png"], ["il_L261123s_earnings_desk.png"]],
 "[R2] 세 번": [["il_L261119u_calendar_pin.png"], ["il_L261118a_deadline_clock.png", "il_L261118a_hook_chess_night.png", "il_L261119u_chess_dark.png"], ["il_L261118a_revolving_door.png", "il_L261123s_tower_night.png"]],
 "[3장] 투자 유치 꺼냄": [["il_L261117n_contract_hand.png", b("oa_cnbc_friar_b", 30)]],
 "[3장] 모을 수 있을 때": [["il_L261121j_chandelier.png", "il_L261123s_wafer_light.png"]],
 "[3장] 내부 숫자를 보는 사람": [["il_L261129s_boardroom.png", "il_L261118a_shadow_investor.png"], ["il_L261121i_three_items.png", "il_L261123s_magnifier_chart.png"], ["il_L261121i_empty_cfo.png", "il_L261121i_data_harvest.png"]],
 "[R3] 가장 크게 웃은 쪽": [["il_L261126_go_corners.png", "il_L261123s_fork_road.png", "il_L261118a_chain_links.png"], ["commons_amodei_3.jpg", "il_L261121i_ipo_queue.png"]],
 "[4장] 첫 번째 용의자": [["commons_amodei_1.jpg", "commons_amodei_2.jpg", "il_L261121j_crowd_split.png"], [b("oa_yf_friar_a", 40), "il_L261117n_staff_meeting.png"]],
 "[4장] 순서와 동기": [["il_L261119u_red_board.png", "il_L261202b_brokerage_seoul.png", "il_L261123s_ipo_confetti.png"], ["il_L261116p_red_investor.png", "il_L261129s_chips_macro.png", "il_L261123s_trading_floor_red.png"], ["il_L261123s_dice_desk.png"]],
 "맞지 않는 정황": [["il_L261121j_padlock_shatter.png", "il_L261121i_encrypted_vault.png"], ["il_L261121i_super_hall.png", "il_L261117n_custom_chip.png", "il_L261121j_soc_room.png"], ["il_L261121i_shadow_ai.png", "il_L261123s_crossroads_person.png"], ["il_L261129s_laptop_shoulder.png"]],
 "[5장] 투자자": [["il_L261121j_analyst_call.png", "il_L261129s_dealing_room.png", "il_L261121j_bank_hall.png"], ["il_L261129s_calendar_desk.png", "il_L261123s_chip_on_scale.png"], ["il_L261129j_salarymen_cross.png", "il_L261121k_margin_call.png", "il_L261121j_kr_investor_night.png"]],
 "[5장] 회사 안": [["il_L261129s_two_towers.png", "il_L261123s_dc_cranes.png", "il_L261123s_storm_over_fab.png"], [b("oa_cnbc_friar_c", 20)]],
 "[5장] 내부의 저울": [["il_L261123s_hourglass_wafer.png", "il_L261123s_bond_glow.png", "commons_datacenter_4.jpg"], ["il_L261123s_sunrise_window.png", "il_L261124g_vault_door_open.jpeg", "il_L261129j_laptop_night.png"], ["il_L261129j_insurance_office.png", "il_L261129s_pov_morning.jpeg", "il_L261129s_pov_evening.jpeg"]],
 "[5장] 머스크": [["commons_musk_7_wide.jpg", "commons_musk_1.jpg", "il_L261119t_contract_clause.png"], ["commons_musk_8_wide.jpg", "il_L261121j_storm_skyline.png"], ["il_L261123s_long_road.png"]],
 "증거는 없다": [["il_L261123s_city_lights_on.png", "il_L261123s_empty_office_2002.png", "il_L261121i_shares_stack.png"], ["il_L261121i_baskets.png", "il_L261123s_notebook_morning.png"]],
 "[해석] 범인보다 중요한 것": [["il_L261121j_exchange_facade.png", "il_L261123s_wafer_shatter.png", "il_L261129s_holders_hall.png"]],
 "[6장] 왜 서울이 더": [["il_L261121j_kr_office_screens.png", "il_L261123s_sunrise_fab.png", "il_L261123s_fab_corridor_dawn.png"]],
 "[콜백] 처음의 그 사람": [["oa_cnbc_friar_still_a2.jpg", "oa_cnbc_friar_still_a3.jpg"]],
 "[마무리]": [["il_L261123s_fed_dawn.png"], ["il_L261129j_tax_desk.png", "il_L261129s_older_hands.png", "il_L261119t_kr_investor_night.png"], ["il_L261123s_chip_cliff.png"]],
}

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


base = json.load(open(HJ + '/scripts/youtube/long/specs/L261203-soxl-dca.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
spec["music"] = dict(spec["music"], bed=["social/music/own/bed_tension_b1.mp3@0", "social/music/own/bed_tension_a.mp3@0", "social/music/own/bed_tension_b2.mp3@0"],
                     note="L261205-jensen 과 같은 자체 제작 곡(2026-12-05 대표 '우리가 만든 걸로') · 순서만 b1→a→b2")
TITLE = "“폭발적인 분기” 한 달 뒤, 오픈AI 내부 장부가 또 새어 나왔다 | 누가 오픈AI를 무너뜨리려 하는가 | 삼성전자·SK하이닉스 6% 폭락"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261207-openai-leak",
 "scheduled_at": "2026-12-07T19:00:00+09:00", "manual": True, "qa_rev": 1,
 "opening": "프라이어 실제 영상(폭발적인 3분기) → 4주 뒤 내부 목표 -20% 보도 → 바깥에서 알 수 없는 숫자 → 처음이 아니다 → 코스피 -5% → 누가 왜 꺼냈나",
 "hook_type": "원음 콜드 오픈 + 이상한 점 + 질문",
 "endscreen_target": "L261205-jensen", "endscreen_also": "L261204-ant-btc",
 "title": TITLE,
 "doc_title": "누가 오픈AI의 장부를 꺼냈나",
 "title_en": "A month after a “breakout quarter,” OpenAI's internal numbers leaked again: who wants OpenAI to fall?",
 "description_head": "12월 4일 코스피가 5.01% 빠졌습니다. 시작은 하루 전 월스트리트저널에 실린 오픈AI 내부 매출 목표 미달 보도였습니다.\n한 달 전 오픈AI 최고재무책임자 사라 프라이어는 CNBC에 나와 3분기가 폭발적이었다고 말했습니다. 그런데 회사 안에서만 아는 4분기 목표치가 바깥으로 나왔고, 올해 4월에도 같은 일이 있었습니다. 12월 1일에는 투자 유치가 막혔다는 파이낸셜타임스 보도가 이어졌습니다.\n누가, 왜 지금 그 숫자를 꺼냈을까요. 앤트로픽·투자자·회사 안·머스크 네 용의자의 동기와 맞지 않는 정황을 실제 영상으로 따라갑니다.\n\n※ 이 영상은 누가 정보를 흘렸는지 단정하지 않습니다. 해석 구간은 제작진의 의견입니다. 월스트리트저널·파이낸셜타임스 보도는 익명 소식통 인용입니다.\n※ 일부 장면은 AI로 생성한 이미지입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "OpenAI CFO Sarah Friar called Q3 a breakout quarter on CNBC. Four weeks later the WSJ reported OpenAI's annualized revenue stalled at about $50B, nearly 20% below its internal Q4 target, the second such leak this year, two days after the FT reported a struggling funding round. Who benefits, and who could see the numbers? We weigh Anthropic, investors, insiders and Musk, with the evidence for and against each. Original audio with Korean subtitles. Interpretation is ours. Not investment advice.",
 "pinned_comment": "회사 안에서만 아는 숫자, 누가 꺼냈다고 보십니까?\n다음 날짜: 12월 10일 새벽 4시 연준 금리 결정 · 오전 6시쯤 브로드컴 실적.\n더 보기 👉 www.valuenote.co.kr\n\n※ 실제 영상: CNBC 2026.11.6 · 야후 파이낸스 2026.11.10·12.4. 유출자를 단정하지 않으며, 해석은 제작진의 의견입니다. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["바깥에서 알 수 없는 숫자", "8개월 동안 세 번", "누가 이득을 봤나"],
 "hook_hide": ["투자자", "회사 안", "안쪽", "범인"],
 "visual_review": {"photos_viewed": "2026-12-06 08:4x: 쓰는 사진 전부를 모음 시트 4장(/tmp/sheet0·1, s2_0, s3_0·1, s4)으로 직접 확인. 글자 보이는 사진(한국 신문·계약서·SK하이닉스 사양판)·다른 사람이 같이 나온 올트먼 사진·오픈AI가 아닌 천문대(commons_openaihq_3)·같은 사진 중복(musk_3_wide=musk_7_wide)은 뺌. AI 인물 사진 없음",
   "line_map": "2026-12-06 08:4x: 모든 장면 화면을 문장별로 직접 지정(CUTS), 자동 채움(BR) 없음. 프라이어 실제 영상 조각은 클립 도착 뒤 구간 확인",
   "ai_person_ok": []},
 "viewer_question": "회사 안에서만 아는 오픈AI의 숫자는 누가, 왜 지금 꺼냈나",
 "tags": ["오픈AI", "샘 올트먼", "사라 프라이어", "앤트로픽", "오픈AI 매출", "코스피 폭락", "삼성전자", "SK하이닉스", "AI 버블", "월스트리트저널", "브로드컴", "엔비디아"],
 "search_keywords": ["오픈AI 매출", "코스피 폭락 이유", "오픈AI 쇼크", "삼성전자 하락 이유", "앤트로픽 주가"],
 "sources": ["CNBC Squawk on the Street 2026.11.6(사라 프라이어)", "야후 파이낸스 2026.11.10·12.4", "월스트리트저널 2026.4.28·12.3(CNBC·로이터·블룸버그 인용)", "파이낸셜타임스 2026.12.1", "블룸버그 2026.12.4", "한국거래소 2026.12.4", "벤징가·모틀리풀 2026.12.4"],
 "format_note": "2026-12-06 대표 00:41 'Just In Time은 원음 하나를 쭉 풀어가며 추리·범죄 느낌으로 제목을 뽑는다, 우리도 그렇게' — 프라이어 한 사람의 실제 영상으로 처음과 끝, 진행자 컷 없음",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 구간은 클립 도착 뒤 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-12-06 — 썸네일은 drafts/L261207-openai-leak_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "commons_altman_1.jpg", "focus_x": 0.6, "l1": "역대급이라더니", "l2": "내부 장부 또 유출", "pos": "left"},
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
