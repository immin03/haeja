"""일론 머스크 노후 자금 편 썸네일 3안 (2026-12-24) — 옵티머스 편 틀: 실제 방송 화면 한 장 + 위 작은 줄 + 큰 두 줄(흰색 + 핑크).
사용: python3 scripts/youtube/long/drafts/L261226-musk-retire_thumbs.py <out_dir>
인물 사진은 실제 방송 화면(Moonshots #220, 2026-01-06 공개 · 발언 구간 1:14:34 / 1:14:49)에서 잡았다.
글귀는 실제 발언("걱정 마세요 / 의미 없을 겁니다") 범위 안에서만 쓴다 — "모으지 마세요"는 실제 발언과 달라 쓰지 않는다(12/24 독립 검수).
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [
    dict(kind="face", file="thumb_a.jpg", photo="mr_thumb_musk.jpg", zoom=1.12, face=(.46, .30), fpos=.83, top="일론 머스크의 말", ts=72, bz=104, l1=[("“노후 자금,", "w")], l2=[("의미 없습니다”", "pink")]),
    dict(kind="face", file="thumb_b.jpg", photo="mr_thumb_musk2.jpg", zoom=1.12, face=(.45, .30), fpos=.83, top="세계 1위 부자의 말", ts=72, bz=104, l1=[("“은퇴 저축,", "w")], l2=[("걱정 마세요”", "pink")]),
    dict(kind="face", file="thumb_c.jpg", photo="mr_thumb_musk.jpg", zoom=1.12, face=(.46, .30), fpos=.83, top="일론 머스크의 노후 조언", ts=72, bz=104, l1=[("그 말,", "w")], l2=[("믿어도 될까?", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
