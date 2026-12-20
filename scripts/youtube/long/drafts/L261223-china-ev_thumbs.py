"""중국 전기차 편 썸네일 3안 (2026-12-20) — 옵티머스 편 틀: 사진 한 장 + 위 작은 줄(핑크 막대) + 큰 두 줄(흰색 + 핑크).
사용: python3 scripts/youtube/long/drafts/L261223-china-ev_thumbs.py <out_dir>
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [
    dict(kind="full", file="thumb_a.jpg", photo="cev_thumb_mx.png", cy=.62, zoom=1.25, cx=.42, top="화웨이가 만든 차 · 중국 판매", ts=92, bz=120, l1=[("이게 중국차?", "w")], l2=[("마이바흐보다 더 팔린다", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="commons_musk_8_wide.jpg", cy=.40, top="일론 머스크 “중국차가 다 부순다”", ts=92, bz=120, l1=[("2년 뒤,", "w")], l2=[("테슬라가 당했다", "pink")]),
    dict(kind="full", file="thumb_c.jpg", photo="cev_thumb_u8.png", cy=.4, top="관세를 내고도 21% 싸다", ts=92, bz=120, l1=[("물에 뜨고 5분 충전", "w")], l2=[("중국차, 여기까지 왔다", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
