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
TOP = "오라클 창업자 래리 엘리슨"
PH = dict(q3=("commons_ellison_3.jpg", 900, 300, -30), a=("commons_ellison_2.jpg", 900, 420, -40), b=("commons_ellison_1.jpg", 900, 560, -30), c=("commons_ellison_4.jpg", 1900, 460, -514))
def sets():
    return [
        dict(kind="full", file="thumb_a.jpg", photo=land(*PH["a"], tag="a"), cy=.7, top=TOP, ts=72, bz=104, l1=[("세계 1위 부자", "w")], l2=[("15개월 만에 -336조", "pink")]),
        dict(kind="full", file="thumb_b.jpg", photo=land(*PH["b"], tag="b"), cy=.7, top=TOP, ts=72, bz=104, l1=[("AI 버블에 물린 돈", "w")], l2=[("빚만 166조 원", "pink")]),
        dict(kind="full", file="thumb_c.jpg", photo=land(*PH["c"], tag="c"), cy=.7, top=TOP, ts=72, bz=104, l1=[("AI 버블의", "w")], l2=[("또 다른 주범", "pink")]),
        dict(kind="full", file="thumb_d.jpg", photo=land(*PH["a"], tag="d"), cy=.7, top=TOP, ts=72, bz=104, l1=[("오픈AI에 398조", "w")], l2=[("빚내서 걸었다", "pink")]),
    ]
TOPQ = "오라클 창업자 래리 엘리슨은"
def sets_q():   # 2026-12-14 대표: Just In Time식 질문형 3안 (A안과 함께 씀)
    return [
        dict(kind="full", file="thumb_q1.jpg", photo=land(*PH["b"], tag="q1"), cy=.7, top=TOPQ, ts=72, bz=104, l1=[("AI에 왜", "w")], l2=[("398조를 걸었나?", "pink")]),
        dict(kind="full", file="thumb_q2.jpg", photo=land(*PH["c"], tag="q2"), cy=.7, top=TOPQ, ts=72, bz=104, l1=[("빚 166조를 지고도", "w")], l2=[("왜 멈추지 않나?", "pink")]),
        dict(kind="full", file="thumb_q3.jpg", photo=land(*PH["q3"], tag="q3"), cy=.7, top=TOPQ, ts=72, bz=104, l1=[("82세에 왜 또", "w")], l2=[("전부를 걸었나?", "pink")]),
    ]
def sets_j():   # 2026-12-14 17:47 대표: Just In Time 썸네일 결(위험·숨은 의도·심판의 날)로 다시. 위 줄은 인물 소개, 큰 두 줄은 한마디
    TOPJ = "오라클 창업자 래리 엘리슨"
    return [
        dict(kind="full", file="thumb_j1.jpg", photo=land(*PH["b"], tag="j1"), cy=.7, top=TOPJ, ts=72, bz=104, l1=[("398조 베팅 무너지면", "w")], l2=[("삼성·하이닉스는?", "pink")]),
        dict(kind="full", file="thumb_j2.jpg", photo=land(*PH["q3"], tag="j2"), cy=.7, top=TOPJ, ts=72, bz=104, l1=[("398조 AI 버블", "w")], l2=[("진짜 주범은 이 남자", "pink")]),
        dict(kind="full", file="thumb_j3.jpg", photo=land("commons_ellison_4.jpg", 3040, 72, -1000, tag="j3"), cy=.7, top=TOPJ + "은", ts=72, bz=104, l1=[("AI에 왜", "w")], l2=[("398조를 걸었나?", "pink")]),
    ]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in sets() + sets_q() + sets_j(): T.render(t, os.path.join(o, t["file"]))
