import json, os, re, subprocess
# AI 빚의 사슬 — 39조 원 공사(엔스케일 모나크)가 멈춘 날. 공사장 한 곳의 돈의 흐름을 PF 비유로 끝까지 (2026-12-11 대표 09:30~09:55)
# 기획: 프로젝트 문서 claude/youtube/drafts/P261211-ai-debt-chain-plan.md
# 원칙: 따옴표는 실제 발언만 · '터진다' 단정 금지(엔스케일 2027년 1분기 재개 계획) · 일론 머스크 의도 단정 금지 · 실제 영상+한국어 자막 · 매수·매도 판단 없음 · 원화는 1달러 1,321원
# 주의: 원고 작성자(Claude)는 앤트로픽이 만든 모델 — 앤트로픽 관련 내용은 보도된 사실만, 평가 없음(설명란 고지)
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261211-ai-debt-chain'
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
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261211-ai-debt-chain_sots.json')))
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

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261211-ai-debt-chain_fx.py ──
TAG = 'L261211d'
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



SRC_MKT = "뉴욕 증시 2026-12-10 종가(연합뉴스·뉴스핌 2026-12-11) · 코스피 2026-12-11 종가(한국거래소) · 뉴욕 증시 2026-12-11 종가(뉴스1·뉴스핌 2026-12-12)"
SRC_WOWK = "WOWK 13 News 2026-12-10(미국 웨스트버지니아 지역 방송)"
SRC_CNBC = "CNBC 2026-12-10(미국) · 엔스케일 공사 중단 보도"
SRC_NS = "엔스케일 2026-12-09 발표 · 이데일리 2026-12-10 · 테크크런치 2026-12-10"
SRC_NV = "엔비디아 분기보고서 2026-12-09(SBS Biz 2026-12-11 인용) · 테크크런치 2026-12-10"
SRC_CW = "머니투데이 2026-10-25(악시오스 2026-10-16 인용)"
SRC_BI = "블룸버그 인텔리전스(SBS Biz 2026-12-11 인용)"
SRC_MUSK = "일론 머스크 엑스 2026-12-10(연합뉴스 2026-12-11)"
SRC_SX = "앤트로픽 상장 신고서 2026-10-26 · 블룸버그 2026-10-29(더구루 인용)"
SRC_META = "한국경제 2026-06-11 · 파이낸셜타임스 2026-08-10(골드만삭스 분석, 한겨레 인용)"
SRC_BIS = "국제결제은행 2026-12-07 분기 보고서(파이낸셜타임스 인용) · 파이낸셜뉴스 2026-11-04"
SRC_KBRA = "KBRA 2027년 전망 보고서(블룸버그 2026-12-08, 연합뉴스 2026-12-09 인용)"
SRC_FED = "연방준비제도 2026-12-09 기자회견(연준 공식 영상)"
N_C = "CNBC"; S_C = "미국 경제 방송 · 2026.12.10"
N_W = "케빈 워시"; S_W = "연방준비제도 의장 · 2026.12.9 기자회견"

NO_SOT = os.environ.get('NO_SOT') == '1'   # 실제 영상이 도착하지 않았을 때: 실제 영상 장면 대신 같은 내용을 해설로 (시안·예비판)
sc = []

# ───────── 훅 ─────────
if not NO_SOT:
    sc.append(SOT("cnbc1", N_C, S_C, SRC_CNBC, "[훅] 실제 영상① 공사 중단"))
sc.append(S([],
    ["삼성전자, SK하이닉스, SOXL을 들고 계신 분이라면 이 뉴스를 지나치기 어려웠을 겁니다. 12월 10일 나스닥이 하루 만에 3% 빠졌고, 12월 11일 코스피는 5.36% 내렸습니다.",
     "나스닥이 빠진 12월 10일, 일론 머스크는 엑스에 이런 글을 올렸습니다. 부채 위기는, 이미 왔다."],
    [quote(["부채 위기는", "이미 왔다"], "일론 머스크 · 2026.12.10 엑스", line=1, at=0.55)],
    SRC_MKT + " · " + SRC_MUSK, "[훅] 새벽의 3%"))
if NO_SOT:
    sc.append(S([],
        ["12월 9일, 앤트로픽에 공급할 초대형 데이터센터를 짓던 회사 엔스케일이 공사를 멈춘다고 밝혔습니다. 돈을 다 구하지 못했다는 이유였습니다."],
        [], SRC_NS, "[훅] 공사 중단(해설)"))
sc.append(S([],
    ["AI 거품이 꺼져서 멈춘 걸까요? 아닙니다. 이 데이터센터를 쓰겠다는 59조 원 규모의 계약은 그대로 있습니다.",
     "멈춘 건 그 계약서로 받으려던 대출입니다. 분양은 끝났는데 PF 대출이 막혀 공사가 멈춘 아파트 현장과 같습니다.",
     "이 영상에서는 이 공사장의 돈의 흐름을 끝까지 따라갑니다. 누가 보증을 미뤘는지, 그리고 이 빚을 마지막에 누가 들고 있는지입니다."],
    [P("59조 원", s="계약은 그대로 · 멈춘 건 대출", line=0, at=0.5, sync=False)],
    "이데일리 2026-12-10(앤트로픽 450억 달러 약정, 1달러 1,321원)", "[훅] 계약은 그대로 · [약속] 돈의 흐름을 끝까지", pause_after={"2": 0.4}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 1장 멈춘 공사장 ─────────
sc.append(CH(S([],
    ["미국 동부 웨스트버지니아주입니다. 영국 회사 엔스케일이 이곳에 모나크 컴퓨트 캠퍼스라는 데이터센터를 짓고 있었습니다.",
     "전력 규모 8기가와트, 완공까지 드는 돈이 최소 300억 달러, 우리 돈 약 39조 원입니다.",
     "12월 9일, 엔스케일은 공사를 단계적으로 줄이고 일시 중단한다고 밝혔습니다. 자금 조달이 아직 끝나지 않았다는 이유였습니다."],
    [P("39조 원", s="완공까지 최소 300억 달러", line=1, at=0.55, sync=False)],
    SRC_NS, "[1장] 현장"), "멈춘 공사장"))
if not NO_SOT:
    sc.append(S([], ["현지 방송에 나온 웨스트버지니아 주지사의 말입니다."], [], SRC_WOWK, "[1장] 주지사 예고"))
    sc.append(SOT("gov", "패트릭 모리시", "웨스트버지니아 주지사 · 2026.12.10 WOWK", SRC_WOWK, "[1장] 실제 영상 주지사"))
sc.append(S([],
    ["손님이 없어서일까요? 정반대입니다. 이 데이터센터는 쓸 회사가 정해져 있었습니다. 인공지능 클로드를 만드는 앤트로픽입니다.",
     "앤트로픽은 1단계에만 6년 동안 450억 달러, 약 59조 원을 쓰기로 약정했습니다. 다만 엔스케일이 제때 짓지 못하면 계약을 취소할 수 있습니다."],
    [P("450억 달러", s="앤트로픽 약정 · 6년 · 약 59조 원", line=1, at=0.3, sync=False)],
    "이데일리 2026-12-10", "[1장] 손님은 있다"))
if not NO_SOT:
    sc.append(S([], ["현지 상원의원도 바로 이 점을 걱정했습니다."], [], SRC_WOWK, "[1장] 상원의원 예고"))
    sc.append(SOT("cap", "셸리 무어 캐피토", "미국 상원의원 · 2026.12.10 WOWK", SRC_WOWK, "[1장] 실제 영상 상원의원"))
sc.append(HOLD(FX("gap", "vs2", {"kicker": "모나크 컴퓨트 캠퍼스 · 1달러 1,321원", "title": "계약서는 있는데, 지을 돈이 없다", "y0": 340, "items": [
        {"k": "쓰겠다는 약정", "big": "59조", "unit": "원", "sub": "앤트로픽 · 6년"},
        {"k": "완공까지 공사비", "big": "39조", "unit": "원", "sub": "최소 300억 달러"},
        {"k": "확보한 자금", "big": "부족", "sub": "공사 일시 중단", "color": "red"}]},
    ["정리하면 이렇습니다. 쓰겠다는 약정이 59조 원, 짓는 데 드는 돈이 최소 39조 원입니다.",
     "손님도 있고 계약서도 있는데, 지을 돈을 빌리지 못한 겁니다."],
    "이데일리 2026-12-10 · 엔스케일 2026-12-09 발표", "[1장] 약정과 공사비", hl=[("59조 원", 0), ("39조 원", 1), ("빌리지", 2)])))
sc.append(S([],
    ["멈춘 곳은 엔스케일만이 아닙니다. 12월 10일 블룸버그에 따르면, 미국 데이터센터 개발업체 로언 디지털 인프라스트럭처도 텍사스주 템플에서 짓던 데이터센터 공사를 멈췄습니다.",
     "이쪽은 돈이 아니라 전기입니다. 텍사스 전력망 운영기관이 데이터센터 사업 18건의 전력망 연결을 미뤘습니다.",
     "두 곳 모두 쓰겠다는 고객은 이미 정해져 있었습니다. 수요가 없어서가 아니라, 돈과 전기가 막힌 겁니다."],
    [P("18건", s="텍사스 · 전력망 연결이 미뤄진 데이터센터 사업", line=1, at=0.45, sync=False)],
    "블룸버그 2026-12-10(매일경제 2026-12-12 · SBS 2026-12-11 인용)", "[1장] 텍사스도 멈췄다"))
sc.append(S([],
    ["엔스케일은 2024년에 세워진 회사입니다. 올해 뉴욕 증시에 상장해 돈을 모을 계획이었지만 내년으로 미뤘습니다.",
     "협력사에 줄 대금을 늦추고, 새로 사람을 뽑는 것도 멈췄습니다.",
     "분양 계약서는 두둑한데 통장은 빈 시행사입니다. 그런 이 회사가 기대던 곳이 한 군데 있었습니다. 어디였을까요."],
    [], "블룸버그 2026-12-10(SBS Biz 2026-12-11 인용) · 위키백과 '엔스케일'(2026-12 확인)", "[R1] 기대던 곳", pause_after={"2": 0.5}))

# ───────── 2장 도장을 미룬 보증인 ─────────
if NO_SOT:
    sc.append(CH(S([],
        ["엔스케일이 기대던 곳은 엔비디아였습니다. 대출을 받을 수 있게 엔비디아가 보증을 서 주는 협상을 해 왔는데, 이 협상이 길어졌습니다."],
        [], SRC_NS, "[2장] 보증 협상(해설)"), "도장을 미룬 보증인"))
else:
    sc.append(CH(S([],
        ["다시 CNBC의 실제 영상입니다."],
        [], SRC_CNBC, "[2장] 다시 CNBC"), "도장을 미룬 보증인"))
    sc.append(SOT("cnbc2", N_C, S_C, SRC_CNBC, "[2장] 실제 영상② 엔비디아 보증"))
sc.append(S([],
    ["칩을 파는 엔비디아가 왜 남의 대출에 보증을 설까요. 그동안 엔비디아는 칩만 판 게 아니었습니다.",
     "데이터센터 회사의 지분을 사고, 대출에 보증을 서고, 안 팔린 물량을 대신 사 주겠다는 약속까지 했습니다. 미국 언론은 이걸 엔비디아 은행이라고 불렀습니다."],
    [P("엔비디아 은행", s="칩도 팔고 보증도 서는 회사", line=1, at=0.75, sync=False)],
    "테크크런치 2026-12-10", "[2장] 엔비디아 은행"))
sc.append(HOLD(FX("bank", "chain", {"kicker": "엔비디아와 코어위브", "title": "한 회사가 맡은 세 자리", "links": False, "dx": 570, "cw": 520, "chh": 250, "ks": 64, "ss": 38, "koff": 52, "soff": 30,
    "nodes": [{"k": "주주", "sub": "지분 약 33억 달러|2대 주주"},
              {"k": "공급자", "sub": "AI 칩을|파는 회사"},
              {"k": "고객", "sub": "안 팔린 용량|63억 달러 구매 약정"}]},
    ["대표적인 곳이 데이터센터 임대 회사 코어위브입니다. 엔비디아는 이 회사의 2대 주주입니다.",
     "동시에 칩을 파는 공급자이고,",
     "코어위브가 팔지 못한 연산 용량을 2032년까지 63억 달러 규모로 사 주기로 한 고객이기도 합니다."],
    SRC_CW, "[2장] 세 자리", at=[("2대 주주", 0), ("공급자", 1), ("63억", 2)])))
sc.append(S([],
    ["그런 엔비디아가 왜 이번에는 도장을 미뤘을까요. 돈이 없어서가 아닙니다.",
     "12월 9일 엔비디아는 분기보고서에 새 위험 요인을 적었습니다. 협력사들이 자금 조달 계획을 미루거나 바꾸고 있고, 그들이 팔지 못한 용량을 엔비디아가 직접 사야 할 수도 있다는 내용입니다.",
     "보증을 설수록 자기 장부가 위험해지는 단계에 온 겁니다.",
     "같은 날 블룸버그 인텔리전스도 이 업계의 전망을 낮췄습니다."],
    [P("새 위험 요인", s="엔비디아 분기보고서 · 12월 9일", line=1, at=0.2, sync=False)],
    SRC_NV + " · " + SRC_BI, "[2장] 새 위험 요인"))
sc.append(HOLD(FX("capex", "vs2", {"kicker": "데이터센터 임대 회사 설비투자 전망 · 2027~2030년", "title": "40% 낮아진 전망", "y0": 340, "items": [
        {"k": "기존 전망", "big": "1조 2,700억", "unit": "달러", "bs": 92},
        {"k": "새 전망", "big": "7,548억", "unit": "달러", "bs": 92, "sub": "약 40% 하향", "color": "red"}]},
    ["기존 전망 1조 2,700억 달러가 7,548억 달러로 내려갔습니다. 약 40%입니다.",
     "데이터센터 임대 회사들이 2027년부터 2030년까지 쓸 것으로 본 설비투자 전망입니다."],
    SRC_BI, "[2장] 전망 40% 하향", hl=[("1조 2,700억", 0), ("7,548억", 1)])))
sc.append(HOLD(FX("pf", "chain", {"kicker": "아파트 PF로 옮기면", "title": "누가 어느 자리에 있나", "dx": 440, "cw": 390, "chh": 250, "ks": 58, "ss": 36, "koff": 52, "soff": 28,
    "nodes": [{"k": "시행사", "sub": "엔스케일|땅과 계획"},
              {"k": "분양 계약", "sub": "앤트로픽|59조 원 약정"},
              {"k": "보증", "sub": "엔비디아|신용보증 지연"},
              {"k": "대출", "sub": "나오지 않음|공사 중단"}]},
    ["아파트 PF에 그대로 옮겨 보겠습니다. 시행사가 엔스케일입니다.",
     "분양 계약이 앤트로픽의 59조 원 약정이고,",
     "시공사가 서 주던 보증이 엔비디아의 신용보증입니다.",
     "보증인이 발을 빼면, 계약서가 아무리 커도 대출은 나오지 않습니다."],
    "이데일리 2026-12-10 · 밸류노트의 해석", "[2장] PF로 옮기면", at=[("시행사가", 0), ("분양 계약이", 1), ("보증이", 2), ("대출은", 3)])))
sc.append(S([],
    ["이 소식에 가장 먼저 입을 연 사람이 맨 처음 보신 일론 머스크입니다. 그런데 그도, 이 판의 선수입니다."],
    [], "", "[R2] [콜백] 이 판의 선수", pause_after={"0": 0.5}))

# ───────── 3장 일론 머스크의 한마디 ─────────
sc.append(CH(S([],
    ["12월 10일, 일론 머스크는 엑스에 이렇게 썼습니다.",
     "현금이 폭포처럼 쏟아지는 메타조차 빚 내기가 어렵다면, 투자 등급도 다른 수입원도 없는 회사에는 희망이 거의 없다."],
    [quote(["메타조차 빚 내기가 어렵다면", "투자 등급도 다른 수입원도 없는 회사에는", "희망이 거의 없다"], "일론 머스크 · 2026.12.10 엑스", line=1, at=0.1)],
    SRC_MUSK, "[3장] 희망이 거의 없다"), "일론 머스크의 한마디"))
sc.append(S([],
    ["제3자의 경고처럼 들립니다. 정말 그럴까요. 일론 머스크의 스페이스X는, 앤트로픽에 연산 자원을 빌려주는 회사입니다.",
     "앤트로픽의 상장 신고서를 보면 두 회사의 계약은 2029년까지 최대 1,205억 달러, 약 159조 원입니다.",
     "스페이스X는 3분기 매출의 약 35%가 고객 한 곳에서 나왔다고 밝혔고, 블룸버그는 그 고객이 앤트로픽이라고 보도했습니다.",
     "엔스케일이 짓지 못하면, 그 물량이 갈 수 있는 곳 가운데 하나가 스페이스X입니다."],
    [P("159조 원", s="스페이스X · 앤트로픽 계약 · 2029년까지 최대", line=1, at=0.55, sync=False)],
    SRC_SX, "[3장] 같은 손님"))
sc.append(S([],
    ["실제로 엑스에서 한 투자자가 물었습니다. 경쟁자라서 유리한 말을 하는 것 아니냐고요. 일론 머스크는, 사실을 말하고 있을 뿐이라고 답했습니다.",
     "어느 쪽이 맞는지는 단정하지 않겠습니다. 다만 두 가지는 사실입니다. 빚으로 짓던 회사가 멈췄고, 현금으로 짓는 회사가 그 손님을 받을 수 있는 자리에 있습니다.",
     "12월 10일 기술주가 줄줄이 빠진 가운데 브로드컴만 2% 가까이 올랐습니다. 실적이 좋았고, 2027 회계연도 AI 반도체 매출 전망을 올렸습니다."],
    [P("빚으로 짓는 쪽", s="현금으로 짓는 쪽", line=1, at=0.55, sync=False)],
    "미디어펜 2026-12-11 · 뉴스핌 2026-12-11(브로드컴 +1.99%)", "[3장] 사실을 말할 뿐"))
sc.append(S([],
    ["여기까지 보면 체력이 약한 회사 몇 곳의 문제로 보입니다. 엔스케일 같은 곳만 조심하면 될 것 같습니다. 정말 그럴까요.",
     "그런데 일론 머스크가 예로 든 회사를 다시 보시죠. 광고로 돈을 가장 잘 버는 회사 가운데 하나, 메타입니다."],
    [], "", "[가짜 결말] 약한 회사만의 문제", pause_after={"0": 0.5, "1": 0.5}))

# ───────── 4장 장부에 없는 빚 ─────────
sc.append(CH(S([],
    ["메타는 미국 루이지애나주에 하이페리온이라는 초대형 데이터센터를 짓고 있습니다.",
     "그런데 이 공사비는 누가 빌렸을까요. 메타가 아닙니다. 사모대출 운용사 블루아울과 따로 회사를 세우고, 그 회사가 273억 달러, 약 36조 원 규모의 채권을 발행했습니다.",
     "메타는 이 데이터센터를 20년 이상 빌려 쓰기로 약정했습니다. 임차료로 사실상 빚을 갚는 구조인데, 이 빚은 메타의 재무제표에 잡히지 않습니다.",
     "메타만이 아닙니다."],
    [P("36조 원", s="메타 장부 밖 · 273억 달러 채권", line=1, at=0.7, sync=False)],
    SRC_META, "[4장] 하이페리온"), "장부에 없는 빚"))
sc.append(HOLD(FX("offbs", "vs2", {"kicker": "빅테크 데이터센터 임차 약정 · 골드만삭스 분석", "title": "장부 밖에 있는 약정", "y0": 340, "items": [
        {"k": "임차 약정 전체", "big": "1조 5천억", "unit": "달러", "bs": 92},
        {"k": "아직 장부 밖", "big": "1조", "unit": "달러", "bs": 92, "sub": "약 1,300조 원", "color": "red"}]},
    ["약 1조 5천억 달러. 빅테크가 데이터센터를 빌려 쓰겠다고 약정한 돈입니다. 파이낸셜타임스가 인용한 골드만삭스 분석입니다.",
     "그 가운데 약 1조 달러, 우리 돈 1,300조 원가량이 아직 재무제표에 잡히지 않았습니다."],
    "파이낸셜타임스 2026-08-10(골드만삭스 분석, 한겨레 인용)", "[4장] 1조 달러", hl=[("1조 5천억", 0), ("1조 달러,", 1)])))
sc.append(S([],
    ["장부에 잡히는 빚도 빠르게 늘었습니다. 국제결제은행에 따르면 올해 빅테크의 장기 채권 발행은 약 1,700억 달러, 2023년의 8배입니다.",
     "빌리려는 회사가 한꺼번에 몰리자, 채권시장은 최고 등급 회사에도 이자를 더 달라고 하기 시작했습니다. 메타는 11월에 150억 달러를 빌리면서 금리를 더 얹어 줬습니다.",
     "앞으로는 더 늘어납니다."],
    [P("8배", s="빅테크 장기 채권 발행 · 2023년 대비", line=0, at=0.8, sync=False)],
    SRC_BIS, "[4장] 채권 8배"))
sc.append(HOLD(FX("kbra", "vs2", {"kicker": "전 세계 AI 관련 빚 발행 전망 · 신용평가사 KBRA", "title": "3년 동안 1조 9천억 달러", "y0": 340, "items": [
        {"k": "2026년", "big": "4,750억", "unit": "달러", "bs": 92},
        {"k": "2027년", "big": "5,500억", "unit": "달러", "bs": 92},
        {"k": "2027~2029년 합계", "big": "1조 9천억", "unit": "달러", "bs": 92, "sub": "약 2,500조 원", "color": "red"}]},
    ["올해 4,750억 달러, 내년 5,500억 달러. 미국 신용평가사 KBRA가 내다본 전 세계 AI 관련 빚 발행 규모입니다.",
     "2027년부터 2029년까지 3년을 합치면 1조 9천억 달러, 우리 돈 약 2,500조 원입니다."],
    SRC_KBRA, "[4장] 3년간 2,500조 원", hl=[("4,750억", 0), ("5,500억", 1), ("1조 9천억", 2)])))
if NO_SOT:
    sc.append(S([],
        ["그리고 12월 9일, 빚의 값을 정하는 곳이 움직였습니다. 미국 연방준비제도가 기준금리를 0.25%포인트 올렸습니다.",
         "케빈 워시 의장은 기자회견에서, 긴축이 투자자의 지나친 위험 감수와 늘어난 차입을 누그러뜨리고, 일부 기업에는 은행의 대출 기준을 높일 수 있다고 설명했습니다."],
        [], SRC_FED, "[4장] 빚의 값(해설)"))
else:
    sc.append(S([],
        ["그리고 12월 9일, 빚의 값을 정하는 곳이 움직였습니다. 미국 연방준비제도 기자회견의 실제 영상입니다."],
        [], SRC_FED, "[4장] 빚의 값"))
    sc.append(SOT("hike", N_W, S_W, SRC_FED, "[4장] 실제 영상③ 0.25%포인트 인상"))
    sc.append(S([],
        ["케빈 워시 의장은 긴축이 어디를 누르는지도 직접 설명했습니다."],
        [], SRC_FED, "[4장] 어디를 누르나"))
    sc.append(SOT("lev", N_W, S_W, SRC_FED, "[4장] 실제 영상④ 차입과 대출 기준"))
sc.append(S([],
    ["과도한 차입을 누르고, 일부 기업에는 대출 기준을 높인다. 빚으로 데이터센터를 짓는 회사들이 정확히 그 자리에 서 있습니다.",
     "아까 본 코어위브는 올해 2분기에 매출의 21.7%를 이자로 냈습니다. 연준 위원들은 내년 말 기준금리가 지금보다 더 높은 4.6%가 될 것으로 내다봤습니다.",
     "가장 약한 회사에서는 공사가 멈췄고, 가장 센 회사는 이자를 더 내기 시작했습니다. 그러면 이 빚은, 지금 누가 들고 있을까요."],
    [P("21.7%", s="코어위브 2분기 · 매출 대비 이자", line=1, at=0.3, sync=False)],
    "머니투데이 2026-10-25(코어위브 2분기 실적) · " + SRC_FED, "[R3] [콜백] 누가 들고 있나", pause_after={"2": 0.5}))

# ───────── 5장 빚을 든 사람들 ─────────
sc.append(CH(S([],
    ["메타 하이페리온 채권 273억 달러를 누가 샀는지는 알려져 있습니다. 세계적인 채권 운용사 핌코가 약 180억 달러, 블랙록이 약 30억 달러를 인수했습니다.",
     "연금과 보험, 퇴직계좌의 돈도 이런 운용사를 거쳐 굴러갑니다. AI 주식을 한 주도 사지 않은 사람도, 이 줄의 끝에 서 있을 수 있다는 뜻입니다."],
    [P("180억 달러", s="핌코 인수 · 하이페리온 채권", line=0, at=0.6, sync=False)],
    "한국경제 2026-06-11", "[5장] 핌코와 블랙록"), "빚을 든 사람들"))
sc.append(S([],
    ["이미 손실도 나고 있습니다. 블룸버그에 따르면 올해 발행된 빅테크 채권의 약 60%가 투자자에게 손실을 안겼습니다.",
     "주식은 떨어지면 그날 바로 보입니다. 하지만 사모대출과 이런 채권은 값이 매일 찍히지 않습니다. 문제가 생겨도 늦게 보입니다."],
    [P("60%", s="올해 발행된 빅테크 채권 중 손실", line=0, at=0.55, sync=False)],
    "블룸버그 2026-12-08(연합뉴스 2026-12-09 인용)", "[5장] 늦게 보인다"))

# ───────── 마무리 빚의 사슬 ─────────
sc.append(CH(HOLD(FX("chain", "chain", {"kicker": "39조 원 공사장의 돈의 흐름", "title": "빚의 사슬", "nodes": [
        {"k": "엔스케일"}, {"k": "엔비디아"}, {"k": "앤트로픽"}, {"k": "빅테크"}, {"k": "운용사·연금"}],
        "step": 1.4, "dx": 350, "cw": 310, "chh": 170},
    ["돈의 흐름을 처음부터 다시 따라가 보겠습니다. 돈이 없어 멈춘 시행사 엔스케일,",
     "도장을 미룬 보증인 엔비디아,",
     "계약을 옮길 수 있는 손님 앤트로픽,",
     "장부 밖에 빚을 쌓은 빅테크,",
     "그리고 그 채권을 들고 있는 운용사와 연금입니다."],
    "", "[마무리] 빚의 사슬", at=[("돈이 없어", 0), ("도장을", 1), ("계약을", 2), ("장부 밖에", 3), ("그리고 그", 4)], at_abs=[3.35, 5.35, 7.35, 10.5, 12.5])), "빚의 사슬"))   # 실제 음성이 추정보다 빨라 한 칸씩 늦게 떴다(12/11 최종본 검수) → 당김
sc.append(S([],
    ["KBRA는 이 구조를 순환 금융이라고 불렀습니다. 여러 회사가 같은 거래처에 얽혀 있어서, 주요 업체 한 곳이 흔들리면 손실이 연쇄적으로 번질 수 있다는 경고입니다."],
    [P("한 곳이 흔들리면", s="손실이 연쇄적으로 번진다 · KBRA", line=0, at=0.5, sync=False)],
    SRC_KBRA, "[마무리] 순환 금융"))
sc.append(S([],
    ["그렇다면 빚폭탄은 이미 터진 걸까요. 아직 아닙니다. 엔스케일은 내년 1분기에 자금 조달을 마치면 공사를 다시 시작하고 속도를 높이겠다고 밝혔습니다. 부지를 판다는 말은 사실이 아니라고도 했습니다. 12월 11일 나스닥은 1.09% 반등했습니다.",
     "앤트로픽의 59조 원 약정도 그대로입니다. AI를 쓰겠다는 수요가 사라진 건 아닙니다.",
     "터진 게 아니라, 사슬의 첫 고리에서 소리가 난 단계입니다."],
    [P("첫 고리", s="터진 게 아니라 소리가 난 단계", line=2, at=0.3, sync=False)],
    "엔스케일 2026-12-09 발표(이데일리 2026-12-10) · CNBC 2026-12-11", "[마무리] 아직 아닙니다"))
sc.append(HOLD(FX("watch", "chain", {"kicker": "앞으로 확인할 것", "title": "세 가지", "links": False, "dx": 570, "cw": 520, "chh": 250, "ks": 64, "ss": 38, "koff": 52, "soff": 30,
    "nodes": [{"k": "엔스케일", "sub": "내년 1분기|자금 조달이 닫히는지"},
              {"k": "엔비디아", "sub": "보증을|다시 서는지"},
              {"k": "앤트로픽", "sub": "계약을 취소하거나|옮기는지"}]},
    ["앞으로 확인할 건 세 가지입니다. 엔스케일의 자금 조달이 내년 1분기에 정말 닫히는지,",
     "엔비디아가 다시 보증을 서는지,",
     "그리고 앤트로픽이 계약을 취소하거나 다른 곳으로 옮기는지입니다."],
    "", "[볼 것] 세 가지", at=[("엔스케일의", 0), ("엔비디아가", 1), ("앤트로픽이", 2)])))
sc.append(S([],
    ["12월 10일 나스닥 3%, 12월 11일 코스피 5% 하락은 AI가 끝났다는 신호가 아닙니다. 빚으로 짓던 쪽의 돈의 흐름이 처음으로 끊겼다는 신호입니다.",
     "내 계좌의 종목이 현금으로 짓는 고객에 걸려 있는지, 빚으로 짓는 고객에 걸려 있는지, 한 번쯤 확인해 볼 때입니다.",
     "맨 처음 본 글에서 일론 머스크는 부채 위기가 이미 왔다고 했습니다. AI발 2,500조 원 금융위기의 시작일까요? 여러분의 생각을 댓글로 남겨 주세요."],
    [], SRC_MKT, "[마무리] [북엔드] [콜백] 새벽의 3%", pause_after={"1": 0.5, "2": 0.8}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)
b = lambda n, t: (n, t)
I = lambda k: G(f"il_L261211d_{k}")
CUTS = {
 "[훅] 새벽의 3%": [[I("phone_dawn"), I("window_trader_dawn"), I("dawn_desk_charts")],
                ["commons_musk_8_wide.jpg", I("post_glow")]],
 "[1장] 텍사스도 멈췄다": [[I("crane_fog"), I("dc_gate_night"), I("glass_atrium")],
                  ["il_L261114t_pylons.png", "il_L261114t_substation.png"],
                  [I("guarantee_table"), "il_L261107m_powerlines_homes.jpeg"]],
 "[1장] 주지사 예고": [[b("ad_wowk_nscale", 63)]],
 "[1장] 상원의원 예고": [[I("site_halted")]],
 "[훅] 계약은 그대로": [[I("servers_blue"), I("contract_thick")],
                 [I("doc_pullback"), I("apt_skeleton")],
                 [I("string_board"), I("pipeline_valve"), I("dominoes")]],
 "[1장] 현장": [[I("river_town"), I("wv_aerial"), I("steel_close")],
            [I("gas_engines"), I("hall_empty")],
            [I("gate_closed"), I("workers_leave"), I("parking_empty")]],
 "[1장] 손님은 있다": [[I("ai_office"), "commons_msftdc_1.jpg", I("rack_delivery")],
               ["il_L261117n_contract_hand.png", I("calendar_wall"), I("crane_close")]],
 "[R1] 기대던 곳": [[I("london_dusk"), I("exchange_rain")],
              [I("invoices"), I("desks_dark")],
              [I("safe_empty"), I("boardroom_wait")]],
 "[2장] 다시 CNBC": [[I("site_one_light")]],
 "[2장] 엔비디아 은행": [["commons_nvidiahq_2.jpg", I("chip_hand")],
                [I("sign_close"), I("vault_servers"), b("aj_jensen_ek_a", 24)]],
 "[2장] 새 위험 요인": [["commons_jensenhuang_4.jpg", I("hourglass")],
                [I("filing_night"), I("racks_idle"), I("gpu_boxes"), b("aj_jensen_ek_b", 30)],
                ["il_L261105k_cin_ledger.jpeg"],
                ["commons_msftdc_2.jpg"]],
 "[R2] [콜백] 이 판의 선수": [["commons_musk_3_wide.jpg", I("stage_silhouette")]],
 "[3장] 희망이 거의 없다": [[I("typing_dark")],
                  ["commons_metahq_2.jpg", I("server_dark_one")]],
 "[3장] 같은 손님": [[I("big_dc_night"), I("hangar_racks")],
              ["il_L261114s_contract_desk.jpeg", I("prospectus_binder")],
              [I("meeting_tense"), I("cash_vault"), "commons_msftdc_3.jpg"],
              [I("two_dc"), I("trucks_racks")]],
 "[3장] 사실을 말할 뿐": [[I("reply_thread"), I("handshake_break"), I("scale_empty")],
                 [I("bridge_gap"), I("ladder_gap"), I("cash_vs_debt")],
                 [I("seoul_dawn"), I("wafer_gold")]],
 "[가짜 결말]": [[I("tap_dry"), I("cliff_edge_site")],
            ["commons_metahq_1.jpg", "commons_msftdc_4.jpg"]],
 "[4장] 하이페리온": [["ad_meta_hyperion_site_a.mp4"],
               [I("farm_dc"), "ad_meta_hyperion_site_b.mp4", I("dc_dusk_cranes")],
               [I("office_lights_night"), I("ledger_fold"), I("iceberg")],
               ["commons_datacenter_4.jpg"]],
 "[4장] 채권 8배": [[I("round_tower"), I("bond_desk"), I("rating_office")],
              [I("coin_meter"), I("treasury_steps"), I("paper_stack_interest")],
              ["commons_constructiondc_2.jpg"]],
 "[4장] 빚의 값": [["commons_eccles_1.jpg", b("ad_fomc1209_dots", 2)]],
 "[4장] 어디를 누르나": [[b("ad_fomc1209_dots", 16)]],
 "[R3] [콜백] 누가 들고 있나": [[I("counter_closed"), I("crane_storm")],
                     [I("server_install"), I("fuse_lit"), b("ad_fomc1209_dots", 28)],
                     [I("warehouse_empty"), I("banker_window")]],
 "[5장] 핌코와 블랙록": [[I("fund_floor"), I("bond_vault"), I("fund_chairs")],
                [I("pension_building"), I("pension_hands"), I("couple_sea")]],
 "[5장] 늦게 보인다": [[I("bond_red"), I("retiree_laptop")],
               [I("cabinet_closed"), I("mail_statements")]],
 "[마무리] 순환 금융": [[I("chain_crack"), I("night_city_wide"), I("chain_links")]],
 "[마무리] 아직 아닙니다": [[I("site_sunrise"), I("workers_return"), I("dc_rows_dawn")],
                 [I("contract_intact"), I("morning_commute")],
                 [I("alarm_light")]],
 "[마무리] [북엔드]": [[I("road_fork"), "commons_datacenter_3.jpg"],
                [I("portfolio_night"), I("cash_building"), I("debt_building")],
                [I("investor_checks"), I("kitchen_papers"), I("sofa_typing")]],
}

if NO_SOT:
    for _k in ("[1장] 주지사 예고", "[1장] 상원의원 예고", "[2장] 다시 CNBC", "[4장] 빚의 값", "[4장] 어디를 누르나"): CUTS.pop(_k)
    CUTS["[훅] 공사 중단(해설)"] = [[I("newsroom"), I("site_halted"), I("crane_fog")]]
    CUTS["[2장] 보증 협상(해설)"] = [[I("site_one_light"), I("guarantee_table"), I("loan_pause_desk")]]
    CUTS["[4장] 빚의 값(해설)"] = [["commons_eccles_1.jpg", I("press_podium")], [I("lever_wall"), I("debt_papers_hand"), I("bank_corridor"), I("dc_gate_night")]]
    CUTS["[R3] [콜백] 누가 들고 있나"][1] = [I("server_install"), I("fuse_lit"), I("coins_fall")]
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
TITLE = "일론 머스크 \"부채 위기, 이미 왔다\" | AI발 2,500조 원 빚, 금융위기 신호가 떴다"
spec.update({
 "id": ID, "company": "", "no_data": True, "series": "", "plan": "P261211-ai-debt-chain",
 "scheduled_at": "2026-12-12T18:00:00+09:00", "manual": True, "qa_rev": 1,
 "opening": "보유자 호명(삼전닉스·SOXL, 새벽 나스닥 -3%) → 일론 머스크 '부채 위기는 이미 왔다' 인용 카드 → CNBC 실제 영상(공사 중단) → 59조 원 계약은 그대로, 멈춘 건 대출(PF 비유) → 돈의 흐름을 끝까지 따라간다",
 "hook_type": "대상 호명 + 권위자 한마디 + 실제 영상 + 통념 뒤집기",
 "endscreen_target": "L261209-ai-jobs", "endscreen_also": "L261208-optimus-hand",
 "title": TITLE,
 "doc_title": "AI 빚의 사슬",
 "title_en": "\"The debt crisis is already here\": a $30 billion AI data center stops, and where the debt chain leads",
 "description_head": "12월 10일 미국 증시가 3% 안팎 급락했고, 12월 11일 코스피는 5.36% 내렸습니다. 방아쇠는 앤트로픽용 데이터센터를 짓던 엔스케일의 공사 중단이었습니다. 일론 머스크는 \"부채 위기는 이미 왔다\"고 썼습니다.\n그런데 이 데이터센터를 쓰겠다는 59조 원 규모의 약정은 그대로입니다. 멈춘 건 그 계약서로 받으려던 대출입니다. 분양은 끝났는데 PF 대출이 막힌 아파트 현장과 같습니다.\n이 공사장 하나의 돈의 흐름을 따라갑니다. 도장을 미룬 보증인 엔비디아, 같은 손님을 둔 스페이스X, 장부 밖에 빚을 둔 빅테크, 그리고 그 채권을 들고 있는 운용사까지. CNBC, 현지 방송, 연방준비제도 기자회견 실제 영상과 함께 봅니다.\n\n※ 해석 구간은 제작진의 의견입니다. 원화 환산은 1달러 1,321원 기준입니다.\n※ 이 영상의 원고 작성에 쓰인 AI(Claude)는 앤트로픽이 만든 모델입니다. 앤트로픽 관련 내용은 공개된 보도만 옮겼고 평가하지 않았습니다.\n※ 일부 장면은 AI로 생성한 이미지입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "On Dec. 10 U.S. stocks fell about 3% after Nscale paused its $30 billion Monarch data center built for Anthropic. Elon Musk wrote that the debt crisis is already here. The $45 billion customer commitment is still there; what stopped was the loan. We follow the money: the guarantor that held back, the rival with the same customer, off-balance-sheet debt at Big Tech, and who holds the bonds. Real footage from CNBC and the Fed press conference with Korean subtitles. Interpretation is ours. The script was written with Claude, made by Anthropic. Not investment advice.",
 "pinned_comment": "AI발 2,500조 원 금융위기의 시작일까요? 여러분의 생각을 남겨 주세요.\n이 사슬에서 가장 먼저 끊어질 고리는 어디라고 보십니까? ① 시행사 엔스케일 ② 보증인 엔비디아 ③ 손님 앤트로픽 ④ 빅테크의 장부 밖 빚 ⑤ 채권을 든 운용사\n더 보기 👉 www.valuenote.co.kr\n\n※ 실제 영상: CNBC 2026.12.10, WOWK 13 News 2026.12.10, 연방준비제도 2026.12.9 기자회견. 해석은 제작진의 의견입니다. 매수·매도 권유가 아닙니다.",
 "hook_promises": ["누가 보증을 미뤘나", "이 빚을 마지막에 누가 들고 있나", "돈의 흐름을 끝까지"],
 "hook_hide": ["엔비디아", "스페이스X", "메타", "핌코", "블랙록", "코어위브"],
 "visual_review": {"photos_viewed": "2026-12-11 10:00~11:00: 새로 만든 il_L261211d 사진 전부와 기존 commons·il 사진을 모음 시트(/tmp/sh/n0~n7, c0~c2)로 직접 확인. 토끼 귀가 달린 방진복(fab_clean)·글자나 숫자가 보이는 사진(stamp_hover·lease_keys·board_blur·trading_red·contract_clause)·행사·방송 로고가 보이는 아모데이 사진·영상은 뺌. AI 인물 사진 없음", "line_map": "2026-12-11 11:00: 시안(10:50, 2초·4초 간격 전체 검수) 뒤 고친 판. 모든 장면 화면을 문장별로 직접 지정(CUTS), 자동 채움 없음. 영상 조각(젠슨 황 팟캐스트 a 24초·b 30초)은 그 인물이 나오는 장면인지 눈으로 확인", "ai_person_ok": []},
 "viewer_question": "39조 원 공사는 왜 멈췄고, AI에 쌓인 빚은 마지막에 누가 들고 있나",
 "tags": ["AI 버블", "AI 데이터센터", "엔스케일", "일론 머스크", "엔비디아", "앤트로픽", "부채 위기", "미국 증시 급락", "SK하이닉스", "삼성전자", "SOXL", "코어위브", "메타", "사모대출", "금리 인상", "케빈 워시"],
 "search_keywords": ["AI 버블", "미국 증시 급락", "엔스케일", "AI 데이터센터 부채", "엔비디아 전망"],
 "sources": ["CNBC 2026.12.10 · WOWK 13 News 2026.12.10 · 연방준비제도 2026.12.9 기자회견", "이데일리·연합뉴스·SBS Biz 2026.12.10~11 · KBRA 2027년 전망 · 파이낸셜타임스(골드만삭스 분석) · 한국경제 2026.6.11 · 매일경제 2026.12.12"],
 "format_note": "2026-12-11 대표 09:30 'AI 데이터센터 빚폭탄' · 09:32 '하나로 쭉 전개, 오늘 저녁 6시, 겹치지 않게·개연성 있고 재밌게·잘된 사례 다 넣게·폭넓게' · 09:37 '바로 렌더링' · 09:55 한국경제 '5200조 공포' 기사 참고 — 경제두바퀴식 전개(예상 → 숫자로 뒤집기) + 공사장 한 곳의 돈의 흐름을 PF 비유로 끝까지",
 "orig_mode": "sot_test", "orig_mode_note": "실제 영상+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb": {"photo": "il_L261211d_site_halted.png", "focus_x": 0.6, "l1": "“부채 위기, 이미 왔다”", "l2": "AI발 2,500조 금융위기 신호", "pos": "left"},
 "thumb_note": "임시 — 썸네일은 대표가 나중에 정함(12/11 09:37). 실제 인물 사진은 넣지 않음",
 "scenes": sc,
})
if os.environ.get("DRAFT_SPEC") == "1": spec["draft"] = True; spec["draft_note"] = "실제 영상(CNBC·연준) 도착 전 시안 — 그 자리는 같은 내용을 해설로 채움"
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
