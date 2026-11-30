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
def INS(img=None, head=None, src="", cap="", line=0, at=0.1, pos="right", w=600, rot=-1.5, until=None, crop=None, dur=4.0, y="low"):
    """2026-11-30 대표: 이야기하는 인물·사건의 사진·보도를 장면 위에 얹는다(docfx inset).
    21:03 대표 "화면을 가리면 안 되지, 좀 낮게 / 너무 오래 띄우지 마" → 기본 아래쪽(y=low)·4초(dur)."""
    if img and not os.path.exists(LIB + img): PENDING.add(img)
    b = {"kind": "inset", "line": line, "at": at, "pos": pos, "w": w, "rot": rot, "dur": dur, "y": y}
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
# ═════════ v6 (2026-11-30 21:19 대표 "미국 대통령도 갈아치우는 연준 의장 — 개연성 더 높이고 빠른 전개로") ═════════
# 한 줄: 대통령이 뽑지만 못 자르는 자리 → 대통령 대 의장 다섯 판(굽히면 대통령이 이기고 나라가 값을, 버티면 대통령이 값을) → 여섯째 판 트럼프·워시 → 시계가 다르다
# ───────── 훅 ─────────
sc.append(S(["rw_1998_interview", "rw_1992_stage", V(GA, 30, 6)],
    ["1998년, 미국의 전직 대통령 부시가 처음으로 털어놓습니다.",
     "금리를 더 과감히 내렸다면, 나는 재선됐을 것이다.",
     "그가 탓한 사람은, 자기 손으로 다시 앉힌 연준 의장이었습니다."],
    [quote(["금리를 더 과감히 내렸다면,", "나는 재선됐을 것이다"], "조지 H. W. 부시 · 1998.8 인터뷰", line=1, at=0.0)],
    "A&E 인터뷰 1998-08-24(마켓플레이스 1998-08-25 보도)", "[훅] 부시의 고백", v={"cut_by_line": True}, pause_after={"1": 1.3}))
sc.append(S([V(SW, 20, 8)],
    ["그리고 올해, 또 한 명의 대통령이 연준 의장을 고르며 이렇게 말했습니다."],
    [], "백악관 2026-05-22", "[훅] 또 한 명의 대통령"))
sc.append(SOT("nbc", "ws_nbc_trump.mp4", 62.0, 11.6, [],
    "도널드 트럼프", "미국 대통령 · NBC 인터뷰 2026.2", "NBC 뉴스 톰 라마스 인터뷰 2026-02", "[훅] 원음① 올리겠다고 했다면"))
sc.append(S([V(W16, 110, 9), V(W16, 4, 9)],
    ["그렇게 뽑힌 케빈 워시는 9월에 금리를 올렸고, 12월 9일 또 올릴 가능성이 99%입니다.",
     "대통령이 뽑는데, 대통령 뜻대로 되지 않는 자리.",
     "미국 대통령 다섯 명이 이 자리와 싸웠습니다. 그리고 지금, 여섯 번째 싸움이 벌어지고 있습니다."],
    [], "연준 2026-09-16 · CME 페드워치 2026-11-27(99.2%, 찰스 슈왑)", "[훅] 반전 · 약속", v={"cut_by_line": True}, pause_after={"2": 1.0}, hold=0.8))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})
sc.append(PRES("pres4_a_front_calm.mp4", "먼저, 이 자리의 말 한마디가 얼마나 센지부터 보겠습니다.", "[진행자①] 이야기 시작"))

# ───────── 1장 말 한마디의 값 (짧게) ─────────
sc.append(CH(S(["rw_2022_jackson", "rw_2022_lodge", V(PJ, 20, 9)],
    ["2022년 8월 26일, 미국 와이오밍 산속의 잭슨홀.", "연준 의장 제롬 파월이 연단에 섭니다.",
     "연설은 8분 남짓이었습니다. 그 안에, 시장이 가장 듣기 싫어하던 말이 들어 있었습니다."],
    [], "캔자스시티 연준 잭슨홀 심포지엄 2022-08-26(공식 영상)", "[1장] 잭슨홀 2022", v={"cut_by_line": True}), "말 한마디의 값"))
sc.append(SOT("powell22", "fh_powell_jh22_a.mp4", 95.8, 18.0, [],
    "제롬 파월", "당시 연준 의장 · 잭슨홀 2022.8.26", "캔자스시티 연준 잭슨홀 심포지엄 2022-08-26(공식 영상)", "[1장] 원음② 고통"))
sc.append(S([V(PJ2, 60, 8), "il_L261110a_red_screens.jpeg", "il_L261107m_trading_red.jpeg"],
    ["그날 다우 지수는 1,008포인트 떨어졌습니다.", "블룸버그는 그 8분 동안,", "미국 최고 부자들의 재산 780억 달러가 사라졌다고 계산했습니다."],
    [INS(head="파월 연설 뒤 다우 1,008포인트 급락", src="AP · 2022.8.26", line=0, at=0.1, pos="left"),
     INS(head="파월의 8분 연설, 최고 부자 재산 780억 달러 증발", src="블룸버그 · 2022.8.26", line=2, at=0.05, pos="right")],
    "AP(PBS 뉴스아워) 2022-08-26 · 블룸버그 2022-08-26", "[1장] 다우 -1,008", v={"cut_by_line": True}))
sc.append(S([V(CL, 100, 8)],
    ["선거로 뽑히지도 않은 한 사람의 말에, 세계 시장이 흔들립니다.",
     "그런데 대통령은, 이 사람을 마음대로 자를 수 없습니다. 처음부터 그렇게 만들어진 자리이기 때문입니다."],
    [], "", "[R1] 못 자르는 자리"))

# ───────── 2장 대통령이 못 자르는 자리 (지킬섬 → 임기) ─────────
sc.append(CH(S(["rw_1910_station", "rw_1910_platform", "rw_1910_railcar"],
    ["1910년 11월 밤, 뉴저지의 한 기차역.", "남자들이 한 명씩, 서로 모르는 척하며 개인 열차 칸에 오릅니다.",
     "오리 사냥을 간다는 핑계였습니다. 빌린 사냥총을 든 사람도 있었죠."],
    [], "연준 역사(federalreservehistory.org, 2026-11 확인) · 지킬섬 박물관", "[2장] 기차역", v={"cut_by_line": True}), "대통령이 못 자르는 자리"))
sc.append(S([V(JK2, 20, 9), "rw_jekyll_library"],
    ["기차 안에서 그들은 서로 성을 부르지 않았습니다. 넬슨, 해리, 프랭크, 폴. 승무원이 누군지 알아채지 못하게요.",
     "상원 금융위원장과 재무부 차관보, 그리고 월가의 은행가들이었습니다."],
    [INS(img=FR(JK, 52, "fh_aldrich_still"), cap="넬슨 올드리치 · 당시 상원 금융위원장", line=1, at=0.05, pos="right", w=460)],
    "연준 역사 · NPR 플래닛 머니 2013-12-23", "[2장] 이름만 부른 사람들", v={"cut_by_line": True}))
sc.append(S(["rw_jekyll_dock", "rw_jekyll_club", "rw_jekyll_table", V(JK2, 100, 9)],
    ["목적지는 조지아 해안의 지킬섬.", "부자들만 드나들던 사냥 별장입니다.",
     "이곳에서 일주일 동안, 그들은 미국 중앙은행의 설계도를 씁니다.",
     "참석자들은 이 회의가 있었다는 사실을 1930년대까지 인정하지 않았습니다."],
    [], "리치먼드 연준 「Econ Focus」 2015 1분기 · 연준 역사", "[2장] 지킬섬", v={"cut_by_line": True}))
sc.append(S(["rw_1913_signing", V(JK2, 50, 8)],
    ["그리고 1913년 12월 23일, 윌슨 대통령이 연방준비법에 서명합니다.", "연준이 태어난 날입니다."],
    [INS(img=FR(JK2, 118.5, "fh_1913_headline"), cap="1913년 12월 24일 신문 1면", line=0, at=0.45, pos="right", w=460, rot=2.0)],
    "NPR 2013-12-23 · 애틀랜타 연준 「지킬섬과 연준의 탄생」", "[2장] 1913", v={"cut_by_line": True}))
sc.append(S([V(JK, 36, 6), "il_L261118a_conspiracy_wall.png", "il_L261113g_bank_vault_door.jpeg", "il_L261114t_fed.png"],
    ["은행가들이 몰래 모여 설계한 기관.",
     "그래서 100년 넘게 같은 질문이 따라다닙니다. 연준은 누구를 위해 일하는가.",
     "지금도 12개 지역 연준은행의 주주는 민간 은행들입니다.",
     "다만 이 주주들은 금리 결정에 표가 없고, 연준의 이익은 대부분 정부로 넘어갑니다."],
    [], "미 의회조사국 IN10322(2015-10) · 세인트루이스 연준 2015-10-13", "[2장] 누구를 위해 일하는가", v={"cut_by_line": True}))
sc.append(FX("terms", "chain", {"kicker": "연준 의장은 이렇게 뽑힌다", "title": "대통령보다 오래 앉는 자리",
    "nodes": [{"k": "대통령 지명"}, {"k": "상원 승인"}, {"k": "의장 임기 4년"}, {"k": "이사 임기 14년", "hi": True}], "step": 1.4, "dx": 430},
    ["의장은 어떻게 뽑힐까요. 대통령이 지명하고, 상원이 승인합니다. 여기까지는 장관과 같습니다.",
     "다른 건 임기입니다. 의장 임기는 4년, 이사 임기는 14년. 대통령이 연임해도 8년인데, 연준 이사는 그보다 6년을 더 앉아 있습니다."],
    "연준 · FRASER(워시 임기: 의장 2030-05-21, 이사 2040-01-31)", "[2장] 임기", at=[("대통령이 지명", 0), ("상원이 승인", 1), ("의장 임기는 4년", 2), ("이사 임기는 14년", 3)]))
sc.append(S([V(W28, 60, 9)],
    ["대통령이 뽑지만, 마음에 안 든다고 내보낼 수는 없습니다.",
     "그래서 대통령들은, 다른 방법을 썼습니다."],
    [], "", "[R2] 다른 방법"))

# ───────── 3장 대통령 대 의장, 다섯 판 ─────────
sc.append(CH(S(["rw_1951_whitehouse", "rw_1951_cabinet", "rw_1951_desk", "rw_1951_press"],
    ["첫 판은 1951년. 전쟁 중이던 트루먼은 금리를 낮게 묶어 두고 싶었습니다.",
     "1월 31일, 그는 연준 위원 전원을 백악관으로 부릅니다.",
     "위원들은 아무것도 약속하지 않았습니다.",
     "그런데 다음 날 백악관은, 연준이 약속했다고 발표해 버립니다."],
    [], "연준 역사 「트레저리-연준 합의」 · 브루킹스 「1951년 합의란」", "[3장·1판] 트루먼의 발표", v={"cut_by_line": True}), "대통령 대 의장, 다섯 판"))
sc.append(S(["rw_1951_newsroom", V(FV, 2, 8), V(CL, 60, 8)],
    ["연준 이사 에클스는, 회의 기록을 신문사에 넘겨 버립니다.",
     "대통령의 발표가 사실이 아니라는 게 드러났고,",
     "한 달 뒤 연준은 금리를 스스로 정할 권한을 얻습니다."],
    [], "연준 역사 「2차대전에서 합의까지」(에클스가 뉴욕타임스·워싱턴포스트에 전달)", "[3장·1판] 에클스의 기록", v={"cut_by_line": True}))
sc.append(S([V(FV, 12, 8), "rw_1950s_street", "rw_1950s_street_cu"],
    ["트루먼은 의장을 바꿉니다. 새 의장은 재무부 출신 마틴. 내 편이라고 믿었죠.",
     "그런데 마틴도 연준 편에 섰습니다. 몇 년 뒤 뉴욕 길에서 그를 마주친 트루먼은,",
     "딱 한 마디를 했다고 전해집니다.",
     "배신자."],
    [P("“배신자”", s="트루먼 대통령 → 자기가 앉힌 연준 의장에게", line=3, at=0.0)],
    "로버트 브렘너 『Chairman of the Fed』(예일대 출판부 2004) · 연준 역사", "[3장·1판] 배신자", v={"cut_by_line": True}, pause_after={"2": 0.9, "3": 1.6}, hold=1.2))
sc.append(S(["rw_1965_oval", "rw_1965_hospital", V(FV, 30, 6)],
    ["둘째 판. 1965년, 마틴이 금리를 올리려 하자 존슨 대통령이 말합니다.",
     "내일 쓸개 수술을 받는데, 내가 병원에 있는 동안엔 안 올릴 거지?",
     "마틴은 기다렸습니다. 그리고 대통령이 퇴원하자, 올렸습니다."],
    [quote(["내일 쓸개 수술을 받는데,", "입원해 있는 동안엔 안 올릴 거지?"], "존슨 대통령 · 1965 (폴 볼커 회고록)", line=1, at=0.0)],
    "폴 볼커 『Keeping At It』(2018) · 블룸버그 2018-10-24", "[3장·2판] 쓸개 수술", v={"cut_by_line": True}, pause_after={"1": 1.2}))
sc.append(S(["rw_1965_ranchgate", "rw_1965_ranch2", "rw_1965_ranchroom", "rw_1965_walk"],
    ["화가 난 존슨은 그를 텍사스 목장으로 불러들입니다.", "그리고 그를 밀어붙이며,",
     "젊은이들이 전쟁터에서 죽어 가는데 돈을 안 풀어 주느냐고 몰아세웠다고 전해집니다.",
     "마틴은 버텼습니다. 그런데 다음 대통령은, 더 집요했습니다."],
    [], "리치먼드 연준 「Econ Focus」 2016 · 마켓플레이스 2020-10-27", "[3장·2판] 존슨 목장 · [R3] 더 집요한 대통령", v={"cut_by_line": True}))
sc.append(S(["il_L261105g_cin_tv1971.jpeg", "rw_1971_desk", "rw_1971_tape"],
    ["셋째 판. 닉슨은 자기 경제 고문 아서 번스를 의장에 앉힙니다.", "그리고 재선을 앞둔 1971년, 돈을 더 풀라고 거듭 압박합니다.",
     "이 대화는 백악관 녹음테이프에 그대로 남아 있습니다."],
    [], "버턴 에이브럼스 「Journal of Economic Perspectives」 2006 · NPR 2025-02-07", "[3장·3판] 닉슨 테이프", v={"cut_by_line": True}))
sc.append(S(["rw_1971_newsstand", "il_L261105k_cin_desk1969.jpeg", V(FV, 20, 6), "rw_1971_diary"],
    ["번스가 버티자, 백악관은 신문에 이야기를 흘립니다.",
     "연준의 독립을 없애는 안을 검토 중이다.",
     "번스가 월급을 크게 올려 달라고 했다가 거절당했다.",
     "비서실장의 일기엔 이렇게 적혀 있습니다. 번스가 꽤 언짢아했다. 의도한 대로."],
    [INS(head="“연준 독립 없애는 안 검토”", src="백악관이 흘린 이야기 · 1971.7", line=1, at=0.0, pos="left"),
     INS(head="“번스, 월급 인상 요구했다 거절당해”", src="백악관이 흘린 이야기 · 1971.7", line=2, at=0.0, pos="right")],
    "H. R. 홀드먼 일기 1971-07-28(닉슨 도서관) · 에이브럼스 2006", "[3장·3판] 흘린 소문", v={"cut_by_line": True}))
sc.append(S(["il_L261118a_ballot_box.png", "rw_1980_jobline", V(VP, 66, 6)],
    ["번스는 결국 돈을 풀었습니다. 닉슨은 1972년 선거에서 압승합니다.",
     "값은 나라가 치렀습니다. 미국은 10년 가까이 물가에 시달리고,",
     "1980년 3월, 물가 상승률은 14.8%까지 오릅니다."],
    [P("14.8%", s="1980년 3월 미국 물가 상승률", line=2, at=0.25)],
    "에이브럼스 2006 · 미 노동통계국(1980-03 14.8%)", "[3장·3판] 굽힌 대가 · [R4] 누가 끄나", v={"cut_by_line": True}, hold=0.8))
sc.append(S([V(VP, 36, 6), "rw_1979_fednight", "rw_1979_pressroom"],
    ["넷째 판. 그 불을 끄라고 카터 대통령이 앉힌 사람이 폴 볼커입니다.",
     "1979년 10월 6일 토요일 밤, 볼커는 예정에 없던 기자회견을 엽니다.", "물가를 잡을 때까지 돈줄을 죄겠다는 선언이었습니다."],
    [], "연준 역사(볼커의 인플레이션 대책 1979-10)", "[3장·4판] 볼커 토요일 밤", v={"cut_by_line": True}))
sc.append(S(["rw_1980_carlot", "rw_1979_tractors", V(VP, 72, 6), "rw_1980_keys", "rw_1981_guard"],
    ["금리는 20%까지 올랐습니다.", "농민들은 트랙터로 연준 건물을 막아섰고,", "건설업자들은 각목을 우편으로 보냈습니다.",
     "자동차 판매상들은 안 팔린 차 열쇠를 관에 담아 보냈습니다.",
     "볼커에겐 경호원이 붙었고, 무장한 남자가 연준 건물에 들어왔다 붙잡히기도 했습니다."],
    [], "연준 역사(1979-10 대책) · 미국 금융박물관(MOAF) · 윌리엄 그라이더 『Secrets of the Temple』(1987)", "[3장·4판] 각목과 열쇠", v={"cut_by_line": True}))
sc.append(S([V(VP, 44, 6), V(VP, 82, 6), V(VP, 28, 7)],
    ["볼커는 물러서지 않았습니다.", "그리고 카터는 1980년 선거에서 졌습니다.",
     "물가는 3년 뒤 3% 아래로 내려왔습니다. 볼커는 지금, 가장 존경받는 의장으로 남아 있습니다."],
    [], "연준 역사(1979-10 대책) · 미 노동통계국(1983)", "[3장·4판] 버틴 대가", v={"cut_by_line": True}))
sc.append(S([V(GA, 42, 9), "rw_1992_closed", "rw_1992_election", V("fh_greenspan_cbs", 72, 8)],
    ["다섯째 판. 1991년, 부시 대통령은 그린스펀을 의장에 다시 앉힙니다.",
     "경기가 식어 가는데, 부시가 보기에 금리는 너무 천천히 내려갔습니다.",
     "이듬해 부시는 재선에 실패합니다.",
     "그리고 6년 뒤 처음에 들으신 그 말을 합니다. 그를 다시 앉혔는데, 실망했다고요."],
    [], "부시 대통령 기록관(1991-07 재지명) · A&E 인터뷰 1998-08-24(마켓플레이스)", "[3장·5판] 부시와 그린스펀 · [콜백] 훅", v={"cut_by_line": True}))
sc.append(S(["rw_fed_hall", "rw_fed_sunrise", "il_L261118a_scale_dark.png"],
    ["다섯 판을 나란히 놓으면 무늬가 보입니다.", "의장이 굽히면, 대통령은 이기고 나라가 값을 치렀습니다.",
     "의장이 버티면, 대통령이 값을 치렀습니다."],
    [], "", "[R5] [정리] 다섯 판의 무늬", v={"cut_by_line": True}, pause_after={"2": 0.8}))
sc.append(FX("burnsvolcker", "vs2", {"hl_style": "pop", "kicker": "연준 의장이라면 누구나 아는 두 이름", "title": "굽힌 의장, 버틴 의장", "items": [
        {"k": "아서 번스", "big": "굽힘", "sub": "70년대 물가의 주범으로"},
        {"k": "폴 볼커", "big": "버팀", "sub": "가장 존경받는 의장으로", "hi": True}],
        "foot": "에이브럼스 2006 · 연준 역사"},
    ["굽힌 의장은 70년대 물가의 주범으로, 버틴 의장은 영웅으로.",
     "연준 의장이라면 누구나 이 두 이름을 압니다. 번스, 그리고 볼커."],
    "에이브럼스 2006 · 연준 역사(1979-10)", "[정리] 번스 vs 볼커", hl=[("굽힌 의장", 0), ("버틴 의장", 1), ("번스,", 0), ("그리고 볼커", 1)]))

# ───────── 4장 여섯 번째 판 ─────────
sc.append(CH(S([V(TP, 60, 9)],
    ["그런데 이야기는 여기서 끝이 아닙니다. 2017년, 트럼프도 자기 손으로 파월을 의장에 앉혔습니다.",
     "2년 뒤, 파월이 금리를 빨리 내리지 않자 이렇게 씁니다.",
     "우리의 더 큰 적은 누구인가. 제이 파월인가, 시진핑 주석인가."],
    [quote(["우리의 더 큰 적은 누구인가,", "제이 파월인가, 시진핑 주석인가?"], "트럼프 · 2019.8.23 트위터", line=2, at=0.0)],
    "백악관 2017-11-02 · CNBC·로이터 2019-08-23", "[가짜 결말] [4장] 트럼프와 파월", pause_after={"2": 1.3}), "여섯 번째 판"))
sc.append(S([V(SW, 90, 9), V(SW, 30, 8)],
    ["트럼프는 이 싸움을 직접 겪은 사람입니다. 그래서 이번엔, 말을 들을 사람을 골랐다고 믿었습니다.",
     "그런데 워시도, 이 역사를 누구보다 잘 아는 사람입니다."],
    [], "AP 2026-01-30", "[다리] 트럼프도 알고 워시도 안다", v={"cut_by_line": True}, pause_after={"1": 0.8}))
sc.append(SOT("swear35", "ws_swear_tr.mp4", 45.6, 4.6, [],
    "도널드 트럼프", "미국 대통령 · 워시 취임식 2026.5.22", "백악관 워시 의장 취임식 2026-05-22", "[4장] 원음③ 서른다섯 살"))
sc.append(S(["rw_2008_floor", "rw_2008_boxes", "il_L261117n_empty_desks.png"],
    ["서른다섯에 최연소 연준 이사. 2년 뒤 금융위기를 맨 앞에서 겪습니다.",
     "위기 뒤 연준이 돈을 더 풀기로 하자, 거의 혼자 의문을 제기했고,", "2011년 연준을 떠났습니다."],
    [], "유대인 가상도서관(워시 약력) · 블룸버그 2011-02-10", "[4장] 2006~2011", v={"cut_by_line": True}))
sc.append(S(["rw_lauder_counter", V(TRS, 70, 8)],
    ["아내는 화장품 회사 에스티 로더 집안의 제인 로더,", "장인 로널드 로더는 트럼프의 대학 동창이자 오랜 후원자입니다."],
    [INS(head="워시의 부인 제인 로더, 에스티 로더 가문 상속녀", src="로이터 · 2026.5.22", line=0, at=0.1, pos="left"),
     INS(head="장인 로널드 로더, 트럼프의 와튼 동창이자 오랜 후원자", src="포춘 · AP · 2026.1.30", line=1, at=0.1, pos="right")],
    "로이터 2026-05-22 · 포춘·AP 2026-01-30", "[4장] 아내·장인", v={"cut_by_line": True}))
sc.append(S([V(TRS, 10, 8)],
    ["트럼프에겐 가까운 사람이었습니다. 그런데 청문회에서 워시는 이렇게 말합니다."],
    [], "AP 2026-01-30", "[4장] 지명"))
sc.append(SOT("hearing", "ws_hearing_never.mp4", 5.0, 15.6, [],
    "케빈 워시", "연준 의장 후보 · 상원 인준 청문회 2026.4.21", "상원 은행위원회 인준 청문회 2026-04-21", "[4장] 원음④ 약속한 적 없다"))
sc.append(S([V(W16, 0, 4)],
    ["그리고 9월 16일. 연준이 3년 만에 금리를 올립니다.",
     "12명 전원 찬성. 워시도 찬성했습니다. 중간선거를 7주 앞둔 날이었습니다."],
    [P("12 대 0", s="만장일치 인상 · 워시도 찬성", line=1, at=0.1)],
    "블룸버그 2026-09-16 · 내셔널 모기지 뉴스 2026-09-16", "[4장] 인상"))
sc.append(SOT("hike", "ws_fomc0916_c.mp4", 30.0, 23.0, [],
    "케빈 워시", "연준 의장 · 기자회견 2026.9.16", "연준 FOMC 기자회견 2026-09-16(공식 영상)", "[4장] 원음⑤ 기준이 충족되지 않았다"))
sc.append(S(["ai_p1117_trump_arms_red_tie.jpeg", V(TRF, 40, 6)],
    ["모두가 트럼프의 폭발을 기다렸습니다.", "그런데 그날 밤 공항에서, 트럼프는 워시를 욕하지 않았습니다."],
    [], "", "[4장] 트럼프의 반응", v={"cut_by_line": True}))
sc.append(SOT("tr0916", "ws_tr0916_fullc.mp4", 25.6, 10.4, [],
    "도널드 트럼프", "미국 대통령 · 샬럿 공항 2026.9.16", "백악관 풀 기자단 2026-09-16(UCSB 대통령 기록) · 샬럿 공항", "[4장] 원음⑥ 적대적인 이사회"))
sc.append(S(["ai_p1117_trump_steeple.jpeg", "il_L261118a_revolving_door.png", "il_L261118a_boardroom_seven.png"],
    ["워시 대신 이사회를 겨눈 겁니다. 10월엔 워시가 반대표를 던졌어야 했다고 했고,",
     "연준 이사 리사 쿡을 내보내는 절차를 시작하겠다고 했습니다.", "의장이 아니라, 의장을 둘러싼 표를 바꾸겠다는 압박입니다."],
    [], "블룸버그 2026-10-01 · CNBC 2026-10-02", "[4장] 압박", v={"cut_by_line": True}))
sc.append(S([V(W28, 20, 11)],
    ["10월 28일. 연준은 금리를 올리지 않았습니다.",
     "물가는 그대로 높았습니다. 달라진 건 날짜뿐입니다.",
     "선거 6일 전이었습니다."],
    [P("선거 6일 전", s="금리 동결 · 10월 28일", line=2, at=0.0)],
    "연준 2026-10-28", "[4장] 동결", pause_after={"1": 0.5, "2": 1.2}, hold=0.8))
sc.append(S(["il_L261119t_ballot_stack.png", "il_L261107m_capitol_dawn.jpeg", "il_L261118a_chain_links.png"],
    ["굽힌 걸까요. 그런데 11월 3일 중간선거에서 민주당이 상원과 하원을 모두 가져갑니다.",
     "연준 이사는 상원이 승인합니다. 이사회를 바꾸려던 트럼프의 길이 막혔고,",
     "워시를 묶고 있던 줄이 풀렸습니다."],
    [], "NPR 2026-11-03 · 블룸버그 2026-11-04 · 아메리칸 뱅커 2026-11-04", "[4장] 선거", v={"cut_by_line": True}))
sc.append(PRES("pres4_d_hands.mp4", "그럼 워시는 번스의 길을 갈까요, 볼커의 길을 갈까요. 답은 그가 의장이 되기 전에 해 둔 말에 있습니다.", "[진행자②] 번스인가 볼커인가"))
sc.append(S(["il_L261121j_storm_skyline.png", "rw_fed_storm", "il_L261118a_office_tower_lights.png"],
    ["워시는 연준 밖에서, 연준을 가장 세게 비판해 온 사람입니다.",
     "연준이 돈을 풀수록 자산 가진 사람만 부자가 된다.",
     "그는 이걸, 거꾸로 된 로빈 후드라고 불렀습니다."],
    [INS(head="워시 “양적완화는 거꾸로 된 로빈 후드”", src="브루킹스 연구소 · 2015.6", line=2, at=0.0, pos="left")],
    "브루킹스 허친스 센터 2015-06-10", "[4장] 비판자 워시 · [콜백] 누구를 위해", v={"cut_by_line": True}))
sc.append(SOT("cnbc2", "ws_cnbc25_b.mp4", 69.0, 20.0, [],
    "케빈 워시", "전 연준 이사 · CNBC 스쿼크 박스 2025.7.17", "CNBC 「스쿼크 박스」 2025-07-17", "[4장] 원음⑦ 연준은 고장 났다"))
sc.append(SOT("regime", "ws_cnbc25_c.mp4", 8.2, 12.0, [],
    "케빈 워시", "전 연준 이사 · CNBC 스쿼크 박스 2025.7.17", "CNBC 「스쿼크 박스」 2025-07-17", "[4장] 원음⑧ 정권 교체"))
sc.append(S([V(W29, 40, 9)],
    ["연준을 통째로 바꾸겠다는 겁니다. 그리고 같은 자리에서, 본보기로 한 사람을 꼽습니다."],
    [], "CNBC 「스쿼크 박스」 2025-07-17", "[4장] 본보기"))
sc.append(SOT("volcker", "ws_cnbc25_c.mp4", 85.6, 11.4, [],
    "케빈 워시", "전 연준 이사 · CNBC 스쿼크 박스 2025.7.17", "CNBC 「스쿼크 박스」 2025-07-17", "[4장] 원음⑨ 볼커는 정권 교체를 했다"))
sc.append(S(["il_L261105g_cin_fedbuilding.jpeg"],
    ["여기서부터는 밸류노트의 해석입니다. 워시가 닮고 싶은 사람은, 번스가 아니라 볼커입니다."],
    [], "", "[해석] 번스가 아니라 볼커"))
sc.append(S([V(W28, 90, 9), V(SW, 0, 10), "rw_blueprint"],
    ["그런데 연준을 바꾸려면 먼저 증명해야 합니다. 나는 대통령의 사람이 아니라고요.",
     "대통령 말을 듣는 의장이 연준을 바꾸자고 하면, 개혁이 아니라 장악으로 들리니까요.",
     "그래서 금리를 올려 볼커처럼 보이는 것. 그게 큰 그림의 첫 단계입니다."],
    [P("번스가 아니라 볼커", s="그다음은 금리가 아니라 연준을 바꾼다 · 밸류노트의 해석", line=2, at=0.0, color="gold")],
    "", "[해석] 큰 그림의 순서", v={"cut_by_line": True}, hold=0.8))

# ───────── 결말: 시계가 다르다 ─────────
sc.append(CH(S([V(W16, 60, 7), "rw_clock_capitol", "rw_clock_hall", "il_L261113g_fed_dusk.jpeg", "rw_calendar_desk"],
    ["대통령이 뽑은 의장이 등을 돌리는 건, 성격 때문이 아닙니다. 시계가 다르기 때문입니다.",
     "대통령의 시계는 다음 선거에 맞춰져 있습니다.",
     "의장의 시계는, 훗날 자기 이름이 번스로 남느냐 볼커로 남느냐에 맞춰져 있습니다.",
     "그래서 금리가 어디로 갈지 알고 싶다면,",
     "대통령의 말이 아니라, 의장의 달력을 봐야 합니다."],
    [], "", "[결말] 시계가 다르다", v={"cut_by_line": True}, pause_after={"0": 0.6, "2": 0.6, "4": 0.8}), "시계가 다르다"))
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
sc.append(S([V(JK, 70, 8), V(JK, 42, 6), V("ws_nbc_trumpc", 20, 8)],
    ["카터는 볼커를 앉히고 졌고, 부시는 그린스펀 때문에 졌다고 말했습니다.",
     "대통령도 갈아치우는 이 힘은, 미국을 지키는 장치일까요. 기득권을 지키는 장치일까요.",
     "그리고 워시가 볼커의 길을 간다면, 그 값은 다음 선거에서 누가 치르게 될까요."],
    [], "연준 역사 · A&E 인터뷰 1998-08-24", "[마무리] [북엔드] [콜백] 부시 · 누가 값을 치르나", v={"cut_by_line": True}))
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


base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "트럼프도 못 자르는 연준 의장 케빈 워시 | 대통령 5명과 싸운 자리, 12월 9일 또 금리를 올린다"
spec.update({
 "id": "L261205-warsh", "company": "FED", "no_data": True, "series": "", "plan": "P261205-warsh",
 "scheduled_at": "2026-12-01T17:30:00+09:00", "manual": True, "qa_rev": 22,
 "opening": "부시의 고백(금리를 더 내렸다면 재선됐을 것) → 트럼프 원음 → 그렇게 뽑힌 워시가 금리를 올렸다 → 대통령 다섯 명이 이 자리와 싸웠다",
 "hook_type": "전직 대통령의 고백 + 인물 원음 + 반전",
 "endscreen_target": "L261126-son", "endscreen_also": "L261204-rate",
 "title": TITLE,
 "doc_title": "대통령 대 연준 의장",
 "title_en": "The job that can cost a US president his job: five presidents vs. the Fed chair, and now Trump vs. Kevin Warsh",
 "description_head": "트럼프는 금리를 내려 줄 사람이라며 케빈 워시를 연준 의장에 앉혔습니다. 그런데 워시는 9월에 금리를 올렸고, 12월 9일 또 올릴 가능성이 높습니다. 그리고 트럼프는 그를 마음대로 내보낼 수 없습니다.\n처음 있는 일이 아닙니다. 1998년 부시 전 대통령은 금리를 더 과감히 내렸다면 재선됐을 거라며, 자기 손으로 다시 앉힌 연준 의장을 탓했습니다. 대통령이 뽑지만 대통령 뜻대로 되지 않는 자리. 트루먼의 거짓 발표와 '배신자', 존슨의 쓸개 수술과 목장, 닉슨이 흘린 월급 소문, 볼커에게 날아든 각목과 차 열쇠, 그리고 부시까지. 대통령 다섯 명과 연준 의장의 싸움을 따라가면, 트럼프가 뽑은 케빈 워시가 12월 9일 왜 또 금리를 올리려 하는지가 보입니다. 연준은 누구를 위해 일하는가라는 100년 묵은 질문과, 그 연준을 가장 세게 비판해 온 워시 본인의 말도 함께 봅니다.\n\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 썸네일과 일부 재연 장면은 AI로 생성한 이미지입니다. 선거 결과의 원인에 대한 평가는 당사자 발언과 연구를 인용한 것이며, 해석은 제작진의 의견입니다.",
 "description_en": "In 1998 George H. W. Bush said he would have been reelected had rates been cut faster, and blamed the Fed chair he had reappointed. Five presidents fought the Fed chair: Truman, Johnson, Nixon, Carter, Bush. Now Trump and Kevin Warsh. Thumbnail and some reenactment stills are AI-generated. Interpretation is labeled as ours. Not investment advice.",
 "pinned_comment": "워시는 번스의 길을 갈까요, 볼커의 길을 갈까요?\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 원음: 연준 FOMC 기자회견 2026.7·9·10, 잭슨홀 2026, 상원 인준 청문회 2026.4, CNBC 2025.7, NBC 2026.2, 백악관 2026.5. 숫자 기준 2026년 11월 27일. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["대통령 다섯 명과 연준 의장의 싸움", "워시는 번스인가 볼커인가", "12월 9일에 볼 것 세 가지"],
 "viewer_question": "대통령이 뽑은 연준 의장은 왜 대통령 뜻대로 움직이지 않나",
 "tags": ["케빈 워시", "워시", "연준", "금리 인상", "트럼프", "12월 9일", "FOMC", "연준 의장", "미국 금리", "중간선거", "파월"],
 "search_keywords": ["케빈 워시", "연준 금리 인상", "12월 FOMC", "트럼프 연준", "미국 금리"],
 "sources": ["A&E 인터뷰 1998-08-24(마켓플레이스)", "연준 역사 「트레저리-연준 합의」", "폴 볼커 『Keeping At It』(블룸버그 2018-10-24)", "홀드먼 일기 1971-07-28(닉슨 도서관)", "에이브럼스 JEP 2006", "연준 FOMC 기자회견 2026-07-29·09-16·10-28", "캔자스시티 연준 잭슨홀 2026-08-28", "상원 은행위 2026-04-21", "CNBC 2025-07-17", "NBC 2026-02", "백악관 2026-05-22", "백악관 풀 기자단 2026-09-16", "포춘 2026-01-30·01-31·09-17", "로이터 2026-02-01", "블룸버그 2026-09-16·10-01·11-04", "NPR 2026-11-03", "아메리칸 뱅커 2026-11-04", "로이터 칼럼 2026-11-16", "찰스 슈왑 2026-11-27", "워싱턴 이그재미너 2026-07-10", "24/7 월스트리트 2026-10-16"],
 "format_note": "2026-11-29 23:12 대표 '트럼프가 뽑은 케빈이 그리고 있는 큰 그림, 음모론 쪽으로' — 인물(워시) 한 질문으로 끝까지, Just In Time식 스토리텔링, 원음 자막만, 진행자 컷 2회, 해석 분리",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-11-29 — 썸네일은 drafts/L261205-warsh_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "ws_thumb_warsh_smile.png", "focus_x": 0.6, "l1": "트럼프도 못 자르는", "l2": "단 한 사람", "pos": "left"},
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
