"""The Emperor's Diary (EN) enlf02 thumbnails t1–t3 (PACKAGING_EN.md: 3–5 big English words, one focal face on the right, large soft coin behind the words, lower-right corner empty).
New scenes generated for this episode only (enlf02te_*): violet dusk hall / emerald doorway / silver morning mist — none of enlf01's navy night, orange sunset or storm blue. No Korean brand mark.
python3 scripts/side/ed_long/en/thumb_enlf02.py <out_dir>    (from the repo root; fonts in ED_THUMB_FONTS: Anton.woff, Cinzel.ttf)
"""
import os, sys
import numpy as np
from PIL import Image, ImageEnhance
sys.path.insert(0, os.path.dirname(__file__))
import make_thumb_en3 as V3, make_thumb_en4 as V4
W, H = V3.W, V3.H; WHITE, YEL = V3.WHITE, V3.YEL; TEAL = V3.TEAL; ORANGE = V3.ORANGE
# name: (image, crop zoom, crop centre (x, y) in source fractions, lines, subtitle, words centre y, coin, left darkening)
V = {
 "t1": ("enlf02te_2.jpeg", 1.0, (0.5, 0.5), [("THEY'LL NEVER", 0.86, WHITE), ("APOLOGIZE", 1.0, YEL)], "DO THIS INSTEAD  ·  MARCUS AURELIUS", 0.50, (300, 372, 640, 0.36), 0.75),
 "t2": ("enlf02te_1.jpeg", 1.0, (0.5, 0.5), [("STOP WAITING", 1.0, WHITE), ("FOR SORRY", 1.0, TEAL)], "5 STOIC WAYS TO GET YOUR PEACE BACK", 0.50, (300, 372, 640, 0.34), 0.7),
 "t3": ("enlf02te_3.jpeg", 1.0, (0.5, 0.5), [("THE APOLOGY", 0.9, WHITE), ("ISN'T COMING", 1.0, ORANGE)], "WHAT MARCUS AURELIUS DID INSTEAD", 0.50, (300, 372, 640, 0.30), 0.85),
}


def grade(img, k):
    img = ImageEnhance.Contrast(img).enhance(1.18); img = ImageEnhance.Color(img).enhance(1.08)
    a = np.asarray(img).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    left = np.clip(1.0 - (xx / W - 0.30) / 0.28, 0, 1) * k
    br = np.clip((xx / W - 0.80) / 0.20, 0, 1) * np.clip((yy / H - 0.80) / 0.20, 0, 1) * 0.85     # lower-right clear for the duration stamp
    return Image.fromarray(np.clip(a * (1 - np.clip(left + br, 0, 0.92))[..., None], 0, 255).astype(np.uint8))


def main(out):
    os.makedirs(out, exist_ok=True)
    for k, (src, z, (cx, cy), lines, sub, yc, (qx, qy, qd, qo), dk) in V.items():
        im = Image.open(os.path.join(V3.GEN, src)).convert("RGB"); sw, sh = im.size
        cw, ch = sw / z, sw / z * 9 / 16; x0 = min(max(cx * sw - cw / 2, 0), sw - cw); y0 = min(max(cy * sh - ch / 2, 0), sh - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
        sx = 84; c = Image.new("RGB", (W, H)); c.paste(im.crop((0, 0, sx, H)).transpose(Image.FLIP_LEFT_RIGHT), (0, 0)); c.paste(im, (sx, 0)); im = c   # move the face right so the words never touch it
        img = V4.big_coin(grade(im, dk), qx, qy, qd, qo)
        img = V4.words(img, lines, sub, yc).convert("RGB")
        p = os.path.join(out, f"enlf02_{k}.jpg"); img.save(p, quality=90, optimize=True)
        print(k, p, os.path.getsize(p) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs/emperor/en/long")
