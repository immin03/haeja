import json, os, re, subprocess
# 일론 머스크는 왜 손만 보여 줬나 — 옵티머스 손 영상(12/4) + 12/3 주총 실제 영상 (2026-12-06 대표 22:27 '테슬라 옵티머스 손, 일론 머스크가 꿈꾸는 미래를 Just In Time 스타일로 깊게' · 22:53 '기획안하고 렌더링 걸어')
# 기획: 프로젝트 문서 claude/youtube/drafts/P261208-optimus-hand-plan.md
# 원칙: 따옴표는 실제 발언만 · 사이버트럭 단종이라고 쓰지 않는다(머스크 '아직 라인을 닫지 않았다') · 손 영상이 3세대인지 단정하지 않는다 · 해석 분리 · 실제 영상+한국어 자막(더빙 없음) · 매수·매도 판단 없음
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261208-optimus-hand'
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
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261208-optimus-hand_sots.json')))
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

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261208-optimus-hand_fx.py ──
TAG = 'L261208o'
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


SRC_AGM = "테슬라 2026 주주총회 2026-12-03(테슬라 공식 영상)"
SRC_X = "테슬라 영국 X 2026-12-04"
SRC_AID = "테슬라 AI 데이 2021-08-19(테슬라 공식 영상)"
SRC_YH = "야후 파이낸스 2026-12-04"
SRC_EL = "일렉트렉 2026-10-22(3분기 실적 발표)"
N_M = "일론 머스크"; S_M26 = "테슬라 대표 · 2026.12.3 주주총회"; S_M21 = "테슬라 대표 · 2021.8 AI 데이"

sc = []

# ───────── 훅 ─────────
sc.append(S([],
    ["12월 4일 밤, 테슬라 영국 계정에 6초짜리 영상 하나가 올라왔습니다.",
     "어두운 조명 아래 로봇 손 하나가 움직이는 실제 영상입니다. 조회수는 약 350만 번입니다.",
     "그런데 바로 전날 주주총회에서, 약속했던 새 로봇은 나오지 않았습니다. 대신 일론 머스크는 이렇게 말합니다."],
    [P("약 350만 회", s="테슬라 영국 계정 · 12월 4일", line=1, at=0.55, sync=False)],
    SRC_X + " · " + SRC_YH, "[훅] 손 영상"))
sc.append(SOT("h80", N_M, S_M26, SRC_AGM, "[훅] 실제 영상① 매출의 80%"))
sc.append(S([],
    ["자동차를 천만 대 넘게 만든 회사의 대표가, 자동차를 포함한 나머지 전부를 5%라고 말한 겁니다.",
     "그가 그리는 미래는 이렇습니다. 로봇이 사람의 일을 대신하고, 누구나 원하는 것을 거의 다 갖는 세상.",
     "그런데 이 거대한 청사진의 첫 장은, 공장도 칩도 아닙니다. 손입니다. 일론 머스크 본인이 그렇게 말합니다. 왜 하필 손일까요?",
     "5년 전 무대에서 춤을 춘 로봇의 정체부터, 일론 머스크가 스스로 없앤 돌아갈 길까지, 실제 영상으로 따라가겠습니다."],
    [P("청사진의 첫 장은 손", s="일론 머스크가 그리는 세상", line=2, at=0.45, sync=False)],
    SRC_AGM + " · " + SRC_YH, "[훅] 질문 · [약속] 실제 영상으로", pause_after={"2": 0.4}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 일론 머스크가 그리는 미래 ─────────
sc.append(CH(S([],
    ["먼저 그 계획이 얼마나 큰지부터 보겠습니다. 12월 3일 주주총회, 일론 머스크의 말입니다."],
    [], SRC_AGM, "[1장] 계획의 크기"), "일론 머스크가 그리는 미래"))
sc.append(SOT("income", N_M, S_M26, SRC_AGM, "[1장] 실제 영상 보편적 고소득"))
sc.append(SOT("trek", N_M, S_M26, SRC_AGM, "[1장] 실제 영상 스타 트렉"))
sc.append(HOLD(FX("blueprint", "docs", {"kicker": "일론 머스크 · 2026년 12월 3일", "title": "일론 머스크의 로봇 청사진", "cols": 1, "cw": 1300, "ch": 88, "y0": 270, "fs": 2.0,
    "docs": [{"tag": "매출", "title": "옵티머스 80% · 자동차는 나머지 5% 안", "date": ""},
             {"tag": "생산", "title": "한 해 100만 대, 그다음 1,000만 대", "date": ""},
             {"tag": "두뇌", "title": "지구에서 가장 큰 건물 · 칩 공장 직접 건설", "date": ""},
             {"tag": "목표", "title": "누구나 원하는 것을 갖는 보편적 고소득", "date": ""}]},
    ["일론 머스크가 이날 내놓은 청사진을 정리하면 이렇습니다.",
     "첫째, 테슬라 매출의 80%를 옵티머스가 맡습니다. 지금 파는 자동차는 나머지 5% 안에 들어갑니다.",
     "둘째, 캘리포니아 프리몬트 공장에서만 한 해 100만 대를 만듭니다. 그다음 목표는 1,000만 대입니다.",
     "셋째, 로봇의 두뇌도 직접 만듭니다. 인공지능을 가르칠 시설은 지구에서 가장 큰 건물이 될 것이라고 했고, 칩 공장도 텍사스에 짓기 시작했습니다.",
     "넷째, 그 끝에 있는 것이 보편적 고소득입니다. 로봇이 일하고, 사람은 원하는 것을 갖는 세상입니다."],
    SRC_AGM, "[1장] 청사진", at=[("첫째,", 1), ("둘째,", 2), ("셋째,", 3), ("넷째,", 4)])))
sc.append(SOT("c3po", N_M, S_M26, SRC_AGM, "[1장] 실제 영상 C-3PO"))
sc.append(SOT("anycar", N_M, S_M26, SRC_AGM, "[1장] 실제 영상 한계는 상상력"))
sc.append(S([],
    ["누구나 원하는 것을 갖는 세상. 일론 머스크의 계산에서 그 세상을 만드는 것은, 사람 모양 로봇입니다.",
     "공장에서도, 집에서도, 사람이 하던 일을 로봇이 한다는 겁니다.",
     "그런데 사람이 하는 일은 대부분 손으로 합니다. 나사를 조이고, 달걀을 쥐고, 셔츠를 갭니다.",
     "손을 만들지 못하면, 이 계획은 시작도 할 수 없습니다. 그리고 테슬라는 바로 그 손에서, 5년째 같은 벽을 만나고 있습니다."],
    [P("일은 손으로 한다", s="손이 없으면 시작도 못 하는 계획", line=2, at=0.3, sync=False)],
    SRC_AGM, "[R0] 손으로 하는 일", pause_after={"3": 0.4}))

# ───────── 사람이 춘 춤 ─────────
sc.append(CH(S([],
    ["시간을 5년 전으로 돌립니다. 2021년 8월, 테슬라의 인공지능 행사 AI 데이입니다."],
    [P("2021년 8월", s="테슬라 AI 데이", line=0, at=0.4, sync=False, clock=True)],
    SRC_AID, "[1장] 2021년"), "사람이 춘 춤"))
sc.append(S([],
    ["발표가 끝날 무렵, 무대에 흰 로봇 하나가 걸어 나와 춤을 춥니다."],
    [], SRC_AID, "[1장] 춤"))
sc.append(SOT("notreal", N_M, S_M21, SRC_AID, "[1장] 실제 영상② 진짜가 아니었다"))
sc.append(S([],
    ["도조는 그날 함께 발표한 슈퍼컴퓨터입니다. 그리고 춤을 춘 것은 로봇이 아니라, 로봇 옷을 입은 사람이었습니다.",
     "옵티머스는 이렇게, 사람이 흉내 낸 로봇으로 시작했습니다."],
    [P("로봇 옷을 입은 사람", s="2021년 8월 · 테슬라 AI 데이", line=0, at=0.55, sync=False)],
    SRC_AID, "[1장] 사람이었다"))
sc.append(S([],
    ["1년 뒤인 2022년 9월, 테슬라는 실제로 걷는 시제품을 무대에 올렸습니다.",
     "2023년 12월에는 달걀을 집어 옮기는 2세대 영상을 공개했습니다. 속도는 빨랐습니다."],
    [], "테슬라 공식 영상 'Optimus - Gen 2' 2023-12", "[1장] 시제품"))
sc.append(S([],
    ["그런데 2024년 1월, 일이 하나 생깁니다.",
     "일론 머스크가 옵티머스가 셔츠를 개는 영상을 올렸습니다.",
     "그런데 화면 구석에, 로봇과 똑같이 움직이는 장갑 낀 사람 손이 잡혔습니다.",
     "사람이 원격으로 조종하고 있었던 겁니다."],
    [P("원격 조종", s="2024년 1월 · 셔츠 개는 영상", line=3, at=0.2, sync=False)],
    "일론 머스크 X 2024-01-15 · 위키백과 '옵티머스(로봇)' 2026-12 확인", "[1장] 셔츠"))
sc.append(S([],
    ["일론 머스크도 뒤이어, 아직 스스로 하는 동작은 아니라고 밝혔습니다.",
     "걷는 것은 해냈습니다. 그런데 물건을 다루는 일 앞에서는 여전히 사람 손이 필요했습니다. 옵티머스가 넘지 못한 곳은 손이었습니다.",
     "손은 왜 이렇게 어려울까요? 일론 머스크 본인의 설명이 있습니다."],
    [P("넘지 못한 곳은 손", line=1, at=0.72, sync=False)],
    "2024-01 일론 머스크 X", "[R1] 넘지 못한 곳", pause_after={"2": 0.4}))

# ───────── 로봇의 나머지 전부보다 어려운 것 ─────────
sc.append(CH(S([],
    ["일론 머스크는 한 인터뷰에서, 옵티머스의 기계 설계에서 손이 절반쯤을 차지한다고 말했습니다.",
     "2025년 10월 실적 발표에서는 말이 더 세집니다. 팔뚝과 손이, 로봇의 나머지 전부보다 어렵다고 했습니다.",
     "그리고 지난 12월 3일 주주총회에서, 그 이유를 직접 설명합니다."],
    [P("나머지 전부보다 어렵다", s="일론 머스크 · 2025년 10월 실적 발표", line=1, at=0.5, sync=False)],
    "렉스 프리드먼 인터뷰 · 테슬라 2025년 3분기 실적 발표 2025-10", "[2장] 절반에서 전부로"), "로봇의 나머지 전부보다 어려운 것"))
sc.append(SOT("hand", N_M, S_M26, SRC_AGM, "[2장] 실제 영상③ 손은 금방 닳는다"))
sc.append(HOLD(FX("hand", "vs2", {"kicker": "손의 구조", "title": "사람 손과 테슬라의 특허", "y0": 340, "items": [
        {"k": "사람 손", "big": "27개", "sub": "뼈 · 근육은 대부분 팔뚝에"},
        {"k": "테슬라 특허", "big": "22가지", "sub": "움직이는 방향 · 모터는 팔뚝에", "color": "red"}]},
    ["사람 손에는 뼈가 27개 있습니다. 그리고 손가락을 움직이는 근육은 대부분 손이 아니라 팔뚝에 있습니다.",
     "올해 4월 공개된 테슬라의 특허도 같은 구조입니다. 모터를 팔뚝에 두고, 줄이 손목을 지나 손가락을 당깁니다. 움직이는 방향은 22가지입니다."],
    "테슬라 국제 특허 '기계식 구동 로봇 손' 2026-04 공개(테슬라라티 2026-04)", "[2장] 손의 구조", hl=[("사람 손에는", 0), ("올해 4월", 1)])))
sc.append(S([],
    ["문제는 이 구조가 정교한 만큼 약하다는 겁니다. 미국 매체 디 인포메이션은, 손과 팔뚝에 들어가는 100개가 넘는 작은 부품을 사람이 손으로 조립하고 있다고 보도했습니다.",
     "10월 실적 발표에서 테슬라 엔지니어도 손을 가장 어려운 하드웨어로 꼽았습니다. 손가락은 섬세한 물건을 쥘 만큼 부드러워야 하고, 동시에 하루 종일 닳는 것을 견뎌야 합니다."],
    [P("부품 100개 이상", s="손과 팔뚝 · 사람이 손으로 조립", line=0, at=0.6, sync=False)],
    SRC_EL + " · 디 인포메이션 보도(일렉트렉 2026-09 인용)", "[2장] 닳는 손"))
sc.append(S([],
    ["여기까지는 기술 이야기입니다. 그런데 주주총회 질문 시간에, 숫자 하나가 나옵니다. 일론 머스크가 그 자리에서 맞다고 인정한 숫자입니다."],
    [], SRC_AGM, "[R2] 숫자 하나", pause_after={"0": 0.4}))

# ───────── 1,400만 개 ─────────
sc.append(CH(SOT("walter_a", "스콧 월터", "로봇 공학자 · 2026.12.3 주주총회 질문", SRC_AGM, "[3장] 실제 영상④ 공개되지 않는 이유"), "1,400만 개"))
sc.append(SOT("walter_b", "스콧 월터", "로봇 공학자 · 2026.12.3 주주총회 질문", SRC_AGM, "[3장] 실제 영상④ 1,400만 개"))
sc.append(HOLD(FX("harmonic", "vs2", {"kicker": "로봇 관절에 들어가는 정밀 감속기 · 하모닉 드라이브", "title": "100만 대를 만들려면", "y0": 340, "items": [
        {"k": "옵티머스 100만 대", "big": "1,400만 개", "bs": 110, "sub": "필요한 하모닉 드라이브"},
        {"k": "세계 생산량의", "big": "6배", "sub": "주주총회 질문자의 계산", "color": "red"}]},
    ["하모닉 드라이브는 로봇 관절에 들어가는 정밀 감속기입니다. 질문자의 계산으로는 로봇 100만 대에 1,400만 개가 필요합니다.",
     "지금 전 세계가 만드는 양의 6배입니다. 그리고 테슬라가 프리몬트 공장에 깔고 있는 라인의 목표가, 바로 한 해 100만 대입니다."],
    SRC_AGM + "(스콧 월터 질문)", "[3장] 6배", hl=[("하모닉 드라이브는", 0), ("지금 전 세계", 1)])))
sc.append(SOT("micron", N_M, S_M26, SRC_AGM, "[3장] 실제 영상⑤ 마이크론"))
sc.append(S([],
    ["그렇다면 설계만 끝나면 되는 걸까요? 일론 머스크는 같은 날, 양산의 어려움을 이렇게 표현했습니다."],
    [], SRC_AGM, "[R3] 양산"))
sc.append(SOT("scale", N_M, S_M26, SRC_AGM, "[3장] 실제 영상⑥ 설계보다 10배"))
sc.append(S([],
    ["정리하면 이렇습니다. 손은 로봇의 나머지 전부보다 어렵고, 그 손을 100만 개 만드는 일은 설계보다 10배 어렵습니다.",
     "그렇다면 답이 나온 것 같습니다. 손이 아직 준비되지 않아서, 로봇 전체를 보여 주지 못한 것이다.",
     "그런데 이것만으로는 설명되지 않는 것이 있습니다. 준비가 덜 됐다면, 테슬라는 왜 돌아갈 길부터 없앴을까요?"],
    [P("설계보다 10배", s="일론 머스크가 말한 양산의 어려움", line=0, at=0.6, sync=False)],
    SRC_AGM, "[가짜 결말] 준비가 덜 됐다", pause_after={"1": 0.6, "2": 0.5}))

# ───────── 이미 걸어 둔 것 ─────────
sc.append(CH(HOLD(FX("delay", "timeline", {"kicker": "3세대 옵티머스 공개", "title": "밀려 온 시간표", "fs": 1.2, "ky": 190, "points": [
        {"date": "1월", "v": 3.2, "big": "1분기 공개 약속", "up": True},
        {"date": "4월", "v": 2.4, "big": "7~8월로", "up": False},
        {"date": "10월", "v": 1.6, "big": "영상으로 대체", "up": False},
        {"date": "12월 3일", "v": 0.8, "big": "날짜 없음", "up": False, "color": "red"}]},
    ["테슬라는 올해 1월, 3세대 옵티머스를 1분기 안에 공개하겠다고 주주들에게 밝혔습니다.",
     "4월에는 공개 시점이 7월에서 8월로 밀렸습니다.",
     "10월에는 공개 대신, 시연 영상을 한 달쯤 안에 내겠다고 했습니다.",
     "12월 3일 주주총회까지 그 영상은 나오지 않았고, 새 날짜도 없었습니다."],
    SRC_YH + " · 테슬라 2025년 4분기 주주 서한 2026-01", "[4장] 밀린 시간표", at=[("올해 1월", 0), ("4월에는", 1), ("10월에는", 2), ("12월 3일", 3)])), "이미 걸어 둔 것"))
sc.append(S([],
    ["그런데 같은 기간 테슬라가 한 일은 정반대입니다. 테슬라를 지금의 자리에 올린 모델 S와 모델 X의 생산을 끝냈습니다."],
    [], SRC_AGM + " · 위키백과 '테슬라 모델 S'(생산 2012-06~2026-05)", "[4장] 모델 S·X"))
sc.append(SOT("sx", N_M, S_M26, SRC_AGM, "[4장] 실제 영상⑦ 어려운 선택"))
sc.append(HOLD(FX("bets", "docs", {"kicker": "테슬라가 로봇에 걸어 둔 것", "title": "공장 · 칩 · 보상", "cols": 1, "cw": 1240, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "공장", "title": "모델 S·X 라인 자리에 옵티머스 라인", "date": ""},
             {"tag": "칩", "title": "텍사스에 직접 짓는 반도체 공장", "date": ""},
             {"tag": "보상안", "title": "조건 가운데 하나가 옵티머스 100만 대", "date": ""}]},
    ["모델 S와 모델 X를 만들던 프리몬트 공장 자리에는, 옵티머스 생산 라인이 들어섰습니다.",
     "칩도 마찬가지입니다. 일론 머스크는 지금의 반도체 공급망으로는 옵티머스를 감당할 수 없다며, 텍사스에 직접 반도체 공장을 짓기 시작했습니다.",
     "그리고 지난해 주주들이 승인한 일론 머스크의 보상안에는, 옵티머스 100만 대 인도가 조건으로 들어 있습니다."],
    SRC_EL + " · " + SRC_AGM + " · 테슬라 2025년 위임장(대표 보상안) 2025-09", "[4장] 공장·칩·보상", at=[("모델 S와", 0), ("칩도", 1), ("그리고 지난해", 2)])))
sc.append(S([],
    ["여기서부터는 밸류노트의 해석입니다. 공장도, 칩도, 대표의 보상도 이미 로봇에 걸려 있습니다.",
     "이 상태에서 로봇 전체를 보여 줬다가 손에서 약점이 드러나면, 걸어 둔 것 전부가 의심받습니다.",
     "그래서 가장 어려운 문제를 풀고 있다는 증거 하나만, 먼저 보여 준 것으로 읽힙니다. 다만 영상 속 손이 3세대인지, 테슬라는 밝히지 않았습니다."],
    [P("증거 하나만 먼저", s="밸류노트의 해석", line=2, at=0.3, sync=False)],
    "밸류노트의 해석 2026-12-07", "[4장] 밸류노트의 해석 · [콜백] 손 영상", pause_after={"0": 0.3}))

# ───────── 손 하나로 끝나는 이야기 ─────────
sc.append(CH(S([],
    ["일론 머스크의 청사진은 이렇게 큽니다. 그렇다면 현실은 지금 어디까지 와 있을까요?"],
    [], "카운터포인트 리서치 2026-12-03", "[R4] 청사진과 현실"), "손 하나로 끝나는 이야기"))
sc.append(HOLD(FX("ship", "vs2", {"kicker": "사람 모양 로봇 · 2026년", "title": "이미 팔리는 로봇, 아직 안 파는 로봇", "y0": 340, "items": [
        {"k": "세계 출하", "big": "3만 8천 대", "bs": 110, "sub": "상위 5곳 모두 중국 회사"},
        {"k": "테슬라 외부 판매", "big": "아직 없음", "bs": 110, "sub": "인도 목표 2027년 말", "color": "red"}]},
    ["시장조사 회사 카운터포인트에 따르면, 올해 전 세계에 출하된 사람 모양 로봇은 3만 8천 대를 넘었습니다. 상위 5곳은 모두 중국 회사입니다.",
     "테슬라는 아직 옵티머스를 외부에 팔지 않았습니다. 외부 인도 목표는 2027년 말입니다."],
    "카운터포인트 리서치 2026-12-03 · " + SRC_EL, "[5장] 3만 8천 대", hl=[("시장조사", 0), ("테슬라는 아직", 1)])))
sc.append(S([],
    ["일론 머스크의 시간표는 여러 번 어긋났습니다. 2025년에 공장에서 일할 것이라던 옵티머스 수천 대는 없었고, 올해 1월 일론 머스크도 쓸모 있는 일을 하는 옵티머스가 사실상 없다고 인정했습니다.",
     "반대로, 전기차 양산과 재사용 로켓처럼 불가능하다던 일을 해낸 것도 같은 사람입니다.",
     "이번에도 어긋날지, 이번에는 해낼지. 그 답을 정하는 것이 손입니다."],
    [P("답을 정하는 것은 손", line=2, at=0.45, sync=False)],
    "일렉트렉 2026-01-28(2025년 4분기 실적 발표) · " + SRC_EL, "[R5] 시간표", pause_after={"2": 0.5}))

sc.append(S([],
    ["지켜볼 것은 많지 않습니다. 일론 머스크가 10월에 약속한 시연 영상, 그리고 내년 말로 잡힌 첫 외부 인도입니다."],
    [], SRC_EL + " · " + SRC_AGM, "[6장] 지켜볼 것"))
sc.append(S([],
    ["12월 4일, 그 손은 6초 동안 움직였습니다.",
     "처음에 말씀드렸습니다. 일은 손으로 합니다. 밭을 갈던 일도, 공장을 돌리던 일도, 결국 사람의 손이 했습니다.",
     "일론 머스크가 그리는 세상은, 그 손을 처음으로 대신하는 세상입니다. 테슬라가 모델 S와 모델 X를 접고 건 것은, 로봇 한 대가 아니라 바로 그 세상입니다.",
     "그 손이 완성되는 날, 질문은 로봇이 아니라 우리에게 돌아옵니다. 사람의 손이 하던 일을 로봇이 하면, 사람의 손은 무엇을 하게 될까요.",
     "5년 전 무대에서는 사람이 로봇을 흉내 냈습니다. 이제는 로봇 손이 사람의 일을 배우고 있습니다.",
     "그리고 일하지 않아도 되는 세상의 월급은 누가 주는지. 그 이야기는 다음 편에서 이어 가겠습니다.",
     "여러분의 일 가운데, 그 손이 가장 먼저 가져갈 일은 무엇일까요? 댓글로 남겨 주세요."],
    [P("손을 대신하는 세상", s="일론 머스크가 그리는 세상", line=2, at=0.3, sync=False)],
    "", "[마무리] [북엔드] [콜백] 6초 · [콜백] 일은 손으로 · [콜백] 5년 전 춤 · [다음 편] 월급은 누가", pause_after={"0": 0.5, "2": 0.5, "3": 0.8, "4": 0.5, "5": 0.4}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

# ── 화면은 문장마다 직접 지정 (r190). 사진은 2026-12-07 모음 시트(/home/claude/work/sh/cand0~2, photos)로 직접 확인한 것 ──
for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)
b = lambda n, t: (n, t)
CUTS = {
 "[훅] 손 영상": [[b("op_hand_x", 0)],
               [b("op_handslow", 0), b("op_agm_enter", 0)],
               [b("op_agm_enter", 8), "il_L261114t_meeting_hall.png"]],
 "[훅] 질문": [[b("op_impossible", 30), b("op_agm_80", 2)],
            [b("op_impossible", 57), b("op_botupdate", 2)],
            [b("op_handslow", 6), b("op_agm_enter", 30)],
            [b("op_aiday21", 22), b("op_agm_scale", 15)]],
 "[1장] 계획의 크기": [[b("op_agm_enter", 12)]],
 "[R0] 손으로 하는 일": [[b("op_impossible", 47), b("op_werobot", 49)], [b("op_botupdate", 57)], ["commons_fordassembly_1.jpg", "il_L261107s_wafer_hands.jpeg"], [b("op_handslow", 8), b("op_agm_income", 2)]],
 "[1장] 2021년": [[b("op_aiday21", 2), "il_L261126_forum_stage.png"]],
 "[1장] 춤": [[b("op_aiday21", 36), b("op_aiday21", 52)]],
 "[1장] 사람이었다": [["il_L261117n_empty_stage.png", b("op_aiday21", 60)], [b("op_aiday21", 72)]],
 "[1장] 시제품": [[b("op_gen2", 2), b("op_botupdate", 6)], [b("op_gen2", 74), b("op_botupdate", 57)]],
 "[1장] 셔츠": [[b("op_gen2", 40)], [b("op_shirt_x", 3)], [b("op_botupdate", 33), b("op_shirt_x", 14)], ["commons_optimus_5.jpg"]],
 "[R1] 넘지 못한 곳": [[b("op_shirt_x", 22)], [b("op_botupdate", 3), b("op_gen2", 82), "commons_optimus_2.jpg"], [b("op_agm_hand", 0)]],
 "[2장] 절반에서 전부로": [["il_L261208o_forearm_model.png", "commons_optimus_1.jpg"], [b("op_gen2", 22), "il_L261208o_hand_dark.png"], [b("op_agm_enter", 38)]],
 "[2장] 닳는 손": [[b("op_gen2", 68), "il_L261113a_chip_wafer_gold.jpeg", "il_L261119u_robot_lock.png"], [b("op_gen2", 78), "commons_optimus_3.jpg", "il_L261111h_thumb_robot.jpeg"]],
 "[R2] 숫자 하나": [[b("op_agm_walter", 50), "il_L261129s_holders_hall.png", b("op_agm_micron", 30)]],
 "[R3] 양산": [["il_L261116p_two_machines.png", b("op_agm_micron", 28)]],
 "[가짜 결말]": [["il_L261111h_georgia_robots.jpeg", b("op_agm_scale", 60)], [b("op_agm_enter", 44), "il_L261107s_calendar_flip.jpeg"], [b("op_agm_sx", 44), "il_L261117n_hourglass.png"]],
 "[4장] 모델 S·X": [["il_L261114t_assembly_line.png", "il_L261107m_empty_floor.jpeg"]],
 "[4장] 밸류노트의 해석": [["il_L261121j_fab_night.png", "il_L261109p_boardroom_empty.jpeg"], [b("op_gen2", 70), "il_L261114s_contract_desk.jpeg"], [b("op_handslow", 4), "il_L261111h_ces_stage.jpeg"]],
 "[R4] 청사진과 현실": [[b("op_agm_anycar", 22), "il_L261113a3_s47_china.png"]],
 "[R5] 시간표": [[b("op_gen2", 26), "il_L261114t_calendar_desk.png", b("op_botupdate", 48), "il_L261118a_hourglass_coins.png"], [b("op_impossible", 51), "il_L261114t_giga_hall.png"], [b("op_handslow", 5)]],
 "[6장] 지켜볼 것": [[b("op_botupdate", 42), b("op_impossible", 24)]],
 "[마무리]": [[b("op_hand_x", 1)], ["il_L261105g_cin_farmland.jpeg", "commons_fordassembly_2.jpg"], [b("op_agm_hand", 56), "il_L261114t_texas_highway.png"],
           ["commons_leathercraft_2.jpg", "commons_fordassembly_3.jpg"], [b("op_aiday21", 44)], [b("op_agm_income", 34)], [b("op_handslow", 2)]],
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
                     note="자체 제작 곡(2026-12-05 대표 '우리가 만든 걸로') · 순서 b1→a→b2")
TITLE = "일론 머스크가 그리는 세상 | \"테슬라의 80%는 로봇\", 주주총회에서 꺼낸 옵티머스 청사진"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261208-optimus-hand",
 "scheduled_at": "2026-12-08T19:00:00+09:00", "manual": True, "qa_rev": 6, "voice_rebuy_ok": "대표 2026-12-07 13:08 '마무리가 아쉬워, 마무리만 조금 더 강화하면 아주 좋을 것 같은데' — 마무리 장면만 다시 씀 · 대표 2026-12-07 01:17 '테슬라 주주에게만 가는 영상이 아니었으면… 일론 머스크가 꿈꾸는 로봇 계획, 손 하나로 시작해서 손 하나로 끝나게… 주가 전망만 하고 끝나는 느낌, 그렇게 하지 말자' · 12:24 '막혔다라고 하지 말고 일론 머스크가 그리는 세상, 큰 그림·청사진으로 엄청 크게' — 훅·1장·결말을 다시 씀",
 "opening": "12/4 테슬라 영국 계정의 6초 손 영상(실제 영상) → 전날 주총 실제 영상 '옵티머스가 매출의 80%, 나머지 전부 5%' → 일론 머스크가 그리는 세상 → 그 청사진의 첫 장은 손, 왜 하필 손인가",
 "hook_type": "실제 영상 콜드 오픈(손 영상 → 주총 발언) + 질문 하나",
 "endscreen_target": "L261205-jensen", "endscreen_also": "L261204-ant-btc",
 "title": TITLE,
 "doc_title": "일론 머스크가 그리는 세상",
 "title_en": "The world Elon Musk is drawing: Optimus as 80% of Tesla, and why it all starts with a hand",
 "description_head": "12월 3일 테슬라 주주총회에서 일론 머스크는 장기적으로 옵티머스가 테슬라 매출의 80%쯤 될 것이라고 말했습니다. 하루 뒤, 테슬라 영국 계정에는 로봇 손이 움직이는 6초짜리 영상이 올라왔습니다.\n로봇이 일하고, 누구나 원하는 것을 거의 다 갖는 세상. 한 해 100만 대, 그다음 1,000만 대. 일론 머스크가 그리는 이 청사진의 첫 장이 왜 손인지, 그의 실제 영상으로 따라갑니다.\n2021년 로봇 옷을 입은 사람의 춤, 손이 로봇의 나머지 전부보다 어려운 이유, 로봇 100만 대에 필요한 부품 1,400만 개, 그리고 모델 S·X를 접고 로봇에 건 것들을 정리했습니다.\n\n※ 해석 구간은 제작진의 의견입니다. 영상 속 손이 3세대 옵티머스인지는 테슬라가 밝히지 않았습니다.\n※ 일부 장면은 AI로 생성한 이미지입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "On Dec 4, 2026 Tesla UK posted a six-second clip of a robot hand. A day earlier Elon Musk said Optimus would be about 80% of Tesla's revenue long term. His plan, robots doing human work and universal high income, is stuck on one thing: the hand. We follow Musk's own words from the 2021 AI Day dancer to the 2026 shareholder meeting: why the hand is harder than the rest of the robot, the 14 million harmonic drives a million robots would need, and the bridges he has already burned. Original footage with Korean subtitles. Interpretation is ours. Not investment advice.",
 "pinned_comment": "여러분의 일 가운데, 그 손이 가장 먼저 가져갈 일은 무엇일까요? 생각을 남겨 주세요.\n더 보기 👉 www.valuenote.co.kr\n\n※ 실제 영상: 테슬라 2026 주주총회(12/3), 테슬라 AI 데이 2021, 테슬라 영국 X(12/4), 일론 머스크 X(2024.1), 테슬라 공식 옵티머스 영상. 해석은 제작진의 의견입니다. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["청사진의 첫 장이 왜 손인가", "5년 전 무대에서 춤을 춘 로봇의 정체", "일론 머스크가 스스로 없앤 돌아갈 길"],
 "hook_hide": ["로봇 옷", "하모닉", "1,400만", "마이크론", "보상안", "모델 S"],
 "visual_review": {"photos_viewed": "2026-12-07 00:4x: 쓰는 사진 전부를 모음 시트(work/sh/cand0~2, photos)로 직접 확인. 새로 만든 il_L261208o 3장 중 손 엑스레이는 손가락 수가 이상해 뺌. 실제 인물 사진 없음(옵티머스 전시 사진만). 영상 조각은 장면 모음(work/sh/A·B·C, op_*)으로 시각별 내용을 확인",
   "line_map": "2026-12-07 00:5x: 모든 장면 화면을 문장별로 직접 지정(CUTS), 자동 채움 없음",
   "ai_person_ok": []},
 "viewer_question": "일론 머스크가 그리는 로봇 세상은 무엇이고, 그 청사진은 왜 손에서 시작되나",
 "tags": ["테슬라", "옵티머스", "일론 머스크", "테슬라 주가", "테슬라 로봇", "휴머노이드", "옵티머스 손", "테슬라 주주총회", "사이버캡", "로봇 관련주", "하모닉 드라이브", "TSLA"],
 "search_keywords": ["테슬라 옵티머스", "옵티머스 손", "테슬라 주가 전망", "일론 머스크 로봇", "테슬라 주주총회"],
 "sources": ["테슬라 2026 주주총회(2026.12.3) · 테슬라 AI 데이 2021 · 테슬라 영국 X(2026.12.4)", "야후 파이낸스 2026.12.4 · 일렉트렉 2026.10.22 · 카운터포인트 리서치 2026.12.3"],
 "format_note": "2026-12-06 대표 22:27 '테슬라 옵티머스 손 — 일론 머스크가 꿈꾸는 미래, 로봇을 Just In Time 스타일로 깊게' · 22:53 '기획안하고 렌더링 걸어' — Just In Time 구조(질문 하나를 실제 영상으로 끝까지) + 밸류노트 결말",
 "orig_mode": "sot_test", "orig_mode_note": "실제 영상+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기와 소리 크기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-12-07 — 썸네일은 drafts/L261208-optimus-hand_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "il_L261208o_hand_dark.png", "focus_x": 0.5, "l1": "로봇이 일하는 세상", "l2": "이 손에서 시작된다", "pos": "left"},
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
