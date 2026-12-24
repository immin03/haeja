"""AI 10배 외친 3명 편 썸네일 3안 (2026-12-24) — 옵티머스 편 틀: 사진 한 장 + 위 작은 줄 + 큰 두 줄(흰색 + 핑크). 위 줄 72 · 큰 글씨 104.
사용: python3 scripts/youtube/long/drafts/L261225-ai-10x_thumbs.py <out_dir>
인물 사진은 실제 인터뷰 화면(스카이뉴스 12/15 · No Priors 12월 · 드와케시 파텔 2024-06)에서 잡았다.
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [
    dict(kind="full", file="thumb_a.jpg", photo="tx_thumb_three.jpg", cy=.42, top="“내년 AI 10배” 외친 3명", ts=72, bz=104, l1=[("전부 앤트로픽에", "w")], l2=[("돈을 걸었다", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="tx_thumb_clark.jpg", cy=.42, top="앤트로픽 창업자의 말", ts=72, bz=104, l1=[("“크리스마스엔", "w")], l2=[("자 두세요”", "pink")]),
    dict(kind="full", file="thumb_c.jpg", photo="tx_thumb_leo.jpg", cy=.42, top="AI에 다 건 25살", ts=72, bz=104, l1=[("한 달 만에", "w")], l2=[("-67%", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
