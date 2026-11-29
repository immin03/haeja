"""일본·중국 배당 편 썸네일 3안 (2026-11-29, 삼성전자 배당 편과 같은 틀)
규칙: 큰 글씨 2줄 · 배경 사진 3장 모두 다름 · 금방 바뀌는 현재 주가는 쓰지 않음
사용: python3 scripts/youtube/long/drafts/L261129-jpcn-div_thumbs.py <out_dir>
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("soxl_pov_thumbs", os.path.join(HERE, "L261207-soxl-pov_thumbs.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
SETS = [
    dict(file="thumb_a.jpg", photo="il_L261129j_tokyo_towers.jpeg", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2,
         top="미쓰비시UFJ · MS&AD · 다이이치", top_hi="미쓰비시UFJ", l1=[("한국인은 모르는", "w")], l2=[("일본 ", "w"), ("S등급", "pink"), (" 배당주", "w")]),
    dict(file="thumb_b.jpg", photo="il_L261129s_older_hands.png", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2,
         top="미쓰비시UFJ에 5억 원을 넣었다면", top_hi="미쓰비시UFJ", l1=[("배당 월 ", "w"), ("167만", "pink")], l2=[("5년 뒤 ", "w"), ("510만", "pink")]),
    dict(file="thumb_c.jpg", photo="il_L261129j_bank_hall.png", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2,
         top="일본 배당주 · 미쓰비시UFJ", top_hi="일본 배당주", l1=[("681개 중 ", "w"), ("단 4개", "pink")], l2=[("한국은 ", "w"), ("0개", "pink")]),
]
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: m.render2(t, os.path.join(out, t["file"]))
