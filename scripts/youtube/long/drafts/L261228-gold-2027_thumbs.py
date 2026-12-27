"""금값 전망 2027 썸네일 3안 (2026-12-27) — 금 3편 v2 틀(왼쪽 어둡게 + 큰 두 줄, 흰색 + 핑크만), 계기판 램프는 넣지 않는다(훅에서 개수를 가리므로).
사용: python3 scripts/youtube/long/drafts/L261228-gold-2027_thumbs.py <out_dir>"""
import os, sys, importlib.util
from PIL import ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("g3", os.path.join(HERE, "L261124-gold-3_thumbs_v2.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
SETS = [
    dict(file="thumb_a.jpg", photo="il_L261124g_thumb_goldbars.jpeg", shift=.18, top="1년 전 월가 전망 5,055달러", l1=[("실제는 3,647", "w")], l2=[("내년 5,000?", "pink")]),
    dict(file="thumb_b.jpg", photo="il_L261124g_ring_box_macro.jpeg", shift=.10, top="금 한 돈, 1년 만에", l1=[("101만 → 58만", "w")], l2=[("2027년엔?", "pink")]),
    dict(file="thumb_c.jpg", photo="il_L261124g_goldvault_wide.jpeg", shift=.10, top="1년 전 전망은 전부 빗나갔다", l1=[("월가는 또", "w")], l2=[("5,000달러", "pink")]),
]
def render(t, out):
    th = T.base(t); L = T.vn2.logo_layer(30); th.alpha_composite(L, (T.TW - 40 - L.width + 12, 34))
    D = ImageDraw.Draw(th); LX = 64; MAXW = int(T.TW * .66); COL = {"w": T.WHITE, "pink": (*T.PINK, 255)}
    z = 132
    while max(D.textlength("".join(p for p, _ in t[k]), font=T.F("Heavy", z)) for k in ("l1", "l2")) > MAXW: z -= 4
    fb = T.F("Heavy", z); ft = T.F("ExtraBold", 60)
    y2 = T.TH - 60 - fb.size; y1 = y2 - 8 - fb.size; yt = y1 - 92
    T.shadow_text(th, (LX, yt), t["top"], ft, (235, 235, 240, 255), 8)
    for parts, y in ((t["l1"], y1), (t["l2"], y2)):
        x = LX
        for txt, c in parts:
            T.shadow_text(th, (x, y), txt, fb, COL[c]); x += ImageDraw.Draw(th).textlength(txt, font=fb)
    th.convert("RGB").save(out, quality=93); print(t["file"], z)
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in SETS: render(t, os.path.join(o, t["file"]))
