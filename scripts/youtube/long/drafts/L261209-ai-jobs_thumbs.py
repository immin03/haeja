"""[2026-12-09 사용 안 함 — 확정 썸네일은 관리자 썸네일 스튜디오 T261208-ai-jobs 시안. 다시 돌리면 확정본을 덮어쓴다]
AI 일자리 편 썸네일 A·B·C (2026-12-08) — 앤트로픽·비트코인 편 JIT 결(대비형) 틀 그대로, 실제 영상 장면\n사용: python3 scripts/youtube/long/drafts/L261209-ai-jobs_thumbs.py <out_dir>\n"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import vn2
LIB = os.path.join(HERE, "..", "..", "..", "blog", "media", "lib")
TW, TH = 1280, 720; PINK = vn2.PINK; WHITE = (255, 255, 255, 255); GREY = (200, 200, 205, 255)

SETS = [   # 2026-12-08 14:27 대표 "JIT 식으로 최대한 바꿔서, 최근 우리 썸네일도 참고하고 사진도 더 신경써" — 앤트로픽·비트코인 편 대비형(핑크 따옴표 + 핵심어 핑크 크게 + 둘째 줄 흰색) · 실제 영상 장면 컬러 그대로
    # A 힌턴 케임브리지 강연(2026-11, 실제 영상②의 그 강연) — 오른쪽에 서 있어 글자 자리가 비어 있음
    dict(kind="contrast", file="thumb_a.jpg", photo="aj_thumb_hinton.jpg", cy=.40, shade=True, lshade=120, qmark=170, bottom=92, gap=4,
         lines=[[("제가 틀렸습니다", "pink", 150)], [("AI의 대부, 10년 만의 고백", "w", 96)]]),
    # B 젠슨 황 에즈라 클라인 쇼(2026-09, 실제 영상③) — 얼굴이 왼쪽이라 크게 당겨 얼굴은 위, 글자는 아래
    dict(kind="contrast", file="thumb_b.jpg", photo="aj_thumb_jensen.jpg", cy=.40, zoom=1.55, cx=.30, cyf=.30, shade=True, shade_a=170, qmark=170, bottom=92, gap=4,
         lines=[[("전부 틀렸다", "pink", 156)], [("젠슨 황이 AI의 대부에게", "w", 100)]]),
    # C 다리오 아모데이(60분 인터뷰 장면, 오른쪽에 앉아 글자 자리가 빔) — 왼쪽 위 방송 로고는 흐리게
    dict(kind="contrast", file="thumb_c.jpg", photo="aj_thumb_amodei.jpg", cy=.30, blur_box=(0, 0, .28, .32), shade=True, shade_a=170, qmark=170, bottom=92, gap=4,
         lines=[[("AI 회사", "pink", 156), ("가 가져간다", "w", 96, 8)], [("앤트로픽 대표가 직접 말했다", "w", 100)]]),
]


def F(w, s):
    return vn2.SUIT(w if os.path.exists(os.path.join(vn2.FD, f"SUIT-{w}.ttf")) else "ExtraBold", s)


def grade(t):
    im = Image.open(os.path.join(LIB, t["photo"])).convert("RGB")
    s = max(TW / im.width, TH / im.height) * t["zoom"]
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    # 얼굴이 오른쪽 2/3 지점에 오도록
    fxp, fyp = t["face"]; cx = int(im.width * fxp); cy = int(im.height * fyp)
    x0 = cx - int(TW * t.get("fpos", .68))
    if x0 < 0:   # 얼굴을 더 오른쪽에 두려면 왼쪽을 어둡게 늘린다
        pad = Image.new("RGB", (im.width - x0, im.height), (12, 12, 14)); pad.paste(im, (-x0, 0)); im = pad; x0 = 0
    x0 = min(x0, im.width - TW); y0 = min(max(0, cy - int(TH * .40)), im.height - TH)
    im = im.crop((x0, y0, x0 + TW, y0 + TH))
    g = ImageEnhance.Color(im).enhance(.12)                       # 거의 흑백
    g = ImageEnhance.Contrast(g).enhance(1.35)
    g = Image.merge("RGB", [c.point(lambda v, k=k: int(v * k)) for c, k in zip(g.split(), (.92, .96, 1.06))])   # 차가운 톤
    # 얼굴 쪽만 빛: 방사형 마스크
    m = Image.new("L", (TW, TH), 0); d = ImageDraw.Draw(m)
    fx, fy = int(TW * .68), int(TH * .40)
    for r in range(620, 0, -6):
        d.ellipse([fx - r, fy - int(r * 1.05), fx + r, fy + int(r * 1.05)], fill=int(255 * (1 - r / 620) ** .55))
    m = m.filter(ImageFilter.GaussianBlur(40))
    dark = ImageEnhance.Brightness(g).enhance(.22)
    lit = ImageEnhance.Brightness(g).enhance(1.12)
    out = Image.composite(lit, dark, m).convert("RGBA")
    # 핑크 림라이트(얼굴 오른쪽 가장자리)
    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([int(TW * .80), int(TH * .02), int(TW * 1.15), int(TH * .95)], fill=(*PINK, 70))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    # 왼쪽 글씨 자리 어둡게
    L = Image.new("RGBA", (TW, TH)); ld = ImageDraw.Draw(L)
    for x in range(TW): ld.line([x, 0, x, TH], fill=(0, 0, 0, int(235 * max(0, 1 - x / (TW * .62)) ** 1.3)))
    out.alpha_composite(L)
    f2 = t.get("face2")
    if f2:   # 두 번째 얼굴(왼쪽 위): 같은 흑백 톤으로, 가장자리를 어둠 속으로 녹인다
        p = Image.open(os.path.join(LIB, f2["photo"])).convert("RGB"); r = int(p.height * f2["r"])
        cx, cy = int(p.width * f2["c"][0]), int(p.height * f2["c"][1])
        p = p.crop((cx - r, cy - r, cx + r, cy + r)).resize((f2["size"], f2["size"]), Image.LANCZOS)
        p = ImageEnhance.Contrast(ImageEnhance.Color(p).enhance(.12)).enhance(1.3); p = ImageEnhance.Brightness(p).enhance(.95)
        mk = Image.new("L", p.size, 0); md = ImageDraw.Draw(mk); n = f2["size"]
        md.ellipse([n * .10, n * .06, n * .90, n * .94], fill=255); mk = mk.filter(ImageFilter.GaussianBlur(n * .07))
        out.paste(Image.new("RGB", p.size, (10, 10, 12)), f2["at"], mk.filter(ImageFilter.GaussianBlur(n * .05)).point(lambda v: min(255, int(v * 1.4))))   # 밑 사진이 비치지 않게
        out.paste(p, f2["at"], mk)
    return out


def shadow_text(th, xy, s, f, fill, blur=14):
    lay = Image.new("RGBA", th.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text(xy, s, font=f, fill=fill)
    sh = lay.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * .9))
    o = Image.new("RGBA", th.size, (0, 0, 0, 0)); o.paste((0, 0, 0, 255), (4, 6), sh); o.alpha_composite(lay); th.alpha_composite(o)


def render_chips(t, out):
    th = grade(t)
    L = vn2.logo_layer(30); th.alpha_composite(L, (TW - 40 - L.width + 12, 34))
    D = ImageDraw.Draw(th); LX = 56
    ft = F("ExtraBold", 74); D.rectangle([LX, 70 + 10, LX + 12, 70 + 80], fill=(*PINK, 255))
    shadow_text(th, (LX + 30, 70), t["top"], ft, (235, 235, 240, 255), 10)
    cw, ch, gap, y0 = 184, 196, 14, 200
    fn = F("Heavy", 46); fv = F("Heavy", 54)
    for i, (n, v, k) in enumerate(t["chips"]):
        x = LX + i * (cw + gap)
        col = {"up": (150, 150, 158), "down": (150, 150, 158), "q": (*PINK,)}[k]   # 12:02 대표 "색이 너무 많아 헷갈린다": 흑백 + 핑크(마지막 칸)만
        box = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([x, y0, x + cw, y0 + ch], 18, fill=(14, 14, 18, 215), outline=(*col, 255), width=5)
        th.alpha_composite(box); D = ImageDraw.Draw(th)
        z = 46
        while D.textlength(n, font=F("Heavy", z)) > cw - 24: z -= 2
        D.text((x + (cw - D.textlength(n, font=F("Heavy", z))) / 2, y0 + 26), n, font=F("Heavy", z), fill=(255, 255, 255))
        zv = 54
        while D.textlength(v, font=F("Heavy", zv)) > cw - 24: zv -= 2
        D.text((x + (cw - D.textlength(v, font=F("Heavy", zv))) / 2, y0 + 104 + (54 - zv) // 2), v, font=F("Heavy", zv), fill=(*(col if k == "q" else (255, 255, 255)), 255))
        if k != "q" and i < 3: pass
    fb = F("Heavy", 136); y1 = TH - 70 - fb.size; x = LX
    for txt, c in t["l1"]:
        shadow_text(th, (x, y1), txt, fb, WHITE if c == "w" else (*PINK, 255)); x += ImageDraw.Draw(th).textlength(txt, font=fb)
    th.convert("RGB").save(out, quality=93); print(t["file"])


def grade_full(t):
    im = Image.open(os.path.join(LIB, t["photo"])).convert("RGB")
    if t.get("srch"): im = im.crop((0, 0, im.width, int(im.height * t["srch"])))   # 방송 하단 띠·로고는 아예 잘라 낸다
    if t.get("blur_box"):   # 방송사 로고 자리를 흐리게(비율 좌표)
        bx = [int(v * (im.width if i % 2 == 0 else im.height)) for i, v in enumerate(t["blur_box"])]
        mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).rectangle(bx, fill=255)
        im = Image.composite(im.filter(ImageFilter.GaussianBlur(70)), im, mk.filter(ImageFilter.GaussianBlur(30)))
    k = max(TW / im.width, TH / im.height) * t.get("zoom", 1.0)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    if "cx" in t:   # 2026-12-08: 얼굴(cx, cyf)을 화면 가운데 위로 당긴다
        x0 = min(max(0, int(im.width * t["cx"] - TW * .5)), im.width - TW); y0 = min(max(0, int(im.height * t["cyf"] - TH * .30)), im.height - TH)
    else:
        y0 = min(max(0, int(im.height * t.get("cy", .4) - TH * .4)), im.height - TH); x0 = (im.width - TW) // 2
    im = im.crop((x0, y0, x0 + TW, y0 + TH))
    if t.get("blur_top"):   # 2026-12-05: 생성 사진 동전에 찍힌 가짜 글자를 읽히지 않게 위쪽만 흐리게
        bl = im.filter(ImageFilter.GaussianBlur(t["blur_top"])); m = Image.new("L", (TW, TH), 0); ImageDraw.Draw(m).rectangle([0, 0, TW, int(TH * .45)], fill=255)
        im = Image.composite(bl, im, m.filter(ImageFilter.GaussianBlur(40)))
    # 2026-11-30 19:22 대표 "사진은 밝은 톤 유지해서": 색·밝기를 그대로 두고(흑백으로 죽이지 않는다) 글씨 자리만 아래에서 살짝 어둡게
    g = ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.05)).enhance(1.06)).enhance(t.get("bright", 1.0)).convert("RGBA")   # 19:25 대표 "아주 살짝만 어둡게"
    L = Image.new("RGBA", (TW, TH)); ld = ImageDraw.Draw(L)
    for y in range(TH): ld.line([0, y, TW, y], fill=(0, 0, 0, int(215 * max(0, (y - TH * .42) / (TH * .58)) ** 1.25)))
    g.alpha_composite(L)
    if t.get("lshade"):   # 왼쪽을 가로로 어둡게(JIT 결) — 오른쪽 코인은 그대로
        S2 = Image.new("RGBA", (TW, TH)); s2 = ImageDraw.Draw(S2)
        for x in range(TW): s2.line([x, 0, x, TH], fill=(0, 0, 0, int(t["lshade"] * max(0, 1 - x / (TW * .70)) ** 1.2)))
        g.alpha_composite(S2)
    if t.get("shade"):   # 2026-12-05 14:18 대표 "글자 잘 보이게": 사진 밝기는 두고 왼쪽 아래 글자 자리만 한 번 더 어둡게
        S = Image.new("RGBA", (TW, TH)); sd = ImageDraw.Draw(S)
        for y in range(TH):
            a = min(1, max(0, (y - TH * .36) / (TH * .30)))
            for x0 in range(0, TW, 8):
                k = max(0, 1 - max(0, x0 - TW * .62) / (TW * .30)); sd.line([x0, y, x0 + 8, y], fill=(0, 0, 0, int(t.get("shade_a", 150) * a * k)))
        g.alpha_composite(S)
    # 2026-11-30 19:25 대표: 썸네일에 "AI 생성 이미지" 글씨는 쓰지 않는다 — 영상 설명란에 밝힌다
    return g


def render_cartel(t, out):
    """제목을 위쪽에 — 아래쪽은 실루엣 줄. 동전에 찍힌 가짜 글자는 흐리게"""
    im = Image.open(os.path.join(LIB, t["photo"])).convert("RGB"); k = max(TW / im.width, TH / im.height)
    im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    im = im.crop(((im.width - TW) // 2, (im.height - TH) // 2, (im.width - TW) // 2 + TW, (im.height - TH) // 2 + TH))
    bl = im.filter(ImageFilter.GaussianBlur(4)); m = Image.new("L", (TW, TH), 0); ImageDraw.Draw(m).rectangle([0, 0, TW, int(TH * .40)], fill=255)
    im = Image.composite(bl, im, m.filter(ImageFilter.GaussianBlur(30)))
    g = ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.12)).enhance(1.12).convert("RGBA")
    L = Image.new("RGBA", (TW, TH)); ld = ImageDraw.Draw(L)
    for y in range(TH): ld.line([0, y, TW, y], fill=(0, 0, 0, int(165 * max(0, 1 - y / (TH * .50)) ** 1.3)))
    g.alpha_composite(L)
    Lg = vn2.logo_layer(30); g.alpha_composite(Lg, (TW - 40 - Lg.width + 12, 34))
    D = ImageDraw.Draw(g); LX = 60; MAXW = TW - 2 * LX - 40; z = 120
    while max(D.textlength("".join(p for p, _ in t["l1"]), font=F("Heavy", z)), D.textlength("".join(p for p, _ in t["l2"]), font=F("Heavy", z))) > MAXW: z -= 4
    fb = F("Heavy", z); ft = F("ExtraBold", 54); yt = 96
    D.rectangle([LX, yt + 8, LX + 12, yt + ft.size + 4], fill=(*PINK, 255))
    shadow_text(g, (LX + 30, yt), t["top"], ft, (235, 235, 240, 255), 10)
    y1 = yt + ft.size + 26; y2 = y1 + fb.size + 6; COL = {"w": WHITE, "pink": (*PINK, 255)}
    for parts, y in ((t["l1"], y1), (t["l2"], y2)):
        x = LX
        for txt, c in parts: shadow_text(g, (x, y), txt, fb, COL[c], 16); x += ImageDraw.Draw(g).textlength(txt, font=fb)
    g.convert("RGB").save(out, quality=93); print(t["file"], "글씨", z)


def render_contrast(t, out):
    """2026-12-05 14:28 대표: 머리글 없이, 핵심어만 따옴표+핑크로 크게, 나머지는 흰색으로 조금 작게 — 크기·색 대비"""
    th = grade_full(t)
    L = vn2.logo_layer(30); th.alpha_composite(L, (TW - 40 - L.width + 12, 34))
    LX = 64; COL = {"w": WHITE, "pink": (*PINK, 255)}
    lines = t["lines"]   # [[(text, color, size), ...], ...]
    y = TH - t.get("bottom", 64)
    for parts in reversed(lines):
        h = max(pt[2] for pt in parts); y -= h
        x = LX
        for pt in parts:
            txt, c, sz = pt[:3]; kx = pt[3] if len(pt) > 3 else 0; x += kx   # 따옴표 앞뒤 간격 좁히기
            f = F("Heavy", sz); ty = y + (h - sz) * 0.82; tw = ImageDraw.Draw(th).textlength(txt, font=f)
            if len(pt) > 4 and pt[4] == "ul":   # 밸류노트 시그니처: 로고와 같은 굵은 둥근 핑크 밑줄을 글자 아래쪽에 깔고 그 위에 글자
                bb = ImageDraw.Draw(th).textbbox((x, ty), txt, font=f); uh = int(sz * .20)
                ImageDraw.Draw(th).rounded_rectangle([x - 6, bb[3] - uh * .55, x + tw + 6, bb[3] - uh * .55 + uh], uh // 2, fill=(*PINK, 255))
            shadow_text(th, (x, ty), txt, f, COL[c]); x += tw
        y -= t.get("gap", 10)
    if t.get("qmark"):   # 2026-12-05 14:29 대표: JIT 결 — 큰 제목 위에 작은 핑크 따옴표 기호
        q = t["qmark"]; fq = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", q)   # 굵은 66 모양 따옴표 기호만(글자는 SUIT)
        bb = ImageDraw.Draw(th).textbbox((0, 0), "“", font=fq)   # 기호 아래 끝이 첫 줄 위로 18px 떨어지게
        shadow_text(th, (LX - bb[0], y + 84 - (bb[3] - bb[1]) - bb[1]), "“", fq, (*PINK, 255), 8)
    th.convert("RGB").save(out, quality=93); print(t["file"], "대비형")


def render(t, out):
    if t.get("kind") == "contrast": return render_contrast(t, out)
    if t.get("kind") == "cartel": return render_cartel(t, out)
    if t.get("kind") == "chips": return render_chips(t, out)
    th = grade_full(t) if t.get("kind") == "full" else grade(t)
    L = vn2.logo_layer(30); th.alpha_composite(L, (TW - 40 - L.width + 12, 34))
    D = ImageDraw.Draw(th); LX = 64; MAXW = int(TW * .60)
    COL = {"w": WHITE, "pink": (*PINK, 255)}
    ft = F("ExtraBold", 80 if t.get("kind") == "full" else 74)   # 2026-11-30 23:40 대표 "첫째 줄도 좀 더 크게, 셋 다"
    z = 124
    if t.get("kind") == "full": MAXW = TW - 2 * LX; z = 120   # 2026-11-30 19:25 대표 "폰트 크기는 일정하게 똑같이 크게, 왔다 갔다 하지 말고" → 120 고정(넘치면 문구를 줄인다)
    while max(D.textlength("".join(p for p, _ in t["l1"]), font=F("Heavy", z)), D.textlength("".join(p for p, _ in t["l2"]), font=F("Heavy", z))) > MAXW: z -= 4
    fb = F("Heavy", z)
    y2 = TH - 64 - fb.size; y1 = y2 - 8 - fb.size
    if not t["l2"]: y1 = y2   # 2026-11-30 23:39 대표 "한 줄로 쓰자": 큰 글씨 한 줄(흰색+핑크를 한 줄에)
    yt = y1 - 30 - ft.size
    # 위 작은 줄: 핑크 막대 + 회색 글씨
    if t.get("top"):   # 2026-12-05 대표: 위 작은 줄 없이 큰 문구만 쓰는 안도 있다
        D.rectangle([LX, yt + 10, LX + 12, yt + ft.size + 6], fill=(*PINK, 255))
        zt = ft.size
        while ImageDraw.Draw(th).textlength(t["top"], font=F("ExtraBold", zt)) > (TW - 2 * LX - 30 if t.get("kind") == "full" else TW * .66): zt -= 2
        shadow_text(th, (LX + 30, yt + (ft.size - zt)), t["top"], F("ExtraBold", zt), (235, 235, 240, 255), 10)
    for parts, y in ((t["l1"], y1), (t["l2"], y2)) if t["l2"] else ((t["l1"], y1),):
        x = LX
        for txt, c in parts:
            shadow_text(th, (x, y), txt, fb, COL[c]); x += ImageDraw.Draw(th).textlength(txt, font=fb)
    th.convert("RGB").save(out, quality=93); print(t["file"], "글씨", z)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: render(t, os.path.join(out, t["file"]))
