"""lf09(세상이 너무 빨리 변해 따라가기 벅찰 때 7가지) 썸네일 3종 — 썸네일 전용 새 장면 lf9t_1~3(황제 얼굴 0장).
12/6 대표 "썸네일 이미지 다 다르게": 구도(왼쪽 인물 허리 위 / 강물 클로즈업 / 넓은 시장 전경)·빛(낮 / 노을 / 새벽)을 서로 다르게, 글자 위치도 장면에 맞춰
(t1 낮·키오스크 앞 인물(뒤집어 오른쪽) → 글자 왼쪽 위 / t2 노을·강물 클로즈업 → 위 가운데 / t3 새벽·넓은 시장 → 왼쪽 아래). 글자 톤은 thumb_lf03 과 같다: 아이보리 + 샴페인 금, 왼쪽 위 「명상록」, 빨강·노랑·검은 테두리 없음.
저장소 루트에서: OUT=/home/claude/up/ python3 scripts/side/ed_long/thumb_lf09.py"""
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
    if dark == 'right': a *= 0.38 + 0.62 * np.clip((.88 - xx) / .5, 0, 1)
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
# t1 낮 · 키오스크 앞 인물(좌우 뒤집어 오른쪽에 둠 — 왼쪽 위 「명상록」 이 얼굴을 가리지 않게) → 글자 왼쪽 위
from PIL import ImageOps
o.append(put(ImageOps.mirror(bg(ext('lf9t_1'), 'top', 105)), [('세상이 나만', SU(100), IVO), ('두고 가는 것 같을 때', SU(90), GOLD)], 'lf09_t1.jpg', align='left', anchor='top', x=60, edge=205))
# t2 노을 · 강물 클로즈업(위가 어둡다) → 글자 위 가운데
o.append(put(bg(ext('lf9t_2'), 'top', 100, cy=.5, sat=1.05), [('늦은 게 아니라', SU(104), IVO), ('배우는 중이다', SU(136), GOLD)], 'lf09_t2.jpg', align='center', anchor='top', edge=150))
# t3 새벽 · 넓은 로마 시장 → 글자 왼쪽 아래
o.append(put(bg(ext('lf9t_3'), 'bottom', 112), [('이천 년 전에도', SU(96), IVO), ('세상은 빨리 변했다', SU(112), GOLD)], 'lf09_t3.jpg', align='left', anchor='bottom', x=60, edge=70))
s = Image.new('RGB', (3 * 644 + 4, 364 + 150), (22, 22, 22))
for i, n in enumerate(o):
    t = Image.open(O + n); s.paste(t.resize((640, 360), Image.LANCZOS), (4 + i * 644, 4)); s.paste(t.resize((246, 138), Image.LANCZOS), (4 + i * 644, 372))
s.save(O + 'lf09_thumbs.jpg', quality=90); print(o)
