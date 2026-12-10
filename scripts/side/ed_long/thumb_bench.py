"""롱폼 썸네일 — 벤치마크형 (2026-12-10 대표: "썸네일은 무조건 자극적이고 벤치마킹 다 해서. 다른 쪽에서 잘 된 케이스만 뽑아서,
우리 쪽으로 조금만 변형. 전부 점검하고 바로 개선").
11/12 '아이보리+샴페인 금·빨강/노랑/테두리 금지' 규칙을 대체한다.

벤치마크(ed_bench_long 구독 대비 조회 상위: 부자 패턴 연구소 36만·26만, 하나둘 심리학 16만, 정은채 15만, 단단한 인생 2막 8.7만,
지혜담은 7.8만, 50 이후의 지혜 5.8만 등)의 공통점:
  1) 글자가 화면의 절반 이상 — 3~4줄, 줄마다 화면 폭 55~62%까지 꽉, 아주 굵은 고딕
  2) 흰 글자 + 노랑 강조 줄 + 빨강 바탕 띠(또는 빨강 글자) 한 줄, 두꺼운 검은 외곽선과 그림자
  3) 감정이 보이는 얼굴 하나를 반대편에 크게(철학자 얼굴 = 우리는 황제 / 50~60대 현대인)
  4) 문구 = '반드시·절대·이유·N가지·~하라·~마라' 명령·약속 + 시청자 상황
  5) 작은 이름표(쇼펜하우어 → 우리는 「명상록」) 한쪽 구석에 작게
우리 쪽 변형: 그림은 실사 시네마틱 그대로(만화체 안 씀), 'THE EMPEROR'S DIARY' 로고 없음, 이름표는 「명상록」.

쓰는 법(저장소 루트): python3 scripts/side/ed_long/thumb_bench.py <spec.json> <출력 폴더>
spec = [{"out":"lf10_t1.jpg","bg":"social/side/gen/lf10t_3.png","face":"right|left","flip":false,
         "lines":[["보여 주려고 사는 사람","w"],["결국 외로워진다","y"],["7가지 착각","r"]]}, ...]
  색: w 흰색 · y 노랑 · r 빨강 띠(흰 글자) · R 빨강 글자
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
import numpy as np

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = next(p for p in [os.path.join(HERE, "../../reels/fonts/SUIT-Heavy.ttf"), "/root/fonts/SUIT-Heavy.ttf"] if os.path.exists(p))
TAG_FONT = FONT
WHITE, YEL, RED = (255, 255, 255), (255, 222, 23), (228, 30, 38)


def bg(path, face="right", flip=False, zoom=1.35, cx=0.5, cy=0.38):
    """얼굴(주제)이 글자 반대편에 크게 오도록: 원본을 zoom 배 키우고, 원본의 (cx, cy) 지점을
    화면 가로 80%(face=right) 또는 20%(face=left), 세로 46% 자리에 놓는다. 빈 곳은 흐린 확대본으로 채운다."""
    src = Image.open(path).convert("RGB")
    if flip:
        src = ImageOps.mirror(src)
    base = src.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    r = max(W / src.width, H / src.height) * zoom
    big = src.resize((int(src.width * r), int(src.height * r)), Image.LANCZOS)
    tx = (0.80 if face == "right" else 0.20) * W; ty = 0.46 * H
    ox = int(tx - cx * big.width); oy = int(ty - cy * big.height)
    ox = min(int(W * 0.30), max(W - big.width, ox))   # 오른쪽으로 최대 30% 밀고 빈 왼쪽은 흐린 배경
    oy = min(0, max(H - big.height, oy))
    base.paste(big, (ox, oy))
    im = base
    im = ImageEnhance.Brightness(im).enhance(1.18)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Color(im).enhance(1.25)
    a = np.asarray(im).astype(np.float32)
    xx = np.linspace(0, 1, W)[None, :, None]
    if face == "right":
        k = 0.30 + 0.70 * np.clip((xx - 0.30) / 0.40, 0, 1)
    else:
        k = 0.30 + 0.70 * np.clip((0.70 - xx) / 0.40, 0, 1)
    a *= k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fit(d, text, max_w, start, lo=56):
    s = start
    while s > lo:
        f = ImageFont.truetype(FONT, s)
        if d.textlength(text, font=f) <= max_w:
            return f
        s -= 4
    return ImageFont.truetype(FONT, lo)


def make(spec, outdir):
    face = spec.get("face", "right")
    im = bg(spec["bg"], face, spec.get("flip", False), spec.get("zoom", 1.35), spec.get("cx", 0.5), spec.get("cy", 0.38))
    d = ImageDraw.Draw(im)
    max_w = int(W * 0.60)
    x0 = 46 if face == "right" else W - 46 - max_w
    n = len(spec["lines"])
    start = 176 if n <= 3 else 130
    rows = []
    for t, c in spec["lines"]:
        f = fit(d, t, max_w, start if c != "r" else int(start * 0.78))
        b = d.textbbox((0, 0), t, font=f)
        rows.append((t, c, f, b))
    gap = 14
    total = sum((b[3] - b[1]) + (28 if c == "r" else 0) for _, c, _, b in rows) + gap * (n - 1)
    y = max(30, (H - total) // 2)
    shadow = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(shadow)
    draws = []
    for t, c, f, b in rows:
        w = b[2] - b[0]; h = b[3] - b[1]
        x = x0 if face == "right" else x0 + (max_w - w)
        if c == "r":
            box = (x - 14, y, x + w + 14, y + h + 28)
            draws.append(("box", box))
            draws.append(("text", (x - b[0], y + 14 - b[1]), t, f, WHITE, 0))
            y += h + 28 + gap
        else:
            col = {"w": WHITE, "y": YEL, "R": RED}[c]
            ds.text((x - b[0] + 6, y - b[1] + 8), t, font=f, fill=255)
            draws.append(("text", (x - b[0], y - b[1]), t, f, col, max(6, f.size // 14)))
            y += h + gap
    im.paste((0, 0, 0), (0, 0), shadow.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.85)))
    for it in draws:
        if it[0] == "box":
            d.rectangle(it[1], fill=RED)
        else:
            _, xy, t, f, col, sw = it
            d.text(xy, t, font=f, fill=col, stroke_width=sw, stroke_fill=(0, 0, 0))
    # 이름표 — 얼굴 반대쪽 아래 구석에 작게(벤치마크의 '쇼펜하우어' 자리)
    tf = ImageFont.truetype(TAG_FONT, 40)
    tw = d.textlength("명상록", font=tf)
    tx = W - tw - 34 if face == "right" else 34
    d.text((tx, H - 70), "명상록", font=tf, fill=WHITE, stroke_width=4, stroke_fill=(0, 0, 0))
    out = os.path.join(outdir, spec["out"])
    im.save(out, quality=93)
    return out


if __name__ == "__main__":
    specs = json.load(open(sys.argv[1], encoding="utf-8"))
    outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    for s in specs:
        print(make(s, outdir))
