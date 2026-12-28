"""엔화 전망 편 썸네일 3안 (2026-12-29) — 금값 전망 2027 틀(위 작은 줄 + 큰 두 줄, 흰색 + 핑크만, 내려가는 화살표).
사용: python3 scripts/youtube/long/drafts/L261229-yen_thumbs.py <out_dir>"""
import os, sys, importlib.util, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("g27", os.path.join(HERE, "L261228-gold-2027_thumbs.py")); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
SETS = [
    dict(file="thumb_a.jpg", photo="il_L261229y_th_yen_stack.png", shift=.34, top="19년 전 이 값, 14달 뒤 1,600원", l1=[("엔화 전망", "pink")], l2=[("100엔 817원", "w")], arrow=True),
    dict(file="thumb_b.jpg", photo="il_L261229y_th_hands2.png", shift=.34, top="100엔 950원에서 817원으로", l1=[("엔화 예금 ", "w"), ("11조원", "pink")], l2=[("지금 사도 될까?", "w")], arrow=True),
    dict(file="thumb_c.jpg", photo="il_L261229y_th_boj_dark.png", shift=.30, top="일본은 금리를 3번 올렸다", l1=[("엔화 ", "w"), ("817원", "pink")], l2=[("왜 안 오를까?", "w")]),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in SETS: G.render(t, os.path.join(o, t["file"]))
    shutil.copy(os.path.join(o, "thumb_a.jpg"), os.path.join(o, "thumb.jpg"))
