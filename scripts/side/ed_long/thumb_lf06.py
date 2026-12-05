"""lf06(잠들기 전 1시간 E) 썸네일 3종 — 이번 편 새 장면(lf6e_)으로 서로 다른 사진(12/1 대표 "사진이 똑같아"). thumb_lfc/lf03 과 같은 톤:
아이보리 + 샴페인 금, 왼쪽 위 「명상록」 크게, '마르쿠스 아우렐리우스' 글자 없음, 빨강·노랑·검은 테두리 없음.
저장소 루트에서: OUT=/home/claude/up/ python3 scripts/side/ed_long/thumb_lf06.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
G = 'social/side/gen/'; O = os.environ.get('OUT', '_long/'); W, H = 1280, 720
SU = lambda s, w='Heavy': ImageFont.truetype(f'/root/fonts/SUIT-{w}.ttf', s)
HM = lambda s: ImageFont.truetype('/root/fonts/hahmlet-korean-700-normal.ttf', s)
IVO, GOLD, SUB = (248, 242, 230), (234, 198, 128), (206, 194, 172)


def bg(p, push=0, scale=1.0, cy=.2):
    im = Image.open(G + p).convert('RGB'); r = max(W / im.width, H / im.height) * scale
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - W) // 2 - push; y = int((im.height - H) * cy); c = Image.new('RGB', (W, H), (8, 6, 4)); c.paste(im, (-x, -y))
    if x < 0:   # 그림을 오른쪽으로 민 만큼 생긴 왼쪽 빈 곳: 가장자리 색을 늘여 흐리게 채워 경계선이 보이지 않게
        e = im.crop((0, y, 6, y + H)).resize((-x + 60, H)).filter(ImageFilter.GaussianBlur(40)); c.paste(e.crop((0, 0, -x, H)), (0, 0))
        band = c.crop((-x - 40, 0, -x + 40, H)).filter(ImageFilter.GaussianBlur(18)); c.paste(band, (-x - 40, 0))
    a = np.array(c).astype(np.float32)
    # 세 장 톤 맞추기: 얼굴 쪽(오른쪽 절반) 밝기를 같은 값으로, 채도는 조금 낮추고 따뜻한 호박색으로 통일
    lum = a[:, W // 2:].mean(); a *= 92.0 / max(lum, 1)
    g = a.mean(axis=2, keepdims=True); a = g + (a - g) * 0.82
    a = a * np.array([1.06, 0.98, 0.86], np.float32)
    a = 255 * (a / 255) ** 0.95
    k = .82; m = (1 - k) + k * np.clip((np.arange(W) - 240) / (880 - 240), 0, 1)   # 글자 자리(왼쪽)만 어둡게
    a *= m[None, :, None]
    yy = np.linspace(0, 1, H)[:, None, None]; a *= 1 - .25 * np.clip((yy - .72) / .28, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def put(im, lines, out, x=60, bot=62):
    d = ImageDraw.Draw(im); y = H - bot; ys = []
    for t, f, c in reversed(lines):
        b = d.textbbox((0, 0), t, font=f); y -= (b[3] - b[1]) + int(f.size * .24); ys.insert(0, y - b[1])
    tag = HM(92); items = [(x, 36, '명상록', tag)] + [(x, yy, t, f) for (t, f, c), yy in zip(lines, ys)]
    m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
    for xx, yy, t, f in items: dm.text((xx, yy), t, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v * 1.6))))
    d.text((x, 36), '명상록', font=tag, fill=GOLD)
    for (t, f, c), yy in zip(lines, ys): d.text((x, yy), t, font=f, fill=c)
    im.save(O + out, quality=94); return out


T1, T2, T3 = os.environ.get('T1', 'lf6e_45'), os.environ.get('T2', 'lf6e_01'), os.environ.get('T3', 'lf6e_28')
def ext(n): return n + ('.jpeg' if os.path.exists(G + n + '.jpeg') else '.png')
o = []
o.append(put(bg(ext(T1), push=int(os.environ.get('P1', 460)), scale=1.08), [('잠들기 전', SU(104), IVO), ('듣는 명상록', SU(116), GOLD), ('1시간', SU(150), IVO)], 'lf06_t1.jpg'))
o.append(put(bg(ext(T2), push=int(os.environ.get('P2', 440)), scale=1.1), [('오늘 하루도', SU(110), IVO), ('애쓰셨습니다', SU(130), GOLD), ('잠들기 전 듣는 1시간', SU(54, 'Bold'), SUB)], 'lf06_t2.jpg'))
o.append(put(bg(ext(T3), push=int(os.environ.get('P3', 400)), scale=1.15, cy=.15), [('이제', SU(104), IVO), ('내려놓으세요', SU(124), GOLD), ('로마 황제가 읽어 주는 밤의 글', SU(54, 'Bold'), SUB)], 'lf06_t3.jpg'))
s = Image.new('RGB', (3 * 644 + 4, 364 + 150), (22, 22, 22))
for i, n in enumerate(o):
    t = Image.open(O + n); s.paste(t.resize((640, 360), Image.LANCZOS), (4 + i * 644, 4)); s.paste(t.resize((246, 138), Image.LANCZOS), (4 + i * 644, 372))
s.save(O + 'lf06_thumbs.jpg', quality=90); print(o)
