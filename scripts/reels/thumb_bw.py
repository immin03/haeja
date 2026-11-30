"""쇼츠 표지 흑백 + 핑크 v2 (2026-11-17 22:28 대표님: 글씨가 작다 → 잘된 쇼츠 표지(제목 2줄 크게 → 회사 이름 → 큰 숫자 → 기준 문구 → 얇은 그래프 → 로고) 틀을 흑백+핑크로).
python3 thumb_bw.py <spec.json> <out.jpg>
spec: {photo, l1, l2, name, big, big_label, from_label?, tone: loss|gain, fx?}

v5 (2026-11-30 대표 "썸네일 규칙 좀 따라가 줘 제발 — 롱폼에서 까다롭게 맞추는데 쇼츠에서 같은 실수 반복"): 새 쇼츠 표지는 "v": 5 로만 만든다.
  롱폼 최신 썸네일 틀(11/29 배당 편)과 같은 문법 — 대제목 바로 위 핑크 세로선 배너(tag) + 큰 2줄 제목(흰 글씨, 핵심어 hl 만 핑크)
  + 큰 숫자(무슨 숫자인지 big_label 로 바로 보이게) + 그래프 + 로고. 사진은 예전보다 밝게(11/29 "밝은 썸네일이 클릭 더 많음").
  subject: 표지·제목에 반드시 보여야 하는 주제어 목록(예 ["일본", "배당주"]) — preflight.py 가 확인한다.
  연계 쇼츠는 롱폼 썸네일 A안의 문구를 그대로 살려 같은 영상 시리즈로 알아보게 한다."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
W, H = 1080, 1920; PINK = (255, 77, 109); WH = (255, 255, 255)
def SUIT(w, s): return ImageFont.truetype(os.path.join(HERE, "fonts", f"SUIT-{w}.ttf"), s)
def MON(w, s): return ImageFont.truetype(os.path.join(HERE, "fonts", f"Montserrat-{w}.ttf"), s)
def fit(fn, w, txt, size, maxw):
    while size > 40 and fn(w, size).getlength(txt) > maxw: size -= 4
    return fn(w, size)
def st(base, xy, txt, font, fill, anchor="mm", blur=14, a=210):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text(xy, txt, font=font, fill=(0, 0, 0, a), anchor=anchor)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(base).text(xy, txt, font=font, fill=fill, anchor=anchor)
def render(sp, out):
    ph = Image.open(os.path.join(ROOT, "scripts", "blog", "media", "lib", sp["photo"])).convert("RGB")
    s = max(W / ph.width, H / ph.height); ph = ph.resize((int(ph.width * s) + 1, int(ph.height * s) + 1))
    ox = int((ph.width - W) * sp.get("fx", .5)); ph = ph.crop((ox, 0, ox + W, H))
    a = np.asarray(ph, np.float32); g = a.mean(2, keepdims=True); a = (a * .6 + g * .4) * 1.1
    yy = np.linspace(0, 1, H)[:, None, None]
    m = .30 + .35 * np.clip((.55 - yy) / .45, 0, 1) + .35 * np.clip((yy - .78) / .22, 0, 1)
    if sp.get("v") == 5: m = m * .72   # 2026-11-29 대표: 사진은 더 밝게
    img = Image.fromarray(np.clip(a * (1 - m), 0, 255).astype(np.uint8)).convert("RGBA")
    col = PINK if sp.get("tone", "loss") == "loss" else WH
    if sp.get("layout") == "slogan": return slogan(img, sp, out)
    if sp.get("v") == 5: return v5(img, sp, out, col)
    # 제목 2줄 (흰색 · 둘째 줄 핑크)
    f1 = fit(SUIT, "Heavy", sp["l1"], 150, W - 70); st(img, (W / 2, 250), sp["l1"], f1, WH)   # 22:29 대표님: 제목은 짧게, 글씨는 크게(150 기준)
    f2 = fit(SUIT, "Heavy", sp["l2"], 150, W - 70); st(img, (W / 2, 420), sp["l2"], f2, PINK)
    if min(f1.size, f2.size) < 130: print("  ⚠ 표지 제목이 길어 글씨가 130 아래로 작아졌습니다 — 제목을 더 짧게:", sp["l1"], "/", sp["l2"])
    # 회사 이름 (영문 크게)
    if sp.get("name"): fn = fit(MON, "ExtraBold", sp["name"], 230, W - 90); st(img, (W / 2, 660), sp["name"], fn, WH, blur=18)
    else: s_up = 120   # 22:31 대표님: 영문 회사명이 튀어 보임 → 이름 줄 없이 숫자를 위로·더 크게
    # 큰 숫자
    up = 0 if sp.get("name") else 150
    fb = fit(SUIT, "Heavy", sp["big"], 300 if sp.get("name") else 360, W - 80); st(img, (W / 2, 905 - up), sp["big"], fb, col, blur=20, a=230)
    fl = fit(SUIT, "Bold", sp["big_label"], 50, W - 120); st(img, (W / 2, 1065 - up + (40 if not sp.get("name") else 0)), sp["big_label"], fl, (235, 235, 238))
    # 2026-11-19: trend "none" 이면 그래프를 그리지 않는다 (주가 이야기가 아닌 편 — 세금 등에 하락선이 엉뚱하게 읽히지 않게)
    if sp.get("trend") != "none":
        # 얇은 그래프 (높은 곳 → 낮은 곳)
        d = ImageDraw.Draw(img); x0, x1, y0, y1 = 120, 960, 1215, 1350
        pts = [(x0, y0), (x0 + 260, y0 + 30), (x0 + 430, y1 - 40), (x0 + 600, y1), (x1, y1 + 4)]
        if sp.get("trend") == "up":   # 2026-11-18 실적 호조 편: 낮은 곳 → 높은 곳 (내려가는 선이 '실적 하락'으로 읽히지 않게)
            pts = [(x, y0 + y1 - y) for x, y in pts]
        fill = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(fill).polygon(pts + [(x1, y1 + 90), (x0, y1 + 90)], fill=(*PINK, 46)); img.alpha_composite(fill)
        d = ImageDraw.Draw(img); d.line(pts, fill=PINK, width=9, joint="curve"); d.ellipse([pts[0][0] - 13, pts[0][1] - 13, pts[0][0] + 13, pts[0][1] + 13], fill=WH)
        ye = pts[-1][1]; d.polygon([(x1 + 30, ye), (x1 - 4, ye - 20), (x1 - 4, ye + 20)], fill=PINK)
        if sp.get("from_label"): st(img, (x0 + 10, y0 - 50), sp["from_label"], SUIT("ExtraBold", 50), WH, anchor="lm")
    # 로고 + 핑크 밑줄
    fb2, fl2 = MON("ExtraBold", 64), MON("Light", 64); lw = fb2.getlength("VALUE") + fl2.getlength("NOTE") + 10; lx = (W - lw) / 2; ly = 1560
    st(img, (lx, ly), "VALUE", fb2, WH, anchor="lm"); st(img, (lx + fb2.getlength("VALUE") + 10, ly), "NOTE", fl2, WH, anchor="lm")
    ImageDraw.Draw(img).rounded_rectangle([lx, ly + 46, lx + lw, ly + 56], 5, fill=PINK)
    img.convert("RGB").save(out, quality=92)
def _hl(img, y, txt, hl, size, maxw):
    """한 줄 제목: 흰 글씨, hl 부분만 핑크 (2026-11-29 대표: 글자를 다 핑크로 칠하지 말 것)"""
    f = fit(SUIT, "Heavy", txt, size, maxw); x = (W - f.getlength(txt)) / 2
    i = txt.find(hl) if hl else -1
    parts = [(txt, WH)] if i < 0 else [(txt[:i], WH), (hl, PINK), (txt[i + len(hl):], WH)]
    for t, c in parts:
        if t: st(img, (x, y), t, f, c, anchor="lm", blur=16, a=225); x += f.getlength(t)
    return f.size
def v5_title(img, sp, out):
    """v5 제목만 (2026-11-30 21:43 대표: "첫 줄 빼고, 제목을 최대한 크게, 불필요한 건 안 보여 줘도 돼")
    lines: 2~3줄, 줄마다 폭에 맞춰 최대 크기(첫 줄은 이끄는 말이라 조금 작아도 됨), hl 만 핑크. 배너·숫자·그래프 없음, 로고만."""
    L = sp["lines"]; fs = [fit(SUIT, "Heavy", t, sp.get("max", 230), W - 70) for t in L]
    if min(f.size for f in fs[1:] or fs) < 140: raise SystemExit(f"✗ 표지 제목이 길어 {min(f.size for f in fs)}px — 더 짧게: {L}")
    gap = 24; tot = sum(f.size for f in fs) + gap * (len(fs) - 1); y = 860 - tot / 2
    for t, f in zip(L, fs):
        y += f.size / 2; _hl(img, y, t, sp.get("hl", ""), f.size, W - 70); y += f.size / 2 + gap
    fb2, fl2 = MON("ExtraBold", 64), MON("Light", 64); lw = fb2.getlength("VALUE") + fl2.getlength("NOTE") + 10; lx = (W - lw) / 2; ly = 1560
    st(img, (lx, ly), "VALUE", fb2, WH, anchor="lm"); st(img, (lx + fb2.getlength("VALUE") + 10, ly), "NOTE", fl2, WH, anchor="lm")
    ImageDraw.Draw(img).rounded_rectangle([lx, ly + 46, lx + lw, ly + 56], 5, fill=PINK)
    img.convert("RGB").save(out, quality=92)
def v5(img, sp, out, col):
    if sp.get("lines"): return v5_title(img, sp, out)
    tag = sp.get("tag", "").strip()
    if not tag: raise SystemExit("✗ v5 표지에 tag(제목 위 배너 문구)가 없습니다")
    ft = fit(SUIT, "Heavy", tag, 66, W - 160); tw = ft.getlength(tag); x0 = (W - (tw + 34)) / 2; yb = 250
    ImageDraw.Draw(img).rectangle([x0, yb - 38, x0 + 12, yb + 38], fill=PINK); st(img, (x0 + 34, yb), tag, ft, WH, anchor="lm", blur=10, a=200)
    s1 = _hl(img, 410, sp["l1"], sp.get("hl1", sp.get("hl", "")), 150, W - 70)
    s2 = _hl(img, 575, sp["l2"], sp.get("hl2", sp.get("hl", "")), 150, W - 70)
    if min(s1, s2) < 124: raise SystemExit(f"✗ 표지 제목이 길어 글씨가 {min(s1, s2)}px 로 작아졌습니다 — 더 짧게: {sp['l1']} / {sp['l2']}")
    fb = fit(SUIT, "Heavy", sp["big"], 170, W - 90); st(img, (W / 2, 800), sp["big"], fb, col, blur=20, a=230)
    fl = fit(SUIT, "Bold", sp["big_label"], 50, W - 120); st(img, (W / 2, 925), sp["big_label"], fl, (240, 240, 242))
    if sp.get("trend") != "none":
        d = ImageDraw.Draw(img); x0, x1, y0, y1 = 120, 960, 1090, 1225
        pts = [(x0, y0), (x0 + 260, y0 + 30), (x0 + 430, y1 - 40), (x0 + 600, y1), (x1, y1 + 4)]
        if sp.get("trend") == "up": pts = [(x, y0 + y1 - y) for x, y in pts]
        fill = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(fill).polygon(pts + [(x1, y1 + 90), (x0, y1 + 90)], fill=(*PINK, 46)); img.alpha_composite(fill)
        d = ImageDraw.Draw(img); d.line(pts, fill=PINK, width=9, joint="curve"); d.ellipse([pts[0][0] - 13, pts[0][1] - 13, pts[0][0] + 13, pts[0][1] + 13], fill=WH)
        ye = pts[-1][1]; d.polygon([(x1 + 30, ye), (x1 - 4, ye - 20), (x1 - 4, ye + 20)], fill=PINK)
    fb2, fl2 = MON("ExtraBold", 64), MON("Light", 64); lw = fb2.getlength("VALUE") + fl2.getlength("NOTE") + 10; lx = (W - lw) / 2; ly = 1560
    st(img, (lx, ly), "VALUE", fb2, WH, anchor="lm"); st(img, (lx + fb2.getlength("VALUE") + 10, ly), "NOTE", fl2, WH, anchor="lm")
    ImageDraw.Draw(img).rounded_rectangle([lx, ly + 46, lx + lw, ly + 56], 5, fill=PINK)
    img.convert("RGB").save(out, quality=92)
def slogan(img, sp, out):
    """2026-11-20 대표 09:15 표지(Y261120a): 3줄 단정형 — l1 흰색 크게 / l2 가장 크게(폭 85% 이상) 핑크 / l3 흰색에 hl(숫자)만 핑크·l2 의 약 1/2.
    그 외 글자·각주 없음, V 로고만 오른쪽 위 작게. 글자 뒤는 어둡게."""
    dark = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(dark).rectangle([0, 120, W, 1000], fill=(0, 0, 0, 120))
    img.alpha_composite(dark.filter(ImageFilter.GaussianBlur(60)))
    f2 = SUIT("Heavy", 400)
    while f2.getlength(sp["l2"]) > W - 60: f2 = SUIT("Heavy", f2.size - 4)
    if f2.getlength(sp["l2"]) < .85 * W: print("  ⚠ 둘째 줄 폭이 85% 미만")
    f1 = fit(SUIT, "Heavy", sp["l1"], min(150, int(f2.size * .9)), W - 100)
    st(img, (W / 2, 330), sp["l1"], f1, WH, blur=16, a=230)
    st(img, (W / 2, 330 + f1.size * .55 + f2.size * .62), sp["l2"], f2, PINK, blur=20, a=240)
    y3 = 330 + f1.size * .55 + f2.size * 1.24 + 60
    t3, hl = sp["l3"], sp.get("hl", "")
    f3 = fit(SUIT, "Heavy", t3, int(f2.size * .5), W - 100)
    x = (W - f3.getlength(t3)) / 2; i = t3.find(hl) if hl else -1
    parts = [(t3, WH)] if i < 0 else [(t3[:i], WH), (hl, PINK), (t3[i + len(hl):], WH)]
    for txt, c in parts:
        if txt: st(img, (x, y3), txt, f3, c, anchor="lm", blur=14, a=230); x += f3.getlength(txt)
    # V 로고만 작게 (오른쪽 위)
    fv = MON("ExtraBold", 54); st(img, (W - 70, 90), "V", fv, WH, blur=8); ImageDraw.Draw(img).rounded_rectangle([W - 92, 122, W - 48, 128], 3, fill=PINK)
    img.convert("RGB").save(out, quality=92)

if __name__ == "__main__":
    render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
