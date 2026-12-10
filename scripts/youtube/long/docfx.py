"""다큐 스타일 화면 글씨·그래프 (2026-11-04 대표님: "흰 둥근 판은 덜 세련돼 보인다… 진짜 다큐같이", 시안 보고 "너무 좋아… 모션 그래픽 좀 넣어줘")

사진·영상 위에 판 없이 바로 그린다:
  · 사진 왼쪽을 남색으로 서서히 어둡게 (글씨가 나타날 때 0.5초에 걸쳐)
  · 첫 인쇄 글씨 = 키커: 금색 짧은 선이 그어지고 작은 금색 글씨가 옆에서 미끄러져 들어온다
  · 다음 인쇄 글씨 = 흰 글씨 한 줄 (아래에서 살짝 올라오며)
  · 손글씨(write) = 큰 굵은 숫자/문장 (숫자 하나면 0에서 세어 올라간다)
  · chart = 흰 선이 빛나는 머리점을 따라 그려지고, 아래는 금색 옅은 면, 끝점은 금색 점 + 퍼지는 고리
  · bars = 막대가 아래에서 자라고 숫자가 따라 올라간다
  · pct = 등락률 막대(가운데 기준선 위·아래), 표시 한 줄(marker)을 금색 세로선으로
  · punch = 핵심 숫자를 화면 가운데 크게 (쾅: 커졌다 줄며 박히고, 번쩍·흔들림, 숫자 세어 올라감 + 저음 타격음) — hold 초 뒤 사라진다
  · table = 2~3열 비교표 (머리줄 금색 선이 그어지고 줄마다 차례로 나타남 + 똑딱)
  · icon = 금색 선 아이콘 + 한 줄 글씨 (chip·bolt·dollar·building·server·warning·up·down·bank·globe)
  (2026-11-06 대표님: "글자만 쓰지 말고 아이콘/표/그림… 강조할 숫자는 화면 중간에 크게 효과음과… 시네마틱 이펙트를 많이")
대본(sketch 비트)은 그대로 쓰고, 렌더러가 전체 화면 그림 장면에서 판·손글씨 대신 이 모듈로 그린다 (spec "overlay": "doc").
"""
import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "..", "..", "reels", "fonts")
W, H = 1920, 1080
GOLD = (226, 192, 120); WHITE = (246, 243, 236); GRAY = (160, 168, 182)
RED = (236, 92, 100); GREEN = (84, 214, 150)
TONE = {"red": RED, "green": GREEN, "gold": GOLD, "gray": GRAY}
_F = {}


def F(w, s):
    k = (w, s)
    if k not in _F: _F[k] = ImageFont.truetype(os.path.join(FD, f"SUIT-{w}.ttf"), s)
    return _F[k]


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eout(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return t * t * (3 - 2 * t)


_GRAD = {}


def _grad(strength):
    if strength not in _GRAD:
        xs = np.linspace(0, 1, W, dtype=np.float32)
        a = np.clip((.78 - xs) / .78, 0, 1) ** 1.15 * strength   # 밝은 사진에서도 글씨가 읽히게 (11/4 마이크론·엔비디아 사진)
        _GRAD[strength] = a[None, :, None]
    return _GRAD[strength]


def _key_tokens(b):
    """그래픽 속 핵심 숫자들 (내레이션에서 그 숫자를 말하는 순간에 맞추려고)"""
    src = [b.get("text", ""), b.get("sub", "")]
    for r in (b.get("rows") or []): src += [c for c in (r if isinstance(r, list) else [r])]
    for i in (b.get("items") or []): src += [i.get("text", ""), i.get("label", "")]
    toks = []
    for t in src:
        for m in re.findall(r"\d[\d,.]*\d|\d", str(t)):
            m = m.replace(",", "")
            if m not in toks and not re.fullmatch(r"(19|20)\d\d", m) and m not in ("1", "2", "3"): toks.append(m)   # 연도·번호는 말하는 순간이 아니라서 뺀다
    return sorted(toks, key=lambda x: -len(x.replace(".", "")))[:3] if toks else []


def _t0(b, lines):
    """2026-11-12 대표님: 큰 숫자·표가 자막보다 먼저/늦게 휙 지나가지 않게 — 내레이션이 그 숫자를 말하는 순간에 맞춘다.
    lines 항목은 (시작, 길이, 자막 글) — sync:false 로 끄면 예전처럼 line/at 비율."""
    if b.get("t0") is not None: return float(b["t0"])   # 2026-11-27 대표 "하이라이트 글씨는 사진이 나올 때 같이 나오고 사라질 때 같이": 그 사진이 바뀌는 순간
    if b.get("kind") == "lower" and DESIGN2[0]: return .4   # 2026-11-17 대표님: 이름표가 늦게·짧게 떴다 → 장면 시작부터
    if b.get("kind") == "tag" and lines:   # 2026-11-19 v6 몽타주 꼬리표: 그 줄을 말하기 시작할 때
        return lines[min(b.get("line", 0), len(lines) - 1)][0]
    i = min(b.get("line", 0), len(lines) - 1); a, v = lines[i][0], lines[i][1]
    base = a + b.get("at", .05) * v
    if b.get("sync", True) and lines and len(lines[0]) >= 3:
        for tok in _key_tokens(b):
            for (la, lv, lt, *_) in list(lines[i:]) + list(lines[:i]):   # 2026-12-05 대표 "16:05 4% 하이라이트 타이밍": 지정한 줄부터 찾는다(앞 줄 '4조'의 4에 걸려 미리 떴음)
                plain = str(lt).replace(",", "")
                k = plain.find(tok)
                if k >= 0 and (len(tok) > 1 or not plain[k + 1:k + 2].isdigit()):
                    ts = max(lines[0][0], la + lv * k / max(len(plain), 1) - .2)
                    if _scene_end(lines) - ts < 2.5: ts = max(lines[0][0], la)   # 2026-12-06 젠슨 편 검수: 숫자를 장면 끝에서 말하면 1초만 보이고 잘림 → 그 줄 시작에 띄운다
                    return ts
    return base


def _scene_end(lines):
    return max(l[0] + l[1] for l in lines) if lines else 0


def _num(text):
    """'4.6배' '-7.1%' '+259%' '27배' → (앞, 숫자, 소수자리, 뒤) / 숫자 하나가 아니면 None"""
    m = re.fullmatch(r"([+\-]?)(\d+(?:\.\d+)?)(%|배)", text.strip())
    if not m: return None
    s = m.group(2); return m.group(1), float(s), (len(s.split(".")[1]) if "." in s else 0), m.group(3)


def _glow_line(im, pts, col, w, glow=True):
    if len(pts) < 2: return
    if glow:
        ov = Image.new("RGBA", im.size); ImageDraw.Draw(ov).line(pts, fill=(*col, 140), width=w * 4, joint="curve")
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).line(pts, fill=(*col, 255), width=w, joint="curve")


def _st(d, xy, text, font, fill, **kw):
    """그림자 있는 글씨 (밝은 사진 위에서도 또렷하게)"""
    a = fill[3] if len(fill) == 4 else 255
    d.text((xy[0] + 2, xy[1] + 3), text, font=font, fill=(0, 0, 0, int(a * .55)), **kw)
    d.text(xy, text, font=font, fill=fill, **kw)


def _tone(b, default=WHITE):
    return TONE.get(b.get("color"), default)


def draw(img, beats, u, lines):
    """img: 전체 화면 그림(RGB) · beats: 장면의 sketch 비트 · u: 장면 안 시각(초) · lines: [(시작, 길이, …)]"""
    if DESIGN2[0]:   # v2.1: 표·체크리스트·타임라인·한 줄 요점은 새 양식(vn2.panel)으로, 자막 위에
        v2k = [b for b in beats if b.get("kind") in ("table", "steps", "timeline", "icon")]
        if v2k:
            import vn2
            im_ = img.convert("RGBA")
            for b in v2k: im_ = vn2.panel(im_, b, u - _t0(b, lines))
            img = im_.convert("RGB"); beats = [b for b in beats if b not in v2k]
    bs = [b for b in beats if b.get("kind") in ("print", "write", "chart", "bars", "pct", "table", "icon")]
    pu = [b for b in beats if b.get("kind") == "punch"]
    ov_ = [b for b in beats if b.get("kind") in ("inset", "stamp", "lower", "quote", "acct", "tag", "slate", "callout", "typed", "card", "chapcard")]   # 2026-12-10 다큐 4종(대표 12:39 확정): 장소·시대 / 코드 선 효과 / 실사 문서 형광펜 / 한 문장 카드 / 장 제목 카드   # inset: 2026-11-30 대표 워시 편 "관련 사진·보도를 위에 얹어 풍부하게"   # 2026-11-06 방송국 다큐 연출: 장소·날짜 도장, 하단 자막띠, 인용 카드
    # 2026-11-20 12:22 대표 "스샷처럼 겹쳐진 곳들 안 나오게" (3:21 큰 숫자 위에 꼬리표·출처가 겹침): 강조(펀치)가 떠 있는 동안
    # 같은 왼쪽 아래 자리를 쓰는 꼬리표(tag)·도장(stamp)은 그리지 않는다. 펀치가 끝나면 다시 나온다.
    if pu and ov_ and punch_active(pu, u, lines):
        ov_ = [b for b in ov_ if b.get("kind") not in ("tag", "stamp")]
    if not bs and not pu and not ov_: return img
    if not bs:
        im = img.convert("RGBA")
        if ov_: im = _broadcast(im, ov_, u, lines)
        if pu: im = _punches(im, pu, u, lines)
        return im.convert("RGB")
    ts = [_t0(b, lines) for b in bs]
    g = eio((u - (min(ts) - .25)) / .5)
    if g <= 0:
        if not ov_ and not pu: return img
        im = img.convert("RGBA")
        if ov_: im = _broadcast(im, ov_, u, lines)
        if pu: im = _punches(im, pu, u, lines)
        return im.convert("RGB")
    a = np.asarray(img).astype(np.float32)
    m = _grad(.86) * g; navy = np.array([8, 14, 26], np.float32)
    a = a * (1 - .18 * g)   # 화면 전체를 살짝 어둡게 (다큐 색)
    a = a * (1 - m) + navy * m
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    X = 150; y = 150; first = True
    for b, t0 in zip(bs, ts):
        p = (u - t0)
        if p < 0:
            # 아직 안 나온 것도 자리는 차지해야 다음 줄 위치가 흔들리지 않는다
            y += _height(b, first); first = first and b["kind"] != "print"; continue
        k = b["kind"]
        if k == "print" and first:
            q = eout(p / .35); d = ImageDraw.Draw(im, "RGBA")
            r = eout((p - .15) / .4)   # 2026-11-13 대표: 글자 앞 장식 선 없앰(겹침)
            if r > 0: _st(d, (X + 24 * (1 - r), y), b["text"], font=F("SemiBold", 32), fill=(*GOLD, int(255 * r)))
            y += _height(b, True); first = False
        elif k == "print":
            r = eout(p / .45); d = ImageDraw.Draw(im, "RGBA")
            col = _tone(b, WHITE); sz = 44 if len(b.get("text", "")) <= 22 else 38
            _st(d, (X, y + 14 * (1 - r)), b["text"], font=F("Bold", sz), fill=(*col, int(255 * r)))
            y += _height(b, False)
        elif k == "write":
            r = eout(p / .5); d = ImageDraw.Draw(im, "RGBA")
            col = _tone(b, WHITE); txt = b.get("text") or "".join(b.get("rows") or [])
            n = _num(txt)
            if n:   # 숫자 하나: 0에서 세어 올라간다
                c = eout(p / 1.0); v = n[1] * c; txt = f"{n[0]}{v:,.{n[2]}f}{n[3]}"
            sz = 132 if len(txt) <= 7 else (104 if len(txt) <= 11 else 84)
            _st(d, (X, y + 20 * (1 - r)), txt, font=F("Heavy", sz), fill=(*col, int(255 * r)))
            y += _height(b, False)
        elif k == "chart":
            _chart(im, b, p); y = max(y, b["y"] + b["h"] + 90)
        elif k == "bars":
            _bars(im, b, p, y); y += _height(b, False)
        elif k == "pct":
            _pct(im, b, p, y); y += _height(b, False)
        elif k == "table":
            _table(im, b, p, y); y += _height(b, False)
        elif k == "icon":
            _icon_row(im, b, p, y); y += _height(b, False)
    if ov_: im = _broadcast(im, ov_, u, lines)
    if pu: im = _punches(im, pu, u, lines)
    return im.convert("RGB")


def _height(b, first):
    k = b["kind"]
    if k == "print": return 64 if first else 66
    if k == "write":
        txt = b.get("text") or "".join(b.get("rows") or []); return 160 if len(txt) <= 7 else (130 if len(txt) <= 11 else 110)
    if k == "bars": return b.get("h", 380) + 200
    if k == "pct": return 470
    if k == "table": return 96 + 84 * len(b.get("rows", [])) + 40
    if k == "icon": return 100
    return 0


def _chart(im, b, p):
    s = np.array(b["series"], np.float32); lo, hi = b.get("lo", float(s.min())), b.get("hi", float(s.max())); n = len(s)
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    xs = np.array(b.get("xs") or list(range(n)), np.float32); xs = (xs - xs[0]) / max(xs[-1] - xs[0], 1e-6)
    P = [(x + w * xx, y + h - (v - lo) / max(hi - lo, 1e-6) * h) for xx, v in zip(xs, s)]
    i0, i1 = b.get("from", 0), b.get("to", n - 1); dur = b.get("dur", 2.0)
    d = ImageDraw.Draw(im, "RGBA"); ga = eout(p / .4)
    for k in range(1, 5):   # 옅은 눈금선
        yy = y + h - k * h / 5; d.line([(x, yy), (x + w * ga, yy)], fill=(255, 255, 255, 26), width=1)
    d.line([(x, y + h), (x + w * ga, y + h)], fill=(255, 255, 255, 100), width=2)
    q = eio(p / dur); f = i0 + q * (i1 - i0); kk = int(f); r = f - kk; k1 = min(kk + 1, i1)
    pts = P[i0:kk + 1] + [(P[kk][0] + (P[k1][0] - P[kk][0]) * r, P[kk][1] + (P[k1][1] - P[kk][1]) * r)]
    if len(pts) > 1:   # 아래 금색 옅은 면
        ov = Image.new("RGBA", im.size); ImageDraw.Draw(ov).polygon(pts + [(pts[-1][0], y + h), (pts[0][0], y + h)], fill=(*GOLD, 36)); im.alpha_composite(ov)
    _glow_line(im, pts, WHITE, 5)
    d = ImageDraw.Draw(im, "RGBA")
    hx, hy = pts[-1]
    if q < 1:   # 그려지는 머리점
        ov = Image.new("RGBA", im.size); ImageDraw.Draw(ov).ellipse([hx - 18, hy - 18, hx + 18, hy + 18], fill=(*WHITE, 200)); im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im, "RGBA"); d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=WHITE)
    lab = {int(k): v for k, v in (b.get("labels") or {}).items()}
    for i in range(i0, i1 + 1):
        if i > f + 1e-6: break
        px, py = P[i]; last = i == i1
        if last and q >= 1:
            pr = (p - dur) % 1.6 / 1.6   # 끝점: 금색 점 + 퍼지는 고리
            rr = 14 + 30 * pr; d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=(*GOLD, int(180 * (1 - pr))), width=3)
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=GOLD)
        else: d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=WHITE)
        if i in lab:
            la = eout((p - dur * (i - i0) / max(1, i1 - i0)) / .4)
            right = px > x + w * .6
            col = GOLD if last else WHITE
            if right: d.text((px - 18, py - 26), lab[i], font=F("Bold", 32), fill=(*col, int(255 * la)), anchor="rd")
            else: d.text((px, py + 24), lab[i], font=F("SemiBold", 30), fill=(*col, int(255 * la)), anchor="ma")
    for tx, tl in (b.get("ticks") or []):   # 아래 날짜
        d.text((x + w * tx, y + h + 18), tl, font=F("Medium", 28), fill=(*GRAY, int(255 * ga)), anchor="ma")


def _bars(im, b, p, y):
    it = b["items"]; x = b.get("x", 150); h = b.get("h", 380); base = y + 120 + h; vmax = max(abs(i["v"]) for i in it)
    d = ImageDraw.Draw(im, "RGBA")
    # 2026-11-22 대표 SOXL 3편 검수: "-84% 빠졌다는데 막대가 위로 솟아 있다 → 수평선 아래로 내려와야" — 숫자가 모두 '-'인 하락 막대는 기준선에서 아래로
    if b.get("down") or all(str(i.get("text", "")).strip().startswith("-") for i in it):
        top = y + 120
        d.line([(x - 20, top), (x - 20 + 300 * len(it) * eout(p / .4), top)], fill=(255, 255, 255, 140), width=2)
        for k, i in enumerate(it):
            q = eout((p - .15 - k * .35) / .9)
            if q <= 0: continue
            bx = x + k * 300; bh = h * abs(i["v"]) / vmax * q; col = TONE.get(i.get("color"), WHITE) if i.get("color") not in (None, "ink") else WHITE
            if i.get("color") == "gray": col = GRAY
            d.rectangle([bx, top, bx + 120, top + bh], fill=(*col, 235 if k == 0 else 170))
            fs = 60
            while fs > 30 and d.textlength(_num_k(i.get("text", ""), 1), font=F("Heavy", fs)) > 280: fs -= 2
            d.text((bx, top + bh + 14), _num_k(i.get("text", ""), q), font=F("Heavy", fs), fill=(*col, 255), anchor="la")
            d.text((bx, top - 16), i["label"], font=F("Medium", 28), fill=(*GRAY, 255), anchor="ld")
        return
    d.line([(x - 20, base), (x - 20 + 300 * len(it) * eout(p / .4), base)], fill=(255, 255, 255, 110), width=2)
    for k, i in enumerate(it):
        q = eout((p - .15 - k * .35) / .9)
        if q <= 0: continue
        bx = x + k * 300; bh = h * i["v"] / vmax * q; col = TONE.get(i.get("color"), WHITE) if i.get("color") not in (None, "ink") else WHITE
        if i.get("color") == "gray": col = GRAY
        alpha = 235 if k == 0 else 150
        d.rectangle([bx, base - bh, bx + 120, base], fill=(*col, alpha))
        n = _num_k(i.get("text", ""), q)
        fs = 60   # 2026-11-12 대표님: 글자 겹침 금지 — 옆 막대 숫자 자리(280px)를 넘지 않게 줄인다
        while fs > 30 and d.textlength(_num_k(i.get("text", ""), 1), font=F("Heavy", fs)) > 280: fs -= 2
        d.text((bx, base - bh - 18), n, font=F("Heavy", fs), fill=(*col, 255), anchor="ld")
        d.text((bx, base + 18), i["label"], font=F("Medium", 28), fill=(*GRAY, 255))


def _num_k(text, q):
    """'23.5조' 같은 숫자를 막대와 함께 세어 올린다"""
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(.*)", text.strip())
    if not m: return text
    s = m.group(1); dec = len(s.split(".")[1]) if "." in s else 0
    return f"{float(s) * q:,.{dec}f}{m.group(2)}"


def _pct(im, b, p, y):
    """등락률 막대: items [{"label","v"(%), "mark":"실적 발표"}] — 가운데 기준선 아래로(하락 빨강)·위로(상승 초록)"""
    it = b["items"]; x = b.get("x", 150); mid = y + 210; sc = b.get("scale", 26)   # 1% = 26px
    d = ImageDraw.Draw(im, "RGBA"); ga = eout(p / .4)
    gap = b.get("gap", 260)   # 2026-11-07: 큰 등락률(-38.7%)의 숫자가 옆 막대와 겹치지 않게 간격 지정
    d.line([(x - 10, mid), (x - 10 + gap * len(it) * ga, mid)], fill=(255, 255, 255, 110), width=2)
    d.text((x - 10, mid - 12), "0%", font=F("Medium", 24), fill=(*GRAY, int(200 * ga)), anchor="rd")
    for k, i in enumerate(it):
        q = eout((p - .2 - k * .45) / .8)
        bx = x + k * gap
        if i.get("mark") and q > 0:   # 2026-11-09 대표님: 막대가 글자를 가렸다 → 세로선 없이 막대 위쪽 빈 공간에 표시
            d.text((bx + 60, mid - (204 if i["v"] >= 0 else 84)), i["mark"], font=F("Medium", 26), fill=(*GOLD, int(255 * q)), anchor="md")
        if q <= 0: continue
        v = i["v"]; col = RED if v < 0 else GREEN; bh = abs(v) * sc * q
        y0, y1 = (mid, mid + bh) if v < 0 else (mid - bh, mid)
        d.rectangle([bx + 10, y0, bx + 110, y1], fill=(*col, 230))
        lab = f"{v * q:+.{b.get('dec', 1)}f}%"
        d.text((bx + 120, (y1 + 8) if v < 0 else (y0 - 8), ), lab, font=F("Heavy", 56), fill=(*col, 255), anchor="la" if v < 0 else "ld")
        d.text((bx + 60, mid + (-40 if v < 0 else 18)), i["label"], font=F("Medium", 28), fill=(*GRAY, 255), anchor="md" if v < 0 else "ma")


# ───────── 2026-11-06 시네마틱: 숫자 펀치 · 비교표 · 아이콘 ─────────
PUNCH_HOLD = 2.4
NEWS = [False]   # r180 ③: 지금 장면이 뉴스 원음 화면인가 (render2 가 장면마다 넣는다)
TAG_MIN = 3.0   # r180 ③: 원음·뉴스·인물 이름표 최소 표시 시간(초)
NEWS_TAG_Y = 800   # r180 ③: 뉴스 화면(66%, y 84~797) 아래 · 뉴스 자막 상자(y 952~) 위
SUB_TOP = 1080 - 160   # 일반 자막 윗선 (vn2 subtitle_line y=H-150 의 글자 위 끝 부근) — 이름표는 이 위에서 끝난다
DESIGN2 = [False]   # 2026-11-16 대표님 디자인 v2 (vn2.py): 이름표·데이터 라인 숫자·명조 문구


def _PANEL():
    return (14, 14, 16) if DESIGN2[0] else (8, 14, 26)   # 2026-11-17 흑백 톤: 네이비 판 → 짙은 회색


def set_design2(on):
    global GOLD
    DESIGN2[0] = bool(on)
    if on:
        GOLD = (255, 77, 109); TONE["gold"] = GOLD   # 금색 → 핑크 (네이비·화이트·핑크)


def _punch_win(b, lines):
    t0 = _t0(b, lines); hold = max(3.0, b.get("hold", PUNCH_HOLD), min(_scene_end(lines) - t0 - .3, 6.0))
    if b.get("until") is not None: return t0, max(.8, float(b["until"]) - t0 - .5)   # 사진이 바뀌기 직전에 사라진다
    if b.get("until_line") and lines:   # 2026-12-10 대표(다이아몬드 시안 검수 "강조 글자가 다음 문장까지 남는다"): 그 문장이 끝나면 같이 사라진다
        i = min(b.get("line", 0), len(lines) - 1); return t0, max(.8, lines[i][0] + lines[i][1] - t0 - .2)
    nx = b.get("_next_t0")   # 2026-11-22 대표 23:26 "하이라이트 글씨 겹침 제발 없게": 같은 장면 다음 강조가 뜨기 전에 완전히 사라진다
    if nx is not None: hold = max(.8, min(hold, nx - t0 - 1.0))
    return t0, hold


def mark_punch_order(beats, lines):
    """같은 장면 강조(펀치)들에 다음 강조 시작 시각을 적어 둔다 — 겹침 방지"""
    pu = [b for b in beats or [] if b.get("kind") == "punch"]
    ts = sorted(((_t0(b, lines), i) for i, b in enumerate(pu)))
    for k, (t, i) in enumerate(ts):
        pu[i]["_next_t0"] = ts[k + 1][0] if k + 1 < len(ts) else None


def punch_active(beats, u, lines):
    """자막을 숨길 구간: 강조(펀치)가 떠 있는 동안 (2026-11-16 대표님: 자막과 강조가 동시에 나오면 안 된다)"""
    mark_punch_order(beats, lines)
    for b in beats or []:
        if b.get("kind") != "punch": continue
        t0, hold = _punch_win(b, lines)
        if t0 - .1 <= u <= t0 + hold + .6: return True
    return False


_INSET = {}
def _inset_card(b):
    """2026-11-30 대표 워시 편: 이야기하는 인물·사건의 실제 사진(인화 사진처럼)이나 보도 카드를 장면 위에 얹는다."""
    key = (b.get("img"), b.get("head"), b.get("w", 720))
    if key in _INSET: return _INSET[key]
    mw = b.get("w", 720); pad = 16
    if b.get("img"):
        p = os.path.join(HERE, "..", "..", "blog", "media", "lib", b["img"])
        src = Image.open(p).convert("RGB")
        if b.get("crop"): x0, y0, x1, y1 = b["crop"]; src = src.crop((int(src.width * x0), int(src.height * y0), int(src.width * x1), int(src.height * y1)))
        mh = b.get("h", 520); sc = min(mw / src.width, mh / src.height); pic = src.resize((max(1, int(src.width * sc)), max(1, int(src.height * sc))), Image.LANCZOS)
        cap = b.get("cap"); ch = 58 if cap else 0
        card = Image.new("RGBA", (pic.width + pad * 2, pic.height + pad * 2 + ch), (244, 241, 234, 255)); card.paste(pic, (pad, pad))
        if cap:
            d = ImageDraw.Draw(card); _fs = 28
            while _fs > 16 and d.textlength(cap, font=F("Bold", _fs)) > pic.width - 8: _fs -= 1   # 2026-11-30 대표 "뒤에 꺼 잘린 것 같은데": 사진 폭에 맞춰 글씨를 줄인다
            d.text((pad + 4, pic.height + pad + 12), cap, font=F("Bold", _fs), fill=(40, 40, 44))
    else:   # 보도 카드: 매체·날짜 + 제목(우리말 요약) — 실제 지면을 흉내 내지 않는 밸류노트 카드
        head = b.get("head", ""); srcl = b.get("src", ""); fh = F("Heavy", 46); fs_ = F("Bold", 28)
        tmp = ImageDraw.Draw(Image.new("RGB", (10, 10))); rows, line = [], ""
        for wd in head.split(" "):
            t = (line + " " + wd).strip()
            if tmp.textlength(t, font=fh) > mw - 64 and line: rows.append(line); line = wd
            else: line = t
        if line: rows.append(line)
        hh = 40 + 40 + 62 * len(rows) + 30
        card = Image.new("RGBA", (mw, hh), (20, 20, 24, 240)); d = ImageDraw.Draw(card)
        d.rectangle((0, 0, mw, 6), fill=(255, 77, 109, 255))
        d.text((32, 34), srcl, font=fs_, fill=(255, 77, 109))
        for i, r in enumerate(rows): d.text((32, 84 + i * 62), r, font=fh, fill=WHITE)
    rot = b.get("rot", -2.0)
    sh = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0)); sh.paste(Image.new("RGBA", card.size, (0, 0, 0, 150)), (40, 52))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); sh.alpha_composite(card, (40, 40))
    out = sh.rotate(rot, resample=Image.BICUBIC, expand=True)
    _INSET[key] = out; return out


MF = {}
def MFont(w, s):
    k = (w, s)
    if k not in MF: MF[k] = ImageFont.truetype(os.path.join(FD, f"Montserrat-{w}.ttf"), s)
    return MF[k]
PINK = (255, 77, 109)
DOCF = {"typewriter": "SpecialElite-Regular.ttf", "serif": "PlayfairDisplay-Italic.ttf"}
def _serif(s):
    k = ("serif", s)
    if k not in MF: MF[k] = ImageFont.truetype(os.path.join(FD, "NotoSerifKR-SemiBold.ttf"), s)
    return MF[k]


def _docfont(name, s):
    k = ("doc", name, s)
    if k not in MF: MF[k] = ImageFont.truetype(os.path.join(FD, DOCF.get(name, DOCF["typewriter"])), s)
    return MF[k]


def _tw(b, lines):
    """다큐 4종 시작 시각: say(그 낱말)를 말하는 순간 — 줄 안 글자 위치 비율로 어림. 없으면 줄 시작 + at초"""
    if not lines: return float(b.get("at", 0))
    if b.get("say"):   # 줄 번호 대신 낱말로 찾는다(줄 번호는 렌더에서 바뀔 수 있음)
        for a0, d0, txt in lines:
            if b["say"] in txt: return a0 + d0 * txt.index(b["say"]) / max(1, len(txt)) - .1 + float(b.get("at", 0))
    i = min(b.get("line", 0), len(lines) - 1); a0, d0, txt = lines[i][0], lines[i][1], lines[i][2]
    return a0 + float(b.get("at", 0))


def _tend(b, lines, t0, mn=3.0):
    """끝 시각: 그 줄이 끝날 때(최소 mn초). until_scene 이면 장면 끝까지"""
    if b.get("until_scene") or not lines: return max(t0 + mn, _scene_end(lines) - .2)
    key = b.get("until_say") or b.get("say")
    if key:
        for a0, d0, txt in lines:
            if key in txt: return max(t0 + mn, a0 + d0 + float(b.get("tail", .3)))
    i = min(b.get("line", 0), len(lines) - 1); return max(t0 + mn, lines[i][0] + lines[i][1] + float(b.get("tail", .3)))


def _ptxt(d, xy, t, f, fill, a, sh=True):
    if sh:
        for dx, dy in ((2, 3), (0, 2)): d.text((xy[0] + dx, xy[1] + dy), t, font=f, fill=(0, 0, 0, int(150 * a)))
    d.text(xy, t, font=f, fill=(*fill[:3], int(255 * a)))


def _doc4(im, b, u, lines):
    k = b["kind"]; t0 = _tw(b, lines); p = u - t0
    if p < 0: return im
    if k == "chapcard":   # 장 제목 카드: 검은 화면 + 제N장 + 제목 + 핑크 밑줄 (장면 전체)
        end_ = t0 + float(b.get("dur", 2.0)); a = eout(p / .5) * (1 - eio((u - (end_ - .4)) / .4))   # 장면 lead(말 앞 무음) 동안만 — 말이 시작되기 직전에 걷힌다
        if a <= 0: return im
        bg = Image.new("RGBA", im.size, (8, 8, 10, int(255 * min(1, eout(p / .25)) * (1 - eio((u - (end_ - .4)) / .4)))))
        im.alpha_composite(bg); d = ImageDraw.Draw(im, "RGBA")
        f1 = F("Medium", 44); f2 = F("Bold", 140); t1 = b.get("no", ""); t2 = b["text"]
        w2 = d.textlength(t2, font=f2); x2 = (W - w2) / 2
        d.text(((W - d.textlength(t1, font=f1)) / 2, 410), t1, font=f1, fill=(170, 170, 175, int(255 * a)))
        d.text((x2, 470 + 14 * (1 - eout(p / .6))), t2, font=f2, fill=(255, 255, 255, int(255 * a)))
        q = eout((p - .35) / .5)
        if q > 0: d.rounded_rectangle([x2, 660, x2 + w2 * q, 672], 6, fill=(*PINK, int(255 * a)))
        return im
    end = _tend(b, lines, t0, b.get("min", 3.0)); fade = 1 - eio((u - end) / .45)
    if fade <= 0: return im
    if k == "slate":   # 장소·시대: 왼쪽 위 — 핑크 짧은 선 → 이름이 한 글자씩 → 연도
        d = ImageDraw.Draw(im, "RGBA"); x, y = 120, 128
        q = eout(p / .3); d.rectangle([x, y, x + 56 * q, y + 4], fill=(255, 255, 255, int(200 * fade)))   # 12/10 15:35 대표: 핑크 빼고, 글자 80%
        t = b["text"]; n = min(len(t), int(max(0, p - .15) / .05) + 1)
        _ptxt(d, (x, y + 20), t[:n], F("ExtraBold", 50), WHITE, fade)
        if b.get("sub"):
            sf = MFont("Light", 44) if b["sub"].isascii() else F("Medium", 35)   # 한글 설명은 SUIT (몬트세랏엔 한글 없음)
            _ptxt(d, (x + 2, y + 84), b["sub"], sf, (225, 225, 225), fade * eout((p - .5) / .5))
    elif k == "callout":   # 코드 선 효과: 모양(타원·사각) 테두리 → 지시선 → 이름표
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); q = eout(p / .7)
        if b.get("ellipse"):
            x0, y0, x1, y1 = b["ellipse"]; d.arc([x0, y0, x1, y1], -90, -90 + 360 * q, fill=(*PINK, 255), width=5)
        if b.get("rect"):
            x0, y0, x1, y1 = b["rect"]; per = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]; tot = 2 * ((x1 - x0) + (y1 - y0)); left = tot * q
            for (ax, ay), (bx, by) in zip(per, per[1:]):
                sl = math.hypot(bx - ax, by - ay); r = min(1, left / sl) if sl else 1
                if r <= 0: break
                d.line([(ax, ay), (ax + (bx - ax) * r, ay + (by - ay) * r)], fill=(*PINK, 255), width=5); left -= sl
        pts = b.get("path") or []
        if pts:
            ql = eout((p - .45) / .5); segs = list(zip(pts, pts[1:])); tot = sum(math.hypot(bx - ax, by - ay) for (ax, ay), (bx, by) in segs) or 1; left = tot * ql
            if ql > 0: d.ellipse([pts[0][0] - 9, pts[0][1] - 9, pts[0][0] + 9, pts[0][1] + 9], fill=(*PINK, 255))
            for (ax, ay), (bx, by) in segs:
                sl = math.hypot(bx - ax, by - ay); r = min(1, left / sl) if sl else 1
                if r <= 0: break
                d.line([(ax, ay), (ax + (bx - ax) * r, ay + (by - ay) * r)], fill=(255, 255, 255, 255), width=3); left -= sl
        if fade < 1: al = np.asarray(L).copy(); al[..., 3] = (al[..., 3] * fade).astype(np.uint8); L = Image.fromarray(al, "RGBA")
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(7))); im.alpha_composite(L)
        if b.get("title"):
            r = eout((p - .9) / .45) * fade; tx, ty = b.get("tpos", (pts[-1][0] - 300, pts[-1][1] - 140) if pts else (120, 120)); d2 = ImageDraw.Draw(im, "RGBA")
            _ptxt(d2, (tx, ty + 10 * (1 - r)), b["title"], F("ExtraBold", 54), WHITE, r)
            if b.get("sub"): _ptxt(d2, (tx, ty + 70 + 10 * (1 - r)), b["sub"], F("Medium", 36), (225, 225, 225), r)
    elif k == "typed":   # 실사 문서 위에 한 글자씩 타이핑 → 핑크 형광펜이 쓸고 지나감
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x, y = b["xy"]; f = _docfont(b.get("font", "typewriter"), b.get("size", 64))   # 2026-12-10 대표 "필기체나 세리프체로"
        cps = float(b.get("cps", .05)); t = b["text"]; n = min(len(t), int(p / cps) + 1); tw = d.textlength(t, font=f); done = len(t) * cps
        h = eout((p - done - .2) / .5)
        if h > 0 and b.get("highlight"): d.rectangle([x - 14, y - 4, x - 14 + (tw + 28) * h, y + b.get("size", 64) * 1.25], fill=(*PINK, 150))   # 15:35 대표: 핑크 형광펜 기본 끔
        d.text((x, y), t[:n], font=f, fill=(32, 26, 22, 235))
        L = L.rotate(b.get("angle", 0), center=(x, y), resample=Image.BICUBIC)
        if fade < 1: al = np.asarray(L).copy(); al[..., 3] = (al[..., 3] * fade).astype(np.uint8); L = Image.fromarray(al, "RGBA")
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(.6)))
    elif k == "card":   # 한 문장 카드: 화면을 어둡게·흐리게, 큰 글씨, 핵심에 핑크 밑줄 — 이 줄은 자막을 끈다(render2 NOSUB)
        g = eout(p / .45) * fade
        dim = im.filter(ImageFilter.GaussianBlur(3)); a = np.asarray(dim).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W]; vg = 1 - .55 * np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2, 0, 1)   # 가운데는 사진이 비치고 가장자리는 어둡게
        a[..., :3] *= (.36 * vg)[..., None]
        dim = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); im = Image.blend(im, dim, g)
        # 2026-12-10 13:46 대표: 고딕 대신 세리프(노토 세리프, 조금 두껍게) + 밑줄 없이 문장 앞뒤 따옴표 — 다큐 인용구처럼
        d = ImageDraw.Draw(im, "RGBA"); f = _serif(68); sp = 5; rows = list(b["rows"]); y0 = H // 2 - 57 * len(rows)   # 15:35 대표 "하이라이트가 너무 커, 80%로"
        if b.get("quote", True): rows[0] = "“" + rows[0]; rows[-1] = rows[-1] + "”"
        for i, t in enumerate(rows):
            r = eout((p - .2 - i * .5) / .45) * fade
            if r <= 0: continue
            w = sum(d.textlength(c, font=f) + sp for c in t) - sp; x = (W - w) / 2; y = y0 + i * 112 + 10 * (1 - r)
            col = (255, 255, 255) if i == len(rows) - 1 else (218, 218, 222)
            for c in t:
                d.text((x + 2, y + 3), c, font=f, fill=(0, 0, 0, int(120 * r))); d.text((x, y), c, font=f, fill=(*col, int(255 * r))); x += d.textlength(c, font=f) + sp
        # 13:48 대표 "너무 썰렁" → 다큐 인용 카드 디테일: 가는 선 + 출처(누가·언제) + 비네트
        yb = y0 + len(rows) * 112 + 32; r = eout((p - .4 - len(rows) * .5) / .5) * fade
        if r > 0 and b.get("by"):
            fb = F("SemiBold", 32); bw = d.textlength(b["by"], font=fb)   # 13:49 대표: 하단 줄 조금 더 잘 보이게
            d.line([(W / 2 - 32 * r, yb), (W / 2 + 32 * r, yb)], fill=(255, 255, 255, int(210 * r)), width=2)
            d.text(((W - bw) / 2 + 2, yb + 24), b["by"], font=fb, fill=(0, 0, 0, int(140 * r))); d.text(((W - bw) / 2, yb + 22), b["by"], font=fb, fill=(222, 222, 228, int(255 * r)))
        if b.get("tag"):   # 왼쪽 위 작은 장소·연도 (카드도 장면의 일부라는 느낌)
            ft_ = MFont("Light", 30); d.text((120, 110), b["tag"], font=ft_, fill=(200, 200, 205, int(200 * g)))
    return im


def _broadcast(im, beats, u, lines):
    for b in beats:
        if b.get("kind") in ("slate", "callout", "typed", "card", "chapcard"):
            im = _doc4(im, b, u, lines); continue
        if b.get("kind") == "inset":
            p = u - _t0(b, lines)
            if p < 0: continue
            hold = (float(b["until"]) - _t0(b, lines)) if b.get("until") is not None else (_scene_end(lines) - _t0(b, lines) - .2)
            if b.get("dur"): hold = min(hold, float(b["dur"]))   # 2026-11-30 21:03 대표 "너무 오래 띄우지 마"
            a = min(eout(p / .45), 1 - eio((p - hold + .4) / .4))
            if a <= 0: continue
            c = _inset_card(b); x = (W - c.width - 70) if b.get("pos", "right") == "right" else 70 if b.get("pos") == "left" else (W - c.width) // 2
            y = max(30, (H - 250 - c.height) // 2 + 40) + int((1 - a) * 40)
            if b.get("y") == "low": y = H - 235 - c.height + int((1 - a) * 40)   # 21:03 대표 "화면(얼굴)을 가리면 안 되지, 좀 낮게": 자막 바로 위
            if a < 1: c = c.copy(); al = np.asarray(c).copy(); al[..., 3] = (al[..., 3] * a).astype(np.uint8); c = Image.fromarray(al, "RGBA")
            im.alpha_composite(c, (int(x), int(y)))
            continue
        p = u - _t0(b, lines)
        if p < 0: continue
        k = b["kind"]
        if k == "stamp":   # 왼쪽 위 장소·날짜: 타자기처럼 한 글자씩 + 깜빡이는 커서, 5초 뒤 사라짐
            hold = max(b.get("hold", 5.0), _scene_end(lines) - _t0(b, lines) - .3); fade = 1 - eio((p - hold) / .8)
            if fade <= 0: continue
            t = b["text"]; n = min(len(t), int(p / .045)); d = ImageDraw.Draw(im, "RGBA"); f = F("Bold", 40)   # 2026-11-17 대표님: 작아 보여 30→40
            sy = H - 300; d.rectangle([150, sy, 157, sy + 46], fill=(*RED, int(255 * fade)))
            _st(d, (172, sy), t[:n], font=f, fill=(*WHITE, int(235 * fade)))
            if n < len(t) or int(p * 2.2) % 2 == 0:
                cx = 172 + d.textlength(t[:n], font=f) + 4; d.rectangle([cx, sy + 5, cx + 16, sy + 44], fill=(*WHITE, int(200 * fade)))
        elif k == "lower" and DESIGN2[0]:   # v2: 다큐 이름표
            import vn2
            hold = max(b.get("hold", 5.0), _scene_end(lines) - _t0(b, lines) - .3); fade = 1 - eio((p - hold) / .8)
            if b.get("until"): hold = float(b["until"]) - _t0(b, lines); fade = 1 - eio((p - hold) / float(b.get("fade_out", .2)))   # 2026-11-19 대표 v5: 뉴스 원음 장면은 이름표를 원음 구간(2초 남짓)만 아래 빈 띠에 두고, 더빙 자막이 나오기 전에 걷는다
            # r180 ③ (대표 11/19 16:40 "너무 빨리 사라짐"): 최소 3초, 자막보다 높은 자리 → 자막이 나와도 걷지 않는다 (until 이 짧아도 3초 이상)
            if hold < TAG_MIN: hold = TAG_MIN; fade = 1 - eio((p - hold) / .4)
            if fade <= 0: continue
            im = im.convert("RGBA") if im.mode != "RGBA" else im
            y_ = NEWS_TAG_Y if NEWS[0] else b.get("y2")
            if y_ is not None and y_ + 132 > SUB_TOP: y_ = SUB_TOP - 140   # 이름표 아래 끝(+132)이 자막 윗선을 넘지 않게
            vn2.nametag(im, b["text"], b.get("sub", ""), p, fade, y=y_)
        elif k == "tag" and DESIGN2[0]:   # 2026-11-19 v6 대표 "6일 동안 여러 사건이 와다다다": 말 한 줄마다 바뀌는 사건 꼬리표 (다음 줄이 시작되면 바로 바뀜)
            import vn2
            i_ = min(b.get("line", 0), len(lines) - 1); end_ = lines[i_ + 1][0] if i_ + 1 < len(lines) else _scene_end(lines) + 1.0
            if u >= end_: continue
            im = im.convert("RGBA") if im.mode != "RGBA" else im
            vn2.nametag(im, b["text"], b.get("sub", ""), max(p, 0) * 2.5, 1.0, y=b.get("y2"))
        elif k == "lower":   # 하단 자막띠: 금색 세로선이 서고 이름·설명이 옆에서 밀려 들어온다
            hold = max(b.get("hold", 5.0), _scene_end(lines) - _t0(b, lines) - .3); fade = 1 - eio((p - hold) / .8)
            if fade <= 0: continue
            # 2026-11-09 대표님: 자막과 겹침 → 하단 띠를 위로
            y = b.get("y", H - 372); q = eout(p / .35); r = eout((p - .15) / .45); d = ImageDraw.Draw(im, "RGBA")
            mt = ImageDraw.Draw(im); ssz = 32   # 2026-11-12: 글자가 띠 밖으로 잘리지 않게 띠 너비를 글자에 맞추고, 너무 길면 설명 글자를 줄인다
            while ssz > 24 and mt.textlength(b.get("sub", ""), font=F("SemiBold", ssz)) > W - 420: ssz -= 2
            bw = max(900, 60 + max(mt.textlength(b["text"], font=F("Heavy", 50)), mt.textlength(b.get("sub", ""), font=F("SemiBold", ssz))))
            bg = Image.new("RGBA", im.size); ImageDraw.Draw(bg).rectangle([120, y - 10, 120 + bw * r, y + 120], fill=(*_PANEL(), int(170 * fade))); im.alpha_composite(bg)
            d = ImageDraw.Draw(im, "RGBA"); d.rectangle([120, y - 10 + 130 * (1 - q), 128, y + 120], fill=(*GOLD, int(255 * fade)))
            _st(d, (150 - 30 * (1 - r), y + 4), b["text"], font=F("Heavy", 50), fill=(*WHITE, int(255 * r * fade)))
            if b.get("sub"): _st(d, (150 - 30 * (1 - r), y + 68), b["sub"], font=F("SemiBold", ssz), fill=(*GOLD, int(255 * r * fade)))
        elif k == "acct":   # 2026-11-07 SOXL 편: 반복 등장하는 '계좌 카드' — 오른쪽 위 어두운 유리 카드(흰 판 아님), 금색 윗선, 라벨·큰 숫자(from→to 세어 내려감)·보조 줄
            hold = b.get("hold", 999.0); fade = 1 - eio((p - hold) / .5)
            if fade <= 0: continue
            r = eout(p / .45) * fade; cw, ch = 500, 250 + 44 * len(b.get("rows", []))
            x0 = W - 110 - cw + int(40 * (1 - eout(p / .45))); y0 = 118
            bg = Image.new("RGBA", im.size); bd = ImageDraw.Draw(bg)
            bd.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], 18, fill=(*_PANEL(), int(205 * r)), outline=(*GOLD, int(120 * r)), width=2)
            im.alpha_composite(bg); d = ImageDraw.Draw(im, "RGBA")
            _st(d, (x0 + 28, y0 + 40), b.get("label", ""), font=F("SemiBold", 30), fill=(*GOLD, int(255 * r)))
            fa, to = b.get("from"), b.get("to"); unit = b.get("unit", "만 원")
            if fa is not None and to is not None:
                c = eout((p - b.get("delay", .5)) / b.get("count", 1.6)); v = fa + (to - fa) * c
            else: v = to if to is not None else fa
            vt = (b.get("text") or f"{v:,.0f}{unit}") if v is not None else b.get("text", "")
            col = TONE.get(b.get("color"), WHITE) if (fa is None or c >= .999) else WHITE
            _st(d, (x0 + 28, y0 + 86), vt, font=F("Heavy", 92), fill=(*col, int(255 * r)))
            yy = y0 + 196
            for row in b.get("rows", []):
                _st(d, (x0 + 28, yy), row, font=F("Bold", 32), fill=(*WHITE, int(235 * r))); yy += 44
            if b.get("sub"): _st(d, (x0 + 28, yy + 4), b["sub"], font=F("SemiBold", 24), fill=(*GRAY, int(255 * r)))
        elif k == "quote":   # 인용 카드: 화면을 어둡게, 큰 금색 따옴표, 한 줄씩 떠오르는 문장, 말한 사람
            a = np.asarray(im).astype(np.float32); g = eout(p / .5); a[..., :3] *= (1 - .62 * g); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
            d = ImageDraw.Draw(im, "RGBA"); rows = b["rows"]; f = F("Bold", 66); y0 = H // 2 - 70 * len(rows) // 2 - 40
            d.text((W // 2, y0 - 70), "“", font=F("Heavy", 180), fill=(*GOLD, int(220 * g)), anchor="mm")
            for i, t in enumerate(rows):
                r = eout((p - .4 - i * .7) / .6)
                if r > 0: _st(d, (W // 2, y0 + 60 + i * 88 + 12 * (1 - r)), t, font=f, fill=(*WHITE, int(255 * r)), anchor="mm")
            r = eout((p - .5 - len(rows) * .7) / .5)
            if r > 0: _st(d, (W // 2, y0 + 80 + len(rows) * 88), "— " + b.get("by", ""), font=F("SemiBold", 46), fill=(*GOLD, int(255 * r)), anchor="mm")
    return im


def punch_times(beats, lines):
    """오디오용: (펀치 시각들, 표 줄 시각들, 아이콘 시각들) — 장면 안 시각(초)"""
    pt, tt, it = [], [], []
    for b in beats or []:
        k = b.get("kind")
        if k not in ("punch", "table", "icon"): continue
        t0 = _t0(b, lines)
        if k == "punch": pt.append(t0)
        elif k == "table": tt += [t0 + .35 + .45 * r for r in range(len(b.get("rows", [])))]
        else: it.append(t0)
    return pt, tt, it


def _numparts(text):
    """'3,000조' '-5.5%' '600조 원' → (앞, 값, 소수, 콤마, 뒤) / 없으면 None"""
    m = re.match(r"([+\-]?)(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(.*)$", text.strip())
    if not m: return None
    raw = m.group(2); dec = len(raw.split(".")[1]) if "." in raw else 0
    return m.group(1), float(raw.replace(",", "")), dec, "," in raw or float(raw.replace(",", "")) >= 1000, m.group(3)


def _punches(im, pu, u, lines):
    mark_punch_order(pu, lines)
    if DESIGN2[0]:
        import vn2
        for b in pu:
            t0, hold = _punch_win(b, lines); p = u - t0
            if p < -0.05 or p > hold + .8: continue
            fade = (1 - eio((p - hold) / .8)) * eout((p + .05) / .35)
            if vn2.is_number(b["text"]): im = vn2.number(im, b["text"], b.get("sub", ""), p, fade, None if b.get("clock") else _numparts(b["text"]))
            else: im = vn2.phrase(im, b["text"], b.get("sub", ""), p, fade)
        return im
    for b in pu:
        t0 = _t0(b, lines); p = u - t0
        hold = max(3.0, b.get("hold", PUNCH_HOLD), min(_scene_end(lines) - t0 - .3, 6.0))   # 2026-11-12 대표님: 숫자를 보고 갈 여운
        if p < -0.05 or p > hold + .8: continue
        fade = 1 - eio((p - hold) / .8)
        col = _tone(b, WHITE); soft = b.get("style") == "soft"   # soft: 번쩍·흔들림·쾅 없이 조용히 떠오르는 약한 박자 (강약 조절, 2026-11-06)
        if soft: fade *= eout((p + .05) / .7)
        # 뒤 화면을 눌러 어둡게 (가운데 숫자에 집중)
        dk = eout((p + .05) / .2) * fade * (.7 if soft else 1)
        # 2026-11-13 대표: 숫자 뒤 사진의 가는 선(빗줄기·전선 등)이 글자 사이로 보인다 → 숫자가 뜨는 동안 뒤 사진을 흐리게
        if dk > 0.02: im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(10)), min(1.0, dk))
        a = np.asarray(im).astype(np.float32)
        a[..., :3] *= (1 - .62 * dk)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        txt = b["text"]; n = None if b.get("clock") else _numparts(txt)
        if b.get("clock") and p > -0.05:   # 2026-11-06 대표님: "00:00 → 24:00 빠르게 시간 올라가는 효과" — 시계처럼 세어 올라간다
            a_, b_ = (int(x) for x in txt.split(":")); tot = a_ * 60 + b_; v = int(round(tot * eout(max(0, p) / b.get("count", 1.0))))
            txt = f"{v // 60:02d}:{v % 60:02d}"
        if n and p > 0:
            c = eout(p / .7); v = n[1] * c
            body = f"{v:,.{n[2]}f}" if n[3] else f"{v:.{n[2]}f}"
            txt = f"{n[0]}{body}{n[4]}"
        sc = (1.0 + .55 * (1 - eout(p / .28)) if p < .28 else 1.0) if not soft else (0.82 + .04 * eout(p / 2.5))
        fs = int((230 if len(b["text"]) <= 7 else 180 if len(b["text"]) <= 11 else 140) * sc)
        fnt = F("Heavy", fs)
        cx, cy = W // 2, H // 2 - (30 if b.get("sub") else 0)
        al = int(255 * eout((p + .05) / .12) * fade)
        # 빛 번짐
        gl = Image.new("RGBA", im.size); ImageDraw.Draw(gl).text((cx, cy), txt, font=fnt, fill=(*col, int(al * .55)), anchor="mm")
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
        d = ImageDraw.Draw(im, "RGBA")
        d.text((cx + 4, cy + 6), txt, font=fnt, fill=(0, 0, 0, int(al * .6)), anchor="mm")
        d.text((cx, cy), txt, font=fnt, fill=(*col, al), anchor="mm")
        if b.get("sub"):
            r = eout((p - .35) / .4) * fade
            if r > 0:
                bb = d.textbbox((cx, cy), b["text"], font=F("Heavy", fs), anchor="mm")
                yy = bb[3] + 40; lw = 70 * r
                # 2026-11-13 대표: 보조 문구 양옆 장식 선이 긴 문구와 겹친다 → 없앰
                _st(d, (cx, yy + 30 + 10 * (1 - r)), b["sub"], font=F("Bold", 50), fill=(*GOLD, int(255 * r)), anchor="mm")
        # 박히는 순간 번쩍 + 흔들림
        if soft: continue
        if 0 <= p < .16:
            fl = Image.new("RGBA", im.size, (255, 255, 255, int(110 * (1 - p / .16)))); im.alpha_composite(fl)
        if 0 <= p < .35:
            amp = 14 * (1 - p / .35); dx = int(amp * math.sin(p * 90)); dy = int(amp * .7 * math.cos(p * 77))
            im = im.transform(im.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)
    return im


def _table(im, b, p, y):
    """2026-11-12 대표님: 글자 겹침 금지 — 칸 너비를 글자 길이에 맞추고, 화면을 넘으면 글자를 줄인다."""
    cols = b["cols"]; rows = b.get("rows", []); x = b.get("x", 150); n = len(cols)
    tc = [TONE.get(c, WHITE) for c in (b.get("colors") or [None] * n)]
    d = ImageDraw.Draw(im, "RGBA"); ga = eout(p / .35)
    hs, cs = 40, 38
    for _ in range(12):
        ws = []
        for jj in range(n):
            w_ = d.textlength(str(cols[jj]), font=F("Bold", hs))
            for row in rows:
                if jj < len(row): w_ = max(w_, d.textlength(str(row[jj]), font=F("SemiBold", cs)))
            ws.append(max(b.get("cw", 0) if b.get("cw") else 0, w_ + 70, 240))
        if x + sum(ws) <= W - 120 or cs <= 26: break
        hs -= 2; cs -= 2
    xs = [x + sum(ws[:jj]) for jj in range(n)]; tw = sum(ws) - 40
    for jj, c in enumerate(cols):
        _st(d, (xs[jj], y + 8), c, font=F("Bold", hs), fill=(*tc[jj], int(255 * ga)))
    d.line([(x, y + 74), (x + tw * eout(p / .5), y + 74)], fill=(*GOLD, 255), width=3)
    for r, row in enumerate(rows):
        q = eout((p - .35 - .45 * r) / .4)
        if q <= 0: continue
        yy = y + 96 + 84 * r
        for jj, cell in enumerate(row[:n]):
            _st(d, (xs[jj] + 18 * (1 - q), yy), cell, font=F("SemiBold", cs), fill=(*(tc[jj] if b.get("tint_cells") else WHITE), int(255 * q)))
        d.line([(x, yy + 70), (x + tw, yy + 70)], fill=(255, 255, 255, int(40 * q)), width=1)
    if n > 1:   # 가운데 세로선
        for jj in range(1, n):
            xx = xs[jj] - 30; d.line([(xx, y + 90), (xx, y + 90 + (84 * len(rows)) * ga)], fill=(255, 255, 255, 60), width=1)


def _icon(d, name, cx, cy, s, col, w=5):
    """간단한 선 아이콘 (s=반지름)"""
    c = (*col, 255) if len(col) == 3 else col
    if name == "chip":
        d.rounded_rectangle([cx - s * .6, cy - s * .6, cx + s * .6, cy + s * .6], radius=s * .12, outline=c, width=w)
        d.rectangle([cx - s * .25, cy - s * .25, cx + s * .25, cy + s * .25], outline=c, width=w - 1)
        for k in (-.3, 0, .3):
            for a, bb in ((cx + k * s, cy - s * .6), (cx + k * s, cy + s * .6)):
                d.line([(a, bb), (a, bb + (-s * .3 if bb < cy else s * .3))], fill=c, width=w - 1)
            for a, bb in ((cx - s * .6, cy + k * s), (cx + s * .6, cy + k * s)):
                d.line([(a, bb), (a + (-s * .3 if a < cx else s * .3), bb)], fill=c, width=w - 1)
    elif name == "bolt":
        d.polygon([(cx + s * .15, cy - s), (cx - s * .5, cy + s * .1), (cx - s * .02, cy + s * .1), (cx - s * .2, cy + s), (cx + s * .5, cy - s * .15), (cx + s * .02, cy - s * .15)], outline=c, width=w)
    elif name == "dollar":
        d.ellipse([cx - s * .9, cy - s * .9, cx + s * .9, cy + s * .9], outline=c, width=w)
        d.text((cx, cy + 2), "$", font=F("Heavy", int(s * 1.25)), fill=c, anchor="mm")
    elif name == "won":
        d.ellipse([cx - s * .9, cy - s * .9, cx + s * .9, cy + s * .9], outline=c, width=w)
        d.text((cx, cy + 2), "₩", font=F("Heavy", int(s * 1.1)), fill=c, anchor="mm")
    elif name == "building":
        d.rectangle([cx - s * .55, cy - s * .9, cx + s * .2, cy + s * .9], outline=c, width=w)
        d.rectangle([cx + s * .2, cy - s * .3, cx + s * .7, cy + s * .9], outline=c, width=w)
        for yy in (-.55, -.15, .25):
            d.line([(cx - s * .35, cy + yy * s), (cx, cy + yy * s)], fill=c, width=w - 1)
    elif name == "server":
        for k in (-.6, 0, .6):
            d.rounded_rectangle([cx - s * .8, cy + k * s - s * .25, cx + s * .8, cy + k * s + s * .25], radius=6, outline=c, width=w)
            d.ellipse([cx + s * .45, cy + k * s - 5, cx + s * .45 + 10, cy + k * s + 5], fill=c)
    elif name == "warning":
        d.polygon([(cx, cy - s * .9), (cx + s, cy + s * .8), (cx - s, cy + s * .8)], outline=c, width=w)
        d.line([(cx, cy - s * .3), (cx, cy + s * .25)], fill=c, width=w + 1); d.ellipse([cx - 5, cy + s * .45, cx + 5, cy + s * .45 + 10], fill=c)
    elif name in ("up", "down"):
        sg = -1 if name == "up" else 1
        pts = [(cx - s * .9, cy - sg * s * .6), (cx - s * .25, cy + sg * s * .05), (cx + s * .1, cy - sg * s * .25), (cx + s * .85, cy + sg * s * .6)]
        d.line(pts, fill=c, width=w + 1, joint="curve")
        ex, ey = pts[-1]; d.polygon([(ex, ey), (ex - s * .45, ey - sg * s * .02), (ex - s * .05, ey - sg * s * .42)], fill=c)
    elif name == "bank":
        d.polygon([(cx, cy - s * .95), (cx + s, cy - s * .45), (cx - s, cy - s * .45)], outline=c, width=w)
        for k in (-.6, -.2, .2, .6): d.line([(cx + k * s, cy - s * .3), (cx + k * s, cy + s * .6)], fill=c, width=w)
        d.line([(cx - s, cy + s * .8), (cx + s, cy + s * .8)], fill=c, width=w)
    elif name == "globe":
        d.ellipse([cx - s * .9, cy - s * .9, cx + s * .9, cy + s * .9], outline=c, width=w)
        d.ellipse([cx - s * .4, cy - s * .9, cx + s * .4, cy + s * .9], outline=c, width=w - 1)
        d.line([(cx - s * .9, cy), (cx + s * .9, cy)], fill=c, width=w - 1)
    else:
        d.ellipse([cx - s * .5, cy - s * .5, cx + s * .5, cy + s * .5], outline=c, width=w)


def _icon_row(im, b, p, y):
    x = b.get("x", 150); q = eout(p / .35); s = 34 * (.6 + .4 * q) if q < 1 else 34
    col = _tone(b, GOLD)
    ov = Image.new("RGBA", im.size); od = ImageDraw.Draw(ov, "RGBA")
    od.ellipse([x, y + 8, x + 84, y + 92], fill=(*col, int(40 * q)), outline=(*col, int(200 * q)), width=2)
    _icon(od, b.get("name", ""), x + 42, y + 50, s * .72, (*col, int(255 * q)), w=4)
    im.alpha_composite(ov)
    r = eout((p - .12) / .4)
    if r > 0 and b.get("text"):
        _st(ImageDraw.Draw(im, "RGBA"), (x + 110 - 20 * (1 - r), y + 22), b["text"], font=F("Bold", 44), fill=(*_tone({"color": b.get("text_color")}, WHITE), int(255 * r)))
