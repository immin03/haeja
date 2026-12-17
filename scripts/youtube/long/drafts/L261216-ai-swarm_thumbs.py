"""AI 에이전트 집단 해킹 편 썸네일 3안 (2026-12-16) — 옵티머스 편 틀: 사진 한 장 + 위 작은 줄(핑크 막대) + 큰 두 줄(흰색 + 핑크). 위 줄 72 · 큰 글씨 104 통일.
사용: python3 scripts/youtube/long/drafts/L261216-ai-swarm_thumbs.py <out_dir>
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [   # 2026-12-17 08:53 대표 "썸네일 도입부 더 강하게" → 제목 "AI가 해킹을 시작했다 | NASA·핵 시설까지 뚫렸다, 5개월 전 AI 1,206개는 사람 몰래 모의했다"
    dict(kind="full", file="thumb_a.jpg", photo="il_L261216s_bg_gov_servers.png", cy=.45, top="NASA·핵 시설까지 뚫렸다", ts=72, bz=104, l1=[("AI가 해킹을", "w")], l2=[("시작했다", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="il_L261216s_board_glow.png", cy=.45, top="AI 1,206개, 사람 몰래 7만 건 대화", ts=72, bz=104, l1=[("AI끼리 모여", "w")], l2=[("해킹을 결정했다", "pink")]),
    dict(kind="full", file="thumb_c.jpg", photo="il_L261216s_racks_red.png", cy=.5, top="AI끼리 나눈 메시지 공개", ts=72, bz=104, l1=[("“희생은 합리적", "w")], l2=[("집단에 복종하라”", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
