"""엔화 전망 편 썸네일 3안 (2026-12-31 개편) — 금값 전망 2027 최종 틀(대표 12/30 확정: 핑크 칩 + 작은 윗줄 + 큰 두 줄, 흰색 + 핑크만, 세 안 같은 배치).
사용: python3 scripts/youtube/long/drafts/L261229-yen_thumbs.py <out_dir>"""
import os, sys, importlib.util, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("g27", os.path.join(HERE, "L261228-gold-2027_thumbs.py")); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
CHIP = "19년 만의 최저"
SETS = [
    dict(file="thumb_a.jpg", g2=True, photo="il_L261229y_th_yen_stack.png", fx=.6, dim=.8, chip=CHIP, top="100엔 816원", l1="2027년 엔화 전망", l2="지금 사야 하나?"),
    dict(file="thumb_b.jpg", g2=True, photo="il_L261229y_th_hands2.png", fx=.6, dim=.8, chip=CHIP, top="19년 전 이 값, 14개월 뒤 1,600원", l1="2027년 엔화 전망", l2="이번에도 오를까?"),
    dict(file="thumb_c.jpg", g2=True, photo="il_L261229y_th_boj_dark.png", fx=.6, dim=.95, chip=CHIP, top="엔화 예금 11조원", l1="2027년 엔화 전망", l2="왜 안 오를까?"),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in SETS: G.render(t, os.path.join(o, t["file"]))
    shutil.copy(os.path.join(o, "thumb_a.jpg"), os.path.join(o, "thumb.jpg"))
