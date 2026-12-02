import json, os, re, subprocess
HJ = os.environ.get('HJ', '/home/claude/haeja')
LIB = HJ + '/scripts/blog/media/lib/'
OUT = HJ + '/scripts/youtube/long/specs/L261202-buffett.json'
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
        if not any(p in n for p in PENDING): pass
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

SOTS = json.load(open(os.path.join(HERE, 'L261202-buffett_sots.json'))) if os.path.exists(os.path.join(HERE, 'L261202-buffett_sots.json')) else {}
def SOT(key, clip, start, dur, lines, name, sub, src, note):
    c = SOTS.get(key, {})
    clip = c.get('clip', clip); start = c.get('start', start); dur = c.get('dur', dur); lines = c.get('lines', lines) or ["(받아쓰기 뒤 채움)"]
    if os.path.exists(LIB + clip) and c:
        _o = f"sot_L261202b_{key}.mp4"
        if not os.path.exists(LIB + _o):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", LIB + clip, "-t", str(dur + 0.4), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", LIB + _o], check=True)
        clip = _o; start = 0.0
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

# ── 코드 그래픽(fx_bw.html) — cfg를 쓰고 렌더는 drafts/L261202-buffett_fx.sh ──
GL = HJ + '/scripts/youtube/long/globe/cfg_L261202b/'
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
    clip = f"globe_L261202b_fx_{name}.mp4"
    if not os.path.exists(LIB + clip): PENDING.add(clip)
    return {"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": clip}], "wash_amt": 0.85, "cine": True, "doc_cine": True},
            "sketch_add": [], "asof": False, "src": src, "sketch": sketch or [], "lines": lines, "note": note}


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


# ═════════ 워렌 버핏 추모 롱폼 (2026-12-02 대표 14:47 "그를 기리는 15~20분 일대기, 원음 많이, 영상미 있게, 오늘 저녁 공개") ═════════
# 14:48 "마지막으로 남긴 유언이 후킹" → 훅 = 별세 15일 전(11/16) 마지막 편지 "친절은 복리로 불어난다"
# 14:56 "밸류노트가 지향하는 가치투자의 아버지, 밸류노트도 거기서 영감 — 그래서 추모 영상" → 결말 직전 한 대목
# 원칙: 추모 톤(음모론·공포 후킹 없음), 원음+한국어 자막, 화면 글자는 꼭 필요한 곳만, 사진 한 장 5초 이내, 매수·매도 판단 없음
def I(k): return "il_L261202b_" + k
def C(k):
    """공용 사진은 생성 사진과 톤이 섞이지 않게 따뜻한 흑백으로 맞춘 사본(bw_L261202b_*)을 쓴다 (대표 11/27 "처음부터 끝까지 톤을 맞출 것")"""
    src = next((LIB + "commons_" + k + e for e in (".jpg", ".jpeg", ".png") if os.path.exists(LIB + "commons_" + k + e)), None)
    out = "bw_L261202b_" + k + ".jpg"
    if src and not os.path.exists(LIB + out):
        from PIL import Image, ImageOps, ImageEnhance
        g = ImageOps.grayscale(Image.open(src).convert("RGB")); g = ImageEnhance.Contrast(g).enhance(1.08)
        r = g.point(lambda v: min(255, int(v * 1.05 + 4))); b = g.point(lambda v: int(v * 0.90))
        im = Image.merge("RGB", (r, g, b))
        if im.width > 1920: im = im.resize((1920, int(im.height * 1920 / im.width)))
        im.save(LIB + out, quality=92)
    return out[:-4] if src else "commons_" + k
def ST(t, line=0, at=0.2): return {"kind": "stamp", "text": t, "line": line, "at": at}
SRC_DIE = "버크셔 해서웨이 보도자료 2026-12-01"

sc = []
# ───────── 훅 ─────────
sc.append(SOT("nbc", "wb_nbc_dies.mp4", 0.0, 8.0, [],
    "NBC 뉴스 속보", "미국 · 2026.12.1", "NBC 뉴스 2026-12-01", "[훅] 원음① 별세 속보"))
sc.append(S([I("flowers_gate"), I("empty_chair"), C("buffett_1")],
    ["2026년 12월 1일, 워렌 버핏이 96세로 세상을 떠났습니다.",
     "버크셔 해서웨이는 그가 평화롭게 눈을 감았다고 발표했습니다."],
    [], SRC_DIE, "[훅] 별세", v={"cut_by_line": False}))
sc.append(S([I("letter_desk"), I("envelopes"), I("thanksgiving")],
    ["그는 세상을 떠나기 15일 전, 주주들에게 마지막 편지를 보냈습니다.",
     "편지에 주식 이야기는 없었습니다. 그가 마지막으로 계산한 수익률은 이것이었습니다.",
     "친절은 복리로 불어난다. 찰리와 내가 샀던 그 무엇보다 높은 수익률로."],
    [quote(["친절은 복리로 불어납니다.", "찰리와 내가 샀던 그 무엇보다", "높은 수익률로."], "워렌 버핏 · 2026.11.16 마지막 편지", line=2, at=0.0)],
    "버크셔 해서웨이 2026-11-16 추수감사절 서한(24/7 월스트리트 2026-11-26)", "[훅] 마지막 편지", v={"cut_by_line": True}, pause_after={"2": 1.2}))
sc.append(S([I("snowball"), I("newsboxes"), I("arena")],
    ["1,000만 원을 60년 만에 6,100억 원으로 불린 사람이, 마지막에 남긴 말은 왜 친절이었을까요?",
     "그 답은 96년의 일생 안에 있습니다.",
     "그가 평생 가장 후회한 투자가 무엇이었는지, 그리고 200조 원 안팎의 재산을 어디에 두고 떠났는지까지 따라가 보겠습니다."],
    [], "로이터 2026-12-01(1965~2025 버크셔 약 6,100,000%)", "[훅] [약속] 왜 친절인가 · 가장 후회한 투자 · 재산의 행방", v={"cut_by_line": True}, hold=0.6))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": I("omaha_dawn") + ".png"}], "wash_amt": 0.85, "cine": True, "ident": True},
           "lines": ["현명한 투자를 위한 경제 채널 밸류노트가, 워렌 버핏의 96년을 돌아봅니다."], "sketch_add": [], "asof": False, "src": "", "sketch": [], "dur": 6.0, "note": "[로고 인트로] 시그니처"})
_p = PRES("pres4_a_front_calm.mp4", "이야기는 1930년, 미국 한가운데의 도시 오마하에서 시작합니다.", "[진행자①] 이야기 시작"); _p["src"] = "버크셔 해서웨이 보도자료 2026-12-01(1930년 오마하 출생)"; sc.append(_p)

# ───────── 1장 대공황에 태어난 아이 ─────────
sc.append(CH(S([I("omaha_1930"), I("depression_bank"), C("howard_buffett_sr_1")],
    ["1930년 8월 30일, 워렌 버핏은 미국 네브래스카주 오마하에서 태어났습니다.",
     "대공황이 막 시작된 때였습니다.",
     "그의 첫 생일을 2주 앞두고, 증권 영업을 하던 아버지는 일하던 은행이 문을 닫으면서 일자리와 예금을 한꺼번에 잃었습니다."],
    [ST("1930 · 미국 네브래스카주 오마하")], "앨리스 슈뢰더 『스노볼』 · 로이터 2026-12-01", "[1장] 출생 · 대공황", v={"cut_by_line": True}), "대공황에 태어난 아이"))
sc.append(S([I("grocery_1936"), I("gum_grandfather"), I("boy_soda")],
    ["6살 워렌 버핏은 할아버지의 식료품 가게에서 콜라 여섯 병 묶음을 25센트에 샀습니다.",
     "그리고 동네를 돌며 한 병에 5센트씩 팔았습니다. 여섯 병을 다 팔면 5센트가 남았습니다.",
     "숫자를 세고 차익을 남기는 일을, 그는 이때부터 좋아했습니다."],
    [], "로이터 2026-12-01 · 워렌 버핏 2025-11-10 서한", "[1장] 콜라 6병", v={"cut_by_line": True}))
sc.append(S([I("ticker_1942"), I("stock_cert"), I("college_campus")],
    ["11살이던 1942년, 그는 모아 둔 돈으로 생애 첫 주식을 삽니다. 시티즈 서비스라는 회사의 우선주 세 주, 한 주에 38달러였습니다.",
     "주가는 곧 27달러까지 떨어졌습니다. 겁이 난 소년은 주가가 40달러로 돌아오자마자 팔았습니다.",
     "그 주식은 얼마 뒤 200달러를 넘었습니다.",
     "좋은 것을 샀다면 기다려야 한다. 워렌 버핏이 평생 되풀이한 이 말은, 11살의 후회에서 나왔습니다."],
    [P("200달러", "40달러에 판 첫 주식", line=2, at=0.2)], "그렉 에이블 추도문 2026-12-01 · 『스노볼』", "[1장] [R1] 첫 주식", v={"cut_by_line": True}))
sc.append(S([I("paper_route"), I("bike_porch"), I("pinball"), I("farmland")],
    ["13살에는 매일 새벽 신문 약 500부를 돌렸습니다.",
     "14살에 처음 소득세를 신고하면서, 배달에 쓴 자전거 값을 경비로 공제했습니다.",
     "고등학생 때는 중고 핀볼 기계를 이발소에 놓아 수익을 나눴고, 신문 배달로 모은 돈으로 네브래스카의 농지 40에이커를 샀습니다.",
     "대학을 마칠 무렵 그가 모은 돈은 9,800달러였습니다. 지금 가치로 10만 달러가 넘습니다."],
    [], "그렉 에이블 추도문 2026-12-01 · 『스노볼』", "[1장] 신문 배달 · 세금 신고", v={"cut_by_line": True}))
sc.append(S([I("rejection"), I("columbia"), I("book_night"), C("ben_graham_1"), I("classroom")],
    ["1950년, 20살의 워렌 버핏은 하버드 경영대학원에 지원했다가 떨어집니다.",
     "다른 학교를 찾던 그는 컬럼비아 대학교 교수 명단에서 익숙한 이름을 발견합니다.",
     "벤저민 그레이엄. 그가 19살에 읽고 인생이 바뀌었다고 말한 책, 『현명한 투자자』의 저자였습니다.",
     "그레이엄의 가르침은 단순했습니다. 주식은 종이가 아니라 회사의 일부이고, 가격이 가치보다 충분히 쌀 때만 산다.",
     "워렌 버핏은 훗날, 하버드에 떨어진 것이 자기 인생에서 가장 잘된 일 가운데 하나였다고 말했습니다."],
    [], "『스노볼』 · 로이터 2026-12-01", "[1장] 하버드 낙방 · 그레이엄", v={"cut_by_line": True}))

# ───────── 2장 100달러로 시작한 회사 ─────────
sc.append(CH(S([I("wallst_1954"), I("train_plains"), I("seven_table")],
    ["졸업 뒤 그는 스승의 회사에서 2년을 일했고, 1956년 그레이엄이 은퇴하자 뉴욕을 떠나 고향 오마하로 돌아옵니다. 25세였습니다.",
     "그해 5월, 가족과 친구 7명이 그에게 10만 5천 달러를 맡겼습니다.",
     "워렌 버핏 본인이 넣은 돈은 100달러였습니다."],
    [ST("1956 · 오마하"), P("100달러", "1956년, 본인이 넣은 돈", line=2, at=0.3)], "『스노볼』 · 버핏 파트너십 서한", "[2장] 귀향 · 투자조합", v={"cut_by_line": True}), "100달러로 시작한 회사"))
sc.append(S([I("sunroom_office"), I("ledger"), I("house_snow")],
    ["사무실은 집에 딸린 작은 방이었습니다.",
     "1958년, 그는 오마하에 3만 1,500달러짜리 집을 삽니다.",
     "그리고 세상을 떠날 때까지 68년 동안, 그 집에서 살았습니다."],
    [], "로이터 2026-12-01", "[2장] 집", v={"cut_by_line": True}))
sc.append(S([V("wb_1962_kmtv", 2, 7)],
    ["1962년, 오마하의 지역 방송이 주가 급락에 대해 한 젊은 투자자를 인터뷰합니다. 지금 남아 있는 가장 오래된 워렌 버핏의 영상입니다."],
    [], "KMTV 오마하 1962-06(네브래스카 역사협회 보관)", "[2장] 1962 영상 소개"))
sc.append(SOT("y1962", "wb_1962_kmtv.mp4", 10.0, 16.0, [],
    "워렌 버핏 (31세)", "버핏 파트너십 대표 · KMTV 1962.6", "KMTV 오마하 1962-06(네브래스카 역사협회 보관)", "[2장] 원음② 1962년"))
sc.append(S([I("phone_night"), C("omaha_1"), I("dinner_1959"), C("munger_1")],
    ["주가가 급락한 그해에도 그의 투자조합은 수익을 냈습니다. 1957년부터 13년 동안 연평균 수익률은 29.5%였고, 손실을 낸 해는 한 번도 없었습니다.",
     "그리고 이 무렵, 그는 평생의 동업자를 만납니다.",
     "1959년 오마하의 한 저녁 식사 자리. 6살 위의 변호사, 찰리 멍거였습니다.",
     "두 사람은 그날부터 64년을 함께했습니다. 워렌 버핏은 그 긴 시간 동안 둘이 한 번도 다툰 적이 없다고 말했습니다."],
    [lower("찰리 멍거", "버크셔 해서웨이 부회장 · 1924~2023", line=3, at=0.2)], "버핏 파트너십 서한(1957~1969) · 버크셔 해서웨이 2023-11-28", "[2장] 조합 성과 · 찰리 멍거", v={"cut_by_line": True}))

# ───────── 3장 가장 비싼 실수 ─────────
sc.append(CH(S([I("mill_ext"), I("mill_looms"), I("cigar_butt")],
    ["1962년, 워렌 버핏은 미국 동부의 낡은 섬유 회사 주식을 한 주에 7달러 50센트에 사기 시작합니다. 회사 이름은 버크셔 해서웨이였습니다.",
     "사업은 기울고 있었지만, 주가가 회사가 가진 자산보다 훨씬 쌌습니다.",
     "버려진 담배꽁초도 주우면 한 모금은 피울 수 있다. 그가 스스로 '담배꽁초 투자'라고 부른 방식이었습니다."],
    [ST("1962 · 미국 매사추세츠주")], "버크셔 해서웨이 2014년 주주 서한", "[3장] [R2] 버크셔 매수", v={"cut_by_line": True}), "가장 비싼 실수"))
sc.append(S([I("letter_grip"), I("boardroom"), C("berkshirehq_1")],
    ["1964년, 회사의 사장은 그의 주식을 한 주에 11달러 50센트에 되사 주겠다고 말로 약속합니다.",
     "그런데 몇 주 뒤 도착한 공식 제안서에 적힌 가격은 11달러 37.5센트였습니다. 12.5센트가 깎여 있었습니다.",
     "화가 난 워렌 버핏은 주식을 파는 대신 더 사들였고, 1965년 5월 10일 회사를 장악했습니다."],
    [P("12.5센트", "약속보다 깎인 금액", line=1, at=0.55)], "버크셔 해서웨이 2014년 주주 서한 · 로이터 2026-12-01", "[3장] 12.5센트", v={"cut_by_line": True}))
sc.append(S([I("mill_closed"), I("insurance_office"), I("office_plain")],
    ["그는 훗날 이 결정을 자기 인생 최악의 투자라고 불렀습니다.",
     "기울어 가는 섬유 사업에 20년 동안 돈이 묶였고, 공장은 결국 1985년에 문을 닫았습니다.",
     "그 돈을 처음부터 좋은 회사에 넣었다면 2,000억 달러를 더 벌었을 것이라고, 그는 2010년 방송 인터뷰에서 말했습니다.",
     "12.5센트에 대한 분노가 2,000억 달러짜리 실수가 된 겁니다. 그런데 그는 그 실수의 이름을, 끝까지 회사 간판으로 썼습니다."],
    [P("2,000억 달러", "본인이 계산한 실수의 값", line=2, at=0.35)], "CNBC 2010-10-18 인터뷰", "[3장] [약속 회수①] 가장 후회한 투자", v={"cut_by_line": True}))
sc.append(S([I("insurance_office")],
    ["전환점은 보험이었습니다. 1967년 그는 오마하의 보험사 내셔널 인뎀니티를 860만 달러에 인수합니다.",
     "보험사는 보험료를 먼저 받고, 보험금은 나중에 줍니다. 그 사이에 쌓이는 돈을 투자에 쓸 수 있다는 점을 그는 알아봤습니다.",
     "버크셔 해서웨이가 평생 투자에 쓴 자금의 원천이, 이때 만들어졌습니다."],
    [], "버크셔 해서웨이 주주 서한(내셔널 인뎀니티 1967년 인수)", "[3장] 보험", v={"cut_by_line": True}))
sc.append(S([I("candy_shop"), I("chocolate_box"), C("sees_candies_1"), I("two_men_walk")],
    ["그의 생각을 바꾼 사람은 찰리 멍거였습니다.",
     "1972년, 캘리포니아의 초콜릿 회사 씨즈캔디가 매물로 나옵니다. 가격은 2,500만 달러. 그레이엄의 기준으로는 비쌌습니다.",
     "찰리 멍거는 값을 올려도 사람들이 계속 사 먹는 브랜드라면, 그 값을 치를 만하다고 설득했습니다.",
     "평범한 회사를 싼값에 사는 것보다, 훌륭한 회사를 적당한 값에 사는 편이 훨씬 낫다. 워렌 버핏의 투자는 이때부터 달라졌습니다."],
    [quote(["평범한 회사를 싼값에 사는 것보다", "훌륭한 회사를 적당한 값에"], "워렌 버핏 · 1989년 주주 서한", line=3, at=0.0)],
    "버크셔 해서웨이 1989·2014년 주주 서한", "[3장] 씨즈캔디 · 멍거", v={"cut_by_line": True}))

# ───────── 4장 규칙 1번 ─────────
sc.append(CH(S([V("wb_1985_rule", 70, 7)],
    ["1985년, 미국 공영방송이 오마하의 사무실을 찾아갑니다. 진행자가 투자의 규칙을 묻자, 그는 이렇게 답했습니다."],
    [ST("1985 · 오마하")], "PBS 「애덤 스미스의 머니 월드」 1985", "[4장] 1985 소개"), "규칙 1번"))
sc.append(SOT("y1985", "wb_1985_rule.mp4", 18.0, 12.0, [],
    "워렌 버핏 (54세)", "버크셔 해서웨이 회장 · PBS 1985", "PBS 「애덤 스미스의 머니 월드」 1985", "[4장] 원음③ 규칙 1번"))
sc.append(S([I("diner_soda"), I("crash_1987"), I("crates_market"), C("cokehq_1")],
    ["그 규칙은 그의 가장 유명한 투자로 이어집니다.",
     "1987년 10월 주가 대폭락으로 시장이 얼어붙은 뒤, 그는 코카콜라 주식을 사들이기 시작했습니다. 1994년까지 들인 돈은 13억 달러였습니다.",
     "6살에 여섯 병 묶음으로 팔던 바로 그 콜라였습니다.",
     "버크셔 해서웨이는 이 주식을 한 주도 팔지 않았습니다. 2024년 한 해에 받은 배당금만 7억 7,600만 달러. 2년 치 배당이면 원금을 넘습니다."],
    [P("7억 7,600만 달러", "2024년 코카콜라 배당 · 원금 13억 달러", line=3, at=0.3)], "버크셔 해서웨이 2022·2024년 주주 서한", "[4장] [콜백] 코카콜라", v={"cut_by_line": True}))
sc.append(S([I("capitol"), I("bond_floor"), I("hearing")],
    ["1991년에는 평판이 걸린 위기가 찾아옵니다.",
     "버크셔 해서웨이가 대주주였던 월가의 투자은행 살로먼 브라더스가, 미국 국채 입찰에서 부정을 저지른 사실이 드러난 겁니다.",
     "회사가 무너질 위기에 그는 연봉 1달러에 임시 회장을 맡았고, 9월 4일 미국 하원 청문회에 섭니다."],
    [ST("1991 · 워싱턴")], "미국 하원 에너지·상무위 소위 1991-09-04 · 포춘 1997-10-27", "[4장] [R3] 살로먼", v={"cut_by_line": True}))
sc.append(SOT("y1991", "wb_1991_salomon.mp4", 30.0, 16.0, [],
    "워렌 버핏 (61세)", "살로먼 임시 회장 · 미국 하원 청문회 1991.9.4", "미국 하원 청문회 1991-09-04(C-SPAN)", "[4장] 원음④ 평판"))
sc.append(S([V("wb_1991_salomon", 2, 6), V("wb_fl98_ltcm", 1, 6)],
    ["살로먼은 살아남았습니다. 그리고 이 말은 지금도 2년마다 버크셔 해서웨이의 모든 경영자에게 편지로 전달됩니다.",
     "1998년 플로리다 대학교. 한 학생이, 그해 파산 직전까지 간 유명 헤지펀드에 대해 묻습니다. 노벨상 수상자들이 큰 빚을 내 운용하던 펀드였습니다."],
    [], "버크셔 해서웨이 경영자 서한 · 플로리다 대학교 1998-10-15", "[4장] 플로리다 소개", v={"cut_by_line": True}))
sc.append(SOT("fl_ltcm", "wb_fl98_ltcm.mp4", 20.0, 16.0, [],
    "워렌 버핏 (68세)", "플로리다 대학교 강연 1998.10.15", "플로리다 대학교 경영대학 강연 1998-10-15", "[4장] 원음⑤ 필요 없는 돈"))
sc.append(S([I("dotcom_party"), I("newsstand"), I("dotcom_empty"), I("newspapers_dawn")],
    ["그 원칙은 이듬해 시험대에 오릅니다. 1999년 인터넷 주식이 몇 배씩 뛰는 동안, 그는 이해하지 못하는 회사는 사지 않겠다며 한 주도 사지 않았습니다.",
     "그해 버크셔 해서웨이 주가는 20% 가까이 떨어졌고, 미국의 한 투자 주간지는 표지에 '워렌, 뭐가 문제입니까'라는 제목을 실었습니다.",
     "3개월 뒤 인터넷 거품이 터졌습니다. 나스닥 지수는 2년 반 동안 78% 떨어졌습니다.",
     "그는 달라진 것이 없었습니다. 달라진 것은 시장이었습니다."],
    [P("-78%", "나스닥 지수 · 2000.3~2002.10", line=2, at=0.45)], "배런스 1999-12-27 · 버크셔 해서웨이 1999년 연차보고서", "[4장] 닷컴 버블", v={"cut_by_line": True}))

# ───────── 5장 한국 주식을 산 사람 ─────────
sc.append(CH(S([I("seoul_2004"), I("thick_manual"), C("posco_pohang_1")],
    ["그런데 워렌 버핏이 한국 주식을 직접 골라 샀다는 사실, 알고 계셨습니까?",
     "2004년 무렵, 그는 한국 상장사들의 숫자가 한 쪽씩 실린 두꺼운 안내 책자를 한 장씩 넘겼습니다.",
     "그리고 이익에 비해 주가가 아주 낮던 회사 20여 곳을 골라, 회사 돈이 아닌 개인 돈으로 샀습니다. 한국 주식이 그만큼 쌌던 때였습니다.",
     "버크셔 해서웨이는 포스코 지분을 약 4% 사들여 한때 주요 주주가 됐습니다."],
    [ST("2004 · 한국")], "버크셔 해서웨이 주주총회 2005·2008 발언 · 2006년 연차보고서", "[5장] [R5] 한국 주식", v={"cut_by_line": True}), "한국 주식을 산 사람"))
sc.append(S([I("jet_tarmac"), I("tool_factory")],
    ["2007년과 2011년에는 직접 한국에 왔습니다.",
     "두 번 모두 전용기가 내린 곳은 서울이 아니라 대구였습니다. 버크셔 해서웨이의 손자회사가 된 절삭 공구 회사, 대구텍의 공장이 그곳에 있었기 때문입니다."],
    [], "연합뉴스 2007-10-25 · 2011-03-21", "[5장] 대구 방문", v={"cut_by_line": True}))

# ───────── 6장 돈을 버는 것보다 어려운 일 ─────────
sc.append(CH(S([I("library_hall"), I("signing"), C("buffett_gates_1")],
    ["2006년 6월, 75세의 워렌 버핏은 뉴욕에서 뜻밖의 발표를 합니다.",
     "가진 버크셔 해서웨이 주식의 85%를, 재단 5곳에 해마다 나눠 주겠다는 약속이었습니다. 당시 가치로 약 370억 달러였습니다.",
     "그는 자녀들에게 무엇이든 할 수 있을 만큼은 주되, 아무것도 안 해도 될 만큼은 주지 않겠다고 말해 왔습니다."],
    [ST("2006 · 뉴욕")], "포춘 2006-06-25 · ABC 뉴스 2026-12-01", "[6장] 기부 약속", v={"cut_by_line": True}), "돈을 버는 것보다 어려운 일"))
sc.append(S([V("wb_fl98_enjoy", 24, 6)],
    ["그는 자신의 성공이 실력만으로 된 것이 아니라고 여러 번 말했습니다. 태어난 나라와 타고난 재능부터가 운이었다는 겁니다."],
    [], "플로리다 대학교 1998-10-15", "[6장] 운 소개"))
sc.append(SOT("fl_lottery", "wb_fl98_lottery.mp4", 15.0, 18.0, [],
    "워렌 버핏 (68세)", "플로리다 대학교 강연 1998.10.15", "플로리다 대학교 경영대학 강연 1998-10-15", "[6장] 원음⑥ 운"))
sc.append(S([I("boxes_2008"), I("trader_2008"), I("doorstep_paper")],
    ["2008년 가을. 리먼 브라더스가 무너지고 전 세계 주가가 급락하던 때, 그는 무엇을 했을까요?",
     "10월 16일 아침, 뉴욕타임스에 그의 글이 실립니다. 제목은 '미국 주식을 사라. 나는 사고 있다'였습니다.",
     "남들이 욕심낼 때 두려워하고, 남들이 두려워할 때 욕심내라.",
     "그는 말로 끝내지 않았습니다. 그 몇 주 사이 골드만삭스에 50억 달러, 제너럴 일렉트릭에 30억 달러를 넣었습니다."],
    [ST("2008 · 뉴욕"), quote(["남들이 욕심낼 때 두려워하고,", "남들이 두려워할 때 욕심내라"], "워렌 버핏 · 뉴욕타임스 2008.10.16", line=2, at=0.0)],
    "뉴욕타임스 2008-10-16 기고 · 로이터 2026-12-01", "[6장] [R4] 2008년", v={"cut_by_line": True}))
sc.append(S([I("freight_train"), C("bnsf_train_1"), C("applepark_1")],
    ["이듬해에는 철도 회사 벌링턴 노던 산타페를 통째로 삽니다. 그는 이 인수를, 미국 경제의 미래에 전부를 건 투자라고 불렀습니다.",
     "2016년에는 85세의 나이에, 평생 피해 온 기술주를 삽니다. 애플이었습니다.",
     "약 310억 달러를 들인 이 주식의 가치는 한때 1,700억 달러를 넘었습니다."],
    [], "버크셔 해서웨이 2009-11-03 발표 · 2021·2023년 주주 서한", "[6장] 철도 · 애플", v={"cut_by_line": True}))
sc.append(S([I("drive_thru"), I("old_sedan"), I("reading_chair"), C("kiewit_plaza_1")],
    ["세계에서 손꼽히는 부자가 된 뒤에도, 그의 하루는 달라지지 않았습니다.",
     "아침은 출근길 맥도날드에서 3달러 안팎으로 해결했고, 하루에 콜라를 다섯 캔 마셨습니다.",
     "버크셔 해서웨이에서 받은 연봉은 40년 넘게 10만 달러였습니다.",
     "시가총액 1조 달러가 넘는 회사의 본사 직원은 30명이 채 되지 않았고, 그는 하루의 대부분을 읽는 데 썼습니다."],
    [], "HBO 「워렌 버핏이 된다는 것」 2017 · 버크셔 해서웨이 위임장 설명서", "[6장] 검소한 일상", v={"cut_by_line": True}))
sc.append(S([C("berkshiremtg_1"), C("buffett_meeting_1"), C("buffett_2")],
    ["해마다 5월이면 주주 4만 명이 오마하로 모였습니다.",
     "그는 찰리 멍거와 나란히 앉아, 5시간 넘게 어떤 질문이든 받았습니다.",
     "그가 가장 듣고 싶어 한 이름은 투자자가 아니라 교사였습니다.",
     "세계 최고의 투자자, 검소한 부자, 그리고 교사. 하지만 그의 이야기는 여기서 끝이 아닙니다. 가장 어려운 일이 남아 있었습니다. 자리에서 내려오는 일입니다."],
    [], "그렉 에이블 추도문 2026-12-01 · 로이터 2026-12-01", "[6장] [가짜 결말] 주주총회 · 교사", v={"cut_by_line": True}))

# ───────── 7장 작별 ─────────
sc.append(CH(S([I("two_chairs"), C("munger_2")],
    ["2023년 11월 28일, 찰리 멍거가 99세로 세상을 떠납니다. 100번째 생일을 34일 앞둔 날이었습니다.",
     "이듬해 5월 주주총회. 64년 만에 처음으로 찰리 멍거 없이 무대에 오른 워렌 버핏이, 주주들에게 이렇게 말합니다."],
    [ST("2023 · 오마하")], "버크셔 해서웨이 2023-11-28 발표", "[7장] 멍거 별세", v={"cut_by_line": True}), "작별"))
sc.append(SOT("y2024", "wb_2024_munger_a.mp4", 20.0, 18.0, [],
    "워렌 버핏 (93세)", "버크셔 해서웨이 주주총회 2024.5.4", "버크셔 해서웨이 주주총회 2024-05-04(CNBC 중계)", "[7장] 원음⑦ 찰리 멍거"))
sc.append(S([V("wb_2025_announce", 1, 6)],
    ["그리고 2025년 5월 3일. 5시간의 질의응답이 끝나 갈 무렵, 그는 예고에 없던 말을 꺼냅니다. 무슨 말이었을까요?"],
    [ST("2025.5.3 · 오마하")], "버크셔 해서웨이 주주총회 2025-05-03(CNBC 중계)", "[7장] 2025 소개"))
sc.append(SOT("y2025", "wb_2025_announce.mp4", 16.5, 26.0, [],
    "워렌 버핏 (94세)", "버크셔 해서웨이 주주총회 2025.5.3", "버크셔 해서웨이 주주총회 2025-05-03(CNBC 중계)", "[7장] 원음⑧ 은퇴 발표"))
sc.append(S([I("ovation"), C("greg_abel_1"), I("empty_stage")],
    ["바로 옆에 앉아 있던 후계자 그렉 에이블도 몰랐던 발표였습니다.",
     "주주들은 모두 일어나 박수를 보냈습니다.",
     "그는 이 자리에서, 버크셔 해서웨이 주식을 단 한 주도 팔 생각이 없다고 덧붙였습니다. 전부 기부될 것이라고 했습니다."],
    [], "CNBC 2025-05-03 · AP 2025-05-03", "[7장] 기립 박수", v={"cut_by_line": True}))
sc.append(S([I("window_evening"), C("omaha_2"), C("buffett_3")],
    ["그렇다면 그는 자리에서 내려온 뒤 무엇을 남겼을까요?", "2025년 12월 31일, 그는 60년 동안 지킨 최고경영자 자리에서 내려왔습니다.",
     "2026년 9월 18일에는 이사회 의장 자리도 아들 하워드 버핏에게 넘겼습니다.",
     "그가 회사를 이끈 60년 동안 버크셔 해서웨이의 주가는 약 6만 1천 배가 됐습니다. 같은 기간 미국의 대표 주가지수는 배당을 포함해 약 460배였습니다."],
    [P("6만 1천 배", "S&P 500은 약 460배 · 1965~2025", line=3, at=0.3)], "로이터 2026-12-01 · WOWT 2026-12-01", "[7장] [R6] 퇴임 · 60년 성적", v={"cut_by_line": True}))
sc.append(S([I("hands"), I("child_library"), I("street_snow_night")],
    ["그리고 2026년 11월 16일. 추수감사절을 앞두고 그는 마지막 편지를 씁니다. 맨 처음에 본 그 편지입니다.",
     "이날 그는 버크셔 해서웨이 주식 922만 5천 주를 가족 재단 4곳에 기부했습니다. 평생 기부한 금액은 760억 달러를 넘습니다.",
     "편지에서 그는 자신을 가르친 3명의 이름을 불렀습니다. 스승 벤저민 그레이엄, 그리고 아무 대가 없이 그를 도왔던 선배 사업가 2명이었습니다.",
     "그리고 이렇게 부탁했습니다.",
     "이번 추수감사절에는 당신에게 베풀어 준 사람에게 감사하세요. 더 좋은 건, 당신이 누군가에게 그런 사람이 되어 주는 것입니다."],
    [ST("2026.11.16 · 오마하"), quote(["당신에게 베풀어 준 사람에게", "감사하세요.", "더 좋은 건, 당신이 누군가에게", "그런 사람이 되어 주는 것입니다."], "워렌 버핏 · 2026.11.16 마지막 편지", line=4, at=0.0)],
    "버크셔 해서웨이 2026-11-16 서한(24/7 월스트리트 2026-11-26) · 로이터 2026-12-01", "[7장] [북엔드] [콜백] 마지막 편지", v={"cut_by_line": True}, pause_after={"4": 1.2}))
sc.append(S([I("candles_snow")],
    ["15일 뒤인 12월 1일, 워렌 버핏은 평화롭게 눈을 감았습니다.",
     "남긴 재산은 약 1,430억 달러, 우리 돈으로 200조 원 안팎입니다.",
     "유언에 따라 그 99%는 자녀 3명이 맡은 공익 신탁을 거쳐 사회에 환원됩니다. 돈을 어디에 쓸지는 3명이 만장일치로 정해야 합니다.",
     "최고경영자 그렉 에이블은 추도문에 이렇게 썼습니다. 역사는 워렌을 역대 가장 위대한 투자자로 기록할 것이다."],
    [P("99%", "사회에 환원되는 재산의 비율", line=2, at=0.2)], SRC_DIE + " · WOWT 2026-12-01(블룸버그·포브스 추정 재산)", "[7장] [약속 회수②] 재산의 행방", v={"cut_by_line": True}))

# ───────── 결말 그가 남긴 것 ─────────
sc.append(CH(S([I("teacher"), V("wb_ga01_admire", 32, 6)],
    ["그가 남긴 것은 숫자만이 아닙니다.",
     "그가 학생들 앞에서 가장 자주 한 조언은, 어떤 주식을 사라는 말이 아니었습니다."],
    [], "조지아 대학교 테리 경영대학 2001-07-18", "[결말] 교사", v={"cut_by_line": True}), "그가 남긴 것"))
sc.append(SOT("ga_admire", "wb_ga01_admire.mp4", 4.0, 20.0, [],
    "워렌 버핏 (70세)", "조지아 대학교 강연 2001.7.18", "조지아 대학교 테리 경영대학 강연 2001-07-18", "[결말] 원음⑨ 존경하는 사람"))
sc.append({"v": {"type": "media", "full": True, "wash": "none", "cuts": [{"lib": "pres4_d_hands.mp4"}], "wash_amt": 0.85, "cine": False},
           "sketch_add": [], "asof": False, "src": "", "sketch": [],
           "lines": ["좋은 회사를 고르고, 오래 기다리고, 평판을 지킨다. 누구나 아는 이 원칙을 그는 60년 동안 지켰습니다.",
                     "밸류노트는 워렌 버핏의 그 기준에서 영감을 받아 만든 서비스입니다.",
                     "밸류노트가 지향하는 가치투자에서 그는 아버지 같은 존재였습니다. 그래서 이 영상으로 감사의 인사를 전합니다."],
           "note": "[진행자②] 밸류노트와 워렌 버핏(대표 14:56)"})
sc.append(S([V("wb_fl98_enjoy", 64, 6)],
    ["마지막으로, 그가 학생들에게 남긴 말을 하나 더 들어 보겠습니다."],
    [], "플로리다 대학교 1998-10-15", "[결말] 원음 소개"))
sc.append(SOT("fl_enjoy", "wb_fl98_enjoy.mp4", 30.0, 16.0, [],
    "워렌 버핏 (68세)", "플로리다 대학교 강연 1998.10.15", "플로리다 대학교 경영대학 강연 1998-10-15", "[결말] 원음⑩ 좋아하는 일"))
sc.append(S([I("sunrise_plains"), C("buffett_portrait_1")],
    ["그는 세상을 떠나기 1년 전 편지에 이렇게 썼습니다.",
     "당신의 부고에 무엇이 쓰이길 바라는지 먼저 정하십시오. 그리고 그에 걸맞은 삶을 사십시오.",
     "워렌 버핏이 바란 부고는 교사였습니다. 그리고 오늘, 세계는 그를 그렇게 기억하고 있습니다."],
    [quote(["당신의 부고에 무엇이 쓰이길 바라는지", "먼저 정하십시오.", "그리고 그에 걸맞은 삶을 사십시오."], "워렌 버핏 · 2025.11.10 주주 서한", line=1, at=0.0)],
    "버크셔 해서웨이 2025-11-10 서한(CNN 2026-12-01)", "[결말] [북엔드] 부고", v={"cut_by_line": True}, pause_after={"1": 1.2}))
sc.append(S([FR("wb_2025_announce", 60, "wb_frame_2025")],
    ["워렌 버핏. 1930년에서 2026년. 삼가 고인의 명복을 빕니다."],
    [lower("워렌 에드워드 버핏", "1930년 8월 30일 ~ 2026년 12월 1일", line=0, at=0.2)], "", "[결말] 추모", hold=1.5))
sc.append({"v": {"type": "end", "sub": "", "btn_at": ["0:현명한", "0:현명한", "0:현명한"], "note": {"text": ""}, "dark_end": True, "end_v2": True,
                 "slogan": ["워렌 버핏 1930~2026", "그의 기준을 기억하겠습니다", "당신의 투자가 현명해집니다"]},
           "lines": ["현명한 투자를 위한 경제 채널, 밸류노트였습니다. 감사합니다."],
           "sketch_add": [], "asof": False, "src": "", "note": "[북엔드] 끝 화면"})


# ── 줄별 컷 배정(2026-11-27 대표 "사진 한 장 4~5초 넘기지 말 것") ──
def VV(n, a, d=5): return ("V", n, a, d)
MAP = {
 "[훅] 별세": [["flowers_gate", "tv_breaking"], ["lobby_wreath", "C:buffett_1"]],
 "[훅] 마지막 편지": [["letter_desk", "letter_fold"], ["envelopes", "mailbox_leaves"], ["thanksgiving"]],
 "[훅] [약속]": [["snowball", "coins_stacks"], ["newsboxes"], ["empty_chair", "morning_paper"]],
 "[1장] 출생": [["omaha_1930", "nursery_1930"], ["depression_bank"], ["father_desk", "boy_rain"]],
 "[1장] 콜라": [["grocery_1936", "gum_grandfather"], ["boy_soda", "nickels"], ["bottlecaps"]],
 "[1장] [R1]": [["siblings_broker", "stock_cert"], ["chalk_hand", "boy_notebook"], ["ticker_tape"], ["child_library"]],
 "[1장] 신문": [["news_bundles", "paper_route"], ["tax_pencil", "bike_porch"], ["pinball", "barber_coins", "farmland"], ["graduation", "college_campus"]],
 "[1장] 하버드": [["rejection"], ["catalog", "C:columbia_low_1"], ["book_night", "bookshelf"], ["classroom", "students_notes"], ["columbia", "C:columbia_low_2"]],
 "[2장] 귀향": [["graham_office", "wallst_1954", "train_plains", "station_1956"], ["doorstep_1956", "seven_table"], ["ledger"]],
 "[2장] 집": [["sunroom_office"], ["moving_1958", "house_snow"], ["kitchen_night"]],
 "[2장] 1962 영상 소개": [["tv_crew_1962", VV("wb_1962_kmtv", 2, 6)]],
 "[2장] 조합 성과": [["phone_night", "adding_machine", "reports_magnifier"], ["C:omaha_1"], ["dinner_1959", "handshake_1959"], ["C:munger_1", "two_men_walk"]],
 "[3장] [R2]": [["mill_ext", "mill_gate", "share_ledger"], ["mill_looms", "river_mill"], ["bargain_table", "cigar_ash"]],
 "[3장] 12.5센트": [["two_suits_1964", "letter_grip"], ["boardroom", "magazine_table"], ["cleared_office", "fabric_rolls"]],
 "[3장] [약속 회수①]": [["mill_closed"], ["lock_gate", "C:berkshirehq_2"], ["scale", "cigar_butt"], ["C:berkshirehq_1", "C:berkshiremtg_1"]],
 "[3장] 보험": [["insurance_office", "check_1967"], ["mailroom", "office_plain"], ["C:omaha_2"]],
 "[3장] 씨즈캔디": [["candy_shop"], ["C:sees_candies_1", "chocolate_box"], ["candy_line", "C:sees_candies_2"], ["candy_choose", "C:munger_2"]],
 "[4장] 1985 소개": [["tv_crew_1985", VV("wb_1985_rule", 70, 6)]],
 "[4장] [콜백]": [["diner_soda"], ["crash_1987", "board_1987", "bottling"], ["crates_market"], ["village_cooler", "C:cokehq_1", "C:cokehq_3"]],
 "[4장] [R3]": [["tower_night"], ["bond_floor", "treasury"], ["capitol", "hearing", "oath"]],
 "[4장] 플로리다 소개": [[VV("wb_1991_salomon", 2, 5), "memo"], ["lecture_1998", "equations", VV("wb_fl98_ltcm", 1, 5)]],
 "[4장] 닷컴 버블": [["dotcom_party", "confetti_1999"], ["newsstand", "newspapers_dawn"], ["red_wall_2001", "dotcom_empty"], ["reading_chair"]],
 "[5장] [R5] 한국 주식": [["seoul_2004"], ["thick_manual", "yearbooks"], ["brokerage_seoul", "flour_mill"], ["steel_pour"]],
 "[5장] 대구 방문": [["jet_tarmac"], ["tool_factory", "workers_applaud"]],
 "[6장] 기부 약속": [["library_hall", "library_donor"], ["signing", "C:buffett_gates_1", "vaccine_village"], ["three_siblings", "door_corridor"]],
 "[6장] 운 소개": [["newborn_hand", VV("wb_fl98_enjoy", 24, 5)]],
 "[6장] [R4]": [["press_2008", "boxes_2008"], ["trader_2008", "doorstep_paper"], ["papers_2008"], ["glass_meeting", "C:buffett_obama_1"]],
 "[6장] 철도": [["freight_train", "C:bnsf_train_1", "rail_yard"], ["phone_store", "C:applepark_1"], ["apple_hands", "C:applepark_2"]],
 "[6장] 검소한 일상": [["old_sedan"], ["breakfast_bag", "five_cans"], ["C:kiewit_plaza_2"], ["C:buffett_obama_3"]],
 "[6장] [가짜 결말]": [["queue_arena"], ["mic_question", "candy_hands"], [VV("wb_ga01_admire", 44, 5)], [VV("wb_2024_munger_b", 60, 5), VV("wb_2025_announce", 50, 5)]],
 "[7장] 멍거 별세": [["white_flowers", "chair_jacket"], ["two_chairs", VV("wb_2024_munger_b", 1, 5)]],
 "[7장] 2025 소개": [[VV("wb_2025_announce", 1, 5), VV("wb_2025_announce", 44, 5)]],
 "[7장] 기립 박수": [["crowd_gasp"], ["ovation"], ["empty_stage", "keys_handover"]],
 "[7장] [R6]": [["omaha_dusk"], ["last_day", "window_evening"], ["board_empty_head"], ["arena", VV("wb_2025_announce", 70, 5)]],
 "[7장] [북엔드] [콜백] 마지막 편지": [["hands"], ["gift_box", "village_school"], ["three_chairs", "lectern"], ["letter_end"], ["street_snow_night", "bench_snow"]],
 "[7장] [약속 회수②]": [["candles_snow"], ["vault", "binders"], ["three_pens", "siblings_table"], ["chair_window"]],
 "[결말] 교사": [["teacher"], [VV("wb_ga01_admire", 32, 6)]],
 "[결말] 원음 소개": [[VV("wb_fl98_enjoy", 64, 6)]],
 "[결말] [북엔드] 부고": [["sunrise_plains"], ["notebook_sunrise", "pen_letter"], ["C:buffett_2_wide", "path_snow"]],
}
def _tok(t):
    if isinstance(t, tuple): return V(t[1], t[2], t[3])
    return G(C(t[2:]) if t.startswith("C:") else I(t))
for _s in sc:
    _n = _s.get("note", ""); _m = next((v for k, v in MAP.items() if _n.startswith(k)), None)
    if not _m or _s.get("sot"): continue
    assert len(_m) == len(_s["lines"]), ("줄 수 다름", _n, len(_m), len(_s["lines"]))
    cuts = []
    for _l, _c in zip(_s["lines"], _m):
        _sec = len(_l.replace(" ", "")) / 6.1 + 0.6
        for _t in _c: cuts.append({"lib": _tok(_t), "d": round(_sec / len(_c), 2)})
    _s["v"]["cuts"] = cuts; _s["v"]["cut_by_line"] = False; _s["_fixed_d"] = True
ph = [c["lib"] for x in sc for c in x["v"].get("cuts", []) if str(c["lib"]).startswith(("il_", "ai_", "commons_", "bw_"))]
dups = sorted({l for l in ph if ph.count(l) > 1})
if dups: raise SystemExit(f"같은 사진 두 번: {dups}")
for _i, _s in enumerate(sc):
    _k = [(b.get("kind"), b.get("line", 0), b.get("at", 0)) for b in (_s.get("sketch") or []) if b.get("kind") in ("punch", "lower", "quote", "steps", "tl")]
    _lines = [l for _, l, _ in _k]
    if len(_lines) != len(set(_lines)): raise SystemExit(f"겹침: 장면 {_i} 같은 줄에 강조 2개 {_k}")

base = json.load(open(HJ + '/scripts/youtube/long/specs/L261126-son.json'))
spec = {k: base[k] for k in ['format', 'world', 'notebook', 'overlay', 'look', 'roadmap', 'hook', 'music', 'design', 'synthetic_media'] if k in base}
TITLE = "워렌 버핏에 대한 모든 것 (1930~2026) | 세상을 떠나기 15일 전 남긴 마지막 편지와 6만 배의 일생"
spec.update({
 "id": "L261202-buffett", "company": "BRK", "no_data": True, "series": "", "plan": "P261202-buffett",
 "scheduled_at": "2026-12-02T20:00:00+09:00", "manual": True, "qa_rev": 2,
 "opening": "NBC 별세 속보 원음 → 15일 전 마지막 편지 '친절은 복리로 불어난다' → 6만 배를 번 사람이 왜 친절을 말했나",
 "hook_type": "속보 원음 + 마지막 편지 인용 + 질문",
 "endscreen_target": "L261126-son",
 "title": TITLE, "doc_title": "워렌 버핏 1930~2026",
 "title_en": "Warren Buffett, 1930~2026: the final letter he wrote 15 days before his death, and a 61,000-fold life",
 "description_head": "2026년 12월 1일, 워렌 버핏이 96세로 세상을 떠났습니다. 그는 15일 전 마지막 편지에 주식 이야기 대신 '친절은 복리로 불어난다'고 썼습니다.\n6살에 콜라 6병을 팔던 오마하의 소년이 11세에 산 첫 주식, 하버드 낙방과 스승 벤저민 그레이엄, 본인 돈 100달러로 시작한 투자조합, 12.5센트 때문에 저지른 '2,000억 달러짜리 실수' 버크셔 해서웨이, 평생의 동업자 찰리 멍거, 코카콜라와 2008년 금융위기, 한국 주식과 대구 방문, 그리고 재산의 99%를 사회에 돌려주고 떠나기까지. 워렌 버핏의 96년을 그의 육성과 함께 돌아봅니다.\n\n밸류노트는 워렌 버핏의 기준에서 영감을 받아 만든 서비스입니다. 감사의 마음으로 이 영상을 만들었습니다.\n\n※ 일부 재연 장면은 AI로 생성한 이미지입니다. 매수·매도 권유가 아닙니다.",
 "description_en": "Warren Buffett died on December 1, 2026, at 96. Fifteen days earlier he wrote that kindness compounds at a better rate than anything he and Charlie Munger ever bought. A look back at his 96 years in his own voice. Some reenactment stills are AI-generated. Not investment advice.",
 "pinned_comment": "워렌 버핏의 말 가운데 여러분이 가장 오래 기억하는 한마디는 무엇인가요?\n\n※ 원음: NBC 2026.12, KMTV 1962, PBS 1985, 미국 하원 청문회 1991, 플로리다 대학교 1998, 조지아 대학교 2001, 버크셔 해서웨이 주주총회 2024·2025. 숫자 기준 2026년 12월 1일(로이터·버크셔 해서웨이 발표).",
 "hook_promises": ["마지막 편지가 왜 친절이었나", "평생 가장 후회한 투자", "200조 원 재산의 행방"],
 "viewer_question": "워렌 버핏은 어떤 사람이었고 무엇을 남겼나",
 "tags": ["워렌 버핏", "워런 버핏", "버핏 별세", "버크셔 해서웨이", "찰리 멍거", "가치투자", "워렌 버핏 명언", "워렌 버핏 마지막 편지", "그렉 에이블", "오마하의 현인"],
 "search_keywords": ["워렌 버핏 별세", "워렌 버핏 일대기", "워렌 버핏 마지막 편지", "버크셔 해서웨이", "워렌 버핏 유언"],
 "sources": ["버크셔 해서웨이 보도자료·그렉 에이블 추도문 2026-12-01", "로이터 2026-12-01", "ABC 뉴스 2026-12-01", "WOWT 2026-12-01", "CNN 2026-12-01", "24/7 월스트리트 2026-11-26", "버크셔 해서웨이 주주 서한 1989·2014·2021·2022·2023·2024", "버크셔 해서웨이 2025-11-10·2026-11-16 서한", "앨리스 슈뢰더 『스노볼』", "CNBC 2010-10-18·2025-05-03", "뉴욕타임스 2008-10-16", "배런스 1999-12-27", "포춘 2006-06-25·1997-10-27", "연합뉴스 2007-10-25·2011-03-21"],
 "format_note": "2026-12-02 대표 14:47~14:56 — 추모 일대기 15~20분, 마지막 편지 훅, 원음 많이, 영상미, 밸류노트가 영감을 받은 인물이라는 대목",
 "orig_mode": "sot_test", "orig_mode_note": "원음+한국어 자막(더빙 없음). 구간은 media/stt/ 받아쓰기로 확정.",
 "voice_speed": 1.0,
 "photo_lift": base.get("photo_lift", 1.25),
 "thumb_fixed": "2026-12-02 — 썸네일은 drafts/L261202-buffett_thumbs.py에서 따로 만든다",
 "thumb": {"photo": "wb_thumbsrc_a.jpg", "focus_x": 0.6, "l1": "워렌 버핏에 대한", "l2": "모든 것", "pos": "left"},
 "scenes": sc,
})
for _s in spec['scenes']:
    _v = _s.get('v') or {}; _cs = _v.get('cuts') or []
    if _s.pop('_fixed_d', None) or len(_cs) < 2 or _v.get('cut_by_line') or any(str(c.get('lib', '')).endswith('.mp4') for c in _cs): continue
    _sec = sum(len(l.replace(' ', '')) for l in _s.get('lines', []) if isinstance(l, str)) / 6.1 + 0.6 * len(_s.get('lines', []))
    _d = round(max(2.5, _sec / len(_cs)), 2)
    for c in _cs[:-1]: c['d'] = _d
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if not os.environ.get('NO_WRITE'): json.dump(spec, open(OUT, 'w'), ensure_ascii=False, indent=1)
narr = sum(len(re.sub(r'[^가-힣0-9A-Za-z]', '', l)) for s in sc if not s.get('sot') for l in s['lines'])
sot = sum(s['sot']['dur'] for s in sc if s.get('sot'))
print('scenes', len(sc), 'narr_sec', round(narr / 6.1), 'sot_sec', sot, 'total_min', round((narr / 6.1 + sot) / 60, 1), 'pending', len(PENDING))
# 장면별 컷당 초(5초 넘으면 표시)
for i, s in enumerate(sc):
    if s.get('sot') or not s['v'].get('cuts'): continue
    sec = sum(len(l.replace(' ', '')) for l in s['lines']) / 6.1 + 0.6 * len(s['lines'])
    for c in s['v']['cuts']:
        if c.get('d', 0) > 6.0: print('  긴 컷', i, c['d'], c['lib'], s['note'])
