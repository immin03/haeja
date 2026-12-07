import json, os, re, subprocess
# 일자리가 살아남으면, AI 주식이 죽는다 — 힌턴 vs 젠슨 황 실제 영상 논쟁 + 시차(버는 속도 < 쓰는 속도) + 철도·전기·광섬유 역사 (2026-12-06 대표 09:48 '엄청 강하게, 자극적으로, 실제 영상 많이', 10:03 '시차를 코드 그래프로, 산업혁명·철도·전기 역사, 렌더링까지')
# 기획: 프로젝트 문서 claude/youtube/drafts/P261208-ai-jobs-paradox-plan.md
# 원칙: 따옴표는 실제 발언만 · '세상의 부가 고정'이 아니라 '지금 쓸 수 있는 돈이 정해져 있다' · 젠슨 황 논리 공정하게 · 해석 분리 · 실제 영상+한국어 자막(더빙 없음) · 매수·매도 판단 없음
# 주의: 원고 작성자(Claude)는 앤트로픽이 만든 모델 — 아모데이 구간은 발언만, 평가 없음(설명란 고지)
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261209-ai-jobs'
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
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261209-ai-jobs_sots.json')))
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
TAG = 'L261209j'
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


SRC_H16 = "Creative Destruction Lab 2016(제프리 힌턴, 토론토)"
SRC_CAM = "케임브리지 대학 강연 2026-11(제프리 힌턴, '우리는 외계 존재를 만들고 있는가?')"
SRC_EK = "뉴욕타임스 에즈라 클라인 쇼 2026-09-23(젠슨 황)"
SRC_CNN = "CNN 앤더슨 쿠퍼 360 2025(다리오 아모데이)"
SRC_VN = "스테인 반 니우워부르흐 추정(디스패치 2026-12-03 인용)"
N_H = "제프리 힌턴"; S_H16 = "'AI의 대부' · 2016 토론토 강연"; S_HC = "'AI의 대부' · 2024 노벨 물리학상 · 2026.11 케임브리지 강연"
N_J = "젠슨 황"; S_J = "엔비디아 대표 · 2026.9 에즈라 클라인 쇼"
N_A = "다리오 아모데이"; S_A = "앤트로픽 대표 · CNN 2025"
SRC_AGM = "테슬라 2026 주주총회 2026-12-03(테슬라 공식 영상)"
N_M = "일론 머스크"; S_M = "테슬라 대표 · 2026.12.3 주주총회"

sc = []

# ───────── 훅 ─────────
sc.append(SOT("h16", N_H, S_H16, SRC_H16, "[훅] 실제 영상① 2016 코요테"))
sc.append(S([],
    ["방금 보신 건 2016년 캐나다 토론토, AI의 대부로 불리는 제프리 힌턴의 실제 영상입니다. 2년 전 노벨 물리학상을 받은 사람입니다.",
     "10년이 지났습니다. 미국 영상의학과 의사는 정말 사라졌을까요? 아닙니다. 오히려 모자랍니다.",
     "그리고 지난 11월, 영국 케임브리지 대학 강연에서 힌턴은 이렇게 말합니다."],
    [P("10년 뒤", s="미국 영상의학과 의사 · 오히려 부족", line=1, at=0.2, sync=False)],
    SRC_H16 + " · 미국영상의학회지(JACR) 2026", "[훅] 10년 뒤"))
sc.append(SOT("wrong", N_H, S_HC, SRC_CAM, "[훅] 실제 영상② 제가 틀렸습니다"))
sc.append(S([],
    ["AI의 대부가 틀렸다고 인정했습니다. 사람들이 일자리를 지켰다는 뜻이니, 다행입니다. 그런데 정말 그럴까요.",
     "이 고백이 맞을수록 위험해지는 게 하나 있습니다. 바로 여러분 계좌에 있는 AI 주식입니다.",
     "그리고 지난주 나온 미국 감원 보고서에서, AI 때문이라는 감원은 한 달 만에 16배로 뛰었습니다.",
     "AI에 들어간 천문학적인 돈은, 결국 누군가의 월급을 대신해야 돌아옵니다. 일자리가 살아남으면, AI 주식이 죽습니다.",
     "오늘은 젠슨 황과 힌턴의 싸움을 따라 한 가지를 묻겠습니다. AI에 들어간 그 돈은, 결국 누구의 월급에서 돌아올까요? 그 답에 여러분의 일자리와 주식이 함께 걸려 있습니다."],
    [P("일자리가 살면", s="AI 주식이 죽는다", line=2, at=0.55, sync=False)],
    "챌린저 그레이 앤드 크리스마스 2026-12-03", "[훅] 계좌 · [약속] 한 가지 질문", pause_after={"4": 0.4}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── AI의 대부와 젠슨 황 ─────────
sc.append(CH(S([],
    ["이 고백에는 앞뒤 사정이 있습니다. 두 달 전인 9월, 엔비디아의 젠슨 황 대표가 뉴욕타임스 팟캐스트 에즈라 클라인 쇼에 나왔습니다.",
     "진행자가 힌턴의 경고를 꺼내자, 젠슨 황은 이렇게 답합니다."],
    [P("9월 23일", s="젠슨 황 · 뉴욕타임스 에즈라 클라인 쇼", line=0, at=0.35, sync=False, clock=True)],
    SRC_EK, "[1장] 앞뒤 사정"), "AI의 대부와 젠슨 황"))
sc.append(SOT("jirr", N_J, S_J, SRC_EK, "[1장] 실제 영상③ 전부 틀렸다"))
sc.append(S([],
    ["세계에서 가장 비싼 회사의 대표가, 노벨상 수상자를 공개적으로 저격한 겁니다. 근거로 든 것이 바로 2016년의 영상의학과 예측이었습니다.",
     "두 달 뒤, 힌턴이 케임브리지에서 받아칩니다."],
    [], SRC_EK + " · " + SRC_CAM, "[1장] 공개 저격"))
sc.append(SOT("reply", N_H, S_HC, SRC_CAM, "[1장] 실제 영상④ 속셈은 누구에게"))
sc.append(SOT("nvda", N_H, S_HC, SRC_CAM, "[1장] 실제 영상⑤ 2009년 엔비디아 칩"))
sc.append(HOLD(FX("dates", "docs", {"kicker": "AI의 대부와 젠슨 황", "title": "누가 무슨 말을 했나", "cols": 1, "cw": 1300, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "2016 · 힌턴", "title": "영상의학과 의사 양성을 당장 멈춰야 한다", "date": ""},
             {"tag": "2026.9 · 젠슨 황", "title": "힌턴의 예측은 전부 틀렸다, 무책임하다", "date": ""},
             {"tag": "2026.11 · 힌턴", "title": "영상의학과는 내가 틀렸다, 속셈이 누구에게 있는지 물어보라", "date": ""}]},
    ["정리하면 이렇습니다. 2016년 힌턴은 영상의학과 의사 양성을 멈추라고 했습니다.",
     "올해 9월, 젠슨 황은 바로 그 예측을 들어 힌턴의 예측은 전부 틀렸다고 공격했습니다.",
     "그리고 11월, 힌턴은 영상의학과 예측은 틀렸다고 인정하면서도, 속셈이 누구에게 있는지 물어보라며 화살을 젠슨 황에게 돌렸습니다."],
    SRC_H16 + " · " + SRC_EK + " · " + SRC_CAM, "[1장] 누가 무슨 말을", at=[("2016년", 0), ("올해 9월", 1), ("11월", 2)])))
sc.append(S([],
    ["힌턴이 말한 속셈은 무엇일까요. 여기서부터는 밸류노트의 해석입니다.",
     "엔비디아는 AI 회사들이 칩을 사야 돈을 법니다. 그리고 AI 회사들이 그 칩값을 뽑으려면, 결국 AI가 사람이 하던 일을 대신해야 합니다.",
     "그런데 AI가 일자리를 없앤다는 공포가 커지면, 규제가 생기고 칩 판매가 막힐 수 있습니다. 젠슨 황은 AI가 일을 대신할 거라고 투자자를 설득하면서, 동시에 일자리는 안전하다고 대중을 안심시켜야 하는 자리에 있습니다."],
    [P("두 개의 약속", s="투자자에겐 '대신한다' · 대중에겐 '안전하다'", line=2, at=0.55, sync=False)],
    "밸류노트의 해석", "[1장] 두 개의 약속", pause_after={"0": 0.4}))

# ───────── 영상의학과가 증명한 것 ─────────
sc.append(CH(S([],
    ["먼저 젠슨 황의 말부터 공정하게 들어 보겠습니다. 같은 인터뷰에서 그는 영상의학과를 예로 듭니다."],
    [], SRC_EK, "[2장] 공정하게"), "영상의학과가 증명한 것"))
sc.append(SOT("fly", N_J, S_J, SRC_EK, "[2장] 실제 영상⑥ 의사가 더 필요해졌다"))
sc.append(HOLD(FX("radio", "vs2", {"kicker": "미국 영상의학과", "title": "AI가 들어왔는데, 의사가 모자란다", "y0": 340, "items": [
        {"k": "전공의 자리", "big": "+33%", "sub": "2010년 → 2025년"},
        {"k": "그런데도", "big": "부족", "sub": "검사가 더 빨리 늘었다"}],
        "foot": "미국영상의학회지(JACR) 2026 · 말호트라 외"},
    ["실제로 미국 영상의학과 전공의 자리는 2010년부터 2025년까지 33% 늘었습니다. 그런데도 의사가 모자랍니다.",
     "검사가 싸지고 빨라지자, 병원이 검사를 더 많이 하게 됐기 때문입니다. 힌턴도 올해 한 인터뷰에서 이 점을 놓쳤다고 인정했습니다."],
    "미국영상의학회지(JACR) 2026(말호트라 외) · 래디올로지사이트 2026-09(힌턴 6월 인터뷰)", "[2장] 전공의 33%", hl=[("33%", 0), ("싸지고", 1)])))
sc.append(S([],
    ["이것이 젠슨 황의 논리입니다. AI는 일을 없애는 게 아니라, 일을 늘린다.",
     "맞는 말일 수 있습니다. 그런데 이 논리에는 빠진 숫자가 하나 있습니다. 그렇다면 AI 회사는, 무엇으로 돈을 버느냐는 겁니다."],
    [], "", "[R1] 빠진 숫자", pause_after={"1": 0.5}))

# ───────── 버는 속도, 쓰는 속도 ─────────
sc.append(CH(S([],
    ["먼저 분명히 하겠습니다. AI는 대단한 기술입니다. 로봇을 움직이고, 신약을 찾고, 결국 새로운 부를 만들 겁니다.",
     "문제는 속도입니다. 지금 AI에 돈을 쓰는 속도가, AI가 돈을 벌어 오는 속도보다 훨씬 빠릅니다."],
    [P("문제는 속도", s="쓰는 속도 > 버는 속도", line=1, at=0.1, sync=False)],
    "", "[3장] 속도"), "버는 속도, 쓰는 속도"))
sc.append(HOLD(FX("need", "vs2", {"kicker": "AI 업계 매출 · 투자비를 회수하려면", "title": "벌어야 할 돈, 버는 돈", "y0": 330, "items": [
        {"k": "2025~2032년", "big": "9조", "unit": "달러", "bs": 96, "sub": "AI 설비 투자"},
        {"k": "2027년", "big": "6,880억", "unit": "달러 이상", "bs": 96, "sub": "필요한 매출"},
        {"k": "지금", "big": "1,300억", "unit": "달러", "bs": 96, "sub": "오픈AI·앤트로픽 합계", "color": "red"}],
        "foot": "스테인 반 니우워부르흐 추정 · 디스패치 2026-12-03 · 연 환산 매출"},
    ["경제학자 스테인 반 니우워부르흐의 추정입니다. AI 업계는 2025년부터 2032년까지 설비에 9조 달러, 우리 돈 1경 원이 넘는 돈을 씁니다.",
     "그 돈을 회수하려면 AI 업계 매출이 2027년에 적어도 6,880억 달러는 돼야 합니다.",
     "지금 오픈AI와 앤트로픽, 두 회사의 연 환산 매출을 합치면 약 1,300억 달러입니다."],
    SRC_VN, "[3장] 벌어야 할 돈", hl=[("9조 달러", 0), ("2027년에", 1), ("1,300억", 2)])))
sc.append(S([],
    ["1~2년 안에 매출이 지금의 5배를 넘어야 한다는 뜻입니다.",
     "그 돈은 어디서 나올까요. 기업이 AI에 돈을 내는 가장 큰 이유는 하나입니다. 사람에게 주던 돈을 줄이기 위해서입니다."],
    [P("5배 이상", s="1~2년 안에 늘어야 하는 AI 매출", line=0, at=0.4, sync=False)],
    SRC_VN, "[3장] 5배"))
sc.append(HOLD(FX("wage", "vs2", {"kicker": "필요한 AI 매출을 사람을 대신해서 번다면 · 미국 임금 총액 대비", "title": "사라지는 월급", "y0": 340, "items": [
        {"k": "2027년", "big": "4.9~9.4%", "bs": 110, "sub": "미국 전체 임금 중"},
        {"k": "2032년", "big": "20.7%", "sub": "월급 다섯 장 중 한 장", "color": "red"}],
        "foot": "스테인 반 니우워부르흐 추정 · 디스패치 2026-12-03"},
    ["같은 추정에서 이 매출을 사람을 대신해서 번다고 치면, 2027년 미국 전체 임금의 4.9%에서 9.4%가 사라져야 합니다.",
     "2032년엔 20.7%, 월급 다섯 장 가운데 한 장입니다. 이 숫자를 정리한 경제학자 애덤 오지멕은, 그렇게 되면 우리 생애에서 가장 약한 고용 시장이 될 거라고 썼습니다."],
    SRC_VN + " · 애덤 오지멕(디스패치 2026-12-03)", "[3장] 사라지는 월급", hl=[("2027년", 0), ("20.7%,", 1)])))
sc.append(SOT("tax", N_H, S_HC, SRC_CAM, "[3장] 실제 영상⑦ 노동자를 AI로 바꿔 큰돈을"))
sc.append(S([],
    ["힌턴의 말에 이 영상의 핵심이 들어 있습니다. 노동자를 AI로 바꿔서 큰돈을 번다.",
     "AI 회사의 몸값, 그리고 그 회사에 칩과 메모리를 파는 회사들의 주가에는, 이미 누군가의 월급이 들어 있습니다. 냉정하게 말하면, 인간이 쓸모없어질수록 가치가 오르는 주식입니다.",
     "그렇다면 반대로 묻겠습니다. 젠슨 황의 말대로 일자리가 살아남으면, 그 돈은 어디서 오나요?"],
    [P("인간이 쓸모없어질수록", s="가치가 오르는 AI 주식", line=1, at=0.72, sync=False)],
    "", "[R2] 가격표 안의 월급", pause_after={"2": 0.5}))

# ───────── 돈은 어디서 빠져나오나 ─────────
sc.append(CH(S([],
    ["세상의 부는 늘어날 수 있습니다. 하지만 지금 당장 쓸 수 있는 돈은 정해져 있습니다.",
     "AI가 벌어 오는 돈이 쓰는 돈을 따라오지 못하는 동안, 그 차이는 다른 곳에서 메워집니다."],
    [], "", "[4장] 정해진 돈"), "돈은 어디서 빠져나오나"))
sc.append(HOLD(FX("cuts", "vs2", {"kicker": "미국 기업이 발표한 감원 중 'AI 때문'", "title": "이미 시작된 숫자", "y0": 340, "items": [
        {"k": "2026년 10월", "big": "1,265명", "bs": 110, "sub": "AI를 이유로 든 감원"},
        {"k": "2026년 11월", "big": "20,992명", "bs": 110, "sub": "한 달 만에 16배 · 전체 감원의 28%", "color": "red"}],
        "foot": "챌린저 그레이 앤드 크리스마스 보고서 · 2026-12-03"},
    ["지난주 목요일, 미국 재취업 컨설팅 회사 챌린저가 11월 감원 보고서를 냈습니다.",
     "미국 기업이 발표한 감원 7만 5천여 명 가운데, AI를 이유로 든 게 2만 992명이었습니다. 10월에는 1,265명이었습니다. 한 달 만에 16배입니다.",
     "올해 누적으로는 14만 2천여 명, 지난해 같은 기간보다 160% 늘었습니다. 챌린저는 달라진 점도 짚었습니다. 이제 AI를 이유로 드는 곳이 기술 회사만이 아니라, 소비재 회사와 보험사라는 겁니다."],
    "챌린저 그레이 앤드 크리스마스 2026-12-03 · 쿼츠 2026-12-03", "[4장] 챌린저 감원", hl=[("1,265명", 0), ("16배", 1)])))
sc.append(S([],
    ["다만 공정하게 보면, 올해 전체 감원은 지난해보다 41% 적고 실업률도 아직 낮습니다. 지금은 붕괴가 아니라 경고등입니다.",
     "그런데 경고등이 켜진 방향이 있습니다. AI가 아직 사람을 다 대신하지 못하는데도, 회사들은 AI 청구서를 내려고 사람부터 줄이기 시작했습니다.",
     "투자자의 돈도 마찬가지입니다. AI로 몰리는 만큼 다른 자산에서는 빠져나갑니다. 12월 3일 비트코인 이야기는 이전 편에서 자세히 다뤘습니다."],
    [P("붕괴가 아니라 경고등", s="올해 전체 감원은 41% 적다", line=0, at=0.35, sync=False)],
    "쿼츠 2026-12-03(챌린저 보고서) · 밸류노트 12월 4일 비트코인 편", "[4장] 경고등"))
sc.append(S([],
    ["그리고 이 구조를, AI를 파는 사람이 직접 말한 적이 있습니다."],
    [], SRC_CNN, "[4장] AI를 파는 사람"))
sc.append(SOT("amq", "앤더슨 쿠퍼", "CNN 앵커 · 2025", SRC_CNN, "[4장] 실제 영상⑧ 사무직 신입 절반"))
sc.append(SOT("amw", N_A, S_A, SRC_CNN, "[4장] 실제 영상⑨ 부는 AI 회사로"))
# 2026-12-07 대표 12:24 "옵티머스 얘기를 해 주는 게 좋겠지 · 보편적 고소득 = AI 회사가 돈 벌어서 주겠다는 것"
sc.append(S([],
    ["같은 미래를 훨씬 밝게 그리는 사람도 있습니다. 일론 머스크입니다. 12월 3일 테슬라 주주총회에서, 그는 로봇이 일을 대신하는 세상을 이렇게 불렀습니다."],
    [], SRC_AGM, "[4장] 밝게 그리는 사람"))
sc.append(SOT("income", N_M, S_M, SRC_AGM, "[4장] 실제 영상⑩ 보편적 고소득"))
sc.append(S([],
    ["일하지 않아도 넉넉한 세상. 듣기에는 좋습니다. 그런데 그 소득은 누가 줍니까?",
     "월급을 주던 회사가 아닙니다. 로봇과 AI를 가진 회사입니다. 그 회사가 번 돈이 어떤 길로든 사람들에게 돌아와야 성립하는 이야기입니다.",
     "힌턴은 그 돈에 세금을 매기자고 했고, 아모데이는 그 돈이 AI 회사로 간다고 인정했고, 일론 머스크는 그 돈이 모두를 넉넉하게 만들 거라고 합니다.",
     "말투는 달라도 그림은 하나입니다. 사람의 월급이 있던 자리에, AI 회사의 이익이 들어섭니다. 일론 머스크의 로봇 계획은 12월 7일 옵티머스 편에서 따로 다뤘습니다."],
    [P("월급이 있던 자리에", s="AI 회사의 이익", line=3, at=0.3, sync=False)],
    "밸류노트의 해석 · 테슬라 2026 주주총회 2026-12-03 · 밸류노트 12월 7일 옵티머스 편", "[R4] 그 소득은 누가 주나", pause_after={"0": 0.5}))
sc.append(S([],
    ["AI를 만든 사람도, AI를 파는 사람도, 로봇을 만드는 사람도 같은 그림을 그립니다. 그렇다면 답은 정해진 것 같습니다.",
     "일자리가 사라지거나, AI 주식이 무너지거나. 둘 중 하나.",
     "그런데 역사는 다른 길이 있었다고 말합니다. 그리고 그 길에서 돈을 잃은 사람이 누구였는지도요."],
    [], "", "[가짜 결말] 둘 중 하나", pause_after={"1": 0.6, "2": 0.5}))

# ───────── 철도·전기·광섬유 ─────────
sc.append(CH(S([],
    ["1840년대 영국입니다. 증기기관차라는 새 기술이 나오자, 온 나라가 철도 주식에 빠집니다. 역사책은 이 시기를 철도 광풍이라고 부릅니다.",
     "1846년 한 해에만 의회가 승인한 새 철도 법안이 270건이 넘었습니다."],
    [P("철도 광풍", s="1840년대 영국", line=0, at=0.75, sync=False)],
    "마켓히스토리즈 2026-02 · 위키백과 '철도 광풍'(2026-12 확인)", "[5장] 철도 광풍"), "철도·전기·광섬유"))
sc.append(HOLD(FX("rail", "race", {"kicker": "나라 경제(GDP) 대비 투자 규모", "title": "철도 광풍과 AI", "fmt": "{v}%", "dec": 1, "step": 1.6, "room": 1.15, "fixmax": True, "y0": 400, "bh": 150, "x0": 620,
        "colors": {"1847년 영국 철도": "rgb(255,77,109)", "AI 2025~2032년 평균": "rgb(242,242,242)"},
        "frames": [{"label": "", "vals": {"1847년 영국 철도": 0.1, "AI 2025~2032년 평균": 0.1}},
                   {"label": "1847", "vals": {"1847년 영국 철도": 7.0, "AI 2025~2032년 평균": 0.1}},
                   {"label": "2026", "vals": {"1847년 영국 철도": 7.0, "AI 2025~2032년 평균": 3.2}}]},
    ["1847년, 영국이 철도에 쏟은 돈은 나라 경제의 7%에 이르렀습니다. 지금 AI 투자는 2025년부터 2032년까지 평균 3.2%로 추정됩니다.",
     "숫자로만 보면 철도 광풍이 두 배 넘게 컸습니다. 그리고, 결말이 있습니다."],
    "미첼(1964)·오들리즈코 연구 · " + SRC_VN, "[5장] GDP 7%")))
sc.append(HOLD(FX("railtl", "timeline", {"kicker": "영국 철도 광풍", "title": "무너진 주식, 남은 철도", "fs": 1.2, "ky": 190, "points": [
        {"date": "1845", "v": 2.0, "big": "광풍 시작", "up": True},
        {"date": "1847", "v": 3.4, "big": "투자 정점 · 공황", "up": True, "color": "red"},
        {"date": "1852", "v": 0.8, "big": "배당 2.4%", "up": False, "color": "red"},
        {"date": "그 뒤", "v": 3.0, "big": "철도망 3배", "up": True}]},
    ["1847년 공황이 덮치면서 철도 주식은 무너집니다. 7%를 주던 배당은 1852년 2.4%로 떨어졌고, 1850년까지 투자자들은 넣은 돈의 3분의 1가량을 잃은 것으로 추정됩니다.",
     "그런데 철도는 사라지지 않았습니다. 광풍 덕분에 영국의 철도 길이는 세 배가 됐고, 그 철도가 이후 수십 년 동안 영국의 산업을 실어 날랐습니다."],
    "오들리즈코 '철도 광풍의 붕괴'(2010) · 캠벨·터너(2012, 1847년 공황 연구)", "[5장] 무너진 주식", at=[("1847년", 0), ("7%를", 0), ("1852년", 0), ("세 배가", 1)])))
sc.append(S([],
    ["기술은 옳았습니다. 틀린 건 속도였습니다. 그리고 그 시차의 값을 치른 건, 기술을 믿고 일찍 돈을 넣은 투자자들이었습니다.",
     "발밑에 땅이 없다는 걸, 철도 주주들은 너무 늦게 알았습니다."],
    [P("기술은 옳았다", s="틀린 건 속도", line=0, at=0.1, sync=False)], "", "[5장] 기술은 옳았다 · [콜백] 발밑의 땅"))
sc.append(HOLD(FX("dynamo", "timeline", {"kicker": "전기와 공장 생산성", "title": "40년의 시차", "fs": 1.2, "ky": 190, "points": [
        {"date": "1882", "v": 1.0, "big": "에디슨 발전소", "up": True},
        {"date": "1900", "v": 1.2, "big": "모터만 교체", "up": False},
        {"date": "1910년대", "v": 1.8, "big": "공장 재설계", "up": True},
        {"date": "1920년대", "v": 3.6, "big": "생산성 연 5%", "up": True, "color": "red"}]},
    ["전기도 같았습니다. 1882년 에디슨이 뉴욕에 첫 발전소를 세웠지만, 미국 공장의 생산성은 한참 동안 거의 늘지 않았습니다.",
     "공장들이 증기기관 자리에 모터만 바꿔 끼웠기 때문입니다. 공장 설계를 전기에 맞게 통째로 바꾸고 나서야, 1920년대 미국 제조업 생산성은 해마다 5% 넘게 뛰었습니다. 40년이 걸린 겁니다."],
    "폴 데이비드 '발전기와 컴퓨터'(1990) · 히스토리뉴스네트워크", "[5장] 전기 40년", at=[("1882년", 0), ("모터만", 1), ("통째로", 1), ("1920년대", 1)])))
sc.append(HOLD(FX("fiber", "vs2", {"kicker": "2000년대 초 인터넷 광섬유", "title": "불 꺼진 광섬유", "y0": 340, "items": [
        {"k": "2001년", "big": "5%", "sub": "깔린 광섬유 중 쓰인 비율", "color": "red"},
        {"k": "2001~2003년", "big": "60곳+", "sub": "무너진 통신 회사"}],
        "foot": "디저렛뉴스 2001-06 · 테크피니티브"},
    ["2000년대 초 인터넷 광섬유도 같았습니다. 통신 회사들이 땅에 묻은 광섬유 가운데, 2001년에 실제로 쓰인 건 5% 정도였습니다. 그리고 60곳이 넘는 통신 회사가 무너졌습니다.",
     "그런데 그때 남은 광섬유가, 훗날 동영상과 스마트폰 시대를 받쳐 줬습니다."],
    "디저렛뉴스 2001-06-18 · 테크피니티브(2001~2003년 통신사 파산)", "[5장] 광섬유", hl=[("5% 정도", 0), ("60곳이", 0)])))
sc.append(S([],
    ["세 번 모두 같은 순서였습니다. 새 기술이 나오고, 돈이 앞서 달려가고, 버는 속도가 따라오지 못해 무너지고, 기술은 결국 세상을 바꿉니다.",
     "다만 그 사이에서 돈을 잃은 사람과, 무너진 뒤에 싸게 주워 담은 사람은 달랐습니다."],
    [], "", "[R3] 같은 순서", pause_after={"1": 0.5}))

# ───────── 세 갈래 길, 내 계좌는 ─────────
sc.append(CH(HOLD(FX("three", "docs", {"kicker": "AI 앞의 세 갈래 길", "title": "어느 길이 오나", "cols": 1, "cw": 1240, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "첫째 길", "title": "매출이 못 따라온다 · 일자리는 지키고 AI 주식은 조정", "date": ""},
             {"tag": "둘째 길", "title": "AI가 월급을 대신한다 · AI 주식은 살고 임금은 준다", "date": ""},
             {"tag": "셋째 길", "title": "일도 매출도 커진다 · 젠슨 황의 영상의학과", "date": ""}]},
    ["그렇다면 지금 AI 앞에는 세 갈래 길이 있습니다.",
     "첫째, AI 매출이 따라오지 못하는 길입니다. 일자리는 지켜지지만, AI 주식과 데이터센터는 철도 광풍처럼 조정을 받습니다.",
     "둘째, AI가 월급을 대신하는 길입니다. AI 주식은 살아남지만, 그만큼 누군가의 임금이 줄어듭니다.",
     "셋째, 젠슨 황이 말한 길입니다. 일도 늘고 매출도 늘어나는 길. 다만 이 길이 오더라도, 지금 주가가 그걸 이미 다 반영했는지는 다른 질문입니다."],
    "디스패치 2026-12-03(세 가지 시나리오) · 밸류노트의 해석", "[6장] 세 갈래 길", at=[("첫째,", 1), ("둘째,", 2), ("셋째,", 3)])), "세 갈래 길, 내 계좌는"))
sc.append(HOLD(FX("chain", "chain", {"kicker": "AI 투자가 서울까지 오는 순서", "title": "맨 앞의 돈, 맨 뒤의 회사", "nodes": [
        {"k": "빅테크 투자"}, {"k": "엔비디아 칩"}, {"k": "메모리 주문"}, {"k": "하이닉스·삼성", "hi": True}],
        "step": 1.4, "dx": 430},
    ["그리고 이 세 길 모두에서, 한국 투자자가 먼저 확인해야 할 곳이 있습니다.",
     "빅테크가 데이터센터에 쓰는 돈이 엔비디아의 칩 주문이 되고, 그 칩에 붙는 고대역폭 메모리 주문이 됩니다.",
     "그 메모리를 만드는 곳이 SK하이닉스와 삼성전자입니다. 첫째 길이 오면, 가장 먼저 흔들리는 곳 가운데 하나가 한국 메모리입니다."],
    "", "[6장] 서울까지", at=[("빅테크가", 1), ("칩 주문이", 1), ("고대역폭", 1), ("SK하이닉스와", 2)])))
sc.append(HOLD(FX("watch", "docs", {"kicker": "앞으로 밸류노트가 볼 것", "title": "세 가지 신호", "cols": 1, "cw": 1240, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "분기 실적", "title": "빅테크 설비 투자 vs AI 매출 증가 속도", "date": ""},
             {"tag": "매달 첫 주", "title": "챌린저 보고서의 AI 감원 숫자", "date": ""},
             {"tag": "AI 회사", "title": "약정 대비 매출", "date": ""}]},
    ["그래서 밸류노트가 앞으로 볼 신호는 세 가지입니다.",
     "첫째, 빅테크의 설비 투자와 AI 매출이 늘어나는 속도입니다. 분기 실적마다 두 숫자의 간격이 좁혀지는지, 벌어지는지입니다.",
     "둘째, 매달 첫 주에 나오는 챌린저 보고서의 AI 감원 숫자입니다. 11월의 2만 명이 한 번으로 끝나는지, 매달 되풀이되는지 보면 됩니다.",
     "셋째, AI 회사들의 약정 대비 매출입니다. 앞으로 낼 돈에 비해 버는 돈이 얼마나 되는지입니다."],
    "", "[볼 것] 세 가지 신호", at=[("첫째,", 1), ("둘째,", 2), ("셋째,", 3)])))

# ───────── 마무리 ─────────
sc.append(S([],
    ["저는 어느 길이 올지 모릅니다. 다만 하나는 압니다. 내 월급과 내 AI 주식이, 같은 미래를 바라지 않을 수 있다는 것.",
     "그걸 알고 들고 있는 것과, 모르고 들고 있는 건 다릅니다.",
     "2016년 힌턴은 영상의학과 의사를, 이미 절벽 너머로 나간 코요테라고 불렀습니다.",
     "10년 뒤, 발밑에 땅이 없는 쪽은 어쩌면 다른 쪽일지 모릅니다.",
     "여러분은 어느 길이 올 거라고 보십니까? 생각을 댓글로 남겨 주세요."],
    [], "", "[마무리] [북엔드] [콜백] 코요테", pause_after={"1": 0.5, "3": 0.8}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

# ── 화면은 문장마다 직접 지정 (r190). 사진은 2026-12-06 모음 시트(/tmp/sh/s0·1·2·7·8, cm)로 직접 확인한 것 + 새로 생성한 il_L261209j_* ──
for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)
b = lambda n, t: (n, t)
CUTS = {
 "[훅] 10년 뒤": [[b("aj_hinton16", 44), b("aj_hinton_cam_a", 96), "commons_hinton_1.jpg"],
              ["il_L261209j_radiology_dark.png", "il_L261209j_mri_room.png"],
              [b("aj_hinton_cam_a", 72)]],
 "[훅] 계좌": [["il_L261209j_xray_light.png", "il_L261107m_subway_phone.jpeg"],
            ["il_L261205b_crash_desk.png", "il_L261108p_analyst_desk.jpeg"],
            ["il_L261202b_cleared_office.png", "il_L261202b_office_plain.png"],
            ["il_L261209j_payslip_chip.png", "il_L261107m_dc_cooling.jpeg", "il_L261205b_fear_crowd.png"],
            [b("aj_jensen_ek_b", 3), b("aj_hinton_cam_b", 20), "il_L261107s_clock_close.jpeg", "commons_jensenhuang_1.jpg"]],
 "[1장] 앞뒤 사정": [["commons_jensenhuang_2.jpg", b("aj_jensen_ek_b", 12), "il_L261110a_empty_podium.jpeg"],
                [b("aj_jensen_ek_a", 2)]],
 "[1장] 공개 저격": [[b("aj_jensen_ek_b", 46), "commons_hinton_4.jpg", "il_L261202b_lecture_1998.png"],
                [b("aj_hinton_cam_a", 84)]],
 "[2장] 공정하게": [[b("aj_jensen_ek_a", 14), "commons_jensenhuang_3.jpg"]],
 "[R1] 빠진 숫자": [[b("aj_jensen_ek_a", 62)], ["commons_datacenter_3.jpg", "il_L261113a_dc_aisle.jpeg"]],
 "[3장] 속도": [["il_L261111h_robot_lab.jpeg", "il_L261113a_lab_test.jpeg"], ["commons_constructiondc_2.jpg", "il_L261107m_hourglass.jpeg"]],
 "[3장] 5배": [["il_L261205b_hourglass_gold.png"], ["il_L261109p_contract_cash.jpeg", "il_L261109p_box_exit.jpeg"]],
 "[R2] 가격표 안의 월급": [[b("aj_hinton_cam_b", 5)], ["commons_msftdc_3.jpg", "il_L261110a_server_aisle.jpeg", "il_L261110a_empty_chair.jpeg"], ["il_L261107m_empty_floor.jpeg", "il_L261107s_exit_door.jpeg"]],
 "[4장] 정해진 돈": [["il_L261107s_scale_coins.jpeg", "il_L261202k_vault_scale.png"], ["il_L261205b_empty_drawer.png", "il_L261107m_dc_plains.jpeg"]],
 "[1장] 두 개의 약속": [["commons_datacenter_2.jpg", "il_L261123s_dc_cranes.png"], ["commons_datacenter_4.jpg", "commons_msftdc_2.jpg"], [b("aj_jensen_ek_b", 52), "commons_msftdc_1.jpg", "commons_constructiondc_3.jpg"]],
 "[4장] 경고등": [["il_L261209j_office_box.png", "il_L261110a_office_exit.jpeg"], ["il_L261129j_insurance_office.png", "il_L261129j_salarymen_cross.png"], ["il_L261129s_trading_desk.png", "il_L261109p_insider_exit.jpeg"]],
 "[4장] AI를 파는 사람": [["commons_amodei_1.jpg"]],
 "[4장] 밝게 그리는 사람": [[b("op_agm_enter", 12), "commons_optimus_1.jpg", b("op_werobot", 49)]],
 "[R4] 그 소득은 누가 주나": [[b("op_agm_enter", 40)],
                     ["il_L261114t_giga_hall.png", b("op_gen2", 26), "il_L261111h_georgia_robots.jpeg"],
                     [b("aj_hinton_cam_b", 30), "commons_amodei_2.jpg", b("op_agm_enter", 30)],
                     [b("op_handslow", 5), "commons_optimus_wide.jpg"]],
 "[가짜 결말]": [["il_L261111h_robot_wave.jpeg", "il_L261202b_empty_stage.png"], ["il_L261107s_fork_road.jpeg"], ["il_L261202b_train_plains.png", "il_L261205b_hourglass_crop.png"]],
 "[5장] 철도 광풍": [["il_L261209j_steam_station.png", "il_L261209j_rail_exchange.png", "il_L261202b_rail_yard.png"], ["commons_gwr1840s_1.jpg", "il_L261202b_freight_train.png"]],
 "[5장] 기술은 옳았다": [["il_L261202b_workers_applaud.png", "il_L261209j_factory_belts.png"], ["il_L261107s_red_cliff.jpeg"]],
 "[R3] 같은 순서": [["commons_pearlstreet_1.jpg", "commons_fordassembly_1.jpg", "commons_fibertrench_1.jpg"], ["commons_breadline_1.jpg", "il_L261205b_cash_slide.png"]],
 "[마무리]": [["il_L261107m_night_worker.jpeg", "il_L261107m_loan_desk.jpeg"], ["il_L261109p_dots_city.jpeg"], [b("aj_hinton16", 2)], ["commons_msftdc_4.jpg"], ["il_L261205b_stage_coin.png", "il_L261105k_cin_seoulstreet.jpeg"]],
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
spec["music"] = dict(spec["music"], bed=["social/music/own/bed_tension_a.mp3@0", "social/music/own/bed_tension_b2.mp3@0", "social/music/own/bed_tension_b1.mp3@0"],
                     note="자체 제작 곡(2026-12-05 대표 '우리가 만든 걸로') · 순서 a→b2→b1")
TITLE = "인간이 쓸모없어져야 오르는 AI 주식 | 'AI 대부'와 젠슨 황의 10년 싸움, 9조 달러는 누구의 월급에서 나오나"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261208-ai-jobs-paradox",
 "scheduled_at": "2026-12-09T19:00:00+09:00", "manual": True, "qa_rev": 2,
 "opening": "2016 힌턴 '영상의학과 의사는 절벽 너머 코요테' 실제 영상 → 10년 뒤 오히려 부족 → 2026.11 '제가 틀렸습니다' → 이 고백이 맞을수록 AI 주식이 위험 → 세 가지 질문",
 "hook_type": "실제 영상 콜드 오픈(가벼운 과거 → 무거운 현재) + 역설 + 질문 세 개",
 "endscreen_target": "L261208-optimus-hand", "endscreen_also": "L261204-ant-btc",
 "title": TITLE,
 "doc_title": "인간이 쓸모없어져야 오르는 AI 주식",
 "title_en": "If your job survives, your AI stocks die: the Hinton vs. Jensen Huang fight over who pays for AI",
 "description_head": "2016년 'AI의 대부' 제프리 힌턴은 영상의학과 의사 양성을 당장 멈추라고 했습니다. 10년 뒤 영상의학과 의사는 오히려 모자랍니다. 지난 11월 힌턴은 \"제가 틀렸습니다\"라고 인정했습니다.\n다행일까요? 이 고백이 맞을수록 위험해지는 것이 있습니다. AI에 들어간 9조 달러는 결국 누군가의 월급을 대신해야 돌아옵니다. 일자리가 살아남으면, AI 주식은 어떻게 될까요.\n젠슨 황과 힌턴의 공개 설전, 일론 머스크가 말한 \"보편적 고소득\", 철도 광풍·전기·광섬유의 역사, 그리고 SK하이닉스·삼성전자 투자자가 볼 신호까지 실제 영상으로 따라갑니다.\n\n※ 해석 구간은 제작진의 의견입니다. 매출·임금 추정은 경제학자 스테인 반 니우워부르흐의 추정(디스패치 2026-12-03 인용)입니다.\n※ 이 영상의 원고 작성에 쓰인 AI(Claude)는 앤트로픽이 만든 모델입니다. 앤트로픽 대표 발언은 실제 영상 그대로 옮겼고 평가하지 않았습니다.\n※ 일부 장면은 AI로 생성한 이미지입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "In 2016 Geoffrey Hinton said to stop training radiologists. In November 2026 he admitted he was wrong, after Nvidia's Jensen Huang called all his predictions wrong. But the AI build-out of about $9 trillion has to be paid back, largely by replacing wages. If jobs survive, what happens to AI stocks? We follow the Hinton–Huang fight, the speed gap between AI spending and AI revenue, and the lessons of the railway mania, electricity and the fiber bust. Original audio with Korean subtitles. Interpretation is ours. The script was written with Claude, made by Anthropic. Not investment advice.",
 "pinned_comment": "세 갈래 길 가운데 어느 길이 올 거라고 보십니까? ① 매출이 못 따라온다 ② AI가 월급을 대신한다 ③ 일도 매출도 커진다\n더 보기 👉 www.valuenote.co.kr\n\n※ 실제 영상: 힌턴 2016 토론토·2026.11 케임브리지, 젠슨 황 2026.9 에즈라 클라인 쇼, 아모데이 CNN 2025, 일론 머스크 2026.12.3 테슬라 주주총회. 해석은 제작진의 의견입니다. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["젠슨 황과 힌턴의 싸움", "누구의 월급에서 돌아오나", "일자리와 주식이 함께 걸려 있다"],
 "hook_hide": ["철도", "광섬유", "세 갈래", "에디슨"],
 "visual_review": {"photos_viewed": "2026-12-06 10:4x: 쓰는 사진 전부를 모음 시트(/tmp/sh/s0·s1·s2·s7·s8, cm)와 새로 만든 il_L261209j 8장 시트로 직접 확인. 수채화 그림체(L261104g)·글자 보이는 사진(WTC 표지판, 1882 발전기 설명문)·NASA 공사장은 뺌. AI 인물 사진 없음",
   "line_map": "2026-12-07 13:2x: 새로 넣은 일론 머스크 대목 2장면(밝게 그리는 사람·그 소득은 누가 주나)의 컷 12개를 모음 시트로 직접 확인(영어 자막 있는 구간·세로 사진 교체) · 2026-12-06 10:4x: 모든 장면 화면을 문장별로 직접 지정(CUTS), 자동 채움 없음. 실제 영상 조각은 원음 구간과 겹치지 않는 구간만",
   "ai_person_ok": []},
 "viewer_question": "일자리가 살아남으면 AI 주식은 어떻게 되나 — AI에 들어간 돈은 누구의 월급으로 돌아오나",
 "tags": ["AI 일자리", "제프리 힌턴", "젠슨 황", "엔비디아", "AI 버블", "철도 광풍", "SK하이닉스", "삼성전자", "앤트로픽", "오픈AI", "AI 주식", "실업", "일론 머스크", "보편적 고소득"],
 "search_keywords": ["AI 일자리", "AI 버블", "젠슨 황 힌턴", "AI 주식 전망", "엔비디아 전망"],
 "sources": ["Creative Destruction Lab 2016(제프리 힌턴)", "케임브리지 대학 강연 2026.11(제프리 힌턴)", "뉴욕타임스 에즈라 클라인 쇼 2026.9.23(젠슨 황)", "CNN 앤더슨 쿠퍼 360 2025(다리오 아모데이)", "테슬라 2026 주주총회 2026.12.3(일론 머스크)", "디스패치 2026.12.3(반 니우워부르흐 추정·애덤 오지멕)", "미국영상의학회지(JACR) 2026", "오들리즈코 '철도 광풍의 붕괴' · 미첼(1964)", "폴 데이비드 '발전기와 컴퓨터'(1990)", "디저렛뉴스 2001.6.18 · 테크피니티브", "챌린저 그레이 앤드 크리스마스 감원 보고서 2026.12.3"],
 "format_note": "2026-12-06 대표 09:48 '일자리가 살아남으면 AI 주식이 죽는다, 엄청 강하게·자극적으로·실제 영상 많이' · 10:03 '속도는 코드 그래프로, 철도·전기 역사' — Just In Time 구조(과거의 확신 → 현재의 반전) + 밸류노트 결말",
 "orig_mode": "sot_test", "orig_mode_note": "실제 영상+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-12-06 — 썸네일은 drafts/L261209-ai-jobs_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "commons_hinton_1.jpg", "focus_x": 0.5, "l1": "인간이 쓸모없어져야", "l2": "오르는 AI 주식", "pos": "left"},
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
