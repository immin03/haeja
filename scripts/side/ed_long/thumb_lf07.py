"""lf07(잠들기 전 — 고마운 사람들 1시간) 썸네일 3종 — 썸네일 전용 새 장면 lf7t_1~3(황제 얼굴 0장).
12/6 대표 "썸네일 이미지 다 다르게": 구도(클로즈업 / 넓은 풍경 / 가운데 인물)·빛(밤 / 노을 / 새벽)을 서로 다르게, 글자 위치도 장면에 맞춰
(왼쪽 아래 / 위 가운데 / 아래 가운데). 글자 톤은 thumb_lf03 과 같다: 아이보리 + 샴페인 금, 왼쪽 위 「명상록」, 빨강·노랑·검은 테두리 없음.
저장소 루트에서: OUT=/home/claude/up/ python3 scripts/side/ed_long/thumb_lf07.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
G = 'social/side/gen/'; O = os.environ.get('OUT', '_long/'); W, H = 1280, 720
SU = lambda s, w='Heavy': ImageFont.truetype(f'/root/fonts/SUIT-{w}.ttf', s)
HM = lambda s: ImageFont.truetype('/root/fonts/hahmlet-korean-700-normal.ttf', s)
IVO, GOLD, SUB = (248, 242, 230), (234, 198, 128), (206, 194, 172)


def bg(p, dark='left', lum_target=96.0, cy=.5, sat=0.85):
    im = Image.open(G + p).convert('RGB'); r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - W) // 2; y = int((im.height - H) * cy); im = im.crop((x, y, x + W, y + H))
    a = np.array(im).astype(np.float32)
    a *= lum_target / max(a.mean(), 1)
    g = a.mean(axis=2, keepdims=True); a = g + (a - g) * sat
    a = a * np.array([1.05, 0.99, 0.90], np.float32)
    xx = np.linspace(0, 1, W)[None, :, None]; yy = np.linspace(0, 1, H)[:, None, None]
    if dark == 'left': a *= 0.35 + 0.65 * np.clip((xx - .12) / .5, 0, 1)
    if dark == 'top': a *= 0.72 + 0.28 * np.clip((yy - .08) / .5, 0, 1)
    if dark == 'bottom': a *= 0.40 + 0.60 * np.clip((.95 - yy) / .45, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def put(im, lines, out, align='left', anchor='bottom', x=60, edge=62):
    d = ImageDraw.Draw(im); hs = []
    for t, f, c in lines:
        b = d.textbbox((0, 0), t, font=f); hs.append((b, (b[3] - b[1]) + int(f.size * .24)))
    total = sum(h for _, h in hs)
    y = (H - edge - total) if anchor == 'bottom' else edge
    pos = []
    for (t, f, c), (b, h) in zip(lines, hs):
        w = b[2] - b[0]; xx = x if align == 'left' else (W - w) // 2 - b[0]
        pos.append((xx, y - b[1], t, f, c)); y += h
    tag = HM(92); items = [(60, 36, '명상록', tag, GOLD)] + pos
    for xx, yy, t, f, c in items:
        assert xx >= 20 and xx + d.textlength(t, font=f) <= W - 20, (out, t)
    m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
    for xx, yy, t, f, c in items: dm.text((xx, yy), t, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(255, int(v * 1.6))))
    for xx, yy, t, f, c in items: d.text((xx, yy), t, font=f, fill=c)
    im.save(O + out, quality=94); return out


def ext(n): return n + ('.jpeg' if os.path.exists(G + n + '.jpeg') else '.png')


o = []
# t1 밤 · 클로즈업(두루마리와 등잔 오른쪽) → 글자 왼쪽 아래
o.append(put(bg(ext('lf7t_1'), 'left', 100), [('고마운 얼굴을', SU(112), IVO), ('세는 밤', SU(150), GOLD), ('잠들기 전 듣는 명상록 1시간', SU(52, 'Bold'), SUB)], 'lf07_t1.jpg'))
# t2 노을 · 넓은 정원(하늘이 위 2/3) → 글자 위 가운데
o.append(put(bg(ext('lf7t_2'), 'top', 135, sat=1.35), [('전쟁터의 황제가', SU(96), GOLD), ('밤마다 부른 이름들', SU(112), IVO), ('잠들기 전 듣는 1시간', SU(50, 'Bold'), SUB)], 'lf07_t2.jpg', align='center', anchor='top', edge=150))
# t3 새벽 · 가운데 노부부 → 글자 아래 가운데
o.append(put(bg(ext('lf7t_4'), 'bottom', 110, cy=.35), [('오늘 밤은', SU(96), IVO), ('고마운 사람을 셉니다', SU(104), GOLD)], 'lf07_t3.jpg', align='center', anchor='bottom', edge=48))
s = Image.new('RGB', (3 * 644 + 4, 364 + 150), (22, 22, 22))
for i, n in enumerate(o):
    t = Image.open(O + n); s.paste(t.resize((640, 360), Image.LANCZOS), (4 + i * 644, 4)); s.paste(t.resize((246, 138), Image.LANCZOS), (4 + i * 644, 372))
s.save(O + 'lf07_thumbs.jpg', quality=90); print(o)
