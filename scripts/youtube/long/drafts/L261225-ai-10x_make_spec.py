import json, os, re, subprocess
# "내년 AI 10배 빨라진다"는 3명, 전부 앤트로픽 주주 — 말한 사람의 자리·실제로 산 것·빚 (2026-12-24 대표 07:45 기획 지시 → 07:50 제목 명확하게 → 07:57 Y2K 멸망론 사례 추가 → 07:58 '후킹 엄청 세게 · 원음 넣고 바로 렌더링')
# 기획: 프로젝트 문서 claude/youtube/drafts/P261225-ai-10x-wallets-plan.md · yt_plans P261225-ai-10x
# 원칙: AI 발전은 사실로 두고 '과하게 겁주는 말'만 따진다 · 특이점이 오는지 판정 없음 · 주가 전망·매수·매도 판단 없음 · 특정 유튜버·강의 이름 없음 · 실제 영상+한국어 자막 · 국내 방송 화면 금지
# 주의: 원고 작성자(Claude)는 앤트로픽이 만든 모델 — 앤트로픽 주주 세 사람을 다루는 편이라 사실(지분·발언·손실)만 쓰고 평가하지 않는다(설명란 고지)
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261225-ai-10x'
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
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261225-ai-10x_sots.json')))
_BUSY = {}
for _c in _SOTS0.values(): _BUSY.setdefault(_c['clip'][:-4], []).append((_c['start'] - 1, _c['start'] + _c['dur'] + 1))
BR_USED = set()
DEFAULT_BR = [[]]
EXPLICIT = set()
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

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261216-ai-swarm_fx.py ──
TAG = 'L261225x'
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



# ───────── 출처 ─────────
SRC_SKY = "스카이뉴스 2026-12-15 잭 클라크 인터뷰(로울런드 맨소프)"
SRC_JCW = "블룸버그 억만장자 지수(2026-11 S-1/A 지분 약 1.3%) · 포브스 2026-12"
SRC_IPO = "포브스 2026-11-19·12월(앤트로픽 나스닥 상장, 공모가 83달러)"
SRC_PLG = "앤트로픽 투자설명서(공동 창업자 7명 지분 80% 기부 서약 · 철회 가능) 보도 2026-11-24"
SRC_GIL = "엘라드 길 'AI 10X acceleration in 2027' X 2026-12-17 · 조회 수 2026-12-20 기준"
SRC_NP = "No Priors 팟캐스트 2026-12(엘라드 길·사라 궈)"
SRC_GILP = "엘라드 길 투자 이력(본인 공개 · aiposthub 2026-12-19 정리)"
SRC_LEO = "레오폴드 아셴브레너 '상황 인식' 2024-06 · 드와케시 파텔 팟캐스트 2024-06"
SRC_SA = "야후 파이낸스 2026-12-08 · 월스트리트저널 2026-11-25(시추에이셔널 어웨어니스 3분기 투자자 서한)"
SRC_SAK = "주간경향 팩트체크 2026-12-20(서한 원문 대조)"
SRC_Y2K = "가트너 추정(로이터 1999-12-01) · 미국 상무부 1999-11 · 컴퓨터월드"
SRC_CLI = "백악관 Y2K 준비 발표 1999-11-10(클린턴 대통령 도서관 공식 기록)"
SRC_TIME = "타임 1999-01-18 표지 · NPR 2024-12-28"
SRC_KR99 = "전자신문 '100대 사건: Y2K 공포'(1999-12-31 정부종합상황실)"
SRC_PENG = "펑지 웨이보 2026-12-12(IT즈자 전재) · 이오플래닛 2026-12-23 원문 정리"
SRC_FX = "환율 2026-12-18 기준(1달러 약 1,340원)"

NO_SOT = os.environ.get('NO_SOT') == '1'
sc = []

# ───────── 콜드 오픈 (2026-12-24 07:58 대표 '후킹이 엄청 세야 돼') ─────────
if not NO_SOT:
    sc.append(SOT("hook", "잭 클라크", "앤트로픽 공동 창업자 · 2026.12.15 스카이뉴스", SRC_SKY, "[훅] 실제 영상① 자 두세요"))
sc.append(S([],
    ["이 말을 한 사람은 재산이 41조 원인 AI 회사 창업자입니다."],
    [P("41조 원", s="잭 클라크 추정 재산 · 포브스 2026년 12월", line=0, at=0.35, sync=False)],
    SRC_JCW, "[훅] 41조 원", pause_after={"0": 0.3}))
sc.append(S([],
    ["2일 뒤에는 실리콘밸리 투자자가 내년 AI가 10배 빨라진다는 글을 올렸고, 이 글은 3일 만에 4,400만 번 읽혔습니다."],
    [P("4,400만 번", s="엘라드 길의 글 · 3일 동안", line=0, at=0.6, sync=False)],
    SRC_GIL, "[훅] 4,400만 번"))
sc.append(S([],
    ["한 달 전에는 25살 펀드매니저가 2027년 한 해에 3년 치 발전이 온다는 167쪽짜리 편지를 투자자들에게 보냈습니다."],
    [P("167쪽", s="레오폴드 아셴브레너 투자자 서한", line=0, at=0.55, sync=False)],
    SRC_SA, "[훅] 167쪽 편지"))
sc.append(S([],
    ["한국에서도 지금 안 하면 끝이라는 영상이 쏟아지고 있습니다.",
     "그런데 이 말을 한 세 사람은 무엇을 들고 있었을까요? 세 사람에게는 공통점이 하나 있습니다."],
    [], SRC_GIL, "[훅] 한국의 영상들", pause_after={"1": 0.5}))
sc.append(HOLD(FX("who0", "chain", {"kicker": "\"내년 AI 10배\"를 말한 세 사람", "title": "전부 앤트로픽에 돈을 걸었다", "links": False, "dx": 570, "cw": 520, "chh": 250, "ks": 64, "ss": 38, "koff": 52, "soff": 30,
    "nodes": [{"k": "잭 클라크", "sub": "공동 창업자|지분 약 1.3%"}, {"k": "엘라드 길", "sub": "초기 투자자|4,400만 번 읽힌 글"}, {"k": "아셴브레너", "sub": "펀드의 약 절반|167쪽 편지"}]},
    ["세 사람 모두 같은 회사에 돈이 걸려 있습니다. 클로드를 만드는 회사, 앤트로픽입니다.",
     "창업자, 초기 투자자, 그리고 펀드의 절반을 이 회사에 넣은 사람입니다."],
    SRC_JCW + " · " + SRC_GILP + " · " + SRC_SA, "[훅] 전부 앤트로픽", at=[("창업자,", 0), ("초기 투자자", 1), ("그리고 펀드의", 2)])))
sc.append(S([],
    ["그중 한 명은 올여름, 한 달 만에 67%를 잃었습니다. 한국 투자자가 가장 많이 가진 반도체 주식 때문이었습니다.",
     "27년 전에도 세상은 날짜 하나를 두고 똑같이 떨었습니다. 그때 돈을 번 사람과 잃은 사람이 누구였는지도 보겠습니다."],
    [P("-67%", s="2026년 7월 한 달", line=0, at=0.3, sync=False)],
    SRC_SAK, "[훅] [약속] 67%와 1999년", pause_after={"0": 0.4}))
sc.append(S([],
    ["내년이 정말 10배일지 따지기 전에 확인할 것이 있습니다. 이 말을 누가, 무엇을 들고 했느냐입니다."],
    [], SRC_SKY, "[훅] 질문", pause_after={"0": 0.5}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장 잭 클라크 ─────────
sc.append(CH(S([],
    ["잭 클라크는 개발자가 아닙니다. 대학에서 영문학과 문예창작을 공부했고, 2016년까지 블룸버그에서 AI를 취재하던 기자였습니다.",
     "2021년, 오픈AI를 나온 동료 6명과 함께 앤트로픽을 세웠습니다."],
    [], SRC_JCW, "[1장] 기자에서 창업자로"), "첫 번째 사람, 창업자"))
sc.append(S([],
    ["앤트로픽은 올해 11월 19일 나스닥에 상장했습니다. 공모가는 83달러, 약 11만 원이었고, 한 달 만에 50% 넘게 올랐습니다."],
    [P("83달러", s="공모가 · 약 11만 원", line=0, at=0.35, sync=False)],
    SRC_IPO + " · " + SRC_FX, "[1장] 상장"))
sc.append(HOLD(FX("stake", "vs2", {"kicker": "잭 클라크 · 앤트로픽 공동 창업자", "title": "기자에서 41조 원 부자로", "y0": 340, "hl_style": "pop", "items": [
        {"k": "앤트로픽 지분", "big": "약 1.3", "unit": "%", "bs": 96},
        {"k": "올해 초 재산", "big": "37억", "unit": "달러 · 약 5조 원", "bs": 96},
        {"k": "12월 재산", "big": "310억", "unit": "달러 · 약 41조 원", "bs": 96, "color": "red"}]},
    ["잭 클라크의 지분은 약 1.3%입니다.",
     "포브스 추정으로 올해 초 37억 달러였던 재산은,",
     "12월에 310억 달러, 약 41조 원이 됐습니다. AI가 빨라질수록 가장 크게 이익을 보는 자리입니다."],
    SRC_JCW + " · " + SRC_FX, "[1장] 지분과 재산", hl=[("약 1.3%", 0), ("37억 달러", 1), ("310억 달러", 2)])))
sc.append(S([],
    ["그러면 이런 생각이 듭니다. 자기 회사 주가 오르라고 하는 말이 아닐까.",
     "그런데 같은 인터뷰에는 한국에 거의 전해지지 않은 대목이 있습니다. AI가 다음 AI를 스스로 만드는 단계, 재귀적 자기 개선에 대한 답입니다."],
    [], SRC_SKY, "[1장] 전해지지 않은 대목", pause_after={"0": 0.5}))
if not NO_SOT:
    sc.append(SOT("rsi", "잭 클라크", "앤트로픽 공동 창업자 · 2026.12.15 스카이뉴스", SRC_SKY, "[1장] 실제 영상② 가능과 허용"))
    sc.append(S([], ["그는 회사가 이미 사람을 옮겼다고도 말했습니다."], [], SRC_SKY, "[1장] 인력 예고"))
    sc.append(SOT("staff", "잭 클라크", "앤트로픽 공동 창업자 · 2026.12.15 스카이뉴스", SRC_SKY, "[1장] 실제 영상③ 100명"))
sc.append(S([],
    ["공동 창업자 7명은 지분의 80%를 기부하겠다고 서약했습니다. 다만 투자설명서에는 이 서약을 철회할 수 있고 법적 구속력이 없다고 적혀 있습니다.",
     "빨라진다고 말한 사람이, 같은 자리에서 속도를 늦추자고 말했습니다. 한국에 퍼진 것은 앞 문장뿐이었습니다."],
    [P("80%", s="공동 창업자 7명의 기부 서약 · 철회 가능", line=0, at=0.3, sync=False)],
    SRC_PLG + " · " + SRC_SKY, "[1장] 서약과 앞 문장", pause_after={"1": 0.5}))
sc.append(S([],
    ["창업자는 그렇다고 하겠습니다. 그런데 이 말을 4,400만 번 읽히게 만든 사람은 회사 밖에 있었습니다."],
    [], SRC_GIL, "[R1] 회사 밖의 사람", pause_after={"0": 0.5}))

# ───────── 2장 엘라드 길 ─────────
sc.append(CH(S([],
    ["12월 17일, 엘라드 길이 X에 글 하나를 올렸습니다. 제목은 2027년 AI 10배 가속입니다.",
     "엘라드 길은 구글 초기 직원이자 트위터 부사장 출신입니다. 에어비앤비와 스트라이프, 코인베이스에 일찍 투자한 실리콘밸리의 대표적인 개인 투자자입니다."],
    [], SRC_GIL + " · " + SRC_GILP, "[2장] 엘라드 길"), "두 번째 사람, 투자자"))
sc.append(S([],
    ["글은 3일 만에 약 4,400만 번 읽혔습니다.",
     "일론 머스크는 2시간 만에 이렇게 답했습니다. 대략 맞는 말이다."],
    [quote(["“대략 맞는 말이다.”"], "일론 머스크 · X 답글 2026.12.17", line=1, at=0.45)],
    SRC_GIL, "[2장] 머스크의 답", pause_after={"1": 0.6}))
if not NO_SOT:
    sc.append(S([], ["글의 핵심은 그가 진행하는 팟캐스트에서 직접 한 이 말입니다."], [], SRC_NP, "[2장] 팟캐스트 예고"))
    sc.append(SOT("gilc", "엘라드 길", "투자자 · 2026.12 No Priors 팟캐스트", SRC_NP, "[2장] 실제 영상④ 99%"))
sc.append(HOLD(FX("tiers", "vs2", {"kicker": "엘라드 길의 글 · 2026년 12월 17일", "title": "세 부류로 갈린다", "y0": 340, "hl_style": "pop", "items": [
        {"k": "대부분의 사람", "big": "99", "unit": "% · 1~2년 뒤처짐", "bs": 100},
        {"k": "일하는 방식을 바꾼 사람", "big": "1", "unit": "% · 지금 곡선 위", "bs": 100},
        {"k": "AI 연구소 직원", "big": "0.0001", "unit": "% · 이미 미래", "bs": 100, "color": "red"}]},
    ["99%는 1~2년 뒤처져 있고,",
     "1%만 지금의 발전 속도에 올라타 있으며,",
     "0.0001%, 앞선 AI 연구소의 직원들은 이미 미래에 산다는 주장입니다."],
    SRC_GIL, "[2장] 99·1·0.0001", hl=[("99%는", 0), ("1%만", 1), ("0.0001%", 2)])))
sc.append(S([],
    ["이 글이 한국에서는 99%가 되지 않으려면 지금 시작하라는 말로 옮겨졌습니다.",
     "엘라드 길은 앤트로픽의 초기 투자자입니다. 글에서 예로 든 퍼플렉시티와 코그니션도 그가 투자한 회사입니다."],
    [], SRC_GILP, "[2장] 초기 투자자", pause_after={"0": 0.4}))
sc.append(S([],
    ["그런데 정작 본인은 이 글을 이렇게 불렀습니다. 잠이 모자란 투자자의 생각."],
    [quote(["“잠이 모자란 투자자의 생각”"], "엘라드 길 · 본인 글에 대한 설명", line=0, at=0.55)],
    SRC_GIL, "[2장] 잠이 모자란 투자자", pause_after={"0": 0.6}))
sc.append(S([],
    ["그리고 예측 가운데 많은 것이 틀릴 수 있다고 적었습니다. 방금 들으신 대로, 말로도 틀릴 수 있다는 단서를 먼저 달았습니다.",
     "이 단서는 한국에 오지 않았습니다."],
    [], SRC_GIL + " · " + SRC_NP, "[2장] 틀릴 수 있다", pause_after={"1": 0.5}))
sc.append(S([],
    ["여기까지 보면 결론은 간단해 보입니다. AI 회사 주주들이 자기 주식 오르라고 하는 말이라는 것입니다.",
     "그런데 우리는 이런 일을 한 번 겪은 적이 있습니다. 그때 전부 과장이라고 했던 사람들도 절반만 맞았습니다."],
    [], SRC_Y2K, "[가짜 결말] 장삿속일까", pause_after={"0": 0.6, "1": 0.5}))

# ───────── 3장 1999년 12월 31일 (2026-12-24 07:57 대표: 밀레니엄 멸망론으로 분위기 조장한 사례 — 'AI 발전은 명확, 말이 과하다') ─────────
sc.append(CH(S([],
    ["1999년, 세상은 날짜 하나를 두려워했습니다. 2000년 1월 1일 0시입니다."],
    [P("2000년 1월 1일 0시", s="Y2K · 밀레니엄 버그", line=0, at=0.45, sync=False)],
    SRC_Y2K, "[3장] 날짜 하나", pause_after={"0": 0.4}), "1999년 12월 31일"))
sc.append(HOLD(FX("bug", "term", {"kicker": "Y2K · 밀레니엄 버그", "title": "컴퓨터가 읽는 연도", "bar": "date field", "keep": 3,
    "rows": [{"who": "1999년", "text": "99"}, {"who": "2000년", "text": "00"}, {"who": "컴퓨터", "text": "00 → 1900년?", "red": True}]},
    ["당시 컴퓨터는 연도를 뒤 두 자리로만 적었습니다. 1999년은 99,",
     "2000년은 00입니다.",
     "그래서 컴퓨터가 2000년을 1900년으로 읽을 수 있다는 문제였습니다."],
    SRC_Y2K, "[3장] 버그 설명", at=[("당시 컴퓨터는", 0), ("2000년은 00", 1), ("그래서 컴퓨터가", 2)])))
sc.append(S([],
    ["비행기가 떨어진다, 은행 잔고가 사라진다, 발전소가 멈춘다는 말이 돌았습니다.",
     "타임지는 1999년 1월 표지에 이렇게 썼습니다. 세상의 종말?"],
    [P("“세상의 종말!?!”", s="타임 1999년 1월 18일 자 표지", line=1, at=0.55, sync=False)],
    SRC_TIME, "[3장] 종말 표지", pause_after={"1": 0.5}))
sc.append(S([],
    ["미국에서는 발전기와 비상식량이 팔렸고, 집 안에 식량 창고를 만든 사람들이 뉴스에 나왔습니다.",
     "한국 정부도 12월 31일 밤 종합상황실을 열었고, 국무총리가 직접 점검했습니다."],
    [], SRC_TIME + " · " + SRC_KR99, "[3장] 비축과 상황실"))
sc.append(S([],
    ["그리고 2000년 1월 1일. 큰 사고는 없었습니다.",
     "그러면 전부 거짓말이었을까요? 아닙니다. 버그는 진짜였습니다."],
    [], SRC_Y2K, "[3장] 아무 일도 없었다", pause_after={"0": 0.7, "1": 0.4}))
sc.append(HOLD(FX("y2k", "vs2", {"kicker": "Y2K 대응 · 1999년", "title": "아무 일도 없었던 이유", "y0": 340, "hl_style": "pop", "items": [
        {"k": "전 세계가 쓴 돈", "big": "3,000억", "unit": "달러 · 약 400조 원", "bs": 92},
        {"k": "미국 정부 핵심 시스템", "big": "99", "unit": "% 이상 수정", "bs": 92},
        {"k": "2000년 1월 1일 큰 사고", "big": "0", "unit": "건", "bs": 92, "color": "red"}]},
    ["전 세계가 이 문제를 고치는 데 쓴 돈은 약 3,000억 달러, 지금 환율로 400조 원입니다.",
     "미국 정부는 핵심 시스템의 99% 이상을 미리 고쳤습니다.",
     "아무 일도 없었던 건, 수많은 개발자가 밤을 새워 고쳤기 때문입니다."],
    SRC_Y2K + " · " + SRC_CLI + " · " + SRC_FX, "[3장] 고친 사람들", hl=[("3,000억 달러", 0), ("99% 이상", 1), ("아무 일도", 2)])))
if not NO_SOT:
    sc.append(S([], ["1999년 11월, 빌 클린턴 미국 대통령은 이렇게 말했습니다."], [], SRC_CLI, "[3장] 클린턴 예고"))
    sc.append(SOT("clinton", "빌 클린턴", "미국 대통령 · 1999.11.10 백악관 Y2K 준비 발표", SRC_CLI, "[3장] 실제 영상⑤ 마지막 두통"))
sc.append(S([],
    ["문제는 진짜였고, 사람들이 고쳤고, 공포는 과했습니다.",
     "그리고 그 공포로 돈을 번 쪽이 있었습니다. 생존 용품을 판 사람들, 그리고 위험을 부풀렸다는 비판을 받은 컨설팅 회사들입니다.",
     "손해를 본 사람은 컴퓨터를 무시한 사람이 아니었습니다.",
     "겁을 먹고 쓰지 않아도 될 돈을 쓴 사람이었습니다."],
    [], SRC_KR99 + " · " + SRC_TIME, "[3장] 누가 벌고 누가 잃었나", pause_after={"0": 0.5, "3": 0.6}))
sc.append(HOLD(FX("cmp", "term", {"kicker": "27년 간격", "title": "1999년과 2026년", "bar": "then / now", "keep": 3,
    "rows": [{"who": "날짜", "text": "2000년 1월 1일 → 2027년"}, {"who": "실체", "text": "버그는 진짜 → AI 발전도 진짜"}, {"who": "파는 말", "text": "\"다 멈춘다\" → \"지금 안 하면 끝\"", "red": True}]},
    ["그때는 2000년 1월 1일이었고, 지금은 2027년입니다.",
     "그때 버그가 진짜였듯, 지금 AI의 발전도 진짜입니다.",
     "달라지지 않은 건, 날짜를 걸고 겁을 주는 말이 가장 빨리 퍼진다는 점입니다."],
    SRC_Y2K + " · " + SRC_GIL, "[3장] 1999와 2026", at=[("그때는 2000년", 0), ("그때 버그가", 1), ("달라지지 않은 건", 2)])))
sc.append(S([],
    ["그런데 2026년에는 겁을 먹은 정도가 아니라, 빚을 내서 이 미래에 돈을 건 사람이 있습니다. 세 번째 사람입니다."],
    [], SRC_SA, "[R3] 빚을 낸 사람", pause_after={"0": 0.5}))

# ───────── 4장 아셴브레너 ─────────
sc.append(CH(S([],
    ["레오폴드 아셴브레너는 독일에서 태어나 19살에 컬럼비아대를 수석으로 졸업했고, 오픈AI에서 일했습니다.",
     "2024년 6월, 그는 165쪽짜리 글을 냈습니다. 제목은 상황 인식입니다."],
    [], SRC_LEO, "[4장] 19살 수석 졸업"), "세 번째 사람, 펀드매니저"))
if not NO_SOT:
    sc.append(SOT("leo", "레오폴드 아셴브레너", "당시 22살 · 2024.6 드와케시 파텔 팟캐스트", SRC_LEO, "[4장] 실제 영상⑥ 2027~2028년"))
sc.append(S([],
    ["그는 글만 쓰지 않았습니다. 23살에 같은 이름의 헤지펀드를 만들어 이 예측에 돈을 걸었습니다."],
    [], SRC_SA, "[4장] 예측에 건 돈"))
sc.append(HOLD(FX("fund", "vs2", {"kicker": "시추에이셔널 어웨어니스 펀드 · 운용 자산", "title": "60조 원에서 13조 원으로", "y0": 330, "hl_style": "pop", "items": [
        {"k": "2026년 여름", "big": "450억", "unit": "달러 · 약 60조 원", "bs": 100},
        {"k": "2026년 11월", "big": "약 100억", "unit": "달러 · 약 13조 원", "bs": 100, "color": "red"}]},
    ["펀드는 올해 여름 450억 달러, 약 60조 원까지 불었습니다.",
     "그리고 11월에는 약 100억 달러, 13조 원이 됐습니다."],
    SRC_SA + " · " + SRC_FX, "[4장] 60조에서 13조", hl=[("450억 달러", 0), ("약 100억 달러", 1)])))
sc.append(S([],
    ["7월 한 달 동안 67%가 사라졌습니다.",
     "그가 크게 들고 있던 종목은 메모리 반도체였습니다. SK하이닉스와 샌디스크, 마이크론입니다."],
    [P("-67%", s="2026년 7월 한 달 · 투자자 서한", line=0, at=0.3, sync=False)],
    SRC_SAK + " · " + SRC_SA, "[4장] [콜백] 메모리 반도체", pause_after={"0": 0.5}))
sc.append(HOLD(FX("lev", "chain", {"kicker": "2026년 7월 · 보도 기준", "title": "한 달 만에 무너진 순서", "dx": 440, "cw": 390, "chh": 250, "ks": 54, "ss": 34, "koff": 52, "soff": 28,
    "nodes": [{"k": "빚", "sub": "자기 돈의|최대 4배"}, {"k": "주가 하락", "sub": "SK하이닉스|샌디스크"}, {"k": "담보 요구", "sub": "은행들이|더 내라"}, {"k": "헐값 매각", "sub": "시타델이|10% 넘게 싸게"}]},
    ["문제는 빚이었습니다. 보도에 따르면 펀드는 자기 돈의 최대 4배까지 빌려 투자했습니다.",
     "SK하이닉스와 샌디스크 주가가 꺾이자,",
     "은행들이 담보를 더 내라고 요구했습니다.",
     "버티지 못한 주식은 켄 그리핀의 시타델이 시가보다 10% 넘게 싼 값에 가져갔습니다."],
    SRC_SA, "[4장] 빚의 순서", at=[("문제는 빚", 0), ("SK하이닉스와", 1), ("은행들이", 2), ("버티지 못한", 3)])))
sc.append(S([],
    ["그러면 그의 예측이 틀렸던 걸까요? 그렇게 말하기도 어렵습니다.",
     "앤트로픽의 매출은 그의 전망처럼 빠르게 늘었고, 펀드는 그 한 달을 겪고도 설립 이후 수익률이 477%입니다.",
     "방향은 맞았습니다. 그런데 시기는 맞히지 못했습니다. AI에 가장 확신이 컸던 사람도 한 달 뒤를 알지 못했습니다."],
    [P("+477%", s="펀드 설립 이후 수익률 · 투자자 서한", line=1, at=0.55, color="green", sync=False)],
    SRC_SAK, "[4장] 방향은 맞았다", pause_after={"0": 0.4, "2": 0.6}))
sc.append(S([],
    ["그는 11월 편지에서 7월의 책임이 자신에게 있다고 인정했고, 빚을 줄였다고 밝혔습니다.",
     "그리고 지금 펀드의 약 절반은 한 회사에 들어가 있습니다. 앤트로픽입니다."],
    [P("약 절반", s="펀드 자산 중 앤트로픽 · 야후 파이낸스", line=1, at=0.3, sync=False)],
    SRC_SAK + " · " + SRC_SA, "[4장] [콜백] 다시 앤트로픽", pause_after={"1": 0.6}))
sc.append(S([],
    ["방향을 맞힌 사람도 날짜는 몰랐습니다. 그런데 한국에 퍼진 말에는 전부 날짜가 붙어 있습니다. 내년, 2027년, 지금 당장."],
    [], SRC_SA, "[4장] 날짜는 모른다", pause_after={"0": 0.6}))

# ───────── 5장 그래서 어디까지 믿나 ─────────
sc.append(CH(HOLD(FX("three", "term", {"kicker": "\"내년 AI 10배\"를 말한 세 사람", "title": "한 말, 가진 것, 한 일", "bar": "said / owns / did", "keep": 3,
    "rows": [{"who": "잭 클라크", "text": "지분 약 1.3% · 인력 100명을 안전으로"},
             {"who": "엘라드 길", "text": "초기 투자자 · \"많이 틀릴 수 있다\""},
             {"who": "아셴브레너", "text": "펀드의 약 절반 · 한 달에 -67%", "red": True}]},
    ["잭 클라크는 지분을 가진 창업자이면서, 인력 100명을 안전 쪽으로 옮겼습니다.",
     "엘라드 길은 초기 투자자이면서, 자기 예측이 많이 틀릴 수 있다고 적었습니다.",
     "아셴브레너는 가장 크게 걸었고, 가장 크게 잃었습니다."],
    SRC_JCW + " · " + SRC_GILP + " · " + SRC_SA, "[5장] 세 사람 정리", at=[("잭 클라크는", 0), ("엘라드 길은", 1), ("아셴브레너는", 2)])), "그래서 어디까지 믿나"))
sc.append(S([],
    ["세 사람이 거짓말을 한 것은 아닙니다. 자기 돈과 회사를 건 사람들입니다.",
     "다만 세 사람 모두 AI가 빨라질수록 이익을 보는 자리에 있습니다.",
     "그리고 세 사람 모두 단서를 달았습니다. 속도를 늦춰야 한다, 틀릴 수 있다, 내 책임이었다. 한국에 온 것은 10배라는 숫자뿐이었습니다."],
    [], SRC_JCW + " · " + SRC_NP + " · " + SRC_SAK, "[5장] 진심과 자리", pause_after={"0": 0.4, "1": 0.4, "2": 0.6}))
sc.append(S([],
    ["대수면 이론도 같습니다. 출발은 게임 검은 신화 오공을 만든 펑지가 12월 12일에 쓴 글입니다.",
     "원문에는 대수면이라는 말이 없습니다. 그가 쓴 것은 이런 문장이었습니다. 불안해서 AI 강의를 사지 마라."],
    [quote(["“불안해서 AI 강의를 사지 마라.”"], "펑지 · 게임사이언스 창업자 · 웨이보 2026.12.12(요약)", line=1, at=0.55)],
    SRC_PENG, "[5장] 대수면의 원문", pause_after={"1": 0.6}))
sc.append(S([],
    ["남는 힘으로는 사람을 더 만나고, 실제 현장에 더 들어가라고 했습니다."],
    [], SRC_PENG, "[5장] 사람과 현장", pause_after={"0": 0.5}))
sc.append(HOLD(FX("watch", "chain", {"kicker": "1999년에도 2026년에도", "title": "겁을 주는 말을 들으면", "links": False, "dx": 570, "cw": 520, "chh": 250, "ks": 64, "ss": 38, "koff": 52, "soff": 30,
    "nodes": [{"k": "자리", "sub": "말한 사람이|무엇으로 돈을 버는지"}, {"k": "뒷문장", "sub": "전해지지 않은|단서"}, {"k": "날짜", "sub": "누가, 왜|그 날짜를 말했는지"}]},
    ["그래서 겁을 주는 말을 들으면 세 가지를 확인하면 됩니다. 말한 사람이 무엇으로 돈을 버는 자리에 있는지,",
     "전해지지 않은 뒷문장은 무엇이었는지,",
     "그리고 그 날짜를 누가, 왜 말했는지입니다."],
    SRC_SKY + " · " + SRC_GIL, "[5장] 확인할 세 가지", at=[("말한 사람이", 0), ("전해지지 않은", 1), ("그리고 그 날짜를", 2)])))

# ───────── 마무리 ─────────
sc.append(CH(S([],
    ["처음 들은 말로 돌아가 보겠습니다. 내년은 올해의 10배처럼 느껴질 겁니다.",
     "정말 그럴지는 밸류노트도 모릅니다. AI가 빨라지고 있다는 것은 사실입니다.",
     "다만 1999년에도 2026년에도, 날짜를 걸고 겁을 주는 말은 실제보다 크게 들렸습니다.",
     "서두르기 전에, 그 말을 누가 했는지부터 확인하시길 바랍니다."],
    [], SRC_SKY + " · " + SRC_Y2K, "[마무리] [북엔드] [콜백] 처음 들은 말", pause_after={"0": 0.6, "1": 0.4, "2": 0.4, "3": 0.9}), "그래서 지금"))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})
for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)

b = lambda n, t: (n, t)
I = lambda s: f"il_L261225x_{s}.png"
HAS = lambda n: os.path.exists(LIB + n + ".mp4")

# ── 화면 지정: 문장마다 직접 (자동 채움 없음) — 인물 문장엔 그 인물의 실제 영상(본인이 화면에 있는 구간만), 나머지는 문장 내용의 사진 ──
# 구간 확인(2026-12-24 장면 시트): 스카이뉴스는 진행자 단독 구간을 피함 · No Priors는 보라색 테두리를 잘라냄 · Y2K는 KENS 5(1999 자료 화면)·ABC 12/31 운영센터 화면·클린턴 공식 영상
CROP["tx_gil_a"] = CROP["tx_gil_b"] = CROP["tx_gil_c"] = "crop=iw*0.92:ih*0.84:iw*0.04:ih*0.07,"
CA, CB, CC, GA, GB, GC, LB = "tx_clark_a", "tx_clark_b", "tx_clark_c", "tx_gil_a", "tx_gil_b", "tx_gil_c", "tx_leo_b"
KA, KB, KE, OP = "tx_y2k_clinton_a", "tx_y2k_clinton_b", "tx_y2k_kens", "tx_y2k_abc"   # OP = ABC 1999-12-31 보도 속 인터넷 운영센터 화면(57~99초). tx_y2k_nbc(NBC, 방송 자막·올린 사람 표시)는 쓰지 않는다
# 구간 초는 시안(2612232355)에서 확인한 실제 시각 — 스카이뉴스: 진행자 단독(0~3·27~33·63~69·117~) 제외 / KENS: 통조림 27·창고 39·가게 45·컴퓨터 57·책 63·단말기 69·테이프 81·찬장 93·선반 99
CUTS = {
 "[훅] 41조 원": [[b(CA, 92)]],
 "[훅] 4,400만 번": [[b(GB, 2), I("post_phone"), b(GB, 8)]],
 "[훅] 167쪽 편지": [[b(LB, 2), I("letter_stack"), b(LB, 8)]],
 "[훅] 한국의 영상들": [[I("night_worker"), I("apartment_night")],
                 [b(CA, 48), b(CC, 52)]],
 "[훅] [약속] 67%와 1999년": [[I("trading_red"), I("memory_chip"), I("fab_night")],
                       [b(KE, 63), b(KA, 1)]],
 "[훅] 질문": [[b(CA, 98), b(CB, 49)]],
 "[1장] 기자에서 창업자로": [[b(CA, 8), b(CB, 3), b(CA, 14)],
                   [I("startup_table")]],
 "[1장] 상장": [[I("market_wall"), b(CB, 37)]],
 "[1장] 전해지지 않은 대목": [[b(CC, 58), b(CA, 104)],
                    [I("self_build"), I("chip_blueprint"), I("server_blur")]],
 "[1장] 인력 예고": [[b(CA, 56)]],
 "[1장] 서약과 앞 문장": [[I("pledge_pen"), I("prospectus"), I("whiteboard_team")],
                  [b(CA, 86), b(CB, 44)]],
 "[R1] 회사 밖의 사람": [[b(CC, 68), I("phones_dark")]],
 "[2장] 엘라드 길": [[b(GB, 14), I("kitchen_laptop")],
               [b(GB, 32), I("office_park"), I("term_sheet"), b(GA, 56)]],
 "[2장] 머스크의 답": [[b(GB, 38)],
                [I("reply_glow")]],
 "[2장] 팟캐스트 예고": [[b(GA, 68)]],
 "[2장] 초기 투자자": [[I("subway_phones"), I("pay_lecture")],
                [b(GA, 74), I("vc_boardroom"), b(GA, 80)]],
 "[2장] 잠이 모자란 투자자": [[b(GB, 26), b(GA, 84)]],
 "[2장] 틀릴 수 있다": [[b(GC, 1), b(GB, 68), b(GC, 41)],
                 [I("tv_sofa")]],
 "[가짜 결말] 장삿속일까": [[b(CB, 61), b(GC, 53)],
                   [b(OP, 87), I("crt_1999")]],
 "[3장] 날짜 하나": [[I("tear_calendar"), b(KE, 57)]],
 "[3장] 종말 표지": [[I("plane_night"), b(OP, 57), I("atm_queue")],
               [b(KA, 15), b(OP, 63)]],
 "[3장] 비축과 상황실": [[b(KE, 39), b(KE, 93)],
                 [I("situation_room"), b(OP, 69), b(OP, 75)]],
 "[3장] 아무 일도 없었다": [[b(OP, 81), I("sunrise_2000")],
                   [I("coders_1999"), b(OP, 93)]],
 "[3장] 클린턴 예고": [[b(KA, 33)]],
 "[3장] 누가 벌고 누가 잃었나": [[b(KA, 53)],
                      [I("survival_store"), I("generator_garage")],
                      [I("basement_cans")],
                      [b(KE, 99)]],
 "[R3] 빚을 낸 사람": [[I("hands_table"), b(LB, 42)]],
 "[4장] 19살 수석 졸업": [[b(LB, 48), I("grad_caps"), I("campus_library")],
                   [I("essay_pages"), I("research_office")]],
 "[4장] 예측에 건 돈": [[I("bay_dawn"), I("fund_office"), b(LB, 54)]],
 "[4장] [콜백] 메모리 반도체": [[I("red_july")],
                       [I("wafer"), I("ssd_rows"), b(LB, 66)]],
 "[4장] 방향은 맞았다": [[b(LB, 60), I("floor_empty")],
                 [I("server_growth"), I("bay_office_night"), I("chip_boxes")],
                 [b(LB, 70), I("margin_phone"), I("desk_dawn")]],
 "[4장] [콜백] 다시 앤트로픽": [[I("envelopes"), I("letter_window"), I("open_door")],
                       [b(LB, 13), b(CC, 14)]],
 "[4장] 날짜는 모른다": [[I("account_red"), I("exchange_board_red")]],
 "[5장] 진심과 자리": [[b(CA, 38), b(GC, 47)],
                [I("glass_tower_dusk")],
                [b(CB, 22), b(GC, 13), b(LB, 24)]],
 "[5장] 대수면의 원문": [[I("game_studio"), I("long_post")],
                 [I("typing_night"), I("lamp_off"), I("phone_desk_morning")]],
 "[5장] 사람과 현장": [[I("factory_walk"), I("park_walk")]],
 "[마무리] [북엔드] [콜백] 처음 들은 말": [[b(CA, 76), I("ai_lab_lobby")],
                           [b(GB, 20), I("chip_hand")],
                           [b(KB, 2), b(KA, 73)],
                           [I("xmas_city")]],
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

# ── 같은 사진 두 번 금지 ──
ph = [c["lib"] for x in sc for c in x["v"].get("cuts", []) if str(c["lib"]).startswith(("il_", "ai_", "commons_"))]
dups = sorted({l for l in ph if ph.count(l) > 1})
if dups: raise SystemExit(f"같은 사진 두 번: {dups}")
for _i, _s in enumerate(sc):
    _k = [(b_.get("kind"), b_.get("line", 0), b_.get("at", 0)) for b_ in (_s.get("sketch") or []) if b_.get("kind") in ("punch", "lower", "quote", "steps", "tl", "stamp")]
    _lines = [l for _, l, _ in _k]
    if len(_lines) != len(set(_lines)): raise SystemExit(f"겹침: 장면 {_i} 같은 줄에 강조 2개 {_k}")

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261216-ai-swarm.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'design', 'synthetic_media'] if k in base}
spec["music"] = dict(base["music"])
TITLE = "\"내년 AI 10배 빨라진다\"는 3명, 전부 앤트로픽에 돈을 걸었다 | 대수면이론과 1999년 Y2K"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261225-ai-10x",
 "scheduled_at": "2026-12-25T12:30:00+09:00", "manual": True, "qa_rev": 3,
 "opening": "실제 영상형: 잭 클라크 '내년은 올해의 10배… 크리스마스엔 자 두세요'(스카이뉴스 12/15) → 재산 41조 원 창업자 · 4,400만 번 읽힌 글 · 167쪽 편지 → 세 사람 모두 앤트로픽 주주(연결 그래픽) → 한 달 -67%·한국 반도체 · 1999년 Y2K 약속 → '누가, 무엇을 들고 했느냐'",
 "hook_type": "가장 센 실제 영상 한마디 → 숫자 3개 → 공통점 반전(전부 한 회사 주주) → 손실·1999년 약속",
 "endscreen_target": "L261223-china-ev", "endscreen_also": "L261216-ai-swarm",
 "title": TITLE,
 "doc_title": "AI 10배를 말한 세 사람과 1999년",
 "title_en": "The three people who said AI will be 10x faster next year all hold Anthropic: the Big Sleep theory and the lesson of Y2K",
 "description_head": "\"내년은 올해의 10배처럼 느껴질 겁니다. 크리스마스엔 잠을 좀 자 두세요.\" 12월 15일 앤트로픽 공동 창업자 잭 클라크의 이 말, 2일 뒤 올라와 3일 만에 약 4,400만 번 읽힌 엘라드 길의 글, 한 달 전 레오폴드 아셴브레너의 167쪽 투자자 서한. 대수면이론과 '지금 안 하면 끝'이라는 말의 출발점에 있는 세 사람은 모두 앤트로픽에 돈이 걸려 있습니다(창업자 지분 약 1.3% · 초기 투자자 · 펀드의 약 절반).\n이 영상은 세 사람이 실제로 한 말과 한국에 전해지지 않은 뒷문장, 가진 것, 한 일을 차례로 봅니다. 가장 크게 건 아셴브레너의 펀드는 2026년 7월 한 달에 67%를 잃었고, 보도된 원인은 최대 4배의 빚과 메모리 반도체 주가 하락이었습니다. 1999년 Y2K 때 버그는 진짜였고 사람들이 고쳤지만, 공포는 과했고 그 공포로 돈을 번 쪽이 있었습니다.\n\n※ AI 발전이 빠르다는 사실을 부정하는 영상이 아닙니다. 내년이 10배일지는 판정하지 않습니다. 이 영상의 원고는 앤트로픽이 만든 AI(Claude)의 도움을 받아 작성했고, 앤트로픽과 세 사람에 대해서는 공개된 사실(지분·발언·손실)만 다뤘습니다. 환율은 2026년 12월 18일 기준(1달러 약 1,340원)입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "Jack Clark told Sky News that next year will feel like 10 times this year, so get some sleep over Christmas. Elad Gil's essay on a 10x acceleration in 2027 was read about 44 million times in three days. Leopold Aschenbrenner sent investors a 167-page letter. All three hold Anthropic. We look at what each actually said, the sentences that did not travel, what they own, and why the one who bet the most lost 67% in a single month, with a look back at Y2K in 1999. Not investment advice.",
 "pinned_comment": "내년이 올해의 10배라는 말, 어떻게 들으셨나요? 댓글로 알려 주세요.\n더 보기 👉 www.valuenote.co.kr\n\n※ 실제 영상: 잭 클라크 스카이뉴스 2026-12-15, 엘라드 길 No Priors 2026-12, 레오폴드 아셴브레너 드와케시 파텔 팟캐스트 2024-06, 빌 클린턴 백악관 Y2K 준비 발표 1999-11-10. 숫자는 포브스·블룸버그·야후 파이낸스·주간경향 팩트체크·가트너 추정 기준, 환율은 2026-12-18 기준. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["세 사람의 공통점", "한 달에 67%를 잃은 이유", "1999년에 돈을 번 사람과 잃은 사람"],
 "hook_hide": ["시타델", "4배", "펑지"],
 "voice_rebuy_ok": "2026-12-25 대표 08:34 4·5장·마무리 수정 지시 — 바뀐 문장만 새로 삼",
 "visual_review": {"photos_viewed": "2026-12-24 09:40~10:20: 생성 사진 79장을 모음 시트 4장으로, 실제 영상 12개를 6초 간격 장면 시트로 직접 확인 — 얼굴이 정면으로 나온 사진(newsroom·coffee_dawn·friends_table·bankers_table)·글자가 생긴 사진(listing_day·cut_paper·calendar_flip·clock_midnight·clock_twelve)·화면 속 얼굴(phone_feed·card_laptop·listener)은 뺌. 스카이뉴스는 진행자 단독 구간 제외, Y2K 12/31 NBC 화면(방송 자막·올린 사람 표시)은 안 씀", "line_map": "2026-12-24: 모든 장면 화면을 문장별로 직접 지정(CUTS), 자동 채움 없음", "ai_person_ok": []},
 "viewer_question": "내년 AI가 10배 빨라진다는 말, 누가 무엇을 들고 한 말이고 어디까지 믿어야 하나",
 "tags": ["대수면이론", "AI 10배", "2027년 AI", "잭 클라크", "앤트로픽", "앤트로픽 주가", "엘라드 길", "아셴브레너", "특이점", "재귀적 자기 개선", "Y2K", "밀레니엄 버그", "SK하이닉스", "AI 버블"],
 "search_keywords": ["대수면이론", "AI 10배 2027", "앤트로픽 잭 클라크", "아셴브레너 서한", "AI 특이점"],
 "sources": ["스카이뉴스 2026-12-15 · 포브스·블룸버그 억만장자 지수 2026-11~12 · 엘라드 길 X 2026-12-17 · No Priors 2026-12",
             "야후 파이낸스 2026-12-08 · 주간경향 2026-12-20 · 월스트리트저널 2026-11-25 · 가트너(로이터 1999-12-01) · 클린턴 대통령 도서관 · 전자신문 · 이오플래닛 2026-12-23"],
 "format_note": "2026-12-24 대표 07:45 자청 'Ai 최종진화 직전… 30일' 영상 계기 '요즘 이런 영상이 너무 많다, 분석해서 기획' → 07:50 제목·주제 명확하게 → 07:57 밀레니엄(Y2K) 멸망론 사례 추가 'AI 발전은 명확한데 과하게 얘기한다' → 07:58 후킹 엄청 세게, 원음 넣고 바로 렌더링",
 "orig_mode": "sot_test", "orig_mode_note": "실제 영상+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb": {"photo": "tx_thumb_three.jpg", "focus_x": 0.6, "l1": "전부 앤트로픽에", "l2": "돈을 걸었다", "pos": "left"},
 "thumb_note": "3안은 drafts/L261225-ai-10x_thumbs.py(실제 인터뷰 화면): A 세 사람 얼굴 'AI 10배 외친 3명 / 전부 앤트로픽에 걸었다'(엘라드 길의 현재 보유는 미확인이라 '주주' 대신) · B 잭 클라크 '크리스마스엔 자 두세요 / 앤트로픽 창업자의 말' · C 아셴브레너 'AI에 다 건 25살 / 한 달에 -67%'",
 "scenes": sc,
})
if os.environ.get('DRAFT_SPEC') == '1': spec["draft"] = True
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', len(PENDING), sorted(PENDING)[:120])
