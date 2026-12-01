"""lfc(황제의 편지) 썸네일 3종 — 이번 편 새 장면으로 서로 다른 사진(12/1 대표 "사진이 똑같아"). 아래 원래 설명은 lf03 것.
lf03 썸네일 3종(형식 A 위로 독백형, lf02 와 같은 톤) (11/29): 유튜브 A/B용.
23:05 대표 "명상록도 적당히 크게" / 23:06 "마르쿠스 아우렐리우스는 넣지 말자, 색상 톤 가능하면 맞추자 세련되게"
→ 세 장 같은 팔레트(아이보리 + 샴페인 금 하나만, 빨강·노랑 없음), 굵은 검은 테두리 대신 부드러운 그림자, 배경 밝기·색을 같은 값으로 맞춘다.
저장소 루트에서: OUT=/home/claude/render/ python3 scripts/side/ed_long/thumb_lf02.py"""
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


o = []
o.append(put(bg('lfcm_01.jpeg', push=540, scale=1.05), [('지친 당신에게', SU(104), IVO), ('황제가 보낸 편지', SU(108), GOLD), ('오늘 밤 꼭 읽어 주세요', SU(56, 'Bold'), SUB)], 'lfc_t1.jpg'))
o.append(put(bg('lfcm_11.jpeg', push=420, scale=1.1), [('당신은 충분히', SU(110), IVO), ('애썼습니다', SU(150), GOLD), ('이천 년 전 막사에서 온 위로', SU(54, 'Bold'), SUB)], 'lfc_t2.jpg'))
o.append(put(bg('lfcm_33.jpeg', push=470, scale=0.95, cy=.05), [('오늘 밤만큼은', SU(110), IVO), ('내려놓으세요', SU(128), GOLD), ('로마 황제의 편지', SU(56, 'Bold'), SUB)], 'lfc_t3.jpg'))
s = Image.new('RGB', (3 * 644 + 4, 364 + 150), (22, 22, 22))
for i, n in enumerate(o):
    t = Image.open(O + n); s.paste(t.resize((640, 360), Image.LANCZOS), (4 + i * 644, 4)); s.paste(t.resize((246, 138), Image.LANCZOS), (4 + i * 644, 372))
s.save(O + 'lfc_thumbs.jpg', quality=90); print(o)
