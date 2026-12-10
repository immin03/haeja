"""다이아몬드 편 썸네일 v2 (2026-12-10 09:22 대표 "너무 지루하다, 기존 방식에 얽매이지 말고 정말 특별하게") — 틀 밖 3안
사용: python3 scripts/youtube/long/drafts/L261212-diamond_thumbs_v2.py <out_dir>
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import vn2
LIB = os.environ.get("VN_LIB") or os.path.join(HERE, "..", "..", "..", "blog", "media", "lib"); FD = os.path.join(HERE, "..", "..", "..", "reels", "fonts")
TW, TH = 1280, 720; PINK = (255, 77, 109); GREEN = (61, 245, 160); WHITE = (255, 255, 255)
def S(w, z): return ImageFont.truetype(os.path.join(FD, f"SUIT-{w}.ttf"), z)
def M(w, z): return ImageFont.truetype(os.path.join(FD, f"Montserrat-{w}.ttf"), z)
def photo(n, w=TW, h=TH, fx=.5, fy=.5, zoom=1.0):
    im = Image.open(os.path.join(LIB, n)).convert("RGB"); k = max(w / im.width, h / im.height) * zoom; im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x = int(min(max(0, im.width * fx - w / 2), im.width - w)); y = int(min(max(0, im.height * fy - h / 2), im.height - h)); return im.crop((x, y, x + w, y + h))
def sh(im, xy, t, f, fill=WHITE, r=10, op=230):
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text(xy, t, font=f, fill=(0, 0, 0, op)); L = L.filter(ImageFilter.GaussianBlur(r))
    im.alpha_composite(L); ImageDraw.Draw(im).text(xy, t, font=f, fill=fill)
def left_dark(im, frac=.6, a=230):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for x in range(TW): d.line([x, 0, x, TH], fill=(0, 0, 0, int(a * max(0, 1 - x / (TW * frac)) ** 1.2)))
    im.alpha_composite(L)
def logo(im): L = vn2.logo_layer(30); im.alpha_composite(L, (TW - 40 - L.width + 12, 34))

MARK = ["line"]


def forever(out, bg="il_L261212d_th_shatter.png", l1="영원은", l2="거짓말이었다", fx=.62, fy=.45, zoom=1.0, mirror=False):   # A: 광고 문구에 취소선
    im = photo(bg, fx=fx, fy=fy, zoom=zoom); im = im.transpose(Image.FLIP_LEFT_RIGHT) if mirror else im; im = ImageEnhance.Color(im).enhance(.25); im = ImageEnhance.Brightness(im).enhance(1.15).convert("RGBA"); left_dark(im, .58)
    D = ImageDraw.Draw(im); x = 60
    sh(im, (x, 160), "A DIAMOND IS", M("ExtraBold", 52), (225, 225, 230))
    f = M("ExtraBold", 134); sh(im, (x - 5, 210), "FOREVER", f); w = D.textlength("FOREVER", font=f)
    if MARK[0] == "x":   # 17:02 대표 "X를 하는 건 어때": 취소선 대신 FOREVER 위에 크게 X
        cx_ = x + w / 2; L_ = Image.new("RGBA", im.size); ld = ImageDraw.Draw(L_)
        for (x0_, y0_, x1_, y1_) in ((cx_ - 240, 208, cx_ + 240, 368), (cx_ + 240, 208, cx_ - 240, 368)): ld.line((x0_, y0_, x1_, y1_), fill=PINK, width=17)   # 17:04 대표 "아주 살짝만 더 크게"   # 17:03 대표 "X 더 크게": 단어 전체를 덮는 X
        im.alpha_composite(L_)
    else:
        D.rounded_rectangle((x - 12, 298, x + w + 8, 310), radius=6, fill=PINK)   # 취소선 (17:01 대표: 더 얇게, FOREVER 잘 보이게)
    if isinstance(l1, list):   # 한 줄에 흰·핑크 섞어 쓰기 (17:01 대표 "다이아몬드의 몰락은 한 줄에")
        xx = x
        for t_, c_ in l1: sh(im, (xx, 470), t_, S("Heavy", 112), PINK if c_ == "pink" else WHITE); xx += D.textlength(t_, font=S("Heavy", 112))
    else:
        sh(im, (x, 430), l1, S("Heavy", 112)); sh(im, (x, 560), l2, S("Heavy", 112), PINK)
    logo(im); im.convert("RGB").save(out, quality=93)

def two_rings(out):   # B: 같은 날 산 두 반지 — 좌우 대비
    l = ImageEnhance.Brightness(photo("il_L261212d_d02_goldscale.png", TW // 2, TH, fx=.55)).enhance(1.15)
    r = ImageEnhance.Brightness(ImageEnhance.Color(photo("il_L261212d_d03_counter.png", TW // 2, TH, fx=.45)).enhance(.0)).enhance(.75)
    im = Image.new("RGBA", (TW, TH)); im.paste(l, (0, 0)); im.paste(r, (TW // 2, 0))
    G = Image.new("RGBA", (TW, TH)); gd = ImageDraw.Draw(G)
    for y in range(TH): gd.line([0, y, TW, y], fill=(0, 0, 0, int(200 * max(0, 1 - y / (TH * .42)) ** 1.4)))
    for y in range(TH): gd.line([0, y, TW, y], fill=(0, 0, 0, int(210 * max(0, (y - TH * .55) / (TH * .45)) ** 1.3))) if y > TH * .55 else None
    im.alpha_composite(G); D = ImageDraw.Draw(im); D.rectangle((TW // 2 - 3, 150, TW // 2 + 3, TH), fill=WHITE)
    f = S("Heavy", 96); t = "같은 날 산 두 반지"; sh(im, ((TW - D.textlength(t, font=f)) / 2, 30), t, f)
    fb = S("Heavy", 70); fs = S("ExtraBold", 44)
    sh(im, (60, 520), "금반지", fs, (235, 235, 235)); sh(im, (60, 580), "▲ 올랐다", fb, GREEN)
    sh(im, (TW // 2 + 60, 520), "다이아 반지", fs, (235, 235, 235)); sh(im, (TW // 2 + 60, 580), "▼ 헐값", fb, PINK)
    im.convert("RGB").save(out, quality=93)

def crack(out):   # D: 말장난 — 다이아몬드에 '금'이 갔다
    im = ImageEnhance.Color(photo("il_L261212d_th_crack.png", fx=.62, fy=.5)).enhance(.3); im = ImageEnhance.Brightness(im).enhance(1.2).convert("RGBA"); left_dark(im, .55)
    D = ImageDraw.Draw(im); x = 60
    D.rectangle((x, 300, x + 10, 348), fill=PINK); sh(im, (x + 26, 296), "드비어스 138년의 몰락", S("ExtraBold", 48), (235, 235, 240))
    f = S("Heavy", 120); sh(im, (x, 380), "다이아몬드에", f); w = D.textlength("다이아몬드에", font=f)
    sh(im, (x, 520), "금", f, PINK); sh(im, (x + D.textlength("금", font=f), 520), "이 갔다", f)
    logo(im); im.convert("RGB").save(out, quality=93)

def eye(out):   # C: 감정사의 눈
    im = ImageEnhance.Color(photo("il_L261212d_th_eye.png", fx=.6, fy=.45)).enhance(.35); im = ImageEnhance.Brightness(im).enhance(1.1).convert("RGBA"); left_dark(im, .55)
    D = ImageDraw.Draw(im); x = 60
    D.rectangle((x, 300, x + 10, 348), fill=PINK); sh(im, (x + 26, 296), "서랍 속 다이아몬드 반지", S("ExtraBold", 48), (235, 235, 240))
    sh(im, (x, 380), "감정사가", S("Heavy", 120)); sh(im, (x, 520), "말을 잃었다", S("Heavy", 120), PINK)
    logo(im); im.convert("RGB").save(out, quality=93)

A_SETS = [   # 2026-12-10 09:26 대표 "A안만 마음에 든다 — A안에 희소성 하나, 다이아몬드의 몰락 하나, 3개"
    dict(file="thumb3_a.jpg", bg="il_L261212d_th_shatter.png", l1="영원은", l2="거짓말이었다"),
    dict(file="thumb3_b.jpg", bg="il_L261212d_th_avalanche.png", l1="희소성이 깨지면", l2="값도 깨진다", fx=.7),
    dict(file="thumb3_c.jpg", bg="il_L261212d_th_crack.png", l1=[("다이아몬드의 ", "w"), ("몰락", "pink")], l2="", fx=.28, fy=.5, zoom=1.35),
]

if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "A":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in A_SETS: t = dict(t); f = t.pop("file"); forever(os.path.join(o, f), **t); print("ok", f)
elif __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for fn, n in ((forever, "thumb2_a.jpg"), (two_rings, "thumb2_b.jpg"), (eye, "thumb2_c.jpg"), (crack, "thumb2_d.jpg")):
        try: fn(os.path.join(o, n)); print("ok", n)
        except FileNotFoundError as e: print("사진 없음", n, e)
