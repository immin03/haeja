"""lf02 썸네일 시안 (11/29): 소규모 성공작 12장 공통(노랑·빨강 강조, 굵은 테두리, 철학자 얼굴 + 명령형 문구) 2종 + 정돈형 1종 → 유튜브 A/B.
저장소 루트에서: OUT=/home/claude/render/ python3 scripts/side/ed_long/thumb_lf02.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
G = 'social/side/gen/'; O = os.environ.get('OUT', '_long/'); W, H = 1280, 720
SU = lambda s, w='Heavy': ImageFont.truetype(f'/root/fonts/SUIT-{w}.ttf', s)
HM = lambda s: ImageFont.truetype('/root/fonts/hahmlet-korean-700-normal.ttf', s)
WHT, YEL, RED, GOLD, IVO = (255, 255, 255), (255, 214, 10), (255, 70, 60), (232, 196, 128), (246, 240, 228)


def bg(p, bright, push=0, scale=1.0, cy=.2, dark_to=780, k=.8):
    im = Image.open(G + p).convert('RGB'); r = max(W / im.width, H / im.height) * scale
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - W) // 2 - push; y = int((im.height - H) * cy); c = Image.new('RGB', (W, H), (8, 6, 4)); c.paste(im, (-x, -y))
    c = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(c).enhance(bright)).enhance(1.12)).enhance(1.1)
    a = (1 - k) + k * np.clip((np.arange(W) - 260) / (dark_to - 260), 0, 1)
    return Image.fromarray(np.clip(np.array(c).astype(np.float32) * a[None, :, None], 0, 255).astype(np.uint8))


def put(im, lines, out, x=56, bot=58, top=None, stroke=7):
    d = ImageDraw.Draw(im); y = H - bot; ys = []
    for t, f, c in reversed(lines):
        b = d.textbbox((0, 0), t, font=f); y -= (b[3] - b[1]) + int(f.size * .24); ys.insert(0, y - b[1])
    for (t, f, c), yy in zip(lines, ys): d.text((x, yy), t, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
    if top:   # 「명상록」 큰 글자 + 옆에 작은 저자명
        f = HM(96); d.text((x, 34), '명상록', font=f, fill=GOLD, stroke_width=5, stroke_fill=(0, 0, 0))
        if top[0]: w = d.textlength('명상록', font=f); d.text((x + w + 22, 82), top[0], font=SU(40, 'Bold'), fill=IVO, stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(O + out, quality=94); return out


o = []
o.append(put(bg('c1_emp_talk.jpeg', 1.45, push=420, scale=1.25, dark_to=860), [('무례한 사람에게', SU(108), WHT), ('흔들리지 마라', SU(136), YEL), ('황제가 자신에게 한 말', SU(60, 'Bold'), IVO)], 'lf02_t1.jpg', top=('마르쿠스 아우렐리우스', None, None)))
o.append(put(bg('c1_emp_listen.jpeg', 1.5, push=400, scale=1.2, dark_to=860), [('사람에게', SU(116), WHT), ('기대하지 마라', SU(136), RED), ('그래야 인생이 편해진다', SU(66, 'Bold'), YEL)], 'lf02_t2.jpg', top=('마르쿠스 아우렐리우스', None, None)))
o.append(put(bg('c1_emp_fire.jpeg', 1.3, push=380, scale=1.2, dark_to=860), [('마르쿠스 아우렐리우스의', SU(74, 'Bold'), IVO), ('냉정한 조언', SU(170), GOLD)], 'lf02_t3.jpg', stroke=0, bot=80, top=('', None, None)))
s = Image.new('RGB', (3 * 644 + 4, 364 + 150), (22, 22, 22))
for i, n in enumerate(o):
    t = Image.open(O + n); s.paste(t.resize((640, 360), Image.LANCZOS), (4 + i * 644, 4)); s.paste(t.resize((246, 138), Image.LANCZOS), (4 + i * 644, 372))
s.save(O + 'lf02_thumbs.jpg', quality=90); print(o)
