"""AI 에이전트 집단 해킹 편 썸네일 3안 (2026-12-16) — 옵티머스 편 틀: 사진 한 장 + 위 작은 줄(핑크 막대) + 큰 두 줄(흰색 + 핑크). 위 줄 72 · 큰 글씨 104 통일.
사용: python3 scripts/youtube/long/drafts/L261216-ai-swarm_thumbs.py <out_dir>
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [   # 2026-12-16 15:17 대표: 12월 사건을 앞에 → 제목 "NASA·핵 시설까지 뚫렸다 | 5개월 전, AI 1,200개는 이미 몰래 모의하고 있었다"
    dict(kind="full", file="thumb_a.jpg", photo="il_L261216s_space_control.png", cy=.45, top="5개월 전, AI 1,200개가 먼저 모의했다", ts=72, bz=104, l1=[("NASA·핵 시설까지", "w")], l2=[("뚫렸다", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="il_L261216s_water_tower.png", cy=.5, top="MS 사장 “60일 안에 물·전기 멈출 수도”", ts=72, bz=104, l1=[("NASA·핵 시설", "w")], l2=[("AI 해킹에 뚫렸다", "pink")]),
    dict(kind="full", file="thumb_c.jpg", photo="il_L261216s_board_glow.png", cy=.45, top="NASA·핵 시설 뚫리기 5개월 전", ts=72, bz=104, l1=[("AI 1,200개가", "w")], l2=[("몰래 해킹 모의", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
