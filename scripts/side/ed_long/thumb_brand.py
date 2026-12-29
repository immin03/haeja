"""롱폼 썸네일 — 브랜드형 (2026-12-13 대표: "너무 촌스럽고 황제의 일기나 명상록인지도 모르게 … 세련되게 강화").
12/10 벤치마크형(thumb_bench.py: 노랑 글자 + 빨강 띠 + 검은 외곽선)을 대체한다.

남기는 것(벤치마크에서 통한 것): 감정이 보이는 얼굴 하나를 크게 · 글자는 화면 절반 가까이 크게 · 문구는 시청자 상황 + 약속.
바꾸는 것: 색은 아이보리 + 금색 두 가지만(빨강 띠·노랑·검은 외곽선 없음) · 글자 뒤는 외곽선 대신 어두운 그라데이션 ·
왼쪽 위에 항상 같은 「명상록 | 아우렐리우스 황제」 표식(채널 목록에서 한 묶음으로 보이게) · 강조 줄 아래 가는 금색 선.

쓰는 법(저장소 루트): python3 scripts/side/ed_long/thumb_brand.py <spec.json> <출력 폴더>
그림은 그 편의 상황 속 황제(12/13 대표: "명상록을 강조하려면 황제 썸네일, 황제를 그 상황에 맞게").
spec = [{"out":"lf13_e1.jpg","bg":"social/side/gen/thv_lf13.jpeg","flip":false,"zoom":1.2,"cx":0.62,"cy":0.45,"to":0.76,"bright":1.2,
         "lines":[["돈 앞에서","w"],["양심 지키는 법","g"]]}, ...]
  글자는 큰 두 줄(길면 세 줄)만 — 작은 보조 줄은 쓰지 않는다.
  금색 줄에 'N가지'를 넣는다(영상 속 실제 항목 수와 같게). 예: 「한없이 작아지는 날 / 극복하는 7가지」. 수면 편만 '1시간'.
  cx, cy = 원본에서 얼굴 중심(0~1) · to = 그 얼굴을 화면 가로 어디에 둘지 · 색: w 아이보리 · g 금색(강조, 편당 한 줄)
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
import numpy as np

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
FD = next(p for p in [os.path.join(HERE, "../../reels/fonts"), "/root/fonts"] if os.path.exists(p))
F_HEAD = os.path.join(FD, "SUIT-Heavy.ttf")
F_SUB = os.path.join(FD, "SUIT-Bold.ttf")
F_SERIF = os.path.join(FD, "NotoSerifKR-Black.otf")
IVORY = (248, 243, 232)
GOLD_TOP, GOLD_BOT = (250, 224, 150), (214, 160, 62)
INK = np.array([10, 9, 8], dtype=np.float32)
LEFT = 60  # 글자 왼쪽 여백


def bg(path, flip=False, zoom=1.25, cx=0.5, cy=0.4, to=0.74, ty=0.44, bright=1.0):
    src = Image.open(path).convert("RGB")
    if flip:
        src = ImageOps.mirror(src)
        cx = 1 - cx
    base = src.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(30))
    r = max(W / src.width, H / src.height) * zoom
    big = src.resize((int(src.width * r), int(src.height * r)), Image.LANCZOS)
    ox = int(to * W - cx * big.width)
    oy = int(ty * H - cy * big.height)
    ox = min(int(W * 0.34), max(W - big.width, ox))
    oy = min(0, max(H - big.height, oy))
    base.paste(big, (ox, oy))
    im = ImageEnhance.Brightness(base).enhance(bright)   # 밤 장면은 1.15~1.3
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Color(im).enhance(1.08)
    a = np.asarray(im).astype(np.float32)
    xx = np.linspace(0, 1, W)[None, :, None]
    yy = np.linspace(0, 1, H)[:, None, None]
    t = np.clip((0.70 - xx) / 0.44, 0, 1)
    k = 0.95 * (t * t * (3 - 2 * t))            # 왼쪽: 글자 자리, 부드럽게 풀림
    k = np.maximum(k, 0.55 * np.clip((yy - 0.72) / 0.28, 0, 1) ** 1.5)   # 아래 가장자리
    k = np.maximum(k, 0.35 * np.clip((0.16 - yy) / 0.16, 0, 1))         # 위 가장자리
    a = a * (1 - k) + INK * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fit(d, text, path, max_w, start, lo=60):
    s = start
    while s > lo:
        f = ImageFont.truetype(path, s)
        if d.textlength(text, font=f) <= max_w:
            return f
        s -= 2
    return ImageFont.truetype(path, lo)


def put(im, xy, text, font, color, shadow=0.75):
    """외곽선 없이: 넓고 부드러운 그림자 + 글자. color 가 'gold' 면 위→아래 금색 그라데이션."""
    x, y = xy
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
    if shadow:
        sh = Image.new("L", im.size, 0)
        ImageDraw.Draw(sh).text((x + 3, y + 6), text, font=font, fill=255)
        sh = sh.filter(ImageFilter.GaussianBlur(max(6, font.size // 9))).point(lambda v: int(v * shadow))
        im.paste((0, 0, 0), (0, 0), sh)
    if color == "gold":
        b = mask.getbbox()
        g = np.zeros((H, W, 3), dtype=np.uint8)
        t = np.clip((np.arange(H) - b[1]) / max(1, b[3] - b[1]), 0, 1)[:, None]
        g[:] = (np.array(GOLD_TOP) * (1 - t) + np.array(GOLD_BOT) * t)[:, None, :]
        im.paste(Image.fromarray(g), (0, 0), mask)
    else:
        im.paste(color, (0, 0), mask)
    return mask.getbbox()


def brand(im):
    """왼쪽 위 고정 표식: 금색 세로 막대 + 「명상록」(명조, 금색) + 가는 선 + '아우렐리우스 황제'
    (12/14 대표: '황제의 일기' 대신 '명상록 | 아우렐리우스 황제')."""
    d = ImageDraw.Draw(im)
    x, y = LEFT, 44
    x, y = LEFT, 38
    d.rectangle((x, y + 4, x + 8, y + 84), fill=GOLD_BOT)
    f1 = ImageFont.truetype(F_SERIF, 76)
    b = put(im, (x + 28, y - 18), "명상록", f1, "gold", shadow=0.6)
    f2 = ImageFont.truetype(F_SUB, 48)
    x2 = b[2] + 24
    d.rectangle((x2, y + 18, x2 + 2, y + 72), fill=(214, 160, 62))
    put(im, (x2 + 22, y + 16), "아우렐리우스 황제", f2, IVORY, shadow=0.6)


def plain_bg(top=(34, 30, 26), bot=(8, 7, 6)):
    """12/28 대표 t3 = 문구만: 어두운 단색·그라데이션 바탕(그림 없음). 오른쪽 위가 살짝 밝은 대각선 그라데이션 + 가는 금색 테두리."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((yy / H) * 0.6 + (1 - xx / W) * 0.4, 0, 1)[..., None]
    a = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    ImageDraw.Draw(im).rectangle((18, 18, W - 19, H - 19), outline=(150, 112, 44), width=3)
    return im


def brand_small(im):
    """t3 문구형 표식: 작은 「명상록」(명조 금색) 하나만, 오른쪽 아래."""
    f = ImageFont.truetype(F_SERIF, 54)
    w = ImageDraw.Draw(im).textlength("명상록", font=f)
    put(im, (int(W - 60 - w), H - 104), "명상록", f, "gold", shadow=0.5)


def make(spec, outdir):
    if spec.get("plain"):
        im = plain_bg(*(tuple(c) for c in spec.get("colors", [])[:2])) if spec.get("colors") else plain_bg()
    else:
        im = bg(spec["bg"], spec.get("flip", False), spec.get("zoom", 1.25), spec.get("cx", 0.5),
                spec.get("cy", 0.4), spec.get("to", 0.74), spec.get("ty", 0.44), spec.get("bright", 1.0))
    d = ImageDraw.Draw(im)
    max_w = int(W * spec.get("width", 0.58))
    lines = spec["lines"]
    sub = None   # 12/13 대표: 작은 보조 줄은 어르신들 눈에 안 보인다 — 없애고 큰 글자에 전부 몰아 준다
    start = spec.get("size", 190 if len(lines) <= 2 else 150)
    # 모든 줄 같은 크기(가장 긴 줄에 맞춤) — 강조는 크기가 아니라 금색으로
    size = min(fit(d, t, F_HEAD, max_w, start).size for t, _ in lines)
    f = ImageFont.truetype(F_HEAD, size)
    rows = [(t, c, f, d.textbbox((0, 0), t, font=f)) for t, c in lines]
    gap = 26
    rule_h = 30 if any(c == "g" for _, c, _, _ in rows) else 0
    fs = ImageFont.truetype(F_SUB, 46) if sub else None
    sub_h = (fs.size + 28) if sub else 0
    total = sum(b[3] - b[1] for *_, b in rows) + gap * (len(rows) - 1) + rule_h + sub_h
    top, bottom = (60, H - 120) if spec.get("plain") else (150, H - 40)   # 표식 아래 ~ 아래 여백 (문구형은 표식이 아래 작게)
    y = top + max(0, (bottom - top - total) // 2)
    for t, c, f, b in rows:
        h = b[3] - b[1]
        bb = put(im, (LEFT - b[0], y - b[1]), t, f, "gold" if c == "g" else IVORY)
        y += h + gap
        if c == "g":
            ImageDraw.Draw(im).rectangle((LEFT, y + 2, LEFT + 150, y + 6), fill=GOLD_BOT)
            y += rule_h
    if sub:
        put(im, (LEFT, y + 6), sub, fs, (236, 230, 218), shadow=0.7)
    brand_small(im) if spec.get("plain") else brand(im)
    out = os.path.join(outdir, spec["out"])
    im.save(out, quality=94)
    return out


if __name__ == "__main__":
    specs = json.load(open(sys.argv[1], encoding="utf-8"))
    outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    for s in specs:
        print(make(s, outdir))
