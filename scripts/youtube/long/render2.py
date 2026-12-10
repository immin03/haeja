import sys
"""유튜브 롱폼 렌더러 v2 — 머니스웨거식 '빈 틀을 먼저 보여 주고 말에 맞춰 채우는' 화면 (1920x1080, 24fps)
사용: python3 scripts/youtube/long/render2.py <spec.json> [--fake-voice]
원고 형식(spec "format": 2):
  scenes: [{chapter?, bg: light|dark, src?, v: {type, ...}, lines: [문장, ...]}]
  화면 요소의 "at" = 그 요소가 나타나는 때: "2" (장면의 세 번째 문장이 시작할 때) / "2:29만" (그 문장에서 '29만'을 말하는 순간)
원칙 (2026-10-22 운영자 검수 + 머니스웨거 분석):
  - 화면은 시간이 아니라 '보여 줄 것'이 바뀔 때 바뀐다. 한 화면 안에서는 말에 맞춰 요소가 하나씩 채워진다.
  - 숫자를 말하는 동안 다른 사진으로 빠지지 않는다. 실사는 원고가 지정한 장면에만.
  - 설명은 밝은 모눈 배경, 질문·반전·장 제목은 네이비 배경. 자막은 아래 한 줄, 문장당 한 번.
  - (2026-10-25) 해외 시청자용 작은 영어: 화면 제목 v.title_en, 숫자 카드(stat) v.label_en — 핵심 숫자 카드에만 쓴다 (FORMAT.md 언어 중립 화면)
"""
import json, math, os, re, subprocess, sys, datetime as dt
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from brand import paste_logo  # noqa: E402  (2026-10-23 확정 로고)
import render as R  # noqa: E402  (글꼴·자막·음성 속도·배경음악·사진 움직임을 함께 쓴다)
from render import F, AD, clamp, ease, fill, wrap, count_text, W, H, FPS, SR, ROOT  # noqa: E402
DRAFT = os.environ.get("DRAFT") == "1"   # 2026-11-20 검수용 빠른 시안
FPS_OUT = 24 if DRAFT else FPS   # 2026-11-21 대표 "사진 움직임이 버벅인다": 시안도 24장/초로 (12장/초는 움직임이 끊겨 보임)
from korean import to_speech  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "scripts", "reels"))

# 색
NAVY = (11, 27, 51); NAVY2 = (24, 46, 82); GOLD = (224, 200, 150); GOLD_D = (168, 144, 97); GOLD_L = (234, 219, 185)
PAPER = (244, 243, 239); GRID = (228, 226, 220); INK = (24, 32, 46); MUTED = (120, 128, 140); LINE = (200, 204, 212)
IVORY = (246, 241, 232); RED = (255, 77, 109); WHITE = (255, 255, 255)
TH = {"light": {"bg": PAPER, "ink": INK, "muted": MUTED, "acc": GOLD_D, "card": WHITE, "line": LINE},
      "dark": {"bg": NAVY, "ink": IVORY, "muted": (150, 162, 182), "acc": GOLD_L, "card": NAVY2, "line": (60, 80, 112)}}
MONO = None



def _vn_comment(t):
    """11/13 대표님: 고정 댓글에는 항상 밸류노트 링크가 들어간다."""
    t = (t or "").strip()
    if not t or "valuenote.co.kr" in t:
        return t
    line = "📌 내 종목 적정 가격과 점수 확인 → 밸류노트 https://valuenote.co.kr/yt"
    parts = t.split("\n※", 1)
    return parts[0].rstrip() + "\n\n" + line + ("\n\n※" + parts[1] if len(parts) > 1 else "")

def M(s):
    """숫자용 등폭 글꼴 (없으면 SUIT)"""
    global MONO
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf"):
        if os.path.exists(p): MONO = p; break
    return F("ExtraBold", s)


_bg = {}


# ── 편마다 다른 미술 콘셉트 (2026-10-24 운영자: "모눈종이도 항상 같고 저울도 항상 같고… 다 비슷비슷하다") ──
# spec "look": {"paper": grid|dots|ruled|grain|plain|blueprint, "dark": navy|charcoal|teal|plum|forest|ink, "accent": gold|red|teal|sky|orange}
# 로고·자막·표의 틀은 그대로 두고, 바탕 질감·어두운 화면 색·강조색만 편마다 바꾼다.
PAPERS = {"grid": (244, 243, 239), "dots": (246, 244, 238), "ruled": (248, 246, 240), "grain": (242, 238, 230), "plain": (245, 244, 241), "blueprint": (236, 242, 248)}
DARKS = {"navy": (11, 27, 51), "charcoal": (26, 28, 33), "teal": (10, 42, 48), "plum": (40, 22, 48), "forest": (16, 38, 30), "ink": (14, 18, 30)}
ACCENTS = {"gold": ((168, 144, 97), (234, 219, 185)), "red": ((214, 52, 86), (255, 128, 150)), "teal": ((20, 128, 128), (110, 212, 200)),
           "sky": ((40, 110, 190), (140, 196, 255)), "orange": ((206, 104, 30), (255, 178, 110))}
LOOK = {"paper": "grid", "dark": "navy", "accent": "gold"}


def set_look(look):
    """원고의 look 을 적용한다 (없으면 예전 모양: 모눈 + 네이비 + 금색)"""
    LOOK.update({k: v for k, v in (look or {}).items() if v})
    lp = PAPERS.get(LOOK["paper"], PAPERS["grid"]); dk = DARKS.get(LOOK["dark"], DARKS["navy"]); acc = ACCENTS.get(LOOK["accent"], ACCENTS["gold"])
    card2 = tuple(min(255, c + 16) for c in dk)
    TH["light"].update({"bg": lp, "acc": acc[0]}); TH["dark"].update({"bg": dk, "acc": acc[1], "card": card2, "line": tuple(min(255, c + 44) for c in dk)})
    _bg.clear()


def background(theme):
    if theme in _bg: return _bg[theme].copy()
    t = TH[theme]; rng = np.random.default_rng(7)
    if theme == "light":
        kind = LOOK["paper"]; base = np.asarray(t["bg"], np.float32)
        g = np.zeros((H, W, 3), np.float32) + base
        if kind in ("grain", "plain"):   # 종이 결 / 가운데가 밝은 은은한 빛
            yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W * .5) / W) ** 2 + ((yy - H * .45) / H) ** 2)
            g -= (np.clip(r - .25, 0, 1) * (26 if kind == "plain" else 18))[..., None]
            if kind == "grain": g += rng.normal(0, 4.5, (H, W, 1)).astype(np.float32)
        img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
        line = tuple(int(c * .93) for c in t["bg"])
        if kind == "grid":
            for x in range(0, W, 48): d.line([x, 0, x, H], fill=GRID, width=1)
            for y in range(0, H, 48): d.line([0, y, W, y], fill=GRID, width=1)
        elif kind == "dots":
            for x in range(24, W, 40):
                for y in range(24, H, 40): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=line)
        elif kind == "ruled":   # 공책 줄 + 왼쪽 여백선
            for y in range(72, H, 56): d.line([0, y, W, y], fill=line, width=1)
            d.line([96, 0, 96, H], fill=(236, 190, 190), width=2)
        elif kind == "blueprint":
            for x in range(0, W, 24): d.line([x, 0, x, H], fill=(222, 232, 242) if x % 120 else (205, 220, 236), width=1)
            for y in range(0, H, 24): d.line([0, y, W, y], fill=(222, 232, 242) if y % 120 else (205, 220, 236), width=1)
    else:
        dk = np.array(t["bg"], np.float32); g = np.zeros((H, W, 3), np.float32) + dk
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W * .5) / W) ** 2 + ((yy - H * .45) / H) ** 2)
        g += (np.clip(.55 - r, 0, 1) * 40)[..., None] * (np.array([.6, .8, 1.0]) if LOOK["dark"] == "navy" else np.ones(3) * .8)
        if LOOK["paper"] == "grain": g += rng.normal(0, 3, (H, W, 1)).astype(np.float32)
        img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
        if LOOK["paper"] in ("grid", "blueprint"):
            for x in range(0, W, 48): d.line([x, 0, x, H], fill=(255, 255, 255, 8), width=1)
            for y in range(0, H, 48): d.line([0, y, W, y], fill=(255, 255, 255, 8), width=1)
        elif LOOK["paper"] == "dots":
            for x in range(24, W, 40):
                for y in range(24, H, 40): d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(255, 255, 255, 14))
        elif LOOK["paper"] == "ruled":
            for k in range(-H, W, 70): d.line([k, H, k + H, 0], fill=(255, 255, 255, 7), width=1)
    _bg[theme] = img
    return img.copy()


# ── 시간: "2:29만" → 장면 안의 초 ──
CHAPS = []  # 장 제목 목록 (목차 화면·진행 표시용)
CV = {}  # 원고 빈칸 값 (at 의 단어에도 {iv_short} 같은 빈칸을 쓸 수 있게)


def at_time(at, lines):
    if at is None or at == "": return 0.0
    s = str(at); li, _, word = s.partition(":")
    try: word = fill(word, CV)
    except KeyError: word = ""
    i = min(int(li), len(lines) - 1); t0, d, text = lines[i]
    if not word: return t0
    k = text.find(word)
    if k < 0:  # 숫자 표기가 바뀐 경우 등: 문장 시작으로
        return t0
    return t0 + d * (k / max(1, len(text))) * .95


def pop(u, t, dur=.35):
    """요소가 나타나는 정도 0~1"""
    return ease((u - t) / dur) if u >= t else 0.0


def A(c, a): return (*c[:3], int(255 * clamp(a)))


def fitF(d, s, w, size, maxw, minsize=24):
    """글자가 칸(maxw) 밖으로 나가지 않게 글꼴을 줄인다"""
    f = F(w, size)
    while size > minsize and max([d.textlength(x, font=f) for x in str(s).split("\n")] or [0]) > maxw: size -= 2; f = F(w, size)
    return f


def center_text(d, y, s, font, fill_):
    d.text((W / 2 - d.textlength(s, font=font) / 2, y), s, font=font, fill=fill_)


def chip(d, x, y, s, font, kind, a, pad=(22, 12), r=10):
    """강조 칩: navy(흰 글씨) / gold(네이비 글씨) / white(테두리) / red"""
    tw = d.textlength(s, font=font); w = tw + pad[0] * 2; h = font.size + pad[1] * 2
    bg, fg, ol = {"navy": (NAVY, WHITE, None), "gold": (GOLD, NAVY, None), "white": (WHITE, INK, LINE), "red": (RED, WHITE, None),
                  "dark": (NAVY2, IVORY, (70, 92, 128))}[kind]
    d.rounded_rectangle([x, y, x + w, y + h], r, fill=A(bg, a), outline=A(ol, a) if ol else None, width=2)
    d.text((x + pad[0], y + pad[1] - 2), s, font=font, fill=A(fg, a))
    return w, h


def dashed_box(d, box, col, a, r=14):
    x0, y0, x1, y1 = box; seg = 14
    for x in range(int(x0 + r), int(x1 - r), seg * 2):
        d.line([x, y0, min(x + seg, x1 - r), y0], fill=A(col, a), width=2); d.line([x, y1, min(x + seg, x1 - r), y1], fill=A(col, a), width=2)
    for y in range(int(y0 + r), int(y1 - r), seg * 2):
        d.line([x0, y, x0, min(y + seg, y1 - r)], fill=A(col, a), width=2); d.line([x1, y, x1, min(y + seg, y1 - r)], fill=A(col, a), width=2)


TITLE_EN = [""]   # 2026-10-25 운영자: 해외 시청자용 — 화면 제목 옆 작은 영어 (원고 v.title_en)


def title_line(d, t, text, a, y=150, size=50):
    if not text: return
    size = fitF(d, text, "ExtraBold", size, W - 280).size
    d.text((140, y + 14 * (1 - a)), text, font=F("ExtraBold", size), fill=A(t["ink"], a))
    d.rectangle([140, y + size + 22, 140 + 90 * a, y + size + 27], fill=A(t["acc"], a))
    if TITLE_EN[0]: d.text((250, y + size + 9), TITLE_EN[0], font=F("SemiBold", 28), fill=A(t["muted"], a * .9))


def val_num(s, p):
    """'47조 2천억 원' 같은 값을 p(0~1)만큼 세며 보여 준다"""
    return count_text(s, p) if re.search(r"\d", s) else s


# ── 화면 종류 ──
def draw(sc, V, u, lines, theme, media):
    v = sc["v"]; typ = v["type"]; t = TH[theme]
    if typ == "sketch": return background(theme)   # 취재 노트 손그림 장면: 빈 종이에서 시작해 sketch 비트만 그린다 (sketch.py)
    img = media(u) if typ == "media" else background(theme)
    d = AD(img); T = lambda k, dflt="": fill(v.get(k, dflt), V)
    TITLE_EN[0] = fill(v.get("title_en", ""), V)
    tA = pop(u, 0)
    if typ in ("title", "question"):
        a = pop(u, .1, .5)
        if typ == "question":
            cx, cy = W / 2, H / 2 - 90; rr = 230; ang = (u * 45) % 360
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255, int(28 * a)), width=2)
            d.arc([cx - rr, cy - rr, cx + rr, cy + rr], start=ang, end=ang + 80, fill=A(GOLD, a), width=6)  # 천천히 도는 호
            f = F("Heavy", 300); center_text(d, H / 2 - 230 + 30 * (1 - a), "?", f, A(GOLD, a))
            s = T("text"); f2 = F("ExtraBold", 58)
            for i, l in enumerate(wrap(d, s, f2, 1500)[:2]): center_text(d, H / 2 + 170 + i * 76, l, f2, A(IVORY, pop(u, .4)))
        else:
            k = T("kicker"); f0 = F("Bold", 36); ci = CHAPS.index(T("text")) if T("text") in CHAPS else -1
            if ci >= 0: k = f"{ci + 1} / {len(CHAPS)}"
            if k: center_text(d, H / 2 - 150, k, f0, A(GOLD_L, a))
            if ci >= 0:  # 진행 표시: 지나온 장 · 지금 장 · 남은 장
                n_ = len(CHAPS); sx = W / 2 - (n_ - 1) * 34
                for j in range(n_):
                    cx_ = sx + j * 68; cy_ = H / 2 + 190; r_ = 13 if j == ci else 9
                    if j < ci: d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], fill=A((150, 162, 182), a))
                    elif j == ci: d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], fill=A(GOLD, a))
                    else: d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], outline=A((150, 162, 182), a), width=2)
                    if j < n_ - 1: d.line([cx_ + r_ + 6, cy_, cx_ + 68 - 15, cy_], fill=A(PEN_INK, a) if j < ci else A((90, 104, 130), a), width=3 if j < ci else 2)  # 골드 라인: 지나온 길은 금선
            f = F("Heavy", 96); s = T("text")
            while d.textlength(s, font=f) > 1600: f = F("Heavy", f.size - 6)
            center_text(d, H / 2 - 80 + 30 * (1 - a), s, f, A(IVORY, a))
            d.rectangle([W / 2 - 70 * a, H / 2 + 50, W / 2 + 70 * a, H / 2 + 56], fill=A(GOLD, a))
            sub = T("sub")
            if sub: center_text(d, H / 2 + 90, sub, F("SemiBold", 40), A((180, 190, 206), pop(u, .4)))
    elif typ == "stat":
        a = pop(u, at_time(v.get("at"), lines))
        if v.get("kicker"): center_text(d, 250, T("kicker"), F("Bold", 40), A(t["muted"], pop(u, .1)))  # 설명 줄은 처음부터 (빈 화면 방지)
        s = T("value"); f = F("Heavy", 210)
        while d.textlength(s, font=f) > 1700: f = F("Heavy", f.size - 10)
        sv = val_num(s, clamp((u - at_time(v.get("at"), lines)) / .9)) if v.get("count", True) else s
        x = W / 2 - d.textlength(s, font=f) / 2
        d.text((x, 330 + 30 * (1 - a)), sv, font=f, fill=A(t["acc"] if theme == "light" else GOLD_L, a))
        if v.get("label"): center_text(d, 330 + f.size + 50, T("label"), F("Bold", 46), A(t["ink"], pop(u, at_time(v.get("at"), lines) + .3)))
        en_dy = 0
        if v.get("label_en"):   # 2026-10-25: 핵심 숫자 카드에만 작은 영어 라벨 (해외 시청자용, 한국어 라벨 아래)
            center_text(d, 330 + f.size + 108, T("label_en"), F("SemiBold", 30), A(t["muted"], pop(u, at_time(v.get("at"), lines) + .4))); en_dy = 44
        tg_ = v.get("tags", []); f3 = F("ExtraBold", 40); ws_ = [d.textlength(fill(c["text"], V), font=f3) + 44 for c in tg_]   # 칩이 여러 개면 가운데에 나란히 (2026-10-25: 겹치던 문제)
        x_ = W / 2 - (sum(ws_) + 24 * max(0, len(ws_) - 1)) / 2
        for c, w_ in zip(tg_, ws_):  # 옆에 붙는 작은 칩 (예: '영화 한 편 값')
            b = pop(u, at_time(c.get("at"), lines)); s2 = fill(c["text"], V)
            chip(d, x_, 330 + f.size + 130 + en_dy, s2, f3, c.get("kind", "gold"), b); x_ += w_ + 24
    elif typ == "bars":
        title_line(d, t, T("title"), tA)
        if v.get("unit"): d.text((W - 300, 128), f"단위: {v['unit']}", font=F("SemiBold", 30), fill=A(t["muted"], tA))
        items = v["items"]; n = len(items); vals = [float(x[1]) for x in items]
        mx, mn = max(vals + [0]), min(vals + [0]); base_y = 820 if mn >= 0 else 700; scale_ = (base_y - 300) / max(1e-9, mx) if mx > 0 else 1
        neg_scale = scale_
        gap = 1500 / n; bw = min(200, gap * .55); x0 = 210 + (gap - bw) / 2
        d.line([180, base_y, W - 180, base_y], fill=A(t["line"], tA), width=3)
        hl = [h for h in v.get("hl", []) if u >= at_time(h.get("at"), lines)]
        cur_hl = hl[-1] if hl else None
        for i, it in enumerate(items):
            lab, val = fill(str(it[0]), V), float(it[1]); ta = at_time(it[2], lines) if len(it) > 2 and it[2] is not None else .35 + .25 * i
            p = pop(u, ta, .6); x = x0 + i * gap
            hh = (val * scale_ if val >= 0 else val * neg_scale) * p
            on = cur_hl and cur_hl.get("i") == i
            dim = cur_hl and v.get("dim", True) and not on
            col = RED if val < 0 else (GOLD if (on or (it[3] if len(it) > 3 else False)) else (NAVY if theme == "light" else (120, 146, 190)))
            if dim: col = tuple(int(c * .45 + 235 * .55) for c in col) if theme == "light" else tuple(int(c * .5) for c in col)
            if val >= 0: d.rectangle([x, base_y - hh, x + bw, base_y], fill=A(col, min(1, p * 3)))
            else: d.rectangle([x, base_y, x + bw, base_y - hh], fill=A(col, min(1, p * 3)))
            if p > .05:
                vt = (f"{val:g}") if not it[4:] else fill(it[4], V)
                fv = F("ExtraBold", 40); vy = base_y - hh - 56 if val >= 0 else base_y - hh + 8
                d.text((x + bw / 2 - d.textlength(vt, font=fv) / 2, vy), vt, font=fv, fill=A(RED if val < 0 else t["ink"], p))
                fl = F("SemiBold", 30); ly0 = base_y + 18 if val >= 0 else base_y - hh + 60
                for j, ll in enumerate(lab.split("\n")):
                    d.text((x + bw / 2 - d.textlength(ll, font=fl) / 2, ly0 + j * 36), ll, font=fl, fill=A(t["muted"], p))
        if cur_hl and cur_hl.get("note"):
            i = cur_hl["i"]; val = float(items[i][1]); x = x0 + i * gap + bw / 2; b = pop(u, at_time(cur_hl.get("at"), lines))
            top = base_y - (val * scale_ if val >= 0 else 0) - 140
            s = fill(cur_hl["note"], V); f = F("ExtraBold", 36); tw = d.textlength(s, font=f)
            bx = min(max(x - tw / 2 - 24, 160), W - 200 - tw); by = max(200, top - 20 * (1 - b))
            chip(d, bx, by, s, f, cur_hl.get("kind", "navy" if theme == "light" else "gold"), b)
        if v.get("avg") and u >= at_time(v["avg"].get("at"), lines):  # 평균선이 그어진다
            av = v["avg"]; b = pop(u, at_time(av.get("at"), lines), .8); y = base_y - float(av["value"]) * scale_
            xe = 180 + (W - 360) * b
            for xx in range(180, int(xe), 24): d.line([xx, y, min(xx + 14, xe), y], fill=A(GOLD_D, 1), width=4)
            if b > .9: chip(d, av.get("x", W - 520), av.get("y", y - 70), fill(av.get("label", "평균"), V), F("ExtraBold", 34), "gold", pop(u, at_time(av.get("at"), lines) + .6))  # x·y를 주면 막대 숫자와 겹치지 않는 자리에 고정
        for nt in v.get("notes", []):
            b = pop(u, at_time(nt.get("at"), lines))
            if b > 0: chip(d, nt.get("x", 1180), nt.get("y", 220), fill(nt["text"], V), F("ExtraBold", 36), nt.get("kind", "white"), b)
    elif typ == "hbars":
        title_line(d, t, T("title"), tA)
        items = v["items"]; mx = max(float(x[1]) for x in items)
        hl = [h for h in v.get("hl", []) if u >= at_time(h.get("at"), lines)]; cur = hl[-1] if hl else None
        for i, it in enumerate(items):
            lab, val = fill(it[0], V), float(it[1]); p = pop(u, at_time(it[2], lines) if len(it) > 2 and it[2] is not None else .35 + .25 * i, .8)  # 시점이 없으면 위에서부터 차례로 자란다
            y = 300 + i * 130; on = cur and cur.get("i") == i
            d.text((160, y + 14), lab, font=fitF(d, lab, "Bold", 42, 420), fill=A(t["ink"], p))
            col = GOLD if on else (NAVY if theme == "light" else (120, 146, 190))
            if v.get("neg"): col = RED if (len(it) > 4 and it[4]) else ((170, 61, 79) if theme == "dark" else (254, 151, 168))
            if cur and not on: col = tuple(int(c * .45 + 235 * .55) for c in col)
            room = W - 600 - 140 - max(d.textlength(fill(x[3], V) if len(x) > 3 else f"{float(x[1]):g}{v.get('suffix', '')}", font=F("ExtraBold", 46)) for x in items)  # 값 글자가 화면 밖으로 나가지 않게
            ww = min(1000, room) * val / mx * p; d.rounded_rectangle([600, y, 600 + max(8, ww), y + 76], 10, fill=A(col, min(1, p * 3)))
            d.text((620 + ww, y + 12), (fill(it[3], V) if len(it) > 3 else f"{val:g}{v.get('suffix', '')}"), font=F("ExtraBold", 46), fill=A(RED if v.get("neg") else t["ink"], p))
        if cur and cur.get("note"):
            b = pop(u, at_time(cur.get("at"), lines)); y = 300 + cur["i"] * 130
            chip(d, 600, 300 + len(items) * 130 + 10, fill(cur["note"], V), F("ExtraBold", 36), "navy", b)  # 막대 아래에 (막대·값과 겹치지 않게)
    elif typ == "scale":  # 저울
        title_line(d, t, T("title"), tA)
        tilt = 0.0; cx, cy = W / 2, 360
        lt, rt = v["left"], v["right"]; la, ra = pop(u, at_time(lt.get("at"), lines)), pop(u, at_time(rt.get("at"), lines))
        if v.get("tilt") and u >= at_time(v.get("tilt_at"), lines): tilt = (1 if v["tilt"] == "right" else -1) * 7 * pop(u, at_time(v.get("tilt_at"), lines), .8)
        ang = math.radians(tilt); L = 560
        lx, ly = cx - L * math.cos(ang), cy - L * math.sin(ang); rx, ry = cx + L * math.cos(ang), cy + L * math.sin(ang)
        d.polygon([(cx - 70, 880), (cx + 70, 880), (cx + 12, cy), (cx - 12, cy)], fill=A(t["line"], tA))
        d.line([lx, ly, rx, ry], fill=A(NAVY if theme == "light" else IVORY, tA), width=6); d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=A(GOLD, tA))
        for (px, py, side, a) in ((lx, ly, lt, la), (rx, ry, rt, ra)):
            bw, bh = 520, 260; bx0, by0 = px - bw / 2, py + 110
            d.line([px, py, bx0 + 30, by0], fill=A(t["line"], tA), width=3); d.line([px, py, bx0 + bw - 30, by0], fill=A(t["line"], tA), width=3)
            d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], 18, fill=A(t["card"], tA), outline=A(t["line"], tA), width=2)
            f1 = F("Bold", 36); s1 = fill(side.get("label", ""), V)
            for j, l in enumerate(s1.split("\n")): d.text((px - d.textlength(l, font=f1) / 2, by0 + 30 + j * 44), l, font=f1, fill=A(t["muted"], tA))
            s2 = fill(side.get("value", ""), V); f2 = F("Heavy", 84)
            while d.textlength(s2, font=f2) > bw - 40: f2 = F("Heavy", f2.size - 6)
            col = side.get("color"); col = GOLD_D if col == "gold" else (RED if col == "red" else t["ink"])
            d.text((px - d.textlength(s2, font=f2) / 2, by0 + 130 + 20 * (1 - a)), val_num(s2, clamp((u - at_time(side.get("at"), lines)) / .8)), font=f2, fill=A(col, a))
        if v.get("center"):
            c = v["center"]; b = pop(u, at_time(c.get("at"), lines)); s = fill(c["text"], V); f = F("ExtraBold", 44)
            chip(d, cx - d.textlength(s, font=f) / 2 - 22, cy - 130, s, f, c.get("kind", "gold"), b)
    elif typ == "equation":
        title_line(d, t, T("title"), tA)
        boxes = v["boxes"]; ops = v.get("ops", []); n = len(boxes)
        widths = [b_.get("w", 420) for b_ in boxes]; opw = 110; total = sum(widths) + opw * (n - 1); x = W / 2 - total / 2; y = v.get("y", 420); hgt = 170
        for i, b_ in enumerate(boxes):
            w_ = widths[i]; a = pop(u, at_time(b_.get("at"), lines))
            dashed_box(d, (x, y, x + w_, y + hgt), t["muted"], tA * (1 - a))
            if a > 0:
                kind = b_.get("kind", "navy"); col = {"navy": NAVY, "gold": GOLD, "white": WHITE}[kind]
                d.rounded_rectangle([x, y + 10 * (1 - a), x + w_, y + hgt + 10 * (1 - a)], 18, fill=A(col, a), outline=A(LINE, a) if kind == "white" else None, width=2)
                s = fill(b_["text"], V); f = F("Heavy", 72)
                while d.textlength(s, font=f) > w_ - 40: f = F("Heavy", f.size - 4)
                fg = WHITE if kind == "navy" else NAVY
                d.text((x + w_ / 2 - d.textlength(s, font=f) / 2, y + hgt / 2 - f.size / 2 - 8 + 10 * (1 - a)), val_num(s, clamp((u - at_time(b_.get("at"), lines)) / .7)), font=f, fill=A(fg, a))
            if b_.get("label"): d.text((x + w_ / 2 - d.textlength(fill(b_["label"], V), font=F("SemiBold", 30)) / 2, y + hgt + 22), fill(b_["label"], V), font=F("SemiBold", 30), fill=A(t["muted"], tA))
            for j, it in enumerate(b_.get("items", [])):  # 상자 아래로 구성 요소가 말에 맞춰 하나씩 쌓인다
                st_, at_ = (it if isinstance(it, list) else [it, None])[:2]; pa = pop(u, at_time(at_, lines) if at_ else .4 + .3 * j, .4)
                if pa <= 0: continue
                st_ = fill(st_, V); fi_ = fitF(d, st_, "Bold", 40, w_ - 60); iw = d.textlength(st_, font=fi_) + 60; iy = y + hgt + 80 + j * 76 + 14 * (1 - pa)
                d.rounded_rectangle([x + w_ / 2 - iw / 2, iy, x + w_ / 2 + iw / 2, iy + 60], 30, fill=A(t["card"], pa), outline=A(GOLD_D if j == len(b_["items"]) - 1 and b_.get("last_gold") else t["line"], pa), width=2)
                d.ellipse([x + w_ / 2 - iw / 2 + 18, iy + 25, x + w_ / 2 - iw / 2 + 28, iy + 35], fill=A(GOLD, pa))
                d.text((x + w_ / 2 - iw / 2 + 40, iy + 6), st_, font=fi_, fill=A(t["ink"], pa))
            x += w_
            if i < n - 1:
                o = ops[i] if i < len(ops) else "="; fo = F("Heavy", 80); d.text((x + opw / 2 - d.textlength(o, font=fo) / 2, y + hgt / 2 - 52), o, font=fo, fill=A(t["ink"], tA)); x += opw
        for nt in v.get("notes", []):
            b = pop(u, at_time(nt.get("at"), lines)); s = fill(nt["text"], V); f = F("ExtraBold", 40)
            if b > 0: chip(d, W / 2 - d.textlength(s, font=f) / 2 - 22, nt.get("y", 720), s, f, nt.get("kind", "gold"), b)
    elif typ == "timeline":
        title_line(d, t, T("title"), tA)
        pts = v["points"]; n = len(pts); y = v.get("y", 560); xL, xR = 220, W - 220
        last = max([at_time(p_.get("at"), lines) for p_ in pts if u >= at_time(p_.get("at"), lines)] or [0])
        shown = [p_ for p_ in pts if u >= at_time(p_.get("at"), lines)]
        reach = (len(shown) - 1) / max(1, n - 1) if shown else 0
        prevr = (len(shown) - 2) / max(1, n - 1) if len(shown) > 1 else 0
        rr = prevr + (reach - prevr) * pop(u, last, .6)
        d.line([xL, y, xR, y], fill=A(t["line"], tA), width=4)
        d.line([xL, y, xL + (xR - xL) * rr, y], fill=A(GOLD, tA), width=6)
        for i, p_ in enumerate(pts):
            a = pop(u, at_time(p_.get("at"), lines)); x = xL + (xR - xL) * i / max(1, n - 1)
            col = RED if p_.get("color") == "red" else (GOLD if p_.get("color") == "gold" else (NAVY if theme == "light" else IVORY))
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=A(col, max(.25 * tA, a)))
            fy = F("ExtraBold", 46); s = fill(p_["x"], V); up = i % 2 == 0
            d.text((x - d.textlength(s, font=fy) / 2, y - 100 if up else y + 40), s, font=fy, fill=A(t["ink"], max(.3 * tA, a)))
            ft = F("Bold", 32)
            for j, l in enumerate(wrap(d, fill(p_.get("text", ""), V), ft, 330)[:3]):
                yy = (y - 150 - (len(wrap(d, fill(p_.get("text", ""), V), ft, 330)[:3]) - 1 - j) * 42) if up else (y + 110 + j * 42)
                d.text((x - d.textlength(l, font=ft) / 2, yy + 12 * (1 - a)), l, font=ft, fill=A(RED if p_.get("color") == "red" else t["muted"], a))
        if v.get("bracket") and u >= at_time(v["bracket"].get("at"), lines):
            bk = v["bracket"]; b = pop(u, at_time(bk.get("at"), lines)); i0, i1 = bk["from"], bk["to"]
            x0_ = xL + (xR - xL) * i0 / max(1, n - 1); x1_ = xL + (xR - xL) * i1 / max(1, n - 1); yb = y + 250
            d.line([x0_, yb, x1_, yb], fill=A(GOLD_D, b), width=4); d.line([x0_, yb - 20, x0_, yb], fill=A(GOLD_D, b), width=4); d.line([x1_, yb - 20, x1_, yb], fill=A(GOLD_D, b), width=4)
            s = fill(bk["text"], V); f = F("ExtraBold", 38); chip(d, (x0_ + x1_) / 2 - d.textlength(s, font=f) / 2 - 22, yb + 20, s, f, "gold", b)
    elif typ == "headline":
        for i, it in enumerate(v["items"]):
            a = pop(u, at_time(it.get("at"), lines)); y = 360 + i * 280
            if a <= 0: continue
            x0_ = 260; x1_ = W - 260
            d.rounded_rectangle([x0_, y + 20 * (1 - a), x1_, y + 210 + 20 * (1 - a)], 12, fill=A(WHITE, a), outline=A(LINE, a), width=2)
            d.rectangle([x0_, y + 20 * (1 - a), x0_ + 10, y + 210 + 20 * (1 - a)], fill=A(RED if it.get("red") else NAVY, a))
            d.text((x0_ + 50, y + 34 + 20 * (1 - a)), fill(it.get("src", ""), V) + "  ·  " + fill(it.get("date", ""), V), font=F("SemiBold", 30), fill=A(MUTED, a))
            f = F("Heavy", 58); s = fill(it["title"], V)
            while d.textlength(s, font=f) > x1_ - x0_ - 100: f = F("Heavy", f.size - 4)
            d.text((x0_ + 50, y + 92 + 20 * (1 - a)), s, font=f, fill=A(INK, a))
        if v.get("note"):
            b = pop(u, at_time(v.get("note_at"), lines)); s = fill(v["note"], V); f = F("SemiBold", 30)
            center_text(d, 900, s, f, A(t["muted"], b))
    elif typ == "agenda":  # 오늘 볼 내용 (장 제목이 하나씩)
        a = pop(u, .1); center_text(d, 150, T("title", "오늘 볼 내용"), F("Heavy", 64), A(IVORY, a))
        items = CHAPS or v.get("items", []); y0 = 290; fi = F("ExtraBold", 44)
        two = len(items) > 7   # 장이 많으면 두 줄로 (2026-10-23: 10장이 화면 아래로 넘쳤다)
        for j, it in enumerate(items):
            p = pop(u, .5 + .32 * j, .4)
            if p <= 0: continue
            if two: half = (len(items) + 1) // 2; col, row = divmod(j, half); y = y0 + row * 100 + 14 * (1 - p); x = 200 + col * 820; fi = F("ExtraBold", 40)
            else: y = y0 + j * 84 + 14 * (1 - p); x = 560
            d.ellipse([x, y + 4, x + 56, y + 60], fill=A(GOLD, p)); nn = str(j + 1); fn = F("Heavy", 34)
            d.text((x + 28 - d.textlength(nn, font=fn) / 2, y + 10), nn, font=fn, fill=A(NAVY, p))
            d.text((x + 86, y + 4), it, font=fi, fill=A(IVORY, p))
    elif typ == "icongrid" and v.get("groups"):  # 전체 기업을 점 하나씩, 시장별 색으로
        title_line(d, t, T("title"), tA)
        groups = v["groups"]; n = sum(g[1] for g in groups); cols = v.get("cols", 45); cell = 1400 / cols; gx = W / 2 - cols * cell / 2; gy = v.get("y", 270)
        rows = math.ceil(n / cols); fillp = clamp((u - at_time(v.get("at"), lines)) / v.get("fill_sec", 2.4)); colors = []
        for g in groups: colors += [tuple(g[2])] * g[1]
        rr = cell * .36
        for k in range(int(n * fillp)):
            r_, c_ = divmod(k, cols); x = gx + c_ * cell + cell / 2; y = gy + r_ * cell + cell / 2
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=A(colors[k], 1))
        fl = F("Bold", 34); x = 0; items_ = [(fill(g[0], V) + f" {g[1]}", tuple(g[2])) for g in groups]
        tw = sum(d.textlength(s_, font=fl) + 70 for s_, _ in items_); x = W / 2 - tw / 2; ly = gy + rows * cell + 34
        for j, (s_, c) in enumerate(items_):
            p = pop(u, at_time(v.get("at"), lines) + v.get("fill_sec", 2.4) * sum(g[1] for g in groups[:j + 1]) / n, .3)
            d.ellipse([x, ly + 10, x + 24, ly + 34], fill=A(c, p)); d.text((x + 34, ly), s_, font=fl, fill=A(t["ink"], p)); x += d.textlength(s_, font=fl) + 70
        if v.get("label"):
            b = pop(u, at_time(v.get("label_at", v.get("at")), lines)); s_ = fill(v["label"], V); f = F("ExtraBold", 40)
            chip(d, W / 2 - d.textlength(s_, font=f) / 2 - 22, ly + 66, s_, f, "navy", b)
    elif typ == "icongrid":
        title_line(d, t, T("title"), tA)
        n, cols = v.get("n", 60), v.get("cols", 15); rows = math.ceil(n / cols); cell = min(130 if n <= 20 else 90, 1400 / cols); gx = W / 2 - cols * cell / 2; gy = v.get("y", 300)
        hl = v.get("hl"); hlon = hl and u >= at_time(hl.get("at"), lines)
        fillp = clamp((u - at_time(v.get("at"), lines)) / v.get("fill_sec", 1.6))
        for k in range(n):
            if k / n > fillp: break
            r_, c_ = divmod(k, cols); x = gx + c_ * cell + cell / 2; y = gy + r_ * cell + cell / 2
            on = hlon and k == hl.get("i", 0)
            col = GOLD if on else (NAVY if theme == "light" else (150, 170, 210))
            if hlon and not on: col = tuple(int(c * .4 + 235 * .6) for c in col) if theme == "light" else tuple(int(c * .45) for c in col)
            s_ = cell * .32
            if v.get("icon", "person") == "person":
                d.ellipse([x - s_ * .45, y - s_ * 1.15, x + s_ * .45, y - s_ * .25], fill=A(col, 1)); d.rounded_rectangle([x - s_ * .8, y - s_ * .15, x + s_ * .8, y + s_ * 1.1], int(s_ * .5), fill=A(col, 1))
            else:
                d.rounded_rectangle([x - s_, y - s_, x + s_, y + s_], int(s_ * .3), fill=A(col, 1))
        if v.get("label"):
            b = pop(u, at_time(v.get("label_at", v.get("at")), lines)); s = fill(v["label"], V); f = F("ExtraBold", 44)
            chip(d, W / 2 - d.textlength(s, font=f) / 2 - 22, gy + rows * cell + 40, s, f, "navy" if theme == "light" else "gold", b)
        if hlon and hl.get("note"):
            b = pop(u, at_time(hl.get("at"), lines)); s = fill(hl["note"], V); f = F("ExtraBold", 40)
            chip(d, W / 2 - d.textlength(s, font=f) / 2 - 22, gy - 100, s, f, "gold", b)
    elif typ == "circles":
        big, small = v["big"], v["small"]; cx, cy = W / 2, 520; R_ = 330
        ab = pop(u, at_time(big.get("at"), lines)); as_ = pop(u, at_time(small.get("at"), lines), .9)
        d.ellipse([cx - R_ * ab, cy - R_ * ab, cx + R_ * ab, cy + R_ * ab], outline=A(IVORY if theme == "dark" else NAVY, ab), width=4)
        r2 = R_ * math.sqrt(float(small.get("ratio", .13))) * as_ + 10 * as_
        d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=A(GOLD, as_))
        f = F("Bold", 38); s = fill(big.get("label", ""), V); d.text((cx - d.textlength(s, font=f) / 2, cy - R_ - 70), s, font=f, fill=A(t["muted"], ab))
        s2 = fill(small.get("label", ""), V); f2 = F("Heavy", 60)
        if as_ > 0: d.text((cx + r2 + 30, cy - 36), s2, font=f2, fill=A(GOLD_L if theme == "dark" else GOLD_D, as_))
    elif typ == "table":
        title_line(d, t, T("title"), tA)
        cols = v["cols"]; rows = v["rows"]; cw = v.get("cw", [560, 420, 420]); x0_ = W / 2 - sum(cw) / 2; y0 = 260
        focus = v.get("focus"); fon = focus and u >= at_time(focus.get("at"), lines); fb = pop(u, at_time(focus.get("at"), lines)) if fon else 0
        for j, c in enumerate(cols): d.text((x0_ + sum(cw[:j]) + 24, y0), fill(c, V), font=F("SemiBold", 32), fill=A(t["muted"], tA))
        for i, r in enumerate(rows):
            a = pop(u, at_time(r[-1] if isinstance(r[-1], (int,)) or (isinstance(r[-1], str) and re.fullmatch(r"\d+(:.+)?", r[-1])) else None, lines))
            cells = r[:len(cols)]; yy = y0 + 70 + i * 128
            hl = v.get("hl") == i and a > 0
            dim = fon and focus.get("row") != i
            al = a * (1 - .7 * fb if dim else 1)
            d.rounded_rectangle([x0_, yy, x0_ + sum(cw), yy + 104], 14, fill=A(GOLD if hl else t["card"], al * (.25 if hl else 1)), outline=A(GOLD_D if hl else t["line"], al), width=3 if hl else 1)
            for tg in v.get("tags", []):  # 행 옆 표시 (예: 지금 SK하이닉스 47점)
                if tg["row"] == i:
                    pb = pop(u, at_time(tg.get("at"), lines))
                    if pb > 0:
                        st_ = fill(tg["text"], V); ft = fitF(d, st_, "ExtraBold", 34, 1840 - (x0_ + sum(cw) + 40) - 60)
                        tx = x0_ + sum(cw) + 30 + 20 * (1 - pb); d.polygon([(tx, yy + 52), (tx + 18, yy + 36), (tx + 18, yy + 68)], fill=A(GOLD if tg.get("kind") == "gold" else NAVY, pb))
                        chip(d, tx + 18, yy + 26, st_, ft, tg.get("kind", "navy"), pb, pad=(18, 10))
            for j, c in enumerate(cells):
                s = fill(c, V); f = fitF(d, s, "ExtraBold" if j else "Bold", 42, cw[j] - 40)
                d.text((x0_ + sum(cw[:j]) + 24, yy + 28), s, font=f, fill=A(GOLD_D if hl and theme == "light" else (GOLD_L if hl else t["ink"]), al))
    elif typ == "checklist":
        title_line(d, t, T("title"), tA)
        for i, it in enumerate(v["items"]):
            s, at = (it if isinstance(it, list) else [it, None])[:2]; a = pop(u, at_time(at, lines)); y = 270 + i * 120
            d.rounded_rectangle([200, y + 12 * (1 - a), W - 200, y + 96 + 12 * (1 - a)], 16, fill=A(t["card"], a), outline=A(t["line"], a), width=2)
            num = f"{i + 1}"; fn = F("Heavy", 40)   # 2026-10-25 운영자: 번호 원은 모두 같은 모양(남색 원 + 흰 숫자)
            d.ellipse([230, y + 20, 286, y + 76], fill=A(NAVY, a), outline=A(WHITE, a * .9), width=3); bb = fn.getbbox(num)
            d.text((258 - (bb[0] + bb[2]) / 2, 48 + y - (bb[1] + bb[3]) / 2), num, font=fn, fill=A(WHITE, a))
            d.text((320, y + 24 + 12 * (1 - a)), fill(s, V), font=fitF(d, fill(s, V), "Bold", 42, W - 200 - 320 - 30), fill=A(t["ink"], a))
    elif typ == "card":  # 인물·회사 카드
        a0 = pop(u, at_time(v.get("at"), lines)); x0_, y0, x1_ = 380, 200, W - 380
        rows = v.get("rows", []); kk = fill(v.get("kicker", ""), V); ky = 64 if kk else 0  # 개념 이름(예: 경기순환주)을 크게
        y1 = y0 + 250 + ky + 90 * len(rows)
        d.rounded_rectangle([x0_, y0 + 20 * (1 - a0), x1_, y1 + 20 * (1 - a0)], 22, fill=A(t["card"], a0), outline=A(t["line"], a0), width=2)
        d.rectangle([x0_, y0 + 20 * (1 - a0), x1_, y0 + 14 + 20 * (1 - a0)], fill=A(GOLD, a0))
        if kk: chip(d, x0_ + 56, y0 + 48 + 20 * (1 - a0), kk, fitF(d, kk, "Heavy", 56, x1_ - x0_ - 160), "navy", a0, pad=(26, 12), r=12)
        d.text((x0_ + 60, y0 + 100 + ky + 20 * (1 - a0)), fill(v["title"], V), font=fitF(d, fill(v["title"], V), "Heavy", 64, x1_ - x0_ - 120), fill=A(t["ink"], a0))
        for i, r in enumerate(rows):
            s, at = (r if isinstance(r, list) else [r, None])[:2]; a = pop(u, at_time(at, lines)); y = y0 + 230 + ky + i * 90
            d.ellipse([x0_ + 64, y + 22, x0_ + 80, y + 38], fill=A(GOLD, a)); d.text((x0_ + 110, y + 6 + 10 * (1 - a)), fill(s, V), font=fitF(d, fill(s, V), "Bold", 42, x1_ - x0_ - 160), fill=A(t["ink"], a))
    elif typ == "twocol":
        title_line(d, t, T("title"), tA)
        for k, side in enumerate((v["left"], v["right"])):
            a0 = pop(u, at_time(side.get("at"), lines)); x0_ = 200 + k * 790; x1_ = x0_ + 730
            d.rounded_rectangle([x0_, 260 + 20 * (1 - a0), x1_, 860 + 20 * (1 - a0)], 20, fill=A(t["card"], a0), outline=A(t["line"], a0), width=2)
            hc = GOLD if side.get("gold") else NAVY
            d.rounded_rectangle([x0_, 260 + 20 * (1 - a0), x1_, 360 + 20 * (1 - a0)], 20, fill=A(hc, a0)); d.rectangle([x0_, 330 + 20 * (1 - a0), x1_, 360 + 20 * (1 - a0)], fill=A(hc, a0))
            d.text((x0_ + 40, 282 + 20 * (1 - a0)), fill(side["title"], V), font=fitF(d, fill(side["title"], V), "Heavy", 48, 650), fill=A(NAVY if side.get("gold") else WHITE, a0))
            for i, it in enumerate(side.get("items", [])):
                s, at = (it if isinstance(it, list) else [it, side.get("at")])[:2]; a = pop(u, at_time(at, lines)); y = 400 + i * 96
                d.text((x0_ + 50, y + 10 * (1 - a)), fill(s, V), font=fitF(d, fill(s, V), "Bold", 44, 630), fill=A(t["ink"], a))
                if i < len(side["items"]) - 1: d.line([x0_ + 40, y + 76, x1_ - 40, y + 76], fill=A(t["line"], a), width=1)
    elif typ == "receipt":  # 영수증: 돈이 어디서 들어오고 어디로 나가는지 한 줄씩 찍힌다 (2026-10-24 새 화면)
        title_line(d, t, T("title"), tA)
        items = v.get("items", []); tot = v.get("total")
        rw = 820; rx = W / 2 - rw / 2 + (v.get("dx", 0)); ry = 250
        rh = 150 + 74 * len(items) + (150 if tot else 0)
        a0 = pop(u, at_time(v.get("at"), lines), .5); sh = 40 * (1 - a0)
        paper = (252, 250, 245)
        d.rounded_rectangle([rx + 10, ry + 14 - sh, rx + rw + 10, ry + rh + 14 - sh], 6, fill=(0, 0, 0, int(40 * a0)))
        d.rectangle([rx, ry - sh, rx + rw, ry + rh - sh], fill=A(paper, a0))
        zz = 18   # 아래쪽 톱니 모양 (찢은 영수증)
        pts = [(rx, ry + rh - sh)] + [(rx + i * zz + zz / 2, ry + rh - sh + (12 if i % 2 == 0 else 0)) for i in range(int(rw / zz))] + [(rx + rw, ry + rh - sh)]
        d.polygon(pts + [(rx + rw, ry + rh - sh - 1), (rx, ry + rh - sh - 1)], fill=A(paper, a0))
        hd = T("head") or "RECEIPT"; fh = F("Heavy", 40)
        d.text((rx + rw / 2 - d.textlength(hd, font=fh) / 2, ry + 34 - sh), hd, font=fh, fill=A(INK, a0))
        for k in range(int(rx + 40), int(rx + rw - 40), 22): d.line([k, ry + 104 - sh, k + 11, ry + 104 - sh], fill=A(MUTED, a0), width=2)
        fi = F("Bold", 38); fv = F("ExtraBold", 40)
        for i, it in enumerate(items):
            a = pop(u, at_time(it.get("at"), lines)); y = ry + 130 + i * 74 - sh
            if a <= 0: continue
            lab = fill(it["l"], V); val = fill(it["v"], V); col = RED if it.get("minus") else (ACCENTS[LOOK["accent"]][0] if it.get("hl") else INK)
            d.text((rx + 48 + 16 * (1 - a), y), lab, font=fitF(d, lab, "Bold", 38, rw - 380), fill=A(INK, a))
            sv = val_num(val, clamp((u - at_time(it.get("at"), lines)) / .6))
            d.text((rx + rw - 48 - d.textlength(val, font=fv), y), sv, font=fv, fill=A(col, a))
        if tot:
            a = pop(u, at_time(tot.get("at"), lines)); y = ry + 130 + len(items) * 74 + 10 - sh
            d.line([rx + 40, y, rx + rw - 40, y], fill=A(INK, a), width=3)
            lab = fill(tot["l"], V); val = fill(tot["v"], V); ft = F("Heavy", 54)
            d.text((rx + 48, y + 28), lab, font=F("ExtraBold", 44), fill=A(INK, a))
            d.text((rx + rw - 48 - d.textlength(val, font=ft), y + 20), val_num(val, clamp((u - at_time(tot.get("at"), lines)) / .8)), font=ft, fill=A(RED if tot.get("minus") else ACCENTS[LOOK["accent"]][0], a))
            if tot.get("stamp"):   # 비스듬한 도장
                sa = pop(u, at_time(tot.get("stamp_at", tot.get("at")), lines) + .5, .25)
                if sa > 0:
                    st_ = fill(tot["stamp"], V); fs = F("Heavy", 46); tw = d.textlength(st_, font=fs)
                    lay = Image.new("RGBA", (int(tw + 60), 100), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                    ld.rounded_rectangle([4, 4, tw + 56, 96], 12, outline=A(RED, sa * .9), width=6); ld.text((30, 20), st_, font=fs, fill=A(RED, sa * .9))
                    lay = lay.rotate(-12, expand=True, resample=Image.BICUBIC); sc_ = 1 + .4 * (1 - sa)
                    lay = lay.resize((int(lay.width * sc_), int(lay.height * sc_)))
                    img.paste(lay, (int(rx + rw - lay.width * .75), int(y + 70)), lay)   # 영수증 오른쪽 아래 귀퉁이에 걸치게
    elif typ == "versus":  # 대결: 둘을 좌우로 맞세우고 가운데 VS (2026-10-24 새 화면)
        title_line(d, t, T("title"), tA)
        sides = (v["left"], v["right"]); acc = ACCENTS[LOOK["accent"]]
        for k, sd_ in enumerate(sides):
            a = pop(u, at_time(sd_.get("at"), lines), .45); x0_ = 160 if k == 0 else W / 2 + 80; x1_ = W / 2 - 80 if k == 0 else W - 160
            dx = (-60 if k == 0 else 60) * (1 - a); col = DARKS.get(LOOK["dark"], NAVY) if k == 0 else acc[0]
            d.rounded_rectangle([x0_ + dx, 270, x1_ + dx, 840], 28, fill=A(col, a))
            nm = fill(sd_["name"], V); fn = fitF(d, nm, "Heavy", 60, x1_ - x0_ - 80)
            d.text(((x0_ + x1_) / 2 + dx - d.textlength(nm, font=fn) / 2, 320), nm, font=fn, fill=A(WHITE, a))
            val = fill(sd_.get("value", ""), V); fv = fitF(d, val, "Heavy", 150, x1_ - x0_ - 80)
            if val:
                pv = clamp((u - at_time(sd_.get("at"), lines)) / .9)
                d.text(((x0_ + x1_) / 2 + dx - d.textlength(val, font=fv) / 2, 470), val_num(val, pv), font=fv, fill=A(WHITE, a))
            lab = fill(sd_.get("label", ""), V)
            if lab: fl = fitF(d, lab, "SemiBold", 40, x1_ - x0_ - 80); d.text(((x0_ + x1_) / 2 + dx - d.textlength(lab, font=fl) / 2, 470 + fv.size + 50), lab, font=fl, fill=A((236, 236, 236), a))
            if sd_.get("win"):
                wa = pop(u, at_time(sd_["win"], lines))
                if wa > 0: fw = F("Heavy", 40); s_ = fill(sd_.get("win_text", "승"), V); chip(d, (x0_ + x1_) / 2 + dx - d.textlength(s_, font=fw) / 2 - 22, 760 - 20 * (1 - wa), s_, fw, "gold", wa)
        va = pop(u, min(at_time(sides[0].get("at"), lines), at_time(sides[1].get("at"), lines)) + .3, .3); r_ = 74 * (1 + .25 * (1 - va))
        if va > 0:
            d.ellipse([W / 2 - r_, 555 - r_, W / 2 + r_, 555 + r_], fill=A(WHITE, va), outline=A(INK, va), width=6)
            fvs = F("Heavy", 64); d.text((W / 2 - d.textlength("VS", font=fvs) / 2, 520), "VS", font=fvs, fill=A(INK, va))
    elif typ == "kinetic":  # 움직이는 큰 글자: 말에 맞춰 낱말이 하나씩 튀어나온다 (2026-10-24 새 화면)
        words = v.get("words", []); acc = ACCENTS[LOOK["accent"]]
        n_ = len(words); total_h = sum(int(w_.get("size", 120)) * 1.18 + 26 for w_ in words); y = (H - total_h) / 2 - 10
        for i, w_ in enumerate(words):
            a = pop(u, at_time(w_.get("at"), lines), .3); sz = int(w_.get("size", 120)); s_ = fill(w_["t"], V)
            f = fitF(d, s_, "Heavy", sz, W - 300); sc_ = 1 + .35 * (1 - a)
            col = {"acc": acc[0] if theme == "light" else acc[1], "red": RED, "muted": t["muted"]}.get(w_.get("c"), t["ink"])
            if a > 0:
                tw = d.textlength(s_, font=f); lay = Image.new("RGBA", (int(tw + 40), int(f.size * 1.4)), (0, 0, 0, 0))
                ImageDraw.Draw(lay).text((20, 0), s_, font=f, fill=A(col, a))
                if w_.get("tilt"): lay = lay.rotate(w_["tilt"], expand=True, resample=Image.BICUBIC)
                lay = lay.resize((max(1, int(lay.width * sc_)), max(1, int(lay.height * sc_))))
                ox = {"l": 180, "r": W - 180 - lay.width}.get(w_.get("x"), W / 2 - lay.width / 2)
                img.paste(lay, (int(ox), int(y - (lay.height - f.size * 1.4) / 2)), lay)
                if w_.get("under"): d.rectangle([W / 2 - tw / 2, y + f.size * 1.15, W / 2 - tw / 2 + tw * a, y + f.size * 1.15 + 10], fill=A(acc[0], a))
            y += f.size * 1.18 + 26 + (14 if w_.get("under") else 0)
    elif typ == "quote":  # 인용: 큰 따옴표와 말한 사람 (2026-10-24 새 화면)
        a = pop(u, at_time(v.get("at"), lines), .5); acc = ACCENTS[LOOK["accent"]]
        qc = A(acc[0] if theme == "light" else acc[1], a)   # 따옴표를 직접 그린다 (글꼴의 따옴표는 빗금처럼 보인다)
        for qx in (190, 300):
            cy_ = 250 + 20 * (1 - a); d.ellipse([qx, cy_, qx + 84, cy_ + 84], fill=qc)
            d.polygon([(qx + 2, cy_ + 44), (qx + 70, cy_ - 52), (qx + 84, cy_ - 44), (qx + 42, cy_ + 8)], fill=qc)   # 위로 휘어 올라가는 꼬리 (여는 따옴표 모양)
        q = fill(v["text"], V); f = F("ExtraBold", 66); ls_ = wrap(d, q, f, 1420)[:4]
        for i, l in enumerate(ls_):
            b = pop(u, at_time(v.get("at"), lines) + .15 * i, .4); d.text((300, 380 + i * 92 + 14 * (1 - b)), l, font=f, fill=A(t["ink"], b))
        who = fill(v.get("who", ""), V)
        if who:
            b = pop(u, at_time(v.get("who_at", v.get("at")), lines) + .4); yy = 380 + len(ls_) * 92 + 40
            d.rectangle([300, yy + 26, 300 + 60 * b, yy + 31], fill=A(acc[0], b)); d.text((380, yy), who, font=F("Bold", 44), fill=A(t["muted"], b))
    elif typ == "phone":
        draw_phone(img, d, v, u, lines, V, theme)
    elif typ == "media":
        chips = v.get("chips", [])   # 2026-10-23 운영자: 숫자 카드는 화면 가운데에 같은 크기로 나란히
        if chips:
            ss = [(fill(c["v"], V), fill(c.get("l", ""), V)) for c in chips]
            f1 = F("Heavy", 92); f2 = F("SemiBold", 36)
            cw_ = max(380, max(max(d.textlength(a_, font=f1), d.textlength(b_, font=f2)) for a_, b_ in ss) + 96); cw_ = min(cw_, (W - 240 - 32 * (len(ss) - 1)) / len(ss))
            ch_ = 230; gap = 32; x = (W - (cw_ * len(ss) + gap * (len(ss) - 1))) / 2; y = 400
            for c, (s1, s2) in zip(chips, ss):
                a = pop(u, at_time(c.get("at"), lines)); g1 = fitF(d, s1, "Heavy", 92, cw_ - 64); g2 = fitF(d, s2, "SemiBold", 36, cw_ - 48)
                if a > 0:
                    yy = y + 18 * (1 - a)
                    d.rounded_rectangle([x + 6, yy + 10, x + cw_ + 6, yy + ch_ + 10], 22, fill=(0, 0, 0, int(90 * a)))
                    d.rounded_rectangle([x, yy, x + cw_, yy + ch_], 22, fill=(10, 18, 32, int(215 * a)), outline=A(GOLD, a * .55), width=2)
                    d.text((x + cw_ / 2 - d.textlength(s1, font=g1) / 2, yy + 34), s1, font=g1, fill=A(GOLD_L, a))
                    d.text((x + cw_ / 2 - d.textlength(s2, font=g2) / 2, yy + 34 + g1.size + 30), s2, font=g2, fill=A(IVORY, a))
                x += cw_ + gap
        if v.get("caption"):
            a = pop(u, at_time(v.get("caption_at"), lines)); s = fill(v["caption"], V); f = fitF(d, s, "Heavy", 80, W - 320)
            d.text((160, 200 + 20 * (1 - a)), s, font=f, fill=A(WHITE, a))
    elif typ == "end" and v.get("next"):
        draw_end2(img, d, v, u, lines, V)
    elif typ == "end":
        p = pop(u, .2, 1.0); ic = R.ICON_S; img.paste(ic.convert("RGB"), (W // 2 - 110, 180 + int(20 * (1 - p))), ic)
        center_text(d, 450, T("title"), fitF(d, T("title"), "Heavy", 72, 1500), A(IVORY, p)); center_text(d, 550, T("sub"), fitF(d, T("sub"), "SemiBold", 44, 1500), A(GOLD_L, p))
        # 구독 · 좋아요 · 알림 설정: 세 개가 함께 (0.12초 간격으로) 나타난다
        btns = [("구독", (220, 30, 30), WHITE, "play"), ("좋아요", WHITE, NAVY, "heart"), ("알림 설정", GOLD, NAVY, "bell")]
        fb = F("Heavy", 40); bw_, bh_, gap = 330, 100, 34; x = W / 2 - (3 * bw_ + 2 * gap) / 2; t0 = at_time(v.get("btn_at", [None])[0], lines) if v.get("btn_at") else .8
        for i, (lab, bg, fg, ic) in enumerate(btns):
            q = pop(u, t0 + i * .12, .45)
            if q > 0:
                y = 680 + 24 * (1 - q)
                d.rounded_rectangle([x + 4, y + 8, x + bw_ + 4, y + bh_ + 8], 50, fill=(0, 0, 0, int(70 * q)))   # 그림자
                d.rounded_rectangle([x, y, x + bw_, y + bh_], 50, fill=A(bg, q))
                tw = d.textlength(lab, font=fb); cx = x + bw_ / 2 - (tw + 54) / 2; cy = y + bh_ / 2
                if ic == "play": d.polygon([(cx + 6, cy - 15), (cx + 6, cy + 15), (cx + 32, cy)], fill=A(fg, q))
                elif ic == "heart":
                    d.ellipse([cx, cy - 14, cx + 20, cy + 4], fill=A(RED, q)); d.ellipse([cx + 16, cy - 14, cx + 36, cy + 4], fill=A(RED, q)); d.polygon([(cx + 1, cy - 1), (cx + 35, cy - 1), (cx + 18, cy + 18)], fill=A(RED, q))
                else:
                    d.pieslice([cx + 2, cy - 18, cx + 34, cy + 14], 180, 360, fill=A(fg, q)); d.rectangle([cx + 2, cy - 2, cx + 34, cy + 10], fill=A(fg, q))
                    d.rectangle([cx - 2, cy + 8, cx + 38, cy + 13], fill=A(fg, q)); d.ellipse([cx + 13, cy + 12, cx + 23, cy + 21], fill=A(fg, q))
                d.text((cx + 54, cy - fb.size / 2 - 6), lab, font=fb, fill=A(fg, q))
            x += bw_ + gap
        _thanks(d, W / 2, 830, pop(u, t0 + .9, .5))
    return img



NEXT_IMG = {}


# ── 밸류노트 금색 펜 (2026-10-25 운영자: 캐릭터 대신, 영상 속 소품이 핵심 숫자를 짚어 준다) ──
# 원고 장면에 "pen": [{"at": "1:4.2", "shape": "circle"|"underline"|"arrow"|"box", "box": [x0, y0, x1, y1]}] (화면 1920x1080 기준, 확대 전 좌표)
PEN_INK = (232, 188, 96)
PEN_DRAW, PEN_IN, PEN_OUT = .6, .35, .45


def _pen_path(shape, box):
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2 + 26, (y1 - y0) / 2 + 20
    if shape == "underline":
        return [(x0 - 10 + (x1 - x0 + 20) * k / 40, y1 + 16 + 5 * math.sin(k / 40 * math.pi) - 3 * (k / 40)) for k in range(41)]
    if shape == "arrow":   # 왼쪽 아래에서 상자 왼쪽 가장자리로
        sx, sy = x0 - 220, y1 + 120; pts = [(sx + (x0 - 18 - sx) * k / 30, sy + (cy - sy) * k / 30 - 40 * math.sin(k / 30 * math.pi)) for k in range(31)]
        ex, ey = pts[-1]; return pts + [(ex - 34, ey - 22), (ex, ey), (ex - 30, ey + 28)]
    if shape == "box":
        q = [(x0 - 18, y0 - 14), (x1 + 18, y0 - 18), (x1 + 22, y1 + 16), (x0 - 16, y1 + 18), (x0 - 22, y0 - 4)]
        out = []
        for (ax, ay), (bx, by) in zip(q, q[1:]): out += [(ax + (bx - ax) * k / 12, ay + (by - ay) * k / 12) for k in range(12)]
        return out + [q[-1]]
    pts = []   # circle: 손으로 그린 듯 살짝 찌그러지고, 시작점을 지나쳐 끝난다
    for k in range(73):
        th = math.radians(-110 + k * 385 / 72); wob = 1 + .035 * math.sin(3 * th + .7)
        pts.append((cx + rx * wob * math.cos(th), cy + ry * wob * math.sin(th) * (1 + .04 * k / 72)))
    return pts


def _draw_pen_body(d, x, y, a):
    """펜 몸통: 펜촉이 (x, y)에 닿고 오른쪽 위로 기울어진 금색 만년필"""
    ang = math.radians(-38); ux, uy = math.cos(ang), math.sin(ang); px, py = -uy, ux
    def P(t, w): return (x + ux * t + px * w, y + uy * t + py * w)
    d.polygon([P(4, -16 + 6), P(170, -16 + 6), P(170, 16 + 6), P(4, 16 + 6)], fill=(0, 0, 0, int(70 * a)))   # 그림자
    d.polygon([P(0, 0), P(34, -11), P(34, 11)], fill=(*GOLD_D, int(255 * a)))                                  # 펜촉
    d.line([P(4, 0), P(30, 0)], fill=(*NAVY, int(200 * a)), width=2)
    d.polygon([P(34, -13), P(150, -13), P(150, 13), P(34, 13)], fill=(*PEN_INK, int(255 * a)))                  # 몸통
    d.polygon([P(34, -13), P(150, -13), P(150, -5), P(34, -5)], fill=(250, 226, 170, int(200 * a)))            # 반사광
    d.polygon([P(92, -14), P(102, -14), P(102, 14), P(92, 14)], fill=(*NAVY, int(255 * a)))                    # 남색 띠
    d.polygon([P(150, -14), P(182, -14), P(186, 0), P(182, 14), P(150, 14)], fill=(*NAVY, int(255 * a)))       # 뚜껑


def pen_sound(dur, seed=0, level=.035):
    """종이에 펜을 긋는 소리: 2~6kHz 대역의 잡음을 짧은 '사각' 결 몇 개로 나눠 부드럽게 넣는다 (말소리를 가리지 않는 크기)"""
    from scipy import signal as _sg
    rng = np.random.default_rng(seed); n = int(dur * SR)
    noise = rng.standard_normal(n).astype(np.float32)
    b_, a_ = _sg.butter(2, [1800 / (SR / 2), 6500 / (SR / 2)], "band"); x = _sg.lfilter(b_, a_, noise).astype(np.float32)
    t = np.arange(n) / SR
    grain = .55 + .45 * np.abs(np.sin(2 * np.pi * (7 + 3 * rng.random()) * t))   # 손이 움직이는 결
    env = np.minimum(1, t / .03) * np.minimum(1, (dur - t) / .12).clip(0, 1)
    y = x * grain * env
    return (y / (np.abs(y).max() + 1e-9) * level).astype(np.float32)


PEN_FONT = os.path.join(ROOT, "scripts", "reels", "fonts", "NanumPenScript-Regular.ttf")   # 손글씨 (나눔손글씨 펜, OFL)
_penf = {}


def pen_dur(pm):
    """펜이 긋거나 쓰는 시간: 손글씨는 글자 수만큼 길어진다"""
    return max(.7, .11 * len(str(pm.get("text", "")).replace(" ", ""))) if pm.get("shape") == "write" else PEN_DRAW


def pen_write(img, pm, u, t0):
    """금색 펜이 화면에 직접 손글씨를 쓴다 (2026-10-26 운영자: 중요한 사항은 펜으로 직접 쓰는 걸 보여 주면 좋겠다)
    pm: {"shape": "write", "text": "16배", "pos": [x, y] (글자 왼쪽 위, 1920x1080 확대 전), "size": 120, "color": "gold"|"golddark"(밝은 배경)|"red"|"green"|"ink"}"""
    size = int(pm.get("size", 110))
    if size not in _penf: _penf[size] = ImageFont.truetype(PEN_FONT, size)
    f = _penf[size]; txt = str(pm["text"]); x0, y0 = pm["pos"]
    col = {"gold": PEN_INK, "golddark": (176, 128, 44), "red": RED, "green": (61, 245, 160), "ink": INK, "ivory": IVORY}.get(pm.get("color", "gold"), PEN_INK)
    bb = f.getbbox(txt); tw, th = bb[2], bb[3]
    mask = Image.new("L", (tw + 8, th + 8), 0); ImageDraw.Draw(mask).text((2, 2), txt, font=f, fill=255)
    dur = pen_dur(pm); prog = clamp((u - t0) / dur); e = prog   # 손글씨는 일정한 속도로
    if prog > 0:
        cut = int((tw + 8) * e); m2 = mask.copy(); ImageDraw.Draw(m2).rectangle([cut, 0, tw + 8, th + 8], fill=0)
        layer = Image.new("RGBA", mask.size, (*col, 0)); layer.putalpha(m2)
        # 살짝 그림자로 종이 위에 쓴 느낌
        sh = Image.new("RGBA", mask.size, (0, 0, 0, 0)); sh.putalpha(m2.point(lambda v: int(v * .35)))
        img.paste(sh, (int(x0) + 3, int(y0) + 4), sh); img.paste(layer, (int(x0), int(y0)), layer)
    # 펜촉: 쓰는 동안 글자 높이 안에서 위아래로 움직이며 오른쪽으로 간다
    d = AD(img); cx = x0 + (tw + 8) * e; cy = y0 + th * (.45 + .3 * math.sin(u * 38))
    if u < t0:
        q = ease(clamp((u - (t0 - PEN_IN)) / PEN_IN)); sx, sy = W + 120, H + 160
        tip = (sx + (x0 - sx) * q, sy + (y0 + th * .5 - sy) * q); al = q
    elif u > t0 + dur:
        q = ease(clamp((u - t0 - dur) / PEN_OUT)); tip = (x0 + tw + 8 + 260 * q, y0 + th * .5 + 200 * q); al = 1 - q
    else:
        tip = (cx, cy); al = 1.0
    if al > .02: _draw_pen_body(d, tip[0], tip[1], al)


def pen_marks(img, pens, u, lines):
    d = AD(img)
    for i_, pm in enumerate(pens):
        t0 = at_time(pm.get("at"), lines)
        if u < t0 - PEN_IN: continue
        if pm.get("shape") == "write":
            pen_write(img, pm, u, t0); d = AD(img); continue
        pts = _pen_path(pm.get("shape", "circle"), pm["box"]); n = len(pts)
        prog = clamp((u - t0) / PEN_DRAW); e = ease(prog); k = max(1, int(e * (n - 1)))
        lw = pm.get("w", 9)
        if prog > 0:
            seg = pts[:k + 1]
            d.line(seg, fill=(*PEN_INK, 235), width=lw, joint="curve")
            for (qx, qy) in (seg[0], seg[-1]): d.ellipse([qx - lw / 2, qy - lw / 2, qx + lw / 2, qy + lw / 2], fill=(*PEN_INK, 235))
        # 펜 몸통: 오른쪽 아래에서 들어와 그리고, 다 그린 뒤 빠져나간다
        tip = pts[k] if prog > 0 else pts[0]
        if u < t0:
            q = ease(clamp((u - (t0 - PEN_IN)) / PEN_IN)); sx, sy = W + 120, H + 160
            tip = (sx + (pts[0][0] - sx) * q, sy + (pts[0][1] - sy) * q); al = q
        elif u > t0 + PEN_DRAW:
            q = ease(clamp((u - t0 - PEN_DRAW) / PEN_OUT)); ex, ey = pts[-1]
            tip = (ex + 260 * q, ey + 200 * q); al = 1 - q
        else:
            al = 1.0
        if al > .02: _draw_pen_body(d, tip[0], tip[1], al)


# ── 골드 라인 (2026-10-26 운영자 승인: 펜이 그은 선 하나가 영상 전체를 잇는다) ──
# 롱폼은 '척추'로만 쓴다: 장 제목에서 선이 왼쪽에서 들어와 제목에 밑줄을 긋고, 장면이 끝날 때 오른쪽으로 빠져나가며
# 카메라가 선을 따라 다음 장면으로 넘어간다. 끝 화면에서 선이 들어와 마지막 밑줄이 된다. 막 안에서는 기존 금색 펜만 쓴다.
GL_Y = H / 2 + 60
GL_IN0, GL_IN1, GL_OUT = .12, 1.05, .6   # 들어와 밑줄까지 · 빠져나가는 시간(장면 끝)
GL_PAN_OUT, GL_PAN_IN = .22, .16       # 카메라가 선을 따라가는 거리 (화면 폭 비율)
# 2026-10-26 운영자 2차 검수(삼성전자 편): "장면 넘어갈 때 쭉 긋다가 애매하게 끊기며 넘어가는 건 어색하다, 안 하는 게 깔끔" →
# 장 제목 금선·카메라 이동·끝 화면 금선은 끈다(GL_SPINE = False). 대신 중요한 숫자·말은 펜이 직접 손글씨로 쓴다(pen shape "write").
GL_SPINE = False


def _gl_path(x0, x1, y, n=60, seed=0):
    return [(x0 + (x1 - x0) * k / n, y + 3.5 * math.sin((x0 + (x1 - x0) * k / n) / 170 + seed) - 2 * (k / n)) for k in range(n + 1)]


def goldline_title(img, u, dur, text=""):
    """장 제목: 왼쪽 화면 밖에서 들어와 제목 아래를 지나 멈추고, 끝에서 오른쪽 밖으로 이어진다 (펜은 제목 오른쪽 끝 밖에서 쉰다)"""
    d = AD(img); endx = W + 80; f = F("Heavy", 96)
    while text and d.textlength(text, font=f) > 1600: f = F("Heavy", f.size - 6)
    mid = min(W - 260, W / 2 + (d.textlength(text, font=f) / 2 if text else 360) + 70)
    e1 = ease(clamp((u - GL_IN0) / (GL_IN1 - GL_IN0))); e2 = ease(clamp((u - (dur - GL_OUT)) / GL_OUT))
    if e1 <= 0: return
    tip_x = -40 + (mid + 40) * e1 + (endx - mid) * e2
    pts = [q for q in _gl_path(-40, endx, GL_Y, 90) if q[0] <= tip_x]
    if len(pts) < 2: return
    pts.append((tip_x, pts[-1][1])); lw = 8
    d.line(pts, fill=(*PEN_INK, 240), width=lw, joint="curve")
    qx, qy = pts[-1]; d.ellipse([qx - lw / 2, qy - lw / 2, qx + lw / 2, qy + lw / 2], fill=(*PEN_INK, 240))
    if tip_x < W + 60: _draw_pen_body(d, qx, qy, 1.0)


def goldline_end(img, v, u, lines):
    """끝 화면: 선이 왼쪽에서 들어와 마지막 문구 아래 밑줄이 되고, 펜은 빠져나간다"""
    d = AD(img)
    if v.get("next"): x1, y = 520 + 300, 512   # draw_end2: 왼쪽 칸 부제 아래
    else: x1, y = W / 2 + 330, 622
    t0 = .25; e = ease(clamp((u - t0) / 1.1))
    if e <= 0: return
    tip_x = -40 + (x1 + 40) * e
    pts = [q for q in _gl_path(-40, x1, y, 70, 1.3) if q[0] <= tip_x]
    if len(pts) < 2: return
    pts.append((tip_x, pts[-1][1])); lw = 7
    d.line(pts, fill=(*PEN_INK, 240), width=lw, joint="curve")
    qx, qy = pts[-1]; d.ellipse([qx - lw / 2, qy - lw / 2, qx + lw / 2, qy + lw / 2], fill=(*PEN_INK, 240))
    q = ease(clamp((u - t0 - 1.1) / PEN_OUT))
    if q < .98: _draw_pen_body(d, qx + 260 * q, qy + 200 * q, 1 - q)


def gl_shift(img, dx, theme):
    """카메라가 선을 따라 옆으로 움직이는 느낌: 화면 전체를 dx만큼 민다"""
    if abs(dx) < .5: return img
    base = background(theme).copy() if callable(background) else Image.new("RGB", (W, H), NAVY)
    base.paste(img, (int(round(dx)), 0)); return base


def gl_pan(k, u, dur, timeline):
    """장 제목 끝에서는 왼쪽으로 따라가고, 장 제목 바로 다음 장면은 오른쪽에서 이어 들어온다"""
    sc = timeline[k]["sc"]
    if sc["v"]["type"] == "title" and sc.get("chapter"):
        return -W * GL_PAN_OUT * ease(clamp((u - (dur - GL_OUT)) / GL_OUT)) ** 1.6
    if k > 0 and timeline[k - 1]["sc"]["v"]["type"] == "title" and timeline[k - 1]["sc"].get("chapter"):
        return W * GL_PAN_IN * (1 - ease(clamp(u / .55)))
    return 0


def _cursor(d, x, y, a, press=0.0):
    """마우스 화살표 (누를 때 살짝 작아진다)"""
    k = 1 - .12 * press
    pts = [(0, 0), (0, 46), (12, 35), (21, 56), (30, 52), (21, 32), (37, 32)]
    sh = [(x + 4 + px * k, y + 5 + py * k) for px, py in pts]; d.polygon(sh, fill=(0, 0, 0, int(110 * a)))
    P = [(x + px * k, y + py * k) for px, py in pts]; d.polygon(P, fill=A(WHITE, a), outline=A(NAVY, a)); d.line(P + [P[0]], fill=A(NAVY, a), width=3)


THANKS = "좋아요와 구독은 영상 제작에 큰 힘이 됩니다. 감사합니다."   # 2026-11-05 16:04 대표: 롱폼·쇼츠 마지막과 고정 댓글에 (실제 행동 유도)


def _thanks(d, cx, y, a):
    """버튼 아래 작은 감사 문구 (버튼이 다 나온 뒤 페이드 인)"""
    if a <= 0: return
    f = F("SemiBold", 34); tw = d.textlength(THANKS, font=f)
    d.text((cx - tw / 2 + 2, y + 3), THANKS, font=f, fill=(0, 0, 0, int(120 * a)))
    d.text((cx - tw / 2, y), THANKS, font=f, fill=A(IVORY, a * .92))


def draw_end2(img, d, v, u, lines, V):
    """끝 화면 v2 (2026-10-23 운영자: 마지막이 단조롭다) — 왼쪽: 구독·좋아요·알림을 커서가 차례로 누르는 모션, 오른쪽: 다음 영상 카드"""
    p = pop(u, .15, .9); ic = R.ICON_S.resize((150, 150), Image.LANCZOS)
    LX = 520   # 왼쪽 칸 가운데
    img.paste(ic.convert("RGB"), (LX - 75, 170 + int(16 * (1 - p))), ic)
    ft = fitF(d, fill(v["title"], V), "Heavy", 66, 820); s_ = fill(v["title"], V); d.text((LX - d.textlength(s_, font=ft) / 2, 350), s_, font=ft, fill=A(IVORY, p))
    fs = fitF(d, fill(v.get("sub", ""), V), "SemiBold", 40, 820); s_ = fill(v.get("sub", ""), V); d.text((LX - d.textlength(s_, font=fs) / 2, 440), s_, font=fs, fill=A(GOLD_L, p))
    ba = v.get("btn_at", []); ts = [at_time(ba[k_], lines) if k_ < len(ba) else 1.0 + k_ for k_ in range(3)]
    bw_, bh_, gap = 250, 92, 24; x0 = LX - (3 * bw_ + 2 * gap) / 2; y0 = 560
    fb = F("Heavy", 36); centers = []
    for i_ in range(3):
        bx = x0 + i_ * (bw_ + gap); centers.append((bx + bw_ / 2, y0 + bh_ / 2))
        q = pop(u, ts[0] - .9 + i_ * .12, .45)
        if q <= 0: continue
        click = ts[i_] + .55; done = u >= click; pr = clamp(1 - abs(u - click) / .18)   # 누르는 순간 살짝 눌림
        sc_ = 1 - .06 * pr + (.08 * math.sin(min(1, (u - click) / .35) * math.pi) if done and u - click < .35 else 0)
        w2, h2 = bw_ * sc_, bh_ * sc_; cx, cy = bx + bw_ / 2, y0 + bh_ / 2 + 20 * (1 - q)
        if i_ == 0: bg, fg, lab = ((90, 90, 96), WHITE, "구독중") if done else ((220, 30, 30), WHITE, "구독")
        elif i_ == 1: bg, fg, lab = (WHITE, NAVY, "좋아요")
        else: bg, fg, lab = ((GOLD, NAVY, "알림 설정") if not done else (GOLD_L, NAVY, "알림 켜짐"))
        d.rounded_rectangle([cx - w2 / 2 + 4, cy - h2 / 2 + 8, cx + w2 / 2 + 4, cy + h2 / 2 + 8], 46, fill=(0, 0, 0, int(70 * q)))
        d.rounded_rectangle([cx - w2 / 2, cy - h2 / 2, cx + w2 / 2, cy + h2 / 2], 46, fill=A(bg, q))
        tw = d.textlength(lab, font=fb); ix = cx - (tw + 48) / 2; iy = cy
        if i_ == 0:
            if done: d.line([(ix + 4, iy), (ix + 14, iy + 11), (ix + 34, iy - 12)], fill=A(fg, q), width=6)
            else: d.polygon([(ix + 6, iy - 14), (ix + 6, iy + 14), (ix + 30, iy)], fill=A(fg, q))
        elif i_ == 1:
            hk = 1 + (.45 * math.sin(min(1, (u - click) / .5) * math.pi) if done and u - click < .5 else 0); hc = RED if done else (200, 200, 205)
            hx, hy, r_ = ix + 17, iy - 2, 9 * hk
            d.ellipse([hx - 2 * r_, hy - r_ * 1.3, hx, hy + r_ * .7], fill=A(hc, q)); d.ellipse([hx, hy - r_ * 1.3, hx + 2 * r_, hy + r_ * .7], fill=A(hc, q))
            d.polygon([(hx - 2 * r_ + 1, hy - r_ * .1), (hx + 2 * r_ - 1, hy - r_ * .1), (hx, hy + 2 * r_)], fill=A(hc, q))
            if done and u - click < .6:   # 하트 주변으로 퍼지는 점
                e = (u - click) / .6
                for k_ in range(8):
                    ang = k_ * math.pi / 4; rr = 22 + 40 * e; d.ellipse([hx + rr * math.cos(ang) - 4, hy + rr * math.sin(ang) - 4, hx + rr * math.cos(ang) + 4, hy + rr * math.sin(ang) + 4], fill=A(RED, q * (1 - e)))
        else:
            wig = 10 * math.sin((u - click) * 26) * max(0, 1 - (u - click) / .8) if done else 0   # 알림: 종이 흔들린다
            bxc = ix + 18 + wig * .6
            d.pieslice([bxc - 16, iy - 18, bxc + 16, iy + 14], 180, 360, fill=A(fg, q)); d.rectangle([bxc - 16, iy - 2, bxc + 16, iy + 10], fill=A(fg, q))
            d.rectangle([bxc - 20, iy + 8, bxc + 20, iy + 13], fill=A(fg, q)); d.ellipse([bxc - 5, iy + 12, bxc + 5, iy + 21], fill=A(fg, q))
            if done and u - click < .9:
                e = (u - click) / .9
                for sgn in (-1, 1): d.arc([bxc - 30 - 8 * e, iy - 28 - 8 * e, bxc + 30 + 8 * e, iy + 22 + 8 * e], 200 if sgn < 0 else 300, 240 if sgn < 0 else 340, fill=A(NAVY, q * (1 - e)), width=4)
        d.text((ix + 48, cy - fb.size / 2 - 6), lab, font=fb, fill=A(fg, q))
        if done and u - click < .45:   # 눌린 자리에서 퍼지는 원
            e = (u - click) / .45; R_ = 30 + 90 * e
            d.ellipse([cx - R_, cy - R_, cx + R_, cy + R_], outline=(255, 255, 255, int(150 * (1 - e))), width=4)
    # 커서: 오른쪽 아래에서 들어와 버튼을 차례로 누르고, 마지막엔 다음 영상 쪽으로
    if u >= ts[0] - .5:
        path = [(1000, 1000, ts[0] - .5)] + [(centers[k_][0] + 30, centers[k_][1] + 10, ts[k_] + .45) for k_ in range(3)] + [(1440, 560, ts[2] + 1.6)]
        cx_, cy_ = path[0][0], path[0][1]
        for (ax, ay, at_), (bx2, by2, bt) in zip(path, path[1:]):
            if u >= bt: cx_, cy_ = bx2, by2
            elif u >= at_: e = ease(clamp((u - at_) / max(.2, bt - at_ - .1))); cx_, cy_ = ax + (bx2 - ax) * e, ay + (by2 - ay) * e; break
            else: break
        press = max([clamp(1 - abs(u - (ts[k_] + .55)) / .15) for k_ in range(3)] + [0])
        _cursor(d, cx_, cy_, clamp((u - ts[0] + .5) / .3), press)
    _thanks(d, LX, y0 + bh_ + 62, pop(u, ts[2] + .7, .5))
    # 다음 영상 카드
    nx = v["next"]; q2 = pop(u, at_time(nx.get("at"), lines), .7)
    if q2 > 0:
        key = nx["thumb"]
        if key not in NEXT_IMG:
            pth = os.path.join(ROOT, key.lstrip("/"))
            NEXT_IMG[key] = Image.open(pth).convert("RGB").resize((736, 414), Image.LANCZOS) if os.path.exists(pth) else Image.new("RGB", (736, 414), NAVY2)
        X0, Y0 = 1060, 250 + int(30 * (1 - q2))
        chip(d, X0, Y0 - 70, fill(nx.get("label", "다음 영상"), V), F("ExtraBold", 32), "gold", q2)
        d.rounded_rectangle([X0 - 10, Y0 - 10, X0 + 746, Y0 + 424], 22, fill=A(GOLD, q2 * .9))
        th = NEXT_IMG[key].copy()
        if q2 < 1: th = Image.blend(Image.new("RGB", th.size, NAVY), th, q2)
        img.paste(th, (X0, Y0))
        ft2 = F("Bold", 34)
        for li, ln in enumerate(wrap(d, fill(nx.get("title", ""), V), ft2, 740)[:2]): d.text((X0, Y0 + 446 + li * 46), ln, font=ft2, fill=A(IVORY, q2))


def on_backdrop(img, bd, theme):
    """그래픽(배경과 다른 부분)만 실사 배경 위로 옮긴다 (2026-10-23 운영자: 흰 판 + 그래프만 반복돼 단조롭다)"""
    key = "bga_" + theme
    if key not in _bg: _bg[key] = np.asarray(background(theme)).astype(np.int16)
    diff = np.abs(np.asarray(img).astype(np.int16) - _bg[key]).max(-1)
    mask = Image.fromarray(np.clip((diff - 4) * 14, 0, 255).astype(np.uint8))   # 글자 가장자리는 부드럽게
    out = bd.copy(); out.paste(img, (0, 0), mask); return out


def backdrop_source(v, n_frames, seed):
    if not v.get("backdrop"): return None
    return media_source({"lib": v["backdrop"], "dim": v.get("bd_dim", .64)}, n_frames, seed + 500)

# ── 안전 영역: 로고·장 제목(위)과 자막(아래)을 그래픽이 가리지 않게 ──
SAFE = (110, 152, 1810, 870)   # 왼쪽, 위, 오른쪽, 아래 (천천히 다가가는 3% 확대까지 감안한 값)


def safe_fit(sc, s, V, theme):
    """장면 전체에서 그래픽이 차지하는 영역을 재고, 안전 영역을 벗어나면 줄이고 옮길 방법을 돌려준다 (없으면 None)"""
    typ = sc["v"]["type"]
    if typ in ("media", "end"): return None
    bg = np.asarray(background(theme)).astype(np.int16); box = None
    for u in list(np.arange(0, s["dur"], .5)) + [s["dur"]]:
        im = np.asarray(draw(sc, V, u, s["lines"], theme, None)).astype(np.int16)
        m = np.abs(im - bg).max(-1) > 12; ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
        if not len(ys): continue
        b = (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box is None: return None
    x0, y0, x1, y1 = box; L, T_, Rr, B = SAFE
    if x0 >= L and y0 >= T_ and x1 <= Rr and y1 <= B: return None
    x0, y0, x1, y1 = max(0, x0 - 8), max(0, y0 - 8), min(W, x1 + 8), min(H, y1 + 24)  # 나타날 때 살짝 내려오는 움직임 몫
    k = min(1.0, (Rr - L) / (x1 - x0), (B - T_) / (y1 - y0))
    nw, nh = (x1 - x0) * k, (y1 - y0) * k
    nx = min(max((x0 + x1) / 2 - nw / 2, L), Rr - nw); ny = min(max((y0 + y1) / 2 - nh / 2, T_), B - nh)
    return {"box": (int(x0), int(y0), int(x1), int(y1)), "size": (max(1, int(nw)), max(1, int(nh))), "at": (int(nx), int(ny)), "k": round(k, 3)}


def apply_fit(img, fit, theme):
    if not fit: return img
    bgi = background(theme); bga = np.asarray(bgi).astype(np.int16)
    m = Image.fromarray(((np.abs(np.asarray(img).astype(np.int16) - bga).max(-1) > 6) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    c = img.crop(fit["box"]).resize(fit["size"], Image.LANCZOS); mc = m.crop(fit["box"]).resize(fit["size"], Image.BILINEAR)
    bgi.paste(c, fit["at"], mc)
    return bgi


SHOTS = {}
_ss = {}


def draw_phone(img, d, v, u, lines, V, theme):
    """앱 화면: 문장마다 지정한 화면·위치로. 화면이 바뀌면 아래에서 밀려 올라오고, 머무는 동안 천천히 스크롤"""
    t = TH[theme]
    if v.get("layout") == "trio":  # 첫 소개·마무리: 앱 화면 세 개가 나란히, 각자 천천히 스크롤
        a = pop(u, .1); f = fitF(d, fill(v.get("title", ""), V), "Heavy", 64, 1500); center_text(d, 150, fill(v.get("title", ""), V), f, A(t["ink"], a))
        if v.get("sub"): center_text(d, 232, fill(v["sub"], V), F("Bold", 36), A(t["acc"], pop(u, .3)))
        pw, ph, gap = 300, 540, 90; x = W / 2 - (3 * pw + 2 * gap) / 2; end_ = lines[-1][0] + lines[-1][1] + .4
        for i, it in enumerate(v["trio"][:3]):
            ta = at_time(it.get("at"), lines); p = pop(u, ta, .5)
            if p > 0:
                py = 310 + int(40 * (1 - p)); sh = SHOTS.get(it["key"]) or SHOTS.get(v["img"])
                d.rounded_rectangle([x - 14, py - 14, x + pw + 14, py + ph + 14], 50, fill=(16, 20, 28, int(255 * p)), outline=(70, 82, 104, int(255 * p)), width=3)
                if sh is not None:
                    key = (it["key"], pw); s_ = _ss.get(key)
                    if s_ is None: s_ = _ss[key] = sh.resize((pw, int(sh.height * pw / sh.width)), Image.LANCZOS)
                    q = clamp((u - ta) / max(1.0, end_ - ta)); off = int(max(0, s_.height - ph) * .55 * ease(q))
                    c = s_.crop((0, off, pw, off + ph))
                    if c.height < ph: c2 = Image.new("RGB", (pw, ph), (246, 244, 239)); c2.paste(c, (0, 0)); c = c2
                    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, pw, ph], 38, fill=int(255 * p)); img.paste(c, (int(x), py), m)
                lb = fill(it.get("label", ""), V); fl = F("ExtraBold", 30); lw = d.textlength(lb, font=fl) + 44
                chip(d, x + pw / 2 - lw / 2, py + ph - 30, lb, fl, "gold" if i == 0 else "navy", p)
            x += pw + gap
        return
    px0, py0, pw, ph = 250, 120, 400, 800
    views = v["views"]; tv = [at_time(x.get("at"), lines) for x in views]
    k = max([i for i, tt in enumerate(tv) if u >= tt] or [0]); nxt = tv[k + 1] if k + 1 < len(tv) else (lines[-1][0] + lines[-1][1] + .4)
    d.rounded_rectangle([px0 - 16, py0 - 16, px0 + pw + 16, py0 + ph + 16], 60, fill=(16, 20, 28), outline=(70, 82, 104), width=3)

    def scr(vw, f):
        key = vw.get("key", v["img"]); sh = SHOTS.get(key) or SHOTS.get(v["img"])
        if sh is None: return Image.new("RGB", (pw, ph), (246, 244, 239))
        zm = vw.get("zoom", 1.0)
        ww = int(pw * zm); s_ = _ss.get((key, ww))
        if s_ is None: s_ = _ss[(key, ww)] = sh.resize((ww, int(sh.height * ww / sh.width)), Image.LANCZOS)
        off = int(max(0, s_.height - ph) * clamp(f)); xo = int((ww - pw) * vw.get("x", .5))
        c = s_.crop((xo, off, xo + pw, off + ph))
        if c.height < ph: c2 = Image.new("RGB", (pw, ph), (246, 244, 239)); c2.paste(c, (0, 0)); c = c2
        return c
    vw = views[k]; q = clamp((u - tv[k]) / max(.5, nxt - tv[k]))
    cur = scr(vw, vw.get("from", 0) + (vw.get("to", vw.get("from", 0)) - vw.get("from", 0)) * ease(q))
    tr = clamp((u - tv[k]) / .45) if k > 0 else 1.0
    if tr < 1:
        pv = views[k - 1]; prev = scr(pv, pv.get("to", pv.get("from", 0))); e = ease(tr); dy = int(ph * e)
        crop = Image.new("RGB", (pw, ph)); crop.paste(prev, (0, -dy)); crop.paste(cur, (0, ph - dy))
    else: crop = cur
    mask = Image.new("L", (pw, ph), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], 46, fill=255)
    img.paste(crop, (px0, py0), mask)
    a = pop(u, .1)
    d.text((800, 170), fill(v.get("title", ""), V), font=fitF(d, fill(v.get("title", ""), V), "Heavy", 62, 1760 - 800), fill=A(t["ink"], a))
    lab = fill(vw.get("label", ""), V)
    if lab: d.text((804, 262), lab, font=F("Bold", 40), fill=A(t["acc"], clamp((u - tv[k]) / .5)))
    for i, b in enumerate(v.get("bullets", [])):
        s, at = (b if isinstance(b, list) else [b, None])[:2]; p = pop(u, at_time(at, lines)); y = 380 + i * 130
        if p <= 0: continue
        d.rounded_rectangle([800 + 30 * (1 - p), y, 1720, y + 104], 18, fill=A(t["card"], p), outline=A(GOLD_D, p), width=2)
        d.text((838 + 30 * (1 - p), y + 26), fill(s, V), font=fitF(d, fill(s, V), "ExtraBold", 46, 1720 - 838 - 36), fill=A(t["ink"], p))


PHOTO_STILL = [False]   # 2026-11-29 대표 17:18 "사진을 줌인하지 말고 가만히 둬" — 스펙 "photo_still": true 면 사진을 움직이지 않는다
PHOTO_LIFT = [1.0]   # 2026-11-22 대표 22:42 "사진을 너무 어둡게 하지 말고 약간 밝게" — 스펙 "photo_lift"(1.0~1.4): 어두운 곳을 끌어올리는 감마 + 밝기


def lift_photo(im):
    k = PHOTO_LIFT[0]
    if k <= 1.0: return im
    g = 1 / (1 + (k - 1) * 1.6)   # 감마: 어두운 곳을 더 많이 올린다
    lut = [min(255, int(255 * ((v / 255) ** g) * (1 + (k - 1) * .25))) for v in range(256)]
    return im.point(lut * 3)


class LazyPhoto:
    """R.photo_frames와 같은 켄 번즈 움직임을, 필요한 프레임만 그때 만든다 (긴 장면에서 메모리가 넘치지 않게)"""
    def __init__(self, pth, n, seed):
        im = lift_photo(Image.open(pth).convert("RGB")); r = max(W / im.width, H / im.height) * 1.18
        self.im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS); self.n = n
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)]; self.dx, self.dy = dirs[seed % len(dirs)]; self.zin = seed % 2 == 0
        self.kk = min(self.im.width / W, self.im.height / H)

    def __len__(self): return self.n

    def __getitem__(self, i):
        # 2026-11-21 대표 "사진만으로 움직이니 버벅인다": 끝에서 멈칫하던 이동(1.6배 후 가장자리에 걸림)을 없애고, 부드러운 가감속으로 천천히 한 방향만
        im = self.im; t0 = i / max(1, self.n - 1); t = t0 * t0 * (3 - 2 * t0); z = (1.0 + .06 * t) if self.zin else (1.06 - .06 * t)
        if PHOTO_STILL[0]: t = .5; z = 1.0
        w, h = W * self.kk / z, H * self.kk / z
        cx = im.width / 2 + self.dx * (im.width - w) / 2 * (t - .5) * .9; cy = im.height / 2 + self.dy * (im.height - h) / 2 * (t - .5) * .9
        l = min(max(cx - w / 2, 0), im.width - w); tp = min(max(cy - h / 2, 0), im.height - h)
        return np.asarray(im.resize((W, H), Image.BILINEAR, box=(l, tp, l + w, tp + h)))


# ── 실사 (원고가 지정한 파일만) ──
def media_source(v, n_frames, seed):
    lib = os.path.join(ROOT, "scripts", "blog", "media", "lib"); f = v.get("lib")
    pth = os.path.join(lib, f) if f else None
    if not pth or not os.path.exists(pth): return lambda u: background("dark")
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):   # 2026-11-01: .jpeg 를 영상으로 잘못 보고 ffmpeg -stream_loop 로 사진 한 장을 무한 반복 → 렌더가 240분 제한까지 멈춰 있었다
        frames = LazyPhoto(pth, n_frames, seed)   # 2026-10-23: 긴 장면에서 모든 프레임을 미리 만들면 메모리가 넘친다 → 그때그때 만든다
    else:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", pth], capture_output=True, text=True).stdout.strip() or 0)
        cap = min(n_frames, 240)   # 영상은 최대 8초만 풀어 두고, 더 길면 앞뒤로 왕복 재생
        raw = subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", "0", "-i", pth, "-frames:v", str(cap), "-vf",
                              f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=rgb24", "-f", "rawvideo", "-"], capture_output=True, timeout=180).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3) if raw else np.zeros((1, H, W, 3), np.uint8)
        L_ = len(fr); frames = [fr[(i % (2 * L_ - 1)) if (i % (2 * L_ - 1)) < L_ else (2 * L_ - 2 - i % (2 * L_ - 1))] for i in range(n_frames)] if L_ > 1 else [fr[0]] * n_frames
    dark = v.get("dim", .35)

    def get(u):
        im = Image.fromarray(np.asarray(frames[min(int(u * FPS), len(frames) - 1)])).convert("RGB")
        ov = Image.new("RGB", (W, H), (6, 12, 24)); im = Image.blend(im, ov, dark)
        g = ImageDraw.Draw(im, "RGBA")
        for k in range(14): g.rectangle([0, H - 360 + k * 26, W, H], fill=(6, 12, 24, 12))
        return im
    return get


_CLIPS = []

# ★ r180 (대표 2026-11-19 16:40, 여러 번 반복 지적 — 모든 롱폼·쇼츠 고정 규칙, 렌더러 기본값)
#  ① 코드 효과 화면(흐름도·연표·저울·자료 목록·장 제목·레이더 등 globe_/_fx_/app_/puzzle_ 클립)은 확대·축소·줄어드는 효과 없이 고정
#  ② 코드 화면 여백은 globe/fx_bw.html safeDraw 가 기본으로 맞춘다(좌우 6%, 위 머리글과 간격, 본문은 자막 영역 아래 18% 위에서 끝)
#  ③ 원음·뉴스·인물 이름표: 최소 3초(R180_TAG_MIN), 자막 위쪽에 두어 자막이 나와도 사라지지 않게 (docfx.py lower)
#     뉴스 원음 클립은 화면을 66%로 줄여 위에 두고(NEWS_SCALE), 이름표는 그 아래·자막 위 빈 띠에 — 방송 띠와 겹치지 않게
#  ④ 렌더 뒤 8초 간격 장면 시트로 ①~③ 확인 (qa: scripts/youtube/long/sheet.py)
R180_TAG_MIN = 3.0
CODE_SCREEN_RE = re.compile(r"(^|/)(globe_|app_|puzzle_)|_fx_")


def is_code_screen(pth):
    return bool(CODE_SCREEN_RE.search(os.path.basename(str(pth or ""))))


def clip_source(pth, n_frames, seed, start=0.0):
    """영상 클립을 화면 가득 (2026-11-03): 프레임을 미리 풀어 두지 않고 ffmpeg 파이프에서 순서대로 읽는다 (메모리 절약). 아주 천천히 밀고 들어간다."""
    st = {"p": None, "i": -1, "buf": None}; zin = seed % 2 == 0; dur = max(1, n_frames - 1)
    fixed = is_code_screen(pth)   # r180 ①: 코드 효과 화면은 카메라 확대·축소 없이 고정

    def close():
        if st["p"] is not None:
            try: st["p"].kill(); st["p"].wait(timeout=5)
            except Exception: pass
            st["p"] = None

    def get(u):
        i = int(u * FPS)
        if st["p"] is None and st["i"] < 0:
            # 2026-11-16 대표님: "영상을 두 번 반복하면서 버벅인다 — 반복하지 말고 첫 영상을 천천히 재생" → 반복 재생을 없애고,
            # 클립이 컷보다 짧으면 느리게 늘려(최대 2.5배) 한 번만 재생한다. 그래도 모자라면 마지막 장면에서 멈춘다
            try: cd_ = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", pth], capture_output=True, text=True).stdout.strip() or 0) - float(start)
            except Exception: cd_ = 0
            need_ = n_frames / FPS; slow_ = min(2.5, need_ / cd_) if 0 < cd_ < need_ else 1.0
            pre_ = f"setpts={slow_:.3f}*PTS," if slow_ > 1.001 else ""
            st["p"] = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", pth, "-vf",
                                        f"{pre_}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=rgb24", "-f", "rawvideo", "-"],
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); _CLIPS.append(st["p"])
        while st["p"] is not None and st["i"] < i:
            b = st["p"].stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                close()
                # 2026-11-22 대표 "영상이 끝나고 멈춰 있다 — 모든 영상은 화면 넘어가기 전까지 안 멈추게": 클립이 모자라면 마지막 장면에서 멈추지 않고
                # 처음부터 다시 틀되, 이어지는 0.6초는 직전 장면과 겹쳐 녹이듯 넘긴다(뚝 끊기는 반복 X)
                if st["i"] < n_frames - 2 and st.get("loops", 0) < 6:
                    st["loops"] = st.get("loops", 0) + 1; st["fade"] = (st["buf"], st["i"])
                    st["p"] = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", pth, "-vf",
                                                f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=rgb24", "-f", "rawvideo", "-"],
                                               stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); _CLIPS.append(st["p"])
                    continue
                break
            st["buf"] = b; st["i"] += 1
        if st["i"] >= n_frames - 1: close()
        if st["buf"] is None: return background("dark")
        im = Image.frombuffer("RGB", (W, H), st["buf"])
        if st.get("fade"):
            fb_, fi_ = st["fade"]; k_ = (st["i"] - fi_) / max(1, int(.6 * FPS))
            if k_ < 1 and fb_ is not None: im = Image.blend(Image.frombuffer("RGB", (W, H), fb_), im, max(0.0, k_))
            else: st["fade"] = None
        t = min(1.0, u * FPS / dur); z = 1.0 if (fixed or PHOTO_STILL[0]) else ((1.0 + .04 * t) if zin else (1.04 - .04 * t))   # 2026-11-29 대표: 영상·표 화면도 확대하지 않는다(photo_still)
        if z > 1.0005:
            cw, ch = W / z, H / z; im = im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        return im
    get.close = close
    return get


def hit_bounds(hs, n):
    """컷 n장을 큰 베이스 시각 hs 위에서 나눈다: 경계 n-1개를 hs 중에서 고르게 고른다"""
    k = min(n - 1, len(hs))
    if k <= 0: return []
    if k == len(hs): return list(hs)
    return [hs[int(round((i + 1) * len(hs) / (k + 1))) - 1] if len(hs) > k else hs[i] for i in range(k)]


def cuts_source(v, n_frames, seed):
    """한 장면 안에서 사진·영상을 여러 컷으로 빠르게 넘긴다 (2026-11-03 대표님: 처음 10초는 '돈의 질서'처럼 템포 있게).
    v.cuts = ["a.jpg", "b.mp4", ...] 또는 [{"lib": "a.jpg", "d": 1.4}, ...] — d 를 안 주면 장면 길이를 똑같이 나눈다."""
    cs = [c if isinstance(c, dict) else {"lib": c} for c in v["cuts"]]
    total = n_frames / FPS; fixed = sum(float(c["d"]) for c in cs if c.get("d")); free = [c for c in cs if not c.get("d")]
    each = max(.5, (total - fixed) / len(free)) if free else 0
    edges = []; t = 0.0
    for c in cs:
        d_ = float(c.get("d") or each); edges.append((t, t + d_, c)); t += d_
    if v.get("_lt") and any(c.get("word") for c in cs):   # 낱말 컷: 그 낱말이 든 줄의 시작 + 줄 길이 × (앞 글자 수 / 줄 글자 수)
        def _wt(w):
            for a_, d_, tx in v["_lt"]:
                if w in tx:
                    k_ = tx.index(w); nb = len(tx[:k_].replace(" ", "")); nt = max(1, len(tx.replace(" ", "")))
                    return a_ + d_ * nb / nt - .08
            return None
        ts = [0.0] + [(_wt(c["word"]) if c.get("word") else None) for c in cs[1:]]
        for i in range(1, len(ts)):
            if ts[i] is None: ts[i] = ts[i - 1] + 1.0
        edges = [(ts[i], ts[i + 1] if i + 1 < len(ts) else total, cs[i]) for i in range(len(cs))]
    elif v.get("_lines_at") and len(v["_lines_at"]) >= 1:   # 2026-11-19 v6 대표 "6일 동안 와다다다": 말 한 줄마다 컷이 바뀐다 (줄 수 < 컷 수면 남은 컷은 마지막 줄 뒤)
        la = [0.0] + list(v["_lines_at"][1:len(cs)]); la += [la[-1] + (total - la[-1]) * (k_ + 1) / (len(cs) - len(la) + 1) for k_ in range(len(cs) - len(la))]
        edges = [(la[i], la[i + 1] if i + 1 < len(la) else total, cs[i]) for i in range(len(cs))]
    elif any(c.get("d") for c in cs): pass   # 2026-11-12: 길이를 정해 둔 컷(지구본 등)은 박자 컷 나누기보다 우선
    elif v.get("_hits") is not None:   # 큰 베이스 시각에만 컷 (2026-11-07)
        b_ = hit_bounds(v["_hits"], len(cs)); bd = [0.0] + b_ + [total]
        edges = [(bd[i], bd[i + 1], cs[i]) for i in range(len(bd) - 1)]
    elif v.get("_beat"):   # 박자에 맞춰: 장면 박자 수를 컷 수로 나눠 경계를 박자 위에 둔다
        bt = v["_beat"]; B = max(1, int(round(total / bt))); n = len(cs); bd = [0] + [max(1, int(round(i * B / n))) for i in range(1, n)] + [B]
        edges = [(bd[i] * bt, bd[i + 1] * bt, cs[i]) for i in range(n)]
    # 2026-11-27 대표 "1초도 안 돼서 바뀌는 건 정신없다 — 3초쯤 또는 한 문장마다": 낱말 컷(대표가 짚은 순간)이 아니면 한 컷은 최소 MIN_CUT초. 짧은 컷은 빼고 앞 컷을 늘린다
    MIN_CUT = float(v.get("min_cut", 2.6)); e2 = []
    for a_, b_, c_ in edges:
        if e2 and (b_ - a_) < MIN_CUT and not c_.get("word"):
            pa, pb, pc = e2[-1]; e2[-1] = (pa, b_, pc); continue
        e2.append((a_, b_, c_))
    edges = e2
    st = {"j": -1, "src": None, "a": 0.0}

    def get(u):
        im = _cut_get(u)
        if v.get("news_scale"):   # 2026-11-21 r180 ③ 구현: 뉴스 원음은 66%로 줄여 위에(y 84~797) — 방송 띠·이름표(NEWS_TAG_Y 800)·자막이 겹치지 않게. 바깥은 같은 화면을 흐리고 어둡게
            if v.get("crop_x"):   # 세로(9:16) 원본이 가로 화면 가운데 끼어 있는 클립: 그 띠만 잘라 화면 높이에 맞춰 크게 (2026-11-21 L261121e 폴 튜더 존스 2027 원음)
                a_, b_ = v["crop_x"]; im = im.crop((int(W * a_), 0, int(W * b_), H))
                ch = int(H * .66); cw = int(im.width * ch / im.height)
                bg_ = im.resize((16, 9), Image.BILINEAR).resize((W, H), Image.BILINEAR); bg_ = Image.blend(bg_, Image.new("RGB", (W, H), (6, 12, 24)), .78)
                bg_.paste(im.resize((cw, ch), Image.BILINEAR), ((W - cw) // 2, int(84 * H / 1080))); im = bg_
                return im
            k_ = float(v["news_scale"]); cw, ch = int(W * k_), int(H * k_)
            bg_ = im.resize((W // 10, H // 10), Image.BILINEAR).resize((W, H), Image.BILINEAR)
            bg_ = Image.blend(bg_, Image.new("RGB", (W, H), (6, 12, 24)), .78)
            bg_.paste(im.resize((cw, ch), Image.BILINEAR), ((W - cw) // 2, int(84 * H / 1080))); im = bg_
        if v.get("_pulse"):   # 2026-11-07 대표님: 박자마다 사진이 살짝 '쿵' 하고 다가온다 (박자에 맞춘 훅 전용)
            ph = u % v["_pulse"]; z = 1 + .035 * math.exp(-ph / .11)
            if z > 1.002:
                cw, ch = int(W / z), int(H / z); x0, y0 = (W - cw) // 2, (H - ch) // 2
                im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
        if v.get("_beat") and v.get("_hits", 0) is not None and st["j"] > 0 and u - st["a"] < .1:   # 컷 순간 아주 짧게 밝아진다 (레퍼런스 도입부처럼)
            im = Image.blend(im, Image.new("RGB", (W, H), (255, 248, 236)), .32 * (1 - (u - st["a"]) / .1))
        return im

    def _cut_get(u):
        j = next((k for k, (a, b, _) in enumerate(edges) if u < b), len(edges) - 1)
        if j != st["j"]:
            if st["src"] is not None and hasattr(st["src"], "close"): st["src"].close()
            a, b, c = edges[j]; nf = int(round(((max(b, total) - a) if j == len(edges) - 1 else (b - a)) * FPS)) + 2
            st["src"] = full_source({"lib": c["lib"], "wash": c.get("wash", "none"), "start": c.get("start", 0), "crop": c.get("crop"), "still": c.get("still")}, nf, seed * 7 + j); st["j"] = j; st["a"] = a   # start: 원음 영상 컷을 더빙과 같은 지점부터 (2026-11-20)
        return st["src"](max(0.0, u - st["a"]))
    return get


DOC_OVERLAY = False; DOCFX = None


def NBK_eio(t):
    t = clamp(t); return t * t * (3 - 2 * t)


def chapter_source(text, sub, num, n_frames):
    """장 전환 화면 = 시네마틱 타이틀 카드 (2026-11-05 대표님 제1 원칙 96 ③: 펀치 구멍·노트 줄 없이
    남색 바탕 + 얇은 금색 선 + PART 번호 + 장 제목만). 가운데 정렬: 금색 가는 선이 양옆으로 열리고 → PART 번호(자간 넓게) →
    명조 제목이 한 글자씩 떠오름 → 아래 금색 가는 선. sub(기간)는 화면에 쓰지 않는다."""
    from notebook import font as NF
    BGN = (13, 24, 44); GLD = (214, 178, 106)
    base = Image.new("RGB", (W, H), BGN); d = ImageDraw.Draw(base, "RGBA")
    for r_ in range(0, 700, 25): d.ellipse([W / 2 - 1100 + r_, H / 2 - 640 + r_ * .6, W / 2 + 1100 - r_, H / 2 + 640 - r_ * .6], fill=(34, 52, 88, 5))   # 가운데만 은은하게
    rng_ = np.random.default_rng(5); a_ = np.asarray(base).astype(np.int16) + rng_.normal(0, 3, (H, W))[..., None].astype(np.int16)
    base = Image.fromarray(np.clip(a_, 0, 255).astype(np.uint8))
    ft = NF("myeongjo", 132)
    while ft.size > 70 and ImageDraw.Draw(base).textlength(text, font=ft) > W - 360: ft = NF("myeongjo", ft.size - 6)
    lab = "  ".join(f"PART {num:02d}"); fl = NF("mont", 30)
    tw = ImageDraw.Draw(base).textlength(text, font=ft); lw = ImageDraw.Draw(base).textlength(lab, font=fl)
    cx, ly, ty = W / 2, 400, 560
    dur = max(.1, n_frames / FPS)

    def get(u):
        im = base.copy(); d = ImageDraw.Draw(im, "RGBA")
        p0 = NBK_eio((u - .05) / .6)   # 위 금선: PART 양옆으로 열린다
        if p0 > 0:
            g = 26; L_ = 150 * p0
            d.rectangle([cx - lw / 2 - g - L_, ly - 11, cx - lw / 2 - g, ly - 10], fill=(*GLD, int(230 * p0)))
            d.rectangle([cx + lw / 2 + g, ly - 11, cx + lw / 2 + g + L_, ly - 10], fill=(*GLD, int(230 * p0)))
        a0 = NBK_eio((u - .15) / .45)
        if a0 > 0: d.text((cx, ly + 6 * (1 - a0)), lab, font=fl, fill=(*GLD, int(255 * a0)), anchor="mm")
        x = cx - tw / 2; chars = list(text); nn = max(1, len([c for c in chars if c != " "])); step = min(.07, 1.0 / nn); kq = 0
        for ch in chars:
            cw = d.textlength(ch, font=ft)
            if ch == " ": x += cw; continue
            p_ = NBK_eio((u - .4 - kq * step) / .5); kq += 1
            if p_ > 0:
                g = Image.new("L", (int(cw) + 40, ft.size + 60), 0); ImageDraw.Draw(g).text((20, 30), ch, font=ft, fill=255, anchor="la")
                bl = 6 * (1 - p_)
                if bl > .3: g = g.filter(ImageFilter.GaussianBlur(bl))
                im.paste((245, 241, 232), (int(x - 20), int(ty - ft.size * .62 - 30 + 14 * (1 - p_))), g.point(lambda v, a=p_: int(v * a)))
            x += cw
        t1 = .4 + nn * step + .3
        q = NBK_eio((u - t1) / .55)   # 아래 금선: 가운데에서 양옆으로
        if q > 0:
            hw = 90 * q; d.rectangle([cx - hw, ty + ft.size * .62 + 34, cx + hw, ty + ft.size * .62 + 35], fill=(*GLD, 235))
        return im
    return get


IDENT_LOGO = 95; DOCK_T = .9; DOCK_S = .39; _DOCK = {}


_TOP_G = [None]
def top_shade(im):
    """윗부분(목차·로고 줄)이 밝거나 복잡하면 위→아래로 옅은 검은 그라데이션을 깐다"""
    a = np.asarray(im.convert("L").crop((0, 0, im.width, 120)), dtype=np.float32)
    if np.percentile(a, 80) < 125 and a.std() < 48: return
    if _TOP_G[0] is None:
        g = Image.new("L", (1, 190)); g.putdata([int(170 * (1 - y / 190) ** 1.5) for y in range(190)])
        _TOP_G[0] = Image.merge("RGBA", [Image.new("L", (im.width, 190), 0)] * 3 + [g.resize((im.width, 190))])
    base = im if im.mode == "RGBA" else None
    if base is not None: im.alpha_composite(_TOP_G[0], (0, 0))
    else: im.paste(_TOP_G[0], (0, 0), _TOP_G[0])



def dock_logo(im, p, a=1.0):
    """2026-11-04 18:45 대표님: 인트로 로고가 자연스럽게 오른쪽 위로 옮겨 가 고정된다.
    p: 0 = 인트로 가운데 자리, 1 = 오른쪽 위 고정 자리. 고정 뒤에는 뒤 배경 밝기에 따라 흰 글씨/남색 글씨를 고른다"""
    from brand import logo_image
    if not _DOCK:
        for th in ("dark", "light"):
            L = logo_image(IDENT_LOGO, th, shadow=False, line=False)[0]
            sm = L.resize((int(L.width * DOCK_S), int(L.height * DOCK_S)), Image.LANCZOS)
            m = Image.new("L", (sm.width + 24, sm.height + 24), 0); m.paste(sm.getchannel("A"), (12, 12)); m = m.filter(ImageFilter.GaussianBlur(5)).point(lambda q: int(q * .5))
            _DOCK[th] = (L, sm, m)
    L, sm, sh = _DOCK["dark"]
    x0, y0 = W / 2 - L.width / 2, H / 2 + 110 - 40 - L.height
    x1, y1 = W - 34 - sm.width, 34   # 2026-11-09 대표님: 오른쪽 여백이 넓다 → 58→34
    if p < 1:
        e = NBK_eio(p); s_ = 1 + (DOCK_S - 1) * e
        Z = L.resize((max(1, int(L.width * s_)), max(1, int(L.height * s_))), Image.LANCZOS)
        if a < 1: Z.putalpha(Z.getchannel("A").point(lambda q: int(q * a)))
        im.paste(Z, (int(x0 + (x1 - x0) * e), int(y0 + (y1 - y0) * e)), Z); return
    box = im.crop((int(x1), int(y1), int(x1 + sm.width), int(y1 + sm.height))).convert("L")
    # 2026-11-09 대표님: 로고 살짝 크게(.34→.39). 밝은 배경에서 남색 Value + 아이보리 Note의 Note가 묻혔다 → 항상 밝은 글씨 로고 + 배경 밝기만큼 뒤를 부드럽게 어둡게
    lum = float(np.asarray(box).mean()); _, sm, sh = _DOCK["dark"]
    dim = min(1.0, .5 + max(0.0, lum - 90) / 90)
    k_ = sh.point(lambda q: int(min(255, q * 2 * dim * a))); im.paste((0, 0, 0), (int(x1) - 12, int(y1) - 12), k_)
    Z = sm if a >= 1 else sm.copy()
    if a < 1: Z.putalpha(sm.getchannel("A").point(lambda q: int(q * a)))
    im.paste(Z, (int(x1), int(y1)), Z)


def ident_source(n_frames):
    """밸류노트 인트로 2.6초 (2026-11-03 대표님 "밸류노트 인트로, 영화 오프닝같이 시네마틱하게")
    남색 어둠 → 가운데 금빛 점 → 금선이 좌우로 그어짐 → 로고가 떠오름 → (렌더러가) 극장 비율 띠가 열리며 노트로 넘어간다."""
    from brand import logo_image
    lg = logo_image(IDENT_LOGO, "dark", shadow=False, line=False)[0]   # 금선은 인트로가 직접 긋는다 · 2026-11-03 대표님: 로고 아주 살짝 크게(118→128) · 2026-11-04 16:10 대표님: 좀 커 보여 약 85%로(128→109) · 18:45 조금만 더 작게(109→95)
    BG = (7, 15, 30); GOLDC = (226, 192, 120); dur = max(.1, n_frames / FPS); kk = max(1.0, (dur - .5) / 2.0)   # 길이가 늘면 점·선·로고도 그만큼 천천히

    def get(u):
        im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im, "RGBA")
        for r_ in range(0, 600, 30): d.ellipse([W / 2 - 900 + r_, H / 2 - 520 + r_ * .58, W / 2 + 900 - r_, H / 2 + 520 - r_ * .58], fill=(30, 50, 86, 6))   # 가운데만 은은하게 밝게
        cy = H / 2 + 110
        p_dot = clamp(u / (.25 * kk)); p_line = NBK_eio((u - .2 * kk) / (.65 * kk)); p_logo = NBK_eio((u - .7 * kk) / (.8 * kk))
        if p_line <= 0 and p_dot > 0:
            rr = 5 * p_dot; d.ellipse([W / 2 - rr * 3, cy - rr * 3, W / 2 + rr * 3, cy + rr * 3], fill=(*GOLDC, int(40 * p_dot))); d.ellipse([W / 2 - rr, cy - rr, W / 2 + rr, cy + rr], fill=(*GOLDC, 255))
        fo = 1 - NBK_eio((u - (dur - DOCK_T)) / .45)   # 로고가 오른쪽 위로 떠날 때 금선은 사라진다
        if p_line > 0 and fo > 0:
            hw = 280 * p_line; d.rectangle([W / 2 - hw, cy - 1.5, W / 2 + hw, cy + 1.5], fill=(*GOLDC, int(255 * fo)))
            gl = max(0.0, 1 - abs(p_line - .5) * 2); d.rectangle([W / 2 - hw, cy - 6, W / 2 + hw, cy + 6], fill=(*GOLDC, int(28 * gl)))
        if p_logo > 0 and u < dur - DOCK_T:   # 마지막 DOCK_T초는 렌더러가 로고를 오른쪽 위로 옮긴다 (dock_logo)
            sc_ = .94 + .06 * p_logo; L = lg.resize((int(lg.width * sc_), int(lg.height * sc_)), Image.LANCZOS)
            L.putalpha(L.getchannel("A").point(lambda q: int(q * p_logo)))
            im.paste(L, (int(W / 2 - L.width / 2), int(cy - 40 - L.height + 18 * (1 - p_logo))), L)
        if IDENT_FX[0]: im = ident_fx(im, u, dur, kk, cy, lg)
        if u > dur - .5:   # 끝: 살짝 밝아지며 노트로 넘어갈 준비
            im = Image.blend(im, Image.new("RGB", (W, H), (243, 236, 221)), .55 * NBK_eio((u - (dur - .5)) / .5))
        return im
    return get


D2 = [False]   # 2026-11-16 대표님 디자인 v2 (vn2.py)
IDENT_FX = [False]   # spec hook.ident_fx — 2026-11-07 대표님: 밸류노트 로고 전환도 화려하게
_SPARK = np.random.default_rng(11).random((46, 4))


def ident_fx(im, u, dur, kk, cy, lg):
    """로고 인트로 강조: ① 들어오는 순간 흰 섬광 ② 금선이 그어질 때 퍼지는 빛 고리 ③ 금빛 불티가 떠오름
    ④ 로고가 다 뜨면 빛줄기가 로고를 한 번 훑고 지나감 ⑤ 화면 전체가 아주 천천히 다가감"""
    GOLDC = (226, 192, 120)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    t_ring = u - .2 * kk   # ② 빛 고리 두 겹
    for lag, a0 in ((0, 210), (.12, 130)):
        q = (t_ring - lag) / .75
        if 0 < q < 1:
            r = 60 + 900 * NBK_eio(q); a = int(a0 * (1 - q) ** 1.5)
            for wd, aa in ((14, a // 4), (5, a)): d.ellipse([W / 2 - r, cy - r * .62, W / 2 + r, cy + r * .62], outline=(*GOLDC, aa), width=wd)
    for x0, y0, sp, ph in _SPARK:   # ③ 불티
        age = u - .3 * kk - ph * .6
        if age <= 0: continue
        x = W / 2 + (x0 - .5) * 1300 + math.sin(age * 2 + ph * 9) * 18; y = cy + 60 - age * (90 + 160 * sp) - y0 * 120
        a = int(200 * min(1, age / .25) * max(0, 1 - age / 2.2) * (.55 + .45 * math.sin(age * 14 + ph * 20)))
        if a > 4: rr = 2.5 + 4 * sp; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 226, 160, a))
    im = Image.alpha_composite(im.convert("RGBA"), lay)
    q = (u - 1.15 * kk) / .5   # ④ 로고 빛줄기 (로고가 떠 있는 동안만)
    if 0 < q < 1 and u < dur - DOCK_T:
        sc_ = 1.0; L = lg; lx, ly = int(W / 2 - L.width / 2), int(cy - 40 - L.height)
        band = Image.new("L", L.size, 0); bd = ImageDraw.Draw(band); bx = -L.height + (L.width + 2 * L.height) * q
        bd.polygon([(bx, 0), (bx + 70, 0), (bx + 70 - L.height, L.height), (bx - L.height, L.height)], fill=200)
        from PIL import ImageChops, ImageFilter
        m = ImageChops.multiply(band.filter(ImageFilter.GaussianBlur(10)), L.getchannel("A"))
        im.paste(Image.new("RGBA", L.size, (255, 248, 230, 255)), (lx, ly), m)
    im = im.convert("RGB")
    if u < .2:   # ① 섬광
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 246, 225)), .85 * (1 - u / .2) ** 2)
    z = 1 + .045 * NBK_eio(u / max(.5, dur))   # ⑤
    if z > 1.001:
        cw, ch = int(W / z), int(H / z); x0, y0 = (W - cw) // 2, (H - ch) // 2
        im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
    return im


_DARK_END2 = None
def dark_end_bg2():
    """2026-11-17 대표님: 아우트로를 새 톤으로 — 흐리고 어둡게 낮춘 뉴욕 + 왼쪽(글씨 쪽) 더 어둡게"""
    global _DARK_END2
    if _DARK_END2 is not None: return _DARK_END2.copy()
    p = os.path.join(ROOT, "scripts", "blog", "media", "lib", "il_L261107m_manhattan_sunrise.jpeg")
    bg = Image.open(p).convert("RGB"); s_ = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * s_) + 1, int(bg.height * s_) + 1)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(18))
    bg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(.6)).enhance(.5)   # 2026-11-23 대표 "아웃트로 잘 안 보여" — .32 → .5
    a = np.asarray(bg).astype(np.float32); xs = np.arange(W); m = np.clip((1100 - xs) / 1100, 0, 1) * .45; a *= (1 - m)[None, :, None]
    im_ = Image.fromarray(a.astype(np.uint8))
    import vn2 as _v2; lg = _v2.logo_layer(44, 3); im_.paste(lg, (110, 196), lg)   # 2026-11-17 대표님: '기업을 이해하면' 위에 로고도 같이
    _DARK_END2 = im_; return _DARK_END2.copy()


def end_slogan(img, sl, u):
    """끝 화면 왼쪽: 로고 아래 슬로건 세 줄이 차례로 떠오른다. 오른쪽 절반은 유튜브 종료 화면(구독·다음 영상) 자리라 비워 둔다"""
    import vn2 as _v2
    d = ImageDraw.Draw(img, "RGBA"); x = 112; ys = (300, 372, 488); sizes = (40, 66, 46); ws = ("SemiBold", "Heavy", "Bold")
    cols = ((200, 200, 205), IVORY, IVORY)
    for i, t in enumerate(sl[:3]):
        a = _v2.eout((u - .25 - .35 * i) / .5)
        if a <= 0: continue
        f = _v2.SUIT(ws[i], sizes[i]); y = ys[i] + int(18 * (1 - a))
        d.text((x + 2, y + 3), t, font=f, fill=(0, 0, 0, int(140 * a)))
        d.text((x, y), t, font=f, fill=(*cols[i], int(255 * a)))
        if i == 2:   # 핑크 밑줄이 왼쪽에서 그어진다
            e = _v2.eout((u - 1.3) / .6); tw = d.textlength(t, font=f)
            if e > 0: d.rectangle([x, y + sizes[i] + 14, x + tw * e, y + sizes[i] + 20], fill=(*RED, int(255 * a)))


_DARK_END = None
def dark_end_bg():
    """2026-11-10 대표님: 끝 화면 = 새 채널 배너 톤 (네이비 + 옅은 캔들 + 금색 상승선)"""
    global _DARK_END
    if _DARK_END is not None: return _DARK_END.copy()
    img = background("dark").convert("RGB"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); rng = np.random.default_rng(11)
    pts = []
    for x in range(0, W + 1, 12):
        t = x / W; pts.append((x, 1010 - 150 * (t ** 1.6) - 26 * math.sin(t * 7)))
    for x in range(24, W, 44):
        y = 1010 - 150 * ((x / W) ** 1.6) - 26 * math.sin(x / W * 7) + 34; h = float(rng.uniform(14, 44)); w_ = float(rng.uniform(16, 44))
        d.line([(x, y - h / 2 - w_ * .5), (x, y + h / 2 + w_ * .5)], fill=(200, 208, 222, 54), width=2); d.rounded_rectangle([x - 7, y - h / 2, x + 7, y + h / 2], 3, fill=(210, 216, 228, 58))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow); g.line(pts, fill=(236, 217, 180, 150), width=8)
    ov.alpha_composite(glow.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(ov); d.line(pts, fill=(236, 217, 180, 230), width=3)
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"); _DARK_END = img
    return img.copy()


def full_source(v, n_frames, seed):
    """2026-11-01 A안: 일러스트를 화면 전체에 깔고 천천히 켄 번즈. 노트 필기 쪽(v.wash: left|right|none)은 아이보리로 살짝 덮어 글씨가 읽히게.
    (속도: 원본은 한 번만 키워 두고, 프레임마다 BILINEAR 한 번 + C 합성만 — 2026-11-01 첫 렌더가 150분 제한에 걸려 고침)"""
    lib = os.path.join(ROOT, "scripts", "blog", "media", "lib")
    if v.get("ident"):
        if D2[0]:
            import vn2
            bg = clip_source(os.path.join(lib, v.get("ident_bg", "vnewyork_30544.mp4")), n_frames + 2, 1)
            return vn2.intro_source(bg, n_frames, FPS)
        return ident_source(n_frames)   # 2026-11-03 대표님: 훅 뒤 2~3초 밸류노트 인트로
    if v.get("panel") and v.get("cuts"):   # 2026-11-20 12:22 대표: 밸류노트 앱 소개 화면이 너무 크다 → 화면 절반 크기 + 옆에 글
        return panel_source(cuts_source(v, n_frames, seed), v["panel"])
    if v.get("cuts"): return cuts_source(v, n_frames, seed)   # 2026-11-03 대표님: '돈의 질서'처럼 외부 사진·영상을 빠른 템포로
    pth = os.path.join(lib, v.get("lib", ""))
    if not v.get("lib") or not os.path.exists(pth): return lambda u: background("light")
    if pth.lower().endswith((".mp4", ".mov", ".webm")): return clip_source(pth, n_frames, seed, start=float(v.get("start") or 0))
    src = Image.open(pth).convert("RGB")
    if v.get("crop"):   # 2026-11-27 대표 "한 사진 5초 넘게 금지": 같은 사진의 다른 부분을 당겨 찍은 컷(cx, cy, 배율)
        cx_, cy_, z_ = v["crop"]; cw_, ch_ = src.width / z_, src.height / z_
        x0_ = min(max(0, src.width * cx_ - cw_ / 2), src.width - cw_); y0_ = min(max(0, src.height * cy_ - ch_ / 2), src.height - ch_)
        src = src.crop((int(x0_), int(y0_), int(x0_ + cw_), int(y0_ + ch_)))
    r = max(W / src.width, H / src.height) * 1.1
    big = src.resize((int(src.width * r), int(src.height * r)), Image.LANCZOS); bw, bh = big.size
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)]; dx, dy = dirs[seed % len(dirs)]; zin = seed % 2 == 0
    side = v.get("wash", "left"); amt = float(v.get("wash_amt", .72)); ov = None
    if side in ("left", "right"):
        xs = np.linspace(0, 1, W, dtype=np.float32); xs = xs if side == "left" else xs[::-1]
        a = (np.clip((.62 - xs) / .62, 0, 1) ** 1.4 * amt * 255).astype(np.uint8)
        arr = np.zeros((H, W, 4), np.uint8); arr[..., 0], arr[..., 1], arr[..., 2] = 244, 237, 222; arr[..., 3] = a[None, :]
        ov = Image.fromarray(arr, "RGBA")
    dur = max(1, n_frames - 1)

    def get(u):
        t = min(1.0, u * FPS / dur); t = t * t * (3 - 2 * t); z = (1.0 + .06 * t) if zin else (1.06 - .06 * t)   # 2026-11-21: 부드러운 가감속
        if PHOTO_STILL[0]: t = .5; z = 1.0   # 2026-11-29 대표: 사진을 줌인하지 말고 가만히
        if v.get("still"): t = .5; z = 1.0   # 2026-12-10 대표 "코드는 가만히 있고 화면이 움직이면 이상하다": 선 효과를 얹는 사진은 고정
        # 2026-11-04 금 편: 16:9보다 넓은/좁은 사진에서 자를 칸이 사진 밖으로 나가 렌더가 멈춰, 짧은 변 기준으로 맞추고 안쪽으로 묶음
        sc = min(bw / W, bh / H) / (1.1 * z); cw = W * sc; ch = H * sc
        cx = (bw - cw) / 2 + dx * (bw - cw) / 2 * (t - .5); cy = (bh - ch) / 2 + dy * (bh - ch) / 2 * (t - .5)
        cx = min(max(0.0, cx), bw - cw); cy = min(max(0.0, cy), bh - ch)
        im = big.resize((W, H), Image.BILINEAR, box=(cx, cy, cx + cw, cy + ch))
        if ov is not None: im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        return im
    return get


def panel_source(get, P):
    """2026-11-20 대표: 앱 화면은 절반 크기(오른쪽) + 왼쪽에 제목·요점 글. 배경은 같은 화면을 흐리고 어둡게."""
    from PIL import ImageEnhance
    title = P.get("title", ""); rows = P.get("rows", []); ACC = (255, 77, 109)
    pw = int(W * .5); ph = int(pw * H / W); x0 = W - pw - 80; y0 = (H - ph) // 2 - 40
    mask = Image.new("L", (pw, ph), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], 22, fill=255)
    shadow = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(shadow).rounded_rectangle([40, 48, pw + 40, ph + 48], 26, fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    ft = F("ExtraBold", 58); fr = F("Bold", 42); tw = x0 - 110 - 60

    def wrap(t, f):
        out = []; cur = ""
        for w_ in t.split(" "):
            nx = (cur + " " + w_).strip()
            if AD(Image.new("RGB", (4, 4))).textlength(nx, font=f) <= tw or not cur: cur = nx
            else: out.append(cur); cur = w_
        return out + ([cur] if cur else [])

    full_bg = bool(P.get("full_bg"))   # 2026-11-22 대표: 오른쪽 절반에 앱 화면 두 개(미리 합성한 영상) — 그대로 깔고 왼쪽에 글만

    def g(u):
        f_ = get(u).convert("RGB")
        if full_bg:
            bg = f_.convert("RGBA")
        else:
            bg = ImageEnhance.Brightness(f_.resize((W // 10, H // 10)).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BILINEAR)).enhance(.22).convert("RGBA")
            bg.alpha_composite(shadow, (x0 - 40, y0 - 40))
            bg.paste(f_.resize((pw, ph), Image.BILINEAR), (x0, y0), mask)
        d = AD(bg); y = 250
        a0 = clamp(u / .4)
        for ln in wrap(title, ft):
            d.text((110, y), ln, font=ft, fill=(255, 255, 255, int(255 * a0))); y += 76
        d.rectangle([110, y + 6, 190, y + 12], fill=(*ACC, int(255 * a0))); y += 48
        for j, r in enumerate(rows):
            a = clamp((u - .5 - .55 * j) / .35)
            if a <= 0: continue
            d.ellipse([112, y + 18, 128, y + 34], fill=(*ACC, int(255 * a)))
            for ln in wrap(r, fr):
                d.text((150, y), ln, font=fr, fill=(236, 236, 240, int(255 * a))); y += 56
            y += 22
        return bg.convert("RGB")
    return g


def chrome2(img, theme, chapter, src, asof, frac, logo_dark, logo_light):
    d = AD(img); t = TH[theme]
    paste_logo(img, 60, 40, 36, "light" if theme == "light" else "dark")   # 2026-10-23 확정 로고 (scripts/brand.py)
    d = AD(img)
    d.rectangle([0, 0, W, 6], fill=(220, 220, 214) if theme == "light" else (20, 36, 62)); d.rectangle([0, 0, int(W * frac), 6], fill=GOLD)
    if chapter:
        f = F("SemiBold", 28); tw = d.textlength(chapter, font=f)
        d.rounded_rectangle([W - 72 - tw - 36, 46, W - 72, 94], 24, outline=A(t["acc"], 1), width=2)
        d.text((W - 72 - tw - 18, 54), chapter, font=f, fill=A(t["ink"], .85))
    foot = " · ".join([x for x in [src, (f"데이터 {asof} 기준" if asof else "")] if x])
    if foot: d.text((60, H - 46), foot, font=F("Medium", 22), fill=A(t["muted"], 1))


# 2026-11-17 23:03 대표: "~계산하실 수 있을 / 겁니다."처럼 꽉 채워 끊고 꼬리만 남기면 어색하다 → 모든 롱폼 자막은
# 말이 끝나는 자리(~지, ~고, ~면, ~서, 쉼표…)에서, 줄 길이가 비슷하게 끊는다. "수 / 있을 / 겁니다"처럼 뒤에 붙어야 하는 말 앞에선 끊지 않는다.
_SUB_OK = re.compile(r"([,.?!]|지|고|며|면|서|데|니까|지만|도록|려면|듯|요|죠|다)[\"'”’)]*$")   # 말이 끝나는 자리 (가장 좋음)
_SUB_PT = re.compile(r"(는|은|을|를|이|가|에|에서|으로|로|도|만)[\"'”’)]*$")   # 조사 뒤 (그다음)
_SUB_GLUE = re.compile(r"^(못|않|말고|마세요|수|것|겁니다|거|건|게|때|뿐|만큼|중|등|및|더|되|있|없|하|해|합니다|했습니다|입니다|이다|있습니다|없습니다|됩니다|봅니다)")
_SUB_DET = {"이", "그", "저", "이런", "그런", "저런", "내", "제", "약", "총", "단", "각", "몇", "두", "세", "네", "한", "첫", "새", "모든", "어느", "무슨", "같은", "바로", "더", "가장"}


def _balanced(d, p, f, maxw):
    """한 마디(쉼표·마침표 사이)를 줄 수가 같으면서 길이가 고른 줄들로 나눈다"""
    ws = p.split()
    if len(ws) < 2 or d.textlength(p, font=f) <= maxw: return [p]
    n = max(2, len(wrap(d, p, f, maxw)))
    tl = lambda a, b: d.textlength(" ".join(ws[a:b]), font=f)
    target = d.textlength(p, font=f) / n
    from functools import lru_cache

    @lru_cache(None)
    def best(i, k):   # ws[i:] 를 k 줄로
        if k == 1:
            w = tl(i, len(ws)); return (0 if w <= maxw else 1e12) + (w - target) ** 2 / 5e3 + (400 if w < maxw * .3 else 0), (len(ws),)   # 짧은 꼬리 줄은 크게 감점
        r = (1e18, ())
        for j in range(i + 1, len(ws) - k + 2):
            w = tl(i, j)
            if w > maxw: break
            c = (w - target) ** 2 / 5e3
            if re.search(r"[,.?!][\"'”’)]*$", ws[j - 1]): pass        # 쉼표 뒤가 가장 좋은 자리
            elif _SUB_OK.search(ws[j - 1]): c += 60                # ~지·~고·~면 등 말이 끝나는 자리
            else: c += 250 if _SUB_PT.search(ws[j - 1]) else 600   # 조사 뒤는 차선, 그 외는 말이 덜 끝난 자리
            if _SUB_GLUE.match(ws[j]): c += 900                  # '수 / 있을 / 겁니다' 같은 꼬리 앞
            if ws[j - 1] in _SUB_DET: c += 900                    # '이 / 회사'처럼 꾸미는 말 뒤
            if j - i < 2: c += 300                               # 한 단어짜리 줄
            sc, br = best(j, k - 1)
            if c + sc < r[0]: r = (c + sc, (j,) + br)
        return r
    cost, br = best(0, n)
    c2, b2 = best(0, n + 1) if len(ws) > n else (1e18, ())
    if c2 + 150 < cost: cost, br = c2, b2   # 한 줄 더 쓰는 게 훨씬 자연스러우면 그쪽으로
    if cost >= 1e12: return wrap(d, p, f, maxw)
    out, a = [], 0
    for b in br: out.append(" ".join(ws[a:b])); a = b
    return out


def sub_pages(d, text, f, maxw=1480):
    """자막을 한 줄짜리 묶음으로: 쉼표·마침표에서 먼저 끊고, 그래도 길면 단어 단위로 (2026-10-22 운영자: 한 줄씩)"""
    # 2026-12-05 대표: 원음 자막은 쪽이 넘어가도 쪽마다 따옴표를 맞추고, 두 사람 대화면 이름표를 쪽마다 붙인다
    #   (예전엔 “앞쪽 / 뒷쪽” 처럼 한쪽에만 따옴표가 붙고, '쿠퍼:' 만 따로 한 쪽으로 깜빡였다)
    m = re.match(r"^((?:[^\s“”:]{1,12}\s?)?[^\s“”:]{1,12}:\s*)?“(.*)”$", text.strip())
    if m and "“" not in m.group(2):
        pre = m.group(1) or ""
        inner = _sub_pages_plain(d, m.group(2), f, maxw - d.textlength(pre + "“”", font=f))
        return [pre + "“" + pg + "”" for pg in inner]
    return _sub_pages_plain(d, text, f, maxw)


def _sub_pages_plain(d, text, f, maxw=1480):
    parts = [p.strip() for p in re.split(r"(?<=[.?!])\s+", text) if p.strip()]   # 2026-11-17: 쉼표는 _balanced 가 끊기 좋은 자리로 고른다 (쉼표마다 끊으면 "7곳입니다." 같은 꼬리가 남음)
    # 2026-10-25 운영자: "~입니다. 답은," 처럼 다음 문장 머리가 앞 줄 끝에 붙으면 안 된다 → 문장 끝(. ? !)을 넘어서는 절대 합치지 않는다
    end = lambda l: bool(re.search(r"[.?!][\"'”’)]*$", l))
    out = []
    for p in parts:
        for l in _balanced(d, p, f, maxw):
            if out and len(l) < 9 and not end(out[-1]) and d.textlength(out[-1] + " " + l, font=f) <= maxw: out[-1] += " " + l
            else: out.append(l)
    i = 0
    while i < len(out) - 1:  # 너무 짧은 줄은 다음 줄과 합친다 (한 줄에 들어가고, 문장 끝이 아닐 때만)
        if len(out[i]) < 9 and not end(out[i]) and d.textlength(out[i] + " " + out[i + 1], font=f) <= maxw: out[i] += " " + out.pop(i + 1)
        else: i += 1
    return out


NOSUB = set()


def subtitle2(img, text, u_in, dur, y=None):
    """아래 자막: 어두운 띠 위 흰 글씨, 한 번에 한 줄. 말하는 길이에 맞춰 다음 줄로 넘어간다"""
    if not text: return
    if text in NOSUB: return   # (D2 아닌 경로) 2026-12-10 대표 "자막이랑 같은 문구를 위에서 반복하는 게 싫다": 한 문장 카드(card)로 보여 주는 줄은 자막을 끈다
    d = AD(img); f = F("Bold", 44); pages = sub_pages(d, text, f)
    tot = sum(len(p) for p in pages); acc = 0; pi = 0; start = 0.0
    for pi, pg in enumerate(pages):
        if u_in < dur * (acc + len(pg)) / tot or pi == len(pages) - 1: start = dur * acc / tot; break
        acc += len(pg)
    l = pages[pi]; a = clamp((u_in - start) / .12) if pi else clamp(u_in / .15 + .3)
    tw = d.textlength(l, font=f); x = (W - tw) / 2; y = H - 160 if y is None else y   # 2026-10-23 운영자: 자막을 살짝 위로
    d.rounded_rectangle([x - 20, y - 8, x + tw + 20, y + 56], 12, fill=(8, 14, 26, int(205 * a)))
    d.text((x, y), l, font=f, fill=(255, 255, 255, int(255 * a)))
    for m in re.finditer(r"[+\-−]?\d[\d,.]*(?:\s?(?:조|억|만|천))*(?:\s?\d[\d,]*\s?(?:억|만|천))*\s?(?:원|%p|%|배|점|년|분기|곳|개)?", l):
        tx = x + d.textlength(l[:m.start()], font=f); d.text((tx, y), m.group().rstrip(), font=f, fill=(*GOLD_L, int(255 * a)))


def sub_v2(img, text, u_in, dur, left=False, hi=False, box=False):
    """v2 자막: 띠 없이 그림자만. 인물이 말하는 장면(더빙)은 이름표 아래 왼쪽 정렬"""
    import vn2
    if not text: return
    d = AD(img); f = vn2.SUIT("Bold", 52); pages = sub_pages(d, text, f, maxw=1500 if not left else 1450)
    tot = sum(len(p) for p in pages); acc = 0; pi = 0; start = 0.0
    for pi, pg in enumerate(pages):
        if u_in < dur * (acc + len(pg)) / tot or pi == len(pages) - 1: start = dur * acc / tot; break
        acc += len(pg)
    a = clamp((u_in - start) / .12) if pi else clamp(u_in / .15 + .3)
    if hi:   # 2026-11-19 대표(v4.1): 원음·뉴스 화면은 자막을 뉴스 하단 띠 위(화면 높이 약 70%)로 올리고 반투명 검정 바탕
        vn2.subtitle_line(img, pages[pi], a, y=int(H * .70) - 80, bg=True); return   # 바탕 아래 끝이 화면 70% (뉴스 띠 윗선)
    if box: vn2.subtitle_line(img, pages[pi], a, y=H - 118, box=True); return   # 2026-11-19 대표 v5: 뉴스 원음·더빙 장면
    vn2.subtitle_line(img, pages[pi], a, x0=(130 if left else None), y=(H - 205 if left else H - 150))


def make_theme(n, seed=11):
    """밸류노트 시그니처 배경음악 v3 (직접 합성, 저작권 걱정 없음) — 122BPM 묵직한 베이스 하우스 (2026-10-22 운영자: 피아노 빼고, 무게감 있는 베이스, 따다단 리듬).
    주인공은 끊어 치는 베이스 리프(16분음표 '따-다단-단따-단단-따'): 2마디 패턴이 계속 돌아서 귀에 남는다. 그 아래 서브 베이스, 굵은 킥, 클랩, 하이햇."""
    from scipy import signal
    rng = np.random.default_rng(seed); L = np.zeros(n, np.float32); Rr = np.zeros(n, np.float32); K = np.zeros(n, np.float32)
    bpm = 122; b = 60 / bpm; bar = 4 * b; s16 = b / 4; nt = lambda k: 440 * 2 ** ((k - 69) / 12)
    def add(at, x, gl=1.0, gr=1.0, kick=False):
        i = int(at * SR)
        if i >= n or i < 0: return
        m = min(len(x), n - i)
        if kick: K[i:i + m] += x[:m]
        else: L[i:i + m] += x[:m] * gl; Rr[i:i + m] += x[:m] * gr
    tt = lambda d: np.arange(int(SR * d)) / SR
    t = tt(.4); kick = (np.sin(2 * np.pi * (40 * t + 90 / 20 * (1 - np.exp(-20 * t)))) * np.exp(-t * 6.5) + .25 * np.exp(-t * 250) * rng.standard_normal(len(t))).astype(np.float32)
    kick = np.tanh(kick * 1.6).astype(np.float32) * .95
    nz = lambda d: rng.standard_normal(int(SR * d)).astype(np.float32)
    bp = signal.butter(2, [900 / (SR / 2), 3000 / (SR / 2)], "band"); hp = signal.butter(2, 7000 / (SR / 2), "high")
    clap = np.zeros(int(SR * .25), np.float32)
    for k in range(3): seg = signal.lfilter(*bp, nz(.25)) * np.exp(-tt(.25) * (60 if k < 2 else 16)); clap[int(k * .011 * SR):] += seg[: len(clap) - int(k * .011 * SR)]
    clap = (clap / np.abs(clap).max() * .3).astype(np.float32)
    ohat = (signal.lfilter(*hp, nz(.13)) * np.exp(-tt(.13) * 24) * .12).astype(np.float32)
    chat = (signal.lfilter(*hp, nz(.035)) * np.exp(-tt(.035) * 100) * .06).astype(np.float32)
    def riff(f, d):   # 끊어 치는 묵직한 베이스: 톱니+사각파를 낮게 거르고, 필터가 열렸다 닫힌다
        t = tt(d); x = .6 * signal.sawtooth(2 * np.pi * f * t) + .5 * signal.square(2 * np.pi * f * t, .5) + .8 * np.sin(2 * np.pi * f * t)
        y = np.zeros_like(x); zi = None
        cut = 200 + 1300 * np.exp(-t * 18)
        for a in range(0, len(x), 256):
            bb, aa = signal.butter(2, min(.99, cut[a] / (SR / 2))); seg, zi = signal.lfilter(bb, aa, x[a:a + 256], zi=zi if zi is not None else signal.lfilter_zi(bb, aa) * 0); y[a:a + 256] = seg
        return (np.tanh(1.8 * y) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .01) * .55).astype(np.float32)
    def sub(f, d):
        t = tt(d); return (np.sin(2 * np.pi * f * t) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .02) * .5).astype(np.float32)
    def stab(fs, d=.16):
        t = tt(d); x = sum(signal.sawtooth(2 * np.pi * f * t) for f in fs); x = signal.lfilter(*signal.butter(2, 1500 / (SR / 2)), x)
        return (x / len(fs) * np.exp(-t * 14) * .1).astype(np.float32)
    # 2마디 리프 (16분음표 위치, 반음 차이): 1마디 '따 · 다단 · 단따 · 단단 · 따', 2마디는 끝을 올려 대답
    patA = [(0, 0), (3, 0), (4, 0), (6, 12), (7, 0), (10, 0), (11, 3), (14, 5)]
    patB = [(0, 0), (3, 0), (4, 0), (6, 12), (7, 0), (10, 7), (12, 5), (14, 3)]
    roots = [33, 33, 29, 31]   # A1 A1 F1 G1 (4마디 진행)
    t0, bi = 0.0, 0; total = n / SR
    while t0 < total:
        root = roots[bi % 4]; sec = (bi // 8) % 4
        for k in range(4):
            add(t0 + k * b, kick, kick=True)
            if k in (1, 3) and bi >= 1: add(t0 + k * b, clap, .9, 1)
            add(t0 + k * b + b / 2, ohat, .8, 1)
            for q in (1, 3): add(t0 + k * b + q * s16, chat, 1, .8)
        for pos, iv in (patA if bi % 2 == 0 else patB):
            add(t0 + pos * s16, riff(nt(root + 12 + iv), s16 * 1.6))
        add(t0, sub(nt(root), b * 1.8)); add(t0 + 2 * b, sub(nt(root), b * 1.8))
        if sec in (1, 3):   # 8마디마다 코드 끊어 치기가 들어왔다 빠진다 (반복이 지루하지 않게)
            for k in (1, 3): add(t0 + k * b + b * .75, stab([nt(root + 36 + x) for x in (0, 3, 7, 10)]), 1, .85)
        t0 += bar; bi += 1
    env = np.ones(n, np.float32); per = int(b * SR); dip = (1 - .55 * np.exp(-np.arange(per) / SR * 9)).astype(np.float32)
    for i in range(0, n, per): env[i:i + per] = dip[: min(per, n - i)]
    L = L * env + K; Rr = Rr * env + K
    m = np.stack([L, Rr], 1); m = signal.lfilter(*signal.butter(2, 10000 / (SR / 2), "low"), m, axis=0)
    fi = int(SR * .8); m[:fi] *= np.linspace(0, 1, fi)[:, None]; fo = int(SR * 3); m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    m = np.tanh(m / (np.abs(m).max() + 1e-9) * 1.5) / np.tanh(1.5)
    return m.astype(np.float32)


MUSIC = {}   # spec "music": {"intro": 훅 음악 파일, "bed": 본편 배경음악 파일, "bed_start": 본편 곡 시작 초} — 저장소 기준 경로 (2026-11-07 대표님: 인트로 I1 · 본편 H5)


def _music_file(key):
    f = MUSIC.get(key)
    if not f or not isinstance(f, str): return None
    p = os.path.normpath(os.path.join(HERE, "..", "..", "..", f))
    return p if os.path.exists(p) else None


def _decode(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()


def load_theme(n):
    """운영자가 직접 만든 밸류노트 테마곡(assets/theme.mp3, 저작권 없음)을 영상 길이만큼 이어 붙인다.
    곡 앞뒤 무음은 잘라 내고, 반복할 때는 3초 동안 겹쳐서 자연스럽게 넘어간다. 파일이 없으면 합성 테마를 쓴다."""
    if isinstance(MUSIC.get("bed"), list):   # 2026-11-07 대표님: 본편 곡 두 개를 번갈아 (한 곡만 반복하면 짧게 느껴진다) — 곡마다 끝까지 듣고 4초 겹쳐 넘어간다
        tr = []
        for f in MUSIC["bed"]:
            f, _, st0 = f.partition("@")   # "곡.mp3@30" = 30초부터 (조용한 도입부를 건너뛴다)
            q = os.path.normpath(os.path.join(HERE, "..", "..", "..", f))
            if os.path.exists(q):
                y = _decode(q); lv = np.abs(y).max(1); idx = np.where(lv > .01)[0]; y = y[idx[0]: idx[-1] + 1] if len(idx) else y
                if st0: y = y[int(float(st0) * SR):]
                tr.append(y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .2)   # 두 곡 크기를 맞춘다
        if tr:
            xf = int(SR * 4); fade = np.linspace(0, 1, xf, dtype=np.float32)[:, None]; out = tr[0].copy(); j = 1
            while len(out) < n:
                y = tr[j % len(tr)]; out[-xf:] = out[-xf:] * (1 - fade) + y[:xf] * fade; out = np.concatenate([out, y[xf:]]); j += 1
            out = out[:n]; fi = int(SR * .8); out[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]; fo = int(SR * 3); out[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
            if MUSIC.get("bed_eq") == "heavy":   # 14:27 대표님: 미리듣기처럼 묵직하게 — 저음 +5dB, 6kHz 위 하이햇은 덜어 낸다 (목소리 밑에서 경쾌하게만 들리지 않게)
                from scipy import signal as _s
                lo = _s.sosfilt(_s.butter(2, 140, "low", fs=SR, output="sos"), out, axis=0) * (10 ** (5 / 20) - 1)
                out = _s.sosfilt(_s.butter(2, 6000, "low", fs=SR, output="sos"), out + lo, axis=0).astype(np.float32)
            if MUSIC.get("bed_hp"):   # 2026-11-09 대표님: 노이즈캔슬 이어폰에서 본편 음악이 크다 → 깔리는 음악의 초저음을 잘라 낸다
                from scipy import signal as _s
                out = _s.sosfilt(_s.butter(2, float(MUSIC["bed_hp"]), "high", fs=SR, output="sos"), out, axis=0).astype(np.float32)
            return (out / (np.abs(out).max() + 1e-9)).astype(np.float32)
    p = _music_file("bed") or os.path.join(HERE, "assets", "theme.mp3")
    if not os.path.exists(p): return make_theme(n)
    x = _decode(p); lv = np.abs(x).max(1)
    idx = np.where(lv > .01)[0]; x = x[idx[0]: idx[-1] + 1] if len(idx) else x
    if MUSIC.get("bed_start"): x = x[int(float(MUSIC["bed_start"]) * SR):]
    xf = int(SR * 3); out = x.copy(); fade = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    while len(out) < n:
        out[-xf:] = out[-xf:] * (1 - fade) + x[:xf] * fade; out = np.concatenate([out, x[xf:]])
    out = out[:n]; fi = int(SR * .8); out[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]; fo = int(SR * 3); out[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    return (out / (np.abs(out).max() + 1e-9)).astype(np.float32)


VOICE_LOG = []
SOT_MUSIC_DB = [[]]   # r181 검수 기록


CENTS = []   # 지금까지 고른 문장들의 음색 밝기(스펙트럼 중심, Hz)


def voice_stats(a):
    """말소리 구간의 크기(RMS)와 음색 밝기(스펙트럼 중심)를 잰다. 먹먹하게 받은 문장을 골라내는 데 쓴다"""
    a = np.asarray(a, np.float32); n = 2048
    if len(a) < n * 2: return .0, .0
    fr = np.lib.stride_tricks.sliding_window_view(a, n)[::n // 2] * np.hanning(n)
    e = (fr ** 2).mean(1); keep = e > e.max() * .05
    if not keep.any(): return .0, .0
    mag = np.abs(np.fft.rfft(fr[keep], axis=1)); fq = np.fft.rfftfreq(n, 1 / SR)
    cent = float(np.median((mag * fq).sum(1) / (mag.sum(1) + 1e-9)))
    return float(np.sqrt(e[keep].mean())), cent


def level_voice(a, target=.1):
    """문장마다 말소리 크기를 같게 맞춘다 (2026-10-25 운영자: 어떤 구간은 소리가 작게 들림). 너무 크게 키우지는 않고, 넘치는 봉우리는 부드럽게 눌러 준다"""
    rms, _ = voice_stats(a)
    if rms <= 0: return a
    g = float(np.clip(target / rms, .5, 3.0)); y = np.asarray(a, np.float32) * g
    pk = np.abs(y).max()
    if pk > .97: y = np.tanh(y / pk * 1.5) / np.tanh(1.5) * .97
    return y.astype(np.float32)


DUB_VOICES = {"seongho": "tc_5fe06471a9f79e8f959be96f"}   # 더빙은 내레이션(대표님 클론)과 다른 목소리
_AGE_PICK = {}; _DUB_PERSON = {}; DUB_LOG = []


def _voice_list(who):
    """who: elder | middle_age | young_adult (남성) · f_middle_age | f_young_adult (여성) → 타입캐스트 목소리 id 후보 목록"""
    if who in _AGE_PICK: return _AGE_PICK[who]
    import urllib.request, json as _j
    gender = "female" if who.startswith("f_") else "male"; age = who[2:] if who.startswith("f_") else who; out = []
    for url in (f"https://api.typecast.ai/v2/voices?model=ssfm-v30&gender={gender}&age={age}", "https://api.typecast.ai/v2/voices?model=ssfm-v30"):
        try:
            req = urllib.request.Request(url, headers={"X-API-KEY": os.environ.get("TYPECAST_API_KEY", "")})
            d = _j.loads(urllib.request.urlopen(req, timeout=20).read())
            L = d if isinstance(d, list) else (d.get("voices") or d.get("result") or d.get("data") or [])
            def ok(v):
                g = str(v.get("gender", "")).lower(); a = str(v.get("age", "")).lower()
                return g == gender and (not a or age in a)
            out = [v["voice_id"] for v in L if isinstance(v, dict) and v.get("voice_id") and ok(v)]
            if out: break
        except Exception as e: print("  더빙 목소리 목록 실패:", url, str(e)[:120], flush=True)
    print(f"  더빙 목소리 후보({who}): {len(out)}개", flush=True)
    _AGE_PICK[who] = out; return out


def dub_voice(l, who, person=None):
    """더빙 문장: 내레이션과 다른 타입캐스트 성우. 같은 인물은 끝까지 같은 목소리, 다른 인물은 서로 다른 목소리 (2026-11-16 대표님)"""
    import tts as T_
    key = person or who
    if key not in _DUB_PERSON:
        if who in ("elder", "middle_age", "young_adult", "f_middle_age", "f_young_adult"):
            used = set(_DUB_PERSON.values()); c = [v for v in _voice_list(who) if v not in used]
            vid = c[0] if c else DUB_VOICES["seongho"]
        else: vid = DUB_VOICES.get(who, who)
        _DUB_PERSON[key] = vid; print(f"  더빙 목소리: {key} → {vid}", flush=True)
    vid = _DUB_PERSON[key]; DUB_LOG.append([key, vid, l[:30]])
    old = T_.TC_VOICE; T_.TC_VOICE = vid
    try: return R.pace(T_.speak(to_speech(l), 1.05)) * .92
    finally: T_.TC_VOICE = old


def dub_orig(d, dur, voices):
    """원음: 처음 orig초는 또렷하게, 그 뒤엔 13%로 낮춰 더빙 밑에 깐다. 크기는 더빙 목소리에 맞춘다"""
    pth = os.path.join(ROOT, "scripts", "blog", "media", "lib", d["clip"])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(d.get("start", 0)), "-i", pth, "-t", f"{dur:.2f}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy(); n = int(dur * SR)
    x = np.pad(x, (0, max(0, n - len(x))))[:n]
    o = int(float(d.get("orig", 2.5)) * SR); ref = x[:o] if o > SR // 2 else x
    v = np.concatenate(voices) if voices else np.zeros(1, np.float32)
    vr = float(np.sqrt(np.mean(v ** 2))) if len(v) > 10 else .08; xr = float(np.sqrt(np.mean(ref ** 2))) + 1e-9
    x = x * (vr / xr * .95)
    tt = np.arange(n) / SR; o_ = o / SR
    g = np.where(tt < o_, 1.0, np.maximum(float(d.get("under", .13)), 1 - (tt - o_) / .45 * (1 - float(d.get("under", .13)))))
    g = g * np.clip((dur - tt) / .35, 0, 1) * np.clip(tt / .05, 0, 1)
    return (x * g).astype(np.float32)


VOICE_SPEED = [1.07]


def clean_voice(l, speak):
    """성우 음성에 가끔 섞이는 이상한 소리(늘어진 소리·괴물 소리·덜 녹음된 소리)를 걸러 낸다 (2026-10-22 운영자 검수).
    1) 말 속도가 평소(초당 약 6.7음절)보다 크게 느리거나 빠르면  2) 음성 인식으로 다시 받아 적었을 때 원고와 많이 다르면
    캐시를 버리고 다시 받는다. 세 번까지 받아 가장 정상인 것을 쓴다.
    2026-11-21: 다시 받은 녹음은 테이크 번호(0·1·2)로 따로 보관 → 같은 원고를 다시 렌더하면 이 줄도 0원."""
    say = to_speech(l); syl = len(re.sub(r"[^가-힣]", "", say)); best = None
    for k in range(3):
        _vs = VOICE_SPEED[0]   # 2026-11-22 대표 20:10: 편별 말 속도(스펙 "voice_speed", 기본 1.07) — 45세 이상 시청자가 많아 SOXL 3편부터 1.0 시험
        a = R.pace(speak(say, _vs, take=k)); rate = syl / max(.1, len(a) / SR)   # 2026-11-17 22:56 대표: 1.05는 살짝 느림 → 1.07 (원래 1.1)
        bad_rate = syl >= 10 and not (5.5 * _vs / 1.07 <= rate <= 8.3 * _vs / 1.07)   # 속도를 낮춘 편이 '느린 녹음'으로 오인돼 다시 사지 않게 기준도 같이 움직인다
        try:
            import verify; sc = verify.score(l, verify.hear(a, SR))
        except Exception: sc = 1.0
        _, cent = voice_stats(a); ref = float(np.median(CENTS)) if len(CENTS) >= 5 else 0.0
        muffled = bool(ref and cent < ref * .82)   # 2026-10-25 운영자: 어떤 구간은 먹먹하게 들림 → 평소보다 음색이 크게 어두우면 다시 받는다
        bad = bad_rate or muffled or sc < (.62 if re.search("버핏|그레이엄|멍거|버크셔|CXMT|HBM|PER", l) else .72); cost = abs(rate - 6.7) / 6.7 + max(0, .85 - sc) + (.5 if muffled else 0)
        if best is None or cost < best[0]: best = (cost, a, rate, sc, cent)
        if not bad: break
        print(f"  음성 다시 받기({k + 1}/3): 속도 {rate:.1f}음절/초, 인식 {sc:.2f}, 음색 {cent:.0f}Hz(기준 {ref:.0f}) · {l[:30]}", flush=True)
    if best[4]: CENTS.append(best[4])
    VOICE_LOG.append([l[:40], round(best[2], 2), round(best[3], 2), round(best[4])])
    return level_voice(best[1])


def safe_thumb(spec, V, out):
    """2026-11-21 대표 "썸네일은 썸네일이고 렌더는 렌더지": 썸네일 오류가 다 구운 영상을 버리게 하지 않는다.
    확정 썸네일(thumb_fixed)이 있으면 어차피 build.py 가 되돌리므로 만들지도 않는다. 실패해도 경고만 찍고 영상 업로드로 넘어간다."""
    if spec.get("thumb_fixed"):
        print("썸네일 생략: thumb_fixed(확정 썸네일 보존)"); return
    try: make_thumb(spec, V, out)
    except Exception as e: print("⚠ 썸네일 실패(영상은 그대로 진행):", repr(e))


def make_thumb(spec, V, out):
    """썸네일 (2026-10-22 운영자: 머니스웨거처럼 단순·직관·자극적으로) — 관련 사진 한 장 + 굵은 두 줄(흰색 + 노란색 질문)"""
    tj = os.path.join(ROOT, "scripts", "reels", "thumbs", f"{spec['id']}{'_' + spec['_ab'] if spec.get('_ab') else ''}.json")
    if not os.path.exists(tj): tj = os.path.join(ROOT, "scripts", "reels", "thumbs", f"{spec['id']}_a.json") if not spec.get("_ab") else tj
    if os.path.exists(tj):   # 2026-10-28 운영자: 롱폼도 삼성전자 쇼츠 같은 심플 썸네일 (2줄 제목 + 이름 + 그림 하나 + 큰 숫자)
        sys.path.insert(0, os.path.join(ROOT, "scripts", "reels")); import thumb_simple
        thumb_simple.render(json.load(open(tj, encoding="utf-8")), os.path.join(out, "thumb.jpg")); return
    tv = spec["thumb"]; TW, TH_ = 1280, 720; YEL = (255, 219, 148)
    ph = tv.get("photo") and os.path.join(ROOT, "scripts", "blog", "media", "lib", tv["photo"])
    if ph and os.path.exists(ph):
        im = Image.open(ph).convert("RGB"); sc_ = max(TW / im.width, TH_ / im.height)
        im = im.resize((int(im.width * sc_) + 1, int(im.height * sc_) + 1), Image.LANCZOS)
        fx = tv.get("focus_x", .5); x0 = int((im.width - TW) * fx); im = im.crop((x0, (im.height - TH_) // 2, x0 + TW, (im.height - TH_) // 2 + TH_))
    else:
        im = background("dark").resize((TW, TH_))
    th = im.convert("RGBA")
    sh = Image.new("RGBA", (TW, TH_)); g = ImageDraw.Draw(sh)   # 글자 쪽(왼쪽 아래)만 어둡게: 사진은 살리고 글자는 또렷하게
    for k in range(TW):
        a = int((40 if tv.get("pos", "top") in ("top", "center") else 170) * max(0, 1 - k / (TW * .75)) ** 1.3); g.line([k, 0, k, TH_], fill=(0, 0, 0, a))
    th = Image.alpha_composite(th, sh); sh2 = Image.new("RGBA", (TW, TH_)); g2 = ImageDraw.Draw(sh2)
    for y in range(TH_ // 2, TH_): g2.line([0, y, TW, y], fill=(0, 0, 0, int((20 if tv.get("pos", "top") in ("top", "center") else 120) * (y - TH_ / 2) / (TH_ / 2))))
    th = Image.alpha_composite(th, sh2); d = ImageDraw.Draw(th)
    l1, l2 = fill(tv["l1"], V), fill(tv["l2"], V); maxw = TW - 120
    f1 = F("Heavy", 112)
    while max(d.textlength(r, font=f1) for r in l1.split("\n")) > maxw: f1 = F("Heavy", f1.size - 4)
    f2 = F("Heavy", 190)
    while d.textlength(l2, font=f2) > maxw: f2 = F("Heavy", f2.size - 6)
    pos = tv.get("pos", "top")   # 2026-10-22 운영자: 테두리 없이 그림자만 (예시: '얼마 벌고 얼마 쓸까'). center = 회사 로고 + 두 줄을 가운데에
    if pos in ("center", "left"):
        LX = 72; YEL = tuple(tv.get("accent", (242, 212, 151)))   # 2026-10-22: 노랑 대신 은은한 골드, 왼쪽 정렬
        f1 = F("Heavy", tv.get("s1", 78)); f2 = F("Heavy", tv.get("s2", 138))
        co = tv.get("co_logo") and os.path.join(HERE, "assets", tv["co_logo"]); card = None
        if co and os.path.exists(co):
            lh = tv.get("logo_h", 100); cl = Image.open(co).convert("RGBA"); sc2 = lh / cl.height; cl = cl.resize((int(cl.width * sc2), lh), Image.LANCZOS)
            card = cl   # 투명 배경 로고는 카드 없이 사진 위에 바로 (2026-10-22 운영자)
        bdg = tv.get("badge"); fbg = F("ExtraBold", tv.get("badge_s", 38))   # 2026-10-23 운영자: '주가 전망 심층분석' 같은 작은 배지
        rows1 = l1.split("\n")   # 2026-10-25: 흰 줄이 길면 두 줄로 (크기는 그대로, 하이닉스 썸네일과 같은 비율)
        while max(ImageDraw.Draw(th).textlength(r, font=f2) for r in [l2]) > TW - 2 * LX: f2 = F("Heavy", f2.size - 4)
        hh = (card.height + 34 if card else 0) + (fbg.size + 58 if bdg else 0) + len(rows1) * (f1.size + 12) + 6 + f2.size; y0 = (TH_ - hh) // 2 - 6
        vg = Image.new("RGBA", (TW, TH_)); gv = ImageDraw.Draw(vg)   # 가운데를 살짝 어둡게
        for r_ in range(0, 520, 4): gv.ellipse([TW / 2 - 700 + r_, TH_ / 2 - 380 + r_ * .55, TW / 2 + 700 - r_, TH_ / 2 + 380 - r_ * .55], fill=(0, 0, 0, 3))
        th = Image.alpha_composite(th, vg.filter(ImageFilter.GaussianBlur(30)))
        if card:
            shd = Image.new("RGBA", (TW, TH_)); sx0 = (TW - card.width) // 2 if pos == "center" else LX; sh_a = card.getchannel("A").point(lambda v: int(v * .55)); shd.paste((0, 0, 0, 255), (sx0 + 3, y0 + 4), sh_a)   # 로고 모양 그대로 은은한 그림자
            cx0 = (TW - card.width) // 2 if pos == "center" else LX
            th = Image.alpha_composite(th, shd.filter(ImageFilter.GaussianBlur(6))); th.alpha_composite(card, (cx0, y0)); y0 += card.height + 30
        if bdg:
            dd = ImageDraw.Draw(th); bw = dd.textlength(bdg, font=fbg) + 52; bx = (TW - bw) / 2 if pos == "center" else LX; bh = fbg.size + 30
            sdb = Image.new("RGBA", (TW, TH_)); ImageDraw.Draw(sdb).rounded_rectangle([bx + 3, y0 + 5, bx + bw + 3, y0 + bh + 5], 12, fill=(0, 0, 0, 150)); th = Image.alpha_composite(th, sdb.filter(ImageFilter.GaussianBlur(6)))
            dd = ImageDraw.Draw(th); dd.rounded_rectangle([bx, y0, bx + bw, y0 + bh], 12, fill=(224, 200, 150)); dd.text((bx + 26, y0 + 10), bdg, font=fbg, fill=(11, 27, 51)); y0 += bh + 28
        for (txt, f, col) in [(r, f1, WHITE) for r in rows1] + [(l2, f2, YEL)]:
            tw_ = ImageDraw.Draw(th).textlength(txt, font=f); x_ = (TW - tw_) / 2 if pos == "center" else LX
            for blur, off, alpha in ((14, 6, 160), (4, 3, 170)):
                sd_ = Image.new("RGBA", (TW, TH_)); ImageDraw.Draw(sd_).text((x_ + off, y0 + off), txt, font=f, fill=(0, 0, 0, alpha))
                th = Image.alpha_composite(th, sd_.filter(ImageFilter.GaussianBlur(blur)))
            ImageDraw.Draw(th).text((x_, y0), txt, font=f, fill=col); y0 += f.size + (12 if f is f1 else 18)
        paste_logo(th, TW - 40, 34, 34, "dark", align="right", ko=False)   # 썸네일은 ValueNote 단독   # 2026-10-23 확정 로고 (오른쪽 위)
        th.convert("RGB").save(os.path.join(out, "thumb.jpg"), quality=92); return
    if pos == "top": y1 = 46; y2 = y1 + f1.size + 14
    else: y2 = TH_ - 70 - f2.size; y1 = y2 - f1.size - 18
    if pos == "top":   # 위쪽을 살짝 어둡게 (사진은 살리고 글자는 또렷하게)
        sh3 = Image.new("RGBA", (TW, TH_)); g3 = ImageDraw.Draw(sh3)
        for yy in range(int(TH_ * .62)): g3.line([0, yy, TW, yy], fill=(0, 0, 0, int(120 * (1 - yy / (TH_ * .62)) ** 1.4)))
        th = Image.alpha_composite(th, sh3); d = ImageDraw.Draw(th)
    for (txt, f, y, col) in ((l1, f1, y1, WHITE), (l2, f2, y2, YEL)):
        for blur, off, alpha in ((14, 6, 150), (4, 3, 170)):   # 넓고 부드러운 그림자 + 가까운 그림자 (테두리는 쓰지 않는다)
            sd_ = Image.new("RGBA", (TW, TH_)); ImageDraw.Draw(sd_).text((60 + off, y + off), txt, font=f, fill=(0, 0, 0, alpha))
            th = Image.alpha_composite(th, sd_.filter(ImageFilter.GaussianBlur(blur)))
        d = ImageDraw.Draw(th); d.text((60, y), txt, font=f, fill=col)
    co = tv.get("co_logo") and os.path.join(HERE, "assets", tv["co_logo"])
    if co and os.path.exists(co):   # 회사 로고 (흰 바탕 카드 위, 오른쪽 아래)
        cl = Image.open(co).convert("RGBA"); sc2 = min(300 / cl.width, 110 / cl.height); cl = cl.resize((int(cl.width * sc2), int(cl.height * sc2)), Image.LANCZOS)
        card = Image.new("RGBA", (cl.width + 56, cl.height + 40), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], 18, fill=(255, 255, 255, 235))
        card.alpha_composite(cl, (28, 20)); th.alpha_composite(card, (TW - card.width - 40, TH_ - card.height - 40))
    paste_logo(th, TW - 40, 34, 34, "dark", align="right", ko=False)   # 썸네일은 ValueNote 단독
    th.convert("RGB").save(os.path.join(out, "thumb.jpg"), quality=92)


# ── 취재 노트 (원고 "world": "notebook", 2026-10-27 운영자: "롱폼도 하나의 큰 노트로 만들어도 될 것 같다", "우리만의 포맷") ──
GAPS = []   # 손그림 빈틈 기록 (검수용)
NB_REVEAL = 1.9   # 오프닝 마지막 장면 끝에서 카메라가 뒤로 빠지며 노트가 드러나는 시간
NB_FLIP = 1.4     # 장이 바뀔 때 페이지가 넘어가는 시간
NB_FLIP2 = .85    # 같은 장 안에서 장면이 바뀔 때 페이지 넘김
NB_MOVE = .85     # 같은 장 안에서 다음 장면으로 카메라가 옮겨 가는 시간


def _movavg(x, w):
    """빠른 이동 평균 (np.convolve(x, ones(w)/w, 'same') 과 같은 결과)"""
    c = np.cumsum(np.concatenate([np.zeros(1), np.asarray(x, np.float64)])); h = w // 2
    i = np.arange(len(x)); a = np.clip(i - h, 0, len(x)); b = np.clip(i - h + w, 0, len(x))
    return ((c[b] - c[a]) / w).astype(np.float32)


def notebook_video(spec, V, timeline, total, enc, tmp, wav, out, only_sc, cold, stamps, data):
    import notebook as NBK
    from brand import logo_image
    TH["light"]["bg"] = (243, 236, 221); _bg.clear()   # 쇼츠 잉크 노트와 같은 아이보리 종이
    hdr_logo = logo_image(34, "light", shadow=False)[0]
    nb = NBK.Notebook(background("light"), LOOK["paper"], TH["light"]["bg"], CHAPS, hdr_logo, desk=spec.get("notebook", {}).get("desk", "walnut"))
    rng = np.random.default_rng(17)
    # 장면별 정보: 장 번호(탭), 머리말, 카드 기울기, 카메라 자세
    info = []; chap = ""; ci = -1
    for k, x in enumerate(timeline):
        sc = x["sc"]; typ = sc["v"]["type"]
        if sc.get("chapter"):
            chap = sc["chapter"]; ci = CHAPS.index(chap) if chap in CHAPS else -1
        theme = "dark" if sc["v"].get("backdrop") else (sc.get("bg") or ("dark" if typ in ("title", "question", "end", "media", "agenda") else "light"))
        import sketch as SK
        inked = k >= cold and (sc.get("sketch") is not None or typ in SK.AUTO_TYPES)   # 손글씨 페이지로 그리는 장면
        mode = "title" if (typ == "title" and sc.get("chapter") and ci >= 0) else ("light" if inked or typ == "sketch" else ("card" if (theme == "dark" or typ == "media") else "light"))
        if inked: theme = "light"
        rot = 0.0 if k < cold else float(rng.choice([-1, 1]) * rng.uniform(.25, .6))   # 카드는 아주 살짝만 기울여 붙인다
        full = bool(k >= cold and typ == "media" and sc["v"].get("full"))   # 2026-11-01 제1 원칙 49 A안: 그림이 화면 전체 + 그 위 노트 필기
        if k >= cold and mode == "title": full = True   # 2026-11-04 18:55 대표님 확정: 장 전환 = 다크 에디토리얼 카드(chapter_source) — 3D 노트 대신
        if full: inked = sc.get("sketch") is not None
        info.append({"full": full, "chap": chap, "ci": ci, "theme": theme, "mode": mode, "inked": inked, "rot": rot, "pose": NBK.pose_for(k, typ, nb, mode=mode),
                     "flip": bool(k > cold), "big": bool(sc.get("chapter") and mode == "title")})   # 오프닝 뒤로는 장면마다 페이지를 넘긴다 (쇼츠 잉크 노트처럼)
    close = NBK.close_pose(nb); close["dist"] *= .985
    est = None   # 공개 장면이 끝나는 자세 (노트 전체가 보이게 조금 넓게)
    if cold and cold <= len(info):
        est = NBK.pose_for(cold - 1, "title", nb, mode="title")   # 공개 장면은 노트 전체가 정면으로 보이는 데서 멈춘다
    prev_tex = None; prev_pose = None; fi = 0; t0_clock = dt.datetime.now(); prev_fr = None; prev_full = False
    IDK = next((k for k, x in enumerate(timeline) if x["sc"]["v"].get("ident")), None)   # 인트로 장면 번호 (로고 고정용)
    RM = [(x["start"], x["sc"]["chapter"]) for x in timeline if x["sc"].get("chapter")] if spec.get("roadmap") else []   # 2026-11-14 대표님: 상단 바에 지금 이야기·다음 이야기를 작게 (계속 보게 하는 장치)
    for k, x in enumerate(timeline):
        if only_sc and k not in only_sc: continue
        sc = x["sc"]; n = int(round(x["dur"] * FPS)); typ = sc["v"]["type"]; I = info[k]; theme = I["theme"]
        media = media_source(sc["v"], n + 2, k) if (typ == "media" and not I["inked"] and not I["full"]) else None   # 그림 전체 화면 장면은 full_source 가 맡는다 (영상 클립을 두 번 풀지 않게)
        fullsrc = (chapter_source(fill(sc["v"].get("text", ""), V), fill(sc["v"].get("sub", ""), V), I["ci"] + 1, n + 2) if I["mode"] == "title" else full_source(sc["v"], n + 2, k)) if I["full"] else None
        cine_cap = None
        if k < cold and sc["v"].get("caption"):   # 오프닝: 그림 속 작은 자막 대신 명조 큰 제목이 떠오른다
            cine_cap = fill(sc["v"]["caption"], V); sc = dict(sc, v={kk: vv for kk, vv in sc["v"].items() if kk not in ("caption", "caption_at")})
        bdf = backdrop_source(sc["v"], n + 2, k) if not I["inked"] else None
        fit = safe_fit(sc, x, V, theme) if (I["mode"] != "title" and not I["inked"] and not I["full"]) else None
        src = fill(sc.get("src", sc["v"].get("src", "")), V); asof = V.get("asof") if sc.get("asof", typ not in ("title", "question", "end", "media")) else ""
        import sketch as SK
        sk = SK.scene_beats(sc, x["lines"], V, fill, at_time, k >= cold) if (I["inked"] and not (DOC_OVERLAY and I["full"])) else None
        if sk is not None and not I["full"]:  # 그림 장면은 그림이 움직이므로 펜 쉼 검사 제외
            for g in SK.gaps(sk, x["lines"]): print("  ⚠ 손그림 빈틈:", k, g, flush=True); GAPS.append([k, g])
        base_pose = I["pose"]; start_pose = prev_pose or base_pose; pen_last = None; last_fr = None
        last_tex = None; last_pose = None
        for i in range(n):
            u = i / FPS
            _want = round((x["start"] + (i + 1) / FPS) * FPS_OUT) > fi if DRAFT else True   # 시안: 12장/초에 필요한 프레임만 그린다 (누적 기준이라 음성과 어긋나지 않음)
            if DRAFT and not _want and i != n - 1: continue
            # 1) 장면 그림 → 페이지
            pen_tip = None; pen_al = 0.0
            full_img = None
            if I["full"]:
                full_img = fullsrc(u)
                if DOC_OVERLAY and sc.get("sketch") and (not sc["v"].get("cine") or sc["v"].get("doc_cine")):   # 2026-11-04 대표님: 판 없이 다큐처럼 (docfx.py) · 2026-11-06 훅(cine)에도 doc_cine 이면 같은 다큐 글씨
                    DOCFX.NEWS[0] = bool(sc.get("news"))   # r180 ③: 뉴스 장면은 이름표를 뉴스 화면 아래·자막 위에
                    full_img = DOCFX.draw(full_img, sc["sketch"], u, x["lines"])
                elif sk:
                    arr = np.asarray(full_img).copy(); SK.panel(arr, sk, u); SK.apply(arr, sk, u); full_img = Image.fromarray(arr)   # 제1 원칙 72: 그림 위 글씨 뒤 반투명 판
                tex = None
            elif I["mode"] == "title":
                wt0 = (1.0 if I["big"] else NB_FLIP * .55) if I["flip"] else .35
                tex, tip = nb.page_title(fill(sc["v"].get("text", ""), V), fill(sc["v"].get("sub", ""), V), I["ci"] + 1, u, write_t0=wt0)
                if tip is not None: pen_tip, pen_al = tip, 1.0
            else:
                if I["inked"]:
                    img = (dark_end_bg2() if sc["v"].get("end_v2") else dark_end_bg()) if sc["v"].get("dark_end") else background("light")
                    # 2026-11-18 대표 "아웃트로 이상하게 됐어": 슬로건은 sketch.py 끝 화면(end_v2)이 이미 그린다 → end_slogan 중복 호출 삭제 (11/17 밤 잘못 추가)   # 2026-11-17 23:16 대표 "아웃트로 생성 잘못됐어" — 슬로건이 원고에만 있고 그려지지 않던 것   # 손글씨 페이지: 빈 종이에서 시작 (2026-11-10 대표님: 끝 화면은 노트 대신 세련된 어두운 화면)
                else:
                    img = apply_fit(draw(sc, V, u, x["lines"], "dark" if typ == "media" else theme, media), fit, theme)
                    if bdf: img = on_backdrop(img, bdf(u), theme)
                    if sc.get("pen"): pen_marks(img, sc["pen"], u, x["lines"])
                if sk:
                    arr = np.asarray(img.convert("RGB")).copy(); tip = SK.apply(arr, sk, u); img = Image.fromarray(arr)
                    if tip is not None and I["mode"] == "light":
                        pen_tip, pen_al = (nb.MX + tip[0], nb.MT + tip[1]), 1.0; pen_last = (pen_tip, u)
                    elif pen_last and u - pen_last[1] < .35:   # 다음 그림까지 짧게 쉬면 펜이 사라지지 않고 머문다
                        pen_tip, pen_al = pen_last[0], 1 - (u - pen_last[1]) / .35
                tex = nb.page_card(img, I["rot"], header_right=I["chap"], seed=k) if I["mode"] == "card" else nb.page_light(img, I["chap"])
            if tex is not None and prev_tex is not None and not I["flip"] and u < .35 and k >= cold:   # 같은 장 안: 앞 장면 페이지에서 부드럽게 바뀐다
                a = NBK.eio(u / .35); tex = (prev_tex.astype(np.float32) * (1 - a) + tex.astype(np.float32) * a).astype(np.uint8)
            # 2) 카메라
            dr = NBK.drift(base_pose, u, x["dur"], k)
            dof = 0.0; bars = 0.0; sweep = -1.0; grade = 0.0
            if k < cold:
                pose = dict(close); pose["dist"] = close["dist"] * (1 - .045 * NBK.eio(u / max(1.0, x["dur"])))   # 오프닝: 아주 천천히 밀고 들어간다
                amt = 1.0
                if k == cold - 1 and u > x["dur"] - NB_REVEAL:
                    p = NBK.eio((u - (x["dur"] - NB_REVEAL)) / NB_REVEAL); pose = NBK.mix_pose(pose, est, p); amt = 1 - p; dof = .85 * p
            else:
                amt = 0.0
                if k == cold and cold and u < NB_MOVE + .4: dof = .85 * (1 - NBK.eio(u / (NB_MOVE + .4)))   # 공개 장면 뒤 초점이 페이지로 돌아온다
                if I["flip"] and I["big"]:   # 장 전환: 카메라가 비스듬히 높이 물러나(얕은 심도·극장 비율 띠) 넘어가는 페이지를 보여 준 뒤 제목 페이지로 내려앉는다
                    span = 2.3; p = u / span
                    mid = dict(base_pose); mid["dist"] = base_pose["dist"] * 1.85; mid["pitch"] = 54; mid["yaw"] = -11; mid["roll"] = -2.5; mid["tz"] = base_pose["tz"] - .05; mid["tx"] = .04
                    if p >= 1: pose = dr
                    elif p < .42: pose = NBK.mix_pose(start_pose, mid, NBK.eio(p / .42))
                    else: pose = NBK.mix_pose(mid, dr, NBK.eio((p - .42) / .58))
                    wide = clamp(1 - abs(p - .42) / .42) if p < 1 else 0.0
                    dof = .9 * wide; grade = .45 * wide
                    bars = clamp(u / .45) * (1 - clamp((u - (x["dur"] - .6)) / .5)) if x["dur"] > 1.2 else 0.0
                    sweep = (u - .55) / 1.5
                elif I["flip"]:
                    span = NB_FLIP2 + .6; p = u / span   # 카메라가 살짝 물러나 넘어가는 페이지를 보여 준 뒤 새 페이지로 내려앉는다
                    mid = dict(base_pose); mid["dist"] = base_pose["dist"] * 1.1; mid["pitch"] = 86; mid["tz"] = base_pose["tz"] + .015
                    pose = dr if p >= 1 else (NBK.mix_pose(start_pose, mid, NBK.eio(p * 2)) if p < .5 else NBK.mix_pose(mid, dr, NBK.eio(p * 2 - 1)))
                else:
                    pose = NBK.mix_pose(start_pose, dr, NBK.eio(u / NB_MOVE)) if u < NB_MOVE else dr
            flip = None
            fd = NB_FLIP if I["big"] else NB_FLIP2
            if I["flip"] and prev_tex is not None and u < fd + .1:
                flip = (math.pi * NBK.eio(clamp((u - .1) / fd)), prev_tex)
            if I["full"]: fr = np.asarray(full_img).astype(np.float32); amt = 0.0; bars = 0.0; grade = 0.0; sweep = -1.0
            elif sc["v"].get("dark_end"): fr = np.asarray(img.convert("RGB")).astype(np.float32); amt = 0.0; bars = 0.0; grade = 0.0; sweep = -1.0
            else: fr = nb.frame(tex, NBK.cam_of(pose), flip=flip, tab=I["ci"], pen_tip=pen_tip, pen_alpha=pen_al, dof=dof)
            if (I["full"] or prev_full or sc["v"].get("dark_end")) and prev_fr is not None and u < .45 and k > cold and not sc["v"].get("cine"):   # 그림 장면은 앞 장면에서 부드럽게 넘어온다 (훅·인트로는 딱 끊는 컷 — 2026-11-03)
                a_ = NBK.eio(u / .45); fr = prev_fr * (1 - a_) + np.asarray(fr, np.float32) * a_
            # 3) 오프닝 다큐 효과 · 시네마틱 (빛줄기·렌즈 빛·검은 화면에서 떠오르기·극장 비율 띠)
            if grade > 0: fr = NBK.doc_grade(fr, grade, fi, nb)
            if 0 < sweep < 1: fr = NBK.light_sweep(fr, sweep, .26)
            if k == 0 and cold:
                fr = NBK.anamorphic_flare(fr, 1450 - 260 * clamp(u / 3), 420, .55 * math.sin(math.pi * clamp((u - .35) / 2.2)))
            if I["full"] and sc["v"].get("cine"):   # 2026-11-03 대표님: 처음 훅은 다큐처럼 시네마틱 (극장 비율 띠 + 필름 색), 인트로 끝에 띠가 열리며 화면이 커진다
                if not sc["v"].get("ident") and not D2[0]: fr = NBK.doc_grade(fr, .55, fi, nb)
                cb = 0.0 if D2[0] else 1.0 - (NBK.eio(clamp((u - (x["dur"] - .7)) / .7)) if sc["v"].get("ident") else 0.0)
                fr = NBK.letterbox(fr, cb); bars = max(bars, cb)
            if amt > 0:
                fr = NBK.doc_grade(fr, amt, fi, nb); fr = NBK.letterbox(fr, amt)
            elif bars > 0: fr = NBK.letterbox(fr, bars)
            if k == 0: fr = NBK.fade_black(fr, 1 - NBK.eio(u / .9))
            if k == len(timeline) - 1 and not sc.get("endscreen"): fr = NBK.fade_black(fr, NBK.eio((u - (x["dur"] - .8)) / .8))   # 끝: 어둡게 닫힌다 (최종 화면 요소가 얹히는 영상은 닫지 않는다)
            im = Image.fromarray(fr.astype(np.uint8))
            if cine_cap and amt > 0:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); NBK.cine_title(lay, cine_cap, u, t0=.75, x=150, y=330, size=96)
                if amt < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * amt)))
                im.paste(lay, (0, 0), lay)
            if amt > 0 and stamps.get(str(k)):
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); NBK.stamp(lay, stamps[str(k)], u)
                if amt < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * amt)))
                im.paste(lay, (0, 0), lay)
            if D2[0]:
                if IDK is not None and k > IDK and typ != "end":
                    top_shade(im)   # 2026-12-05 대표 "더 고칠 것": 밝은 사진(엔비디아 간판 등) 위 왼쪽 위 목차·로고가 안 보였다 → 윗부분이 밝거나 복잡하면 위에서 아래로 옅게 어둡게
                    import vn2; vn2.logo(im, clamp(u / .6) if k == IDK + 1 else 1.0)
            elif IDK is not None and typ != "end":   # 인트로 로고 → 오른쪽 위 고정 (2026-11-04)
                if k == IDK and u >= x["dur"] - DOCK_T: dock_logo(im, clamp((u - (x["dur"] - DOCK_T)) / (DOCK_T - .05)))
                elif k > IDK: dock_logo(im, 1.0, .92)
            # 4) 진행 막대 · 출처 · 자막 (화면 위에)
            ACC_ = (255, 77, 109) if D2[0] else (226, 192, 120); ACC2_ = (200, 200, 205) if D2[0] else (200, 180, 140); WHITE_ = (255, 255, 255)
            d = AD(im)
            bars = max(bars, amt)
            if bars < 1:
                a_ = 1 - bars; d.rectangle([0, 0, W, 5], fill=(30, 24, 18, int(160 * a_))); d.rectangle([0, 0, int(W * (x["start"] + u) / total), 5], fill=(*(WHITE_ if D2[0] else GOLD), int(255 * a_)))
                if RM and (k > IDK if IDK is not None else x["start"] + u >= RM[0][0] - .01) and typ != "end":
                    tn = x["start"] + u; ci_ = max([j for j, (t_, _) in enumerate(RM) if t_ <= tn + .01], default=-1)
                    for t_, _ in RM: d.rectangle([int(W * t_ / total) - 1, 0, int(W * t_ / total) + 1, 11], fill=(232, 226, 212, int(200 * a_)))
                    # 2026-11-16 대표님: 퍼즐 장면은 화면 안 장 제목과 목차가 겹친다 → 퍼즐 컷으로 여는 장은 목차를 띄우지 않는다
                    # 2026-11-14 대표님: 장 제목은 책 목차처럼 명사형. 장이 바뀔 때 3초간 전체 목차, 그 뒤엔 '번호 · 지금 장 · 다음 장' 한 줄
                    t_in = tn - RM[ci_][0] if ci_ >= 0 else 99
                    c0 = (sc["v"].get("cuts") or [{}])[0].get("lib", "") if t_in < 3.4 else ""
                    toc_a = 0.0 if (D2[0] or "_fx_" in c0 or "puzzle_" in c0 or sc["v"].get("ident")) else clamp(min(t_in / .35, (3.2 - t_in) / .4))
                    if toc_a > 0 and ci_ >= 0:
                        x0, y0, w0, rh = 56, 34, 660, 44
                        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = AD(ov)
                        od.rounded_rectangle([x0, y0, x0 + w0, y0 + 60 + rh * len(RM)], 18, fill=(8, 18, 36, 205), outline=(*ACC_, 90), width=2)
                        od.text((x0 + 28, y0 + 20), "목차", font=F("Bold", 22), fill=(*ACC_, 255))
                        for j, (_, nm) in enumerate(RM):
                            yy = y0 + 58 + j * rh
                            if j == ci_:
                                od.rounded_rectangle([x0 + 14, yy - 4, x0 + w0 - 14, yy + rh - 8], 10, fill=(*ACC_, 40)); od.rectangle([x0 + 14, yy - 4, x0 + 19, yy + rh - 8], fill=(*ACC_, 255))
                                cc, ff, nc = (244, 237, 220, 255), F("ExtraBold", 27), (*ACC_, 255)
                            elif j < ci_: cc, ff, nc = (150, 158, 172, 200), F("SemiBold", 25), (150, 158, 172, 200)
                            else: cc, ff, nc = (232, 226, 212, 215), F("SemiBold", 25), (*ACC2_, 210)
                            od.text((x0 + 34, yy + 4), f"{j + 1:02d}", font=F("Bold", 22), fill=nc); od.text((x0 + 82, yy + 2), nm, font=ff, fill=cc)
                        if toc_a < 1: ov.putalpha(ov.getchannel("A").point(lambda v: int(v * toc_a)))
                        im.paste(ov, (0, 0), ov); d = AD(im)
                    la_ = a_ * (1 - toc_a)
                    if la_ > 0:
                        fx_ = 60; y_ = 22
                        segs = ([(f"{ci_ + 1:02d}/{len(RM):02d}", ACC_, F("Bold", 32)), (RM[ci_][1], (246, 246, 246), F("ExtraBold", 35))] if ci_ >= 0 else []) \
                             + ([("NEXT", ACC2_, F("Bold", 26)), (RM[ci_ + 1][1], ACC2_, F("SemiBold", 30))] if ci_ + 1 < len(RM) else [])   # 2026-11-17 대표님: 왼쪽 위 목차 글씨 키움
                        by_ = y_ + 36   # 2026-11-18 대표님 "NEXT 다음 항목 정렬 깔끔하게, 아예 일렬로" → 글자 크기가 달라도 한 기준선(baseline)에 맞추고, 현재 장과 NEXT 사이에 얇은 세로선
                        for j, (tx_, col_, fr_) in enumerate(segs):
                            if j == 2:
                                fx_ += 10; d.line([(fx_, by_ - 24), (fx_, by_ + 2)], fill=(200, 200, 205, int(150 * la_)), width=2); fx_ += 22
                            d.text((fx_ + 2, by_ + 2), tx_, font=fr_, fill=(0, 0, 0, int(150 * la_)), anchor="ls"); d.text((fx_, by_), tx_, font=fr_, fill=(*col_, int(240 * la_)), anchor="ls")
                            fx_ += int(d.textlength(tx_, font=fr_)) + 16
            foot = " · ".join([q for q in [src, (f"데이터 {asof} 기준" if asof else "")] if q])
            if foot and not D2[0]:   # v2: 화면 출처 표기 없음 (설명란에)
                fy = H - 40 if amt <= 0 else H - 40
                d.text((62, fy + 2), foot, font=F("Medium", 21), fill=(0, 0, 0, 150)); d.text((60, fy), foot, font=F("Medium", 21), fill=(232, 226, 212, 230))
            cur = next((l for l in reversed(x["lines"]) if u >= l[0] - .05), None)
            if D2[0]:
                if cur and u <= cur[0] + cur[1] + .25 and typ != "end" and not sc["v"].get("ident") and cur[2] not in sc.get("_nosub", ()):   # 12/10 한 문장 카드 줄은 자막 끔(작업 프로세스로도 넘어가게 장면에 표시)   # 2026-11-16 21:34 대표: 자막은 항상 떠 있고 강조는 그 위에
                    sub_v2(im, cur[2], u - cur[0], cur[1])   # 2026-11-20 14:44 대표 "원음 자막이 왜 달라져, 다른 자막과 똑같이" → 원음·뉴스 구간도 같은 자막 틀
            elif cur and u <= cur[0] + cur[1] + .25 and typ != "end":
                subtitle2(im, cur[2], u - cur[0], cur[1], y=(H - 200) if sc["v"].get("cine") else (H - 160) - int(round(40 * bars)))   # 2026-11-16 대표님: 인트로 자막이 하단 띠와 겹침 → 극장 띠 바로 위로   # 2026-11-03 대표님: 시네마틱 구간 자막은 확 올리고, 본편부터 원래 자리
            if _want: enc.stdin.write(np.asarray(im.convert("RGB")).tobytes()); fi += 1
            if i == n - 1: last_fr = np.asarray(fr, np.float32)
            if i == n - 1:
                last_tex = tex if I["mode"] != "title" else nb.page_title(fill(sc["v"].get("text", ""), V), fill(sc["v"].get("sub", ""), V), I["ci"] + 1, 99)[0]
            last_pose = pose
        prev_tex = last_tex; prev_pose = last_pose; prev_fr = last_fr; prev_full = I["full"]
        el = (dt.datetime.now() - t0_clock).total_seconds()
        print(f"  장면 {k + 1}/{len(timeline)} {typ}/{I['mode']} {x['dur']:.1f}초 · 누적 {el / 60:.1f}분", flush=True)
    finish(spec, V, timeline, total, enc, tmp, wav, out, data)



def _env(n, a=.004, r=.25):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))


def sfx_hit(level=.07, seed=0):
    """컷이 바뀔 때 짧은 타격음: 낮은 쿵 + 아주 짧은 잡음 (2026-11-03 대표님: 훅은 시네마틱한 효과음이 중요)"""
    n = int(SR * .6); t = np.arange(n) / SR; rng = np.random.default_rng(seed)
    f = 62 * np.exp(-t * 6) + 38; body = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .18)
    nz = rng.standard_normal(n) * _env(n, .001, .03) * .35
    return ((body + nz) * level).astype(np.float32)


def sfx_riser(dur=1.2, level=.05, seed=0):
    """인트로 직전 올라가는 소리: 걸러진 잡음이 점점 커지고 밝아진다"""
    from scipy import signal as _sg
    n = int(SR * dur); rng = np.random.default_rng(seed); x = rng.standard_normal(n).astype(np.float32); t = np.linspace(0, 1, n)
    lo = _sg.lfilter([.03], [1, -.97], x); hi = _sg.lfilter([.25], [1, -.75], x)
    out = lo * (1 - t) + hi * t
    return (out / (np.abs(out).max() + 1e-9) * (t ** 1.6) * level).astype(np.float32)


def sfx_chime(level=.05):
    """엔딩 화면이 열릴 때 맑은 종소리 한 번"""
    n = int(SR * 2.2); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t) * w for f, w in ((880, 1), (1320, .5), (1760, .25))) * _env(n, .005, .7)
    return (y / 1.75 * level).astype(np.float32)


def sfx_kick(level=.05, seed=0):
    """박자마다 낮게 울리는 킥 (영화 예고편 맥박)"""
    n = int(SR * .5); t = np.arange(n) / SR; f = 120 * np.exp(-t * 28) + 46
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .16) * level).astype(np.float32)


def sfx_bass(level=.15, f=55.0):
    """박자마다 짧은 베이스음 (사인 + 2배음, 빠르게 줄어든다)"""
    n = int(SR * .45); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t)) * _env(n, .004, .22)
    return (y / 1.35 * level).astype(np.float32)


def sfx_tick(level=.01, seed=0):
    n = int(SR * .05); rng = np.random.default_rng(seed); x = rng.standard_normal(n)
    from scipy import signal as _sg
    x = _sg.lfilter([1, -1], [1, -.6], x)
    return (x / (np.abs(x).max() + 1e-9) * _env(n, .0005, .012) * level).astype(np.float32)


def sfx_ping(level=.045):
    """알림 소리: 맑은 두 음이 짧게 (2026-11-28 대표 "카톡 올라갈 때 띵띵 효과음")"""
    n = int(SR * .5); t = np.arange(n) / SR; k = int(SR * .075)
    y = np.sin(2 * np.pi * 1318.5 * t) * _env(n, .002, .09); y2 = np.sin(2 * np.pi * 1760 * t) * _env(n, .002, .16)
    out = y.copy(); out[k:] += y2[: n - k]
    return (out / 1.4 * level).astype(np.float32)


def sfx_buzz(level=.04):
    """휴대폰 진동"""
    n = int(SR * .26); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 165 * t) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 27 * t))) * np.minimum(1, t / .01) * np.minimum(1, (t[-1] - t) / .03)
    return (y * level).astype(np.float32)


def sfx_pop(level=.035):
    """말풍선·버튼이 뜰 때 짧은 톡"""
    n = int(SR * .12); t = np.arange(n) / SR; f = 520 + 900 * t / t[-1]
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .035) * level).astype(np.float32)


def sfx_alert(level=.04):
    """속보: 짧은 경고음 두 번"""
    n = int(SR * .5); t = np.arange(n) / SR; b = np.sin(2 * np.pi * 880 * t) * _env(n, .003, .06); k = int(SR * .15)
    out = b.copy(); out[k:] += b[: n - k]
    return (out * level).astype(np.float32)


def sfx_heart(level=.09):
    """심장 박동: 낮은 쿵-쿵 (2026-11-28 대표 "1인칭 생동감")"""
    n = int(SR * .7); t = np.arange(n) / SR
    b = np.sin(2 * np.pi * (58 * np.exp(-t * 9) + 42) * t) * _env(n, .004, .11); k = int(SR * .2); out = b.copy(); out[k:] += .7 * b[: n - k]
    return (out * level).astype(np.float32)


SFXK = {"heart": lambda: sfx_heart(), "heart2": lambda: sfx_heart(.14), "ping": lambda: sfx_ping(), "buzz": lambda: sfx_buzz(), "pop": lambda: sfx_pop(), "alert": lambda: sfx_alert(),
        "thud": lambda: sfx_hit(.045), "tick": lambda: sfx_tick(.035), "chime": lambda: sfx_chime(.04)}


def sfx_braam(level=.12):
    """밸류노트 로고가 뜰 때 웅장한 저음 화음 + 맑은 위 음 (2026-11-03 대표님: 약간 웅장한 효과음)"""
    from scipy import signal as _sg
    n = int(SR * 3.2); t = np.arange(n) / SR
    saw = lambda f: 2 * ((t * f) % 1) - 1
    low = sum(saw(f) * w for f, w in ((55, 1), (82.41, .7), (110, .5), (164.8, .25)))
    low = _sg.lfilter(*_sg.butter(2, 900 / (SR / 2)), low) * np.minimum(1, t / .06) * np.exp(-t / 1.4)
    shine = sum(np.sin(2 * np.pi * f * t) * w for f, w in ((659.3, .5), (987.8, .3), (1318.5, .18))) * np.minimum(1, t / .25) * np.exp(-t / 1.8)
    y = low / (np.abs(low).max() + 1e-9) + shine * .35
    return (y / (np.abs(y).max() + 1e-9) * level).astype(np.float32)


HOOK_STYLE = ["drive"]   # spec "hook": {"style": "drive"|"house"|"hybrid"}


def hook_bed(n, timeline):
    """훅 전용 음악: 박자마다 킥, 8분음표 틱, 낮은 드론, 컷·장면이 바뀌는 박자에 강한 타격, 인트로 직전 상승음, 로고에 웅장한 소리.
    테마곡은 이 구간에서 쉬고 인트로가 끝나며 들어온다. 반환: (베드 신호, 인트로가 끝나는 시각)"""
    bed = np.zeros(n, np.float32)
    def add(at, x):
        i = int(at * SR)
        if 0 <= i < n: bed[i:i + len(x)] += x[: max(0, n - i)]
    idt = next((x for x in timeline if x["sc"]["v"].get("ident")), None)
    if idt is None: return bed, 0.0
    bt = idt["sc"]["v"].get("_beat") or .625; h0 = idt["start"]; h1 = idt["start"] + idt["dur"]
    strong = set()
    for x in timeline:
        if x["start"] >= h0: break
        strong.add(round(x["start"] / bt))
        for e in cut_edges(x["sc"]["v"], x["dur"]): strong.add(round((x["start"] + e) / bt))
    ip = _music_file("intro")
    if ip:   # 2026-11-07 대표님: 훅은 Dramatic Hip Hop(I1) 녹음곡 그대로 — 인트로가 끝나면 2초에 걸쳐 빠진다
        x = _decode(ip, 1)[:, 0]
        if MUSIC.get("intro_offset") is not None: x = x[int(float(MUSIC["intro_offset"]) * SR):]   # 곡의 첫 박을 0초에 맞춘다 → 컷·박자 효과가 음악 박자 위에 떨어진다
        else: lv = np.abs(x); i0 = int(np.argmax(lv > .01)) if (lv > .01).any() else 0; x = x[i0:]
        if MUSIC.get("end_on_logo") and D2[0]:   # 2026-11-16 v2 인트로: 곡은 이어지되 로고가 뜨는 동안 작아지고(덕킹), 효과음이 따로 들린다
            m = min(n, len(x), int(h1 * SR)); bed[:m] = x[:m]
            tt_ = np.arange(m) / SR; dk = np.interp(tt_, [0, h0 + .2, h0 + .9, h1 - 1.0, h1], [1, 1, .25, .25, 0]).astype(np.float32); bed[:m] *= dk
            import vn2; st_ = vn2.intro_sfx_times(h1 - h0)
            add(h0 - 1.3, sfx_riser(1.3, .07, seed=3))
            add(h0 + st_["whoosh"], NBK_whoosh(1.0, .08)); add(h0 + st_["boom"], NBK_boom(.22)); add(h0 + st_["chime"], sfx_chime(.06))
            fi = int(SR * .3); bed[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
            return bed, h1
        if MUSIC.get("end_on_logo"):   # 2026-11-07 대표님: 음악이 로고에서 끝나게 — 로고 첫 박에서 곡을 끊고, 곡에서 가장 센 타격 한 번 + 웅장한 울림이 로고 끝까지 잦아든다
            i0 = int(h0 * SR); m = min(n, len(x), i0); bed[:m] = x[:m]
            g = int(.03 * SR); bed[max(0, i0 - g):i0] *= np.linspace(1, 0, min(g, i0), dtype=np.float32)
            fr = 1024; seg = x[: min(len(x), int(40 * SR))]; e = np.array([np.sum(seg[j:j + fr] ** 2) for j in range(0, len(seg) - fr, fr // 2)])
            on = np.maximum(0, np.diff(e)); j = int(np.argmax(on)) * (fr // 2)   # 곡 앞 40초에서 가장 세게 치는 순간
            L = max(1, int((h1 - h0 + .6) * SR)); st = x[j: j + L].copy()
            if len(st) < L: st = np.pad(st, (0, L - len(st)))
            st *= np.exp(-np.arange(L) / SR / 1.6).astype(np.float32) * 1.3   # 11/7 검수: .75초면 로고 중간에 소리가 비어 → 1.6초로 길게 울린다
            bed[i0:i0 + L] += st[: max(0, n - i0)]
            add(h0 - 1.3, sfx_riser(1.3, .09, seed=3)); add(h0, NBK_boom(.2)); add(h0 + .05, sfx_braam(.3))
            add(h1 - DOCK_T, NBK_whoosh(.8, .06))   # 로고가 오른쪽 위로 날아갈 때 쉭
            fi = int(SR * .3); bed[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
            return bed, h1
        m = min(n, len(x), int((h1 + 2.0) * SR)); bed[:m] = x[:m]
        f0 = int(h1 * SR); f1 = min(m, int((h1 + 2.0) * SR))
        if f1 > f0: bed[f0:f1] *= np.linspace(1, 0, f1 - f0, dtype=np.float32)
        bed[f1:] = 0; fi = int(SR * .3); bed[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
        return bed, h1
    import hookmusic as HM   # 2026-11-03 대표님 3차: 합성음 전부 빼고 녹음된 피아노 샘플로 (hookmusic.py)
    bed = HM.make_bed(n, SR, bt, strong, h0, h1, style=HOOK_STYLE[0])
    return bed, h1


def NBK_boom(level):
    import notebook as NBK
    return NBK.boom(SR, level=level, seed=5)


def NBK_whoosh(dur, level):
    import notebook as NBK
    return NBK.whoosh(SR, dur, level=level, seed=5)


def cut_edges(v, dur):
    """cuts_source 와 같은 계산으로 컷이 바뀌는 시각들"""
    cs = [c if isinstance(c, dict) else {"lib": c} for c in v.get("cuts", [])]
    if not cs: return []
    if v.get("_hits") is not None and not any(c.get("d") for c in cs): return hit_bounds(v["_hits"], len(cs))
    if v.get("_beat") and not any(c.get("d") for c in cs):
        bt = v["_beat"]; B = max(1, int(round(dur / bt))); n = len(cs)
        return [max(1, int(round(i * B / n))) * bt for i in range(1, n)]
    fixed = sum(float(c["d"]) for c in cs if c.get("d")); free = [c for c in cs if not c.get("d")]
    each = max(.5, (dur - fixed) / len(free)) if free else 0; t = 0.0; out = []
    for c in cs[:-1]: t += float(c.get("d") or each); out.append(t)
    return out


ENDSCREEN_SEC = [0.0]


def split_end(spec):
    # 2026-11-03 대표님: 엔딩은 [관련 사진 한 장 더 → 엔딩 화면 · 구독/좋아요/알림은 그 말을 할 때]. 인사 제목만 띄워 둔 채 공백이 길면 안 된다.
    # → 끝 장면에서 '구독'을 말하기 전 이야기 문장은 앞쪽 사진 장면(전체 화면)으로 떼어 낸다. 사진은 v.closing_photo, 없으면 v.backdrop.
    sc_ = spec["scenes"]
    for i_, e_ in enumerate(sc_):
        if e_["v"].get("type") != "end": continue
        e_["v"].pop("title", None)
        k_ = next((j for j, l in enumerate(e_["lines"]) if "구독" in l), 0)
        ph_ = e_["v"].get("closing_photo") or e_["v"].get("backdrop")
        if k_ > 0 and ph_:
            en_ = e_.get("en") or [""] * len(e_["lines"])
            sc_.insert(i_, {"v": {"type": "media", "lib": ph_, "full": True, "wash": "none"}, "lines": e_["lines"][:k_], "en": en_[:k_], "asof": False, "src": e_.get("src", "")})
            e_["lines"] = e_["lines"][k_:]; e_["en"] = en_[k_:]
            def _shift(at):
                if isinstance(at, str) and ":" in at and at.split(":", 1)[0].isdigit(): n_, w_ = at.split(":", 1); return f"{max(0, int(n_) - k_)}:{w_}"
                return at
            v_ = e_["v"]
            if v_.get("btn_at"): v_["btn_at"] = [_shift(x) for x in v_["btn_at"]]
            if v_.get("sub_at"): v_["sub_at"] = _shift(v_["sub_at"])
            if isinstance(v_.get("next"), dict) and v_["next"].get("at"): v_["next"]["at"] = _shift(v_["next"]["at"])
            if isinstance(v_.get("note"), dict) and v_["note"].get("at"): v_["note"]["at"] = _shift(v_["note"]["at"])
        break
    return spec




def preflight(spec):
    """2026-11-12 대표님: 규칙을 글로만 두지 말고 렌더가 막는다.
    ① 윤석열 전 대통령 사진(출처 제목에 이름이 있는 파일)은 어떤 장면에도 못 쓴다 — 있으면 렌더 중단
    ② 자막·화면 글자 중 글꼴에 없는 글자(예: 지몐의 '몐')가 있으면 빈칸으로 나오므로 렌더 중단"""
    import re as _re
    lib = os.path.join(ROOT, "scripts", "blog", "media", "lib"); errs = []
    try: cr = json.load(open(os.path.join(lib, "commons_credits.json"), encoding="utf-8"))
    except Exception: cr = {}
    ban = _re.compile(r"yoon|suk[- ]?yeol|윤석열|vsecret_50745|vsecret_50747|vhacker_46627|vwallstreet_3051|vnews_28293|vanalytics_41277|vanalytics_41278|vcomputer_9757|vcomputer_50748", _re.I)   # 2026-11-21 대표: 욕설 문구 간판·그린스크린·유튜브 통계 화면·의미 없는 코드 화면 금지(L261121e)   # 2026-11-16 대표님: 훅에 가면 쓴 해커 영상이 0.5초 튀어나옴 → 가면·복면 얼굴 소재 금지
    texts = []
    for i, sc in enumerate(spec.get("scenes", [])):
        for c in (sc.get("v") or {}).get("cuts", []) or []:
            n = c.get("lib") if isinstance(c, dict) else c
            if n and (ban.search(n) or ban.search(json.dumps(cr.get(n, {}), ensure_ascii=False))): errs.append(f"장면 {i}: 금지 인물 사진 {n}")
        texts += sc.get("lines", []) + [str(sc.get("src", ""))]
        for b in sc.get("sketch", []) or []: texts += [str(b.get(k, "")) for k in ("text", "sub")] + [str(x) for r in (b.get("rows") or []) for x in (r if isinstance(r, list) else [r])] + [str(x) for x in (b.get("cols") or [])]
    fd = os.path.join(ROOT, "scripts", "reels", "fonts"); miss = set()
    for w in ("Bold", "SemiBold", "Heavy"):   # 글꼴 목록에 있어도 모양이 비어 있는 글자가 있다(SUIT '몐') → 실제로 그려 보고 잉크가 없으면 빈칸
        try: f_ = ImageFont.truetype(os.path.join(fd, f"SUIT-{w}.ttf"), 40)
        except Exception: continue
        for ch in {ch for t in texts for ch in t if ch.strip() and ord(ch) > 127}:
            if f_.getmask(ch).getbbox() is None: miss.add(ch)
    if miss: errs.append("글꼴에서 빈칸으로 나오는 글자: " + " ".join(sorted(miss)))
    # 2026-11-17 대표님: Pixabay 'Content ID 등록 표시 없음'만 보고 고른 곡이 유튜브 소유권 주장을 받음(수익 창출 제한) → 걸린 곡·같은 작곡가 곡은 렌더가 막는다
    #   samples3/I2·I5 BerryDeep(Epical Hip-Hop) · samples3/H6 Easy_Eva(House - July) · samples5/M1·samples6/N1 AtlasAudio(Dawn Keys 매칭)
    _mban = _re.compile(r"samples3/(I2|I5|H6)_|samples5/M1_|samples6/N1_")
    _mus = spec.get("music") or {}
    for _f in [_mus.get("intro") or ""] + list(_mus.get("bed") or []) + ([_mus["bed"]] if isinstance(_mus.get("bed"), str) else []):
        if isinstance(_f, str) and _mban.search(_f): errs.append(f"저작권 소유권 주장 받은 음악 사용 금지: {_f}")
    # 2026-11-12 대표 "왜 이런 현상이 계속 무한 반복돼" → 규칙을 기억에 맡기지 않고 막는다 (11/12 이후 원고)
    _m = _re.search(r"(\d{6})", spec.get("id", "")); _d = int(_m.group(1)) if _m else 0
    if _d >= 261112:
        _seen = {}
        for i, sc in enumerate(spec.get("scenes", [])):
            for c in (sc.get("v") or {}).get("cuts", []) or []:
                n = c.get("lib") if isinstance(c, dict) else c
                if isinstance(c, dict) and c.get("crop"): continue   # 2026-11-27: 같은 사진의 다른 부분을 당긴 컷은 반복이 아니다
                if n and not n.startswith("globe_"): _seen.setdefault(n, []).append(i)
        for n, ix in _seen.items():
            if len(ix) > 1: errs.append(f"같은 사진·영상 반복 {n} (장면 {ix})")
        # 2026-11-30 19:10 대표 "똑같은 사진 너무 오랫동안 쓴다 — 예전에 규칙 넣어 놨을 건데"(11/27 사진 한 장 4~5초) → 기억에 맡기지 않고 막는다
        if _d >= 261130:
            for i, sc in enumerate(spec.get("scenes", [])):
                _v = sc.get("v") or {}; _cs = _v.get("cuts", []) or []; _ls = sc.get("lines") or []
                if not _cs or not _ls or sc.get("sot"): continue
                _sec = [len(str(l)) / 7.5 + .45 for l in _ls]
                if _v.get("cut_by_line"):
                    _per = _sec[:len(_cs)] if len(_cs) >= len(_ls) else _sec[:len(_cs) - 1] + [sum(_sec[len(_cs) - 1:])]
                else: _per = [sum(_sec) / len(_cs)] * len(_cs)
                for c, t_ in zip(_cs, _per):
                    n = (c.get("lib") if isinstance(c, dict) else c) or ""
                    if n.lower().endswith((".png", ".jpg", ".jpeg")) and t_ > 7.0: errs.append(f"사진 한 장을 약 {t_:.0f}초 씀(4~5초 규칙) 장면 {i} {n} — 줄을 나누고 줄마다 컷을 바꿀 것")
        # 2026-11-12 12:18 대표: 애니메이션(수채화·스케치) 그림은 이제 톤이 안 맞는다 → 새 그림은 실사만. 옛 그림은 꼭 필요할 때만 컷에 "allow_anim": true
        _anim = _re.compile(r"watercolor|sketch|ink wash|illustration|hand-drawn|painting|pen and ink", _re.I)
        for i, sc in enumerate(spec.get("scenes", [])):
            for c in (sc.get("v") or {}).get("cuts", []) or []:
                n = c.get("lib") if isinstance(c, dict) else c
                if not n or not n.startswith("il_") or (isinstance(c, dict) and c.get("allow_anim")): continue
                jp = os.path.join(lib, n.rsplit(".", 1)[0] + ".json")
                try: pr = open(jp, encoding="utf-8").read()
                except Exception: pr = ""
                if _anim.search(pr): errs.append(f"장면 {i}: 애니메이션풍 그림 {n} — 실사로 새로 만들거나 꼭 필요하면 allow_anim")
        sys.path.insert(0, os.path.join(ROOT, "scripts")); import script_words   # 2026-11-12 대표: 원고 어색한 말·소수점 금액 검수
        errs += script_words.check_lines([(i, l) for i, sc in enumerate(spec.get("scenes", [])) for l in sc.get("lines", [])]
                                         + [(i, str(b.get(k_, ""))) for i, sc in enumerate(spec.get("scenes", [])) for b in sc.get("sketch", []) or [] for k_ in ("title", "text", "sub") if b.get(k_)])   # 2026-11-17 대표: 화면 표 제목('1,200조 원이 지나가는 길')도 검수
        _ban = ["몫", "디레이팅", "리레이팅", "멀티플", "펀더멘털"]
        _tt = [("제목", spec.get("title", ""))] + [(f"썸네일 {a.get('key')}안 제목", a.get("title", "")) for a in spec.get("ab_sets", []) or []]
        for nm, tx in _tt:
            if tx and not _re.search(r"\d", tx) and not (spec.get("title_by_owner") and tx == spec.get("title")): errs.append(f"{nm}에 숫자가 없습니다: {tx}")   # 2026-11-19: 대표가 직접 정한 제목(덮어쓰기 금지)은 예외
            for w in _ban:
                if w in tx: errs.append(f"{nm}에 시청자가 모르는 분석 용어 '{w}': {tx}")
    if errs: raise SystemExit("렌더 전 점검 실패 — " + " / ".join(errs))


def main():
    spec_path = sys.argv[1]; fake = "--fake-voice" in sys.argv
    spec = json.load(open(spec_path, encoding="utf-8"))
    for _sc in spec.get("scenes", []):   # 2026-11-21 r180 ③ 기본값: 뉴스 원음(news + sot_ 클립)은 66%로 줄여 위에 — 방송 띠·이름표·자막 겹침 방지(스펙에 news_scale 이 없어도)
        _v = _sc.get("v") or {}
        if _sc.get("news") and "news_scale" not in _v and any(str(c.get("lib") if isinstance(c, dict) else c).startswith("sot_") for c in (_v.get("cuts") or [])): _v["news_scale"] = 0.66
    VOICE_SPEED[0] = min(1.15, max(.95, float(spec.get("voice_speed", 1.07))))
    PHOTO_LIFT[0] = min(1.4, max(1.0, float(spec.get("photo_lift", 1.0))))
    PHOTO_STILL[0] = bool(spec.get("photo_still"))
    preflight(spec); global DOC_OVERLAY, DOCFX; DOC_OVERLAY = spec.get("overlay") == "doc"; D2[0] = spec.get("design") == "v2"; HOOK_STYLE[0] = (spec.get("hook") or {}).get("style", "drive"); MUSIC.clear(); MUSIC.update(spec.get("music") or {}); IDENT_FX[0] = bool((spec.get("hook") or {}).get("ident_fx"))
    import docfx as DOCFX; DOCFX.set_design2(D2[0]); data = json.load(open(spec_path.replace(".json", ".data.json"), encoding="utf-8")); V = data["vars"]; CV.update(V)
    set_look(spec.get("look"))
    out = os.path.join(ROOT, "social", "youtube", spec["id"]); os.makedirs(out, exist_ok=True)
    R.BG = R.bg_gradient(); R.LOGO = Image.open(os.path.join(HERE, "assets", "logo.png")).convert("RGBA")
    R.ICON = Image.open(os.path.join(HERE, "assets", "icon.png")).convert("RGBA"); R.ICON_S = R.ICON.resize((220, 220), Image.LANCZOS)
    wm = R.LOGO.crop((0, 0, R.LOGO.width, 120))  # 로고 이미지의 작은 한글은 잘라 내고, 아래에 '밸류노트'를 크게 직접 쓴다
    logo_light = wm.resize((int(wm.width * .42), int(wm.height * .42)), Image.LANCZOS)
    # 밝은 배경용 로고: 밝은 글자를 네이비로
    arr = np.asarray(logo_light).copy(); lum = arr[..., :3].mean(-1); m = (lum > 200) & (arr[..., 3] > 0); arr[m, :3] = NAVY; logo_dark = Image.fromarray(arr)
    _ch = [sc for sc in spec["scenes"] if sc.get("chapter")]
    CHAPS[:] = [sc["chapter"] for sc in _ch][(0 if (_ch and _ch[0]["v"]["type"] == "title") else 1):]  # 첫 장(도입)은 목차에서 뺀다 · 2026-11-04 대표님: 첫 장이 제목 페이지면 PART 01부터 (내레이션 '세 번째 장면' = PART 03)
    for sc in spec["scenes"]:
        img = sc["v"].get("img")
        if img:
            p = os.path.join(out, "shot_" + img.replace(":", "_") + ".png")
            if os.path.exists(p): SHOTS[img] = Image.open(p).convert("RGB")
            for k in ("list", "value", "brief", "port"):
                q = p.replace(".png", "_" + k + ".png")
                if os.path.exists(q): SHOTS[img + ":" + k] = Image.open(q).convert("RGB")
    split_end(spec)
    NOSUB.clear()
    for sc_ in spec["scenes"]:
        for b_ in sc_.get("sketch", []) or []:
            if b_.get("kind") == "card" and sc_.get("lines"):
                for l_ in sc_["lines"]:
                    if any(k_ and k_ in l_ for k_ in [b_.get("say"), b_.get("until_say")] + b_.get("rows", [])): NOSUB.add(l_); sc_.setdefault("_nosub", []).append(l_)
    # 1) 음성
    if not fake: from tts import speak
    timeline = []; t = 0.0; audio = []; TLOG = []
    SOT_IV = []; SOT_MUSIC_DB[0] = []
    BEAT = (60.0 / float(spec["hook"]["bpm"])) if spec.get("hook", {}).get("bpm") else 0.0   # 2026-11-03 대표님: 훅은 음악 박자에 맞춰 컷이 딱딱 바뀌어야 의미가 있다
    for sc in spec["scenes"]:
        lines = []
        for l in sc["lines"]:
            if l.startswith("?"):
                try: lines.append(fill(l[1:], V))
                except KeyError: print("  선택 문장 생략:", l[:40])
            else: lines.append(fill(l, V))
        if not lines and sc["v"].get("ident"):   # 2026-11-03 밸류노트 인트로: 말 없이 2.6초
            dur = float(sc.get("dur", 2.6))
            if BEAT: sc["v"]["_beat"] = BEAT   # 시작은 박자 위(앞 장면이 맞춰 둠), 길이는 그대로 — 2026-11-03 대표님: 로고는 2.5초 → 2.7초로 살짝 천천히
            timeline.append({"sc": sc, "start": t, "dur": dur, "lines": []}); t += dur; continue
        if not lines: print("  문장이 없어 장면 생략:", sc["v"]["type"]); continue
        lt = []; u = sc.get("lead", .25) if (timeline or "lead" not in sc) else max(.5, sc["lead"])   # 첫 장면은 검은 화면에서 떠오를 시간 최소 0.5초
        if spec.get("world") == "notebook" and "lead" not in sc:   # 2026-10-28 운영자: 인트로·장 전환은 시네마틱하게 → 말 앞에 화면만 흐르는 구간
            if not timeline: u = 1.1                                  # 오프닝: 검은 화면에서 떠오르며 제목이 뜰 시간
            elif sc.get("chapter") and sc["v"]["type"] == "title": u = 1.15   # 장 제목: 카메라가 물러나 페이지가 넘어가고 제목이 떠오를 시간
        SOT = sc.get("sot")   # 2026-11-19 대표(r178): 원음 그대로(더빙 없이) + 한글 자막. lines = 자막(번역), 소리는 클립 원음
        if SOT:
            spth = os.path.join(ROOT, "scripts", "blog", "media", "lib", SOT["clip"])
            if not os.path.exists(spth): raise SystemExit(f"원음 클립 없음: {SOT['clip']} — 원음 없이 렌더하지 않음(r178)")
            sd = float(SOT["dur"])
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SOT.get("start", 0)), "-i", spth, "-t", f"{sd:.2f}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.float32).copy(); x = np.pad(x, (0, max(0, int(sd * SR) - len(x))))[:int(sd * SR)]
            x = x * (float(SOT.get("rms", .085)) / (float(np.sqrt(np.mean(x ** 2))) + 1e-9)); n_ = len(x); tt = np.arange(n_) / SR
            x = (x * np.clip(tt / .06, 0, 1) * np.clip((sd - tt) / .3, 0, 1)).astype(np.float32)
            audio.append((t + u, x)); tot = sum(len(l) for l in lines) or 1; u0 = u
            SOT_IV.append((t + u, t + u + sd))   # 2026-11-19 대표: 원음 구간은 BGM 덕킹
            if SOT.get("at") and len(SOT["at"]) == len(lines):   # 2026-11-22 대표 23:26 "말하기도 전에 자막이 보이고 이미 넘어가 버린다": 줄마다 실제 말하는 구간(클립 안 초)
                for (a_, d_), l in zip(SOT["at"], lines): lt.append((u + float(a_), float(d_), l))
            else:
                for l in lines: d_ = sd * len(l) / tot; lt.append((u0, d_, l)); u0 += d_
            u += sd + R.GAP; dur = u + sc.get("hold", .35)
            timeline.append({"sc": sc, "start": t, "dur": dur, "lines": lt}); t += dur; continue
        DUB = sc.get("dub")   # 2026-11-16 대표님: 인터뷰 원음 2~3초 → 원음은 작게 깔고 다른 성우가 한국어 더빙
        if DUB: u = max(u, float(DUB.get("orig", 2.5)) + .15)
        _pa = sc.get("pause_after") or {}   # 2026-11-26 대표 "인용 뒤 한 템포 쉬고": 줄 번호 → 그 줄 뒤에 더 쉬는 초
        for _li, l in enumerate(lines):
            if DUB and not fake: a = dub_voice(l, DUB.get("voice", "seongho"), DUB.get("person") or next((b_.get("text") for b_ in sc.get("sketch", []) if b_.get("kind") == "lower"), None))
            else: a = np.zeros(int(len(l) / 9.2 * SR), np.float32) if fake else clean_voice(l, speak)
            lt.append((u, len(a) / SR, l)); audio.append((t + u, a)); u += len(a) / SR + R.GAP + float(_pa.get(str(_li), 0))
        dur = u + sc.get("hold", .35)
        if sc.get("dur"): dur = max(dur, float(sc["dur"]))   # 2026-11-17: 인트로 로고에 한 마디를 넣어도 로고 길이(5초)는 지킨다
        if DUB:
            dur = max(dur, float(DUB.get("min", 0))); audio.append((t, dub_orig(DUB, dur, [x_ for _, x_ in audio[-len(lines):]])))
            SOT_IV.append((t, t + dur))   # 2026-11-19 대표 v5: 원음+더빙 장면도 배경음악을 낮춘다
        HITS = MUSIC.get("hits") or []
        if sc["v"].get("cut_by_line"): sc["v"]["_lines_at"] = [l_[0] for l_ in lt]
        elif any(isinstance(c_, dict) and c_.get("word") for c_ in sc["v"].get("cuts", [])): sc["v"]["_lt"] = [(l_[0], l_[1], l_[2]) for l_ in lt]   # 2026-11-27 대표 "집이란 말과 동시에 사진을 딱": 컷이 그 낱말을 말하는 순간에 바뀐다   # 2026-11-19 v6: 줄마다 컷 (박자 컷보다 우선)
        elif HITS and sc["v"].get("cine"):   # 2026-11-07 13:48 대표님: 자잘한 박자마다 흔들지 말고, 큰 베이스가 '쿵' 할 때(3~6초마다)만 사진·영상을 바꾼다
            # 14:27 대표님: 사진 전환에 맞추려고 말을 멈추지 말 것 — 장면 길이는 말 길이 그대로, 장면 안에서 큰 베이스가 오면 그때만 사진을 바꾼다
            hs = [h - t for h in HITS if t + .3 < h < t + dur - .3]; sc["v"]["_hits"] = hs or None; sc["v"]["_beat"] = BEAT or .5   # 2026-11-27 대표 "한 사진 4~5초 넘게 쓰지 말 것": 박자가 없는 장면(인트로 뒤)은 여러 장을 고르게 나눈다
            if hs and len(sc["v"].get("cuts", [])) > len(hs) + 1 and not any(isinstance(c_, dict) and c_.get("d") for c_ in sc["v"]["cuts"]): sc["v"] = dict(sc["v"], cuts=sc["v"]["cuts"][:len(hs) + 1])   # 2026-11-12: 길이를 정한 컷(지구본 3.6초 → 무대 사진)은 남긴다
        elif BEAT and sc["v"].get("cine"):   # 장면 끝을 다음 박자에 맞춘다 → 장면이 바뀌는 순간이 늘 박자 위
            unit = BEAT * (4 if (spec.get("hook") or {}).get("cut", "bar" if HOOK_STYLE[0] == "basstaiko" else "beat") == "bar" else 1)
            # 2026-11-04 19:01 대표님 "다(★)다다다 다다다다 — 별 친 박자(마디 첫 박, 베이스가 제일 센 곳)에 사진을 바꾸면 제일 자연스럽다"
            # → basstaiko 훅은 사진 전환을 마디 첫 박에만 둔다. 장면 끝도 다음 마디 첫 박으로, 마디 수보다 사진이 많으면 뒤 사진은 뺀다
            dur = math.ceil((t + dur) / unit - 1e-6) * unit - t; sc["v"]["_beat"] = unit
            if (spec.get("hook") or {}).get("pulse"): sc["v"]["_pulse"] = BEAT
            nb_ = max(1, int(round(dur / unit)))
            if unit > BEAT and len(sc["v"].get("cuts", [])) > nb_:
                print(f"  훅 마디 맞춤: 사진 {len(sc['v']['cuts'])}장 → {nb_}장 (마디 {nb_}개)"); sc["v"] = dict(sc["v"], cuts=sc["v"]["cuts"][:nb_])
        TLOG.append({"i": len(timeline), "start": round(t, 2), "lib": ((sc["v"].get("cuts") or [{}])[0].get("lib") if isinstance((sc["v"].get("cuts") or [{}])[0], dict) else ""), "lines": [[round(x_[0], 2), round(x_[1], 2), x_[2]] for x_ in lt]})   # 2026-11-27 대표 "말 맞춰 바꾸는 게 약간씩 엇박자" → 실제 말 시각을 남긴다
        if (sc.get("v") or {}).get("type") == "end" and not sc.get("endscreen"): sc["endscreen"] = 8   # 2026-12-05 대표 "엔딩 화면 위치·타이밍 항상 맞춰": 끝 화면이 5.5초뿐이라 최종 화면이 빠듯했다 → 끝 화면 최소 8초, 검게 닫지 않음
        if sc.get("endscreen"): dur = max(dur + .8, 8.0, float(sc["endscreen"])); ENDSCREEN_SEC[0] = round(dur, 1)   # 2026-11-03 대표님 "공백이 길었다": 20초 고정 대신 말 끝 + 0.8초 (유튜브 최종 화면 최소 5초는 지킴)
        timeline.append({"sc": sc, "start": t, "dur": dur, "lines": lt}); t += dur
    total = t
    try:   # 장면별 실제 말 시각 기록 (카드 강조·낱말 컷을 다음 렌더에서 정확히 맞출 때 씀)
        _od = out
        json.dump(TLOG, open(os.path.join(_od, "timeline.json"), "w"), ensure_ascii=False, indent=0)
    except Exception as _e: print("  타임라인 기록 실패:", _e)
    mix = np.zeros(int((total + 1) * SR), np.float32)
    for st, a in audio:
        i = int(st * SR); mix[i:i + len(a)] += a[: len(mix) - i]
    # 금색 펜 효과음: 펜이 선을 긋는 동안 부드러운 사각사각 소리 (2026-10-25 운영자: 듣기 좋은 정도로)
    for x in timeline:
        for pm in x["sc"].get("pen", []):
            t0 = x["start"] + at_time(pm.get("at"), x["lines"]); i = int(t0 * SR)
            sfx = pen_sound(pen_dur(pm) + .15, seed=int(t0 * 10)); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
    for x in timeline:   # 골드 라인: 장 제목에서 선을 긋는 소리 (들어올 때 한 번)
        if GL_SPINE and x["sc"]["v"]["type"] == "title" and x["sc"].get("chapter"):
            i = int((x["start"] + GL_IN0) * SR); sfx = pen_sound(GL_IN1 - GL_IN0 + .1, seed=int(x["start"] * 10), level=.028); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
    NBW = spec.get("world") == "notebook"   # 2026-10-27 운영자: 롱폼도 하나의 큰 노트로 (notebook.py)
    if NBW:
        import notebook as NBK
        nbc = spec.get("notebook", {}); cold = int(nbc.get("cold_open", 0)); stamps = nbc.get("stamps", {})
        for k, x in enumerate(timeline):
            if k and x["sc"].get("chapter") and x["sc"]["v"]["type"] == "title":   # 장이 바뀔 때 종이 넘기는 소리
                i = int((x["start"] + .02) * SR); sfx = NBK.flip_sound(SR, seed=k); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
            for tt in NBK.stamp_times(stamps.get(str(k))):   # 오프닝 타자기
                i = int((x["start"] + tt) * SR); sfx = NBK.type_tick(SR, seed=int(tt * 100) + k); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
        import sketch as SK
        def _add(at, sfx):
            i = int(at * SR)
            if 0 <= i < len(mix): mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
        for x in timeline:   # 2026-11-28 장면이 정한 효과음(알림·말풍선·속보·표 한 줄씩): sfx = [{"line": 줄, "at": 그 줄 시작 뒤 초, "k": 종류}]
            for e in x["sc"].get("sfx", []):
                ln = x["lines"]
                if not ln or e.get("k") not in SFXK: continue
                _add(x["start"] + ln[min(int(e.get("line", 0)), len(ln) - 1)][0] + float(e.get("at", 0)), SFXK[e["k"]]())
        # 2026-11-03 대표님: "처음 훅에는 시네마틱한 효과음이 중요, 중간중간 장면 전환·주제 넘어갈 때도, 아웃트로도"
        for k, x in enumerate(timeline):
            v_ = x["sc"]["v"]
            if v_.get("_beat"): continue   # 박자 맞춘 훅·인트로는 hook_bed 가 맡는다
            if v_.get("ident"):   # 밸류노트 인트로: 금선이 그어질 때 쉭, 로고가 뜰 때 낮은 울림
                _add(x["start"] + .15, NBK.whoosh(SR, .9, level=.05, seed=k)); _add(x["start"] + .75, NBK.boom(SR, level=.12, seed=k))
            elif v_.get("cine"):
                if k == 0: _add(x["start"] + .05, NBK.boom(SR, level=.13, seed=k))   # 첫 화면이 떠오를 때 낮은 울림
                else: _add(x["start"], sfx_hit(.08, seed=k))                          # 훅 장면이 바뀔 때 타격음
                for e in cut_edges(v_, x["dur"]): _add(x["start"] + e, sfx_hit(.06, seed=int(e * 100) + k))   # 컷마다 짧게
                nxt = timeline[k + 1]["sc"]["v"] if k + 1 < len(timeline) else {}
                if nxt.get("ident"): _add(x["start"] + x["dur"] - 1.2, sfx_riser(1.2, .05, seed=k))   # 인트로 직전 올라가는 소리
            elif v_.get("type") == "media" and v_.get("full") and k and not x["sc"].get("chapter"):
                _add(x["start"], NBK.whoosh(SR, .7, level=.016, seed=k))   # 그림 장면이 바뀔 때 아주 은은한 쉭
            if v_.get("type") == "end":
                _add(x["start"] + .05, NBK.boom(SR, level=.08, seed=k)); _add(x["start"] + .35, sfx_chime(.045))   # 아웃트로: 엔딩 화면이 열릴 때
            elif k + 1 < len(timeline) and timeline[k + 1]["sc"]["v"].get("type") == "end":
                _add(x["start"], NBK.whoosh(SR, 1.1, level=.03, seed=k))   # 아웃트로 사진 장면으로 넘어갈 때
        if DOC_OVERLAY:   # 2026-11-06 대표님: 숫자 펀치는 쾅, 표 줄은 똑딱, 아이콘은 은은한 쉭
            for k, x in enumerate(timeline):
                sk_ = x["sc"].get("sketch")
                if not sk_ or not x["lines"]: continue
                pt, tt, it = DOCFX.punch_times(sk_, x["lines"])
                softs = {round(DOCFX._t0(b_, x["lines"]), 3) for b_ in sk_ if b_.get("kind") == "punch" and b_.get("style") == "soft"}
                for t in pt:
                    if round(t, 3) in softs: _add(x["start"] + t, NBK.whoosh(SR, .8, level=.025, seed=int(t * 10) + k)); continue   # 약한 박자: 쉭만
                    _add(x["start"] + t - .04, NBK.boom(SR, level=.13, seed=int(t * 10) + k)); _add(x["start"] + t, sfx_hit(.09, seed=int(t * 7) + k))
                for t in tt: _add(x["start"] + t, sfx_hit(.028, seed=int(t * 13) + k))
                for t in it: _add(x["start"] + t, NBK.whoosh(SR, .45, level=.02, seed=int(t * 11) + k))
                for b_ in sk_:   # 방송국 다큐 연출 소리: 도장은 타자기, 자막띠·인용은 은은한 쉭
                    if b_.get("kind") == "stamp":
                        t0_ = DOCFX._t0(b_, x["lines"])
                        for ci in range(len(b_["text"])):
                            if b_["text"][ci] != " ": _add(x["start"] + t0_ + ci * .045, NBK.type_tick(SR, seed=ci + k * 31))
                    elif b_.get("kind") in ("lower", "quote"):
                        _add(x["start"] + DOCFX._t0(b_, x["lines"]), NBK.whoosh(SR, .9, level=.03, seed=k + 7))
                    elif b_.get("kind") == "tag":   # 2026-11-19 v6 '와다다' 몽타주: 사건이 바뀔 때마다 묵직한 타격
                        t0_ = DOCFX._t0(b_, x["lines"]); _add(x["start"] + t0_ - .03, NBK.boom(SR, level=.10, seed=int(t0_ * 10) + k)); _add(x["start"] + t0_, sfx_hit(.08, seed=int(t0_ * 7) + k))
                for b_ in sk_:   # 시계 펀치: 세어 올라가는 동안 빠른 똑딱
                    if b_.get("kind") == "punch" and b_.get("clock"):
                        t0_ = DOCFX._t0(b_, x["lines"]); cnt = b_.get("count", 1.0); q = 0.0
                        while q < cnt: _add(x["start"] + t0_ + q, sfx_tick(.012 if b_.get("style") == "soft" else .02, seed=int(q * 100) + k)); q += (.12 if b_.get("style") == "soft" else .07)
        for k, x in enumerate(timeline):   # 손그림을 그리는 동안 펜 소리 (작게)
            if not x["lines"] or (DOC_OVERLAY and x["sc"]["v"].get("full")): continue   # 다큐 글씨는 펜 소리 없음
            for b in (SK.scene_beats(x["sc"], x["lines"], V, fill, at_time, k >= cold) or []):
                if not b.pen: continue
                i = int((x["start"] + b.t0) * SR); sfx = pen_sound(max(.3, b.t1 - b.t0) + .1, seed=int(b.t0 * 37) + k, level=.02); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
        for k, x in enumerate(timeline):   # 2026-10-28 시네마틱: 오프닝 제목·장 제목이 뜰 때 낮은 울림, 장 전환 카메라에 부드러운 쉭
            if k == 0 and cold:
                i = int((x["start"] + .75) * SR); sfx = NBK.boom(SR, level=.11); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
            elif x["sc"].get("chapter") and x["sc"]["v"]["type"] == "title":
                i = int((x["start"] + .05) * SR); sfx = NBK.whoosh(SR, 1.3, level=.035, seed=k); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
                i = int((x["start"] + 1.0) * SR); sfx = NBK.boom(SR, level=.085, seed=k); mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
        if cold and cold <= len(timeline):   # 공개 장면: 카메라가 뒤로 빠질 때 쉭
            x = timeline[cold - 1]; i = int((x["start"] + x["dur"] - NB_REVEAL - .3) * SR); sfx = NBK.whoosh(SR, NB_REVEAL + .5)
            mix[i:i + len(sfx)] += sfx[: max(0, len(mix) - i)]
    if np.abs(mix).max() > 0: mix = mix / np.abs(mix).max() * .9
    from scipy import signal as _sg
    env = _movavg(np.abs(mix), int(SR * .25)); env = np.clip(env / (env.max() + 1e-9) * 4, 0, 1)   # 2026-11-01: np.convolve 가 9분 오디오에서 5분 넘게 걸려 누적합 이동 평균으로 (결과 같음)
    env = _sg.lfilter([.0005], [1, -.9995], env); env = np.clip(env / (env.max() + 1e-9), 0, 1)
    MUS_LEVEL, MUS_DUCK = .32, .62   # 2026-11-04 대표님 "전체적인 배경음악이 너무 작아진 것 같은데… 거의 안 들려" → .25→.32 (약 +2dB) · 2026-10-22 운영자: 음악이 안 들린다 → 말 없는 곳은 또렷하게, 말할 때는 62% 낮춘다 · 2026-10-27 운영자: "아주 약간만 더 키워도" → .19→.25 (약 +2.4dB)
    boost = np.ones(len(mix), np.float32)   # 시작(첫 말 전)과 끝 화면에서는 음악을 더 크게, 사이는 부드럽게 이어 준다
    first = int(timeline[0]["start"] * SR + timeline[0]["lines"][0][0] * SR); last = int(timeline[-1]["start"] * SR)
    boost[:first] = 1.5; boost[last:] = 1.5
    boost = _movavg(boost, int(SR * 1.2))
    bed, h1 = hook_bed(len(mix), timeline)
    # 2026-11-07 15:12 대표님 "음악이 다른데": 본편 곡이 영상 0초부터 흘러가다 인트로 뒤에 소리만 열려 곡 중간(1분 34초)이 나왔다 → 인트로가 끝나는 순간 곡이 처음(@지점)부터 시작
    lead_ = int(max(0.0, h1 - .4) * SR) if (h1 and isinstance(MUSIC.get("bed"), list)) else 0
    th_ = load_theme(len(mix) - lead_)
    if lead_: th_ = np.concatenate([np.zeros((lead_, 2), np.float32), th_])
    th_ = th_ * float(10 ** (float(MUSIC.get("bed_gain_db", 0)) / 20))   # "인트로 대비 메인 음악이 너무 작다" → 곡별로 키운다
    mus = th_ * (MUS_LEVEL * boost * (1 - MUS_DUCK * env))[:, None]
    if h1:   # 2026-11-03: 훅·인트로 동안 테마곡은 쉬고, 인트로가 끝나며 1.5초에 걸쳐 들어온다
        g = np.clip((np.arange(len(mix)) / SR - (h1 - .4)) / 1.5, 0, 1).astype(np.float32); mus = mus * g[:, None]
        # 2026-11-03 대표님 3차 "여전히 소리가 크다, 목소리가 묻힌다": 훅 구간 말소리 크기에 맞춰 베드를 정하고(말 없는 틈 -13dB), 말할 때는 60% 더 낮춘다(약 -21dB)
        i1 = int(h1 * SR); vs = mix[:i1][env[:i1] > .35]
        v_rms = float(np.sqrt(np.mean(vs ** 2))) if len(vs) > SR // 2 else .1
        _hb = _sg.lfilter(*_sg.butter(2, 200 / (SR / 2), "high"), bed[:int((h1 - 2.7) * SR)])   # 크기는 휴대폰에서 들리는 200Hz 위로 맞춘다 (베이스 저음은 그 위에 더해진다)
        b_rms = float(np.sqrt(np.mean(_hb ** 2))) + 1e-9
        bed = bed * (v_rms / b_rms * 10 ** (-8 / 20)) * (1 - .45 * env)
        if HOOK_STYLE[0] == "basstaiko" and not MUSIC.get("intro"):   # 2026-11-04 16:02 대표님 "음악 소리가 거의 안 들려" → 이 스타일은 들리는 대역 -5dB, 봉우리는 부드럽게 눌러 목소리 크기를 지킨다
            bed = bed * 10 ** (3 / 20); bed = (.55 * np.tanh(bed / .55)).astype(np.float32)   # 2026-11-04 대표님 "인트로 쪽 사운드… 거의 안 들려" → 말 없는 틈 -14→-8dB, 말할 때 덜 낮춤(.6→.45)
    if SOT_IV:   # 2026-11-19 대표(v4): 원음(뉴스·트럼프) 동안 배경음악·훅 음악을 크게 낮춘다 (-16dB), 앞뒤 0.3초 부드럽게
        dm = np.zeros(len(mix), np.float32)
        for a_, b_ in SOT_IV: dm[max(0, int((a_ - .3) * SR)):int((b_ + .3) * SR)] = 1
        dm = np.clip(_movavg(dm, int(SR * .3)), 0, 1).astype(np.float32)
        # r181 (대표 11/19 16:45 "뉴스·원음 나올 때 인트로·본편 음악이 아예 끊김"): 음악은 원음·더빙 아래 계속 깔고 볼륨만 낮춘다.
        # 원음 구간 목표 = 말 없는 평소 음악 대비 -19dB 고정 (말소리 덕킹과 겹쳐 -24dB 이하로 사라지던 것을 막는다, 0이 되면 실패)
        tgt = float(10 ** (-19 / 20))
        mfree = (MUS_LEVEL * boost)[:len(mus)]; mcur = (MUS_LEVEL * boost * (1 - MUS_DUCK * env))[:len(mus)]
        gm = (mcur * (1 - dm[:len(mus)]) + mfree * tgt * dm[:len(mus)]) / np.maximum(mcur, 1e-6)
        mus = mus * gm[:, None]
        if h1:   # 훅(인트로 곡) 구간: 원음 동안 인트로 곡도 평소 대비 -19dB 까지만 (꺼지지 않게)
            bfree = np.abs(bed); bref = float(np.sqrt(np.mean(bed[:int(max(1.0, h1 - 2.7) * SR)] ** 2))) + 1e-9
            bcur = _movavg(bfree, int(SR * .4)) + 1e-9
            gb = np.where(dm[:len(bed)] > 0, np.minimum(1.0, np.maximum(1 - .84 * dm[:len(bed)], (bref * tgt * .8) / bcur)), 1.0).astype(np.float32)
            bed = bed * gb
        else:
            bed = bed * (1 - .84 * dm[:len(bed)])
        SOT_MUSIC_DB[0] = []
        for a_, b_ in SOT_IV:   # 검수 기록: 원음 구간 음악 크기 (평소 대비 dB)
            i0, i1 = int(a_ * SR), int(b_ * SR)
            if i1 > i0:
                lv = float(np.sqrt(np.mean((mus[i0:i1, 0] + bed[i0:i1]) ** 2))) + 1e-9
                ref = float(np.sqrt(np.mean((th_[max(0, i0 - 30 * SR):i0, 0] * MUS_LEVEL) ** 2))) + 1e-9 if i0 > lead_ + SR else float(np.sqrt(np.mean(bed[:max(SR, int((h1 - 2.7) * SR))] ** 2))) + 1e-9
                SOT_MUSIC_DB[0].append([round(a_, 1), round(20 * math.log10(lv / ref), 1)])
        print("  r181 원음 구간 음악 크기(dB, 평소 대비):", SOT_MUSIC_DB[0], flush=True)
    if os.environ.get("SAVE_DRY"):   # 검수용: 음악·베드 없는 목소리+효과음만 (훅 음악 시안 비교용)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", os.path.join(out, "voice_dry.wav")], input=mix.astype(np.float32).tobytes(), check=True)
    st_ = np.stack([mix + bed, mix + bed], 1) + mus; st_ = (st_ / max(1.0, np.abs(st_).max() / .95)).astype(np.float32)
    wav = os.path.join(out, "voice.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", wav], input=st_.tobytes(), check=True)
    if os.environ.get("AUDIO_ONLY"):   # 검수용: 소리만 (2026-11-07 대표님: 훅 음악 시안은 인트로 소리만 간단히) — 인트로 끝 +1.5초까지 잘라 둔다
        cut = (len(st_) / SR) if os.environ.get("AUDIO_FULL") else ((h1 + 1.5) if h1 else 60.0)   # 2026-11-08 본편 음악 시안: AUDIO_FULL 이면 영상 끝까지 소리만
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-t", f"{cut:.2f}", "-af", "afade=t=out:st=%.2f:d=1.2" % max(0, cut - 1.2), "-b:a", "192k", os.path.join(out, "hook.mp3")], check=True)
        print("  훅 소리만 저장:", round(cut, 1), "초"); return
    if "--stills" in sys.argv:  # 검수용: 장면마다 마지막 문장을 말하는 순간 한 장씩
        sd = os.path.join(out, "stills"); os.makedirs(sd, exist_ok=True); chapter = ""
        only = [int(x) for x in os.environ.get("STILLS_ONLY", "").split(",") if x.strip()]   # 검수용: 일부 장면만 (예: STILLS_ONLY=12,35)
        for k, s in enumerate(timeline):
            if only and k not in only:
                if s["sc"].get("chapter"): chapter = s["sc"]["chapter"]
                continue
            sc = s["sc"]; typ = sc["v"]["type"]; theme = "dark" if sc["v"].get("backdrop") else (sc.get("bg") or ("dark" if typ in ("title", "question", "end", "media", "agenda") else "light"))
            if sc.get("chapter"): chapter = sc["chapter"]
            fit = safe_fit(sc, s, V, theme); media = media_source(sc["v"], int(s["dur"] * FPS) + 2, k) if typ == "media" else None
            bdf = backdrop_source(sc["v"], int(s["dur"] * FPS) + 2, k)
            if not s["lines"]: continue   # 인트로(ident)처럼 말이 없는 장면은 건너뛴다 (2026-11-07)
            lt = s["lines"][-1]; u = min(s["dur"] - .05, lt[0] + lt[1] * .9)
            img = apply_fit(draw(sc, V, u, s["lines"], "dark" if typ == "media" else theme, media), fit, theme)
            if bdf: img = on_backdrop(img, bdf(u), theme)
            if sc.get("pen"):   # 펜이 그리는 중간 모습도 한 장
                for pm in sc["pen"]:
                    tp = at_time(pm.get("at"), s["lines"]) + pen_dur(pm) * .6
                    im2 = apply_fit(draw(sc, V, tp, s["lines"], "dark" if typ == "media" else theme, media), fit, theme)
                    if bdf: im2 = on_backdrop(im2, bdf(tp), theme)
                    pen_marks(im2, sc["pen"], tp, s["lines"]); im2.save(os.path.join(sd, f"{k:02d}_{typ}_pen{tp:.1f}.jpg"), quality=80)
                pen_marks(img, sc["pen"], u, s["lines"])
            if GL_SPINE and typ == "title" and sc.get("chapter"):
                goldline_title(img, u, s["dur"], fill(sc["v"].get("text", ""), V))
                for tp in (.6, s["dur"] - .25):   # 선이 들어오는 중 · 빠져나가는 중
                    im3 = draw(sc, V, tp, s["lines"], theme, None); goldline_title(im3, tp, s["dur"], fill(sc["v"].get("text", ""), V)); im3 = gl_shift(im3, gl_pan(k, tp, s["dur"], timeline), theme)
                    im3.save(os.path.join(sd, f"{k:02d}_{typ}_gl{tp:.1f}.jpg"), quality=80)
            if GL_SPINE and typ == "end": goldline_end(img, sc["v"], u, s["lines"])
            # r180 ①: 코드 그래픽 화면은 확대 없이 고정 (예전 3% 다가가기 삭제 2026-11-19)
            chrome2(img, "dark" if typ == "media" else theme, chapter if typ != "end" else "", fill(sc.get("src", sc["v"].get("src", "")), V), V.get("asof"), .5, logo_dark, logo_light)
            if typ != "end": subtitle2(img, lt[2], lt[1] * .9, lt[1])
            img.save(os.path.join(sd, f"{k:02d}_{typ}.jpg"), quality=80)
            if typ not in ("media", "end"):  # 빈 화면 점검: 문장마다 시작 0.4초 뒤에 그래픽이 있는지
                bga = np.asarray(background(theme)).astype(np.int16)
                for li, (t_, d_, txt) in enumerate(s["lines"]):
                    im_ = np.asarray(draw(sc, V, t_ + .4, s["lines"], theme, None)).astype(np.int16)
                    if (np.abs(im_ - bga).max(-1) > 12).mean() < .004: print(f"  ⚠ 빈 화면: 장면 {k} 문장 {li} · {txt[:30]}")
            print(k, typ, fit and fit["k"])
        safe_thumb(spec, V, sd)
        return
    # 2) 영상
    tmp = os.path.join(out, "video_noaudio.mp4")
    # 2026-11-20 대표 "랜더링 빨리할 수 있는 효율… 저용량으로 빠르게 해서 줘, 내가 오케이하면 최종 랜더": DRAFT=1 이면 검수용 시안 —
    # 1초 12장만 그리고(그리는 시간 절반), 960x540 저용량으로 굽는다. 음성·장면 구성은 최종과 같다.
    _vf = ["-vf", "scale=960:540"] if DRAFT else []
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS_OUT), "-i", "-"] + _vf +
                           ["-c:v", "libx264", "-preset", "ultrafast" if DRAFT else "veryfast", "-crf", "28" if DRAFT else "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    prev_last = None; chapter = ""
    only_sc = [int(x) for x in os.environ.get("RENDER_SCENES", "").split(",") if x.strip()]   # 검수용: 일부 장면만 영상으로 (예: RENDER_SCENES=14,15,16)
    if NBW: return notebook_video(spec, V, timeline, total, enc, tmp, wav, out, only_sc, cold, stamps, data)
    for k, s in enumerate(timeline):
        if only_sc and k not in only_sc: continue
        sc = s["sc"]; n = int(round(s["dur"] * FPS)); typ = sc["v"]["type"]
        theme = "dark" if sc["v"].get("backdrop") else (sc.get("bg") or ("dark" if typ in ("title", "question", "end", "media", "agenda") else "light"))
        if sc.get("chapter"): chapter = sc["chapter"]
        media = media_source(sc["v"], n + 2, k) if typ == "media" else None
        bdf = backdrop_source(sc["v"], n + 2, k)
        fit = safe_fit(sc, s, V, theme)
        if fit: print(f"  안전 영역 맞춤: 장면 {k + 1} {typ} ×{fit['k']}", flush=True)
        src = fill(sc.get("src", sc["v"].get("src", "")), V); asof = V.get("asof") if sc.get("asof", typ not in ("title", "question", "end", "media")) else ""
        for i in range(n):
            u = i / FPS
            img = apply_fit(draw(sc, V, u, s["lines"], "dark" if typ == "media" else theme, media), fit, theme)
            if bdf: img = on_backdrop(img, bdf(u), theme)
            if sc.get("pen"): pen_marks(img, sc["pen"], u, s["lines"])
            if GL_SPINE and typ == "title" and sc.get("chapter"): goldline_title(img, u, s["dur"], fill(sc["v"].get("text", ""), V))
            if GL_SPINE and typ == "end": goldline_end(img, sc["v"], u, s["lines"])
            if GL_SPINE: img = gl_shift(img, gl_pan(k, u, s["dur"], timeline), "dark" if typ == "media" else theme)   # 골드 라인: 카메라가 선을 따라간다 (확대 전에 밀어야 이음매가 안 보인다)
            # r180 ① (대표 11/19 16:40): 코드 그래픽 화면(도식·표·장 제목)은 확대·축소 없이 고정 — 예전 '3% 천천히 다가가기' 삭제
            chrome2(img, "dark" if typ == "media" else theme, chapter if typ != "end" else "", src, asof, (s["start"] + u) / total, logo_dark, logo_light)
            cur = next((l for l in reversed(s["lines"]) if u >= l[0] - .05), None)
            if cur and u <= cur[0] + cur[1] + .25 and typ != "end": subtitle2(img, cur[2], u - cur[0], cur[1])
            fr = np.asarray(img)
            if prev_last is not None and i < 6:  # 장면 사이 짧은 디졸브 (0.25초)
                a = (i + 1) / 7; fr = (prev_last * (1 - a) + fr * a).astype(np.uint8)
            enc.stdin.write(fr.tobytes())
            if i == n - 1: prev_last = fr.astype(np.float32)
        print(f"  장면 {k + 1}/{len(timeline)} {typ} {s['dur']:.1f}초", flush=True)
    finish(spec, V, timeline, total, enc, tmp, wav, out, data)


def finish(spec, V, timeline, total, enc, tmp, wav, out, data):
    enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", os.path.join(out, "video.mp4")], check=True)   # 2026-11-19 대표: 검수 플레이어 검은 화면(moov가 파일 끝) → faststart
    os.remove(tmp)
    safe_thumb(spec, V, out)
    # 4) 설명·메타
    chapters = []
    for s in timeline:
        if s["sc"].get("chapter"):
            m_, sec = divmod(int(s["start"]), 60); chapters.append(f"{m_}:{sec:02d} {s['sc']['chapter']}")
    if not chapters or not chapters[0].startswith("0:00"): chapters.insert(0, "0:00 시작")
    # 2026-11-26 대표 "적정 주가 내용이 영상에 없으면 설명란에 올리지 말 것": no_data(적정 주가·점수를 안 다루는) 편은 그 문구를 뺀다
    VAL = not spec.get("no_data") and not spec.get("no_valuation")
    desc = "\n".join([fill(spec["description_head"], V), "", *([f"※ 영상의 주가·적정 주가·점수는 {V['asof']} 기준입니다.", ""] if VAL else []), *chapters, "",
                      "참고 자료", *[fill(x, V) for x in spec.get("sources", [])], "",
                      ("내 종목의 적정 주가와 점수 확인: https://valuenote.co.kr/yt" if VAL else "밸류노트: https://valuenote.co.kr/yt"), "",
                      "*본 영상은 투자 교육용 정보이며, 특정 종목의 매수·매도 권유가 아닙니다." + (" 적정 주가는 워렌 버핏·그레이엄·찰리 멍거의 방식으로 계산한 결과이며, 이 방식이 늘 맞지는 않습니다." if VAL else "")])
    meta = {"id": spec["id"], "kind": "long", "title": fill(spec["title"], V)[:100], "description": desc, "tags": spec.get("tags", []),
            "scheduled_at": spec["scheduled_at"], "duration": round(total, 1), "data": data["raw"], "data_asof": data["raw"]["asof_iso"],
            "events": spec.get("events", []), "pinned_comment": _vn_comment(fill(spec.get("pinned_comment", ""), V)), "rendered_at": dt.datetime.now(dt.timezone.utc).isoformat(), "company": spec.get("company"),
            "qa": {"media": [[k, "lib", s["sc"]["v"].get("lib")] for k, s in enumerate(timeline) if s["sc"]["v"]["type"] == "media"] + [[k, "lib", s["sc"]["v"]["backdrop"]] for k, s in enumerate(timeline) if s["sc"]["v"].get("backdrop")],
                   "lines": [[round(x["start"] + a, 2), round(d_, 2), l, to_speech(l)] for x in timeline for (a, d_, l) in x["lines"]],
                   "scenes": [[round(x["start"], 2), round(x["dur"], 2), x["sc"]["v"]["type"]] for x in timeline], "voice": VOICE_LOG, "dub": DUB_LOG, "sot_music_db": SOT_MUSIC_DB[0]}}
    if ENDSCREEN_SEC[0]: meta["endscreen_sec"] = ENDSCREEN_SEC[0]   # 업로드 때 유튜브 최종 화면 요소를 마지막 이 초만큼 건다
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), ensure_ascii=False, indent=1)
    print(f"완료: {total / 60:.1f}분 → {out}")


if __name__ == "__main__":
    main()
