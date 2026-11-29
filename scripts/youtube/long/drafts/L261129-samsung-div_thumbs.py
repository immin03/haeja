"""삼성전자 30조 배당 편 썸네일 3안 (2026-11-29, SOXL 시점 편과 같은 틀 — 대제목 바로 위 핑크 세로선 배너)
규칙: 세 안 모두 회사 이름 표기 · 큰 글씨 2줄 · 배경 사진 3장 모두 다름 · 금방 바뀌는 현재 주가는 쓰지 않음
사용: python3 scripts/youtube/long/drafts/L261129-samsung-div_thumbs.py <out_dir>
"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("soxl_pov_thumbs", os.path.join(HERE, "L261207-soxl-pov_thumbs.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
SETS = [
    dict(file="thumb_a.jpg", photo="il_L261129s_pov_morning.jpeg", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2,
         top="삼성전자 1,000주 주주", top_hi="삼성전자", l1=[("배당 ", "w"), ("+389만", "pink")], l2=[("평가액 ", "w"), ("-5,250만", "pink")]),
    dict(file="thumb_b.jpg", photo="il_L261129s_boardroom.png", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2,
         top="삼성전자 배당 30조 원", top_hi="삼성전자", l1=[("최대 ", "w"), ("75조 원", "pink")], l2=[("더 남았다", "w")]),
    dict(file="thumb_c.jpg", photo="il_L261129s_trading_desk.png", face=(.5, .45), zoom=1.0, dark=.45, lit=1.2,
         top="삼성전자 주주 필수 시청", top_hi="삼성전자", l1=[("역대 최대 배당", "w")], l2=[("주가는 ", "w"), ("왜 내렸나", "pink")]),
]
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: m.render2(t, os.path.join(out, t["file"]))
