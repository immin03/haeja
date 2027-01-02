"""피터 린치 편 썸네일 3안 — 금값 전망 2027 최종 틀(핑크 칩 + 작은 윗줄 + 큰 두 줄, 흰색 + 핑크만, 세 안 같은 배치).
인물 사진은 2025-10-03 The Compound 인터뷰 화면(lib/th_L270103p_lynch.png, 배경의 협찬사 로고는 흐림 처리).
사용: python3 scripts/youtube/long/drafts/L270103-lynch_thumbs.py <out_dir>"""
import os, sys, importlib.util, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("g27", os.path.join(HERE, "L261228-gold-2027_thumbs.py")); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
CHIP = "투자의 전설"
PH = "th_L270103p_lynch.png"
SETS = [
    dict(file="thumb_a.jpg", g2=True, photo=PH, fx=.5, dim=.92, chip=CHIP, top="13년 연 29% 펀드", l1="피터 린치", l2="가입자는 덜 벌었다"),
    dict(file="thumb_b.jpg", g2=True, photo=PH, fx=.5, dim=.92, chip=CHIP, top="월가의 영웅", l1="피터 린치", l2="46세에 은퇴한 이유"),
    dict(file="thumb_c.jpg", g2=True, photo=PH, fx=.5, dim=.92, chip=CHIP, top="81세의 한마디", l1="피터 린치", l2="AI 주식 0주"),
]
if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for t in SETS: G.render(t, os.path.join(o, t["file"]))
    shutil.copy(os.path.join(o, "thumb_a.jpg"), os.path.join(o, "thumb.jpg"))
