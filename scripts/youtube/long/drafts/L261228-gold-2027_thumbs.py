"""금값 전망 2027 썸네일 3안 (2026-12-27) — 금 3편 v2 틀(왼쪽 어둡게 + 큰 두 줄, 흰색 + 핑크만), 계기판 램프는 넣지 않는다(훅에서 개수를 가리므로).
사용: python3 scripts/youtube/long/drafts/L261228-gold-2027_thumbs.py <out_dir>"""
import os, sys, importlib.util
from PIL import ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("g3", os.path.join(HERE, "L261124-gold-3_thumbs_v2.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
SETS = [   # 12/28 00:15 대표 "2027년 금값 전망이 썸네일 메인 캐치프레이즈 및 제목" → 큰 첫 줄은 세 안 모두 "2027년 금값 전망", 둘째 줄만 다르게. 내려가는 화살표 유지
    dict(file="thumb_a.jpg", photo="il_L261124g_goldvault_wide.jpeg", shift=.34, top="금 한 돈, 1월보다 -42%", l1=[("2027년 ", "w"), ("금값 전망", "pink")], l2=[("101만 → 58만 원", "w")], arrow=True),
    dict(file="thumb_b.jpg", photo="il_L261124g_thumb_goldbars.jpeg", shift=.36, top="금 한 돈 101만 → 58만 원", l1=[("2027년 ", "w"), ("금값 전망", "pink")], l2=[("지금 사도 될까?", "w")], arrow=True),
    dict(file="thumb_c.jpg", photo="il_L261124g_ring_box_macro.jpeg", shift=.2, top="금 한 돈 101만 → 58만 원", l1=[("2027년 ", "w"), ("금값 전망", "pink")], l2=[("월가는 80만 원", "w")], arrow=True),
]
def render(t, out):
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
