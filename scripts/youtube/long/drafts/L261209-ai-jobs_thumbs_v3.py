"""AI 일자리 편 썸네일 v3 3안 (2026-12-10 대표 "젠슨 황 vs AI 대부 한 씬" 시안 통과 → 이걸 기준으로 3안, 글자 더 잘 보이게)
- 세 안 모두 왼쪽 젠슨 황 · 오른쪽 힌턴(서로 마주 봄), 사진은 안마다 다르게
- 첫 줄 "젠슨 황 vs AI 대부" 공통, 둘째·셋째 줄로 각도를 나눔
- 글자: 세 안 같은 크기, 검은 테두리 + 그림자 + 아래쪽 어둡게
사용: python3 scripts/youtube/long/drafts/L261209-ai-jobs_thumbs_v3.py <out_dir>
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import vn2
LIB = os.path.join(HERE, "..", "..", "..", "blog", "media", "lib")
TW, TH = 1280, 720; P = (*vn2.PINK, 255); W = (255, 255, 255, 255)
F = lambda s: vn2.SUIT("Heavy", s)

# 사진: 파일, 얼굴 중심(비율), 사진 높이(px), 좌우 뒤집기(가운데를 보게), 배경 어둡게
J_A = dict(photo="owner_jensen_2.jpg", c=(.43, .27), h=720)
H_A = dict(photo="commons_hinton_1.jpg", c=(.47, .30), h=760)
J_B = dict(photo="commons_jensenhuang_1.jpg", c=(.47, .30), h=760, flip=True, dark=True)
H_B = dict(photo="aj_thumb_hinton_pbs.jpg", c=(.62, .34), h=860, dark=True, rcut=1080)   # 오른쪽 방송 로고 판 가림
J_C = dict(photo="commons_jensenhuang_2.jpg", c=(.50, .33), h=1250, flip=True, dark=True)
H_C = dict(photo="commons_hinton_4.jpg", c=(.49, .21), h=1500, dark=True)

# 2026-12-10 00:16 대표 "조금 더 세련되게(폰트·크기)": 첫 줄은 작은 대결 라벨, 큰 두 줄은 흰 글씨 + 핵심어 핑크 둥근 밑줄, 자간 좁게, 굵은 테두리 대신 부드러운 그림자
L1 = [("젠슨 황", W), ("  VS  ", P), ("AI 대부", W)]
SETS = [
    dict(file="thumb_a.jpg", L=J_A, R=H_A, lines=[L1, [("당신의 ", W), ("일자리", "U"), ("가 없어져야", W)], [("AI가 발전하는 이유", W)]]),
    dict(file="thumb_b.jpg", L=J_B, R=H_B, lines=[L1, [("일자리", "U"), ("가 살아남으면", W)], [("AI 주식이 죽는다", W)]]),
    dict(file="thumb_c.jpg", L=J_C, R=H_C, lines=[L1, [("“그의 예측은 ", W), ("전부 틀렸다", "U"), ("”", W)], [("노벨상 저격한 진짜 이유", W)]]),
]
TRACK = {0: 4, 1: -4, 2: -4}   # 줄별 자간(px)
SIZE1, WEIGHT1 = 66, "ExtraBold"


def half(p, tx, ty, side):
    """사진 한 장을 화면 (tx, ty)에 얼굴이 오게 놓은 전체 화면 레이어 + 가운데 쪽으로 사라지는 마스크"""
    im = Image.open(os.path.join(LIB, p["photo"])).convert("RGB"); cx, cy = p["c"]
    if p.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT); cx = 1 - cx
    k = p["h"] / im.height; im = im.resize((int(im.width * k), p["h"]), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(.85)).enhance(1.12)
    fx, fy = int(im.width * cx), int(im.height * cy)
    lay = Image.new("RGB", (TW, TH), (8, 8, 10)); lay.paste(im, (tx - fx, ty - fy))
    if p.get("dark"):   # 밝은 배경 사진: 얼굴 둘레만 밝게 두고 나머지를 검은 무대처럼
        m = Image.new("L", (TW, TH), 0); d = ImageDraw.Draw(m)
        for r in range(440, 0, -8): d.ellipse([tx - r * .72, ty - r * .95, tx + r * .72, ty + r * 1.40], fill=int(255 * min(1, 1.5 * (1 - r / 440) ** .9)))
        lay = Image.composite(lay, ImageEnhance.Brightness(lay).enhance(.07), m.filter(ImageFilter.GaussianBlur(50)))
    if p.get("rcut"):
        m = Image.new("L", (TW, TH), 255); d = ImageDraw.Draw(m)
        for x in range(p["rcut"], TW): d.line([x, 0, x, TH], fill=max(0, 255 - int(255 * (x - p["rcut"]) / 90)))
        lay = Image.composite(lay, Image.new("RGB", (TW, TH), (8, 8, 10)), m)
    mk = Image.new("L", (TW, TH), 0); d = ImageDraw.Draw(mk)
    for x in range(TW):
        t = (x - 520) / 240 if side == "L" else (760 - x) / 240   # 가운데 520~760 구간에서 서로 녹아듦
        d.line([x, 0, x, TH], fill=int(255 * min(1, max(0, 1 - t)) ** 1.3) if t > 0 else 255)
    return lay, mk


def Fw(w, z): return vn2.SUIT(w, z)


def tlen(D, s, f, tr): return sum(D.textlength(ch, font=f) + tr for ch in s) - tr


def draw_line(th, parts, f, y, tr, z):
    D = ImageDraw.Draw(th); w = sum(tlen(D, s, f, tr) for s, _ in parts) + tr * (len(parts) - 1); x = (TW - w) / 2
    lay = Image.new("RGBA", th.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for s, c in parts:
        sw = tlen(D, s, f, tr)
        if c == "U":   # 핵심어: 핑크 둥근 밑줄(로고와 같은 모양), 글자는 흰색
            uh = int(z * .15); uy = int(y + z * .90)
            ld.rounded_rectangle([x - 4, uy, x + sw + 4, uy + uh], uh // 2, fill=P)
        xx = x
        for ch in s:
            ld.text((xx, y - z * .12), ch, font=f, fill=W if c == "U" else c); xx += D.textlength(ch, font=f) + tr
        x += sw + tr
    sh = lay.getchannel("A").filter(ImageFilter.GaussianBlur(z * .16)).point(lambda v: int(v * .85))
    o = Image.new("RGBA", th.size, (0, 0, 0, 0)); o.paste((0, 0, 0, 255), (0, int(z * .05)), sh); o.alpha_composite(lay); th.alpha_composite(o)


def fit_size(maxw=1120, cap=100):
    D = ImageDraw.Draw(Image.new("RGB", (8, 8))); z = cap
    while any(tlen(D, "".join(s for s, _ in ln), Fw("Heavy", z), TRACK[i]) > maxw for t in SETS for i, ln in enumerate(t["lines"]) if i): z -= 2
    return z


def render(t, out, z):
    bg = Image.new("RGB", (TW, TH), (8, 8, 10))
    for p, tx, side in ((t["R"], 970, "R"), (t["L"], 310, "L")):
        lay, mk = half(p, tx, 175, side); bg = Image.composite(lay, bg, mk)
    th = bg.convert("RGBA")
    S = Image.new("RGBA", (TW, TH)); sd = ImageDraw.Draw(S)   # 아래쪽 글자 자리 어둡게
    for y in range(TH): sd.line([0, y, TW, y], fill=(0, 0, 0, int(245 * min(1, max(0, (y - TH * .42) / (TH * .42))) ** 1.2)))
    th.alpha_composite(S)
    g = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([TW // 2 - 80, -60, TW // 2 + 80, 380], fill=(*vn2.PINK, 60))
    th.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    lo = vn2.logo_layer(26); th.alpha_composite(lo, ((TW - lo.width) // 2, 24))
    gap1, gap2 = 22, 24
    y = TH - 52 - (SIZE1 + gap1 + z * 2 + gap2)
    draw_line(th, t["lines"][0], Fw(WEIGHT1, SIZE1), y, TRACK[0], SIZE1); y += SIZE1 + gap1
    for i in (1, 2):
        draw_line(th, t["lines"][i], Fw("Heavy", z), y, TRACK[i], z); y += z + gap2
    th.convert("RGB").save(out, quality=93); print(t["file"], z)


if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); z = fit_size()
    for t in SETS: render(t, os.path.join(o, t["file"]), z)
