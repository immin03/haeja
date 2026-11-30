import json, os, re, subprocess
# 워시는 누구 편인가 (2026-11-29 대표 21:52~22:07) — 원고: 프로젝트 문서 claude/youtube/drafts/L261205-warsh-script.md v1
# 한 질문으로 끝까지: "트럼프가 뽑은 남자는 왜 트럼프를 거슬렀나 — 워시는 누구 편인가"
# 개연성 사슬: 금리 내리자던 남자 → 트럼프가 뽑음(2017 한 번 탈락, 8년 대기) → 의장이 되자 말을 줄이고 물가 얘기 → 9/16 인상(만장일치)
#   → 트럼프는 워시 대신 이사회 탓, 워시는 대화 확인 거부 → 10/28 선거 6일 전 동결 → 11/3 민주당 상·하원 → 트럼프의 이사회 장악 길이 막힘
#   → 12/9 다시 인상 → 세 가지 답(트럼프·연준·워시의 과거) → 해석: 워시는 워시 편 → 12/9 볼 것 3가지
# 원칙: 원음 자막만(더빙 없음), 진행자 컷 2회, 사진보다 실제 영상, 매수·매도 판단 없음, 해석은 "여기서부터 밸류노트의 해석"으로 분리
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
OUT = HJ + '/scripts/youtube/long/specs/L261205-warsh.json'
HERE = os.path.dirname(os.path.abspath(__file__))
PENDING = set()

def G(stem):
    for ext in ('.png', '.jpg', '.jpeg', '.webp', '.mp4'):
        if os.path.exists(LIB + stem + ext): return stem + ext
    PENDING.add(stem); return stem + '.png'

CROP = {"fh_fed_vintage": "crop=iw*0.50:ih*0.52:iw*0.31:ih*0.18,", "fh_trump_powell17": "crop=iw*0.88:ih*0.88:iw*0.12:0,",  "fh_volcker_pbs": "crop=iw*0.84:ih*0.84:iw*0.16:0,", "fh_greenspan_ap": "crop=iw*0.84:ih*0.84:0:ih*0.16,", "fh_greenspan_cbs": "crop=iw*0.84:ih*0.84:iw*0.16:0,","ws_swear_a": "crop=iw:ih*0.64:0:ih*0.12,split[a][b];[a]scale=1280:720,boxblur=24[bg];[b]scale=1280:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,", "ws_swear_tr": "crop=iw:ih*0.76:0:0,split[a][b];[a]scale=1280:720,boxblur=24[bg];[b]scale=1280:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"}   # RSBN 아래 뉴스 띠·로고 빼고 위아래는 흐린 배경
def V(name, start, dur):   # 실제 영상(소리 없이)에서 구간만 — 같은 원본도 구간마다 다른 파일
    out = f"{name}__{int(start)}_{int(dur)}{'c' if name in CROP else ''}.mp4"
    if not os.path.exists(LIB + out):
        if not os.path.exists(LIB + name + ".mp4"):
            PENDING.add(name + ".mp4"); PENDING.add(out); return out
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", LIB + name + ".mp4", "-t", str(dur), "-an",
                        "-vf", CROP.get(name, "") + "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", LIB + out], check=True)
    return out

def cut(*names):
    r = []
    for n in names:
        n = n if '.' in n else G(n)
        if not any(p in n for p in PENDING): assert os.path.exists(LIB + n), ('missing', n)
        r.append({"lib": n})
    return r

def S(cuts, lines, sketch=None, src="", note="", **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": cut(*cuts), "wash_amt": 0.85, "cine": True, "doc_cine": True}
    v.update(kw.pop('v', {}))
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw)
    return d

def CH(scene, chapter):
    scene["chapter"] = chapter; return scene

SOTS = json.load(open(os.path.join(HERE, 'L261205-warsh_sots.json'))) if os.path.exists(os.path.join(HERE, 'L261205-warsh_sots.json')) else {}
def SOT(key, clip, start, dur, lines, name, sub, src, note):
    c = SOTS.get(key, {})
    clip = c.get('clip', clip); start = c.get('start', start); dur = c.get('dur', dur); lines = c.get('lines', lines) or ["(받아쓰기 뒤 채움)"]
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    s = {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip, "start": start}], "wash_amt": 0.85, "cine": True, "doc_cine": True, "news_scale": 0.66},
         "sketch_add": [], "asof": False, "src": src,
         "sketch": [dict({"kind": "lower", "text": name, "sub": sub, "line": 0, "at": 0.3}, **({"t0": c["lower_t0"]} if "lower_t0" in c else {}))],
         "lines": lines, "note": note, "news": True,
         "sot": {"clip": clip, "start": start, "dur": dur, "rms": 0.085}}
    if c.get('at'): s["sot"]["at"] = c['at']
    return s

def PRES(clip, line, note):
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": False},
            "sketch_add": [], "asof": False, "src": "", "sketch": [], "lines": [line], "note": note}

def P(t, s="", line=0, at=0.4, color="red"): return {"kind": "punch", "text": t, "sub": s, "line": line, "at": at, "color": color, "hold": 2.6}
def quote(rows, by, line=0, at=0.2): return {"kind": "quote", "rows": rows, "by": by, "line": line, "at": at}
def lower(t, sub, line=0, at=0.15): return {"kind": "lower", "text": t, "sub": sub, "line": line, "at": at}

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261205-warsh_fx.sh ──
GL = HJ + '/scripts/youtube/long/globe/cfg_L261205w/'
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
    json.dump({"page": "fx_bw.html", "mode": mode, "secs": round(sec + 1.5), "cfg": cfg}, open(GL + name + '.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_L261205w_fx_{name}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": True, "doc_cine": True},
            "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}

W16 = "ws_fomc0916_a"; W29 = "ws_fomc0729_a"; W28 = "ws_fomc1028_a"; SW = "ws_swear_a"; TRS = "ws_swear_tr"; TRF = "ws_tr0916_fullc"
JK = "fh_jekyll_a"; JK2 = "fh_jekyll_b"; PJ = "fh_powell_jh22_a"; PJ2 = "fh_powell_jh22_b"; GS = "fh_greenspan96"; GA = "fh_greenspan_ap"
VC = "fh_volcker_carter"; VP = "fh_volcker_pbs"; TP = "fh_trump_powell17"; FV = "fh_fed_vintage"; CL = "fh_cleveland1950"; MT = "fh_martin"; NX = "fh_nixon_tapes"
def INS(img=None, head=None, src="", cap="", line=0, at=0.1, pos="right", w=700, rot=-2.0, until=None, crop=None):
    """2026-11-30 대표: 이야기하는 인물·사건의 사진·보도를 장면 위에 얹는다(docfx inset)."""
    if img and not os.path.exists(LIB + img): PENDING.add(img)
    b = {"kind": "inset", "line": line, "at": at, "pos": pos, "w": w, "rot": rot}
    if img: b.update(img=img, cap=cap)
    else: b.update(head=head, src=src)
    if crop: b["crop"] = crop
    if until is not None: b["until"] = until
    return b
def FR(clip, t, name):
    """옛 영상의 한 장면을 사진으로(인화 사진 얹기용)"""
    out = f"{name}.png"
    if not os.path.exists(LIB + out):
        if not os.path.exists(LIB + clip + ".mp4"): PENDING.add(out); return out
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", LIB + clip + ".mp4", "-frames:v", "1", LIB + out], check=True)
    return out

sc = []
# ───────── 훅 ─────────
sc.append(SOT("nbc", "ws_nbc_trump.mp4", 62.0, 11.6, [],
    "도널드 트럼프", "미국 대통령 · NBC 인터뷰 2026.2", "NBC 뉴스 톰 라마스 인터뷰 2026-02", "[훅] 원음① 올리겠다고 했다면"))
sc.append(S([V(SW, 20, 8), V(W16, 110, 9)],
    ["방금 들으신 건 트럼프 대통령의 말입니다. 그렇게 뽑힌 남자가, 연준 의장 케빈 워시입니다.",
     "그런데 그 남자가 9월에 금리를 올렸습니다. 그리고 12월 9일, 또 올릴 가능성이 99%입니다."],
    [], "백악관 2026-05-22 · 연준 2026-09-16 · CME 페드워치 2026-11-27(99.2%, 찰스 슈왑)", "[훅] 이 남자 · 반전", v={"cut_by_line": True}))
sc.append(S(["rw_1950s_street"],
    ["이상한 일 같지만, 처음이 아닙니다. 지난 75년 동안, 미국 대통령들은 자기 손으로 뽑은 연준 의장에게 번번이 당했습니다.",
     "트루먼 대통령은 자기가 앉힌 의장을 뉴욕 길에서 마주치자, 딱 한 마디를 했다고 전해집니다.",
     "배신자."],
    [P("“배신자”", s="1951년 트루먼 대통령 → 자기가 앉힌 연준 의장에게", line=2, at=0.0)],
    "로버트 브렘너 『Chairman of the Fed』(예일대 출판부 2004) · 연준 역사(1951-03)", "[훅] 75년 전 배신자", pause_after={"1": 0.9, "2": 1.6}, hold=1.2))
sc.append(S(["rw_1965_porch", V(TP, 20, 9)],
    ["존슨 대통령은 의장을 목장으로 불러 몰아세웠고, 트럼프는 자기가 뽑은 파월을 시진핑보다 더 큰 적이라고 불렀습니다.",
     "대통령이 직접 고른 사람인데, 왜 이 자리에만 앉으면 대통령 말을 듣지 않게 될까요."],
    [], "리치먼드 연준 「Econ Focus」 2016 · CNBC 2019-08-23", "[훅] 반복되는 배신", v={"cut_by_line": True}))
sc.append(S([V(W16, 4, 9)],
    ["그리고 워시는 선배들과 다릅니다. 선거에서 진 트럼프를 상대로, 금리보다 훨씬 큰 것을 바꾸려 합니다.",
     "연준 의장이 어떤 자리인지 알고 나면, 워시가 그리는 큰 그림이 보입니다."],
    [], "", "[약속] 의장이라는 자리 · 워시의 큰 그림", pause_after={"1": 1.2}, hold=1.0))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})
sc.append(PRES("pres4_a_front_nc.mp4", "먼저, 이 자리가 얼마나 센 자리인지부터 보겠습니다.", "[진행자①] 이야기 시작"))

# ───────── 1장 말 한마디의 값 ─────────
sc.append(CH(S(["rw_2022_jackson", V(PJ, 20, 9)],
    ["2022년 8월 26일, 미국 와이오밍 산속의 잭슨홀. 연준 의장 제롬 파월이 연단에 섭니다.",
     "연설은 8분 남짓이었습니다. 그 안에, 시장이 가장 듣기 싫어하던 말이 들어 있었습니다."],
    [], "캔자스시티 연준 잭슨홀 심포지엄 2022-08-26(공식 영상)", "[1장] 잭슨홀 2022", v={"cut_by_line": True}), "말 한마디의 값"))
sc.append(SOT("powell22", "fh_powell_jh22_a.mp4", 95.8, 18.0, [],
    "제롬 파월", "당시 연준 의장 · 잭슨홀 2022.8.26", "캔자스시티 연준 잭슨홀 심포지엄 2022-08-26(공식 영상)", "[1장] 원음② 고통"))
sc.append(S([V(PJ2, 60, 8), "il_L261110a_red_screens"],
    ["그날 다우 지수는 1,008포인트 떨어졌습니다.",
     "블룸버그는 그 8분 동안 미국 최고 부자들의 재산 780억 달러가 사라졌다고 계산했습니다."],
    [INS(head="파월 연설 뒤 다우 1,008포인트 급락", src="AP · 2022.8.26", line=0, at=0.1, pos="left", w=760, rot=1.5, until=6.0),
     INS(head="파월의 8분 연설, 최고 부자 재산 780억 달러 증발", src="블룸버그 · 2022.8.26", line=1, at=0.1, pos="right", w=760, rot=-1.5)],
    "AP(PBS 뉴스아워) 2022-08-26 · 블룸버그 2022-08-26", "[1장] 다우 -1,008", v={"cut_by_line": True}))
sc.append(S([V(GA, 42, 9), V("fh_greenspan_cbs", 72, 8)],
    ["더 오래된 이야기도 있습니다. 1996년 12월 5일 밤, 그린스펀 의장이 연설 도중 질문 하나를 던집니다.",
     "지금 주가가, 비이성적 과열로 부풀려진 건 아닐까."],
    [], "그린스펀 연설 「민주 사회의 중앙은행」 1996-12-05(미국기업연구소)", "[1장] 그린스펀 1996", v={"cut_by_line": True}))
sc.append(S(["rw_1996_tokyo"],
    ["미국은 밤이었지만, 도쿄 시장은 열려 있었습니다. 일본 증시는 3.2% 빠지며 그해 가장 크게 떨어졌고, 홍콩과 독일 증시가 줄줄이 따라 내렸습니다.",
     "정확히 30년 전, 12월 5일의 일입니다."],
    [P("30년 전 12월 5일", s="그린스펀 질문 하나에 도쿄 증시 -3.2%", line=1, at=0.2)],
    "PBS 뉴스아워 1996-12-06 · CNN 1996-12-06", "[1장] 도쿄 -3.2%", hold=1.0))
sc.append(S([V(CL, 100, 8)],
    ["선거로 뽑히지도 않은 한 사람의 말에, 세계 시장이 흔들립니다.",
     "이런 자리는 대체 어떻게 생겨났을까요."],
    [], "", "[R1] 이런 자리는 어떻게"))

# ───────── 2장 오리 사냥 ─────────
sc.append(CH(S(["rw_1910_railcar"],
    ["1910년 11월, 뉴저지의 한 기차역. 남자들이 한 명씩, 서로 모르는 척하며 개인 열차 칸에 오릅니다.",
     "오리 사냥을 간다는 핑계였습니다. 빌린 사냥총을 든 사람도 있었죠."],
    [], "연준 역사(federalreservehistory.org, 2026-11 확인) · 지킬섬 박물관", "[2장] 기차역"), "오리 사냥"))
sc.append(S([V(JK2, 20, 9), "rw_jekyll_library"],
    ["기차 안에서 그들은 서로 성을 부르지 않았습니다. 넬슨, 해리, 프랭크, 폴. 이름만 불렀습니다. 승무원이 누군지 알아채지 못하게요.",
     "상원 금융위원장 넬슨 올드리치, 재무부 차관보, 그리고 제이피모건의 파트너를 비롯한 월가 은행가들이었습니다."],
    [INS(img=FR(JK, 52, "fh_aldrich_still"), cap="넬슨 올드리치 · 당시 상원 금융위원장", line=1, at=0.05, pos="right", w=520)],
    "연준 역사 · NPR 플래닛 머니 2013-12-23", "[2장] 이름만 부른 사람들", v={"cut_by_line": True}))
sc.append(S([V(JK, 36, 6), V(JK, 42, 6)],
    ["3년 전 1907년, 은행들이 줄줄이 쓰러진 공황이 있었습니다. 그때 시장을 구한 건 정부가 아니라, 은행가 제이피 모건 한 사람이었습니다.",
     "다음엔 누가 구하나. 그 답을 만들러 가는 길이었습니다."],
    [], "연준 역사(1907년 공황)", "[2장] 왜 모였나", v={"cut_by_line": True}))
sc.append(S(["rw_jekyll_club", V(JK, 8, 8)],
    ["목적지는 조지아 해안의 지킬섬. 당시 잡지가 세계에서 가장 들어가기 어려운 클럽이라고 부른, 부자들의 사냥 별장입니다.",
     "이곳에서 일주일 동안, 그들은 미국 중앙은행의 설계도를 씁니다."],
    [], "리치먼드 연준 「Econ Focus」 2015 1분기(먼지스 매거진 1904 인용)", "[2장] 지킬섬", v={"cut_by_line": True}))
sc.append(S([V(JK2, 100, 9)],
    ["참석자들은 이 회의가 있었다는 사실을 1930년대까지 인정하지 않았습니다.",
     "지금도 연준 음모론은, 대부분 이 섬에서 시작합니다."],
    [], "연준 역사(federalreservehistory.org)", "[2장] 1930년대까지 비밀"))
sc.append(S(["rw_1913_signing", V(JK2, 50, 8)],
    ["그리고 1913년 12월 23일, 윌슨 대통령이 연방준비법에 서명합니다.", "연준이 태어난 날입니다."],
    [INS(img=FR(JK2, 118.5, "fh_1913_headline"), cap="1913년 12월 24일 신문 1면", line=0, at=0.45, pos="right", w=520, rot=2.0)],
    "NPR 2013-12-23 · 애틀랜타 연준 「지킬섬과 연준의 탄생」", "[2장] 1913", v={"cut_by_line": True}))

# ───────── 3장 대통령이 못 자르는 자리 ─────────
sc.append(CH(FX("terms", "chain", {"kicker": "연준 의장은 이렇게 뽑힌다", "title": "대통령보다 오래 앉는 자리",
    "nodes": [{"k": "대통령 지명"}, {"k": "상원 승인"}, {"k": "의장 임기 4년"}, {"k": "이사 임기 14년", "hi": True}], "step": 1.4, "dx": 430},
    ["의장은 어떻게 뽑힐까요. 대통령이 지명하고, 상원이 승인합니다. 여기까지는 장관과 같습니다.",
     "다른 건 임기입니다. 의장 임기는 4년, 이사 임기는 14년. 대통령이 연임해도 8년인데, 연준 이사는 그보다 6년을 더 앉아 있습니다."],
    "연준 · FRASER(워시 임기: 의장 2030-05-21, 이사 2040-01-31)", "[3장] 임기", at=[("대통령이 지명", 0), ("상원이 승인", 1), ("의장 임기는 4년", 2), ("이사 임기는 14년", 3)]), "대통령이 못 자르는 자리"))
sc.append(S([V(W28, 60, 9)],
    ["워시의 이사 임기는 2040년 1월까지입니다.",
     "대통령이 뽑지만, 대통령 뜻대로 움직이지 않게. 처음부터 그렇게 설계된 자리입니다. 그래서 이 자리를 두고, 대통령과 의장은 늘 부딪혀 왔습니다."],
    [], "FRASER(세인트루이스 연준) 워시 약력", "[R2] 늘 부딪혀 왔다"))

# ───────── 4장 배신자들 ─────────
sc.append(CH(S([V(FV, 2, 8), V(CL, 60, 8)],
    ["1951년, 트루먼 대통령은 재무부 차관보 윌리엄 맥체스니 마틴을 연준 의장에 앉힙니다. 재무부 사람이니, 금리를 낮게 묶어 줄 거라 믿었죠.",
     "그런데 마틴은 연준의 독립을 지키는 쪽에 섰습니다. 몇 년 뒤 뉴욕 길에서 마틴을 마주친 트루먼이 한 말이, 앞서 들으신 그 한 마디입니다. 배신자."],
    [],
    "연준 역사(트레저리-연준 합의 1951) · 브렘너 『Chairman of the Fed』", "[4장] 트루먼과 마틴 · [콜백] 배신자", v={"cut_by_line": True}), "배신자들"))
sc.append(S([V(FV, 12, 8)],
    ["마틴은 자기 일을 이렇게 설명했습니다.", "파티가 막 무르익을 때, 펀치 그릇을 치우라고 하는 사람."],
    [quote(["파티가 막 무르익을 때", "펀치 그릇을 치우라고 하는 사람"], "윌리엄 맥체스니 마틴 · 1955.10.19 연설", line=1, at=0.0)],
    "FRASER(세인트루이스 연준) 마틴 연설 1955-10-19", "[4장] 펀치 그릇", pause_after={"1": 1.5}, hold=1.0))
sc.append(S(["rw_1965_ranchgate", "rw_1965_ranch2"],
    ["1965년 12월, 마틴이 금리를 올리자 존슨 대통령은 그를 텍사스 목장으로 불러들였습니다.",
     "그리고 그 목장에서 그를 밀어붙이며, 베트남에서 젊은이들이 죽어 가는데 돈을 안 풀어 주느냐고 몰아세웠다고 전해집니다.",
     "마틴은 버텼습니다. 그런데 다음 대통령은 더 집요했습니다."],
    [], "리치먼드 연준 「Econ Focus」 2016 · 마켓플레이스 2020-10-27", "[4장] 존슨 목장", v={"cut_by_line": True}))
sc.append(S(["il_L261105g_cin_tv1971", "rw_1971_tape"],
    ["1970년, 닉슨 대통령은 자기 경제 고문이던 아서 번스를 의장에 앉힙니다.",
     "그리고 재선을 앞둔 1971년, 백악관 녹음테이프 속 닉슨은 번스에게 돈을 더 풀라고 거듭 압박합니다."],
    [], "버턴 에이브럼스 「Journal of Economic Perspectives」 2006 · NPR 2025-02-07", "[4장] 닉슨 테이프", v={"cut_by_line": True}))
sc.append(S([V(VP, 60, 8)],
    ["번스는 결국 돈을 풀었습니다. 닉슨은 1972년 선거에서 압승했습니다.",
     "그리고 미국은 10년 가까이 물가에 시달립니다. 1980년 3월, 물가 상승률은 14.8%까지 올랐습니다."],
    [P("14.8%", s="1980년 3월 미국 물가 상승률", line=1, at=0.3)],
    "에이브럼스 2006 · 미 노동통계국(1980-03 14.8%)", "[4장] 굽힌 대가"))
sc.append(S([V(VP, 28, 7), "rw_1979_pressroom"],
    ["그 불을 끈 사람이 폴 볼커입니다.",
     "1979년 10월 6일 토요일 밤, 볼커는 예정에 없던 기자회견을 엽니다. 물가를 잡을 때까지 돈줄을 죄겠다는 선언이었습니다."],
    [], "연준 역사(볼커의 인플레이션 대책 1979-10)", "[4장] 볼커 토요일 밤", v={"cut_by_line": True}))
sc.append(S(["rw_1979_tractors", V(VP, 70, 8)],
    ["금리는 20%까지 올랐습니다. 화가 난 농민들은 트랙터로 연준 건물을 막아섰고, 집이 안 팔린 건설업자들은 각목을 연준에 우편으로 보냈습니다.",
     "볼커를 앉힌 카터 대통령은 이듬해 선거에서 졌습니다. 하지만 물가는 1983년 3% 아래로 내려왔고, 볼커는 지금 가장 존경받는 의장으로 남았습니다."],
    [], "연준 역사 · 미국 금융박물관(MOAF) · 위키백과(볼커)", "[4장] 버틴 대가", v={"cut_by_line": True}))
sc.append(FX("burnsvolcker", "vs2", {"hl_style": "pop", "kicker": "연준 의장이라면 누구나 아는 두 이름", "title": "굽힌 의장, 버틴 의장", "items": [
        {"k": "아서 번스", "big": "굽힘", "sub": "70년대 물가의 주범으로"},
        {"k": "폴 볼커", "big": "버팀", "sub": "가장 존경받는 의장으로", "hi": True}],
        "foot": "에이브럼스 2006 · 연준 역사"},
    ["굽힌 의장은 70년대 물가의 주범으로, 버틴 의장은 영웅으로.",
     "연준 의장이라면 누구나 이 두 이름을 압니다. 번스, 그리고 볼커."],
    "에이브럼스 2006 · 연준 역사(1979-10)", "[4장] 번스 vs 볼커", hl=[("굽힌 의장", 0), ("버틴 의장", 1), ("번스,", 0), ("그리고 볼커", 1)]))
sc.append(S([V(TP, 60, 9)],
    ["그리고 2017년. 트럼프는 자기 손으로 제롬 파월을 의장에 앉혔습니다.",
     "2년 뒤, 파월이 금리를 빨리 내리지 않자 트럼프는 이렇게 씁니다.",
     "우리의 더 큰 적은 누구인가. 제이 파월인가, 시진핑 주석인가."],
    [quote(["우리의 더 큰 적은 누구인가,", "제이 파월인가, 시진핑 주석인가?"], "트럼프 · 2019.8.23 트위터", line=2, at=0.0)],
    "백악관 2017-11-02 · CNBC·로이터 2019-08-23", "[4장] 트럼프와 파월", pause_after={"2": 1.5}, hold=1.0))
sc.append(S([V(SW, 90, 9)],
    ["그리고 2026년, 트럼프가 다시 의장을 고릅니다. 이번엔 다를 거라고 믿었겠죠."],
    [], "AP 2026-01-30", "[R3] 이번엔 다를 거라고"))

# ───────── 5장 가장 젊었던 남자 ─────────
sc.append(CH(SOT("swear35", "ws_swear_tr.mp4", 45.6, 4.6, [],
    "도널드 트럼프", "미국 대통령 · 워시 취임식 2026.5.22", "백악관 워시 의장 취임식 2026-05-22", "[5장] 원음③ 서른다섯 살"), "가장 젊었던 남자"))
sc.append(S(["il_L261121j_storm_skyline", "il_L261117n_empty_desks"],
    ["2006년 서른다섯 살. 2년 뒤 금융위기 때 워시는 연준과 월가를 잇는 연락 창구였습니다. 베어스턴스를 제이피모건에 넘기는 거래에도 관여했습니다.",
     "그런데 위기가 지나고 연준이 돈을 더 풀기로 하자, 이사 가운데 거의 혼자 의문을 제기합니다. 그리고 2011년, 연준을 떠납니다."],
    [], "유대인 가상도서관(워시 약력) · 블룸버그 2011-02-10", "[5장] 2006~2011", v={"cut_by_line": True}))
sc.append(S(["rw_lauder_counter", V(SW, 4, 7), V(TRS, 70, 8), V(TP, 100, 8)],
    ["아내는 화장품 회사 에스티 로더 집안의 제인 로더입니다.",
     "취임식에서 성경을 들고 있던 바로 그 사람입니다.",
     "장인 로널드 로더는 트럼프의 대학 동창이자, 오랜 후원자입니다.",
     "2017년엔 파월에게 밀려 떨어졌고, 8년을 밖에서 연준을 비판하며 보냈습니다."],
    [INS(head="워시의 부인 제인 로더, 에스티 로더 가문 상속녀", src="로이터 · 2026.5.22", line=0, at=0.2, pos="left", w=700, rot=1.5),
     INS(head="장인 로널드 로더, 트럼프의 와튼 동창이자 오랜 후원자", src="포춘 · AP · 2026.1.30", line=2, at=0.1, pos="right", w=700, rot=-1.5)],
    "로이터(글로브 앤드 메일 게재) 2026-05-22 · 포춘·AP 2026-01-30 · AOL 2026-01-30", "[5장] 아내·장인 · 2017 탈락", v={"cut_by_line": True}, pause_after={"2": 0.6}))
sc.append(SOT("cnbc2", "ws_cnbc25_b.mp4", 69.0, 20.0, [],
    "케빈 워시", "전 연준 이사 · CNBC 스쿼크 박스 2025.7.17", "CNBC 「스쿼크 박스」 2025-07-17", "[5장] 원음④ 연준은 고장 났다"))
sc.append(S([V(TRS, 10, 8)],
    ["2026년 1월 30일, 트럼프가 워시를 지명합니다. 민주당 워런 의원은 연준을 손에 넣으려는 계획의 한 단계라고 했고, 워시는 청문회에서 이렇게 답합니다."],
    [], "AP 2026-01-30 · 보스턴 글로브 2026-01-30", "[5장] 지명"))
sc.append(SOT("hearing", "ws_hearing_never.mp4", 5.0, 15.6, [],
    "케빈 워시", "연준 의장 후보 · 상원 인준 청문회 2026.4.21", "상원 은행위원회 인준 청문회 2026-04-21", "[5장] 원음⑤ 약속한 적 없다"))
sc.append(S([V(SW, 0, 10)],
    ["5월 22일 백악관 취임식. 트럼프는 이렇게 말했습니다."],
    [], "백악관 2026-05-22", "[5장] 취임식"))
sc.append(SOT("indep", "ws_swear_tr_b.mp4", 0.6, 17.0, [],
    "도널드 트럼프", "미국 대통령 · 워시 취임식 2026.5.22", "백악관 워시 의장 취임식 2026-05-22 · CBS·AP", "[5장] 원음⑥ 완전히 독립적으로"))
sc.append(S(["il_L261118a_seven_chairs"],
    ["그렇게 보였습니다. 4개월 뒤까지는요."],
    [], "", "[R4] 넉 달 뒤까지는"))

# ───────── 6장 배신의 날 ─────────
sc.append(CH(S([V(W16, 0, 4)],
    ["9월 16일. 연준이 3년 만에 금리를 올립니다.",
     "표결은 12명 전원 찬성이었습니다. 워시도 찬성했습니다. 중간선거를 7주 앞둔 날이었습니다."],
    [P("12 대 0", s="만장일치 인상 · 워시도 찬성", line=1, at=0.35)],
    "블룸버그 2026-09-16 · 내셔널 모기지 뉴스 2026-09-16", "[6장] 인상"), "배신의 날"))
sc.append(SOT("hike", "ws_fomc0916_c.mp4", 30.0, 23.0, [],
    "케빈 워시", "연준 의장 · 기자회견 2026.9.16", "연준 FOMC 기자회견 2026-09-16(공식 영상)", "[6장] 원음⑦ 기준이 충족되지 않았다"))
sc.append(S(["ai_p1117_trump_arms_red_tie.jpeg"],
    ["모두가 트럼프의 폭발을 기다렸습니다. 그런데 그날 밤 공항에서, 트럼프는 워시를 욕하지 않았습니다."],
    [], "", "[6장] 트럼프의 반응"))
sc.append(SOT("tr0916", "ws_tr0916_fullc.mp4", 25.6, 10.4, [],
    "도널드 트럼프", "미국 대통령 · 샬럿 공항 2026.9.16", "백악관 풀 기자단 2026-09-16(UCSB 대통령 기록) · 샬럿 공항", "[6장] 원음⑧ 적대적인 이사회"))
sc.append(S([V(TRF, 62, 8), "il_L261114t_two_chairs"],
    ["두 사람의 설명이 갈립니다. 워시는 물가가 높아서 올렸다고 합니다. 트럼프는, 워시가 표가 모자라 끌려갔다고 합니다.",
     "그날 한 기자가 워시에게 물었습니다. 트럼프 대통령에게 전할 말이 있느냐고요."],
    [], "", "[6장] 두 개의 설명", v={"cut_by_line": True}))
sc.append(SOT("msg", "ws_fomc0916_msg.mp4", 10.0, 14.0,
    ["트럼프 대통령에게 전할 말은 무엇입니까?", "대통령과의 대화에 대해서는 드릴 말씀이 없습니다."],
    "케빈 워시", "연준 의장 · 기자회견 2026.9.16", "연준 FOMC 기자회견 2026-09-16(공식 영상)", "[6장] 원음⑨ 답하지 않는다"))
sc.append(S(["il_L261118a_conspiracy_wall"],
    ["부인도 인정도 하지 않았습니다. 답의 실마리는, 6주 뒤에 나옵니다."],
    [], "", "[R5] 6주 뒤"))

# ───────── 7장 선거 6일 전 ─────────
sc.append(CH(S(["ai_p1117_trump_steeple.jpeg", "il_L261118a_boardroom_seven"],
    ["10월 1일, 트럼프는 워시가 반대표를 던졌어야 했다고 말합니다.",
     "다음 날엔 연준 이사 리사 쿡을 내보내는 절차를 시작하겠다고 했습니다. 이사회를 바꾸겠다는 뜻입니다."],
    [], "블룸버그 2026-10-01 · CNBC 2026-10-02", "[7장] 압박", v={"cut_by_line": True}), "선거 6일 전"))
sc.append(S([V(W28, 20, 11)],
    ["10월 28일. 연준은 금리를 올리지 않았습니다.",
     "물가는 그대로 높았습니다. 달라진 건 날짜뿐입니다.",
     "선거 6일 전이었습니다."],
    [P("선거 6일 전", s="금리 동결 · 10월 28일", line=2, at=0.0)],
    "연준 2026-10-28", "[7장] 동결", pause_after={"1": 0.5, "2": 1.2}, hold=1.0))
sc.append(SOT("why", "ws_fomc1028_why.mp4", 40.0, 16.0,
    ["물가를 잡는 건 달력의 특정 날짜 문제가 아닙니다.", "어떤 숫자 하나의 문제도 아닙니다."],
    "케빈 워시", "연준 의장 · 기자회견 2026.10.28", "연준 FOMC 기자회견 2026-10-28(공식 영상)", "[7장] 원음⑩ 날짜 문제가 아니다"))
sc.append(S(["il_L261119t_ballot_stack", "il_L261107m_capitol_dawn"],
    ["그리고 11월 3일, 중간선거. 민주당이 하원과 상원을 모두 가져갔습니다.",
     "연준 이사는 상원이 승인해야 자리에 앉습니다. 이사회를 자기 사람으로 채우려던 트럼프의 길이 막혔습니다."],
    [], "NPR 2026-11-03 · 블룸버그(필라델피아 인콰이어러) 2026-11-04", "[7장] 선거", v={"cut_by_line": True}))
sc.append(S(["il_L261110a_closing_dawn"],
    ["미국 금융 전문지 아메리칸 뱅커는 이렇게 정리했습니다. 선거 결과로, 연준은 물가를 잡을 정치적 여유를 얻었다.",
     "워시를 묶고 있던 줄이 풀린 겁니다. 이야기가 여기서 끝나는 것 같지만, 아직 하나가 남았습니다."],
    [], "아메리칸 뱅커 2026-11-04", "[가짜 결말] 풀려난 연준"))

# ───────── 8장 워시의 큰 그림 ─────────
sc.append(PRES("pres4_d_hands.mp4", "그럼 처음 질문으로 돌아가 보겠습니다. 대통령이 뽑은 의장은, 왜 늘 대통령에게 등을 돌릴까요.", "[진행자②] [콜백] 처음 질문"))
sc.append(CH(S([V(SW, 30, 8)],
    ["워시는 연준 역사를 누구보다 잘 아는 사람입니다. 취임식 날, 그는 이렇게 말했습니다."],
    [], "백악관 2026-05-22", "[8장] 취임 연설"), "워시의 큰 그림"))
sc.append(SOT("reform", "ws_swear_reform_sotc.mp4", 0.0, 17.4, [],
    "케빈 워시", "연준 의장 · 취임 연설 2026.5.22", "백악관 워시 의장 취임식 2026-05-22 · CBS 2026-05-22", "[8장] 원음⑪ 성공과 실수에서 배우는 개혁"))
sc.append(S(["rw_fed_storm"],
    ["여기서부터는 밸류노트의 해석입니다. 과거의 실수는 번스, 과거의 성공은 볼커입니다.",
     "그리고 워시는 1년 전 이미, 더 큰 말을 했습니다."],
    [], "", "[해석] 실수와 성공"))
sc.append(SOT("regime", "ws_cnbc25_c.mp4", 8.2, 12.0, [],
    "케빈 워시", "전 연준 이사 · CNBC 스쿼크 박스 2025.7.17", "CNBC 「스쿼크 박스」 2025-07-17", "[8장] 원음⑫ 정권 교체"))
sc.append(S([V(W29, 40, 9)],
    ["연준을 통째로 바꾸는 것. 의장이 되자 그는 금리 힌트를 없애 말을 줄였고, 선거 6일 전 바로 그 회견에서 이렇게 발표합니다."],
    [], "AP 2026-06 · 24/7 월스트리트 2026-10-16", "[8장] 말을 줄였다"))
sc.append(SOT("meet", "ws_fomc1028_meet.mp4", 6.0, 20.0, [],
    "케빈 워시", "연준 의장 · 기자회견 2026.10.28", "연준 FOMC 기자회견 2026-10-28(공식 영상)", "[8장] 원음⑬ 회의를 바꾼다"))
sc.append(S([V(W28, 90, 9), "il_L261118a_scale_dark"],
    ["연준을 바꾸려면 먼저 증명할 게 있습니다. 나는 번스가 아니다. 대통령 말을 듣는 의장이 연준을 바꾸자고 하면, 그건 개혁이 아니라 장악으로 들리니까요.",
     "그래서 선거 전엔 조심했고, 선거로 트럼프의 손이 묶이자 금리를 올려 신뢰를 쌓습니다. 볼커처럼 보이는 것. 그게 큰 그림의 첫 단계입니다."],
    [P("번스가 아니라 볼커", s="그다음은 금리가 아니라 연준을 바꾼다 · 밸류노트의 해석", line=1, at=0.55, color="gold")],
    "", "[해석] 큰 그림의 순서", v={"cut_by_line": True}))
sc.append(FX("watch3", "docs", {"kicker": "12월 10일 새벽, 한국 시간", "title": "그날 볼 것 세 가지", "cols": 3, "cw": 520, "ch": 170, "y0": 440, "compact": True,
    "docs": [{"tag": "오전 4시", "title": "얼마나 올리나", "date": "0.25인가 0.5인가"},
             {"tag": "오전 4시", "title": "반대표가 나오나", "date": "9월처럼 만장일치인가"},
             {"tag": "오전 4시 30분", "title": "기자회견", "date": "내년 얘기를 하는가"}],
    "note": "자료: 연준 일정(결정 미국 동부 12/9 오후 2시, 기자회견 2시 30분)", "fs": 1.7},
    ["첫 신호는 12월 9일에 나옵니다. 볼 것은 세 가지입니다.",
     "얼마나 올리는가. 0.25인지 0.5인지.",
     "반대표가 나오는가. 9월처럼 만장일치인지, 트럼프가 앉힌 이사가 반대하는지.",
     "그리고 기자회견. 한국 시간 12월 10일 새벽 4시 30분입니다. 힌트를 주지 않는다던 워시가, 내년에 대해 무슨 말을 하는지 들어 보시기 바랍니다."],
    "애드미럴 마켓 2026-11(연준 일정)", "[볼 것] 12월 9일", at=[("얼마나 올리는가", 0), ("반대표가 나오는가", 1), ("그리고 기자회견", 2)], at_scale=0.86))

# ───────── 마무리 ─────────
sc.append(S([V(JK, 70, 8), V("ws_nbc_trumpc", 20, 8)],
    ["75년 전, 트루먼은 자기가 앉힌 의장을 배신자라고 불렀습니다.",
     "지금 워시는 트럼프에게 배신자일까요. 아니면 113년 전 지킬섬에서 설계된 그 자리가, 원래 하게 돼 있는 일을 하는 걸까요."],
    [], "브렘너 2004 · 연준 역사(지킬섬 1910-11)", "[마무리] [북엔드] 배신자 · 지킬섬", v={"cut_by_line": True}))
sc.append(S([V(W16, 100, 9)], ["여러분의 생각을 댓글로 남겨 주세요."], [], "", "[마무리] 질문"))
sc.append(S(["il_L261123s_fed_dawn"],
    ["여러분의 구독, 좋아요, 댓글은 영상 제작에 큰 힘이 됩니다."], [], "", "[마무리] 구독"))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

# ── 같은 사진 두 번 금지 ──
ph = [c["lib"] for x in sc for c in x["v"].get("cuts", []) if str(c["lib"]).startswith(("il_", "ai_"))]
dups = sorted({l for l in ph if ph.count(l) > 1})
if dups: raise SystemExit(f"같은 사진 두 번: {dups}")
# ── 겹침 관문 ──
for _i, _s in enumerate(sc):
    _k = [(b.get("kind"), b.get("line", 0), b.get("at", 0)) for b in (_s.get("sketch") or []) if b.get("kind") in ("punch", "lower", "quote", "steps", "tl", "stamp")]
    _lines = [l for _, l, _ in _k]
    if len(_lines) != len(set(_lines)): raise SystemExit(f"겹침: 장면 {_i} 같은 줄에 강조 2개 {_k}")


# ── 2026-11-30 19:10 대표 "똑같은 사진 너무 오랫동안 쓴다 — 예전에 규칙 넣어 놨다": 사진 한 장 4~5초. 긴 줄은 문장 단위로 쪼개고 줄마다 컷을 바꾼다 ──
def RW(note, cuts, lines, remap=None, **kw):
    hit = [x for x in sc if note in x.get("note", "")]; assert len(hit) == 1, (note, len(hit))
    x = hit[0]; assert len(cuts) <= len(lines), note
    x["v"]["cuts"] = cut(*cuts); x["v"]["cut_by_line"] = True; x["lines"] = lines
    for o in x.get("sketch", []):
        if isinstance(o, dict) and remap and o.get("line", 0) in remap: o["line"], o["at"] = remap[o.get("line", 0)]
    for k in ("pause_after", "hold"):
        if k in kw: x[k] = kw[k]

RW("[훅] 75년 전 배신자", ["rw_1951_whitehouse", "rw_1951_desk", "rw_1950s_street", "rw_1950s_street_cu"],
   ["이상한 일 같지만, 처음이 아닙니다.",
    "지난 75년 동안, 미국 대통령들은 자기 손으로 뽑은 연준 의장에게 번번이 당했습니다.",
    "트루먼 대통령은 자기가 앉힌 의장을 뉴욕 길에서 마주치자,",
    "딱 한 마디를 했다고 전해집니다.",
    "배신자."], remap={2: (4, 0.0)}, pause_after={"3": 0.9, "4": 1.6}, hold=1.2)
RW("[1장] 다우 -1,008", [V(PJ2, 60, 8), "il_L261110a_red_screens.jpeg", "il_L261107m_trading_red.jpeg"],
   ["그날 다우 지수는 1,008포인트 떨어졌습니다.", "블룸버그는 그 8분 동안,", "미국 최고 부자들의 재산 780억 달러가 사라졌다고 계산했습니다."])
RW("[훅] 반복되는 배신", ["rw_1965_porch", V(TP, 20, 9), V(TP, 32, 7)],
   ["존슨 대통령은 의장을 목장으로 불러 몰아세웠고,",
    "트럼프는 자기가 뽑은 파월을 시진핑보다 더 큰 적이라고 불렀습니다.",
    "대통령이 직접 고른 사람인데, 왜 이 자리에만 앉으면 대통령 말을 듣지 않게 될까요."])
RW("[1장] 잭슨홀 2022", ["rw_2022_jackson", "rw_2022_lodge", V(PJ, 20, 9)],
   ["2022년 8월 26일, 미국 와이오밍 산속의 잭슨홀.", "연준 의장 제롬 파월이 연단에 섭니다.",
    "연설은 8분 남짓이었습니다. 그 안에, 시장이 가장 듣기 싫어하던 말이 들어 있었습니다."])
RW("[1장] 도쿄 -3.2%", ["rw_1996_tokyo", "rw_1996_traders", "il_L261114s_stock_board_red.jpeg", "rw_1996_dinner"],
   ["미국은 밤이었지만, 도쿄 시장은 열려 있었습니다.", "일본 증시는 3.2% 빠지며 그해 가장 크게 떨어졌고,",
    "홍콩과 독일 증시가 줄줄이 따라 내렸습니다.", "정확히 30년 전, 12월 5일의 일입니다."], remap={1: (3, 0.1)}, hold=1.0)
RW("[2장] 기차역", ["rw_1910_station", "rw_1910_platform", "rw_1910_railcar"],
   ["1910년 11월, 뉴저지의 한 기차역.", "남자들이 한 명씩, 서로 모르는 척하며 개인 열차 칸에 오릅니다.",
    "오리 사냥을 간다는 핑계였습니다. 빌린 사냥총을 든 사람도 있었죠."])
RW("[2장] 이름만 부른 사람들", [V(JK2, 20, 9), "rw_jekyll_library", "il_L261104g_banker_silhouette.jpeg"],
   ["기차 안에서 그들은 서로 성을 부르지 않았습니다. 넬슨, 해리, 프랭크, 폴. 이름만 불렀습니다. 승무원이 누군지 알아채지 못하게요.",
    "상원 금융위원장 넬슨 올드리치, 재무부 차관보,", "그리고 제이피모건의 파트너를 비롯한 월가 은행가들이었습니다."])
RW("[2장] 지킬섬", ["rw_jekyll_dock", "rw_jekyll_club", "rw_jekyll_table"],
   ["목적지는 조지아 해안의 지킬섬.", "당시 잡지가 세계에서 가장 들어가기 어려운 클럽이라고 부른, 부자들의 사냥 별장입니다.",
    "이곳에서 일주일 동안, 그들은 미국 중앙은행의 설계도를 씁니다."])
RW("[4장] 존슨 목장", ["rw_1965_ranchgate", "rw_1965_walk", "rw_1965_ranch2", "rw_1965_ranchroom", V(FV, 30, 6)],
   ["1965년 12월, 마틴이 금리를 올리자,", "존슨 대통령은 그를 텍사스 목장으로 불러들였습니다.", "그리고 그 목장에서 그를 밀어붙이며,",
    "베트남에서 젊은이들이 죽어 가는데 돈을 안 풀어 주느냐고 몰아세웠다고 전해집니다.", "마틴은 버텼습니다. 그런데 다음 대통령은 더 집요했습니다."])
RW("[4장] 닉슨 테이프", ["il_L261105g_cin_tv1971.jpeg", "rw_1971_desk", "rw_1971_tape"],
   ["1970년, 닉슨 대통령은 자기 경제 고문이던 아서 번스를 의장에 앉힙니다.", "그리고 재선을 앞둔 1971년,",
    "백악관 녹음테이프 속 닉슨은 번스에게 돈을 더 풀라고 거듭 압박합니다."])
RW("[4장] 볼커 토요일 밤", [V(VP, 36, 6), "rw_1979_fednight", "rw_1979_pressroom"],
   ["그 불을 끈 사람이 폴 볼커입니다.", "1979년 10월 6일 토요일 밤, 볼커는 예정에 없던 기자회견을 엽니다.", "물가를 잡을 때까지 돈줄을 죄겠다는 선언이었습니다."])
RW("[4장] 버틴 대가", ["rw_1980_carlot", "rw_1979_tractors", V(VP, 70, 8), V(VP, 82, 6), "rw_1980_jobline", V(VP, 28, 7)],
   ["금리는 20%까지 올랐습니다.", "화가 난 농민들은 트랙터로 연준 건물을 막아섰고,", "집이 안 팔린 건설업자들은 각목을 연준에 우편으로 보냈습니다.",
    "볼커를 앉힌 카터 대통령은 이듬해 선거에서 졌습니다.", "하지만 물가는 1983년 3% 아래로 내려왔고,", "볼커는 지금 가장 존경받는 의장으로 남았습니다."])
RW("[5장] 2006~2011", ["il_L261114t_fed.png", "rw_2008_floor", "rw_2008_boxes", "il_L261121j_storm_skyline.png", "il_L261116p_bank_boardroom.png", "il_L261117n_empty_desks.png"],
   ["2006년, 서른다섯 살.", "2년 뒤 금융위기 때 워시는 연준과 월가를 잇는 연락 창구였습니다.", "베어스턴스를 제이피모건에 넘기는 거래에도 관여했습니다.",
    "그런데 위기가 지나고 연준이 돈을 더 풀기로 하자,", "이사 가운데 거의 혼자 의문을 제기합니다.", "그리고 2011년, 연준을 떠납니다."])
RW("[6장] 트럼프의 반응", ["ai_p1117_trump_arms_red_tie.jpeg", V(TRF, 40, 6)],
   ["모두가 트럼프의 폭발을 기다렸습니다.", "그런데 그날 밤 공항에서, 트럼프는 워시를 욕하지 않았습니다."])
RW("[7장] 압박", ["ai_p1117_trump_steeple.jpeg", "il_L261118a_revolving_door.png", "il_L261118a_boardroom_seven.png"],
   ["10월 1일, 트럼프는 워시가 반대표를 던졌어야 했다고 말합니다.", "다음 날엔 연준 이사 리사 쿡을 내보내는 절차를 시작하겠다고 했습니다.", "이사회를 바꾸겠다는 뜻입니다."])
RW("[7장] 선거", ["il_L261119t_ballot_stack.png", "il_L261107m_capitol_dawn.jpeg", "rw_fed_hall"],
   ["그리고 11월 3일, 중간선거. 민주당이 하원과 상원을 모두 가져갔습니다.", "연준 이사는 상원이 승인해야 자리에 앉습니다.",
    "이사회를 자기 사람으로 채우려던 트럼프의 길이 막혔습니다."])
RW("[가짜 결말] 풀려난 연준", ["rw_fed_sunrise", "il_L261110a_closing_dawn.jpeg", "il_L261118a_chain_links.png", "il_L261118a_key_closeup.png"],
   ["미국 금융 전문지 아메리칸 뱅커는 이렇게 정리했습니다.", "선거 결과로, 연준은 물가를 잡을 정치적 여유를 얻었다.",
    "워시를 묶고 있던 줄이 풀린 겁니다.", "이야기가 여기서 끝나는 것 같지만, 아직 하나가 남았습니다."])
RW("[해석] 실수와 성공", ["rw_fed_storm", "il_L261105g_cin_fedbuilding.jpeg", "il_L261113g_fed_dusk.jpeg"],
   ["여기서부터는 밸류노트의 해석입니다.", "과거의 실수는 번스, 과거의 성공은 볼커입니다.", "그리고 워시는 1년 전 이미, 더 큰 말을 했습니다."])
RW("[해석] 큰 그림의 순서", [V(W28, 90, 9), "il_L261118a_scale_dark.png", "rw_blueprint"],
   ["연준을 바꾸려면 먼저 증명할 게 있습니다. 나는 번스가 아니다. 대통령 말을 듣는 의장이 연준을 바꾸자고 하면, 그건 개혁이 아니라 장악으로 들리니까요.",
    "그래서 선거 전엔 조심했고, 선거로 트럼프의 손이 묶이자 금리를 올려 신뢰를 쌓습니다.", "볼커처럼 보이는 것. 그게 큰 그림의 첫 단계입니다."],
   remap={1: (2, 0.0)}, hold=1.0)

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "트럼프가 뽑은 연준 의장 케빈 워시의 소름 돋는 큰 그림 | 대통령이 뽑은 의장은 왜 75년째 배신하나"
spec.update({
 "id": "L261205-warsh", "company": "FED", "no_data": True, "series": "", "plan": "P261205-warsh",
 "scheduled_at": "2026-11-30T20:00:00+09:00", "manual": True, "qa_rev": 18,
 "opening": "트럼프 원음 '올리겠다고 했다면 못 뽑혔다' → 그렇게 뽑힌 워시가 금리를 올렸다 → 75년 전 트루먼의 한마디 '배신자' → 113년 전 지킬섬 비밀 회의",
 "hook_type": "인물 원음 + 반전 + 역사 반복(배신자)",
 "endscreen_target": "L261126-son", "endscreen_also": "L261204-rate",
 "title": TITLE,
 "doc_title": "케빈 워시의 큰 그림",
 "title_en": "Why Fed chairs always turn on the presidents who pick them: Kevin Warsh and a secret meeting from 1910",
 "description_head": "트럼프는 금리를 내려 줄 사람이라며 케빈 워시를 연준 의장에 앉혔습니다. 그런데 워시는 9월에 금리를 올렸고, 12월 9일 또 올릴 가능성이 높습니다.\n대통령이 직접 뽑은 연준 의장이 대통령에게 등을 돌린 건 처음이 아닙니다. 1910년 오리 사냥으로 위장한 지킬섬 비밀 회의부터, 트루먼의 '배신자', 존슨의 목장, 닉슨 녹음테이프, 볼커의 20% 금리, 트럼프와 파월까지. 연준 의장이라는 자리의 힘과 역사를 따라가면, 워시가 그리는 큰 그림이 보입니다.\n\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 썸네일과 일부 재연 장면은 AI로 생성한 이미지입니다.",
 "description_en": "Trump picked Kevin Warsh to cut rates. Warsh raised them. It is not the first time a Fed chair turned on the president who appointed him: from the secret 1910 Jekyll Island meeting to Truman calling Martin a traitor, LBJ at his ranch, the Nixon tapes, Volcker, and Trump vs. Powell. Interpretation is labeled as ours. Not investment advice.",
 "pinned_comment": "워시가 그리는 큰 그림, 여러분은 어떻게 보시나요?\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 원음: 연준 FOMC 기자회견 2026.7·9·10, 잭슨홀 2026, 상원 인준 청문회 2026.4, CNBC 2025.7, NBC 2026.2, 백악관 2026.5. 숫자 기준 2026년 11월 27일. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["워시가 트럼프를 거스른 과정", "워시 본인의 말로 본 큰 그림", "12월 9일에 볼 것 세 가지"],
 "viewer_question": "트럼프가 뽑은 워시는 무슨 그림을 그리고 있나",
 "tags": ["케빈 워시", "워시", "연준", "금리 인상", "트럼프", "12월 9일", "FOMC", "연준 의장", "미국 금리", "중간선거", "파월"],
 "search_keywords": ["케빈 워시", "연준 금리 인상", "12월 FOMC", "트럼프 연준", "미국 금리"],
 "sources": ["연준 FOMC 기자회견 2026-07-29·09-16·10-28", "캔자스시티 연준 잭슨홀 2026-08-28", "상원 은행위 2026-04-21", "CNBC 2025-07-17", "NBC 2026-02", "백악관 2026-05-22", "백악관 풀 기자단 2026-09-16", "포춘 2026-01-30·01-31·09-17", "로이터 2026-02-01", "블룸버그 2026-09-16·10-01·11-04", "NPR 2026-11-03", "아메리칸 뱅커 2026-11-04", "로이터 칼럼 2026-11-16", "찰스 슈왑 2026-11-27", "워싱턴 이그재미너 2026-07-10", "24/7 월스트리트 2026-10-16"],
 "format_note": "2026-11-29 23:12 대표 '트럼프가 뽑은 케빈이 그리고 있는 큰 그림, 음모론 쪽으로' — 인물(워시) 한 질문으로 끝까지, Just In Time식 스토리텔링, 원음 자막만, 진행자 컷 2회, 해석 분리",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-11-29 — 썸네일은 drafts/L261205-warsh_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "ws_thumb_warsh_smile.png", "focus_x": 0.6, "l1": "케빈 워시의", "l2": "소름 돋는 큰 그림", "pos": "left"},
 "scenes": sc,
})
for _s in spec['scenes']:
    _v = _s.get('v') or {}; _cs = _v.get('cuts') or []
    if len(_cs) < 2 or _v.get('cut_by_line') or any(str(c.get('lib', '')).endswith('.mp4') for c in _cs): continue
    _sec = sum(len(l.replace(' ', '')) for l in _s.get('lines', []) if isinstance(l, str)) / 6.1 + 0.6 * len(_s.get('lines', []))
    _d = round(max(2.5, _sec / len(_cs)), 2)
    for c in _cs[:-1]: c['d'] = _d
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
