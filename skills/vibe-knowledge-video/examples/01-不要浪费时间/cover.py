# Covers in the v2 video style. Usage: cover.py out_dir
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANSB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def F(p, s): return ImageFont.truetype(p, int(s), index=2)
GOLD = (240, 186, 90); CREAM = (244, 237, 224); GRAY = (140, 150, 164); DIM = (52, 60, 74)
RED = (234, 106, 86); TEAL = (88, 200, 186); BGC = (12, 15, 21)

def bg(W, H):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    base = np.array(BGC, float); top = np.array([24, 31, 45], float)
    g = base + (top - base) * np.exp(-((y - 0.42) ** 2) / 0.1)[..., None] * np.exp(-(x ** 2) / 0.9)[..., None]
    r = np.sqrt(x ** 2 + ((y - 0.45) * 1.4) ** 2); g *= (1 - 0.5 * np.clip(r - 0.6, 0, 1))[..., None]
    g += np.random.default_rng(1).normal(0, 2.0, (H, W, 1))
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im); rng = np.random.default_rng(4)
    for _ in range(int(W * H / 14000)):
        xx, yy, rr = rng.random() * W, rng.random() * H, 0.8 + rng.random() * 2
        d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=GOLD + (int(60 + rng.random() * 90),))
    return im

def calendar(d, gd, x0, y0, cell, gap, cols, rows, est, actual):
    for i in range(cols * rows):
        c, r = i % cols, i // cols
        x = x0 + c * (cell + gap); y = y0 + r * (cell + gap)
        amt = max(0, min(1, actual - i))
        d.rounded_rectangle([x, y, x + cell, y + cell], int(cell * 0.16), fill=DIM + (150,))
        if amt > 0:
            col = TEAL if i < est else RED
            box = [x, y + cell * (1 - amt), x + cell, y + cell]
            d.rounded_rectangle(box, int(cell * 0.16), fill=col + (255,))
            if i >= est: gd.rounded_rectangle(box, int(cell * 0.16), fill=col + (255,))

def compose(W, H, layout):
    im = bg(W, H); main = Image.new("RGBA", (W, H), (0, 0, 0, 0)); glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(main); gd = ImageDraw.Draw(glow)
    def text(xy, s, f, c, anchor="mm", g=False, spacing=0):
        for dd in [d] + ([gd] if g else []):
            if spacing:
                ws = [dd.textlength(ch, font=f) for ch in s]; x = xy[0] - (sum(ws) + spacing * (len(s) - 1)) / 2
                for ch, w in zip(s, ws): dd.text((x, xy[1]), ch, font=f, fill=c + (255,), anchor="lm"); x += w + spacing
            else: dd.text(xy, s, font=f, fill=c + (255,), anchor=anchor)
    if layout == "portrait":  # 1080x1440
        text((W / 2, 110), "VIBE · 知识大赏", F(SANSB, 34), GOLD, spacing=12)
        text((W / 2, 300), "你不是拖延", F(SERIF, 150), CREAM)
        text((W / 2, 480), "是时间估错了", F(SERIF, 150), GOLD, g=True)
        cell, gap, cols, rows = 78, 12, 8, 7
        gx = W / 2 - (cols * cell + (cols - 1) * gap) / 2
        calendar(d, gd, gx, 700, cell, gap, cols, rows, 34, 55.5)
        text((W / 2 - 200, 640), "你估计 33.9 天", F(SANSB, 40), TEAL)
        text((W / 2 + 200, 640), "实际 55.5 天", F(SANSB, 40), RED, g=True)
        text((W / 2, 1365), "3 个不花钱、有研究撑腰的省时间办法", F(SANS, 38), GRAY)
    else:  # 1440x1080
        text((90, 130), "VIBE · 知识大赏", F(SANSB, 34), GOLD, anchor="lm")
        text((90, 360), "你不是拖延", F(SERIF, 120), CREAM, anchor="lm")
        text((90, 540), "是时间估错了", F(SERIF, 120), GOLD, anchor="lm", g=True)
        text((90, 720), "估计 33.9 天", F(SANSB, 52), TEAL, anchor="lm")
        text((90, 800), "实际 55.5 天", F(SANSB, 52), RED, anchor="lm", g=True)
        text((90, 950), "3 个不花钱、有研究撑腰的省时间办法", F(SANS, 36), GRAY, anchor="lm")
        cell, gap, cols, rows = 56, 9, 7, 8
        calendar(d, gd, 900, 285, cell, gap, cols, rows, 34, 55.5)
    gl = glow.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR)
    im = Image.alpha_composite(im, gl); im = Image.alpha_composite(im, gl); im = Image.alpha_composite(im, main)
    return im.convert("RGB")

out = sys.argv[1]
compose(1080, 1440, "portrait").save(f"{out}/封面-3x4-1080x1440.png")
compose(1440, 1080, "landscape").save(f"{out}/封面-4x3-1440x1080.png")
print("ok")
