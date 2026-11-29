"""금리 편 썸네일 교체 3안 (2026-11-29, 클릭률 낮아 교체)
틀: 배당 편(L261129-jpcn-div)과 같은 render2 — 흑백 실사 + 오른쪽 빛 + 핑크 세로선 배너 + Heavy 2줄
대표 11/29 16:28 "이런 느낌, 밝게만 해" → 사진 어두운 쪽·왼쪽 그라데이션만 밝게(BRIGHT), 나머지는 render2 그대로
사용: python3 scripts/youtube/long/drafts/L261204-rate_thumbs_v3.py <out_dir>
"""
import importlib.util, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("soxl_pov_thumbs", os.path.join(HERE, "L261207-soxl-pov_thumbs.py"))
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
TW, TH, PINK = m.TW, m.TH, m.PINK

SETS = [
    dict(file="thumb_a.jpg", photo="il_L261107m_silhouette_screens.jpeg", face=(.5, .45), zoom=1.28, subj=.47, fpos=.71,
         top="12월 9일 연준 금리 결정", top_hi="12월 9일", l1=[("금리 오르면", "w")], l2=[("내 주식", "pink"), (" 왜 빠지나", "w")]),
    dict(file="thumb_b.jpg", photo="il_R1204b_crash1929.png", face=(.5, .45), zoom=1.0,
         top="1929 · 2000 · 2022", top_hi="", l1=[("버블은 늘", "w")], l2=[("금리", "pink"), ("가 터뜨렸다", "w")]),
    dict(file="thumb_c.jpg", photo="il_R1204b_eccles.png", face=(.5, .45), zoom=1.0,
         top="12월 9일 연준 금리 결정", top_hi="12월 9일", l1=[("금리", "pink"), (" 모르면", "w")], l2=[("투자하지 마세요", "w")]),
]

# 밝기 (render2 기본: dark .45 · lit 1.2 · 왼쪽 그라데이션 235)
BRIGHT = dict(dark=.78, lit=1.32, left=205, bottom=165)


def grade(t):
    im = Image.open(os.path.join(m.LIB, t["photo"])).convert("RGB")
    s = max(TW / im.width, TH / im.height) * t["zoom"]
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = (im.width - TW) // 2; y0 = (im.height - TH) // 2
    if t.get("subj"):   # 인물(subj, 원본 가로 비율)을 화면 오른쪽 fpos 지점으로
        x0 = max(0, min(im.width - TW, int(im.width * t["subj"] - TW * t.get("fpos", .70))))
    im = im.crop((x0, y0, x0 + TW, y0 + TH))
    g = ImageEnhance.Color(im).enhance(.12)
    g = ImageEnhance.Contrast(g).enhance(1.25)
    g = Image.merge("RGB", [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(g.split(), (.94, .97, 1.04))])
    mk = Image.new("L", (TW, TH), 0); d = ImageDraw.Draw(mk)
    fx, fy = int(TW * .68), int(TH * .40)
    for r in range(700, 0, -6):
        d.ellipse([fx - r, fy - int(r * 1.05), fx + r, fy + int(r * 1.05)], fill=int(255 * (1 - r / 700) ** .55))
    mk = mk.filter(ImageFilter.GaussianBlur(40))
    out = Image.composite(ImageEnhance.Brightness(g).enhance(BRIGHT["lit"]), ImageEnhance.Brightness(g).enhance(BRIGHT["dark"]), mk).convert("RGBA")
    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([int(TW * .80), int(TH * .02), int(TW * 1.15), int(TH * .95)], fill=(*PINK, 70))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    L = Image.new("RGBA", (TW, TH)); ld = ImageDraw.Draw(L)   # 글씨 자리(왼쪽·아래)만 살짝 어둡게
    for x in range(TW): ld.line([x, 0, x, TH], fill=(0, 0, 0, int(BRIGHT["left"] * max(0, 1 - x / (TW * .66)) ** 1.5)))
    out.alpha_composite(L)
    B = Image.new("RGBA", (TW, TH)); bd = ImageDraw.Draw(B)
    for y in range(TH // 2, TH): bd.line([0, y, TW, y], fill=(0, 0, 0, int(BRIGHT["bottom"] * ((y - TH / 2) / (TH / 2)) ** 1.4)))
    out.alpha_composite(B)
    return out


m.grade = grade   # render2가 이 grade를 쓰게

if __name__ == "__main__" and os.environ.get("TONE") != "light":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: m.render2(t, os.path.join(out, t["file"]))


# ── 밝은 톤 (2026-11-29 16:58 대표: "톤 자체를 더 밝게, 텍스트도 화이트가 아닌 걸로") ──
# 사진을 밝은 흑백으로 · 글씨 쪽(왼쪽 아래)은 흰 안개 · 제목은 진한 검정 + 핵심어 핑크 · 배너·로고도 검정
INK = (17, 17, 20, 255)


def grade_light(t):
    im = Image.open(os.path.join(m.LIB, t["photo"])).convert("RGB")
    s = max(TW / im.width, TH / im.height) * t["zoom"]
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = (im.width - TW) // 2; y0 = (im.height - TH) // 2
    im = im.crop((x0 + int(t.get("shift", 0)), y0, x0 + TW + int(t.get("shift", 0)), y0 + TH)) if t.get("shift") else im.crop((x0, y0, x0 + TW, y0 + TH))
    g = ImageEnhance.Color(im).enhance(.10)
    g = ImageEnhance.Contrast(g).enhance(.92)
    g = g.point(lambda v: int(255 * ((v / 255) ** .55)))          # 감마로 밝게(어두운 곳을 끌어올림)
    g = ImageEnhance.Brightness(g).enhance(1.08)
    out = g.convert("RGBA")
    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))            # 오른쪽 위 핑크 빛(배당 편 틀의 림라이트를 밝은 톤으로)
    ImageDraw.Draw(glow).ellipse([int(TW * .78), int(-TH * .10), int(TW * 1.15), int(TH * .80)], fill=(*PINK, 46))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(110)))
    W_ = Image.new("RGBA", (TW, TH)); wd = ImageDraw.Draw(W_)     # 글씨 자리 흰 안개: 왼쪽 + 아래
    for x in range(TW): wd.line([x, 0, x, TH], fill=(250, 250, 250, int(235 * max(0, 1 - x / (TW * .70)) ** 1.15)))
    out.alpha_composite(W_)
    B = Image.new("RGBA", (TW, TH)); bd = ImageDraw.Draw(B)
    for y in range(int(TH * .38), TH): bd.line([0, y, TW, y], fill=(250, 250, 250, int(200 * max(0, (y - TH * .38) / (TH * .62)) ** 1.3)))
    out.alpha_composite(B)
    return out


def soft_text(th, xy, s, f, fill):   # 밝은 바탕용: 흰 헤일로만 살짝
    lay = Image.new("RGBA", th.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text(xy, s, font=f, fill=fill)
    halo = lay.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .55))
    o = Image.new("RGBA", th.size, (0, 0, 0, 0)); o.paste((255, 255, 255, 255), (0, 0), halo); o.alpha_composite(lay); th.alpha_composite(o)


def logo_dark(size=30, tr=3):
    import vn2
    d0 = ImageDraw.Draw(Image.new("L", (1, 1))); f1, f2 = vn2.EB(size), vn2.LT(size)
    tw = lambda t, f: sum(d0.textlength(c, font=f) for c in t) + tr * (len(t) - 1)
    w = int(tw("VALUE", f1) + tr + tw("NOTE", f2)) + 24; h = int(size * 1.4) + 24
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = 12
    for c in "VALUE": d.text((x, 12), c, font=f1, fill=INK); x += d.textlength(c, font=f1) + tr
    for c in "NOTE": d.text((x, 12), c, font=f2, fill=INK); x += d.textlength(c, font=f2) + tr
    return lay


def render_light(t, out):
    th = grade_light(t)
    L = logo_dark(30); th.alpha_composite(L, (TW - 40 - L.width + 12, 34))
    D = ImageDraw.Draw(th); LX = 56; MAXW = int(TW * .72); COL = {"w": INK, "pink": (*PINK, 255)}
    F = m.F
    def fit(parts, z0, mw):
        z = z0
        while D.textlength("".join(p for p, _ in parts), font=F("Heavy", z)) > mw: z -= 4
        return z
    z2 = fit(t["l2"], 160, MAXW); z1 = fit(t["l1"], 150, MAXW)
    if abs(z1 - z2) < 50: z1 = z2 = min(z1, z2)
    y2 = TH - 56 - z2; y1 = y2 - 6 - z1
    top = t["top"]; hi = t.get("top_hi", ""); fz = 66
    while D.textlength(top, font=F("Bold", fz)) > TW * .64: fz -= 2
    fB = F("Bold", fz); fw = D.textlength(top, font=fB); by = y1 - fz - 30
    lay = Image.new("RGBA", th.size, (0, 0, 0, 0)); Ld = ImageDraw.Draw(lay)
    Ld.rounded_rectangle([LX, by + 2, LX + 9, by + fz + 18], 4, fill=(*PINK, 255))
    x = LX + 26
    if hi and top.startswith(hi):
        Ld.text((x, by + 2), hi, font=fB, fill=(*PINK, 255)); x += Ld.textlength(hi, font=fB); rest = top[len(hi):]
    else: rest = top
    Ld.text((x, by + 2), rest, font=fB, fill=INK)
    Ld.rectangle([LX + 26, by + fz + 22, LX + 26 + fw, by + fz + 24], fill=(17, 17, 20, 70))
    th.alpha_composite(lay)
    for parts, y, z in ((t["l1"], y1, z1), (t["l2"], y2, z2)):
        x = LX; f = F("Heavy", z)
        for txt, c in parts:
            soft_text(th, (x, y), txt, f, COL[c]); x += ImageDraw.Draw(th).textlength(txt, font=f)
    th.convert("RGB").save(out, quality=93); print(t["file"], z1, z2)


if __name__ == "__main__" and os.environ.get("TONE") == "light":
    out = sys.argv[1]
    for t in SETS: render_light(t, os.path.join(out, t["file"].replace("thumb_", "light_")))
