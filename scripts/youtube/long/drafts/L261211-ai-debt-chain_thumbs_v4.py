"""AI 빚 사슬 편 썸네일 v4 (2026-12-12 11:57 대표 "우리 쓰던 틀 비슷하게, 디자인은 최소한으로")
옵티머스 편 틀(L261208-optimus-hand_thumbs.py) 그대로: 사진 한 장 + 위 작은 줄(핑크 막대) + 큰 두 줄(흰색 + 핑크). 위 줄 92 · 큰 글씨 120 통일.
사용: python3 scripts/youtube/long/drafts/L261211-ai-debt-chain_thumbs_v4.py <out_dir>
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
from PIL import Image
def land(n, h=900, x=680, y=-60):   # 세로 사진을 가로 판(1280x720)에 얼굴이 오른쪽에 오도록 놓는다
    src = Image.open(os.path.join(T.LIB, n)).convert("RGB"); k = h / src.height; src = src.resize((int(src.width * k), h), Image.LANCZOS)
    bg = Image.new("RGB", (1280, 720), (12, 12, 14)); bg.paste(src, (x, y)); out = "/tmp/_land_" + n; bg.save(out, quality=95); return out
T.SETS = [
    dict(kind="face", file="thumb_a.jpg", photo=land("commons_musk_8.jpg"), zoom=1.0, face=(.72, .38), fpos=.72, top="일론 머스크 · 12월 10일", ts=92, bz=120, l1=[("“부채 위기", "w")], l2=[("이미 왔다”", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="il_L261211d_site_halted.png", cy=.45, top="AI발 2,500조 빚폭탄", ts=92, bz=120, l1=[("39조 공사가", "w")], l2=[("멈췄다", "pink")]),
    dict(kind="full", file="thumb_c.jpg", photo="il_L261211d_chain_crack.png", cy=.5, top="엔비디아도 보증을 미뤘다", ts=92, bz=120, l1=[("AI 빚의 사슬", "w")], l2=[("끊어지나", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
