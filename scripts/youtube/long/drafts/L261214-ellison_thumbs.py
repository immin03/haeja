"""래리 엘리슨 편 썸네일 3안 (2026-12-13). 옵티머스 편 틀 그대로: 사진 한 장 + 위 작은 줄(핑크 막대) + 큰 두 줄(흰색 + 핑크). 세 안 글자 크기 같게(위 72 · 큰 글씨 104), 얼굴은 오른쪽.
사용: python3 scripts/youtube/long/drafts/L261214-ellison_thumbs.py <out_dir>
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
from PIL import Image
def land(n, h=900, x=680, y=-60, tag=""):
    src = Image.open(os.path.join(T.LIB, n)).convert("RGB"); k = h / src.height; src = src.resize((int(src.width * k), h), Image.LANCZOS)
    bg = Image.new("RGB", (1280, 720), (12, 12, 14))
    m = Image.new("L", src.size, 255); g = Image.linear_gradient("L").rotate(90).resize((300, src.height)); m.paste(g, (0, 0))   # 사진 왼쪽 끝을 배경으로 풀어 경계선이 안 보이게
    bg.paste(src, (x, y), m); out = "/tmp/_land_" + tag + n; bg.save(out, quality=95); return out
TOP = "래리 엘리슨 “제발 우리 돈을 가져가세요”"
PH = dict(a=("commons_ellison_2.jpg", 900, 420, -40), b=("commons_ellison_1.jpg", 900, 560, -30), c=("commons_ellison_4.jpg", 1900, 460, -514))
def sets():
    return [
        dict(kind="full", file="thumb_a.jpg", photo=land(*PH["a"], tag="a"), cy=.7, top=TOP, ts=72, bz=104, l1=[("세계 1위 부자", "w")], l2=[("15개월 만에 -336조", "pink")]),
        dict(kind="full", file="thumb_b.jpg", photo=land(*PH["b"], tag="b"), cy=.7, top=TOP, ts=72, bz=104, l1=[("주식 4억 주가", "w")], l2=[("담보로 잡혔다", "pink")]),
        dict(kind="full", file="thumb_c.jpg", photo=land(*PH["c"], tag="c"), cy=.7, top=TOP, ts=72, bz=104, l1=[("336조가 사라져도", "w")], l2=[("못 파는 이유", "pink")]),
    ]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in sets(): T.render(t, os.path.join(o, t["file"]))
