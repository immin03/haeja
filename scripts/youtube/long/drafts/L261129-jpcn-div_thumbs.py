"""일본·중국 배당 편 썸네일 3안 (2026-11-29, 삼성전자 배당 편과 같은 틀)
규칙: 큰 글씨 2줄 · 배경 사진 3장 모두 다름 · 금방 바뀌는 현재 주가는 쓰지 않음
사용: python3 scripts/youtube/long/drafts/L261129-jpcn-div_thumbs.py <out_dir>
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("soxl_pov_thumbs", os.path.join(HERE, "L261207-soxl-pov_thumbs.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
SETS = [
    # 2026-11-29 19:34 대표: A 그대로, B는 '5억 넣고 5년 후 월배당 510만원', C는 A 틀을 변형
    # 2026-11-29 19:36 대표: C도 '일본 S등급 배당주', 소제목 약간 크게(66→76)
    # 2026-11-29 17:06 대표: 썸네일에서 회사 이름을 공개하지 않는다 (배당 영상 조회수 상위 20개 벤치마킹: 종목명 없이 결과 금액·호기심 문구 2줄)
    dict(file="thumb_a.jpg", photo="il_L261129j_tokyo_towers.jpeg", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2, top_fz=76, top_w=.74,
         top="681개 회사 중 단 3개", top_hi="단 3개", l1=[("한국인은 모르는", "w")], l2=[("일본 ", "w"), ("S등급", "pink"), (" 배당주", "w")]),
    dict(file="thumb_b.jpg", photo="il_L261129s_older_hands.png", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2, top_fz=76, top_w=.74,
         top="한국인은 모르는 일본 배당주", top_hi="일본 배당주", l1=[("5억 넣고 5년 후", "w")], l2=[("월배당 ", "w"), ("510만원", "pink")]),
    dict(file="thumb_c.jpg", photo="il_L261129j_bank_hall.png", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2, top_fz=76, top_w=.74,
         top="한국 0개 · 미국 0개", top_hi="0개", l1=[("한국인은 모르는", "w")], l2=[("일본 ", "w"), ("S등급", "pink"), (" 배당주", "w")]),
]
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: m.render2(t, os.path.join(out, t["file"]))
