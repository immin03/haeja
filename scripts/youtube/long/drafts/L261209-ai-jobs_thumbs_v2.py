"""AI 일자리 편 썸네일 교체 (2026-12-09 21:40 대표 "원래 우리 스타일로, 자극적으로") — 앤트로픽·비트코인 편 대비형(contrast) 틀 그대로"""
import os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("ab", os.path.join(HERE, "L261204-ant-btc_thumbs.py")); ab = importlib.util.module_from_spec(sp); sp.loader.exec_module(ab)
C = dict(kind="contrast", cy=.40, shade=True, lshade=120, qmark=170, bottom=92, gap=4)
SETS = [
    dict(C, file="thumb_a.jpg", photo="aj_thumb_hinton.jpg", lines=[[("AI 대부", "pink", 156), ("의 경고", "w", 92, 8)], [("당신 월급이 사라진다", "w", 104)]]),
    dict(C, file="thumb_b.jpg", photo="aj_thumb_jensen.jpg", lines=[[("AI 투자 1경 원", "pink", 140)], [("당신 월급으로 갚는다", "w", 104)]]),
    dict(C, file="thumb_c.jpg", photo="aj_thumb_amodei.jpg", lines=[[("사무직", "pink", 156), (" 신입 절반이", "w", 92, 8)], [("5년 안에 사라진다", "w", 104)]]),
]
if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for t in SETS: ab.render(t, os.path.join(out, t["file"]))
