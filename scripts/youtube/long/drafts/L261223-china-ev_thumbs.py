"""중국 전기차 편 썸네일 3안 (2026-12-20) — 옵티머스 편 틀: 사진 한 장 + 위 작은 줄(핑크 막대) + 큰 두 줄(흰색 + 핑크).
사용: python3 scripts/youtube/long/drafts/L261223-china-ev_thumbs.py <out_dir>
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [   # 2026-12-21 대표: 투자 채널이니 '왜 워렌 버핏은 테슬라가 아닌 BYD를 택했나' 각도로
    dict(kind="full", file="thumb_a.jpg", photo="cev2_thumb_buffett.png", cy=.0, top="BYD로 30배 수익", ts=92, bz=120, l1=[("워렌 버핏은 왜", "w")], l2=[("테슬라 대신 BYD였나", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="cev_thumb_mx.png", cy=.62, zoom=1.25, cx=.42, top="관세를 내고도 21% 싸다", ts=92, bz=120, l1=[("무서운 중국차,", "w")], l2=[("세상을 지배하고 있다", "pink")]),
    dict(kind="full", file="thumb_c.jpg", photo="cev2_thumb_munger.png", cy=.0, top="찰리 멍거 · 2023년 2월", ts=92, bz=120, l1=[("“BYD가 테슬라보다", "w")], l2=[("한참 앞서 있다”", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
