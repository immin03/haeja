"""금값 전망 2027 썸네일 3안 (2026-12-27) — 금 3편 v2 틀(왼쪽 어둡게 + 큰 두 줄, 흰색 + 핑크만), 계기판 램프는 넣지 않는다(훅에서 개수를 가리므로).
사용: python3 scripts/youtube/long/drafts/L261228-gold-2027_thumbs.py <out_dir>"""
import os, sys, importlib.util
from PIL import ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("g3", os.path.join(HERE, "L261124-gold-3_thumbs_v2.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
SETS = [   # 2026-12-30 18:49 대표: 디자인 더 신경, 톤 일치(색이 너무 여러 개) → 흰색 + 핑크만, 세 안 같은 배치(작은 윗줄 · 큰 두 줄 · 핑크는 마지막 줄과 칩에만), 사진 밝기도 맞춤
    dict(file="thumb_a.jpg", g2=True, photo="gold_2862_a.jpg", fx=.6, dim=.62, chip="금값 4편", top="금값, 1월보다 -43%", l1="2027년 금값 전망", l2="지금 사야 할까?"),
    dict(file="thumb_b.jpg", g2=True, photo="il_L261124g_thumb_goldbars.jpeg", fx=.55, dim=.9, chip="금값 4편", top="금값 바닥 신호 5개", l1="2027년 금값 전망", l2="지금 몇 개 켜졌나?"),
    dict(file="thumb_c.jpg", g2=True, photo="il_L261124g_goldvault_wide.jpeg", fx=.6, dim=.8, chip="금값 4편", top="금 한 돈, 1년 사이", l1="2027년 금값 전망", l2="101만 → 58만원"),
]
sp3 = importlib.util.spec_from_file_location("g3a", os.path.join(HERE, "L261124-gold-3_thumbs.py")); G3 = importlib.util.module_from_spec(sp3); sp3.loader.exec_module(G3)
def render_g2(t, out):
    """세 안 공통 틀: 어두운 금 사진 + 핑크 칩(몇 편) + 작은 윗줄(흰색) + 큰 두 줄(흰색 · 핑크). 색은 흰색과 핑크만"""
    from PIL import Image, ImageEnhance
    th = G3.photo(t["photo"], t["fx"]); TW, TH = G3.TW, G3.TH
    th = ImageEnhance.Brightness(ImageEnhance.Color(th.convert("RGB")).enhance(.85)).enhance(t.get("dim", .8)).convert("RGBA")
    g = Image.new("RGBA", (TW, TH)); d = ImageDraw.Draw(g)
    for x in range(TW): d.line([x, 0, x, TH], fill=(6, 7, 10, int(120 * max(0, 1 - x / (TW * .9)) ** 1.1)))
    th.alpha_composite(g); g = Image.new("RGBA", (TW, TH)); d = ImageDraw.Draw(g)
    for y in range(TH // 4, TH): d.line([0, y, TW, y], fill=(6, 7, 10, int(235 * ((y - TH / 4) / (TH * 3 / 4)) ** 1.0)))
    th.alpha_composite(g); D = ImageDraw.Draw(th); fb = G3.F("ExtraBold", 50); PK = (*G3.PINK, 255); LX = 64
    bw = D.textlength(t["chip"], font=fb) + 48; D.rounded_rectangle([LX - 24, 32, LX - 24 + bw, 108], 14, fill=PK); D.text((LX, 40), t["chip"], font=fb, fill=(255, 255, 255))
    L = G3.vn2.logo_layer(34); th.alpha_composite(L, (TW - 40 - L.width + 12, 34))
    z = 132
    while max(ImageDraw.Draw(th).textlength(t[k_], font=G3.F("Heavy", z)) for k_ in ("l1", "l2")) > TW - LX - 60: z -= 4
    f = G3.F("Heavy", z); ft = G3.F("Heavy", 84)   # 12/30 18:51 대표: 작은 윗줄이 잘 안 보인다 → 키움
    y2 = TH - 50 - f.size; y1 = y2 - 16 - f.size; yt = y1 - 30 - ft.size
    G3.shadow_text(th, (LX + 28, yt), t["top"], ft, (255, 255, 255, 255))
    ImageDraw.Draw(th).rectangle([LX, yt + 10, LX + 10, yt + ft.size + 8], fill=PK)   # 윗줄 앞 핑크 세로 막대
    G3.shadow_text(th, (LX, y1), t["l1"], f, G3.WHITE); G3.shadow_text(th, (LX, y2), t["l2"], f, PK)
    th.convert("RGB").save(out, quality=92); print(t["file"], z)
def render(t, out):
    if t.get("g2"): return render_g2(t, out)
    th = T.base(t); L = T.vn2.logo_layer(30); th.alpha_composite(L, (T.TW - 40 - L.width + 12, 34))
    if t.get("arrow"):   # 내려가는 꺾은선 화살표(자료 그래프가 아니라 기호) — 오른쪽 위에서 아래로
        from PIL import Image, ImageFilter
        W_, H_ = T.TW, T.TH
        pts = [(.50, .13), (.60, .22), (.66, .16), (.76, .36), (.82, .30), (.93, .58)]
        pts = [(int(x * W_), int(y * H_)) for x, y in pts]
        def draw(layer, col, wd):
            d_ = ImageDraw.Draw(layer); d_.line(pts, fill=col, width=wd, joint="curve")
            for q in pts[1:-1]: d_.ellipse([q[0] - wd // 2, q[1] - wd // 2, q[0] + wd // 2, q[1] + wd // 2], fill=col)
            (x1, y1), (x2, y2) = pts[-2], pts[-1]; import math
            ang = math.atan2(y2 - y1, x2 - x1); hl = wd * 3.4
            tip = (x2 + math.cos(ang) * hl * .55, y2 + math.sin(ang) * hl * .55)
            b1 = (x2 + math.cos(ang + 2.3) * hl, y2 + math.sin(ang + 2.3) * hl); b2 = (x2 + math.cos(ang - 2.3) * hl, y2 + math.sin(ang - 2.3) * hl)
            d_.polygon([tip, b1, b2], fill=col)
        sh_ = Image.new("RGBA", th.size, (0, 0, 0, 0)); draw(sh_, (0, 0, 0, 235), 44); th.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(10)))
        ar_ = Image.new("RGBA", th.size, (0, 0, 0, 0)); draw(ar_, (*T.PINK, 255), 26); th.alpha_composite(ar_)
    D = ImageDraw.Draw(th); LX = 64; MAXW = int(T.TW * .74); COL = {"w": T.WHITE, "pink": (*T.PINK, 255)}
    z = 132
    while max(D.textlength("".join(p for p, _ in t[k]), font=T.F("Heavy", z)) for k in ("l1", "l2")) > MAXW: z -= 4
    fb = T.F("Heavy", z); ft = T.F("ExtraBold", 60)
    y2 = T.TH - 60 - fb.size; y1 = y2 - 8 - fb.size; yt = y1 - 92
    from PIL import Image
    wmax = max([D.textlength("".join(p for p, _ in t[k]), font=fb) for k in ("l1", "l2")] + [D.textlength(t["top"], font=ft)])
    P = Image.new("RGBA", th.size, (0, 0, 0, 0)); ImageDraw.Draw(P).rounded_rectangle([LX - 30, yt - 22, LX + wmax + 34, T.TH - 34], 26, fill=(8, 8, 12, 190)); th.alpha_composite(P)
    T.shadow_text(th, (LX, yt), t["top"], ft, (235, 235, 240, 255), 8)
    for parts, y in ((t["l1"], y1), (t["l2"], y2)):
        x = LX
        for txt, c in parts:
            T.shadow_text(th, (x, y), txt, fb, COL[c]); x += ImageDraw.Draw(th).textlength(txt, font=fb)
    th.convert("RGB").save(out, quality=93); print(t["file"], z)
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in SETS: render(t, os.path.join(o, t["file"]))
