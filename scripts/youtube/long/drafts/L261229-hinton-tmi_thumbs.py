"""제프리 힌턴 'AI판 체르노빌' 편 썸네일 3안 (2026-12-28) — 옵티머스 편 틀: 실제 방송 화면 한 장 + 위 작은 줄 + 큰 두 줄(흰색 + 핑크).
사용: python3 scripts/youtube/long/drafts/L261229-hinton-tmi_thumbs.py <out_dir>
인물 사진은 실제 방송 화면(ABC 뉴스 「디스 위크」 2026-12-27)에서 잡았다. 따옴표는 쓰지 않는다(요약 문구).
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [
    dict(kind="face", file="thumb_a.jpg", photo="hn_thumb_1.jpg", zoom=1.3, face=(.50, .34), fpos=.80, top="AI 대부의 경고,", ts=78, bz=136, maxw=.70, l1=[("2027년 AI판", "w")], l2=[("체르노빌이 터진다!", "pink")]),
    dict(kind="face", file="thumb_b.jpg", photo="hn_thumb_2.jpg", zoom=1.3, face=(.50, .34), fpos=.80, top="AI 대부가 먼저 꺼낸 원전 사고", ts=62, bz=128, l1=[("사망자 0명", "w")], l2=[("33년 멈췄다", "pink")]),
    dict(kind="face", file="thumb_c.jpg", photo="hn_thumb_3.jpg", zoom=1.3, face=(.50, .34), fpos=.80, top="제프리 힌턴이 지목한 해", ts=62, bz=128, l1=[("2027년", "w")], l2=[("스리마일섬 재가동", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
    # 2026-12-28 18:18 대표: "AI대부의 경고, / 2027년 AI판 체르노빌이 터진다! / AI대부 인터뷰 분석" — A안 왼쪽 위에 흰 띠로 '인터뷰 분석' 표시
    from PIL import Image, ImageDraw, ImageFont
    p = os.path.join(o, "thumb_a.jpg"); im = Image.open(p).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(HERE, "..", "globe", "SUIT-ExtraBold.ttf"), int(H * 0.078)); t = "AI 대부 인터뷰 분석"
    bb = d.textbbox((0, 0), t, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]; px, py = int(H * 0.03), int(H * 0.022); x0, y0 = int(W * 0.04), int(H * 0.07)
    d.rectangle((x0, y0, x0 + tw + 2 * px, y0 + th + 2 * py), fill=(255, 255, 255)); d.text((x0 + px - bb[0], y0 + py - bb[1]), t, font=f, fill=(10, 10, 10))
    im.save(p, quality=92); im.save(os.path.join(o, "thumb.jpg"), quality=92)
