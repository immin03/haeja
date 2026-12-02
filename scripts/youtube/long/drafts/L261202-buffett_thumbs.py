"""워렌 버핏 추모 편 썸네일 A·B·C (2026-12-02 대표: 추모 영상, 마지막 편지가 후킹)
스타일은 워시 편(full): 사진 + 핑크 막대 작은 줄 + 큰 흰 줄 + 큰 핑크 줄. 모든 안에 '워렌 버핏' 표기.
사용: python3 scripts/youtube/long/drafts/L261202-buffett_thumbs.py <out_dir>
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
sp = importlib.util.spec_from_file_location("wt", os.path.join(HERE, "L261205-warsh_thumbs.py")); wt = importlib.util.module_from_spec(sp); sp.loader.exec_module(wt)
SETS = [   # 2026-12-02 17:06 대표 "조금 더 자극적으로, 워렌 버핏 사진 잘 나오게, '워렌 버핏에 대한 모든 것', 출생·사망 연도 표기"
    dict(kind="full", file="thumb_a.jpg", photo="wb_thumbsrc_a.jpg", cy=.5, top="1930 ~ 2026", l1=[("워렌 버핏에 대한", "w")], l2=[("모든 것", "pink")]),
    dict(kind="full", file="thumb_b.jpg", photo="wb_thumbsrc_b.jpg", cy=.5, top="1930 ~ 2026 · 96세로 별세", l1=[("워렌 버핏이 남긴", "w")], l2=[("마지막 유언", "pink")]),
    dict(kind="full", file="thumb_c.jpg", photo="wb_thumbsrc_c.jpg", cy=.5, top="워렌 버핏 1930 ~ 2026", l1=[("200조 원 유산", "w")], l2=[("누구에게 가나", "pink")]),
]
def grade_full(t):   # 얼굴(오른쪽 위)은 밝게 두고 글씨 자리(왼쪽·아래)만 어둡게
    from PIL import Image, ImageDraw
    import os
    g = Image.open(os.path.join(wt.LIB, t["photo"])).convert("RGBA"); L = Image.new("RGBA", g.size); d = ImageDraw.Draw(L); H = g.size[1]
    for y in range(H): d.line([0, y, g.size[0], y], fill=(0, 0, 0, int(200 * max(0, (y - H * .60) / (H * .40)) ** 1.2)))
    g.alpha_composite(L); return g
wt.grade_full = grade_full

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(out, exist_ok=True)
    for t in SETS: wt.render(t, os.path.join(out, t["file"]))
