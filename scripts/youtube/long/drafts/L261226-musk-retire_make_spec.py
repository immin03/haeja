import json, os, re, subprocess
# 일론 머스크 "노후 자금 모으지 마세요" — 믿어도 되나 (2026-12-24 대표 17:49 작은 채널이 터뜨린 방식 시도 → 18:18 '이걸로 하자, 기획안 디테일하게·렌더링·원음과 맥락 싹 다 점검')
# 기획: 프로젝트 문서 claude/youtube/drafts/P261226-musk-retire-plan.md · yt_plans P261226-musk-retire
# 벤치마크: 새벽두시반 모 가댓 편의 틀(0초 실제 음성 → 시청자의 질문 → 숫자로 확인 → 약속한 답). 인물·질문·답은 다르게
# 원칙: 머스크를 조롱하거나 틀렸다고 단정하지 않는다 · 풍요가 오는지 판정 없음 · 연금 상품·종목·매수·매도 권유 없음 · 실제 영상+한국어 자막 · 국내 방송 화면 금지
# 주의: 원고 작성자(Claude)는 앤트로픽이 만든 모델 — 앤트로픽 주주 세 사람을 다루는 편이라 사실(지분·발언·손실)만 쓰고 평가하지 않는다(설명란 고지)
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261226-musk-retire'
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
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261226-musk-retire_sots.json')))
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
TAG = 'L261226x'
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
SRC_MS = "Moonshots 팟캐스트 220회 2026-01-06(피터 디아만디스·데이브 블런딘 · 일론 머스크)"
SRC_FT = "포천 2026-01-12 · 비즈니스 인사이더 2026-01"
SRC_NW = "패스트컴퍼니·기즈모도 2026-01(추정 재산 7,000억 달러 이상)"
SRC_PAY = "테슬라 주주총회 2025-11-06(최대 1조 달러 보상안 승인) · 비즈니스 인사이더"
SRC_SAUDI = "미국·사우디 투자 포럼 2025-11-19 발언(포천 2026-01-12 인용)"
SRC_KEY = "존 메이너드 케인스 「손주 세대의 경제적 가능성」 1930 · 전미경제연구소 논문 21713"
SRC_NPR = "NPR 2015-08-13(미국 주당 평균 노동 시간 · 리처드 프리먼) · 미국 노동통계국 2024-05"
SRC_TAXI = "테슬라 자율주행 설명회 2019-04-22 · 포천 2025-06(오스틴 운행 시작 6월 22일, 10여 대)"
SRC_KOS = "국가데이터처 2026년 5월 경제활동인구조사 고령층 부가조사(2026-08-05)"
SRC_NPS = "보건복지부 2026-05(부부 합산 평균 월 120만 원) · 국민연금공단(평균 수급액 월 약 70만 원)"
SRC_COST = "국민연금연구원 국민노후보장패널조사(부부 적정 생활비 월 298만 원)"
SRC_AGE = "국민연금공단(1969년 이후 출생자 노령연금 수급 개시 65세)"
SRC_FX = "환율 2026-12-18 기준(1달러 약 1,340원)"

NO_SOT = os.environ.get('NO_SOT') == '1'
sc = []
CUTS = {}
b = lambda n, t: (n, t)
I = lambda s: f"il_L261226x_{s}.png"
RA, RB, BU, OP, UH, IN, HP, MB, MA = "mr_retire_a", "mr_retire_b", "mr_bumpy", "mr_optimist", "mr_uhi", "mr_intro", "mr_hope", "mr_more_b", "mr_more_a"
def SS(note, lines, groups, sketch=None, src="", **kw):
    CUTS[note] = groups
    return S([], lines, sketch or [], src, note, **kw)

# ───────── 콜드 오픈: 가장 센 실제 음성 한마디 ─────────
if not NO_SOT:
    sc.append(SOT("hook", "일론 머스크", "테슬라·스페이스X 최고경영자 · 2026.1.6 Moonshots", SRC_MS, "[훅] 실제 영상① 모으지 마세요"))
sc.append(SS("[훅] 938조 원",
    ["이 말을 한 사람은 세계에서 돈이 가장 많은 사람입니다. 당시 추정 재산은 7,000억 달러, 약 938조 원이었습니다."],
    [[b(RA, 8), b(RB, 28), b(UH, 40)]],
    [P("938조 원", s="일론 머스크 추정 재산 · 2026년 1월", line=0, at=0.5, sync=False)], SRC_NW + " · " + SRC_FX, pause_after={"0": 0.3}))
sc.append(SS("[훅] 매달 넣는 사람",
    ["한국에서는 지금도 많은 사람이 노후를 위해 매달 연금 계좌에 돈을 넣고 있습니다.",
     "세계 1위 부자의 말이 맞다면, 그 돈은 모을 필요가 없는 돈입니다. 그럼 지금 모으고 있는 사람은 헛수고를 하는 걸까요?"],
    [[I("piggy_table"), b(BU, 0)],
     [b(HP, 24), b(OP, 84), b(RB, 20)]],
    [], SRC_FT, pause_after={"1": 0.5}))
sc.append(SS("[훅] [약속] 세 가지",
    ["이 말을 믿어도 되는지, 오늘 끝까지 따져 보겠습니다.",
     "일론 머스크가 이 말 바로 뒤에 붙인 한 문장, 96년 전에 닮은 예언을 한 경제학자와 그 결과,",
     "그리고 일론 머스크의 말이 맞아도 틀려도 손해 보지 않는 방법까지 차례로 확인합니다."],
    [[b(OP, 12)],
     [b(HP, 0), b(BU, 64)],
     [I("two_paths"), b(MB, 8)]],
    [], SRC_MS, pause_after={"2": 0.5}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장 그는 왜 그렇게 말했나 ─────────
sc.append(CH(SS("[1장] 어디서 나온 말인가",
    ["이 말은 2026년 1월 6일에 공개된 팟캐스트에서 나왔습니다.",
     "진행자는 엑스프라이즈 재단을 세운 피터 디아만디스였고, 대화는 테슬라 텍사스 공장에서 2시간 53분 동안 이어졌습니다."],
    [[I("podcast_empty"), b(UH, 12)],
     [b(MB, 16), b(BU, 8), b(HP, 48)]],
    [], SRC_MS), "왜 그렇게 말했나"))
sc.append(SS("[1장] 진행자의 질문",
    ["진행자의 질문은 이랬습니다. AI와 로봇 덕분에 기업 이익이 크게 늘면, 정부가 그 이익에 세금을 매겨 사람들에게 나눠 주게 되느냐는 것이었습니다.",
     "일론 머스크의 답은 세금 이야기가 아니었습니다."],
    [[b(MB, 80), I("tax_desk"), b(RA, 36), b(BU, 28)],
     [b(OP, 100)]],
    [], SRC_MS))
sc.append(SS("[1장] 보편적 고소득",
    ["일론 머스크는 같은 방송에서, AI와 로봇이 물건과 서비스를 넘칠 만큼 만들어 내서 누구나 원하는 것을 가질 수 있게 된다고 설명했습니다.",
     "일론 머스크는 이것을 기본 소득이 아니라 보편적 고소득이라고 불렀습니다."],
    [[b(RA, 18), I("phones_hands"), b(RB, 96)],
     [b(UH, 80), b(OP, 20)]],
    [P("보편적 고소득", s="일론 머스크가 말한 미래", line=1, at=0.45, sync=False)], SRC_FT))
sc.append(SS("[1장] 값이 내려가는 논리",
    ["방송에서 나온 논리는 이렇습니다. 로봇이 사람 대신 일하면 인건비가 사라지고, 물건값은 설비와 전기 요금 수준까지 내려갑니다.",
     "그러면 사람들은 돈을 많이 모아 두지 않아도 필요한 것을 구할 수 있습니다."],
    [[I("robot_warehouse"), b(MB, 88), I("full_shelves")],
     [b(RA, 44), I("surgery_robot")]],
    [], SRC_MS))
sc.append(SS("[1장] 일은 취미가 된다",
    ["일론 머스크는 2025년 11월에도 10년에서 20년 안에 일은 선택이 될 것이라고 말했습니다.",
     "집 마당에서 채소를 기르는 것처럼, 하고 싶은 사람만 하는 일이 된다는 뜻입니다.",
     "진행자 피터 디아만디스는 집도, 의료도, 즐길 거리도 제공될 것이라고 덧붙였습니다. 이 계산대로라면 노후 자금은 필요가 없습니다."],
    [[b(HP, 8), I("empty_office")],
     [I("garden_hands"), b(BU, 72)],
     [b(RA, 94), b(RB, 36)]],
    [], SRC_SAUDI))
sc.append(SS("[1장] [R1] 한 문장이 더 있다",
    ["여기까지가 널리 퍼진 내용입니다. 그런데 일론 머스크는 이 말 바로 뒤에 한 문장을 더 붙였습니다."],
    [[b(UH, 20), b(OP, 16)]],
    [], SRC_MS, pause_after={"0": 0.5}))

# ───────── 2장 전해지지 않은 두 문장 ─────────
if not NO_SOT:
    sc.append(CH(SOT("cond", "일론 머스크", "2026.1.6 Moonshots · 같은 대답의 뒷부분", SRC_MS, "[2장] 실제 영상② 하나라도 사실이라면"), "전해지지 않은 조건과 경고"))
sc.append(SS("[2장] 조건",
    ["일론 머스크는 스스로 조건을 달았습니다. 우리가 말한 것 중 하나라도 사실이라면.",
     "노후 자금이 필요 없어지는 것은, 일론 머스크의 예측이 맞았을 때의 이야기입니다."],
    [[b(HP, 16), b(BU, 80)],
     [b(MB, 48), b(RB, 104)]],
    [quote(["“하나라도 사실이라면”"], "일론 머스크 · 2026.1.6 Moonshots", line=0, at=0.55)], SRC_MS, pause_after={"1": 0.4}))
sc.append(SS("[2장] 8분 전",
    ["널리 퍼지지 않은 대목은 하나 더 있습니다. 같은 방송에서 8분 전에 나온 대화입니다."],
    [[b(UH, 88), b(OP, 24)]],
    [], SRC_MS))
if not NO_SOT:
    sc.append(SOT("bumpy", "피터 디아만디스 · 일론 머스크", "2026.1.6 Moonshots", SRC_MS, "[2장] 실제 영상③ 전환기는 험할 것"))
sc.append(SS("[2장] 3년에서 7년",
    ["진행자가 걱정한 기간은 앞으로 3년에서 7년이었습니다.",
     "일론 머스크도 그 기간이 험할 것이라고 답했습니다. 급격한 변화와 사회 불안, 그리고 큰 번영이 한꺼번에 온다고 했습니다."],
    [[b(HP, 32), I("rough_road")],
     [b(BU, 96), I("street_unrest"), b(MB, 54)]],
    [P("3~7년", s="진행자가 걱정한 기간", line=0, at=0.4, sync=False)], SRC_MS))
sc.append(HOLD(FX("said", "term", {"kicker": "같은 방송, 세 문장", "title": "퍼진 말과 퍼지지 않은 말", "bar": "퍼진 말 / 퍼지지 않은 말", "keep": 3,
    "rows": [{"who": "퍼진 말", "text": "\"노후 자금은 의미 없을 것\""},
             {"who": "바로 뒤", "text": "\"하나라도 사실이라면\""},
             {"who": "8분 전", "text": "\"전환기는 험할 것\"", "red": True}]},
    ["널리 퍼진 말은 노후 자금이 의미 없어진다는 한 문장이었습니다.",
     "함께 퍼지지 않은 것은 바로 뒤에 붙은 조건 하나와,",
     "전환기가 험할 것이라는 경고였습니다."],
    SRC_MS, "[2장] 세 문장 정리", at=[("널리 퍼진 말은", 0), ("함께 퍼지지", 1), ("전환기가 험할", 2)])))
sc.append(SS("[2장] [가짜 결말] 몇 년만 버티면",
    ["그렇다면 험한 몇 년만 버티면, 그 뒤에는 돈이 필요 없는 세상이 오는 걸까요?",
     "그런데 이런 약속은 처음이 아닙니다. 96년 전에도 영국의 경제학자 한 사람이 닮은 예언을 했습니다."],
    [[I("bridge_fog"), b(RB, 60)],
     [b(UH, 96), I("london_fog")]],
    [], SRC_KEY, pause_after={"1": 0.6}))

# ───────── 3장 96년 전의 같은 예언 ─────────
sc.append(CH(SS("[3장] 1930년 케인스",
    ["1930년, 세계는 대공황에 막 들어선 때였습니다.",
     "영국의 경제학자 존 메이너드 케인스는 이때 손주 세대의 경제적 가능성이라는 글을 발표했습니다."],
    [[I("queue_1930")],
     [I("desk_1930"), I("manuscript")]],
    [], SRC_KEY), "96년 전의 닮은 예언"))
sc.append(SS("[3장] 두 가지 예언",
    ["존 메이너드 케인스의 예언은 두 가지였습니다. 100년 뒤 선진국의 생활 수준은 4배에서 8배가 된다.",
     "그리고 사람들은 일주일에 15시간만 일하게 된다."],
    [[I("leisure_lawn"), I("clock_tower")],
     [I("factory_1930")]],
    [quote(["“일주일에 15시간이면 충분하다”"], "존 메이너드 케인스 · 1930(요약)", line=1, at=0.1)], SRC_KEY, pause_after={"1": 0.6}))
sc.append(SS("[3장] 100년 뒤는 2030년",
    ["존 메이너드 케인스는 기계와 기술이 먹고사는 문제를 풀어 줄 것이라고 썼습니다. 주 15시간이면 월요일과 화요일만 일하고, 수요일부터는 쉬는 셈입니다.",
     "존 메이너드 케인스가 말한 100년 뒤가 바로 2030년입니다. 이제 3년 남짓 남았습니다. 두 예언은 어떻게 됐을까요?"],
    [[I("pocketwatch"), I("loom_1930"), I("deckchairs_1930")],
     [I("study_books"), b(HP, 53)]],
    [P("2030년", s="케인스가 말한 100년 뒤", line=1, at=0.35, sync=False)], SRC_KEY))
sc.append(HOLD(FX("keynes", "vs2", {"kicker": "존 메이너드 케인스 · 1930년의 예언", "title": "절반만 맞았다", "y0": 340, "hl_style": "pop", "items": [
        {"k": "생활 수준", "big": "4배", "unit": "넘게 · 예언대로", "bs": 96},
        {"k": "예언한 노동 시간", "big": "주 15", "unit": "시간", "bs": 96},
        {"k": "미국의 실제", "big": "주 34", "unit": "시간 · 2015년", "bs": 96, "color": "red"}]},
    ["첫 번째 예언은 맞았습니다. 선진국의 생활 수준은 그 뒤 4배 넘게 높아졌습니다.",
     "두 번째 예언은 빗나갔습니다. 주 15시간을 예언했지만,",
     "미국 사람들은 2015년에도 일주일에 평균 34시간을 일했습니다."],
    SRC_KEY + " · " + SRC_NPR, "[3장] 절반만 맞은 예언", hl=[("4배 넘게", 0), ("주 15시간", 1), ("평균 34시간", 2)])))
sc.append(SS("[3장] 왜 빗나갔나",
    ["하버드 대학교 경제학자 리처드 프리먼은, 존 메이너드 케인스가 사람들의 경쟁심을 낮게 봤다고 설명했습니다.",
     "생활 수준은 높아졌지만, 사람들은 집값과 병원비와 노후 생활비를 여전히 일해서 번 돈으로 냈습니다."],
    [[I("night_office"), I("commute_crowd")],
     [I("bus_dawn"), I("hospital_wait")]],
    [], SRC_NPR))
sc.append(SS("[3장] 풍요는 왔는데",
    ["생활은 풍요로워졌습니다. 그런데 일하지 않아도 되는 세상은 96년이 지나도록 오지 않았습니다.",
     "예언의 방향이 맞는 것과, 그 세상이 언제 오느냐는 다른 문제였습니다."],
    [[I("young_desk"), I("alarm_dawn")],
     [b(RB, 84), b(BU, 16)]],
    [], SRC_NPR, pause_after={"1": 0.5}))
sc.append(SS("[3장] 머스크의 시간표",
    ["일론 머스크 본인의 시간표도 비슷했습니다. 일론 머스크는 2019년 4월, 다음 해에 로보택시 100만 대가 도로를 달릴 것이라고 말했습니다.",
     "테슬라 로보택시는 실제로 나왔습니다. 다만 운행을 시작한 것은 2025년 6월이었고, 처음 투입된 차는 10여 대였습니다."],
    [[b(HP, 4), b(BU, 68), b(RB, 43)],
     [b(UH, 104), b(HP, 12), b(BU, 76)]],
    [P("100만 대 → 10여 대", s="2020년 예고 · 2025년 6월 실제 시작", line=1, at=0.55, sync=False)], SRC_TAXI))
sc.append(SS("[3장] [R2] 늦으면 곤란한 사람",
    ["예고보다 늦고, 예고보다 작게 시작한 것입니다. 30세 직장인은 그 시간을 기다릴 수 있습니다.",
     "그런데 기다릴 시간이 없는 사람이 있습니다. 은퇴가 10년 안으로 다가온 사람입니다."],
    [[b(RA, 106), b(MB, 32)],
     [I("office_box"), I("locker_room")]],
    [], SRC_KOS, pause_after={"1": 0.5}))

# ───────── 4장 한국 55세의 숫자 ─────────
sc.append(CH(SS("[4장] 53세와 73.6세",
    ["한국 숫자를 보겠습니다. 국가데이터처 조사에서 한국 사람이 가장 오래 일한 직장을 떠나는 나이는 평균 53세입니다.",
     "그런데 같은 조사에서 한국 고령층은 평균 73.6세까지 일하기를 원했습니다. 직장을 떠난 나이와 20년 차이가 납니다."],
    [[I("apartment_dusk"), I("lunchbox_desk"), I("shoes_door")],
     [I("empty_wallet"), I("subway_back"), I("coin_jar2")]],
    [P("53세", s="가장 오래 일한 직장을 떠나는 평균 나이", line=0, at=0.75, sync=False), P("73.6세", s="일을 계속하고 싶은 평균 나이", line=1, at=0.4, sync=False)], SRC_KOS), "한국 55세의 숫자"))
sc.append(HOLD(FX("gap", "vs2", {"kicker": "한국 부부의 노후 · 월 기준", "title": "매달 178만 원이 모자란다", "y0": 340, "hl_style": "pop", "items": [
        {"k": "국민연금 평균", "big": "70만", "unit": "원 안팎", "bs": 96},
        {"k": "부부 합산 평균", "big": "120만", "unit": "원", "bs": 96},
        {"k": "부부 적정 생활비", "big": "298만", "unit": "원", "bs": 96, "color": "red"}]},
    ["국민연금 평균 수급액은 월 70만 원 안팎입니다.",
     "부부가 함께 받아도 평균 120만 원입니다.",
     "그런데 국민연금연구원 조사에서 부부가 답한 적정 생활비는 월 298만 원입니다. 매달 178만 원이 모자랍니다."],
    SRC_NPS + " · " + SRC_COST, "[4장] 모자라는 돈", hl=[("월 70만 원", 0), ("평균 120만 원", 1), ("월 298만 원", 2)])))
sc.append(SS("[4장] 일하는 이유",
    ["국가데이터처의 같은 조사에서 55세에서 79세 가운데 연금을 받는 사람은 52.7%였고, 모든 연금을 합친 평균 금액은 월 88만 원이었습니다.",
     "고령층이 계속 일하려는 이유 1위는 생활비였습니다."],
    [[I("market_basket"), I("elder_delivery")],
     [I("night_store")]],
    [], SRC_KOS))
sc.append(SS("[4장] 누가 메우나",
    ["한국의 은퇴 가구는 이 차이를 지금 저축과 일해서 번 돈으로 채우고 있습니다.",
     "일론 머스크의 말은, 앞으로는 AI와 로봇이 만든 풍요가 이 차이를 채워 준다는 뜻입니다."],
    [[I("piggy_coin"), I("ledger_calc")],
     [I("toolbag_dawn"), b(RB, 112)]],
    [], SRC_FT))
sc.append(SS("[4장] [콜백] 올해 55세라면",
    ["올해 55세인 사람을 생각해 보겠습니다. 일론 머스크가 말한 10년에서 20년 뒤는, 이 사람이 65세에서 75세가 되는 때입니다.",
     "그리고 험하다고 한 3년에서 7년 뒤는 58세에서 62세입니다. 오래 다닌 직장은 떠났고, 국민연금 정상 수령 나이인 65세는 아직 오지 않은 시기입니다.",
     "일론 머스크의 시간표대로 되어도, 이 사람은 풍요가 오기 전의 험한 시기를 먼저 지나야 합니다. 시간표가 늦어지면 그 기간은 더 길어집니다."],
    [[I("couple_walk"), I("bus_window"), I("hands_cup")],
     [I("park_bench"), b(UH, 68), I("stairs_apartment")],
     [I("sunrise_river"), I("empty_chair_window"), I("window_morning")]],
    [P("58~62세", s="올해 55세의 3~7년 뒤", line=1, at=0.45, sync=False)], SRC_KOS + " · " + SRC_AGE, pause_after={"2": 0.5}))

# ───────── 5장 네 가지 경우 ─────────
sc.append(CH(HOLD(FX("four", "term", {"kicker": "일론 머스크의 말 × 나의 선택", "title": "네 가지 경우", "bar": "맞다 · 틀리다 / 모았다 · 안 모았다", "keep": 4,
    "rows": [{"who": "맞다 · 모았다", "text": "덜 쓴 것이 조금 아쉽다"},
             {"who": "맞다 · 안 모았다", "text": "험한 전환기를 저축 없이", "red": True},
             {"who": "틀리다 · 모았다", "text": "준비한 만큼 버틴다"},
             {"who": "틀리다 · 안 모았다", "text": "노후 생활비가 없다", "red": True}]},
    ["그래서 경우를 넷으로 나눠 보겠습니다. 일론 머스크가 맞고 내가 모았다면, 그동안 덜 쓴 것이 조금 아쉬울 뿐입니다.",
     "일론 머스크가 맞고 내가 안 모았다면, 일론 머스크가 험하다고 한 전환기를 저축 없이 지나야 합니다.",
     "일론 머스크가 틀리고 내가 모았다면, 준비한 만큼은 버팁니다.",
     "일론 머스크가 틀리고 내가 안 모았다면, 노후 생활비를 댈 방법이 없습니다."],
    SRC_MS, "[5장] 네 가지 경우", at=[("일론 머스크가 맞고 내가 모았", 0), ("일론 머스크가 맞고 내가 안", 1), ("일론 머스크가 틀리고 내가 모았", 2), ("일론 머스크가 틀리고 내가 안", 3)])), "네 가지 경우"))
sc.append(SS("[5장] 돌이킬 수 없는 칸",
    ["모은 사람은 일론 머스크가 맞아도 틀려도 크게 잃지 않습니다. 위험한 두 칸은 모두 모으지 않은 쪽에 있습니다.",
     "그럼 일론 머스크는 왜 이렇게 말할 수 있었을까요? 일론 머스크는 같은 방송에서 이런 말도 했습니다."],
    [[b(RB, 32), b(UH, 112)],
     [b(BU, 100), b(RB, 100)]],
    [], SRC_MS, pause_after={"1": 0.4}))
if not NO_SOT:
    sc.append(SOT("optimist", "일론 머스크", "2026.1.6 Moonshots", SRC_MS, "[5장] 실제 영상④ 낙관하다 틀리는 편이"))
sc.append(SS("[5장] [콜백] 그에게는 맞는 말",
    ["재산이 938조 원인 일론 머스크에게는 맞는 말입니다. 예측이 틀려도 일론 머스크의 노후는 달라지지 않기 때문입니다."],
    [[b(UH, 44), b(RB, 40)]],
    [], SRC_NW))
sc.append(HOLD(FX("pay", "vs2", {"kicker": "일론 머스크 · 발언 전후", "title": "발언 전후의 숫자", "y0": 340, "hl_style": "pop", "items": [
        {"k": "추정 재산 · 2026년 1월", "big": "7,000억", "unit": "달러 · 약 938조 원", "bs": 88},
        {"k": "테슬라 보상안 · 2025년 11월", "big": "최대 1조", "unit": "달러 · 약 1,340조 원", "bs": 88, "color": "red"}]},
    ["발언 당시 일론 머스크의 추정 재산은 7,000억 달러였습니다.",
     "그리고 그 두 달 전, 테슬라 주주총회는 성과 조건이 붙은 최대 1조 달러, 약 1,340조 원 규모의 보상안을 승인했습니다."],
    SRC_NW + " · " + SRC_PAY + " · " + SRC_FX, "[5장] 재산과 보상안", hl=[("7,000억 달러", 0), ("최대 1조 달러", 1)])))
sc.append(SS("[5장] 전문가 7명",
    ["비즈니스 인사이더는 이 발언 뒤 재무 전문가와 AI 전문가 7명에게 의견을 물었습니다. 7명 모두, 그래도 노후 자금은 모아야 한다고 답했습니다.",
     "일론 머스크도 같은 방송에서, 자신이 모든 답을 알고 있는 것은 아니라고 말했습니다."],
    [[I("meeting_hall"), I("vault_door"), I("mega_factory")],
     [b(OP, 52), b(RB, 68)]],
    [P("7명 모두", s="\"그래도 모아야 한다\" · 비즈니스 인사이더", line=0, at=0.6, sync=False)], "비즈니스 인사이더 2026-01(재무·AI 전문가 7명 의견) · " + SRC_MS))
sc.append(SS("[5장] 틀리면 안 되는 돈",
    ["일론 머스크가 틀렸다는 뜻이 아닙니다. 일론 머스크는 예측이 빗나가도 잃을 것이 적은 자리에서 말했다는 뜻입니다.",
     "시청자의 노후 자금은 사정이 다릅니다. 낙관하다 틀리면, 다시 벌 시간이 없는 돈입니다."],
    [[b(UH, 84), b(RB, 108), b(HP, 36)],
     [I("savings_box"), I("envelope_table")]],
    [], SRC_PAY, pause_after={"1": 0.6}))

# ───────── 마무리 ─────────
sc.append(CH(SS("[마무리] [북엔드] [콜백] 모으지 마세요",
    ["은퇴를 위해 돈을 쌓아 두는 걱정은 하지 말라는 말. 처음 들은 이 말로 돌아가 보겠습니다.",
     "일론 머스크의 말이 틀렸다고 단정할 수는 없습니다. 밸류노트도 일론 머스크의 말이 맞기를 바랍니다.",
     "다만 일론 머스크는 그 말에 조건을 붙였고, 전환기는 험할 것이라고 했고, 96년 전의 닮은 예언은 절반만 맞았습니다."],
    [[b(RA, 72), b(UH, 100)],
     [b(RA, 86), b(BU, 46)],
     [b(BU, 84), b(UH, 48)]],
    [], SRC_MS, pause_after={"0": 0.6, "1": 0.4, "2": 0.6}), "그래서 지금"))
sc.append(SS("[마무리] 오늘 확인할 두 가지",
    ["오늘 확인하실 것은 두 가지입니다. 하나는 국민연금공단에서 볼 수 있는 내 예상 수령액입니다.",
     "다른 하나는 직장을 떠난 뒤 연금이 나오기까지 비는 햇수입니다. 지금 모으는 돈은 그 햇수를 버티는 돈입니다."],
    [[I("desk_clock"), I("bills_table")],
     [I("elder_sweep"), I("two_cups_veranda")]],
    [], SRC_AGE, pause_after={"1": 0.5}))
sc.append(SS("[마무리] 틀려도 괜찮게",
    ["그래서 밸류노트의 결론은 이렇습니다. 일론 머스크가 맞기를 바라면서, 틀려도 괜찮게 준비한다."],
    [[b(UH, 108), b(UH, 92)]],
    [], SRC_MS, pause_after={"0": 0.9}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})
for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)
HAS = lambda n: os.path.exists(LIB + n + ".mp4")
CLIP_DUR.update({RA: 120, RB: 120, BU: 110, OP: 120, UH: 120, IN: 75, HP: 60, MB: 120, MA: 120})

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
TITLE = "일론 머스크 \"노후 자금 걱정 마세요, 10~20년 뒤엔 의미 없습니다\" | 믿어도 되는지 끝까지 따져 봤다"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261226-musk-retire",
 "scheduled_at": "2026-12-26T12:30:00+09:00", "manual": True, "qa_rev": 2,
 "opening": "실제 영상형: 일론 머스크 '은퇴를 위해 돈을 쌓아 두는 걱정은 하지 마세요. 의미 없을 겁니다'(Moonshots 2026-01-06) → 추정 재산 938조 원 → 지금 모으는 사람은 헛수고인가 → 약속 셋(바로 뒤의 한 문장 · 96년 전 닮은 예언 · 맞아도 틀려도 손해 보지 않는 방법)",
 "hook_type": "가장 센 실제 영상 한마디 → 말한 사람의 재산 → 시청자의 돈으로 질문 → 약속 셋",
 "endscreen_target": "L261223-china-ev", "endscreen_also": "L261225-ai-10x",
 "title": TITLE,
 "doc_title": "일론 머스크의 노후 발언과 1930년의 예언",
 "title_en": "Elon Musk says don't worry about saving for retirement. We checked whether you can believe it",
 "description_head": "\"10년, 20년 뒤 은퇴를 위해 돈을 쌓아 두는 걱정은 하지 마세요. 의미 없을 겁니다.\" 일론 머스크가 2026년 1월 6일 공개된 Moonshots 팟캐스트에서 한 말입니다. 노후 자금, 정말 모으지 않아도 될까요?\n이 영상은 그 말 바로 뒤에 붙은 조건(\"우리가 말한 것 중 하나라도 사실이라면\")과 같은 방송에서 나온 경고(\"전환기는 험할 것\")를 실제 영상으로 확인합니다. 96년 전 존 메이너드 케인스가 한 닮은 예언(100년 뒤 생활 수준 4~8배, 주 15시간 노동)이 어떻게 됐는지, 한국의 은퇴 나이(평균 53세)와 국민연금(평균 월 약 70만 원), 부부 적정 생활비(월 298만 원)를 놓고 일론 머스크의 말이 맞을 때와 틀릴 때를 네 가지 경우로 나눠 봅니다.\n일론 머스크의 전망이 맞는지 틀리는지는 판단하지 않습니다. 특정 금융 상품이나 종목의 매수·매도 권유가 아닙니다.",
 "description_en": "Elon Musk said on the Moonshots podcast (Jan 6, 2026) that saving for retirement won't matter in 10 or 20 years. We look at the condition he attached right after, his warning in the same episode that the transition will be bumpy, Keynes's 1930 prediction of a 15-hour week, and what the numbers look like for a 55-year-old in Korea. Not investment advice.",
 "pinned_comment": "일론 머스크의 말, 믿고 덜 모으시겠습니까, 그래도 모으시겠습니까? 댓글로 알려 주세요.\n더 보기 👉 www.valuenote.co.kr\n\n※ 실제 영상: Moonshots 팟캐스트 220회(2026-01-06, 피터 디아만디스·데이브 블런딘·일론 머스크). 숫자는 포천·비즈니스 인사이더, 케인스 1930년 글과 전미경제연구소 논문, NPR, 국가데이터처 2026년 5월 고령층 부가조사, 보건복지부·국민연금공단·국민연금연구원 기준, 환율은 2026-12-18 기준. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["바로 뒤에 붙인 한 문장", "96년 전 닮은 예언의 결과", "맞아도 틀려도 손해 보지 않는 방법"],
 "hook_hide": ["케인스", "주 15시간", "298만"],
 "visual_review": {"photos_viewed": "2026-12-24 18:40~19:40 KST — 생성 사진 61장을 모음 시트 5장으로 직접 확인. 글자·얼굴·액자 사진이 생긴 9장(bankbook_table·savings_hands·coin_jar·calendar_desk·headline_phones·elder_guard·tax_office·london_1930·garden_veg)은 다시 생성해 교체, transfer_phone은 뺌. 실제 방송 화면 8개 클립도 4초 간격 시트로 화면 속 인물 확인", "line_map": "2026-12-24: 모든 장면 화면을 문장별로 직접 지정(CUTS), 자동 채움 없음", "ai_person_ok": []},
 "viewer_question": "세계 1위 부자가 노후 자금 걱정은 하지 말라고 했는데, 믿고 안 모아도 되나",
 "tags": ["일론 머스크", "노후 자금", "노후 준비", "은퇴", "연금저축", "국민연금", "보편적 고소득", "AI 일자리", "케인스", "주 15시간", "테슬라", "옵티머스", "노후 생활비", "은퇴 준비"],
 "search_keywords": ["일론 머스크 노후", "노후 자금 얼마", "머스크 은퇴 저축", "보편적 고소득", "국민연금 평균 수령액"],
 "sources": ["Moonshots 팟캐스트 220회 2026-01-06 · 포천 2026-01-12 · 비즈니스 인사이더·패스트컴퍼니·기즈모도 2026-01 · 테슬라 주주총회 2025-11-06",
             "케인스 「손주 세대의 경제적 가능성」 1930 · 전미경제연구소 논문 21713 · NPR 2015-08-13 · 국가데이터처 2026-08-05 · 보건복지부 2026-05 · 국민연금공단 · 국민연금연구원"],
 "format_note": "2026-12-24 대표 17:49 '구독자 적은데 터진 채널(새벽두시반 모 가댓 편 34만) 방식을 계속 시도' → 18:16 모 가댓 안은 너무 비슷·모호 → 18:18 머스크 노후 안 '이걸로 하자, 기획안 디테일하게 하고 렌더링, 원음·맥락 싹 다 점검'",
 "orig_mode": "sot_test", "orig_mode_note": "실제 영상+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb": {"photo": "mr_thumb_musk.jpg", "focus_x": 0.6, "l1": "노후 자금", "l2": "의미 없습니다", "pos": "left"},
 "thumb_note": "3안은 drafts/L261226-musk-retire_thumbs.py(실제 인터뷰 화면): A '일론 머스크의 말 / 노후 자금 / 의미 없습니다' · B '세계 1위 부자의 말 / 은퇴 저축, / 걱정 마세요' · C '일론 머스크의 노후 조언 / 그 말, / 믿어도 될까?' — '모으지 마세요'는 실제 발언과 달라 쓰지 않음",
 "scenes": sc,
})
if os.environ.get('DRAFT_SPEC') == '1': spec["draft"] = True
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'lines', sum(len(s['lines']) for s in sc), 'sot_sec', sot, 'total_min', round((narr / 6.1 + 0.6*sum(len(s['lines']) for s in sc) + sot) / 60, 1), 'pending', len(PENDING))
print(sorted(x for x in PENDING if not x.startswith(('il_L261226x','mr_','globe_'))))
