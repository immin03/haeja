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

CROP = {"ws_swear_a": "crop=iw:ih*0.64:0:ih*0.12,split[a][b];[a]scale=1280:720,boxblur=24[bg];[b]scale=1280:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,", "ws_swear_tr": "crop=iw:ih*0.76:0:0,split[a][b];[a]scale=1280:720,boxblur=24[bg];[b]scale=1280:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"}   # RSBN 아래 뉴스 띠·로고 빼고 위아래는 흐린 배경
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
def FX(name, mode, cfg, lines, src="", note="", hl=None, at=None, sketch=None):
    if hl: cfg = dict(cfg, hl=_hl(lines, hl))
    if at: cfg = dict(cfg, at=[t for t, _ in _hl(lines, at)])
    sec = sum(len(l.replace(' ', '')) for l in lines) / 6.1 + 0.6 * len(lines) + 1.2
    json.dump({"page": "fx_bw.html", "mode": mode, "secs": round(sec + 1.5), "cfg": cfg}, open(GL + name + '.json', 'w'), ensure_ascii=False, indent=1)
    clip = f"globe_L261205w_fx_{name}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": True, "doc_cine": True},
            "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}

W16 = "ws_fomc0916_a"; W29 = "ws_fomc0729_a"; W28 = "ws_fomc1028_a"; SW = "ws_swear_a"; TRS = "ws_swear_tr"; JHF = "ws_jh_fox"; TRF = "ws_tr0916_fullc"
sc = []
# ───────── 훅 ─────────
sc.append(SOT("nbc", "ws_nbc_trump.mp4", 62.0, 11.6, [],
    "도널드 트럼프", "미국 대통령 · NBC 인터뷰 2026.2", "NBC 뉴스 톰 라마스 인터뷰 2026-02", "[훅] 원음① 올리겠다고 했다면"))
sc.append(S([V(SW, 20, 8), V(W16, 110, 9)],
    ["방금 들으신 건 트럼프 대통령의 말입니다. 그렇게 뽑힌 남자가, 연준 의장 케빈 워시입니다.",
     "그런데 이상하지 않습니까. 그 남자가 9월에 금리를 올렸습니다. 그리고 12월 9일, 또 올릴 가능성이 99%입니다."],
    [],
    "백악관 2026-05-22 · 연준 2026-09-16 · CME 페드워치 2026-11-27(99.2%, 찰스 슈왑)", "[훅] 이 남자 · 반전", v={"cut_by_line": True}))
sc.append(FX("hook_cal", "timeline", {"kicker": "날짜를 보면", "title": "선거 전엔 멈추고, 선거 뒤엔 올린다", "fs": 1.1,
    "points": [{"date": "9월 16일", "v": 2, "big": "9.16 인상", "sub": "선거 7주 전", "up": True},
               {"date": "10월 28일", "v": 2, "big": "10.28 동결", "sub": "선거 6일 전", "up": False},
               {"date": "11월 3일", "v": 1, "big": "11.3 선거", "sub": "트럼프 패배", "up": True},
               {"date": "12월 9일", "v": 3, "big": "12.9 인상?", "sub": "시장 99%", "up": False, "color": "red"}],
    "note": "자료: 연준 · AP · CME 페드워치"},
    ["더 이상한 건 날짜입니다. 선거 6일 전에는 금리를 올리지 않았습니다. 그리고 트럼프가 선거에서 지자, 다시 올리려 합니다.",
     "왜 하필 지금일까요. 트럼프가 뽑은 이 남자, 대체 무슨 그림을 그리고 있는 걸까요."],
    "연준 2026-10-28 · NPR 2026-11-03 · CME 페드워치", "[훅] 왜 하필 지금 · 질문"))
sc.append(S([V(W16, 4, 9)],
    ["워시 본인의 말을 날짜순으로 따라가 보면, 트럼프도 몰랐던 큰 그림이 보입니다."],
    [], "", "[약속] 날짜순으로 따라간다"))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})
sc.append(PRES("pres7_calm.mp4", "먼저, 케빈 워시가 어떤 사람인지부터 보겠습니다.", "[진행자①] 이야기 시작"))

# ───────── 가장 젊었던 남자 ─────────
sc.append(CH(S([V(TRS, 0, 6)],
    ["취임식 날, 트럼프는 워시를 이렇게 소개했습니다."],
    [], "백악관 2026-05-22", "[약력] 소개"), "가장 젊었던 남자"))
sc.append(SOT("swear35", "ws_swear_tr.mp4", 45.6, 4.6, [],
    "도널드 트럼프", "미국 대통령 · 워시 취임식 2026.5.22", "백악관 워시 의장 취임식 2026-05-22", "[약력] 원음② 서른다섯 살"))
sc.append(S(["il_L261116p_bank_boardroom", "il_L261121j_storm_skyline", "il_L261117n_empty_desks"],
    ["2006년, 서른다섯 살. 연준 역사상 가장 젊은 이사였습니다. 그 전엔 부시 대통령의 경제 보좌관이었죠.",
     "2년 뒤 금융위기가 터집니다. 그런데 그때 워시는 돈을 푸는 쪽이 아니었습니다. 돈을 너무 많이 풀면 탈이 난다고 경고하는 쪽이었습니다.",
     "2011년, 그는 연준을 떠납니다. 돈 풀기에 대한 항의의 뜻도 있었다고 로이터는 전했습니다."],
    [], "야후 파이낸스 2026-01 · 로이터 2026-02-01", "[약력] 2006~2011", v={"cut_by_line": True}))
sc.append(S(["il_L261105h_handshake", "il_L261118a_seven_chairs"],
    ["워시의 아내는 제인 로더. 화장품 회사 에스티 로더 집안의 딸입니다.",
     "장인 로널드 로더는 트럼프의 대학 동창이고, 수십 년 된 친구이자 후원자입니다."],
    [], "포춘 2026-01-30 · AP 2026-01-30", "[약력] 장인", v={"cut_by_line": True}))
sc.append(S(["il_L261105h_chess"],
    ["여기까지 보면 워시는 타고난 트럼프 사람처럼 보입니다.",
     "그런데 트럼프는 이 남자를 한 번 버린 적이 있습니다."],
    [], "", "[R1] 한 번 버렸다"))

# ───────── 한 번 떨어진 남자 ─────────
sc.append(CH(S(["il_L261110a_empty_chair", "il_L261118a_deadline_clock"],
    ["2017년, 트럼프의 첫 임기. 연준 의장 후보에 워시가 올랐습니다.",
     "트럼프가 고른 사람은 제롬 파월이었습니다. 워시가 떨어진 이유 가운데 하나는, 그 자리에 앉기엔 너무 어려 보인다는 것이었습니다."],
    [], "AOL·뉴욕포스트 2026-01-30", "[2017] 탈락", v={"cut_by_line": True}), "한 번 떨어진 남자"))
sc.append(S(["il_L261105g_cin_capitol"],
    ["그런데 트럼프는 자기가 뽑은 파월과 곧 틀어졌습니다. 금리를 내리라는 요구를 파월이 듣지 않았기 때문입니다.",
     "그리고 8년 동안, 워시는 밖에서 기다렸습니다."],
    [], "", "[2017] 8년"))
sc.append(S(["il_L261118a_revolving_door"],
    ["2025년 여름, 워시는 방송에 나와 지금의 연준을 정면으로 비판합니다."],
    [], "CNBC 「스쿼크 박스」 2025-07-17", "[변신] 비판"))
sc.append(SOT("cnbc2", "ws_cnbc25_b.mp4", 69.0, 20.0, [],
    "케빈 워시", "전 연준 이사 · CNBC 스쿼크 박스 2025.7.17", "CNBC 「스쿼크 박스」 2025-07-17", "[변신] 원음③ 연준은 고장 났다"))
sc.append(S(["il_L261114t_capitol_night"],
    ["같은 해 워시는 금리를 내려야 한다는 말도 하기 시작합니다. 평생 물가를 걱정하던 사람이었는데요.",
     "민주당의 엘리자베스 워런 상원의원은 이렇게 봤습니다. 워시가 자리를 얻으려고 생각을 바꿨다는 겁니다.",
     "진심이 바뀐 걸까요, 면접용 답안이었을까요. 이 질문을 기억해 두시기 바랍니다."],
    [], "내셔널 모기지 뉴스 2025 · 포춘 2026-01-31", "[변신] 의심 · [R2]"))

# ───────── 합격 ─────────
sc.append(CH(S([V(TRS, 10, 8), V(TRS, 60, 8)],
    ["2026년 1월 30일, 트럼프가 워시를 지명합니다.",
     "트럼프는 워시가 역대 가장 위대한 연준 의장 중 한 명이 될 거라고 썼습니다. 9년 전엔 어려 보여서 떨어뜨렸던 그 얼굴입니다."],
    [quote(["가장 위대한 연준 의장 중 한 명,", "어쩌면 최고"], "트럼프 · 2026.1.30 소셜미디어", line=1, at=0.15)],
    "AP·포춘 2026-01-30", "[지명] 1월 30일 · [콜백] 2017 탈락", v={"cut_by_line": True}), "합격"))
sc.append(S(["il_L261105g_cin_tv1971"],
    ["민주당은 반발했습니다. 워런 의원은 이 지명이 트럼프가 연준을 손에 넣으려는 계획의 한 단계라고 했습니다.",
     "4월 인준 청문회에서, 워시는 이렇게 답했습니다."],
    [], "보스턴 글로브 2026-01-30 · 상원 은행위 2026-04-21", "[지명] 반대편"))
sc.append(SOT("hearing", "ws_hearing_never.mp4", 5.0, 15.6, [],
    "케빈 워시", "연준 의장 후보 · 상원 인준 청문회 2026.4.21", "상원 은행위원회 인준 청문회 2026-04-21", "[지명] 원음④ 약속한 적 없다"))
sc.append(S([V(SW, 0, 10), V(SW, 90, 9)],
    ["5월 22일, 백악관. 트럼프 옆에서 워시가 취임 선서를 합니다.",
     "트럼프가 8년을 기다려 앉힌 연준 의장. 그렇게 보였습니다. 첫 기자회견 전까지는요."],
    [], "백악관 2026-05-22", "[R3] 첫 기자회견 전까지는", v={"cut_by_line": True}))

# ───────── 입을 닫은 의장 ─────────
sc.append(CH(S([V(W29, 0, 9), "il_L261107m_hourglass"],
    ["6월, 첫 기자회견. 워시는 금리 얘기보다 먼저 연준의 말을 줄였습니다.",
     "회의 뒤에 내는 발표문을 크게 줄이고, 다음에 금리를 어떻게 할지 미리 알려 주던 문장을 없앴습니다."],
    [], "AP 2026-06(WTOP 게재)", "[침묵] 첫 기자회견", v={"cut_by_line": True}), "입을 닫은 의장"))
sc.append(S(["il_L261110a_red_screens", "il_L261118a_storm_city"],
    ["시장은 그동안 연준의 힌트를 보고 움직였습니다. 그 힌트가 사라진 겁니다.",
     "워시가 무슨 생각을 하는지, 트럼프도 시장도 알 수 없게 됐습니다. 그리고 7월, 그는 이렇게 못 박습니다."],
    [], "", "[침묵] 왜 중요한가", v={"cut_by_line": True}))
sc.append(SOT("target2", "ws_fomc0729_a.mp4", 85.6, 27.6, [],
    "케빈 워시", "연준 의장 · 기자회견 2026.7.29", "연준 FOMC 기자회견 2026-07-29(공식 영상)", "[침묵] 원음⑤ 목표는 2%뿐"))
sc.append(S(["il_L261116p_gas_plant_us"],
    ["그 사이 물가는 계속 올랐습니다. 이란 전쟁으로 기름값이 뛰었고, 7월 물가 상승률은 4.2%였습니다. 연준 목표의 두 배가 넘습니다."],
    [], "워싱턴 이그재미너 2026-07-10", "[침묵] 물가"))
sc.append(S([V(JHF, 10, 9), V(JHF, 100, 9)],
    ["8월 잭슨홀 연설에서는 한 걸음 더 나갑니다. 물가가 목표로 가고 있다는 확신이 없으면, 연준이 할 일이 남았다고 했습니다.",
     "금리를 내리겠다던 남자의 입에서, 정반대의 말이 나오기 시작했습니다. 그리고 19일 뒤, 말은 행동이 됩니다."],
    [], "캔자스시티 연준 잭슨홀 심포지엄 2026-08-28 · NPR 녹취", "[R4] 말은 행동이 된다", v={"cut_by_line": True}))

# ───────── 배신의 날 ─────────
sc.append(CH(S([V(W16, 0, 4)],
    ["9월 16일. 연준이 금리를 올렸습니다. 3년 만에 처음입니다.",
     "표결은 12명 전원 찬성이었습니다. 워시도 찬성했습니다. 중간선거를 7주 앞둔 날이었습니다."],
    [P("12 대 0", s="만장일치 인상 · 워시도 찬성", line=1, at=0.35)],
    "블룸버그 2026-09-16 · 내셔널 모기지 뉴스 2026-09-16", "[9월] 인상"), "배신의 날"))
sc.append(SOT("hike", "ws_fomc0916_c.mp4", 30.0, 23.0, [],
    "케빈 워시", "연준 의장 · 기자회견 2026.9.16", "연준 FOMC 기자회견 2026-09-16(공식 영상)", "[9월] 원음⑥ 기준이 충족되지 않았다"))
sc.append(S(["ai_p1117_trump_arms_red_tie.jpeg"],
    ["모두가 트럼프의 폭발을 기다렸습니다. 파월에게는 해고하겠다는 말까지 했던 사람이니까요.",
     "그런데 그날 밤 공항에서, 트럼프는 워시를 욕하지 않았습니다."],
    [], "", "[9월] 트럼프의 반응"))
sc.append(SOT("tr0916", "ws_tr0916_full.mp4", 25.6, 10.4, [],
    "도널드 트럼프", "미국 대통령 · 샬럿 공항 2026.9.16", "백악관 풀 기자단 2026-09-16(UCSB 대통령 기록) · 샬럿 공항", "[9월] 원음⑦ 적대적인 이사회"))
sc.append(S([V(TRF, 62, 8), "il_L261114t_two_chairs"],
    ["여기서 두 사람의 말이 갈립니다.",
     "워시의 설명은 이렇습니다. 물가가 높아서 올렸다. 트럼프의 설명은 다릅니다. 워시는 올리기 싫었는데, 이사회에 표가 모자라서 끌려갔다.",
     "그날 기자회견에서 한 기자가 워시에게 물었습니다. 트럼프 대통령에게 전할 말이 있느냐고요."],
    [], "", "[9월] 두 개의 설명", v={"cut_by_line": True}))
sc.append(SOT("msg", "ws_fomc0916_msg.mp4", 10.0, 14.0,
    ["트럼프 대통령에게 전할 말은 무엇입니까?", "대통령과의 대화에 대해서는 드릴 말씀이 없습니다."],
    "케빈 워시", "연준 의장 · 기자회견 2026.9.16", "연준 FOMC 기자회견 2026-09-16(공식 영상) · 미디어아이트", "[9월] 원음⑧ 답하지 않는다"))
sc.append(S(["il_L261118a_conspiracy_wall"],
    ["부인도 인정도 하지 않았습니다.",
     "둘 중 한 사람은 사실과 다른 말을 하고 있습니다. 누구일까요. 답의 실마리는 6주 뒤에 나옵니다."],
    [], "", "[R5] 누가 사실과 다른가"))

# ───────── 선거 6일 전 ─────────
sc.append(CH(S(["ai_p1117_trump_steeple.jpeg", "il_L261118a_boardroom_seven"],
    ["10월 1일, 트럼프의 말이 조금 달라집니다. 워시가 반대표를 던졌어야 했다고 말한 겁니다.",
     "다음 날에는 연준 이사 리사 쿡을 내보내는 절차를 시작하겠다고 했습니다. 이사회를 바꾸겠다는 뜻입니다."],
    [], "블룸버그 2026-10-01 · CNBC 2026-10-02", "[10월] 압박", v={"cut_by_line": True}), "선거 6일 전"))
sc.append(S([V(W28, 8, 9)],
    ["10월 28일. 연준은 금리를 올리지 않았습니다.",
     "물가는 그대로 높았습니다. 달라진 건 날짜뿐입니다. 선거 6일 전이었습니다."],
    [P("선거 6일 전", s="금리 동결 · 10월 28일", line=1, at=0.6)],
    "연준 2026-10-28", "[10월] 동결"))
sc.append(S([V(W28, 30, 9)],
    ["그날 뉴욕타임스 기자가 정면으로 물었습니다. 물가는 그대로고 동료들도 12월 인상에 찬성하는 분위기인데, 왜 지금 올리지 않느냐고요."],
    [], "연준 FOMC 기자회견 2026-10-28 속기록", "[10월] 질문"))
sc.append(SOT("why", "ws_fomc1028_why.mp4", 40.0, 16.0,
    ["물가를 잡는 건 달력의 특정 날짜 문제가 아닙니다.", "어떤 숫자 하나의 문제도 아닙니다."],
    "케빈 워시", "연준 의장 · 기자회견 2026.10.28", "연준 FOMC 기자회견 2026-10-28(공식 영상)", "[10월] 원음⑨ 날짜 문제가 아니다"))
sc.append(S(["il_L261118a_hook_chess_night"],
    ["이번엔 반대쪽에서 의심이 나왔습니다. 워시가 선거를 앞두고 트럼프를 봐준 것 아니냐.",
     "로이터 칼럼은 워시의 답이 설득력이 없었다고 썼습니다. 워시는 정치적 고려는 없었다고 강하게 부인했습니다."],
    [], "로이터 칼럼(에지 말레이시아 게재) 2026-11-16", "[10월] 반대쪽 의심"))
sc.append(S(["il_L261119t_two_chairs_one_man"],
    ["9월엔 트럼프를 거슬렀고, 10월엔 트럼프를 도운 것처럼 보입니다.",
     "도대체 무슨 계산일까요. 그리고 6일 뒤, 판 전체가 뒤집힙니다."],
    [], "", "[R6] 판이 뒤집힌다"))

# ───────── 판이 뒤집힌 밤 ─────────
sc.append(CH(S(["il_L261119t_ballot_stack", "il_L261107m_capitol_dawn"],
    ["11월 3일, 중간선거. 민주당이 하원과 상원을 모두 가져갔습니다.",
     "상원에서만 일곱 석이 넘어갔습니다. 텍사스, 사우스캐롤라이나 같은 공화당 텃밭까지요."],
    [], "NPR 2026-11-03 · AP", "[선거] 11월 3일", v={"cut_by_line": True}), "판이 뒤집힌 밤"))
sc.append(FX("seats", "chain", {"kicker": "연준 이사가 되려면", "title": "상원의 문이 닫혔다",
    "nodes": [{"k": "대통령 지명"}, {"k": "상원 승인"}, {"k": "연준 이사 7명"}, {"k": "과반이 금리 결정"}], "step": 1.4},
    ["이게 연준과 무슨 상관일까요. 연준 이사는 대통령이 고르지만, 상원이 승인해야 자리에 앉습니다.",
     "트럼프의 계획은 이사 일곱 명 가운데 과반을 자기 사람으로 채우는 것이었습니다. 그 문이 닫혔습니다."],
    "블룸버그(필라델피아 인콰이어러 게재) 2026-11-04", "[선거] 연준과 무슨 상관"))
sc.append(S([V(W28, 60, 9), "il_L261114t_fed"],
    ["게다가 빈자리도 없습니다. 의장에서 물러난 파월이 이사 자리에 그대로 남았기 때문입니다. 임기는 2028년 1월까지입니다.",
     "트럼프가 내보내고 싶어 한 그 사람이, 워시 옆자리에 앉아 표를 던지고 있습니다."],
    [], "블룸버그(필라델피아 인콰이어러 게재) 2026-11-04", "[선거] 남아 있는 사람", v={"cut_by_line": True}))
sc.append(S(["il_L261110a_closing_dawn"],
    ["미국 금융 전문지 아메리칸 뱅커는 이렇게 정리했습니다. 선거 결과로 연준은 물가를 잡을 정치적 여유를 얻었다.",
     "워시를 묶고 있던 줄이, 그날 밤 풀린 겁니다. 이야기가 여기서 끝나는 것 같지만, 아직 하나가 남았습니다."],
    [], "아메리칸 뱅커 2026-11-04", "[가짜 결말] 풀려난 연준"))

# ───────── 12월 9일 ─────────
sc.append(CH(S(["il_L261119u_calendar_pin"],
    ["선거가 끝나자, 시장은 12월 9일 인상을 거의 확실하게 봅니다.",
     "한 번에 0.5%포인트를 올릴 수 있다는 말까지 나왔습니다. 지난 30년 동안, 2022년 물가 급등기를 빼면 딱 한 번 있었던 일입니다."],
    [], "찰스 슈왑 2026-11-27 · 로이터 칼럼(맥기버) 2026-11", "[12월] 다시 오른다"), "12월 9일"))
sc.append(S(["il_L261116p_newspaper_2020"],
    ["트럼프 쪽은 막으려 합니다. 베선트 재무장관은 방송에 나와, 기름값 때문에 오른 물가에 연준이 금리를 많이 올려서는 안 된다고 했습니다."],
    [], "로이터 칼럼(에지 말레이시아 게재) 2026-11-16", "[12월] 재무장관"))
sc.append(S(["il_L261119u_red_board", "il_L261110a_dark_board"],
    ["금리가 오르면 빌린 돈으로 굴러가던 것들이 먼저 흔들립니다.",
     "지난달 주식도, 금도, 비트코인도 같이 내렸습니다. 12월 9일은 그 모든 자산에 걸린 날입니다."],
    [], "더 블록 2026-11-16(비트코인 7월 이후 최저)", "[12월] 내 계좌", v={"cut_by_line": True}))
sc.append(PRES("pres7_calm_2.mp4", "그럼 처음 질문으로 돌아가겠습니다. 워시는 대체 무슨 그림을 그리고 있을까요.", "[진행자②] [콜백] 처음 질문"))

# ───────── 워시의 큰 그림 ─────────
sc.append(CH(S(["il_L261119t_voting_hands"],
    ["트럼프는 이사회가 정치적이라 자기를 방해한다고 말합니다. 그런데 그렇다면, 선거 6일 전엔 왜 멈췄을까요.",
     "연준은 물가 때문이라고 말합니다. 그렇다면 10월엔 왜 안 올렸을까요. 두 설명 모두 구멍이 있습니다."],
    [], "내셔널 모기지 뉴스 2026-09-16(12명 전원 찬성)", "[답] 두 설명의 구멍"), "워시의 큰 그림"))
sc.append(S(["il_L261113g_fed_dusk"],
    ["답은 워시 본인의 말에 있습니다. 이 남자가 노리는 건, 금리 한 번이 아닙니다."],
    [], "", "[큰 그림] 전환"))
sc.append(SOT("regime", "ws_cnbc25_c.mp4", 8.2, 12.0, [],
    "케빈 워시", "전 연준 이사 · CNBC 스쿼크 박스 2025.7.17", "CNBC 「스쿼크 박스」 2025-07-17", "[큰 그림] 원음⑩ 정권 교체"))
sc.append(S([V(W29, 40, 9), "il_L261110a_empty_podium"],
    ["연준을 통째로 바꾸는 것. 그리고 워시는 의장이 되자마자 하나씩 실행했습니다.",
     "첫째, 말을 줄였습니다. 다음 금리 힌트를 없애고, 시장이 연준 입만 쳐다보지 못하게 했습니다.",
     "둘째, 회의 자체를 바꿨습니다. 10월 28일, 선거 6일 전 바로 그 회견에서 이렇게 발표합니다."],
    [], "AP 2026-06 · 24/7 월스트리트 2026-10-16", "[큰 그림] 첫째·둘째", v={"cut_by_line": True}))
sc.append(SOT("meet", "ws_fomc1028_meet.mp4", 6.0, 20.0, [],
    "케빈 워시", "연준 의장 · 기자회견 2026.10.28", "연준 FOMC 기자회견 2026-10-28(공식 영상)", "[큰 그림] 원음⑪ 회의를 바꾼다"))
sc.append(S([V(W28, 90, 9), "il_L261118a_scale_dark"],
    ["여기서부터는 밸류노트의 해석입니다.",
     "이 그림을 끝까지 그리려면 먼저 필요한 게 있습니다. 물가를 잡은 의장이라는 신뢰입니다. 신뢰가 없으면 연준을 바꾸자는 말은 대통령의 꼭두각시라는 말로 들리니까요.",
     "그래서 선거 전엔 조심했습니다. 한 번 올리고 한 번 쉬었습니다. 그리고 선거로 트럼프의 손이 묶이자, 이제 신뢰를 쌓으려 금리를 올립니다."],
    [], "", "[해석] 큰 그림의 순서", v={"cut_by_line": True}))
sc.append(S(["il_L261118a_closing_bridge_dawn"],
    ["트럼프는 금리를 내려 줄 사람을 뽑았다고 생각했습니다. 하지만 워시가 그리는 건 금리가 아니라, 연준 자체를 바꾸는 그림입니다.",
     "물론 이건 해석입니다. 맞는지는 12월 9일에 첫 신호가 나옵니다."],
    [P("금리가 아니라 연준을 바꾼다", s="밸류노트의 해석", line=0, at=0.7, color="gold")],
    "", "[해석] 워시의 큰 그림"))
sc.append(FX("watch3", "docs", {"kicker": "12월 10일 새벽, 한국 시간", "title": "그날 볼 것 세 가지", "cols": 3, "cw": 520, "ch": 170, "y0": 440, "compact": True,
    "docs": [{"tag": "오전 4시", "title": "얼마나 올리나", "date": "0.25인가 0.5인가"},
             {"tag": "오전 4시", "title": "반대표가 나오나", "date": "9월처럼 만장일치인가"},
             {"tag": "오전 4시 30분", "title": "기자회견", "date": "내년 얘기를 하는가", "hl": True}],
    "note": "자료: 연준 일정(결정 미국 동부 12/9 오후 2시, 기자회견 2시 30분)", "fs": 1.7},
    ["그날 볼 것은 세 가지입니다.",
     "얼마나 올리는가. 0.25인지 0.5인지. 0.5라면 워시는 더 이상 눈치를 보지 않는다는 뜻입니다.",
     "반대표가 나오는가. 9월처럼 만장일치인지, 트럼프가 앉힌 이사가 반대하는지.",
     "그리고 기자회견. 한국 시간 12월 10일 새벽 4시 30분입니다. 힌트를 주지 않는다던 워시가 내년에 대해 무슨 말을 하는지 들어 보시기 바랍니다."],
    "애드미럴 마켓 2026-11(연준 일정)", "[볼 것] 12월 9일", at=[("얼마나 올리는가", 0), ("반대표가 나오는가", 1), ("그리고 기자회견", 2)]))

# ───────── 마무리 ─────────
sc.append(S([V("ws_nbc_trumpc", 20, 8), V(SW, 30, 8)],
    ["트럼프는 금리를 올릴 사람은 뽑지 않았을 거라고 했습니다. 그리고 워시를 뽑았습니다.",
     "지금 그 남자는, 트럼프가 가장 싫어하는 일을 하려 합니다."],
    [], "", "[마무리] [콜백] 수미상관", v={"cut_by_line": True}))
sc.append(S([V(W16, 100, 9)], ["트럼프가 속은 걸까요, 워시가 처음부터 다른 그림을 그린 걸까요. 여러분의 생각을 댓글로 남겨 주세요."], [], "", "[마무리] 질문"))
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
TITLE = "트럼프가 뽑은 케빈 워시가 그리는 큰 그림 | 선거 끝나자 12월 9일 또 금리를 올린다"
spec.update({
 "id": "L261205-warsh", "company": "FED", "no_data": True, "series": "", "plan": "P261205-warsh",
 "scheduled_at": "2026-12-05T18:30:00+09:00", "manual": True, "qa_rev": 7,
 "opening": "트럼프 원음 '올리겠다고 했다면 못 뽑혔다' → 그렇게 뽑힌 워시가 금리를 올렸다 → 선거 6일 전 동결·선거 뒤 인상 → 누구 편인가",
 "hook_type": "인물 원음 + 말과 행동의 반전 + 날짜 대조",
 "endscreen_target": "L261126-son", "endscreen_also": "L261204-rate",
 "title": TITLE,
 "doc_title": "케빈 워시의 큰 그림",
 "title_en": "Trump picked Kevin Warsh to cut rates. What is the Fed chair really planning?",
 "description_head": "트럼프는 금리를 내려 줄 사람이라며 케빈 워시를 연준 의장에 앉혔습니다. 그런데 워시는 9월에 금리를 올렸고, 선거 6일 전엔 멈췄다가, 트럼프가 선거에서 지자 12월 9일 다시 올리려 합니다.\n워시 본인의 말을 날짜순으로 따라가면, 그가 노리는 건 금리 한 번이 아니라 연준 자체를 바꾸는 큰 그림입니다. 12월 9일 연준 결정에서 무엇을 보면 되는지도 정리합니다.\n\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate",
 "description_en": "Kevin Warsh argued for lower rates, and Donald Trump made him Fed chair. Then the Fed raised rates in September, paused six days before the midterms, and is expected to hike again on December 9. Using Warsh's and Trump's own words in order, we ask whose side Warsh is on. Interpretation is labeled as ours. Not investment advice.",
 "pinned_comment": "워시가 그리는 큰 그림, 여러분은 어떻게 보시나요?\n📈 금리가 내 자산에 주는 영향 👉 valuenote.co.kr/rate\n\n※ 원음: 연준 FOMC 기자회견 2026.7·9·10, 잭슨홀 2026, 상원 인준 청문회 2026.4, CNBC 2025.7, NBC 2026.2, 백악관 2026.5. 숫자 기준 2026년 11월 27일. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["워시가 트럼프를 거스른 과정", "워시 본인의 말로 본 큰 그림", "12월 9일에 볼 것 세 가지"],
 "viewer_question": "트럼프가 뽑은 워시는 무슨 그림을 그리고 있나",
 "tags": ["케빈 워시", "워시", "연준", "금리 인상", "트럼프", "12월 9일", "FOMC", "연준 의장", "미국 금리", "중간선거", "파월"],
 "search_keywords": ["케빈 워시", "연준 금리 인상", "12월 FOMC", "트럼프 연준", "미국 금리"],
 "sources": ["연준 FOMC 기자회견 2026-07-29·09-16·10-28", "캔자스시티 연준 잭슨홀 2026-08-28", "상원 은행위 2026-04-21", "CNBC 2025-07-17", "NBC 2026-02", "백악관 2026-05-22", "백악관 풀 기자단 2026-09-16", "포춘 2026-01-30·01-31·09-17", "로이터 2026-02-01", "블룸버그 2026-09-16·10-01·11-04", "NPR 2026-11-03", "아메리칸 뱅커 2026-11-04", "로이터 칼럼 2026-11-16", "찰스 슈왑 2026-11-27", "워싱턴 이그재미너 2026-07-10", "24/7 월스트리트 2026-10-16"],
 "format_note": "2026-11-29 23:12 대표 '트럼프가 뽑은 케빈이 그리고 있는 큰 그림, 음모론 쪽으로' — 인물(워시) 한 질문으로 끝까지, Just In Time식 스토리텔링, 원음 자막만, 진행자 컷 2회, 해석 분리",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": base.get("voice_speed", 1.03),
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-11-29 — 썸네일은 drafts/L261205-warsh_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "ws_thumb_warsh_smile.png", "focus_x": 0.6, "l1": "트럼프가 뽑은 남자의", "l2": "진짜 큰 그림", "pos": "left"},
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
