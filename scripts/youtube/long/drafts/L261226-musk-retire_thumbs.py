"""일론 머스크 노후 자금 편 썸네일 3안 (2026-12-24) — 옵티머스 편 틀: 실제 방송 화면 한 장 + 위 작은 줄 + 큰 두 줄(흰색 + 핑크).
사용: python3 scripts/youtube/long/drafts/L261226-musk-retire_thumbs.py <out_dir>
인물 사진은 실제 방송 화면(Moonshots #220, 2026-01-06 공개 · 발언 구간 1:14:34 / 1:14:49)에서 잡았다.
글귀는 실제 발언("걱정 마세요 / 의미 없을 겁니다") 범위 안에서만 쓴다 — "모으지 마세요"는 실제 발언과 달라 쓰지 않는다(12/24 독립 검수).
"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("op", os.path.join(HERE, "L261208-optimus-hand_thumbs.py")); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
T.SETS = [   # 2026-12-26 09:16 대표 "썸네일 자극적으로, 타 영상 잘된 사례 참고" — 잘된 영상 공통: 큰 얼굴 + 숫자 든 짧은 경고 문구 + 위에 "누구의 경고" 한 줄.
    # 색은 채널 규칙대로 흑백 + 핑크만. 따옴표는 실제 발언에만(3~7년은 진행자의 말이라 따옴표 없이 쓴다).
    dict(kind="face", file="thumb_a.jpg", photo="mr_thumb_musk3.jpg", zoom=1.3, face=(.45, .36), fpos=.87, top="노후 걱정 말라던 일론 머스크", ts=68, bz=132, l1=[("3~7년은", "w")], l2=[("험난합니다", "pink")]),
    dict(kind="face", file="thumb_b.jpg", photo="mr_thumb_musk4.jpg", zoom=1.3, face=(.52, .33), fpos=.85, top="일론 머스크 실제 발언", ts=76, bz=132, l1=[("“사무직이 가장", "w")], l2=[("먼저 사라진다”", "pink")]),
    dict(kind="face", file="thumb_c.jpg", photo="mr_thumb_musk5.jpg", zoom=1.3, face=(.45, .36), fpos=.80, top="한국엔 절반만 전해졌다", ts=76, bz=132, l1=[("노후 자금,", "w")], l2=[("의미 없다더니", "pink")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in T.SETS: T.render(t, os.path.join(o, t["file"]))
