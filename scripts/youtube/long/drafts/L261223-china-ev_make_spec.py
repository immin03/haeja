import json, os, re, subprocess
# 중국 전기차 — 이제 싸서가 아니라 좋아서 팔린다 (2026-12-20 대표 10:03 '기획안 만들고 렌더링도 진행해 · 풍부한 사진과 영상으로 중국차가 얼마나 대단한지')
# 기획: 프로젝트 문서 claude/youtube/drafts/P261223-china-ev-plan.md · yt_plans P261223-china-ev
# 원칙: 실제 영상(공식 발표·홍보 필름·보도) 위주 · 숫자는 보도·협회 집계 그대로 · 중국차 우위는 판매·기능 사실로만 · 매수·매도 판단 없음 · 국내 방송 화면 금지
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261223-china-ev'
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
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261223-china-ev_sots.json')))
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
TAG = 'L261223c'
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
SRC_MXS = "CarNewsChina 2026-02-13·05-13(ECC·China EV DataTracker 집계)"
SRC_MXF = "마에스트로 공식 영상(2025) · 화웨이 발표"
SRC_HIMA = "Automotive Manufacturing Solutions 2026 · 화웨이 하모니 연합 발표"
SRC_HQ = "Just Auto 2026-11-18(로이터 인용) · 신화통신"
SRC_ZK = "CnEVPost 2026-12-08 · The EV Report(지커 발표) · CarNewsChina 2026-12-16"
SRC_BYD = "BYD 슈퍼 e-플랫폼 발표 2025-03 · CGTN"
SRC_U8 = "BYD 양왕 발표(2023) · 공식 시연 영상"
SRC_XM = "샤오미 발표 2025-06 · 로이터"
SRC_FAR = "Fully Charged 팟캐스트 2024-10(포춘·패스트컴퍼니 인용)"
SRC_TSC = "중국승용차협회(CPCA) · CnEVPost 2026-12-02·12-08 · CarNewsChina 2026-11-09"
SRC_TSY = "CPCA · AA 2026-12-02 · 로이터 2026-12-02"
SRC_EU1 = "T&E 분석 2026-07(유럽연합 순수 전기차)"
SRC_EU2 = "SCMP(서유럽 18개국 2026년 2분기) · 닛케이 아시아 2026-06"
SRC_EU3 = "T&E 2026-07 · Global Sources 2026-08 · 피치 레이팅스"
SRC_HU = "Electrive·Electrek 2026-12-03(헝가리 총리 발표)"
SRC_SHIP = "CGTN 2026-05-31(BYD 수송선)"
SRC_KR = "한국수입자동차협회(KAIDA) · Just Auto 2026-10 · 헤럴드경제 2026-07-03 · 아시아경제 2026-09-03 · 코리아타임스 2026-04-30"
SRC_MUSK = "테슬라 2023년 4분기 실적 발표 2024-01-24"
SRC_BRK = "로이터·포춘 2025-09-22(버크셔 해서웨이 에너지 분기 보고서) · 비즈니스 인사이더 추정 · 2008년 버크셔 연차 보고서"
SRC_MUN = "데일리저널 주주총회 2023-02-15(CNBC 중계·보도)"
SRC_EV25 = "BYD·테슬라 2025년 판매 발표(Electrek 2026-01-02 · 신화통신 2026-01-03)"
SRC_EV26 = "클린테크니카 집계(2026년 1~5월, Voronoi 인용)"
SRC_M11 = "블룸버그 TV 2011-10(Betty Liu 인터뷰)"
SRC_B09 = "버크셔 해서웨이 주주총회 2009-05-02(CNBC 워렌 버핏 아카이브)"
SRC_FX = "환율 2026-12-18 기준(1달러 약 1,340원 · 1위안 약 200원 · 1유로 약 1,570원)"

sc = []

# ───────── 콜드 오픈 — 워렌 버핏의 선택 → 중국차 시연 (2026-12-21 대표: 투자 채널이니 '왜 워렌 버핏은 테슬라가 아닌 BYD를 택했나'로) ─────────
sc.append(S([],
    ["이달 초 세상을 떠난 워렌 버핏. 그의 버크셔 해서웨이는 2008년, 중국 전기차 회사 BYD의 주식 2억 2,500만 주를 사들였습니다. 투자금은 2억 3,200만 달러, 지금 환율로 약 3,100억 원이었습니다.",
     "그리고 17년 동안 이 주식을 보유하며 투자금의 약 30배를 벌어들인 것으로 추정됩니다. 같은 기간, 버크셔는 테슬라에는 투자하지 않았습니다.",
     "워렌 버핏은 왜 테슬라가 아닌 BYD를 택했을까요?"],
    [P("약 30배", s="버크셔 해서웨이 BYD 투자 · 비즈니스 인사이더 추정", line=1, at=0.45, sync=False)],
    SRC_BRK + " · " + SRC_FX, "[훅] 버핏의 선택", pause_after={"2": 0.6}))
sc.append(S([],
    ["답은 지금 중국 도로 위에 있습니다. 화웨이 시험 영상 속 이 차는 시속 120킬로미터로 달리다 앞바퀴가 터져도 차선을 지키고, 영하 37도 눈길에서도 미끄러지지 않습니다.",
     "이 차를 만든 회사는 스마트폰을 만드는 그 화웨이입니다. 그리고 올해 중국에서 마이바흐보다 더 많이 판매됐습니다."],
    [P("마이바흐보다 많이", s="70만 위안(약 1억 4천만 원) 이상 세단 · 2026년 1~4월", line=1, at=0.55, sync=False)],
    SRC_MXF + " · " + SRC_MXS, "[훅] 마에스트로 시연", pause_after={"1": 0.4}))
sc.append(S([],
    ["BYD의 시연 영상에서 이 SUV는 물에 빠지면 30분 동안 물 위에 떠서 움직입니다.",
     "BYD 발표에 따르면 이 충전기는 5분 만에 400킬로미터를 달릴 전기를 충전합니다."],
    [P("5분 · 400킬로미터", s="BYD 1,000킬로와트 충전", line=1, at=0.3, sync=False)],
    SRC_U8 + " · " + SRC_BYD, "[훅] 물·충전"))
sc.append(S([],
    ["이번 달 중국에서 이 차들을 직접 보고 가장 놀란 점은, 중국차가 이제 싸기만 해서가 아니라 좋아서 팔린다는 것이었습니다.",
     "오늘은 워렌 버핏이 BYD를 고른 이유부터, 마이바흐를 이긴 화웨이, 관세로도 막지 못하는 유럽, 그리고 한국 수입차 1위의 정체까지 영상으로 직접 보여 드리겠습니다."],
    [], SRC_EU1, "[훅] [약속] 좋아서 팔린다", pause_after={"0": 0.5}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 0장 워렌 버핏이 고른 BYD ─────────
sc.append(CH(S([],
    ["BYD를 버크셔에 소개한 사람은 찰리 멍거였습니다. 멍거는 투자자 리루의 소개로 창업자 왕촨푸를 만났고, 그를 천재이자 일 중독자라고 평가했습니다."],
    [], SRC_BRK + " · " + SRC_MUN, "[0장] 멍거와 왕촨푸"), "워렌 버핏이 고른 BYD"))
if "buffett09" in SOTS:
    sc.append(S([], ["BYD 주식을 산 이듬해인 2009년 버크셔 주주총회에서 BYD 질문이 나오자, 버핏은 마이크를 멍거에게 넘기며 이렇게 말했습니다."], [], SRC_B09, "[0장] 버핏 예고"))
    sc.append(SOT("buffett09", "워렌 버핏", "2009 버크셔 해서웨이 주주총회 · 음성 (화면은 BYD 행사의 멍거)", SRC_B09, "[0장] 실제 음성 버핏 2009"))
sc.append(S([],
    ["멍거는 그 자리에서 BYD는 검증되지 않은 투기가 아니라, 그야말로 기적이라고 말했습니다.",
     "당시 BYD 주가는 한 주에 1달러 남짓, 우리 돈 약 1,300원이었고, 전체 투자금은 약 3,100억 원이었습니다. 2022년 6월, 이 지분의 가치는 90억 달러, 약 12조 원까지 불어났습니다."],
    [P("90억 달러", s="버크셔 BYD 지분 가치 · 2022년 6월 · 약 12조 원", line=1, at=0.6, sync=False)],
    SRC_B09 + " · " + SRC_BRK + " · " + SRC_FX, "[0장] 그야말로 기적"))
sc.append(S([],
    ["버크셔는 2022년 8월부터 나눠서 팔기 시작해, 2025년 3월 말까지 지분을 모두 정리했습니다.",
     "비즈니스 인사이더는 버크셔가 이 투자로 약 70억 달러, 우리 돈 약 9조 4천억 원을 번 것으로 추정했습니다. 투자금의 약 30배입니다."],
    [P("약 70억 달러", s="버크셔 BYD 투자 수익 추정 · 약 9조 4천억 원", line=1, at=0.35, sync=False)],
    SRC_BRK + " · " + SRC_FX, "[0장] 30배"))
if "musk11" in SOTS:
    sc.append(S([], ["그 사이 2011년, 블룸버그 앵커가 BYD를 테슬라의 경쟁자로 꼽자 일론 머스크는 웃음부터 터뜨렸습니다."], [], SRC_M11, "[0장] 머스크의 웃음 예고"))
    sc.append(SOT("musk11", "일론 머스크", "테슬라 CEO · 2011년 블룸버그 TV 인터뷰", SRC_M11, "[0장] 실제 음성 머스크 2011"))
    sc.append(S([], ["머스크는 이어 BYD의 차가 그리 매력적이지 않고, 기술도 강하지 않다고 덧붙였습니다."], [], SRC_M11, "[0장] 기술도 약하다"))
if "munger" in SOTS:
    sc.append(S([], ["12년 뒤인 2023년 2월, 멍거는 데일리저널 주주총회에서 버크셔에서 BYD만큼 좋은 투자를 도운 적은 없었다고 말했습니다.",
                     "왜 테슬라가 아니라 BYD냐는 질문에는, 지난해 테슬라는 중국에서 가격을 두 번 내렸고 BYD는 오히려 올렸다며 이렇게 답했습니다."], [], SRC_MUN, "[0장] 멍거 예고"))
    sc.append(SOT("munger", "찰리 멍거", "버크셔 해서웨이 부회장 · 2023.2.15 데일리저널 주주총회", SRC_MUN, "[0장] 실제 음성 멍거"))
else:
    sc.append(S([],
        ["멍거는 2023년 2월 데일리저널 주주총회에서 이렇게 말했습니다. 버크셔에서 BYD만큼 좋은 일을 해 본 적이 없다.",
         "중국에서 BYD는 테슬라보다 한참 앞서 있고, 거의 우스울 정도라는 겁니다."],
        [quote(["중국에서 BYD는", "테슬라보다 한참 앞서 있습니다.", "거의 우스울 정도입니다."], "찰리 멍거 · 2023년 2월 데일리저널 주주총회", line=1, at=0.1)],
        SRC_MUN, "[0장] 멍거 인용", pause_after={"1": 1.6}))
sc.append(S([],
    ["일론 머스크에 대해서는 재능이 매우 뛰어나지만 특이한 사람이라, 테슬라 주식은 사지도 공매도하지도 않는다고 했습니다."],
    [], SRC_MUN, "[0장] 머스크는 사지 않는다"))
sc.append(HOLD(FX("byd", "vs2", {"kicker": "순수 전기차 연간 판매 · 2025년", "title": "BYD, 처음으로 테슬라를 앞서다", "y0": 330, "hl_style": "fill", "items": [
        {"k": "BYD", "big": "226만 대", "unit": "28% 증가", "color": "red", "bs": 96},
        {"k": "테슬라", "big": "163만 6천 대", "unit": "9% 감소", "bs": 80}]},
    ["멍거의 평가는 숫자로 확인됐습니다. 2025년 BYD는 순수 전기차 226만 대를 판매해,",
     "163만 6천 대에 그친 테슬라를 처음으로 연간 판매에서 앞질렀습니다. 해외 판매도 처음으로 100만 대를 넘었습니다."],
    SRC_EV25, "[0장] 2025년 역전", hl=[("226만", 0), ("163만", 1), ("앞질렀", 0)])))
sc.append(S([],
    ["올해 1월부터 5월까지 플러그인 하이브리드를 포함한 BYD의 전기차 판매는 124만 9천 대로, 테슬라 59만 6천 대의 두 배를 넘었습니다.",
     "중국 안에서는 가격 경쟁으로 BYD의 판매도 줄었지만, 해외 판매가 빠르게 늘며 그 공백을 메우고 있습니다.",
     "그렇다면 BYD를 비롯한 중국차는 실제로 얼마나 좋아졌을까요. 최고급 세단부터 보겠습니다."],
    [P("2배 이상", s="BYD 124만 9천 대 vs 테슬라 59만 6천 대 · 2026년 1~5월", line=0, at=0.55, sync=False)],
    SRC_EV26, "[R0] 두 배 · 최고급부터", pause_after={"2": 0.5}))

# ───────── 1장 마이바흐를 이긴 화웨이 ─────────
sc.append(CH(S([],
    ["마에스트로 S800은 화웨이와 중국 자동차 회사 JAC가 함께 만든 대형 세단입니다.",
     "길이는 5미터 48센티미터, 가격은 70만 8천 위안, 우리 돈 약 1억 4천만 원부터 시작합니다."],
    [P("70만 8천 위안~", s="약 1억 4천만 원", line=1, at=0.45, sync=False)],
    SRC_MXF, "[1장] 마에스트로 소개"), "마이바흐를 이긴 화웨이"))
sc.append(HOLD(FX("lux", "race", {"kicker": "중국 70만 위안(약 1억 4천만 원) 이상 세단 판매 · 2026년 1~4월", "title": "최고급 세단 1위", "fixmax": True, "step": 2.4, "fmt": "{k}대", "fx": 1, "x0": 560, "y0": 330, "bh": 150,
    "colors": {"마에스트로 S800": "rgb(255,77,109)", "마이바흐 S클래스": "rgb(225,225,228)", "BMW 7시리즈": "rgb(225,225,228)"},
    "frames": [{"label": "", "vals": {"마에스트로 S800": 0, "마이바흐 S클래스": 0, "BMW 7시리즈": 0}},
               {"label": "", "vals": {"마에스트로 S800": 5465, "마이바흐 S클래스": 3012, "BMW 7시리즈": 2976}}]},
    ["올해 1월부터 4월까지 중국에서 70만 위안이 넘는 세단 가운데 마에스트로 S800이 5,465대로 1위였습니다.",
     "마이바흐 S클래스는 3,012대, BMW 7시리즈는 2,976대였습니다.",
     "작년 12월에는 한 달 동안 4,376대가 판매돼, 2위와 3위를 합친 것보다 많았습니다."],
    SRC_MXS, "[1장] 판매 1위")))
sc.append(S([],
    ["무엇이 다를까요. 공식 영상에서는 마이바흐 S680과 나란히 같은 길을 달리게 하고, 급하게 차선을 바꿀 때 차체가 얼마나 덜 흔들리는지 비교합니다.",
     "깨진 유리 조각과 물웅덩이를 밟고 지나가는 장면도 마이바흐와 나란히 보여 줍니다. 비교 상대를 처음부터 마이바흐로 잡은 겁니다."],
    [], SRC_MXF, "[1장] 마이바흐와 나란히"))
sc.append(S([],
    ["주차장에 들어가면 운전자가 내린 뒤에도 차가 스스로 빈자리를 찾아 들어갑니다.",
     "좁은 통로에서 마주 오는 차를 피하고, 길을 건너는 사람에게 먼저 길을 내줍니다.",
     "충전소에 서면 로봇 팔이 나와 충전구에 직접 플러그를 꽂습니다. 운전자가 할 일은 차에서 내리는 것 정도만 남았습니다."],
    [], SRC_MXF, "[1장] 스스로 주차·충전"))
sc.append(S([],
    ["화웨이는 이 차를 직접 만들지 않습니다. 운전 보조, 화면, 소프트웨어 같은 차의 두뇌를 만들고, 공장은 자동차 회사가 맡습니다.",
     "화웨이와 손잡은 브랜드는 아이토, 럭시드, 스텔라토, 마에스트로까지 여럿이고, 이 브랜드들이 올해 내놓는 차는 17종이 넘습니다."],
    [P("17종+", s="화웨이 하모니 연합 2026년 모델", line=1, at=0.6, sync=False)],
    SRC_HIMA, "[1장] 차의 두뇌"))
sc.append(S([],
    ["그런데 이런 차를 민간 회사만 만드는 게 아닙니다. 중국 국가 행사에 쓰는 차도 완전히 달라졌습니다."],
    [], SRC_HQ, "[R1] 국영 회사도", pause_after={"0": 0.5}))

# ───────── 2장 국가 의전차의 변신, 훙치 ─────────
sc.append(CH(S([],
    ["훙치는 1958년에 나온 중국 첫 국산 승용차 브랜드입니다. 이름은 붉은 깃발이라는 뜻이고, 지금도 국가 행사의 의전차로 쓰입니다.",
     "그 훙치의 대형 세단 궈야에는 세계에서 처음으로 양산차에 들어간, 움직이는 OLED 화면이 있습니다.",
     "14.2인치 화면이 필요할 때는 옆으로 미끄러져 나와 넓게 펼쳐지고, 필요 없을 때는 대시보드 안으로 말려 들어갑니다. 종이처럼 휘는 화면을 자동차 안에서 매일 움직이게 만든 겁니다.",
     "화면은 250그램이 채 안 될 만큼 가볍고, 20만 번을 움직여도 견디도록 시험을 거쳤습니다. 만든 곳도 중국 디스플레이 회사 비전옥스입니다."],
    [], SRC_HQ + " · 비전옥스 발표 · OLED-Info 2024-09", "[2장] 훙치와 궈야"), "국가 의전차의 변신"))
sc.append(S([],
    ["훙치는 이제 이 기술을 앞세워 유럽 시장에 진출하고 있습니다. 지난 11월에는 이탈리아에서 전기 SUV를 3만 2,900유로, 우리 돈 약 5,200만 원부터 판매하기 시작했습니다.",
     "훙치 해외 사업 책임자는 '유럽에서, 유럽을 위해'라는 구호를 내걸고, 유럽 현지 공장을 세우는 방법을 찾고 있다고 말했습니다."],
    [P("3만 2,900유로~", s="약 5,200만 원 · 훙치 EHS4 · 이탈리아 2026.11", line=0, at=0.6, sync=False)],
    SRC_HQ, "[2장] 유럽으로"))
sc.append(S([],
    ["최고급 차만 이런 게 아닙니다. 보통 사람이 사는 차들도 같은 속도로 좋아지고 있습니다."],
    [], SRC_ZK, "[R2] 보통 사람의 차까지", pause_after={"0": 0.5}))

# ───────── 3장 가운데가 더 무섭다 ─────────
sc.append(CH(S([],
    ["지리그룹의 지커는 2021년 10월 첫 차를 고객에게 인도했습니다. 그리고 이번 달, 누적 인도 대수 100만 대를 돌파했습니다.",
     "올해 1월부터 11월까지의 판매는 35만 3,766대로 작년보다 82.5% 늘었고, 그중 11만 대 이상이 해외에서 판매됐습니다."],
    [P("100만 대", s="지커 누적 인도 · 5년 2개월", line=0, at=0.75, sync=False),
     P("82.5% 증가", s="2026년 1~11월 35만 3,766대", line=1, at=0.35, sync=False)],
    SRC_ZK, "[3장] 지커 100만 대"), "보통 사람의 차까지"))
sc.append(S([],
    ["대형 SUV 지커 9X는 스웨덴 예테보리에서 디자인해 유럽에 내놓았고, 중형 SUV 7X는 호주에서 고급 중형 SUV 1위를 10개월 연속 지켰습니다."],
    [], SRC_ZK, "[3장] 9X·7X"))
sc.append(S([],
    ["BYD는 충전 시간을 주유 시간 수준으로 줄였습니다. 1,000킬로와트 충전기로 5분 만에 400킬로미터를 달릴 전기를 충전합니다.",
     "커피 한 잔을 주문해 받는 사이에 충전이 끝나는 수준입니다."],
    [P("1,000킬로와트", s="BYD 메가와트 충전 · 5분에 400킬로미터", line=0, at=0.45, sync=False)],
    SRC_BYD, "[3장] BYD 5분 충전"))
sc.append(S([],
    ["BYD는 고급 브랜드도 따로 키웁니다. 양왕의 SUV U8은 바퀴 네 개에 모터를 하나씩 달았습니다.",
     "덕분에 제자리에서 탱크처럼 한 바퀴를 회전하고, 물에 빠지면 30분 동안 떠서 시속 3킬로미터로 이동합니다."],
    [P("30분", s="양왕 U8 · 물 위에서 버티는 시간", line=1, at=0.6, sync=False)],
    SRC_U8, "[3장] 양왕 U8"))
sc.append(S([],
    ["스마트폰 회사 샤오미는 첫 SUV YU7을 공개하고 18시간 만에 주문 24만 대를 받았습니다.",
     "미국 포드의 짐 팔리 최고경영자는 샤오미의 첫 차 SU7을 상하이에서 시카고로 들여와 6개월 동안 직접 운전한 뒤, 돌려주고 싶지 않다고 말했습니다."],
    [quote(["돌려주고 싶지 않습니다."], "짐 팔리 · 포드 최고경영자 · 2024년 10월", line=1, at=0.85)],
    SRC_XM + " · " + SRC_FAR, "[3장] 샤오미·짐 팔리", pause_after={"1": 1.8}))
sc.append(S([],
    ["화웨이의 운전 보조는 라이다 4개와 센서 30여 개로 도심 교차로와 좁은 골목을 스스로 지나갑니다."],
    [], "화웨이 ADS 4 발표(2025) · 아이토 M9 공식 사양(2025)", "[3장] 화웨이 운전 보조"))
sc.append(S([],
    ["왜 이렇게 빨리 좋아졌을까요. 컨설팅 회사 알릭스파트너스에 따르면 중국 전기차 회사는 새 차 하나를 평균 20개월 만에 내놓습니다. 기존 자동차 회사의 절반입니다.",
     "새 차가 두 배 빨리 나오니 최신 배터리와 화면, 운전 보조가 그만큼 빨리 차에 들어갑니다. 중국 안의 가격 경쟁이 워낙 치열해, 여기서 살아남은 차들이 해외로 나갑니다."],
    [P("20개월", s="중국 전기차 회사 신차 개발 기간 · 기존 회사의 절반", line=0, at=0.55, sync=False)],
    "알릭스파트너스 글로벌 자동차 전망 2024·2025", "[3장] 왜 빨리 좋아졌나"))
sc.append(S([],
    ["이런 차를 매일 보는 중국 소비자에게, 테슬라는 어떻게 보였을까요."],
    [], SRC_TSC, "[R3] 테슬라는", pause_after={"0": 0.5}))

# ───────── 4장 테슬라가 홈에서 밀렸다 ─────────
sc.append(CH(S([],
    ["2024년 1월, 일론 머스크는 실적 발표에서 중국 자동차 회사들을 두고 이렇게 경고했습니다."],
    [], SRC_MUSK, "[4장] 머스크 예언"), "테슬라가 홈에서 밀렸다"))
sc.append(SOT("musk", "일론 머스크", "테슬라 최고경영자 · 2024.1.24 실적 발표(CNBC 방송)", SRC_MUSK + " · CNBC", "[4장] 실제 음성 머스크"))
sc.append(S([],
    ["그리고 2년 뒤인 올해 10월, 테슬라가 중국에서 판매한 차는 8,817대에 그쳤습니다. 2022년 7월 이후 가장 적은 숫자입니다."],
    [P("8,817대", s="테슬라 2026년 10월 중국 내수 판매", line=0, at=0.35, sync=False, color="red")],
    SRC_TSC, "[4장] 테슬라 8,817대", pause_after={"0": 0.5}))
sc.append(S([],
    ["테슬라 상하이 공장은 한 해 95만 대 이상을 생산할 수 있는, 테슬라에서 가장 큰 수출 기지입니다.",
     "11월 중국 판매는 5만 4,591대로 다시 늘었지만, 작년 11월보다 25% 줄어 6개월 연속 감소했습니다."],
    [P("6개월 연속", s="테슬라 중국 내수 전년 대비 감소", line=1, at=0.7, sync=False, color="red")],
    SRC_TSC, "[4장] 상하이 공장"))
sc.append(HOLD(FX("tsla", "vs2", {"kicker": "테슬라 상하이 공장 · 2026년 1~10월", "title": "줄어든 내수, 늘어난 수출", "y0": 330, "hl_style": "pop", "items": [
        {"k": "중국 내수", "big": "38만 9,905", "unit": "대 · 15% 감소", "color": "red", "bs": 100},
        {"k": "해외 수출", "big": "42만 984", "unit": "대 · 2배 넘게 증가", "bs": 100}]},
    ["반면 공장 가동은 오히려 늘었습니다. 1월부터 10월까지 중국 내수는 15% 줄어든 38만 9,905대였지만,",
     "상하이에서 해외로 보낸 차는 두 배 넘게 늘어 42만 984대였습니다.",
     "1월부터 11월까지 상하이 공장 출고는 89만 6,618대로, 이미 작년 한 해 전체를 넘었습니다."],
    SRC_TSY, "[4장] 내수 vs 수출", hl=[("38만", 0), ("42만", 1)])))
sc.append(S([],
    ["중국 소비자는 테슬라를 덜 사고, 테슬라는 중국에서 만든 차를 해외로 돌리고 있다는 뜻입니다. 여기까지만 보면 테슬라는 수출로 잘 버티는 것처럼 보입니다.",
     "그런데 상하이에서 만든 테슬라, 그리고 중국 브랜드의 차들이 함께 향한 큰 시장이 유럽입니다. 유럽에서 벌어진 일을 보면, 중국차가 얼마나 강해졌는지 더 분명해집니다."],
    [], SRC_TSY, "[가짜 결말] 해외로", pause_after={"0": 0.5, "1": 0.5}))

# ───────── 5장 관세가 안 통하는 이유 ─────────
sc.append(CH(S([],
    ["BYD는 자기 전용 자동차 운반선을 띄웁니다. 지난 5월에는 한 번에 7천 대가 넘는 차를 싣고 유럽으로 떠났습니다.",
     "유럽연합은 2024년, 중국에서 만든 전기차에 최고 35%의 추가 관세를 매겼습니다."],
    [P("7,000대+", s="BYD 운반선 한 번에 유럽행 · 2026.5", line=0, at=0.65, sync=False)],
    SRC_SHIP + " · " + SRC_EU1, "[5장] 운반선과 관세"), "관세가 안 통하는 이유"))
sc.append(HOLD(FX("eu", "vs2", {"kicker": "유럽 전기차 시장 · T&E·SCMP", "title": "관세 뒤에 일어난 일", "y0": 330, "hl_style": "spot", "items": [
        {"k": "중국에서 만든 전기차 비중", "big": "22%→17%", "unit": "유럽연합 순수 전기차 중", "bs": 96, "sub": "2024년 → 2026년 1분기"},
        {"k": "중국 브랜드 점유율", "big": "5.7%→10.7%", "unit": "서유럽 신차 중", "color": "red", "bs": 96, "sub": "2025년 2분기 → 2026년 2분기"}]},
    ["효과는 있었습니다. 유럽연합에서 팔린 순수 전기차 가운데 중국에서 만든 차의 비중은 2024년 22%에서 올해 1분기 17%로 줄었습니다.",
     "그런데 중국 브랜드는 오히려 커졌습니다. 서유럽 18개 나라 신차 가운데 중국 브랜드 점유율은 1년 사이 5.7%에서 10.7%로 거의 두 배가 됐고, 닛케이 집계로는 5월에 처음으로 일본 브랜드 판매를 넘었습니다."],
    SRC_EU1 + " · " + SRC_EU2, "[5장] 줄었는데 커졌다", hl=[("22%에서", 0), ("5.7%에서", 1)])))
sc.append(S([],
    ["줄어든 건 테슬라, BMW, 볼보처럼 중국 공장에서 만들어 유럽으로 보내던 서양 회사들이었습니다. 이들은 생산을 유럽으로 옮겼습니다.",
     "중국 회사들은 관세가 붙지 않는 플러그인 하이브리드를 늘리고, 유럽연합을 떠나 이 관세가 없는 영국에 집중했습니다. 중국차 유럽 판매의 4분의 1이 영국에서 나옵니다."],
    [], SRC_EU1 + " · Schmidt Automotive Research", "[5장] 우회로"))
sc.append(S([],
    ["결정적인 건 가격과 상품성입니다. 유럽 환경 단체 T&E 분석으로는 관세를 내고도 중국 브랜드 순수 전기차가 유럽 브랜드보다 평균 21% 쌉니다.",
     "올해 1월부터 5월까지 유럽에 나온 중국 브랜드 전기차 모델은 120개가 넘어, 유럽 브랜드의 약 100개보다 많았습니다.",
     "싼 차는 관세로 막을 수 있습니다. 하지만 더 싸면서 더 좋은 차는, 관세를 붙여도 팔립니다."],
    [P("21% 더 싸다", s="관세를 낸 뒤 · 중국 브랜드 vs 유럽 브랜드", line=0, at=0.55, sync=False, color="red"),
     P("120개 vs 100개", s="유럽에 나온 전기차 모델 수 · 2026년 1~5월", line=1, at=0.4, sync=False)],
    SRC_EU3, "[5장] 관세를 내고도", pause_after={"2": 0.6}))
sc.append(S([],
    ["유럽도 가만히 있지는 않습니다. BYD가 헝가리에 지은 첫 유럽 공장은 가동이 2027년으로 다시 밀렸고, 헝가리 당국은 법적 요건을 다시 심사하고 있습니다.",
     "그럼 한국은 어떨까요. 한국에서 가장 많이 팔리는 수입차를 보면 답이 나옵니다."],
    [], SRC_HU, "[R5] 헝가리 공장 · 한국은", pause_after={"1": 0.5}))

# ───────── 6장 한국 수입차 1위의 정체 ─────────
sc.append(CH(S([],
    ["올해 1월부터 9월까지 한국에서 가장 많이 팔린 수입차 브랜드는 테슬라였습니다. 8만 9,148대, 수입차 3대 중 1대입니다.",
     "같은 집계로 상반기에는 모델 Y 한 차종이 BMW 브랜드 전체보다 많이 팔렸습니다."],
    [P("8만 9,148대", s="테슬라 · 2026년 1~9월 한국 수입차 1위", line=0, at=0.6, sync=False)],
    SRC_KR, "[6장] 테슬라 1위"), "한국 수입차 1위의 정체"))
sc.append(S([],
    ["그런데 한국에 들어오는 테슬라 모델 Y와 모델 3는 대부분 앞에서 본 그 상하이 공장에서 옵니다. 올해 4월 코리아타임스 분석으로는 한국에서 새로 등록되는 전기차 3대 중 1대가 중국에서 만든 차였습니다.",
     "한국수입자동차협회 집계로 8월에는 수입차 판매의 45%를 테슬라와 BYD 두 회사가 차지했습니다.",
     "한국 도로에서도 중국에서 만든 전기차는 이미 흔한 차가 됐습니다. 현대차와 기아가 국내에서 상대하는 경쟁자는, 이제 독일차만이 아닙니다."],
    [P("3대 중 1대", s="한국 신규 전기차 중 중국산", line=0, at=0.75, sync=False, color="red")],
    SRC_KR, "[6장] [콜백] 상하이산"))

# ───────── 마무리 (2026-12-21 14:51 대표: '중국차 절대 무시할 수 없다 → 버핏·멍거처럼 중국의 기회를 탐색하고 알아야 → 더 알고 싶은 콘텐츠 알려 달라'로 끝) ─────────
sc.append(CH(S([],
    ["투자자라면 앞으로 지켜볼 숫자가 있습니다. 매달 초 나오는 테슬라의 중국 내수와 수출, 유럽에서 중국 브랜드의 점유율, 그리고 BYD 헝가리 공장이 언제 가동을 시작하는지입니다.",
     "BYD, 지리, 샤오미는 홍콩 증시에 상장돼 있습니다. 테슬라 주주라면 중국 내수를, 현대차와 기아 주주라면 국내 수입 전기차 점유율을 함께 보면 흐름이 보입니다."],
    [], SRC_TSC + " · " + SRC_HU, "[마무리] 지켜볼 숫자", pause_after={"0": 0.4, "1": 0.6}), "그래서 지금"))
sc.append(S([],
    ["중국차, 이제 절대 무시할 수 없습니다. 유럽의 관세도, 테슬라의 안방도 넘어서고 있습니다.",
     "18년 전 BYD에 투자해 천문학적인 수익을 올린 워렌 버핏과 찰리 멍거처럼, 중국에 대해서도 기회를 끊임없이 탐색하고 알아야 합니다.",
     "중국에 대해 더 알고 싶은 콘텐츠가 있으면 댓글로 알려 주세요."],
    [], SRC_BRK + " · " + SRC_EU2, "[마무리] [북엔드] [콜백] 무시할 수 없다", pause_after={"0": 0.5, "1": 0.6, "2": 0.8}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})
for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)

b = lambda n, t: (n, t)
O = lambda s: s
CROP["cev_byd_flash_live"] = "crop=360:300:0:150,"
CROP["cev_byd_ship"] = "crop=iw*0.62:ih*0.62:iw*0.38:0,"   # CGTN 영어 자막(왼쪽 아래) 잘라냄
CROP["cev_munger_byd"] = "crop=iw*0.76:ih*0.76:iw*0.12:0,"   # CNBC 아래 자막띠 잘라냄
CROP["cev2_buffett_ev_cnbc"] = "crop=iw*0.62:ih*0.62:iw*0.2:0,"   # 혼자 나오는 버핏 화면에서 CNBC 아래 자막띠 잘라냄
CROP["cev2_musk_laugh_byd"] = "crop=iw*0.84:ih*0.84:iw*0.08:0,"   # 블룸버그 아래 주가 띠 잘라냄
CROP["cev2_hq_slide"] = "crop=iw*0.9:ih*0.9:iw*0.05:ih*0.05,"   # OLED-Info 화면 가장자리 정리
CROP["cev_u8_float2"] = "crop=iw*0.8:ih*0.8:0:ih*0.2,"   # 오른쪽 위 채널 로고 잘라냄
HAS = lambda n: os.path.exists(LIB + n + ".mp4")
HASP = lambda n: os.path.exists(LIB + n)
U8F = "cev_u8_float2" if HAS("cev_u8_float2") else ("cev_u8_float3" if HAS("cev_u8_float3") else None)
FAR = "cev_farley2" if HAS("cev_farley2") else None
CUTS = {
 "[훅] 버핏의 선택": [[b("cev2_buffett_ev_cnbc", 80), O("commons_bydship_3.jpg"), O("commons_iaa25byd_2.jpg")],
                [O("commons_buffett_gates_1.jpg"), b("cev2_musk_laugh_byd", 100)],
                [O("commons_gigashanghai_1.jpg"), b("cev_byd_flash2", 54)]],
 "[훅] 마에스트로 시연": [[b("cev_mx_film", 42), b("cev_mx_film_b", 24)],
                  [b("cev_mx_film", 84), O("commons_maybachs_3.jpg")]],
 "[훅] 물·충전": [[b(U8F, 46) if U8F else O("commons_yangwangu8_2.jpg")],
              [b("cev_byd_flash3", 66), b("cev_byd_flash2", 0)]],
 "[훅] [약속] 좋아서 팔린다": [[O("commons_autoshanghai25_1.jpg"), b("cev_mx_pres", 72)],
                       [b("cev_zk_9x", 2), b("cev_byd_ship", 0), O("commons_bydseal_2.jpg")]],
 "[0장] 멍거와 왕촨푸": [[b("cev_munger_byd", 60), O("commons_wangchuanfu_1.jpg")]],
 "[0장] 버핏 예고": [[b("cev2_buffett_ev_cnbc", 86), O("commons_berkshirehq_1.jpg")]],
 "[0장] 그야말로 기적": [[O("commons_wangchuanfu_5.jpg"), b("cev2_musk_laugh_byd", 30)],
                  [O("commons_bydship_1.jpg"), b("cev2_buffett_ev_cnbc", 94)]],
 "[0장] 머스크의 웃음 예고": [[b("cev2_musk_laugh_byd", 0)]],
 "[0장] 기술도 약하다": [[b("cev2_musk_laugh_byd", 50), O("commons_byddolphin_1.jpg")]],
 "[0장] 30배": [[O("commons_bydship_4.jpg"), O("commons_byddealer_3.jpg")],
             [O("commons_wangchuanfu_2.jpg"), O("commons_wangchuanfu_3.jpg")]],
 "[0장] 멍거 예고": [[b("cev_munger_byd", 13), O("commons_iaa25byd_3.jpg")],
                [O("commons_model3hl_4.jpg"), O("commons_wangchuanfu_4.jpg")]],
 "[0장] 머스크는 사지 않는다": [[O("commons_musk_2.jpg"), b("cev_munger_byd", 45)]],
 "[R0] 두 배 · 최고급부터": [[O("commons_bydship_2.jpg"), b("cev_byd_flash2", 42)],
                      [b("cev_byd_ship", 30)],
                      [b("cev_mx_launch", 42), O("commons_maybachs_2.jpg")]],
 "[4장] 머스크 예언": [[O("commons_gigashanghai_2.jpg"), b("cev2_musk_laugh_byd", 84)]],
 "[4장] 테슬라 8,817대": [[O("commons_teslash_1.jpg") if HASP("commons_teslash_1.jpg") else O("commons_teslastore_3.jpg"), b("vshanghai_31043", 0)]],
 "[1장] 마에스트로 소개": [[b("cev_mx_launch", 0), b("cev_mx_film", 6)],
                   [b("cev_mx_pres_b", 10), b("cev_mx_film", 18)]],
 "[1장] 마이바흐와 나란히": [[b("cev_mx_film_b", 60), O("commons_maybachs_1.jpg")],
                    [b("cev_mx_film_b", 30), O("commons_maybachs_5.jpg")]],
 "[1장] 스스로 주차·충전": [[b("cev_mx_pres", 48), b("cev_mx_film_b", 18)],
                    [b("cev_mx_pres", 102), b("cev_mx_pres_b", 15)],
                    [b("cev_mx_pres_b", 30)]],
 "[1장] 차의 두뇌": [[b("cev_mx_pres", 0), b("cev_mx_pres_b", 52)],
               [b("cev_mx_pres", 6), b("cev_mx_launch", 114), b("cev_mx_pres_b", 70)]],
 "[R1] 국영 회사도": [[b("cev_hq_guoya", 0), b("cev_hq_guoya_b", 24)]],
 "[2장] 훙치와 궈야": [[b("cev_hq_guoya", 30), b("cev_hq_guoya_b", 0)],
                [O("commons_hongqil5_2.jpg"), b("cev_hq_guoya_b", 102)],
                [b("cev2_hq_slide", 7), b("cev_hq_guoya", 63)],
                [b("cev2_hq_slide", 18), O("commons_hongqih9_2.jpg")]],
 "[2장] 유럽으로": [[b("cev_hq_guoya", 96), b("cev_hq_guoya_b", 42)],
               [b("cev_hq_guoya", 108), b("cev_hq_guoya_b", 66)]],
 "[R2] 보통 사람의 차까지": [[O("commons_bydseal_3.jpg"), O("commons_xpengg6_2.jpg")]],
 "[3장] 지커 100만 대": [[b("cev_zk_9x_eu", 6), O("commons_zeekrcar_2.jpg")],
                   [O("commons_zeekr009_4.jpg"), b("cev_zk_9x_eu", 12)]],
 "[3장] 9X·7X": [[b("cev_zk_9x", 6), b("cev_zk_9x_eu", 36), O("commons_zeekrcar_3.jpg")]],
 "[3장] BYD 5분 충전": [[b("cev_byd_flash2", 12), b("cev_byd_flash3", 36)],
                   [b("cev_byd_flash3", 90), b("cev_byd_flash2", 60)]],
 "[3장] 양왕 U8": [[O("commons_yangwangu8_1.jpg"), O("commons_yangwangu8_4.jpg")],
              [b("cev_u8_tank", 0), b(U8F, 53) if U8F else O("commons_yangwangu8_5.jpg")]],
 "[3장] 샤오미·짐 팔리": [[b("cev_xm_yu7", 48), O("commons_xiaomiyu7_2.jpg")],
                   [O("commons_xiaomiyu7_3.jpg"), O("commons_xiaomiyu7_4.jpg")]],
 "[3장] 화웨이 운전 보조": [[b("cev_hw_ads", 0), b("cev_mx_film_b", 84)]],
 "[3장] 왜 빨리 좋아졌나": [[b("cev_mx_pres_b", 55), b("cev_byd_flash2", 30)],
                     [O("commons_xpengg6_4.jpg"), O("commons_leapc10_3.jpg")]],
 "[R3] 테슬라는": [[b("vshanghai_31061", 8) if False else O("commons_model3hl_1.jpg")]],
 "[4장] 상하이 공장": [[O("commons_teslash_3.jpg"), b("vshanghai_31061", 0)],
                [b("vshanghai_30983", 0), O("commons_gigashanghai_3.jpg"), O("commons_model3hl_5.jpg")]],
 "[가짜 결말] 해외로": [[b("cev_byd_ship", 42), O("commons_model3hl_3.jpg")],
                  [b("cev_byd_ship", 18), O("commons_bydhan_5.jpg")]],
 "[5장] 운반선과 관세": [[b("cev_byd_ship", 6), b("cev_byd_ship_de", 12), b("cev_byd_ship", 54)],
                  [b("cev_byd_ship_de", 6), O("commons_bydhan_3.jpg")]],
 "[5장] 우회로": [[b("cev_byd_ship_de", 18), O("commons_bydhan_1.jpg")],
             [O("commons_bydseal_1.jpg"), O("commons_byddealer_5.jpg"), O("commons_lil9_2.jpg")]],
 "[5장] 관세를 내고도": [[O("commons_byddealer_2.jpg"), O("commons_xpengg6_3.jpg")],
                  [O("commons_leapc10_1.jpg"), O("commons_bydhan_2.jpg"), O("commons_zeekr009_2.jpg")],
                  [O("commons_xiaomiyu7_1.jpg"), O("commons_bydseal_4.jpg")]],
 "[R5] 헝가리 공장 · 한국은": [[b("cev_byd_ship", 60), O("commons_byddealer_4.jpg"), O("commons_byddealer_1.jpg")],
                       [O("commons_teheranro_1.jpg"), O("commons_teheranro_3.jpg")]],
 "[6장] 테슬라 1위": [[O("commons_modelyjun_2.jpg"), O("commons_modelyjun_4.jpg")],
                [O("commons_modelyjun_5.jpg")]],
 "[6장] [콜백] 상하이산": [[O("commons_gigashanghai_4.jpg"), O("commons_modelyjun_1.jpg"), O("commons_modelyjun_3.jpg")],
                     [O("commons_bydseal_5.jpg"), O("commons_model3hl_2.jpg")],
                     [O("commons_hyundaihq_1.jpg"), O("commons_hyundaitucson_2.jpg")]],
 "[마무리] [북엔드] [콜백] 무시할 수 없다": [[b("cev_mx_film", 96), O("commons_iaa25byd_4.jpg"), O("commons_gigashanghai_5.jpg")],
                              [b("cev2_buffett_ev_cnbc", 100), b("cev_munger_byd", 80), O("commons_iaa25byd_1.jpg")],
                              [b("cev_xm_yu7", 90), b("cev_mx_film", 114)]],
 "[마무리] 지켜볼 숫자": [[b("vshanghai_31089", 0), O("commons_iaa25byd_5.jpg")],
                  [O("commons_bydhan_4.jpg"), O("commons_xiaomiyu7_5.jpg"), O("commons_teheranro_4.jpg")]],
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

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261216-ai-swarm.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'design', 'synthetic_media'] if k in base}
spec["music"] = dict(base["music"], bed=['social/music/own/bed_business_a.mp3@0', 'social/music/own/bed_business_b.mp3@0'],
                     note="인트로는 늘 쓰는 곡, 본편은 기업 분석 편 무게(자체 제작 business a→b) — 2026-11-17 대표 '기업 분석 편엔 음모론 음악이 무겁다'")
TITLE = "워렌 버핏은 왜 테슬라가 아닌 BYD를 택했나 | 30배 수익 낸 중국차, 세상을 집어삼키고 있다"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261223-china-ev",
 "scheduled_at": "2026-12-22T17:30:00+09:00", "manual": True, "qa_rev": 3,
 "voice_rebuy_ok": "2026-12-21 14:51 대표: 사진·영상 새로, 원음, 226만 대 한 줄, 마무리 문구 교체 / 11:00 대표 피드백: 숫자 읽기(3대·모델 3) 교정, 문어체로 다듬기, BYD 화면, 버핏·BYD 각도로 재구성, 위안·달러 원화 병기 — 원고 대폭 수정",
 "opening": "장면형: 마에스트로 S800 공식 시험 영상(시속 120킬로미터 펑크·영하 37도 눈길) → '화웨이가 만든 차' → 마이바흐보다 많이 팔림 → 양왕 U8 물 위·BYD 5분 충전·샤오미 24만 대 → 머스크 2024년 예언 인용 → 테슬라 10월 중국 8,817대 → 대표 현지 체험 1인칭 + 약속(직접 보여 주기·관세·한국 1위)",
 "hook_type": "투자 질문(워렌 버핏 30배 · 왜 테슬라 아닌 BYD) → 실제 시연 영상 연타 + 1인칭 현지 체험",
 "endscreen_target": "L261216-ai-swarm", "endscreen_also": "L261211-ai-debt-chain",
 "title": TITLE,
 "doc_title": "워렌 버핏이 고른 BYD, 좋아서 팔리는 중국차",
 "title_en": "Why Warren Buffett chose BYD over Tesla: a 30x return, and Chinese EVs that sell because they are better",
 "description_head": "이달 1일 세상을 떠난 워렌 버핏. 2008년 그의 버크셔 해서웨이는 BYD 주식 2억 2,500만 주를 2억 3,200만 달러(약 3,100억 원)에 샀고, 2025년 3월 말까지 모두 팔아 약 70억 달러(약 9조 4천억 원), 투자금의 약 30배를 번 것으로 추정됩니다(비즈니스 인사이더). 2011년 일론 머스크는 BYD를 두고 '그 회사 차 보셨어요?'라며 웃었지만, 찰리 멍거는 2023년 '중국에서 BYD는 테슬라보다 한참 앞서 있다'고 말했고, 2025년 BYD는 순수 전기차 226만 대로 테슬라(163만 6천 대)를 처음 앞질렀습니다.\n화웨이가 만든 마에스트로 S800은 올해 1~4월 중국 70만 위안(약 1억 4천만 원) 이상 세단 판매 1위로 마이바흐 S클래스를 앞섰고, 지커는 누적 100만 대, BYD는 5분 충전 400킬로미터를 내놓았습니다. 그 사이 테슬라의 중국 내수는 6개월 연속 줄었고, 유럽의 중국 브랜드 점유율은 관세에도 1년 만에 5.7%에서 10.7%로 올랐습니다.\n\n※ 환율은 2026년 12월 18일 기준(1달러 약 1,340원 · 1위안 약 200원 · 1유로 약 1,570원)입니다. 판매 숫자는 CPCA·KAIDA·T&E·SCMP 등 집계, 차량 기능은 제조사 공식 영상·발표 기준입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "In 2008 Berkshire Hathaway bought 225 million BYD shares for $232 million and, by the time it fully exited in March 2025, made an estimated $7 billion, about 30 times its money. Charlie Munger said BYD was 'so much ahead of Tesla in China, it's almost ridiculous', and in 2025 BYD outsold Tesla in pure EVs for the first time. We show why with official footage: Huawei's Maextro outselling the Maybach, Zeekr, BYD's five-minute charging, Tesla's shrinking China sales and Chinese brands doubling their European share despite tariffs. Not investment advice.",
 "pinned_comment": "중국에 대해 더 알고 싶은 콘텐츠가 있으면 댓글로 알려 주세요. 다음 영상으로 만들겠습니다.\n더 보기 👉 www.valuenote.co.kr\n\n※ 원음: 워렌 버핏 2009 버크셔 주총(CNBC 아카이브), 일론 머스크 2011 블룸버그 TV, 찰리 멍거 2023 데일리저널 주총(CNBC), 머스크 2024 테슬라 실적 발표. 화면: 마에스트로·지커·샤오미·훙치·BYD 공식 영상. 판매 숫자는 CPCA·KAIDA 등 집계 기준, 환율은 2026-12-18 기준. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["워렌 버핏이 BYD를 고른 이유", "중국차가 어디까지 왔는지 영상으로 직접", "한국 수입차 1위의 정체"],
 "hook_hide": ["훙치", "지커", "헝가리"],
 "visual_review": {"photos_viewed": "2026-12-20: 실제 영상(cev_*) 프레임 시트와 위키미디어 공용 사진 모음 시트 직접 확인 — 불타는 차 사진(hyundaihq_3)·차대번호 사진(hyundaiulsan_2)은 뺌", "line_map": "2026-12-20: 모든 장면 화면을 문장별로 직접 지정(CUTS), 자동 채움 없음", "ai_person_ok": []},
 "viewer_question": "워렌 버핏은 왜 테슬라가 아닌 BYD를 택했고, 중국차는 왜 관세로도 못 막나",
 "tags": ["워렌 버핏", "BYD", "버크셔 해서웨이", "찰리 멍거", "중국 전기차", "테슬라 중국", "테슬라 주가", "BYD 주가", "화웨이", "마에스트로 S800", "지커", "중국차", "유럽 관세", "양왕 U8"],
 "search_keywords": ["워렌 버핏 BYD", "BYD 테슬라", "중국 전기차", "버핏 BYD 수익", "테슬라 중국 판매"],
 "sources": ["CPCA·CnEVPost·CarNewsChina 2026-11~12 · KAIDA·헤럴드경제·아시아경제", "T&E 2026-07 · SCMP · 닛케이 · Electrive 2026-12-03 · 각 제조사 공식 영상"],
 "format_note": "2026-12-20 대표(중국 현지) 09:58 지커·훙치·마에스트로가 너무 대단하다 → 10:01 영상은 직접 못 주니 웹에서 최대한 수집, 주제 하나로 → 10:03 포인트는 풍부한 사진·영상, 중국차가 얼마나 좋은지 적나라하게, 기획+렌더",
 "orig_mode": "sot_test", "orig_mode_note": "실제 영상은 소리 없이 화면으로만. 인용은 따옴표 카드(머스크·짐 팔리).",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb": {"photo": "commons_buffett_2_wide.jpg", "focus_x": 0.6, "l1": "워렌 버핏은 왜", "l2": "테슬라 대신 BYD였나", "pos": "left"},
 "thumb_note": "3안: A 버핏 '워렌 버핏은 왜 테슬라 대신 BYD였나' · B BYD 운반선 '무서운 중국차, 세상을 지배하고 있다' · C 멍거 인용 (2026-12-21 대표)",
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', len(PENDING), sorted(PENDING)[:80])
