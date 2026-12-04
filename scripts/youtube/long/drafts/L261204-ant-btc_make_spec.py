import json, os, re, subprocess
# 앤트로픽 3억 주 풀리기 12일 전, 비트코인이 제물이 됐다 (2026-12-04 대표 08:53~09:37)
# 원고: 프로젝트 문서 claude/youtube/drafts/L261204-ant-btc-script.md · 기획 P261204-ai-crypto-plan.md v3 · 관리자 요청 R2612040940antbtc
# 한 축: "돈이 없는 시장에서, 비트코인을 내주고 누가 무엇을 얻었나"
#   12/3 비트코인 -14%(해킹 없음) vs 같은 날 앤트로픽 사상 최고 → 돈이 없는 시장 → 달력(11/16 사전 공유~12/15 3억 주)
#   → 공포를 파는 회사(색스 vs 아모데이) → 보안은 새 가치가 아니다 → 왜 비트코인(주인 없음, 합의) → 세일러 "크립토 팔고 AI·보안 산다"
#   → 반대 근거 → 제작진의 해석 "비트코인은 제물이었다" + 보호예수 계단 → 앞으로 볼 것
# 원칙: 의도 단정 금지(해석은 "제작진의 해석"으로 분리), 원음+한국어 자막(더빙 없음), 진행자 컷 3회, 사진보다 영상, 매수·매도 판단 없음
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
ID = 'L261204-ant-btc'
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
                        "-vf", CROP.get(name, "") + "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", LIB + out], check=True)
    return out

def cut(*names):
    r = []
    for n in names:
        n = n if '.' in n else G(n)
        if not any(p in n for p in PENDING): assert os.path.exists(LIB + n), ('missing', n)
        r.append({"lib": n}); USED.add(n)
    return r

POOLS = {
 "market": ["il_L261123s_trading_floor_red.png", "il_L261113a3_s29_wallstreet.jpeg", "il_L261108p_analyst_desk.jpeg", "il_L261110a_exchange_night.jpeg", "il_L261123s_magnifier_chart.png", "il_L261119u_trader_calm.png", "il_L261129s_trading_desk.png", "il_L261113a_screen_line.jpeg", "il_L261107m_silhouette_screens.jpeg", "il_L261110a_giant_screen.jpeg"],
 "money": ["il_L261119t_empty_wallet.png", "il_L261109p_contract_cash.jpeg", "il_L261118a_hook_chips_cash.png", "il_L261113g_coin_hand.jpeg", "il_L261113a_trader_gold.jpeg", "il_L261123s_dice_desk.png"],
 "crypto": ["il_L261121k_crypto_coin_fall.png", "il_L261119u_split_coins.png", "il_L261119u_two_faces_coin.png", "il_L261113g3_coin_jar.jpeg", "il_L261114t_coins_scale.png"],
 "lock": ["il_L261121j_padlock_shatter.png", "il_L261121j_vault_crack.png", "il_L261119u_padlock_crack.png", "il_L261121i_encrypted_vault.png", "il_L261119u_vault_ai.png", "il_L261119u_robot_lock.png", "il_L261121i_thumb_lock.jpeg", "il_L261109p_locked_drive.jpeg", "il_L261118a_key_closeup.png", "il_L261119u_fortress_wall.png"],
 "cyber": ["il_L261121i_data_harvest.png", "il_L261117n_server_close.png", "il_L261117n_developer_night.png", "il_L261116p_dc_aerial_night.png", "il_L261113a3_s24_datacenter.png", "il_L261117n_lab_night.png"],
 "gov": ["il_L261114t_capitol_night.png", "il_L261114t_pentagon.png", "il_L261119u_dc_night_aerial.png", "il_L261121j_white_mansion_night.png", "il_L261113a3_s48_capitol.png"],
 "time": ["il_L261119t_calendar_january.png", "il_L261119u_calendar_pin.png", "il_L261107s_calendar_flip.jpeg", "il_L261119u_repeat_clock.png", "il_L261107s_clock_close.jpeg", "il_L261129s_calendar_desk.png"],
 "story": ["il_L261118a_conspiracy_wall.png", "il_L261117n_night_desk_lamp.png", "il_L261118a_hook_chess_night.png", "il_L261118a_office_tower_lights.png", "il_L261121j_storm_skyline.png", "il_L261118a_storm_city.png", "il_L261123s_tower_night.png", "il_L261117n_late_office_light.png"],
}
USED = set()
NOTE_POOL = [("[훅] 폭락", ["crypto", "market"]), ("해킹은 없었다", ["lock"]), ("[훅] 질문", ["money", "time"]), ("[R1]", ["market", "money"]),
 ("11/16", ["gov", "time"]), ("상장", ["market"]), ("머스크", ["cyber"]), ("NSA", ["gov"]), ("[달력] 프린스 · [콜백] 훅 원음", ["cyber"]), ("꼬리표", ["story"]),
 ("공포 마케팅", ["story"]), ("6주", ["cyber"]), ("얻은 것", ["market"]), ("새 가치", ["lock"]), ("[보안] 이야기", ["story", "money"]),
 ("[비트코인] 구조", ["crypto"]), ("극적인", ["crypto", "lock"]), ("[돈] 정리", ["market", "crypto"]), ("[반대]", ["gov"]), ("의도가", ["market"]),
 ("제물", ["crypto"]), ("[마무리]", ["time", "crypto"])]
def S(cuts, lines, sketch=None, src="", note="", pool=None, **kw):
    v = {"type": "media", "full": True, "wash": "none", "cuts": cut(*cuts), "wash_amt": 0.85, "cine": True, "doc_cine": True}
    v.update(kw.pop('v', {}))
    sec = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for l in lines) / 6.1 + 0.6 * len(lines) + sum(float(x) for x in (kw.get('pause_after') or {}).values()) + kw.get('hold', 0)
    need = int(-(-sec // 4.2))
    if pool is None:
        pool = next((v_ for k_, v_ in NOTE_POOL if k_ in note), ["story"])
    pools = [pool] if isinstance(pool, str) else pool
    k = 0
    while len(v["cuts"]) < need and k < 40:
        pl = POOLS[pools[k % len(pools)]]; k += 1
        cand = next((x for x in pl if x not in USED and all(c["lib"] != x for c in v["cuts"])), None)
        if cand: v["cuts"].append({"lib": cand}); USED.add(cand)
    if len(v["cuts"]) > len(lines): v.pop("cut_by_line", None)
    if not v.get("cut_by_line") and len(v["cuts"]) > 1:
        d = round(max(2.0, sec / len(v["cuts"])), 2)
        for c in v["cuts"][:-1]: c["d"] = d
    d = {"v": v, "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}
    d.update(kw)
    return d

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

def P(t, s="", line=0, at=0.4, color="red"): return {"kind": "punch", "text": t, "sub": s, "line": line, "at": at, "color": color, "hold": 2.6}
def quote(rows, by, line=0, at=0.2): return {"kind": "quote", "rows": rows, "by": by, "line": line, "at": at}
def INS(img=None, head=None, src="", cap="", line=0, at=0.1, pos="right", w=600, rot=-1.5, dur=4.0, y="low"):
    if img and not os.path.exists(LIB + img): PENDING.add(img)
    b = {"kind": "inset", "line": line, "at": at, "pos": pos, "w": w, "rot": rot, "dur": dur, "y": y}
    if img: b.update(img=img, cap=cap)
    else: b.update(head=head, src=src)
    return b

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261204-ant-btc_fx.py ──
TAG = 'L261204ab'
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

SPD = "ab_sigel_speed"; PRN = "ab_sigel_prince"; SAY = "ab_saylor"; SAK = "ab_sacks_bbg"; AMO = "ab_amodei_60m"; AAR = "ab_aaronson"
COIN = "coins_38406"; DC = "datacenter_23282"; APP = "app_ant_L261120"

sc = []
# ───────── 훅 ─────────
sc.append(SOT("hook", "매튜 시겔", "반에크 디지털자산 리서치 총괄 · CNBC 2026.12.3", "CNBC 2026-12-03", "[훅] 원음① 말할 수 없는 브리핑"))
sc.append(S([V(COIN, 2, 6), "il_L261107m_trading_red.jpeg", "il_L261110a_red_screens.jpeg"],
    ["방금 들으신 건, 12월 3일 아침 미국 경제 방송 CNBC에 나온 한 분석가의 말입니다. 그날 비트코인이 하루 만에 14% 넘게 빠졌습니다.",
     "장중 5만 1천 달러 아래. 2024년 8월 이후 가장 낮은 가격입니다."],
    [P("비트코인 -14%", s="12월 3일 장중 · 2024년 8월 이후 최저", line=1, at=0.1)],
    "야후 파이낸스 · CNBC(코인메트릭스) 2026-12-03", "[훅] 폭락", v={"cut_by_line": True}))
sc.append(FX("split", "vs2", {"hl_style": "pop", "kicker": "2026년 12월 3일 · 같은 날", "title": "정반대로 움직인 두 자산", "items": [
        {"k": "비트코인", "big": "-14%", "sub": "2024년 8월 이후 최저"},
        {"k": "앤트로픽", "big": "123달러", "sub": "상장 이후 최고가", "hi": True}],
        "foot": "장중 기준 · 야후 파이낸스 · 이코노타임스 2026-12-03"},
    ["그런데 같은 날, 정반대로 움직인 주식이 하나 있었습니다.",
     "상장 이후 가장 높은 가격을 찍은 회사. 앤트로픽입니다."],
    "이코노타임스·스톡애널리시스 2026-12-03(장중 123.18달러)", "[훅] 같은 날 정반대", hl=[("정반대로", 0), ("앤트로픽입니다", 1)]))
sc.append(S(["il_L261113g_bank_vault_door.jpeg", "il_L261105h_padlock.jpeg"],
    ["먼저 분명히 해 두겠습니다. 이날 비트코인은 해킹당하지 않았습니다.",
     "뚫린 지갑도, 도난당한 코인도 없었어요."],
    [], "코인베이스 2026-11-28 · 정부 기관 공동 성명 2026-12-02(즉각적 위협 아님)", "[훅] 해킹은 없었다", v={"cut_by_line": True}))
sc.append(S(["il_L261109p_money_loop.jpeg", "ai_p1117_amodei_steeple.jpeg", "il_L261119t_share_unlock.png"],
    ["그럼 비트코인은 왜 무너졌을까요? 그리고 돈이 말라 버린 이 시장에서, 비트코인을 내주고 누가 무엇을 얻었을까요?",
     "답은 달력 하나에 있습니다.",
     "12일 뒤, 앤트로픽 주식 3억 주가 시장에 풀립니다."],
    [P("12일 뒤 3억 주", s="12월 15일 · 앤트로픽 보호예수 첫 해제", line=2, at=0.1)],
    "앤트로픽 최종 투자설명서(424B4, 2026-11) · 크립토브리핑 2026-11", "[훅] 질문 · [약속]", v={"cut_by_line": True}, pause_after={"1": 0.8}))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "il_L261116p_wallst_red.png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트 지금 시작합니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})

# ───────── 돈이 없는 시장 ─────────
sc.append(CH(PRES("pres4_a_front_calm.mp4", "이 이야기는, 지금 시장에 돈이 없다는 데서 시작합니다.", "[진행자①] 돈이 없는 시장"), "돈이 없는 시장"))
sc.append(FX("nomoney", "board", {"kicker": "2026년 11월 · 미국 시장", "title": "새 돈이 들어오지 않는다", "cols": 3, "step": 1.6, "th": 260, "y0": 340,
    "tiles": [{"name": "나스닥 한 주", "v": "-10%"}, {"name": "비트코인 ETF 11월", "v": "순유출"}, {"name": "12월 9일 연준", "v": "인상?"}],
    "fs": 1.35, "fs2": 1.0, "note": "자료: 비인크립토(쿠코인 벤처스) 2026-12 · CME 페드워치"},
    ["11월, 나스닥은 한 주 만에 10% 빠졌습니다. 2020년 3월 이후 가장 나쁜 한 주였습니다.",
     "미국 비트코인 ETF에서는 한 달 내내 돈이 빠져나갔고요.",
     "게다가 12월 9일, 미국 연준은 금리를 또 올릴 가능성이 높습니다. 돈의 값이 비싸지는 시장입니다."],
    "비인크립토 2026-12(쿠코인 벤처스 분석) · CME 페드워치", "[돈] 세 가지 숫자", at=[("나스닥은", 0), ("비트코인 ETF", 1), ("12월 9일", 2)]))
sc.append(S(["il_L261105g_cin_tradingfloor.jpeg", "il_L261113a_cash_count.jpeg", "il_L261119u_bluescreen_hall.png"],
    ["이런 시장에서 어떤 주식이 오르려면, 새 돈이 들어오거나 다른 곳에 있던 돈이 옮겨 와야 합니다.",
     "새 돈이 없다면, 돈은 어딘가에서 빠져나와야 합니다.",
     "그리고 돈을 가장 빠르게 움직이는 힘은, 언제나 공포였습니다."],
    [], "", "[R1] 공포가 돈을 옮긴다", v={"cut_by_line": True}, pause_after={"1": 0.6}))

# ───────── 달력 하나 ─────────
sc.append(CH(S(["il_L261114t_calendar_desk.png", "ai_amodei_arms_right.jpeg"],
    ["앤트로픽의 지난 3주를 달력에 놓아 보겠습니다.",
     "11월 16일. 앤트로픽은 암호 연구 초안을 외부 암호학자들과 미국 정부 관계자들에게 먼저 보여 줍니다. 대중에게 공개하기 2주 전입니다. 공개 전에 전문가 검토를 받는 절차이기도 합니다."],
    [P("11월 16일", s="암호 연구 초안 · 정부에 먼저", line=1, at=0.05)],
    "에어위클리 2026-11-30(앤트로픽 발표)", "[달력] 11/16", v={"cut_by_line": True}), "달력 하나"))
sc.append(S(["il_L261114t_ipo_bell.png", "commons_nasdaqsite_1.jpg"],
    ["11월 19일. 앤트로픽이 나스닥에 상장합니다. 공모가 83달러, 역사상 가장 큰 상장이었습니다.",
     "그리고 5일 뒤, 양자컴퓨팅의 권위자 스콧 애런슨 텍사스대 교수가 블로그에 한 줄을 씁니다. AI 연구소들이 폭탄급 결과를 쥐고 있다고 거의 확신한다."],
    [quote(["AI 연구소들이 폭탄급 결과를", "쥐고 있다고 거의 확신한다"], "스콧 애런슨 · 2026.11.24 블로그", line=1, at=0.35)],
    "포크로그 2026-11 · 크립토브리핑 2026-11-25(애런슨 블로그)", "[달력] 11/19 상장 · 11/24 애런슨", v={"cut_by_line": True}))
sc.append(SOT("aaronson", "스콧 애런슨", "텍사스대 오스틴 교수 · 전 오픈AI 연구원", "The Pretrained Pod 2026-12-02", "[달력] 원음② 폭탄의 뜻"))
sc.append(S(["commons_musk_3_wide.jpg", "il_L261117n_code_screen.png", "il_L261119u_old_code_light.png"],
    ["소문은 순식간에 번졌습니다. 11월 29일엔 일론 머스크까지, 여러 사람에게 들었다고 답합니다.",
     "11월 30일. 앤트로픽이 283쪽짜리 논문을 포함해 암호 연구 논문 4편을 공개합니다.",
     "같은 날 앤트로픽 주가는 하루 16% 올랐습니다."],
    [P("+16%", s="11월 30일 앤트로픽 · 논문 공개 · MSCI 편입", line=2, at=0.1)],
    "바이라인네트워크 2026-12 · 에어위클리 2026-11-30 · 로이터(MSCI 편입)", "[달력] 머스크 · 11/30 논문", v={"cut_by_line": True}))
sc.append(S(["il_L261119u_nsa_hq.png", "il_L261107m_capitol_dawn.jpeg"],
    ["12월 2일. 미국 국가안보국과 백악관, 사이버보안청이 성명을 냅니다.",
     "AI 기업들이 알려 온 발견이 양자 기술과 결합하면, 암호 체계에 중대한 위협이 될 수 있다. 새 암호로 서둘러 옮겨라.",
     "그런데 같은 정부에서, 엇갈린 메시지도 함께 나왔습니다. 미국 투자사 반에크의 분석가가 CNBC에서 이렇게 정리했습니다."],
    [quote(["AI 기업들이 알려 온 발견,", "암호 체계에 중대한 위협"], "미 국가안보국 등 공동 성명 · 2026.12.2", line=1, at=0.1)],
    "CBS·NBC·포춘 2026-12-02~03", "[달력] 12/2 NSA", v={"cut_by_line": True}))
sc.append(SOT("prince1", "매튜 시겔", "반에크 디지털자산 리서치 총괄 · CNBC 2026.12.3", "CNBC 2026-12-03", "[달력] 원음③ 엇갈린 메시지"))
sc.append(S([V(PRN, 32, 6), "il_L261119u_hacker_room.png"],
    ["그리고 그날 밤, 처음에 들으신 그 글이 올라옵니다. 인터넷 보안 회사 클라우드플레어의 CEO 매튜 프린스.",
     "말할 수 없는 걸 브리핑받았다는 글. 그다음 일을, 같은 분석가가 이렇게 전합니다."],
    [], "CNBC 2026-12-03", "[달력] 프린스 · [콜백] 훅 원음", v={"cut_by_line": True}))
sc.append(SOT("prince2", "매튜 시겔", "반에크 디지털자산 리서치 총괄 · CNBC 2026.12.3", "CNBC 2026-12-03", "[달력] 원음④ 지운 답글"))
sc.append(FX("calendar", "timeline", {"kicker": "앤트로픽의 3주", "title": "너무 촘촘한 간격", "fs": 1.2, "ky": 190, "points": [
        {"date": "11.16", "v": 1, "big": "정부에 초안 먼저", "up": True},
        {"date": "11.19", "v": 1.6, "big": "나스닥 상장", "up": False},
        {"date": "11.30", "v": 2.6, "big": "논문 공개 · +16%", "up": True},
        {"date": "12.2", "v": 3.2, "big": "NSA 경고", "up": False},
        {"date": "12.3", "v": 4.2, "big": "비트코인 -14%", "up": True, "color": "red"},
        {"date": "12.15", "v": 2.2, "big": "3억 주 해제", "up": False, "color": "red"}],
        "note": "자료: 앤트로픽 투자설명서(424B4) · CNBC · 에어위클리 · 이코노타임스"},
    ["12월 3일 아침, 8개 빅테크가 이 경고를 지지하는 공동 성명을 냈고, 비트코인이 무너졌습니다. 그리고 앤트로픽은 사상 최고가를 찍습니다.",
     "이 달력의 마지막 칸. 12월 15일, 상장 전부터 앤트로픽 주식을 가진 대주주들의 물량 3억 300만 주가 처음으로 팔 수 있게 풀립니다.",
     "우연일 수도 있습니다. 그런데 간격이, 너무 촘촘하지 않습니까?"],
    "CNBC 2026-12-03(공동 성명 8곳) · 크립토브리핑(424B4 보호예수 일정)", "[달력] 정리 · [R2] 촘촘한 간격"))

# ───────── 공포를 파는 회사 ─────────
sc.append(CH(S(["ai_p1117_amodei_arms_smile.jpeg", "il_L261113a_keynote.jpeg"],
    ["앤트로픽을 두고, 오래전부터 따라붙은 꼬리표가 하나 있습니다.",
     "이번 주에도, 전 백악관 AI 정책 책임자 데이비드 색스가 블룸버그에 나와 이렇게 말했습니다."],
    [], "블룸버그 테크 2026-12-01", "[공포] 꼬리표", v={"cut_by_line": True}), "공포를 파는 회사"))
sc.append(SOT("sacks", "데이비드 색스", "전 백악관 AI·가상자산 차르 · 블룸버그 2026.12.1", "블룸버그 테크 2026-12-01", "[공포] 원음⑤ 색스"))
sc.append(S(["il_L261109p_leak_screen.jpeg", "ai_amodei_steeple_right.jpeg"],
    ["위험을 가장 먼저, 가장 크게 말하는 회사. 그리고 그 위험을 막을 수 있는 회사도 자신이라고 말하는 회사.",
     "비판하는 쪽은 이걸 공포 마케팅이라고 부릅니다. 다리오 아모데이 대표의 생각은 이렇습니다."],
    [], "블룸버그 2025-10(색스 'fear-mongering') · 포춘 2026-08-18", "[공포] 공포 마케팅이란", v={"cut_by_line": True}))
sc.append(SOT("amodei1", "다리오 아모데이", "앤트로픽 대표 · CBS 「60분」", "CBS 「60 Minutes」", "[공포] 원음⑥ 담배 회사처럼"))
sc.append(SOT("amodei2", "앤더슨 쿠퍼 · 다리오 아모데이", "CBS 「60분」 진행자 · 앤트로픽 대표", "CBS 「60 Minutes」", "[공포] 원음⑦ 안전 연극?"))
sc.append(S(["ai_amodei_steeple2_169.png", V(DC, 4, 6)],
    ["11월 30일, 아모데이 대표는 글을 하나 더 씁니다. 다음 모델 학습을 최소 6주 늦추고 보안을 강화하겠다. 그리고 정부가 개발을 멈춰 세울 권한을 가져야 한다."],
    [P("학습 6주 연기", s="11월 30일 아모데이 대표 글", line=0, at=0.35)],
    "블룸버그 테크 2026-12-01 · 앤트로픽 2026-11-30", "[공포] 6주 연기"))
sc.append(S([V(APP, 2, 6), "il_L261113g_etf_screens.jpeg"],
    ["그리고 12월 3일, 블룸버그 인텔리전스는 AI 기반 사이버 보안이 앤트로픽의 의미 있는 새 수익원이 될 수 있다고 짚었습니다.",
     "여섯 거래일 만에 74달러에서 120달러 가까이. 이날 하루에만 시가총액이 1천억 달러 넘게 불었습니다."],
    [INS(head="AI 사이버 보안, 앤트로픽의 새 수익원", src="블룸버그 인텔리전스 · 2026.12.3", line=0, at=0.15, pos="left"),
     P("74 → 120달러", s="6거래일 · 앤트로픽 주가", line=1, at=0.2)],
    "인베스팅닷컴(야후) 2026-12-03 · 모틀리풀 2026-12-03 · 로이터(아카이드 인용)", "[공포] 얻은 것 · [R3]", v={"cut_by_line": True}))

# ───────── 왜 하필 보안인가 ─────────
sc.append(CH(S(["il_L261110a_server_aisle.jpeg", "il_L261113g2_cb_vault_door.jpeg", "commons_padlock_1.jpg"],
    ["여기서 한 가지를 짚고 가야 합니다. 보안은 새로운 가치를 만들기보다, 있던 가치를 지키는 산업입니다.",
     "반도체는 더 빠른 계산을, 배터리는 더 긴 주행을 만듭니다.",
     "보안은 아무것도 새로 만들지 않습니다. 있던 것을 지킬 뿐입니다."],
    [], "", "[보안] 새 가치가 아니다", v={"cut_by_line": True}, pause_after={"0": 0.6}), "왜 하필 보안인가"))
sc.append(FX("fear", "chain", {"kicker": "보안 예산이 늘어나는 순서", "title": "공포가 돈이 되는 길",
    "nodes": [{"k": "위험 발표"}, {"k": "공포"}, {"k": "보안 예산 증가"}, {"k": "보안 기업 매출", "hi": True}], "step": 1.4, "dx": 430,
    "note": "가트너: AI 보안 지출 2026년 513억 → 2027년 약 860억 달러(벤징가 인용)"},
    ["그래서 보안 예산은 위험이 커질 때만 늘어납니다.",
     "공포가 클수록, 기업과 정부는 쓰고 싶지 않아도 돈을 쓸 수밖에 없습니다. 가트너는 AI 보안 지출이 올해 513억 달러에서 내년 860억 달러로 늘어난다고 봅니다.",
     "12월 3일, 사이버 보안주는 하루 15% 안팎 뛰었습니다."],
    "가트너(벤징가 인용) · 스톡애널리시스 2026-12-03", "[보안] 공포 → 예산", at=[("위험이 커질 때", 0), ("공포가 클수록", 1), ("쓸 수밖에", 2), ("사이버 보안주", 3)]))
sc.append(S(["il_L261118a_hourglass_coins.png", "ai_p1117_amodei_steeple.jpeg" if False else "il_L261119u_analyst_screens.png"],
    ["물량이 풀릴 회사에 필요한 건, 실적보다 먼저 시장이 믿고 따라갈 이야기입니다.",
     "AI 시대의 위험을 가장 먼저 발견하고, 가장 먼저 경고한 회사. 결과적으로 앤트로픽은, 그 이야기를 손에 넣었습니다.",
     "그런데 이야기가 힘을 가지려면, 누군가는 그 위험을 몸으로 보여 줘야 합니다."],
    [], "", "[보안] 이야기 · [R4] 몸으로 보여 줄 누군가", v={"cut_by_line": True}, pause_after={"1": 0.7}))

# ───────── 왜 하필 비트코인인가 ─────────
sc.append(CH(FX("locks", "docs", {"kicker": "앤트로픽이 틈을 찾은 곳", "title": "자물쇠는 셋이다", "cols": 3, "cw": 540, "ch": 240, "y0": 400, "compact": True,
    "docs": [{"tag": "은행 · 인터넷", "title": "지금 쓰는 암호", "date": "깨졌다는 증거 없음"},
             {"tag": "비트코인", "title": "타원곡선 암호", "date": "이번 논문 대상 아님"},
             {"tag": "차세대 암호", "title": "양자 대비용", "date": "이론상 틈 · 실질 영향 없음"}],
    "note": "자료: 앤트로픽 2026-11-30 · 암호사고검토그룹(CIRG) · 블루밍비트·비인크립토", "fs": 2.0},
    ["그런데 반전이 있습니다. 앤트로픽이 이번에 약점을 찾은 암호는, 비트코인 암호가 아닙니다.",
     "앤트로픽이 이론상 틈을 찾은 건, 양자컴퓨터 시대에 대비해 이제 막 바꾸려던 차세대 암호입니다.",
     "그마저도 지금 쓰는 시스템에는 실질적인 영향이 없다고, 앤트로픽 스스로 밝혔습니다."],
    "앤트로픽 2026-11-30(딜룸·베타뉴스) · 블루밍비트 2026-11-30", "[비트코인] 자물쇠 셋", at=[("비트코인 암호가 아닙니다", 1), ("차세대 암호", 2), ("실질적인 영향", 2)]), "왜 하필 비트코인인가"))
sc.append(S([V(COIN, 12, 6), "il_L261118a_crypto_office_2022.png"],
    ["그런데도 가장 크게 무너진 건 비트코인이었습니다. 이유는 수학이 아니라 구조에 있습니다."],
    [], "", "[비트코인] 구조"))
sc.append(SOT("speed", "매튜 시겔", "반에크 디지털자산 리서치 총괄 · CNBC 2026.12.3", "CNBC 2026-12-03", "[비트코인] 원음⑧ 주말 vs 합의"))
sc.append(S(["il_L261113g3_coins_rise.jpeg", "il_L261118a_key_box_open.png", "il_L261113g_vault_hidden.jpeg"],
    ["은행이나 구글은 회사가 고치면 그만입니다. 비트코인에는 그런 주인이 없습니다. 자물쇠를 바꾸는 데 최대 10년이 걸릴 수 있다는 전망도 나옵니다.",
     "주인이 없어 대신 나서 줄 사람도 없는 자산. 이미 돈이 빠지고 있던 자산.",
     "공포를 보여 주기에, 비트코인은 가장 극적인 무대였습니다."],
    [P("최대 10년", s="비트코인 새 암호 전환 전망 · 제임슨 롭", line=0, at=0.65)],
    "핀비즈(제임슨 롭, 카사) · CNBC 2026-12-03", "[비트코인] 가장 극적인 무대 · [R5]", v={"cut_by_line": True}))

# ───────── 돈은 어디로 ─────────
sc.append(CH(PRES("pres4_d_hands.mp4", "그럼 이날 빠져나간 돈은 어디로 갔을까요. 세계에서 비트코인을 가장 많이 가진 회사의 회장이, 그 답을 직접 말합니다.", "[진행자②] 돈은 어디로"), "돈은 어디로"))
sc.append(SOT("saylor1", "마이클 세일러", "스트래티지 회장 · RiskReversal 2026.12.3", "RiskReversal 팟캐스트 2026-12-03", "[돈] 원음⑨ 뭘 사지"))
sc.append(SOT("saylor2", "마이클 세일러", "스트래티지 회장 · RiskReversal 2026.12.3", "RiskReversal 팟캐스트 2026-12-03", "[돈] 원음⑩ 크립토를 판다"))
sc.append(S(["il_L261123s_phone_red_night.png", "il_L261113a_phone_vs_chart.jpeg"],
    ["팔 수 있는 걸 팔고, 이야기가 있는 곳으로 산다.",
     "비트코인을 가장 많이 가진 사람조차, 이날 돈의 방향을 그렇게 설명했습니다."],
    [P("크립토를 팔고 AI·보안을 산다", s="마이클 세일러 · 2026.12.3", line=0, at=0.4)],
    "RiskReversal 팟캐스트 2026-12-03", "[돈] 정리 · [가짜 결말] · [콜백] 공포가 돈을 옮긴다", v={"cut_by_line": True}))

# ───────── 반대 근거 ─────────
sc.append(CH(PRES("pres4_a_front.mp4", "여기까지가 한쪽의 그림입니다. 이제 반대편 근거도 공정하게 보겠습니다.", "[진행자③] 반대 근거"), "반대 근거"))
sc.append(FX("counter", "docs", {"kicker": "설계라고 단정할 수 없는 이유", "title": "반대편 근거", "cols": 2, "cw": 800, "ch": 220, "y0": 300, "compact": True,
    "docs": [{"tag": "정부 기관", "title": "회사 이름을 밝히지 않았다", "date": "즉각적 위협은 아니라고도 했다"},
             {"tag": "공동 성명", "title": "오픈AI·구글도 함께", "date": "한 회사가 움직일 판이 아니었다"},
             {"tag": "비트코인", "title": "이미 반 넘게 빠져 있었다", "date": "고점 12만 6천 달러 · 금리·ETF 유출"},
             {"tag": "비판하는 쪽", "title": "정치적으로 대립해 온 사람들", "date": "색스와 앤트로픽의 오랜 갈등"}],
    "note": "자료: 이코노타임스·모틀리풀 2026-12-03 · CNBC 2026-12-03 · 토큰포스트 · 악시오스 2025-10", "fs": 1.45},
    ["국가안보국 성명은 어떤 회사의 발견인지 밝히지 않았습니다. 정부 기관들은 지금 쓰는 암호에 즉각적이고 광범위한 위협은 아니라고도 했습니다.",
     "공동 성명에는 앤트로픽의 경쟁자인 오픈AI와 구글도 이름을 올렸습니다. 한 회사가 혼자 움직일 수 있는 판이 아니었습니다.",
     "비트코인은 이미 지난해 10월 고점 12만 6천 달러에서 절반 넘게 빠져 있었고,",
     "앤트로픽을 공포 마케팅이라 비판한 쪽 역시, 앤트로픽과 정치적으로 대립해 온 사람들입니다."],
    "이코노타임스 2026-12-03 · 모틀리풀 2026-12-03 · CNBC 2026-12-03 · 토큰포스트(2025-10 고점) · 악시오스 2025-10-16",
    "[반대] 네 가지", at=[("국가안보국", 0), ("공동 성명", 1), ("비트코인은", 2), ("비판한 쪽", 3)]))
sc.append(S(["il_L261105g_cin_capitol.jpeg"],
    ["그러니 누군가 처음부터 비트코인을 겨냥해 이 판을 짰다고 단정할 근거는 없습니다."],
    [], "", "[반대] 단정할 근거 없음"))

# ───────── 설계인가, 결과인가 ─────────
sc.append(CH(S(["il_L261113g2_trading_1980.jpeg" if os.path.exists(LIB + "il_L261113g2_trading_1980.jpeg") else "il_L261114t_trading_2008.png", "il_L261119u_capitol_crowd.png"],
    ["그런데 투자자에게 중요한 건 의도가 아니라 결과입니다.",
     "결과만 놓고 보면 그림은 분명합니다. 돈이 없는 시장에서 비트코인은 공포를 대신 맞았고, 그 공포는 '보안'이라는 새 동력이 됐습니다.",
     "그리고 그 동력의 한가운데, 3억 주의 물량을 앞둔 앤트로픽이 서 있었습니다."],
    [], "", "[결론] 의도가 아니라 결과", v={"cut_by_line": True}), "설계인가, 결과인가"))
sc.append(S(["il_L261116p_calendar_cash.png"],
    ["여기서부터는 제작진의 해석입니다. 시장은 비트코인을 제물로 내주고, AI 시대의 새 이야기를 하나 샀습니다."],
    [P("비트코인은 제물이었다", s="제작진의 해석", line=0, at=0.45, color="gold")],
    "", "[해석] 제물"))
sc.append(FX("unlock", "board", {"kicker": "앤트로픽 보호예수 해제 일정 · 최대 물량", "title": "두 달 사이 13억 주", "cols": 2, "step": 1.4, "th": 200, "y0": 300,
    "tiles": [{"name": "12월 15일", "v": "3억 300만 주", "sub": "첫 해제"}, {"name": "1월 5일", "v": "3억 300만 주", "sub": "두 번째"},
              {"name": "1월 19일", "v": "3억 5,300만 주", "sub": "세 번째"}, {"name": "2월 2일", "v": "3억 5,300만 주", "sub": "네 번째"}],
    "fs": 1.35, "fs2": 1.0, "note": "출처: 앤트로픽 최종 투자설명서(424B4) · 합계 13억 1,200만 주"},
    ["문제는 이야기에는 유통기한이 있다는 겁니다.",
     "12월 15일에 3억 300만 주, 1월 5일에 3억 300만 주, 1월 19일과 2월 2일에 각각 3억 5천300만 주. 두 달 사이 13억 주 넘는 물량이 차례로 풀립니다.",
     "그 물량을 받아 줄 돈이 계속 들어오려면, 시장은 또 다른 이야기를 원하게 될 겁니다."],
    "크립토브리핑·포윅MBA 2026-11(424B4)", "[결론] 보호예수 계단 · [콜백] 돈이 없는 시장"))
sc.append(FX("watch2", "docs", {"kicker": "앞으로 밸류노트가 볼 것", "title": "이야기인가, 실적인가", "cols": 2, "cw": 800, "ch": 240, "y0": 400, "compact": True,
    "docs": [{"tag": "12월 15일 전후", "title": "앤트로픽 주변의 새 경고·발표", "date": "첫 보호예수 해제"},
             {"tag": "보안 기업 실적", "title": "급등이 실제 계약으로 이어지나", "date": "아니면 이야기로 끝나나"}],
    "note": "", "fs": 2.0},
    ["그래서 밸류노트가 앞으로 볼 것은 두 가지입니다.",
     "12월 15일을 전후해, 앤트로픽을 둘러싸고 어떤 새 경고나 발표가 나오는지.",
     "그리고 이번 보안주 급등이 실제 계약과 실적으로 이어지는지, 아니면 이야기만으로 끝나는지.",
     "그 전후로는 앤트로픽과 보안주, 비트코인 모두 흔들림이 커질 수 있습니다."],
    "", "[볼 것] 두 가지", at=[("12월 15일", 0), ("보안주 급등", 1)]))

# ───────── 마무리 ─────────
sc.append(S([V(COIN, 24, 6), "il_L261119u_hacker_room.png" if False else "il_L261118a_deadline_clock.png"],
    ["12월 3일, 비트코인은 해킹당하지 않았습니다. 그런데도 무너졌습니다.",
     "공포가 다음에 겨눌 자산은 무엇일까요. 여러분의 생각을 댓글로 남겨 주세요."],
    [], "", "[마무리] [북엔드] [콜백] 해킹은 없었다 · 다음 제물은", v={"cut_by_line": True}, pause_after={"0": 0.8}))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:거시적", "0:거시적", "0:거시적"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["시장의 흐름 뒤", "숨은 이야기를 읽는 채널", "거시적 관점으로 시장을 이해하면, 투자가 달라집니다"]},
           "lines": ["거시적 관점으로 시장을 이해하면, 투자가 달라집니다. 감사합니다. 밸류노트였습니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})

# ── 같은 사진 두 번 금지 ──
ph = [c["lib"] for x in sc for c in x["v"].get("cuts", []) if str(c["lib"]).startswith(("il_", "ai_", "commons_"))]
dups = sorted({l for l in ph if ph.count(l) > 1})
if dups: raise SystemExit(f"같은 사진 두 번: {dups}")
for _i, _s in enumerate(sc):
    _k = [(b.get("kind"), b.get("line", 0), b.get("at", 0)) for b in (_s.get("sketch") or []) if b.get("kind") in ("punch", "lower", "quote", "steps", "tl", "stamp")]
    _lines = [l for _, l, _ in _k]
    if len(_lines) != len(set(_lines)): raise SystemExit(f"겹침: 장면 {_i} 같은 줄에 강조 2개 {_k}")

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "앤트로픽 3억 주 풀리기 12일 전, 비트코인이 제물이 됐다 | 비트코인 -14% 같은 날 앤트로픽 사상 최고가"
spec.update({
 "id": ID, "company": "ANT", "no_data": True, "series": "", "plan": "P261204-ant-btc",
 "scheduled_at": "2026-12-04T21:30:00+09:00", "manual": True, "qa_rev": 22,
 "opening": "CNBC 원음(시장 충격) → 비트코인 -14% → 같은 날 앤트로픽 사상 최고 → 해킹은 없었다 → 누가 무엇을 얻었나 → 12일 뒤 3억 주",
 "hook_type": "결과 먼저 + 정반대 숫자 + 질문",
 "endscreen_target": "L261118-anthropic-ipo", "endscreen_also": "L261205-warsh",
 "title": TITLE,
 "doc_title": "비트코인은 제물이었나",
 "title_en": "Bitcoin fell 14% the day Anthropic hit a record: who gained from the encryption scare, 12 days before 303 million Anthropic shares unlock",
 "description_head": "12월 3일, 비트코인이 하루 만에 14% 넘게 빠졌습니다. 해킹은 없었습니다. 그런데 같은 날 앤트로픽은 상장 이후 최고가를 찍었습니다.\n앤트로픽은 11월 16일 암호 연구 초안을 정부와 암호학자들에게 먼저 보여 줬고, 11월 30일 논문을 공개했습니다. 12월 2일 미국 국가안보국이 새 암호로 서두르라고 경고했고, 12월 3일 빅테크 8곳이 공동 성명을 냈습니다. 그리고 12일 뒤, 앤트로픽 주식 3억 300만 주의 보호예수가 처음 풀립니다. 돈이 없는 시장에서 비트코인을 내주고 누가 무엇을 얻었는지, 원음과 함께 따라가 봅니다. 반대 근거도 함께 봅니다.\n\n※ 썸네일과 일부 재연 장면은 AI로 생성한 이미지입니다. 의도에 대한 판단은 제작진의 해석이며, 매수·매도 권유가 아닙니다.",
 "description_en": "On Dec 3 bitcoin fell 14% without any hack, while Anthropic hit a record high. We follow the calendar from Anthropic's Nov 16 pre-briefing to the Dec 15 lock-up expiry of 303 million shares, with original audio from CNBC, Bloomberg, 60 Minutes, Scott Aaronson and Michael Saylor, plus the counter-evidence. Interpretation is ours. Not investment advice.",
 "pinned_comment": "앤트로픽 보호예수 해제 일정: 12월 15일 3억 300만 주 → 1월 5일 → 1월 19일 → 2월 2일.\n비트코인은 제물이었을까요, 그냥 약했던 걸까요?\n더 보기 👉 www.valuenote.co.kr\n\n※ 원음: CNBC 2026.12.3, 블룸버그 테크 2026.12.1, CBS 60분, The Pretrained Pod 2026.12.2, RiskReversal 2026.12.3. 해석은 제작진의 의견이며 매수·매도 권유가 아닙니다.",
 "hook_promises": ["비트코인은 왜 무너졌나", "누가 무엇을 얻었나", "12일 뒤 3억 주"],
 "viewer_question": "돈이 없는 시장에서 비트코인을 내주고 누가 무엇을 얻었나",
 "tags": ["앤트로픽", "비트코인", "비트코인 폭락", "다리오 아모데이", "양자내성암호", "NSA", "보호예수", "앤트로픽 주가", "사이버 보안주", "마이클 세일러", "AI 암호 해독"],
 "search_keywords": ["앤트로픽 주가", "비트코인 폭락 이유", "AI 암호 해독", "앤트로픽 보호예수", "양자내성암호"],
 "sources": ["CNBC 2026-12-03", "블룸버그 테크 2026-12-01", "CBS 60 Minutes", "The Pretrained Pod 2026-12-02", "RiskReversal 2026-12-03", "야후 파이낸스 2026-12-03", "이코노타임스 2026-12-03", "모틀리풀 2026-12-03", "인베스팅닷컴 2026-12-03", "에어위클리 2026-11-30", "크립토브리핑(424B4)", "포윅MBA(424B4)", "CBS·NBC·포춘 2026-12-02~03", "비인크립토 2026-12", "핀비즈(제임슨 롭)", "가트너(벤징가)"],
 "format_note": "2026-12-04 09:36 대표 '앤트로픽은 곧 물량을 뱉어내야 하고 호재가 필요하다, 보안은 새 가치를 만들지 않는다, 시장은 비트코인을 희생시켜 동력을 만들었다' — 한 축으로 끝까지, 살짝 음모론 결, 해석 분리·반대 근거 필수",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-12-04 — 썸네일은 drafts/L261204-ant-btc_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "ai_p1117_amodei_steeple.jpeg", "focus_x": 0.6, "l1": "비트코인은", "l2": "제물이었다", "pos": "left"},
 "scenes": sc,
})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', sorted(PENDING))
