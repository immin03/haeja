"""AI 빚 사슬 편 썸네일 3안 (2026-12-12 대표 09:19 "제목과 비슷하게" · 09:21 "충격적으로 세게 써도 돼")
사용: python3 scripts/youtube/long/drafts/L261211-ai-debt-chain_thumbs.py <out_dir>
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import vn2
LIB = os.environ.get("VN_LIB") or os.path.join(HERE, "..", "..", "..", "blog", "media", "lib"); FD = os.path.join(HERE, "..", "..", "..", "reels", "fonts")
TW, TH = 1280, 720; PINK = (255, 77, 109); YEL = (255, 214, 10); WHITE = (255, 255, 255)
def S(w, z): return ImageFont.truetype(os.path.join(FD, f"SUIT-{w}.ttf"), z)
def photo(n, w=TW, h=TH, fx=.5, fy=.5, zoom=1.0):
    im = Image.open(os.path.join(LIB, n)).convert("RGB"); k = max(w / im.width, h / im.height) * zoom; im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x = int(min(max(0, im.width * fx - w / 2), im.width - w)); y = int(min(max(0, im.height * fy - h / 2), im.height - h)); return im.crop((x, y, x + w, y + h))
def sh(im, xy, t, f, fill=WHITE, r=12, op=245):
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text(xy, t, font=f, fill=(0, 0, 0, op)); L = L.filter(ImageFilter.GaussianBlur(r))
    im.alpha_composite(L); im.alpha_composite(L); ImageDraw.Draw(im).text(xy, t, font=f, fill=fill)
def parts(im, x, y, ps, f):
    D = ImageDraw.Draw(im)
    for t, c in ps: sh(im, (x, y), t, f, c); x += D.textlength(t, font=f)
def dark(im, frac=.72, a=245, side="L"):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for x in range(TW):
        k = x / (TW * frac) if side == "L" else (TW - x) / (TW * frac)
        d.line([x, 0, x, TH], fill=(0, 0, 0, int(a * max(0, 1 - k) ** 1.1)))
    im.alpha_composite(L)
def bottom(im, a=235, start=.45):
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for y in range(TH): d.line([0, y, TW, y], fill=(0, 0, 0, int(a * min(1, max(0, (y - TH * start) / (TH * (1 - start)))) ** 1.1)))
    im.alpha_composite(L)
def logo(im): L = vn2.logo_layer(28); im.alpha_composite(L, (TW - 40 - L.width + 12, 30))

def a_quote(out):   # A: 인물 한마디 — 일론 머스크 "부채 위기, 이미 왔다" + AI발 2,500조
    im = Image.new("RGB", (TW, TH), (6, 6, 8)); p = photo("commons_musk_8.jpg", 620, TH, fx=.5, fy=.40, zoom=1.0); p = ImageEnhance.Contrast(p).enhance(1.15); im.paste(p, (TW - 600, 0)); im = im.convert("RGBA")
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for x in range(TW): d.line([x, 0, x, TH], fill=(6, 6, 8, int(255 * min(1, max(0, 1 - (x - 640) / 230)))))
    im.alpha_composite(L)
    D = ImageDraw.Draw(im); x = 56
    D.rounded_rectangle((x, 62, x + 54, 72), 5, fill=PINK); sh(im, (x + 70, 40), "일론 머스크", S("ExtraBold", 50), (235, 235, 238))
    f = S("Heavy", 124); sh(im, (x - 6, 122), "“부채 위기", f); sh(im, (x - 6, 260), "이미 왔다”", f, YEL)
    f2 = S("Heavy", 76); parts(im, x, 474, [("AI발 ", WHITE), ("2,500조", PINK)], f2); sh(im, (x, 566), "금융위기 신호 떴다", f2)
    L2 = vn2.logo_layer(26); im.alpha_composite(L2, (x + 330, 46))
    im.convert("RGB").save(out, quality=93)

def b_stop(out):   # B: 사건·숫자 — 39조 공사 올스톱
    im = photo("il_L261211d_site_halted.png", fx=.5, fy=.5); im = ImageEnhance.Color(im).enhance(.55); im = ImageEnhance.Brightness(im).enhance(.8).convert("RGBA"); bottom(im, 250, .30); dark(im, .5, 150)
    x = 56; sh(im, (x, 40), "앤트로픽 데이터센터", S("ExtraBold", 54), (235, 235, 238))
    f = S("Heavy", 150); parts(im, x - 6, 330, [("39조", YEL), (" 공사 중단", WHITE)], f)
    f2 = S("Heavy", 104); parts(im, x - 4, 520, [("AI발 ", WHITE), ("금융위기", PINK), (" 시작?", WHITE)], f2)
    logo(im); im.convert("RGB").save(out, quality=93)

def c_chain(out):   # C: 경고 — 끊어지는 사슬 + 2,500조
    im = photo("il_L261211d_chain_crack.png", fx=.6, fy=.5, zoom=1.05); im = ImageEnhance.Brightness(ImageEnhance.Contrast(im).enhance(1.1)).enhance(.9).convert("RGBA"); dark(im, .8, 235); bottom(im, 200, .55)
    x = 56; D = ImageDraw.Draw(im)
    D.rounded_rectangle((x, 62, x + 54, 72), 5, fill=PINK); sh(im, (x + 70, 40), "일론 머스크 “이미 왔다”", S("ExtraBold", 50), (235, 235, 238))
    f = S("Heavy", 140); parts(im, x - 6, 150, [("2,500조", YEL)], f); sh(im, (x - 6, 300), "AI 빚폭탄", f)
    f2 = S("Heavy", 92); parts(im, x - 2, 510, [("첫 고리", PINK), ("가 끊어졌다", WHITE)], f2)
    logo(im); im.convert("RGB").save(out, quality=93)

if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    a_quote(os.path.join(o, "thumb_A_quote.jpg")); b_stop(os.path.join(o, "thumb_B_stop.jpg")); c_chain(os.path.join(o, "thumb_C_chain.jpg"))
