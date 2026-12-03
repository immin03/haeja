"""SOXL 적립 백테스트 편 썸네일 3안 (2026-12-01) — SOXL 시점 편(L261207-soxl-pov_thumbs.py render2) 틀 그대로
흑백 + 핑크, 왼쪽 큰 글씨 두 줄, 대제목 바로 위 핑크 세로선 배너. 사진은 이번 편 실사 생성 사진.
사용: python3 scripts/youtube/long/drafts/L261203-soxl-dca_thumbs.py <out_dir>
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("povthumbs", os.path.join(HERE, "L261207-soxl-pov_thumbs.py"))
pv = importlib.util.module_from_spec(sp); sp.loader.exec_module(pv)

SETS = [   # 2026-12-03 11:06 대표 "1·2번(물타기 1위 시나리오 / 수익률 극대화 시나리오) 느낌 괜찮아, 여기서 글자 더 크게" + "SOXL 4편 넣어야" + "조그마한 글씨는 절대 안 돼" → 배너도 크게(84), 큰 두 줄은 화면 폭 86%까지
    dict(file="thumb_a.jpg", photo="il_L261203d_kitchen_phone.jpeg", face=(.5, .5), zoom=1.0, dark=.5, lit=1.25, maxw=.78, z0=180, top_fz=72, top_w=.72,
         top="4편 · 투자 시나리오 18,975번", top_hi="4편", l1=[("SOXL 물타기", "w")], l2=[("1위", "pink"), (" 시나리오", "w")]),
    dict(file="thumb_b.jpg", photo="il_L261203d_calendar_desk.png", face=(.45, .5), zoom=1.0, dark=.5, lit=1.25, maxw=.78, z0=180, top_fz=72, top_w=.72,
         top="4편 · 18,975번 돌려 봤다", top_hi="4편", l1=[("SOXL 수익률", "w")], l2=[("극대화", "pink"), (" 시나리오", "w")]),
    dict(file="thumb_c.jpg", photo="il_L261203d_window_night.png", face=(.5, .45), zoom=1.0, dark=.55, lit=1.3, maxw=.78, z0=180, top_fz=72, top_w=.72,
         top="4편 · 물타기 시나리오", top_hi="4편", l1=[("SOXL ", "w"), ("18,975번", "pink")], l2=[("1위 시나리오는?", "w")]),   # 11:07 대표 "SOXL 시나리오 18975번, 1위 시나리오는? 이렇게 써야지"
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: pv.render2(t, os.path.join(out, t["file"]))
