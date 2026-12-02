"""워렌 버핏 추모 편 썸네일 A·B·C (2026-12-02 대표: 추모 영상, 마지막 편지가 후킹)
스타일은 워시 편(full): 사진 + 핑크 막대 작은 줄 + 큰 흰 줄 + 큰 핑크 줄. 모든 안에 '워렌 버핏' 표기.
사용: python3 scripts/youtube/long/drafts/L261202-buffett_thumbs.py <out_dir>
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
sp = importlib.util.spec_from_file_location("wt", os.path.join(HERE, "L261205-warsh_thumbs.py")); wt = importlib.util.module_from_spec(sp); sp.loader.exec_module(wt)
SETS = [
    dict(kind="full", file="thumb_a.jpg", photo="wb_thumbsrc_a.jpg", cy=.5, top="96세로 별세 · 15일 전에 쓴 편지", l1=[("워렌 버핏", "w")], l2=[("마지막 편지", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="wb_thumbsrc_b.jpg", cy=.5, top="1,000만 원을 6,100억 원으로", l1=[("워렌 버핏 ", "w"), ("96년", "pink")], l2=[("그는 어떤 사람이었나", "w")]),
    dict(kind="full", file="thumb_c.jpg", photo="il_L261202b_letter_desk.png", cy=.45, top="워렌 버핏 1930~2026", l1=[("워렌 버핏이 남긴", "w")], l2=[("마지막 한마디", "pink")]),
]
_gf = wt.grade_full
def grade_full(t):   # 밝은 사진에서 작은 줄이 묻히지 않게 글씨 자리만 조금 더 어둡게
    from PIL import Image, ImageDraw
    g = _gf(t); L = Image.new("RGBA", g.size); d = ImageDraw.Draw(L); H = g.size[1]
    for y in range(H): d.line([0, y, g.size[0], y], fill=(0, 0, 0, int(140 * max(0, (y - H * .36) / (H * .30)) ** 1.1) if y < H * .66 else 140))
    g.alpha_composite(L); return g
wt.grade_full = grade_full

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: wt.render(t, os.path.join(out, t["file"]))
