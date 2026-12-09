"""다이아몬드 편 썸네일 3안 (2026-12-10 08:43 대표 "희소성이란 어떻게 작동하는가 큰 질문 + 무너지는 다이아몬드 사진 + 부제 다이아몬드의 몰락")
틀: 배당·금리 편과 같은 기본 틀(흑백 실사 + 핑크 세로 막대 머리글 + 큰 2줄). 배경 3장 모두 다름.
사용: python3 scripts/youtube/long/drafts/L261212-diamond_thumbs.py <out_dir>
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("ab", os.path.join(HERE, "L261204-ant-btc_thumbs.py")); ab = importlib.util.module_from_spec(sp); sp.loader.exec_module(ab)
C = dict(zoom=1.0, fpos=.68, z=104)   # 세 안 글씨 크기 같게
SETS = [
    dict(C, file="thumb_a.jpg", photo="il_L261212d_th_shatter.png", face=(.72, .32),
         top="다이아몬드의 몰락", l1=[("희소성", "pink"), ("은", "w")], l2=[("어떻게 작동하는가", "w")]),
    dict(C, file="thumb_b.jpg", photo="il_L261212d_th_avalanche.png", face=(.70, .45),
         top="다이아몬드의 몰락", l1=[("희소성이 사라지면", "w")], l2=[("값", "pink"), ("도 사라진다", "w")]),
    dict(C, file="thumb_c.jpg", photo="il_L261212d_th_ring.png", face=(.55, .62),
         top="영원하다던 다이아몬드", l1=[("서랍 속 반지", "w")], l2=[("왜 ", "w"), ("헐값", "pink"), ("이 됐나", "w")]),
]
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: ab.render(t, os.path.join(out, t["file"]))
