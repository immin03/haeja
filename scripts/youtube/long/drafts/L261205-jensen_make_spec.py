import json, os, re, subprocess
# 젠슨 황은 왜 대통령과의 문자를 지웠나 — 상원 은행위 청문회(2026-12-03) 원본 한 편으로 끝까지 (2026-12-05 대표 00:50~00:59)
# 기획: 프로젝트 문서 claude/youtube/drafts/P261205-jensen-texts-plan.md
# 형식: Just In Time 방식 그대로(대표 "완전히 JIT 스타일로 최대한 비슷하게") — 원음 콜드 오픈 → 한 질문으로 끝까지 → 반대쪽 → 해석 분리 → 볼 날짜
# 한 축: "수사가 끝나지도 않았는데, 트럼프는 무엇을 근거로 젠슨 황의 복귀를 보증했나"
#   기: 워런 "당신입니까, 트럼프입니까" → 승: 밀반입 인정·예/아니오 회피 → 11일(통화 3번, 밴스의 보증 제안, 틸리스 '이사회의 딜레마')
#   → 돈(취임식·연회장 2,500만 달러·H200 50%→25%) → 전: 지워진 문자·기록 보존 요구 → 공화당이 러트닉을 소환 → 결: 보증을 인정한 마지막 문답, 1월 위원장 교체
# 원칙: 따옴표는 실제 발언만 · 비공개 증언 전언(문자 삭제·50%)은 "의원의 설명"으로 구분 · 반대쪽 설명 필수 · 원음+한국어 자막(더빙 없음) · 진행자 컷 없음(JIT 방식) · 매수·매도 판단 없음
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261205-jensen'
OUT = HJ + f'/scripts/youtube/long/specs/{ID}.json'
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
                        "-vf", CROP.get(name, "") + "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2" + (",split[a][b];[b]crop=150:90:1112:30,boxblur=14[bl];[a][bl]overlay=1112:30" if name.startswith("jt_") else ""), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", LIB + out], check=True)
    return out

def cut(*names):
    r = []
    for n in names:
        n = n if '.' in n else G(n)
        if not any(p in n for p in PENDING): assert os.path.exists(LIB + n), ('missing', n)
        r.append({"lib": n}); USED.add(n)
    return r

POOLS = {
 "gov": ["il_L261114t_capitol_night.png", "il_L261107m_capitol_dawn.jpeg", "il_L261113a3_s48_capitol.png", "il_L261119u_capitol_crowd.png", "il_L261119u_dc_night_aerial.png", "il_L261121j_hearing_room.png", "il_L261202k_hearing_mic.png", "il_L261202b_hearing.png"],
 "white": ["il_L261121j_white_mansion_night.png", "il_L261121j_chandelier.png", "il_L261121i_signing_desk.png", "il_L261202b_signing.png"],
 "board": ["il_L261109p_boardroom_empty.jpeg", "il_L261111h_boardroom.jpeg", "il_L261118a_glass_boardroom.png", "il_L261118a_boardroom_seven.png", "il_L261117n_board_minutes.png", "il_L261116p_bank_boardroom.png", "il_L261202b_glass_meeting.png"],
 "phone": ["il_L261118a_hook_phone_night.png", "il_L261117n_phone_night_office.png", "il_L261114t_conf_phone.png", "il_L261116p_phone_blue.png", "il_L261123s_phone_red_night.png", "il_L261202b_phone_night.png"],
 "china": ["il_L261114t_shanghai_night.png", "il_L261113g_beijing_dusk.jpeg", "il_L261118a_chip_crate.png", "il_L261113a_chip_wafer_gold.jpeg", "commons_nvidiahq_1.jpg", "commons_nvidiahq_2.jpg"],
 "story": ["il_L261118a_conspiracy_wall.png", "il_L261117n_night_desk_lamp.png", "il_L261118a_hook_chess_night.png", "il_L261118a_office_tower_lights.png", "il_L261121j_storm_skyline.png", "il_L261123s_tower_night.png", "il_L261202b_tower_night.png", "il_L261203d_window_night.png", "il_L261202b_door_corridor.png"],
 "time": ["il_L261129s_calendar_desk.png", "il_L261119u_calendar_pin.png", "il_L261118a_deadline_clock.png"],
 "huang": ["ai_p1117_huang_papers_worry.jpeg", "ai_p1117_huang_corridor_light.jpeg", "ai_p1117_huang_window_city.jpeg", "ai_p1117_huang_table_lamp.jpeg", "ai_p1117_huang_closeup.jpeg", "ai_p1117_huang_spotlight_full.jpeg", "ai_p1117_huang_steeple_dark.jpeg", "ai_huang_dark_169.png"],
}
USED = set()
NOTE_POOL = []
# 청문회 화면(소리 없이) 조각: 요청한 원음 클립에서 원음으로 쓰는 구간을 뺀 나머지를 6초씩 — 같은 조각은 한 번만
CLIP_DUR = {"jt_truth": 112, "jt_tillis1": 52, "jt_smuggle": 58, "jt_frontpage": 84, "jt_yesno": 66, "jt_warren_open": 72, "jt_calls": 60, "jt_vance": 60, "jt_return": 54,
            "jt_dilemma": 84, "jt_warnock": 96, "jt_kennedy": 56, "jt_hagerty": 90, "jt_alsobrooks": 48, "jt_ricketts": 42, "jt_close": 58, "jt_vote": 44, "jt_oath": 62,
            "jt_scott_open": 62, "jt_reed": 90, "jt_preserve": 36, "jt_scottpres": 28}
_SOTS0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'L261205-jensen_sots.json')))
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

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261205-jensen_fx.py ──
TAG = 'L261205j'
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


OATH = "jt_oath"; SOP = "jt_scott_open"; REED = "jt_reed"; RIC = "jt_ricketts"; CLO = "jt_close"; TIL = "jt_tillis1"; FRP = "jt_frontpage"; ALS = "jt_alsobrooks"; SPR = "jt_scottpres"; WNK = "jt_warnock"
SRC = "미 상원 은행위원회 청문회 2026-12-03"
N_W = "엘리자베스 워런"; S_W = "상원 은행위 민주당 간사 · 2026.12.3 청문회"
N_H = "젠슨 황"

sc = []

for _m in re.finditer(r'VX\((\w+), (\d+), 6\)', open(os.path.abspath(__file__), encoding='utf-8').read().split('\nsc = []')[1]):
    BR_USED.add((globals()[_m.group(1)], int(_m.group(2))))
# ───────── 훅 (원음 콜드 오픈) ─────────
DEFAULT_BR[0] = ["jt_oath", "jt_truth", "jt_scott_open"]
sc.append(SOT("hook", "엘리자베스 워런 · 젠슨 황", "상원 은행위 민주당 간사 · 엔비디아 대표 · 2026.12.3", SRC, "[훅] 원음① 당신입니까, 도널드 트럼프입니까"))
sc.append(S([VX(OATH, 2, 6), VX(OATH, 30, 6), "ai_p1117_trump_steeple.jpeg"],
    ["방금 보신 건 12월 3일 미국 상원 청문회 실제 영상, 마지막 질문입니다. 젠슨 황의 답은 여기서 끝나지 않았는데, 뒷부분은 마지막에 들려드리겠습니다.",
     "젠슨 황은 물러났다가 11일 만에 돌아왔습니다. 수사가 끝나기도 전에 미국 대통령이 직접 그의 복귀를 챙겼죠. 미국 대통령과 세계 1위 AI 기업 대표, 이 동맹은 계속될까요, 깨질까요?"],
    [P("11일 만의 복귀", s="11월 12일 사임 · 11월 23일 복귀", line=1, at=0.15, sync=False, clock=True)], SRC + " · 트럼프 대통령 2026-11-23 게시글(청문회에서 낭독)", "[훅] 이상한 점", pool=["gov"], v={"cut_by_line": True}))
sc.append(S(["il_L261118a_hook_phone_night.png", "il_L261121j_chandelier.png", "il_L261205b_phone_delete.png", "ai_p1117_huang_papers_worry.jpeg"],
    ["청문회 3시간 실제 영상에는 양쪽 힌트가 다 있습니다. 먼저 동맹을 묶어 둔 돈. 중국에 파는 칩 매출의 25%가 미국 정부 몫입니다.",
     "동맹이 실제로 움직인 11일. 대통령이 두 번, 부통령이 한 번 전화했고, 이사회 결정은 6일 만에 뒤집혔습니다.",
     "그리고 청문회 당일, 대통령이 남긴 한마디. 생각을 아주 쉽게 바꿀 수도 있다.",
     "유지될 신호와 깨질 신호를 하나씩 놓고, 엔비디아는 물론 반도체 주식을 가진 모든 분께 무슨 뜻인지 짚어 보겠습니다."],
    [P("25%", s="H200 중국 매출 중 미국 정부 몫 · 하원 증언", line=0, at=0.55, sync=False),
     P("통화 3번", s="트럼프 대통령 2번 · 밴스 부통령 1번", line=1, at=0.15, sync=False),
     P("“생각을 쉽게 바꿀 수도”", s="트럼프 대통령 · 청문회 당일", line=2, at=0.35, sync=False)],
    SRC + "(워너·워녹 의원 문답) · NPR 2026-12-01", "[훅] 질문 · [약속]", pool=["story"], v={"cut_by_line": True}, ))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 3시간의 추궁 ─────────
DEFAULT_BR[0] = ["jt_scott_open", "jt_smuggle", "jt_frontpage", "jt_yesno", "jt_reed"]
sc.append(CH(S(["il_L261114t_shanghai_night.png"],
    ["먼저 이 청문회가 어떤 자리였는지부터 보겠습니다.",
     "젠슨 황은 11월 12일 엔비디아 대표 자리에서 물러났습니다. 중국 정보기관과 연결됐다는 의심을 받는 여성, 앨리스 황과의 관계가 드러난 뒤였습니다."],
    [], SRC + "(워런·코테즈 매스토·리케츠 의원 발언) · 엔비디아 2026-11-12 공시", "[배경] 사임", pool=["china", "gov"], v={"cut_by_line": True}), "3시간의 추궁"))
sc.append(HOLD(FX("bg", "timeline", {"kicker": "사임까지 · 앨리스 황과 메가스피드", "title": "청문회가 열리기까지", "fs": 1.2, "ky": 190, "points": [
        {"date": "거래", "v": 2.4, "big": "칩 46억 달러 · 약 6조 원", "up": True},
        {"date": "2024", "v": 1.6, "big": "미국 상무부 조사", "up": False},
        {"date": "2025.6", "v": 1.0, "big": "판매 금지 명단", "up": False, "color": "red"},
        {"date": "2026 초", "v": 1.8, "big": "관계는 계속", "up": True},
        {"date": "11.12", "v": 0.8, "big": "사임", "up": False, "color": "red"},
        {"date": "11.23", "v": 3.4, "big": "복귀", "up": True, "color": "red"}],
        "note": "자료: 상원 은행위원회 청문회 2026-12-03 발언 · 엔비디아 공시"},
    ["앨리스 황이 이끌던 싱가포르 회사 메가스피드는 엔비디아 칩을 46억 달러, 우리 돈 6조 원 넘게 사 간 큰 고객입니다.",
     "이 회사는 그 칩을 중국으로 빼돌렸다는 의혹으로 2024년부터 미국 상무부 조사를 받고 있습니다.",
     "엔비디아는 2025년 6월 이 회사를 판매 금지 명단에 올렸습니다.",
     "그런데 젠슨 황과 앨리스 황의 관계는 올해 초까지 이어졌습니다.",
     "그리고 11월 12일 사임. 11일 뒤인 11월 23일, 젠슨 황은 대표 자리로 돌아왔습니다."],
    SRC + "(워런·코테즈 매스토·리케츠 의원 발언) · 엔비디아 2026-11-12 공시 · 환율 1,340원", "[배경] 연표",
    at=[("메가스피드는", 0), ("2024년부터", 1), ("2025년 6월", 2), ("올해 초까지", 3), ("11월 12일 사임", 4), ("11월 23일", 5)])))
sc.append(S([VX(SOP, 23, 6), VX(OATH, 9, 6)],
    ["12월 3일, 상원 은행위원회가 그를 불렀습니다. 젠슨 황이 공개된 자리에서 의회의 질문에 답한 건 이번이 처음입니다.",
     "공화당 소속 팀 스콧 위원장의 첫 질문은 단순했습니다."],
    [], SRC, "[배경] 첫 공개 증언", pool=["gov"], v={"cut_by_line": True}))
sc.append(SOT("smuggle", "팀 스콧 · 젠슨 황", "상원 은행위원장(공화) · 엔비디아 대표", SRC, "[추궁] 원음② 밀반입 인정"))
sc.append(S([VX(FRP, 2, 6), VX(FRP, 30, 6), "ai_p1117_huang_closeup.jpeg"],
    ["1년 넘게 밀반입의 증거가 없다고 말해 온 사람이, 선서를 한 뒤에는 일어나고 있다고 인정한 겁니다.",
     "민주당 간사인 워런 의원이 바로 그 지점을 물었습니다. 젠슨 황이 두 달 전 방송 인터뷰에서 한 말을 그대로 읽어 줬습니다."],
    [], SRC, "[추궁] 뒤집힌 말", pool=["gov"], v={"cut_by_line": True}))
sc.append(SOT("yesno", "엘리자베스 워런 · 젠슨 황", "상원 은행위 민주당 간사 · 엔비디아 대표", SRC, "[추궁] 원음③ 예, 아니오"))
sc.append(S([VX(REED, 2, 6), VX(REED, 37, 6), "il_L261118a_conspiracy_wall.png"],
    ["예, 아니오를 묻는 질문에 그는 끝까지 예라고도, 아니오라고도 답하지 않았습니다.",
     "그런데 이날 3시간 동안 의원들이 가장 끈질기게 따라간 건 칩이 아니었습니다. 트럼프 대통령과 젠슨 황, 두 사람의 동맹이었습니다."],
    [], SRC, "[R1] 칩보다 한 사람", pool=["story"], v={"cut_by_line": True}, pause_after={"0": 0.4}))

# ───────── 11일 ─────────
DEFAULT_BR[0] = ["jt_calls", "jt_vance", "jt_return", "jt_dilemma", "jt_reed"]
sc.append(CH(FX("days", "timeline", {"kicker": "2026년 11월 · 젠슨 황이 자리를 비운 기간", "title": "11일 동안 생긴 일", "fs": 1.2, "ky": 190, "points": [
        {"date": "11.12", "v": 1.6, "big": "사임", "up": False},
        {"date": "11.16", "v": 2.6, "big": "트럼프: 복귀 반대 안 해", "up": True},
        {"date": "11.17", "v": 1.0, "big": "의장: 재선임 없다", "up": False, "color": "red"},
        {"date": "11.22", "v": 2.4, "big": "트럼프 “다시 뽑기 바란다”", "up": True},
        {"date": "11.23", "v": 3.8, "big": "만장일치 복귀", "up": True, "color": "red"}],
        "note": "자료: 엔비디아 공시 · 로이터 일지(GMA) · 포브스 · CNBC"},
    ["먼저 이 동맹이 실제로 움직인 11일입니다. 날짜순으로 놓아 보겠습니다.",
     "11월 12일, 사임. 4일 뒤 트럼프 대통령은 그의 복귀에 반대하지 않는다고 말합니다.",
     "11월 17일, 엔비디아 이사회 의장은 재선임은 없다고 말합니다.",
     "11월 22일, 대통령이 직접 글을 올립니다. 엔비디아 이사회가 젠슨 황을 다시 뽑기 바란다.",
     "그리고 다음 날, 이사회는 만장일치로 그를 복귀시켰습니다."],
    "엔비디아 공시 2026-11-12 · 로이터 일지(GMA 2026-11-24) · 포브스 2026-11-25 · CNBC 2026-12-03", "[11일] 날짜순",
    at=[("11월 12일", 0), ("4일 뒤", 1), ("11월 17일", 2), ("11월 22일", 3), ("다음 날", 4)]), "11일"))
sc.append(S(["il_L261109p_boardroom_empty.jpeg", "il_L261118a_glass_boardroom.png"],
    ["6일 만에 이사회의 결론이 정반대로 바뀐 겁니다. 그 사이에 무슨 일이 있었을까요?",
     "버지니아주의 민주당 의원 마크 워너가 물었습니다."],
    [], SRC, "[11일] 6일 만에 뒤집힌 결론", pool=["board"], v={"cut_by_line": True}))
sc.append(SOT("calls", "마크 워너 · 젠슨 황", "상원의원(민주·버지니아) · 엔비디아 대표", SRC, "[11일] 원음④ 대통령 두 번, 부통령 한 번"))
sc.append(S(["ai_p1117_trump_arms_red_tie.jpeg", "il_L261117n_phone_night_office.png"],
    ["대통령이 두 번, 부통령이 한 번입니다.",
     "그리고 워너 의원의 다음 질문에서, 이날 가장 중요한 답이 나옵니다."],
    [P("통화 3번", s="트럼프 대통령 2번 · 밴스 부통령 1번", line=0, at=0.1)],
    SRC, "[11일] 통화 3번 · [R2]", pool=["phone"], v={"cut_by_line": True}))
sc.append(SOT("vance", "마크 워너 · 젠슨 황", "상원의원(민주·버지니아) · 엔비디아 대표", SRC, "[11일] 원음⑤ 밴스 부통령의 보증 제안"))
sc.append(S(["il_L261121j_white_mansion_night.png", "il_L261111h_boardroom.jpeg", "il_L261117n_board_minutes.png", "il_L261119u_dc_night_aerial.png"],
    ["미국 부통령이 물러난 기업 대표에게 전화해, 그 회사 이사회에 정부가 직접 보증을 해 주겠다고 제안했습니다.",
     "수사는 아직 진행 중이었죠. 워너 의원은 이렇게 지적했습니다. 미국에서는 보통 수사가 끝난 다음에야 문제가 없다는 확인을 해 줄 수 있다.",
     "그럼 이사회는 왜 받아들였을까요?"],
    [P("정부의 보증", s="수사가 끝나기 전에 나온 제안", line=0, at=0.45)],
    SRC, "[11일] 보증 정리", pool=["board", "white"], v={"cut_by_line": True}))
sc.append(S([VX(REED, 16, 6)],
    ["그 전에 두 가지 문답을 더 짚겠습니다. 로드아일랜드주의 민주당 의원 잭 리드는, 대통령이 앨리스 황에 대한 의혹을 미리 보고받고도 젠슨 황에게 알리지 않았다고 주장했습니다. 젠슨 황은 의혹이 공개되기 전에는 대통령과 그 이야기를 한 적이 없다고 답했습니다.",
     "워너 의원은 대통령 일가와 러트닉 상무장관의 가족이 엔비디아 주식을 갖고 있다는 점도 지적했습니다. 복귀 발표 뒤 주가가 크게 오르면서 이들이 이익을 봤을 수 있다는 겁니다. 젠슨 황은 그런 사실을 몰랐다고 답했습니다."],
    [], SRC + "(리드·워너 의원 문답)", "[11일] 미리 알았나 · 주식", pool=["white", "story"], br=["jt_reed", "jt_return"], v={"cut_by_line": True}))
sc.append(S([VX(TIL, 44, 6)],
    ["이사회가 왜 받아들였는지에 대해 가장 날카로운 설명을 내놓은 사람은, 야당 의원이 아닌 여당, 공화당의 톰 틸리스 의원이었습니다."],
    [], SRC, "[11일] 틸리스 소개", pool=["gov"], br=["jt_dilemma", "jt_tillis1"]))
sc.append(SOT("dilemma", "톰 틸리스", "상원의원(공화·노스캐롤라이나)", SRC, "[11일] 원음⑥ 이사회의 딜레마"))
sc.append(S(["il_L261118a_boardroom_seven.png", "il_L261116p_bank_boardroom.png", "il_L261118a_hook_chess_night.png"],
    ["거절하면 정부의 불이익이 걱정되고 받아들이면 스스로 내린 결정을 뒤집어야 하는 상황입니다.",
     "여당 의원이 공개 청문회에서 이 가능성을 직접 말했다는 점이 중요합니다.",
     "대통령은 왜 이렇게까지 젠슨 황을 챙겼을까요? 이 동맹이 어떻게 맺어졌는지 보면 보입니다."],
    [], SRC, "[R3] 왜 그렇게까지", pool=["board", "story"], v={"cut_by_line": True}, pause_after={"1": 0.5}))

# ───────── 2,500만 달러 ─────────
DEFAULT_BR[0] = ["jt_warren_open", "jt_warnock", "jt_alsobrooks", "jt_scottpres", "jt_return"]
sc.append(CH(S([VX(SPR, 2, 6), "il_L261121i_signing_desk.png"],
    ["민주당이 내놓은 설명은 돈입니다. 워런 의원은 청문회를 여는 발언에서 이렇게 말했습니다."],
    [], SRC, "[돈] 민주당의 설명", pool=["white"]), "2,500만 달러"))
sc.append(SOT("wopen", "엘리자베스 워런", "상원 은행위 민주당 간사 · 개회 발언", SRC, "[돈] 원음⑦ 그는 원하는 걸 얻었다"))
sc.append(S(["ai_p1117_huang_table_lamp.jpeg", "il_L261202b_signing.png", "il_L261114t_capitol_night.png"],
    ["이 가운데 젠슨 황이 부인한 것이 있습니다. 마러라고 만찬에 100만 달러를 낸 적은 없고 초대를 받아서 갔을 뿐이라고 했습니다.",
     "인정한 것도 있죠. 취임식 기부금 100만 달러, 그리고 백악관 연회장 건설 기부금 2,500만 달러, 우리 돈 약 335억 원입니다.",
     "조지아주의 민주당 의원 라파엘 워녹은 이 돈과 복귀를 하나로 이었습니다."],
    [P("2,500만 달러", s="약 335억 원 · 백악관 연회장 건설 기부", line=1, at=0.5)],
    SRC + "(밴 홀런·워녹 의원 문답) · 환율 1,340원", "[돈] 부인한 것, 인정한 것", pool=["white", "gov"], v={"cut_by_line": True}))
sc.append(SOT("warnock1", "라파엘 워녹 · 젠슨 황", "상원의원(민주·조지아) · 엔비디아 대표", SRC, "[돈] 원음⑧ 거래는 없었다"))
sc.append(S([VX(WNK, 44, 6)],
    ["젠슨 황의 답은 거래는 없었다는 것. 그러자 워녹 의원이 연회장 기부금을 꺼냅니다."],
    [], SRC, "[돈] 연회장으로", pool=["white"], br=["jt_warnock"]))
sc.append(SOT("warnock2", "라파엘 워녹 · 젠슨 황", "상원의원(민주·조지아) · 엔비디아 대표", SRC, "[돈] 원음⑨ 미국의 연회장"))
sc.append(FX("money", "timeline", {"kicker": "공개된 사실만 놓은 순서", "title": "기부, 허가, 그리고 복귀", "fs": 1.2, "ky": 190, "points": [
        {"date": "2025.1", "v": 1.8, "big": "취임식 100만 달러 · 13억 원", "up": True},
        {"date": "2025 가을", "v": 1.0, "big": "연회장 2,500만 달러 · 335억 원", "up": False, "color": "red"},
        {"date": "그 뒤", "v": 2.8, "big": "H200 중국 판매 허가", "up": True},
        {"date": "2026.11.12", "v": 1.4, "big": "사임", "up": False},
        {"date": "11.23", "v": 3.4, "big": "복귀", "up": True, "color": "red"}],
        "note": "자료: 상원 청문회 발언(워런·워녹·밴 홀런) · 하원 의원 브리핑 2026-12-01"},
    ["공개된 사실만 순서대로 놓으면 이렇습니다.",
     "2025년 1월, 취임식 기부금 100만 달러.",
     "그해 가을, 연회장 2,500만 달러.",
     "그 뒤 엔비디아의 H200 칩 중국 판매가 허가됩니다.",
     "그리고 올해 11월, 사임과 복귀입니다."],
    SRC + " · NPR 2026-12-01 · 환율 1,340원", "[돈] 순서",
    at=[("2025년 1월", 0), ("그해 가을", 1), ("그 뒤", 2), ("올해 11월", 3), ("사임과", 4)]))
sc.append(S(["il_L261202b_door_corridor.png"],
    ["그런데 이 판매 허가에는 알려지지 않았던 뒷이야기가 있었습니다. 12월 1일 하원 비공개 증언에 들어갔던 그레고리 믹스 의원의 설명입니다."],
    [], "뉴리퍼블릭 2026-12-03 · NPR 2026-12-01(그레고리 믹스 하원 외교위 민주당 간사 브리핑)", "[돈] 50%에서 25%", pool=["china"]))
sc.append(HOLD(FX("cut", "vs2", {"kicker": "H200 중국 판매액 가운데 정부에 내는 비율", "title": "50%에서 25%로", "y0": 340, "items": [
        {"k": "처음 요구", "big": "50%", "sub": "트럼프 대통령의 요구"},
        {"k": "협상 뒤", "big": "25%", "sub": "젠슨 황이 낮췄다는 설명"}],
        "foot": "그레고리 믹스 의원 설명 · 비공개 증언을 들은 의원이 전한 내용"},
    ["트럼프 대통령이 처음에는 중국 판매액의 50%를 정부에 내라고 요구했고 젠슨 황이 협상해서 25%로 낮췄다는 겁니다.",
     "이 대목은 젠슨 황의 공개 발언이 아닙니다. 비공개 증언을 들은 민주당 의원이 전한 내용입니다."],
    "뉴리퍼블릭 2026-12-03 · NPR 2026-12-01", "[돈] 50%→25% 카드", hl=[("처음에는", 0), ("25%로", 1)])))
sc.append(S(["il_L261113a_chip_wafer_gold.jpeg"],
    ["기부와 허가, 그리고 정부가 가져가는 비율. 대통령과 기업 대표가 이런 숫자를 직접 주고받는 사이였다면, 두 사람은 평소에 어떻게 연락했을까요?"],
    [], "", "[R4] 어떻게 연락했나", pool=["story"]))

# ───────── 지워진 문자 ─────────
DEFAULT_BR[0] = ["jt_preserve", "jt_ricketts", "jt_alsobrooks", "jt_scottpres", "jt_reed"]
sc.append(CH(S(["il_L261123s_phone_red_night.png", "il_L261114t_conf_phone.png", "ai_p1117_huang_steeple_dark.jpeg", "il_L261116p_phone_blue.png"],
    ["여기까지가 동맹을 묶어 둔 돈입니다. 그런데 이 동맹에는 누구도 확인할 수 없는 빈칸이 하나 있습니다.",
     "같은 비공개 증언에서, 젠슨 황은 메신저 대화를 정기적으로 지워 왔다고 인정했습니다. 믹스 의원은 그 안에 미국 대통령과 주고받은 메시지도 포함된다고 밝혔습니다.",
     "젠슨 황은 앞으로는 보존하겠다고 약속했습니다. 하지만 이미 지워진 대화는 누구도 확인할 수 없습니다."],
    [quote(["“황 씨는 메신저 대화를 정기적으로", "삭제해 왔다고 인정했다.", "대통령과의 메시지도 포함해서”"], "그레고리 믹스 하원 외교위 민주당 간사 · 2026.12.1 브리핑", line=1, at=0.15, hold=10.0)],
    "NPR 2026-12-01 · 2026-12-02", "[가짜 결말] [R5] [문자] 답은 돈인가 · 지워 왔다", pool=["phone"], v={"cut_by_line": True}), "동맹의 빈칸"))
sc.append(S([VX(RIC, 2, 6), VX(RIC, 23, 6)],
    ["그래서 상원 청문회에서는 기록을 지키라는 요구가 여당에서도 나왔습니다.",
     "네브래스카주의 공화당 의원 피트 리케츠입니다."],
    [], SRC, "[문자] 여당의 보존 요구", pool=["gov"], v={"cut_by_line": True}))
sc.append(SOT("preserve", "피트 리케츠", "상원의원(공화·네브래스카)", SRC, "[문자] 원음⑩ 문자 메시지까지 전부"))
sc.append(S(["il_L261202b_phone_night.png", "il_L261203d_window_night.png", VX(ALS, 16, 6), "il_L261107m_capitol_dawn.jpeg"],
    ["지워진 대화는 누구도 확인할 수 없습니다. 그래서 의원들이 확인하려는 건 하나, 대통령이 복귀를 도우면서 무엇을 약속했는지입니다.",
     "메릴랜드주의 민주당 의원 앤절라 올소브룩스가 그 약속을 직접 물었습니다."],
    [], SRC, "[R6] [문자] 알 수 없는 것 · 무엇을 약속했나", pool=["phone", "gov"], v={"cut_by_line": True}))
sc.append(SOT("sec", "앤절라 올소브룩스 · 젠슨 황", "상원의원(민주·메릴랜드) · 엔비디아 대표", SRC, "[문자] 원음⑪ 보호 약속이 있었나"))
sc.append(S([VX(ALS, 2, 6)],
    ["젠슨 황의 답은 한마디였습니다. 약속은 없었다는 겁니다."],
    [], SRC, "[문자] 없었다", pool=["gov"], br=["jt_alsobrooks"]))

# ───────── 공화당이 부른 사람 ─────────
DEFAULT_BR[0] = ["jt_kennedy", "jt_tillis1", "jt_vote", "jt_close", "jt_dilemma"]
sc.append(CH(S([VX(TIL, 2, 6), "il_L261119u_capitol_crowd.png", "commons_nvidiahq_1.jpg", "il_L261113a3_s48_capitol.png"],
    ["이날 증인석에 없었는데 가장 여러 번 불린 이름이 있습니다. 칩 수출을 허가하고 단속하는 트럼프 정부의 상무장관, 하워드 러트닉입니다.",
     "청문회 당일 미국 CBS는 러트닉 장관이 엔비디아 칩 수출 조사를 막았다는 여러 관계자의 말을 보도했습니다. 장관은 숨길 것이 없다는 입장입니다.",
     "그러자 여당인 공화당의 틸리스 의원이 세 번이나 나서 소환장을 요구했고, 표결 끝에 러트닉 장관이 12월 17일 청문회에 나오지 않으면 바로 소환장을 낼 수 있게 됐습니다.",
     "여당이 자기 정부의 장관을 상대로 소환장을 준비해 둔 겁니다. 동맹 바깥에서 먼저 금이 가기 시작한 셈입니다."],
    [P("하워드 러트닉", s="미국 상무장관 · 칩 수출 허가와 단속 담당", line=0, at=0.75)],
    "US뉴스 2026-12-03(CBS 보도 인용) · 뉴스네이션 2026-12-03", "[러트닉] 증인석에 없던 사람", pool=["gov"], v={"cut_by_line": True}), "공화당이 부른 사람"))
sc.append(SOT("kennedy", "존 케네디 · 젠슨 황", "상원의원(공화·루이지애나) · 엔비디아 대표", SRC, "[러트닉] 원음⑫ 엘비스 · 러트닉에게 전화했나"))
sc.append(S([VX(TIL, 16, 6), VX(TIL, 30, 6), VX(CLO, 37, 6)],
    ["젠슨 황은 이 질문에 답하지 않았고 질의는 그대로 다음으로 넘어갔습니다.",
     "그리고 틸리스 의원은 청문회 도중 세 번이나 발언을 요청해, 러트닉 장관 소환장을 요구했습니다. 장관이 출석 약속을 한 번 뒤집은 적이 있기 때문입니다.",
     "청문회가 끝나기 직전, 표결이 열렸습니다."],
    [], SRC + " · US뉴스 · 악시오스 2026-12-03", "[러트닉] 세 번의 요구", pool=["gov"], v={"cut_by_line": True}))
sc.append(SOT("vote", "팀 스콧", "상원 은행위원장(공화)", SRC, "[러트닉] 원음⑬ 표결"))
sc.append(S(["il_L261129s_calendar_desk.png", "il_L261121j_hearing_room.png", "il_L261202k_hearing_mic.png"],
    ["반대하는 목소리는 나오지 않았죠. 러트닉 장관이 12월 17일 청문회에 나오지 않으면, 위원장이 바로 소환장을 낼 수 있게 됐습니다.",
     "여당이 자기 정부의 장관을 상대로 소환장을 미리 준비해 둔 겁니다.",
     "이 조사가 젠슨 황 한 사람에서 끝나지 않는다는 뜻입니다."],
    [P("12월 17일", s="러트닉 상무장관 상원 청문회", line=0, at=0.35, sync=False, clock=True)],
    "악시오스 2026-12-03 · 뉴스네이션 2026-12-03", "[R7] [러트닉] 12월 17일", pool=["time", "gov"], v={"cut_by_line": True}))

# ───────── 누가 진실을 말하나 ─────────
DEFAULT_BR[0] = ["jt_truth", "jt_close", "jt_hagerty", "jt_ricketts", "jt_frontpage"]
sc.append(CH(S([VX(CLO, 2, 6), "ai_p1117_huang_spotlight_full.jpeg"],
    ["그리고 3시간의 마지막, 처음에 들으신 그 질문으로 돌아옵니다.",
     "이번에는 젠슨 황의 답을 끝까지 들어 보겠습니다."],
    [], SRC, "[결] [콜백] 처음의 질문", pool=["gov"], v={"cut_by_line": True}), "보증의 실체"))
sc.append(SOT("truth2", "엘리자베스 워런 · 젠슨 황", "상원 은행위 민주당 간사 · 엔비디아 대표", SRC, "[결] 원음⑭ 이사회가 받은 보증"))
sc.append(S(["il_L261202b_glass_meeting.png", VX(CLO, 16, 6), VX(RIC, 16, 6)],
    ["젠슨 황은 스스로 말했습니다. 정부가 이사회에 보증을 해 줬다고요. 워런 의원은 그 보증의 내용을 반드시 묻겠다고 했습니다.",
     "이 말에는 무게가 있습니다. 내년 1월부터 상원은 민주당이 다수당이 되고 워런 의원이 이 위원회의 위원장을 맡을 것으로 예상됩니다.",
     "소환장을 낼 권한이 넘어갑니다. 공화당의 리케츠 의원은 이미 엔비디아 이사들을 직접 부르자고 제안했습니다."],
    [P("내년 1월", s="상원 은행위원장 교체 예정 · 엘리자베스 워런", line=1, at=0.3, sync=False, clock=True)],
    SRC + " · US뉴스 2026-12-03", "[결] 1월 위원장 교체", pool=["board", "gov"], v={"cut_by_line": True}))
sc.append(S(["commons_nvidiahq_2.jpg", "ai_huang_dark_169.png"],
    ["반대로, 이 동맹이 쉽게 깨지지 않을 이유도 청문회에서 나왔습니다.",
     "테네시주의 공화당 의원 빌 해거티가 엔비디아의 승계 계획을 묻자, 이런 대화가 오갔습니다."],
    [], SRC, "[R8] [결] 투자자가 놓치면 안 되는 문답", pool=["china"], v={"cut_by_line": True}))
sc.append(SOT("hagerty", "젠슨 황 · 빌 해거티", "엔비디아 대표 · 상원의원(공화·테네시)", SRC, "[결] 원음⑮ 핵심 인물 위험"))
sc.append(S(["il_L261118a_office_tower_lights.png", "il_L261121j_storm_skyline.png", "il_L261116p_dc_aerial_night.png"],
    ["대표가 물러난 11일 동안 이사회의 결정이 뒤집혔고 그 과정에 정부가 등장했습니다.",
     "다음 대표는 정해져 있지 않습니다. 시가총액 4조 달러 가까이, 우리 돈 5천조 원이 넘는 회사에 젠슨 황을 대신할 사람이 없다는 뜻입니다.",
     "청문회 다음 날, 엔비디아 주가는 개장 전 거래에서 약 4% 내렸습니다."],
    [P("-4%", s="12월 4일 개장 전 · 엔비디아", line=2, at=0.02, sync=False, hold=4.8)],
    "ABC 2026-11-24 · 야후 파이낸스 2026-12-04 · 환율 1,340원", "[결] 지금 상태", pool=["story"], v={"cut_by_line": True}))

# ───────── 반대쪽 설명 ─────────
DEFAULT_BR[0] = ["jt_return", "jt_frontpage", "jt_reed"]
sc.append(CH(FX("counter", "docs", {"kicker": "같은 사실을 다르게 보는 쪽", "title": "반대쪽 설명", "cols": 1, "cw": 1240, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "트럼프 대통령", "title": "범죄는 보지 못했다 · 청문회 마무리해야", "date": ""},
             {"tag": "젠슨 황", "title": "거래는 없었다 · 업계 요청으로 복귀", "date": ""},
             {"tag": "러트닉 장관", "title": "숨길 것이 없다 · 12월 17일 공개 증언", "date": ""}],
    "note": "자료: CNBC 2026-12-04 · 상원 청문회 2026-12-03 · 뉴스네이션 2026-12-03"},
    ["반대쪽 설명도 그대로 전하겠습니다.",
     "트럼프 대통령은 청문회 다음 날, 증언에서 범죄는 보지 못했다며 의회가 청문회를 마무리해야 한다고 했습니다.",
     "젠슨 황은 복귀에 거래는 없었고 직원과 협력사, 업계의 요청으로 돌아왔다고 말합니다.",
     "러트닉 장관은 숨길 것이 없다며 12월 17일 공개 증언을 약속했습니다."],
    "CNBC 2026-12-04 · " + SRC + " · 뉴스네이션 2026-12-03", "[반대] 세 사람의 설명",
    at=[("트럼프 대통령은", 0), ("젠슨 황은", 1), ("러트닉 장관은", 2)]), "유지냐 균열이냐"))
sc.append(FX("scale", "docs", {"kicker": "청문회 실제 영상에서 나온 힌트", "title": "유지 신호 vs 균열 신호", "cols": 2, "cw": 600, "ch": 90, "y0": 228, "fs": 1.4,
    "docs": [{"tag": "유지", "title": "중국 매출 25% · 정부 몫", "date": ""},
             {"tag": "균열", "title": "“생각을 쉽게 바꿀 수도”", "date": ""},
             {"tag": "유지", "title": "후계자 없음 · 대체 불가", "date": ""},
             {"tag": "균열", "title": "대통령과의 메시지 삭제", "date": ""},
             {"tag": "유지", "title": "“청문회 마무리해야”", "date": ""},
             {"tag": "균열", "title": "러트닉 장관 소환장 준비", "date": ""},
             {"tag": "유지", "title": "정부 보증으로 복귀", "date": ""},
             {"tag": "균열", "title": "1월 워런 위원장 체제", "date": ""}]},
    ["지금까지 나온 힌트를 양쪽에 놓아 보겠습니다. 어느 쪽이 더 무거울까요?",
     "유지 쪽입니다. 중국 매출의 25%를 정부가 가져가는 구조, 젠슨 황을 대신할 사람이 없다는 점, 청문회를 마무리하라는 대통령의 말, 그리고 이미 한 번 작동한 정부의 보증입니다.",
     "균열 쪽에도 네 가지가 있습니다. 생각을 쉽게 바꿀 수 있다는 대통령의 말, 지워진 메시지, 여당까지 준비한 러트닉 장관 소환장, 그리고 1월 위원장 교체입니다."],
    SRC + " · NPR 2026-12-01 · CNBC 2026-12-04", "[저울] 유지 신호 vs 균열 신호",
    at=[("25%를", 0), ("생각을 쉽게", 1), ("대신할 사람", 2), ("지워진 메시지", 3), ("마무리하라는", 4), ("러트닉 장관 소환장", 5), ("이미 한 번", 6), ("1월 위원장", 7)]))

# ───────── 밸류노트의 해석 ─────────
DEFAULT_BR[0] = ["jt_hagerty", "jt_frontpage", "jt_reed", "jt_yesno"]
sc.append(CH(S(["il_L261202b_tower_night.png", "il_L261202b_hearing.png", "il_L261118a_deadline_clock.png"],
    ["여기서부터는 밸류노트의 해석입니다.",
     "밸류노트는 두 사람이 결국 어느 선에서 합의점은 찾더라도, 이 싸움이 쉽게 멈추지는 않을 거라고 봅니다.",
     "1월 민주당이 상원을 잡으면 워런 위원장 체제가 됩니다. 엔비디아는 트럼프를 공격하는 가장 좋은 통로가 되고, 민주당은 끝까지 물고 늘어질 겁니다.",
     "청문회 당일, 트럼프 대통령은 뉴욕타임스와의 통화에서 이렇게 말했습니다. 청문회를 끝까지 보고 나면 생각을 아주 쉽게 바꿀 수도 있다.",
     "대통령은 언제든 생각을 바꿀 수 있다고 했고, 상대는 이 문제를 놓을 생각이 없습니다. 이 싸움이 엔비디아 한 회사에서 멈추기 어려운 이유입니다.",
     "규제도 변수입니다. 틸리스 의원은 다음 의회가 칩의 이동 경로를 추적하는 규제를 통과시킬 가능성이 높다고 말했습니다. 워런 의원은 중국으로 가는 칩을 막는 법안을 올해 안에 처리하겠다고 했습니다.",
     "엔비디아는 반도체 대표주입니다. SK하이닉스든 삼성전자든 SOXL이든, 반도체 주식을 가진 분이라면 실적 발표일만큼 워싱턴의 일정도 함께 보셔야 합니다."],
    [quote(["“생각을 아주 쉽게", "바꿀 수도 있다”"], "도널드 트럼프 대통령 · 2026.12.3 뉴욕타임스 통화", line=3, at=0.35, hold=8.5)],
    "ABC 2026-12-03(뉴욕타임스 인터뷰 인용) · " + SRC, "[해석] 사실과 해석 분리 · 조건이 붙은 보증", pool=["story"], v={"cut_by_line": True}, pause_after={"0": 0.6}), "밸류노트의 해석"))
sc.append(FX("watch", "docs", {"kicker": "앞으로 밸류노트가 볼 것", "title": "확인할 날짜와 신호", "cols": 1, "cw": 1240, "ch": 92, "y0": 290, "fs": 2.0,
    "docs": [{"tag": "12월 17일", "title": "러트닉 장관 증언 · 조사 중단 의혹", "date": ""},
             {"tag": "내년 1월", "title": "이사회 소환 · 정부 보증 내용 공개", "date": ""},
             {"tag": "수시", "title": "H200 중국 판매 허가 유지 여부", "date": ""}],
    "note": "밸류노트의 해석 · 매수·매도 권유가 아닙니다"},
    ["그래서 앞으로 확인할 것은 세 가지입니다.",
     "첫째, 12월 17일. 러트닉 장관이 수출 허가와 조사 중단 의혹에 무엇이라고 답하는지입니다.",
     "둘째, 내년 1월. 위원장이 바뀐 뒤 엔비디아 이사회가 소환되는지, 그리고 정부가 한 보증의 내용이 공개되는지입니다.",
     "셋째, H200 중국 판매 허가가 그대로 유지되는지입니다. 이 허가가 흔들리면 엔비디아의 중국 매출뿐 아니라, 그 칩에 들어가는 메모리를 공급하는 한국 반도체 기업의 물량 전망에도 영향을 줄 수 있습니다."],
    "", "[볼 것] 날짜와 신호", at=[("첫째", 0), ("둘째", 1), ("셋째", 2)]))

# ───────── 마무리 ─────────
DEFAULT_BR[0] = ["jt_oath", "jt_yesno", "jt_smuggle", "jt_calls"]
sc.append(S([VX(OATH, 44, 6), "il_L261119u_calendar_pin.png"],
    ["칩이 어디로 갔는지는 아직 아무도 끝까지 확인하지 못했습니다. 문자는 지워졌고 보증의 내용은 공개되지 않았습니다.",
     "이 동맹이 계속될지는, 12월 17일부터 하나씩 드러날 겁니다.",
     "여러분은 어떻게 보십니까? 유지일까요, 균열일까요? 댓글로 남겨 주세요."],
    [], "", "[마무리] [북엔드] [콜백] 누가 진실을 말하나", pool=["gov"], v={"cut_by_line": True}, pause_after={"0": 0.7}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})


# ── 2026-12-05 22:00 대표 "최대한 보완": 한국 시청자가 모르는 의원 원음을 줄여 흐름을 '11일 → 보증 → 돈 → 문자 → 주주 위험'으로 ──
_DROP = ["[11일] 미리 알았나", "[문자] 여당의 보존 요구", "[문자] 원음⑩", "[러트닉] 원음⑫", "[러트닉] 세 번의 요구", "[러트닉] 원음⑬", "[R7] [러트닉] 12월 17일"]
_n0 = len(sc); sc = [x for x in sc if not any(d in x.get("note", "") for d in _DROP)]; assert _n0 - len(sc) == len(_DROP), (_n0, len(sc))

# ── 2026-12-05 대표 07:08: 화면은 문장마다 직접 지정. 청문회 화면은 그 문장이 말하는 의원이 나올 때만(이름판 확인), 같은 원본 8초 이하 ──
for _s in sc:
    if any("_fx_" in c["lib"] for c in _s["v"].get("cuts", [])): HOLD(_s)
J_ = lambda k: f"il_L261205j_{k}.png"
K_ = lambda k: f"il_L261205k_{k}.png"
b = lambda n, t: ("jt_" + n, t)
CUTS = {
 "[훅] 이상한 점": [[b("truth", 8), b("frontpage", 60), b("oath", 12)], [J_("return_lobby"), J_("investigation_boxes"), "L261118a_chip_crate.png", "L261121j_white_mansion_night.png"]],
 "[훅] 질문": [["L261121j_chandelier.png", "L261205b_chip_red.png"], ["L261123s_phone_red_night.png", b("calls", 40)], ["ai_p1117_trump_steeple.jpeg", "L261205b_phone_delete.png"], ["ai_p1117_huang_papers_worry.jpeg", "L261117n_board_minutes.png"]],
 "[배경] 사임": [[J_("hearing_wide")], [J_("resign_lobby"), "L261113g_beijing_dusk.jpeg"]],
 "[배경] 첫 공개 증언": [[b("oath", 7), b("smuggle", 2)], [b("scott_open", 40)]],
 "[추궁] 뒤집힌 말": [[b("smuggle", 50), "L261114t_shanghai_night.png"], [b("frontpage", 2), K_("interview_tv")]],
 "[R1]": [[b("yesno", 56), K_("newsroom")], ["L261119u_dc_night_aerial.png"]],
 "6일 만에": [[J_("board_vote"), "L261111h_boardroom.jpeg"], [b("calls", 2)]],
 "통화 3번": [["L261117n_phone_night_office.png"], [b("vance", 3)]],
 "보증 정리": [[J_("vp_phone"), "L261114t_conf_phone.png"], [b("return", 19), b("calls", 53)], ["L261118a_boardroom_seven.png"]],
 "틸리스 소개": [[b("tillis1", 18), b("dilemma", 4)]],
 "[R3]": [["L261118a_hook_chess_night.png", J_("two_doors")], [b("dilemma", 28)], ["L261113a3_s48_capitol.png"]],
 "민주당의 설명": [[J_("donation_check"), b("warren_open", 4)]],
 "부인한 것": [[J_("gala_table"), K_("resort_night")], ["L261202b_signing.png", "L261121i_signing_desk.png"], [b("warnock", 38)]],
 "연회장으로": [[b("warnock", 46), b("warnock", 58)]],
 "[돈] 50%에서 25%": [["L261202b_door_corridor.png", J_("two_chairs")]],
 "어떻게 연락했나": [["L261113a_chip_wafer_gold.jpeg", "ai_p1117_huang_window_city.jpeg", "L261202b_phone_night.png"]],
 "[가짜 결말]": [["L261117n_night_desk_lamp.png", K_("empty_notebook")], ["ai_p1117_huang_steeple_dark.jpeg", J_("empty_chat"), J_("shredded")], [J_("archive_boxes"), K_("dark_phone_drawer")]],
 "알 수 없는 것": [["L261203d_window_night.png", K_("notebook_pen"), "L261202b_glass_meeting.png"], [K_("handshake_dark"), b("alsobrooks", 16)]],
 "[문자] 없었다": [[b("alsobrooks", 23)]],
 "증인석에 없던": [["L261202k_hearing_mic.png", K_("witness_crop")], [J_("commerce_building"), K_("export_papers"), K_("printing_press")], [b("tillis1", 20), J_("subpoena_paper"), b("vote", 22)], ["L261118a_office_tower_lights.png", "L261119u_capitol_crowd.png"]],
 "처음의 질문": [[b("truth", 2)], [b("close", 14)]],
 "1월 위원장 교체": [[b("close", 6), b("frontpage", 20)], ["L261114t_capitol_night.png", "L261107m_capitol_dawn.jpeg"], [b("ricketts", 24), "L261109p_boardroom_empty.jpeg"]],
 "투자자가 놓치면": [["commons_nvidiahq_2.jpg"], [b("hagerty", 3)]],
 "지금 상태": [["L261202b_tower_night.png", "L261123s_tower_night.png"], ["commons_nvidiahq_1.jpg", J_("empty_ceo_chair")], ["L261121j_storm_skyline.png"]],
 "[해석]": [[J_("etf_screen")], ["L261118a_glass_boardroom.png", J_("assurance_letter"), "L261116p_dc_aerial_night.png"], ["ai_p1117_huang_spotlight_full.jpeg", "L261118a_storm_city.png"], [J_("phone_newspaper"), K_("oval_desk_empty")], ["L261118a_deadline_clock.png", J_("chart_capitol"), "L261119t_calendar_january.png"], [b("dilemma", 20), K_("tracking_chip"), b("frontpage", 42)], [K_("investor_phone"), "L261119u_calendar_pin.png"]],
 "[마무리]": [[J_("chip_port"), "L261116p_phone_blue.png"], [b("yesno", 48)], [K_("senate_steps")]],
}
_hit = set(); _LS = lambda l: len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) / 6.1 + 0.6
SPLIT = {"[가짜 결말]": 2, "[해석]": 4}   # 인용 카드는 장면 끝까지 남는다 → 인용 문장을 장면의 마지막 줄로 (2026-12-05 검수)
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
                n = n if n.startswith(("il_", "ai_", "commons_")) else "il_" + n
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
# 음악(2026-12-05 대표 "평소에 안 쓰던 거, 우리가 만든 걸로"): 자체 제작 곡만. 인트로 intro_conspiracy, 본편은 긴장감 곡을 새 순서(a → b2 → b1)로
spec["music"] = dict(spec["music"], bed=["social/music/own/bed_tension_a.mp3@0", "social/music/own/bed_tension_b2.mp3@0", "social/music/own/bed_tension_b1.mp3@0"],
                     intro_by_owner="2026-12-05 00:59 대표 '음악도 평소에 우리 안 쓰던 거 잘 골라서, 우리가 만든 걸로'", note="2026-12-05 대표 '평소 안 쓰던 자체 제작 곡' — 인트로 intro_conspiracy · 본편 bed_tension a→b2→b1(자체 곡, 새 순서) · r181")
TITLE = "트럼프와 젠슨 황의 동맹, 깨질까 | 청문회 3시간 실제 영상에서 찾은 유지 신호 4개, 균열 신호 4개"
spec.update({
 "id": ID, "company": "NVDA", "no_data": True, "series": "", "plan": "P261205-jensen",
 "scheduled_at": "2026-12-06T12:30:00+09:00", "manual": True, "qa_rev": 30,
 "opening": "워런 실제 영상 → 11일 만의 복귀·대통령이 챙김 → 이 동맹 계속될까 깨질까 → 25%·통화 3번·생각을 쉽게 바꿀 수도",
 "hook_type": "원음 콜드 오픈 + 이상한 점 + 질문",
 "endscreen_target": "L261204-ant-btc", "endscreen_also": "L261205-warsh",
 "title": TITLE,
 "doc_title": "트럼프와 젠슨 황의 동맹, 깨질까",
 "title_en": "Will the Trump–Jensen Huang alliance break? Signals from the Senate hearing",
 "description_head": "트럼프 대통령과 젠슨 황의 동맹은 계속될까요, 깨질까요? 12월 3일 미국 상원 은행위원회 청문회 3시간 실제 영상에서 양쪽 힌트를 찾았습니다.\n동맹을 묶은 돈(취임식 100만 달러, 백악관 연회장 2,500만 달러(약 335억 원), H200 중국 매출의 25% 정부 몫), 동맹이 움직인 11일(대통령 두 번·부통령 한 번의 통화와 이사회 보증 제안), 그리고 균열 신호(지워진 메시지, 러트닉 장관 소환장, 1월 위원장 교체, '생각을 아주 쉽게 바꿀 수도 있다'는 대통령의 말)까지 정리했습니다. 엔비디아는 반도체 대표주라, 이 동맹이 흔들리면 SK하이닉스·삼성전자·SOXL 등 반도체 주식 전체가 함께 영향을 받습니다.\n\n※ 문자 삭제와 50%→25% 협상은 젠슨 황의 공개 발언이 아니라 12월 1일 하원 비공개 증언을 들은 의원의 설명입니다.\n※ 썸네일과 일부 장면은 AI로 생성한 이미지입니다. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "description_en": "We follow the full three-hour Senate Banking Committee hearing of Dec 3, 2026 with Nvidia CEO Jensen Huang: the 11 days between his resignation and reinstatement, the calls from President Trump and Vice President Vance, the assurances offered to Nvidia's board, the $25 million ballroom donation, and the deleted messages described by House lawmakers. Original audio with Korean subtitles, plus the other side's account. Interpretation is ours. Not investment advice.",
 "pinned_comment": "트럼프와 젠슨 황의 동맹, 유지일까요 균열일까요?\n다음 날짜: 12월 17일 러트닉 상무장관 상원 청문회.\n더 보기 👉 www.valuenote.co.kr\n\n※ 실제 영상: 미국 상원 은행위원회 청문회 2026.12.3. 문자 삭제·50%→25%는 12월 1일 하원 비공개 증언을 들은 의원의 설명입니다. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["동맹을 묶은 돈 25%", "동맹이 움직인 11일", "생각을 바꿀 수도 있다", "유지 신호와 균열 신호"],
 "hook_hide": ["딜레마", "조건이 붙", "불이익"],
 "visual_review": {"photos_viewed": "2026-12-05 08:50: 새 사진 40장(L261205j 24, L261205k 16)과 기존 사진 55장을 모음 시트로 직접 확인. 글자가 보이는 news_stack은 빼고 empty_witness_chair는 이름판을 잘라 씀",
   "line_map": "2026-12-05 08:50: 모든 장면의 화면을 문장별로 직접 지정(CUTS), 자동 채움(BR) 없음. 청문회 화면 43조각은 이름판으로 의원 확인",
   "ai_person_ok": ["ai_p1117_huang_papers_worry.jpeg", "ai_p1117_trump_steeple.jpeg", "ai_p1117_huang_window_city.jpeg", "ai_p1117_huang_steeple_dark.jpeg", "ai_p1117_huang_spotlight_full.jpeg"],
   "ai_person_removed": ["ai_p1117_huang_corridor_light.jpeg(물러났다는 말에 웃는 표정)", "ai_p1117_huang_table_lamp.jpeg(웃음)", "ai_huang_dark_169.png(웃음)", "ai_p1117_huang_closeup.jpeg", "ai_p1117_huang_papers_worry.jpeg", "ai_p1117_trump_arms_red_tie.jpeg(웃음)"]},
 "viewer_question": "트럼프와 젠슨 황의 동맹은 계속될까, 깨질까",
 "tags": ["젠슨 황", "엔비디아", "젠슨 황 청문회", "도널드 트럼프", "엔비디아 주가", "엘리자베스 워런", "하워드 러트닉", "JD 밴스", "H200", "메가스피드", "SOXL", "반도체 수출 통제", "반도체 주가", "SK하이닉스", "삼성전자"],
 "search_keywords": ["젠슨 황 청문회", "엔비디아 주가", "젠슨 황 트럼프", "엔비디아 중국 수출", "러트닉 청문회"],
 "sources": ["미 상원 은행위원회 청문회 2026.12.3(WSJ 중계)", "NPR·CNBC·ABC·CBS 보도"],
 "format_note": "2026-12-05 00:50~00:59 대표 'Just In Time 방식 그대로 — 남들이 안 다룬 각도, 원음 하나로 처음부터 끝까지, 기승전결, 자체 제작 음악' — 진행자 컷 없음, 원음 비중 약 40%",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 구간은 유튜브 자막 시각으로 잡고 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-12-05 — 썸네일은 drafts/L261205-jensen_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "ai_p1117_huang_papers_worry.jpeg", "focus_x": 0.6, "l1": "트럼프 × 젠슨 황", "l2": "동맹 깨지나", "pos": "left"},
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
