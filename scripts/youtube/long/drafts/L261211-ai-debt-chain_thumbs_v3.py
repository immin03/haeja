"""AI 빚 사슬 편 썸네일 v3 (2026-12-12 11:12 대표 "지금 구조 효과가 없다, 구조 바꿔야")
근거: 클릭률 AI 카르텔 7.2% · SOXL 5.9% · 청문회 5.6% vs 두 얼굴 VS형(AI 일자리) 1.6%.
잘된 틀: 사진 한 장(사건 자체) + 왼쪽 아래 큰 두 줄(핑크 한 줄 + 흰 한 줄) + 앞에 핑크 따옴표. 오른쪽 아래는 영상 길이 표시가 덮으니 비운다.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import vn2
LIB = os.path.join(HERE, "..", "..", "..", "blog", "media", "lib")
TW, TH = 1280, 720; PINK = tuple(vn2.PINK); WHITE = (255, 255, 255)
F = lambda z: vn2.SUIT("Heavy", z)
def photo(n, fx=.5, fy=.5, zoom=1.0, flip=False):
    im = Image.open(os.path.join(LIB, n)).convert("RGB")
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    k = max(TW / im.width, TH / im.height) * zoom; im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x = int(min(max(0, im.width * fx - TW / 2), im.width - TW)); y = int(min(max(0, im.height * fy - TH / 2), im.height - TH)); return im.crop((x, y, x + TW, y + TH))
def shade(im):   # 왼쪽 아래만 어둡게(글자 자리), 사진은 밝게 유지
    L = Image.new("RGBA", im.size); d = ImageDraw.Draw(L)
    for y in range(TH):
        for x in range(0, TW, 8):
            a = max(0, (y - 230) / 490) ** 1.2 * max(0, 1 - x / 1150) ** .7
            d.rectangle([x, y, x + 8, y], fill=(0, 0, 0, int(235 * min(1, a * 1.25))))
    im.alpha_composite(L)
def sh(im, xy, t, f, fill):
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text(xy, t, font=f, fill=(0, 0, 0, 255)); L = L.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(L); im.alpha_composite(L); ImageDraw.Draw(im).text(xy, t, font=f, fill=fill)
def right(n, h=820, cy=.32):   # 인물: 머리 전체가 오른쪽에 오도록, 왼쪽은 사진 가장자리 색으로 이어 붙임
    src = Image.open(os.path.join(LIB, n)).convert("RGB"); k = h / src.height; src = src.resize((int(src.width * k), h), Image.LANCZOS)
    bg = Image.new("RGB", (TW, TH), (12, 12, 14))
    x = TW - src.width + 40; y = int(TH * .5 - h * cy - 120); comp = bg.copy(); comp.paste(src, (x, y))
    m = Image.new("L", (TW, TH), 0); d = ImageDraw.Draw(m)
    for xx in range(TW): d.line([xx, 0, xx, TH], fill=int(255 * min(1, max(0, (xx - x) / 220))))
    return Image.composite(comp, bg, m)
def make(out, ph, l1, l2, q=True, person=False, **kw):
    im = right(ph) if person else photo(ph, **kw); im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.08)).enhance(1.1).convert("RGBA"); shade(im)
    x = 56; z1, z2 = 128, 104
    if q: l1 = "“" + l1
    sh(im, (x - 6, 404), l1, F(z1), PINK); sh(im, (x - 4, 548), l2, F(z2), WHITE)
    L = vn2.logo_layer(26); im.alpha_composite(L, (TW - 40 - L.width + 12, 34))
    w1 = ImageDraw.Draw(im).textlength(l1, font=F(z1)); w2 = ImageDraw.Draw(im).textlength(l2, font=F(z2)); print(out, int(w1), int(w2))
    im.convert("RGB").save(out, quality=92)
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    make(os.path.join(o, "v3_a.jpg"), "commons_musk_1.jpg", "부채 위기", "이미 왔다”", person=True)
    make(os.path.join(o, "v3_b.jpg"), "il_L261211d_site_halted.png", "39조 공사", "멈췄다", q=False, fx=.5, fy=.5)
    make(os.path.join(o, "v3_c.jpg"), "il_L261211d_chain_crack.png", "2,500조 빚폭탄", "AI발 금융위기", q=False, fx=.75, fy=.5)
