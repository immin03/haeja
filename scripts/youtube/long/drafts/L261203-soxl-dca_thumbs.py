"""SOXL 적립 백테스트 편 썸네일 3안 (2026-12-01) — SOXL 시점 편(L261207-soxl-pov_thumbs.py render2) 틀 그대로
흑백 + 핑크, 왼쪽 큰 글씨 두 줄, 대제목 바로 위 핑크 세로선 배너. 사진은 이번 편 실사 생성 사진.
사용: python3 scripts/youtube/long/drafts/L261203-soxl-dca_thumbs.py <out_dir>
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("povthumbs", os.path.join(HERE, "L261207-soxl-pov_thumbs.py"))
pv = importlib.util.module_from_spec(sp); sp.loader.exec_module(pv)

SETS = [   # yt_plans P261203-soxl-dca 의 ab_sets 와 같은 약속
    dict(file="thumb_a.jpg", photo="il_L261203d_kitchen_phone.jpeg", face=(.5, .5), zoom=1.0, dark=.45, lit=1.25,
         top="16년을 18,975번 돌렸다", top_hi="16년", l1=[("SOXL ", "w"), ("-87%", "pink")], l2=[("지금 2배로 넣어도 될까?", "w")]),
    dict(file="thumb_b.jpg", photo="il_L261203d_calendar_desk.png", face=(.45, .5), zoom=1.0, dark=.45, lit=1.25,
         top="18,975번 돌려 본 결과", top_hi="18,975번", l1=[("SOXL 적립", "w")], l2=[("-80%", "pink"), ("에서만 통했다", "w")]),
    dict(file="thumb_c.jpg", photo="il_L261203d_window_night.png", face=(.5, .45), zoom=1.0, dark=.5, lit=1.3,
         top="더 넣은 계좌의 결과", top_hi="더 넣은 계좌", l1=[("3,000만 원이", "w")], l2=[("345만 원", "pink"), (" 됐을 때", "w")]),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: pv.render2(t, os.path.join(out, t["file"]))
