"""코스피 경고 편 썸네일 A·B·C (2026-12-02 11:32 대표: 최근 썸네일 스타일로, 자극적으로, 증안펀드 하나 넣고, 썸네일만 보고 무슨 말인지 알게)
스타일은 워시 편(full): 밝은 사진 + 핑크 막대 작은 줄 + 큰 흰 줄 + 큰 핑크 줄, 글씨 120 고정
사용: python3 scripts/youtube/long/drafts/L261202-kospi-dec_thumbs.py <out_dir>
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
sp = importlib.util.spec_from_file_location("wt", os.path.join(HERE, "L261205-warsh_thumbs.py")); wt = importlib.util.module_from_spec(sp); sp.loader.exec_module(wt)
SETS = [   # 15:14 대표: A 큰 줄 "12월 코스피 전망", B·C 큰 줄 전체 핑크   # 2026-12-02 13:16 대표 "코스피 반등의 함정 / 지금 봐야 할 4가지 이런 식으로 3개"
    dict(kind="full", file="thumb_a.jpg", photo="il_L261202k_thumb_trap.jpeg", cy=.40, top="5일 만에 16% 반등, 그 안의 함정", l1=[("12월 ", "w"), ("코스피 전망", "pink")], l2=[("지금 봐야 할 4가지", "w")]),
    dict(kind="full", file="thumb_b.jpg", photo="il_L261202k_thumb_ice.jpeg", cy=.40, top="증안펀드 10조의 실체", l1=[("외국인만 웃는 코스피", "pink")], l2=[("지금 봐야 할 4가지", "w")]),
    dict(kind="full", file="thumb_c.jpg", photo="il_L261202k_hourglass.png", cy=.45, top="지난 급락 때 외국인 10조 매도", l1=[("개미가 떠안는 코스피", "pink")], l2=[("지금 봐야 할 4가지", "w")]),   # 13:19 대표 "3번째도 1,2랑 비슷하게"
]
_gf = wt.grade_full
def grade_full(t):   # 밝은 사진이라 작은 줄이 묻힌다 → 글씨 자리(아래 55%)만 조금 더 어둡게
    from PIL import Image, ImageDraw
    g = _gf(t); L = Image.new("RGBA", g.size); d = ImageDraw.Draw(L); H = g.size[1]
    for y in range(H): d.line([0, y, g.size[0], y], fill=(0, 0, 0, int(150 * max(0, (y - H * .38) / (H * .30)) ** 1.1) if y < H * .68 else 150))
    g.alpha_composite(L); return g
wt.grade_full = grade_full

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: wt.render(t, os.path.join(out, t["file"]))
