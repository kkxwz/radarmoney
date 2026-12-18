# v2 renderer: no narration, text-driven, timed to a beat grid (1.0628 s/beat from 0.092 s,
# the grid gnipbao/vibe-zhishi publishes for 《We Never (Remix)》). Usage: render2.py out.mp4 [preview seconds...]
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from multiprocessing import Pool

W, H, FPS = 1080, 1920, 30
B0, BEAT = 0.092, 1.0628
def bt(b): return B0 + b * BEAT
END_B = 58
DUR = bt(END_B) + 0.6

SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SANS = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SANSB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
_fc = {}
def F(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size), index=2)
    return _fc[k]

GOLD = (240, 186, 90); CREAM = (244, 237, 224); GRAY = (140, 150, 164); DIM = (52, 60, 74)
RED = (234, 106, 86); TEAL = (88, 200, 186); BGC = (12, 15, 21)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def p(t, b, beats=0.6): return ease((t - bt(b)) / (beats * BEAT))
def pin(t, b0, b1, fade=0.35):
    return clamp((t - bt(b0)) / (fade * BEAT)) * clamp((bt(b1) - t) / (fade * BEAT))
def lerp(a, b, x): return a + (b - a) * x

class Canvas:
    """Main RGBA layer plus a glow layer; alpha handled via fill alpha."""
    def __init__(self):
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.img)
        self.gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.gd = ImageDraw.Draw(self.gl)
    def col(self, c, a): return (c[0], c[1], c[2], int(255 * clamp(a)))
    def text(self, xy, s, font, c, a, anchor="mm", glow=False, spacing=0):
        if a <= 0.01 or not s: return
        targets = [self.d] + ([self.gd] if glow else [])
        if spacing:
            ws = [self.d.textlength(ch, font=font) for ch in s]
            x = xy[0] - (sum(ws) + spacing * (len(s) - 1)) / 2
            for ch, w in zip(s, ws):
                for dd in targets: dd.text((x, xy[1]), ch, font=font, fill=self.col(c, a), anchor="lm")
                x += w + spacing
            return
        for dd in targets: dd.text(xy, s, font=font, fill=self.col(c, a), anchor=anchor)
    def shape(self, kind, box, c, a, glow=False, **kw):
        if a <= 0.01: return
        for dd in [self.d] + ([self.gd] if glow else []):
            if "outline" in kw: kw2 = dict(kw); kw2["outline"] = self.col(kw["outline"], a); getattr(dd, kind)(box, **kw2)
            else: getattr(dd, kind)(box, fill=self.col(c, a), **kw)

_glyph = {}
def glyph(ch, size, c):
    k = (ch, size, c)
    if k not in _glyph:
        f = F(SANSB, size); w = int(f.getlength("0" if ch.isdigit() else ch) + 2); h = int(size * 1.25)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((w / 2, h / 2), ch, font=f, fill=c + (255,), anchor="mm")
        _glyph[k] = im
    return _glyph[k]

def odometer(cv, cx, cy, value, decimals, size, c, a, suffix="", glow=True):
    """Rolling-digit counter: each place rolls into the next digit like a mechanical counter."""
    if a <= 0.01: return
    n = value * 10 ** decimals
    total_digits = max(len(str(int(abs(value)))), 1) + decimals
    g0 = glyph("0", size, c); gw, gh = g0.size
    places = list(range(total_digits - 1, -1, -1))
    items = []
    digs = [int(n // 10 ** k) % 10 for k in range(total_digits)]
    rolls = [n - math.floor(n)]
    for k in range(1, total_digits): rolls.append(rolls[k - 1] if digs[k - 1] == 9 else 0.0)
    for k in places:
        items.append(("d", digs[k], rolls[k]))
        if decimals and k == decimals: items.append(("s", ".", 0))
    gdot = glyph(".", size, c)
    widths = [gw if it[0] == "d" else gdot.size[0] for it in items]
    sw = cv.d.textlength(suffix, font=F(SANSB, int(size * 0.45))) if suffix else 0
    x = cx - (sum(widths) + sw + (12 if suffix else 0)) / 2
    for it, w in zip(items, widths):
        if it[0] == "d":
            d1, fr = it[1], it[2]
            a1 = glyph(str(d1), size, c); a2 = glyph(str((d1 + 1) % 10), size, c)
            strip = Image.new("RGBA", (gw, gh * 2), (0, 0, 0, 0)); strip.paste(a1, (0, 0)); strip.paste(a2, (0, gh))
            off = int(eio(fr) * gh); win = strip.crop((0, off, gw, off + gh))
            if a < 1: win.putalpha(win.getchannel("A").point(lambda v: int(v * a)))
            cv.img.alpha_composite(win, (int(x), int(cy - gh / 2)))
            if glow: cv.gl.alpha_composite(win, (int(x), int(cy - gh / 2)))
        else:
            win = gdot.copy()
            if a < 1: win.putalpha(win.getchannel("A").point(lambda v: int(v * a)))
            cv.img.alpha_composite(win, (int(x), int(cy - gh / 2)))
            if glow: cv.gl.alpha_composite(win, (int(x), int(cy - gh / 2)))
        x += w
    if suffix: cv.text((x + 12, cy + size * 0.18), suffix, F(SANSB, int(size * 0.45)), c, a, anchor="lm")

# ---------------- background ----------------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    base = np.array(BGC, float); top = np.array([22, 28, 40], float)
    g = base + (top - base) * np.exp(-((y - 0.38) ** 2) / 0.08)[..., None] * np.exp(-(x ** 2) / 0.9)[..., None]
    r = np.sqrt(x ** 2 + ((y - 0.45) * 1.5) ** 2); g *= (1 - 0.5 * np.clip(r - 0.55, 0, 1))[..., None]
    g += np.random.default_rng(1).normal(0, 2.0, (H, W, 1))
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")
BG = None
rngp = np.random.default_rng(5)
STARS = [(rngp.random() * W, rngp.random() * H, 0.8 + rngp.random() * 2.2, 4 + rngp.random() * 14, rngp.random() * 6.28) for _ in range(90)]
GRID_LINES = 14

def draw_bg_motion(cv, t, intro):
    # perspective-ish drifting grid at the bottom, very faint
    a = 0.10 * intro
    for i in range(GRID_LINES):
        yy = 1350 + ((i * 50 + t * 25) % 700) * 1.0
        cv.shape("line", [(0, yy), (W, yy)], DIM, a * (yy - 1350) / 700, width=1)
    for (x, y, r, sp, ph) in STARS:
        yy = (y - t * sp) % H; xx = x + 14 * math.sin(t * 0.35 + ph)
        al = (0.25 + 0.25 * math.sin(t * 1.3 + ph)) * intro
        cv.shape("ellipse", [xx - r, yy - r, xx + r, yy + r], GOLD, al * 0.6, glow=r > 2.2)

# ---------------- reusable pieces ----------------
def header(cv, t):
    a = p(t, 0.8, 1.2) * clamp((bt(END_B - 1.2) - t) / BEAT)
    cv.text((W / 2, 150), "VIBE · 知识大赏", F(SANSB, 30), GOLD, a, spacing=12)
    cv.text((W / 2, 204), "高性价比人生指南 · 不要浪费时间", F(SANS, 28), GRAY, a * 0.9)

def caption(cv, t, b0, b1, s, y=1560, size=46, c=CREAM):
    a = pin(t, b0, b1, 0.3)
    dy = (1 - p(t, b0, 0.4)) * 18
    cv.text((W / 2, y + dy), s, F(SANSB, size), c, a)

def source(cv, t, b0, b1, s):
    cv.text((W / 2, 1760), "出处　" + s, F(SANS, 26), GRAY, pin(t, b0, b1, 0.5) * 0.9)

def section_title(cv, t, b0, b1, num, title):
    a = pin(t, b0, b1, 0.4)
    k = p(t, b0, 0.8) - 1.5 * (1 - clamp((bt(b1) - t) / (0.4 * BEAT)))
    cv.text((W / 2, 330 + (1 - k) * 40), num, F(SERIF, 120), GOLD, a, glow=True)
    cv.text((W / 2, 455 + (1 - k) * 30), title, F(SERIF, 54), CREAM, a)
    w = 150 * p(t, b0 + 0.3, 0.8)
    cv.shape("line", [(W / 2 - w, 515), (W / 2 + w, 515)], GOLD, a, width=3)

def clock(cv, cx, cy, r, t, a, speed):
    if a <= 0.01: return
    cv.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], None, a, glow=True, outline=GOLD, width=6)
    for i in range(60):
        ang = i * math.pi / 30; big = i % 5 == 0
        r1 = r * (0.80 if big else 0.88)
        cv.shape("line", [(cx + r1 * math.sin(ang), cy - r1 * math.cos(ang)), (cx + r * 0.93 * math.sin(ang), cy - r * 0.93 * math.cos(ang))], GRAY, a * (1 if big else 0.5), width=4 if big else 2)
    am = speed; ah = speed / 12
    cv.shape("line", [(cx, cy), (cx + r * 0.76 * math.sin(am), cy - r * 0.76 * math.cos(am))], CREAM, a, width=7)
    cv.shape("line", [(cx, cy), (cx + r * 0.5 * math.sin(ah), cy - r * 0.5 * math.cos(ah))], GOLD, a, glow=True, width=12)
    cv.shape("ellipse", [cx - 13, cy - 13, cx + 13, cy + 13], GOLD, a)

# ---------------- scenes ----------------
def s_hook(cv, t):
    # beats 0..7
    a = pin(t, 0.3, 7.5, 0.6)
    spin = 0.4 * t + 9 * eio((t - bt(0.3)) / (2.5 * BEAT)) - 9 * eio((t - bt(3)) / (2 * BEAT)) * 0.4
    clock(cv, W / 2, 700, 230 * (0.8 + 0.2 * p(t, 0.3, 1.5)), t, a * p(t, 0.3, 1.2), spin * 2.2)
    a1 = pin(t, 1.0, 7.5, 0.6)
    cv.text((W / 2, 1060 + (1 - p(t, 1.0, 0.5)) * 30), "你总觉得自己在拖延？", F(SERIF, 80), CREAM, a1)
    a2 = pin(t, 3.0, 7.5, 0.6)
    s = 1 + 0.35 * (1 - back((t - bt(3.0)) / (0.5 * BEAT)))
    cv.text((W / 2, 1200), "也许只是时间估错了", F(SERIF, 86 * s), GOLD, a2, glow=True)
    a3 = pin(t, 5.0, 7.5, 0.6)
    cv.text((W / 2, 1350), "三个不花钱、有研究撑腰的办法", F(SANS, 38), GRAY, a3)

CAL_COLS, CAL_ROWS, CELL, GAP = 8, 7, 92, 12
def s_one(cv, t):
    section_title(cv, t, 7.1, 22.2, "01", "按上次实际花了多久来估")
    # calendar fill: 56 day cells, fill 0..55.5 between beats 9.5 and 15
    a = pin(t, 9.0, 16.6, 0.4)
    if a > 0.01:
        fill = 55.5 * eio((t - bt(9.6)) / (5.4 * BEAT))
        gx0 = W / 2 - (CAL_COLS * CELL + (CAL_COLS - 1) * GAP) / 2; gy0 = 700
        for i in range(56):
            c, r = i % CAL_COLS, i // CAL_COLS
            x = gx0 + c * (CELL + GAP); y = gy0 + r * (CELL + GAP)
            appear = p(t, 9.0 + i * 0.012, 0.4)
            amt = clamp(fill - i)
            col = TEAL if i < 34 else RED
            cv.shape("rounded_rectangle", [x, y, x + CELL, y + CELL], DIM, a * appear * 0.6, radius=14)
            if amt > 0:
                cv.shape("rounded_rectangle", [x, y + CELL * (1 - amt), x + CELL, y + CELL], col, a * appear, glow=amt >= 1 and i >= 34, radius=14)
        odometer(cv, W / 2 - 190, 600, min(fill, 33.9), 1, 76, TEAL, a)
        cv.text((W / 2 - 190, 668), "你估计", F(SANS, 32), GRAY, a)
        if fill > 33.9:
            odometer(cv, W / 2 + 190, 600, fill, 1, 76, RED, a * clamp((fill - 33.9) / 2))
            cv.text((W / 2 + 190, 668), "实际用了", F(SANS, 32), GRAY, a * clamp((fill - 33.9) / 2))
    caption(cv, t, 9.6, 13.0, "学生估计多少天能写完论文？")
    caption(cv, t, 13.0, 16.4, "实际多花了 64% 的时间")
    # rings: beats 16.6 .. 22
    b = pin(t, 16.6, 22.5, 0.6)
    if b > 0.01:
        for i, (lab, val, col, sb) in enumerate([("凭感觉估", 29.3, GRAY, 17.0), ("先回想上次", 60.0, GOLD, 18.6)]):
            cx, cy, r = 300 + i * 480, 960, 170
            g = eio((t - bt(sb)) / (1.6 * BEAT))
            cv.shape("ellipse", [cx - r, cy - r, cx + r, cy + r], None, b * 0.8, outline=DIM, width=24)
            if g > 0:
                cv.shape("arc", [cx - r, cy - r, cx + r, cy + r], col, b, glow=i == 1, start=-90, end=-90 + 360 * val / 100 * g, width=24)
            odometer(cv, cx, cy, val * g, 1, 62, CREAM if i == 0 else GOLD, b, suffix="%", glow=i == 1)
            cv.text((cx, cy + r + 64), lab, F(SANSB, 38), GRAY if i == 0 else CREAM, b)
        cv.text((W / 2, 690), "按时完成的比例", F(SANS, 36), GRAY, b)
        k = p(t, 20.2, 0.5)
        cv.text((W / 2, 1330), "翻一倍", F(SERIF, 84 * (1 + 0.3 * (1 - back((t - bt(20.2)) / (0.5 * BEAT))))), GOLD, b * k, glow=True)
    caption(cv, t, 16.8, 22.3, "先回想上次同类的事花了多久，再估")
    source(cv, t, 9.0, 22.4, "Buehler, Griffin & Ross (1994) · 证据等级 B")

def s_two(cv, t):
    section_title(cv, t, 22.2, 36.2, "02", "把打算写成「如果……就……」")
    a = pin(t, 23.6, 29.4, 0.4)
    if a > 0.01:
        x0, y0, x1, y1 = 110, 640, 970, 1130
        oy = (1 - p(t, 23.6, 0.6)) * 40
        cv.shape("rounded_rectangle", [x0, y0 + oy, x1, y1 + oy], (26, 32, 44), a * 0.95, radius=30)
        cv.shape("rounded_rectangle", [x0, y0 + oy, x1, y1 + oy], None, a, outline=DIM, width=2, radius=30)
        for i in range(3): cv.shape("ellipse", [x0 + 40 + i * 40, y0 + 34 + oy, x0 + 58 + i * 40, y0 + 52 + oy], [RED, GOLD, TEAL][i], a)
        f = F(SANSB, 58)
        if t < bt(26.2):
            s = "我要写论文"
            cv.text((x0 + 70, y0 + 200 + oy), s, f, CREAM, a, anchor="lm")
            k = p(t, 24.8, 0.6)
            if k > 0:
                wtx = cv.d.textlength(s, font=f)
                cv.shape("line", [(x0 + 70, y0 + 202 + oy), (x0 + 70 + wtx * k, y0 + 202 + oy)], RED, a, width=7)
            cv.text((x0 + 70, y0 + 320 + oy), "然后……就没有然后了", F(SANS, 40), GRAY, a * p(t, 25.2, 0.5), anchor="lm")
        else:
            rows = [("如果", "周二早上 8 点坐到书桌前"), ("就", "先写引言")]
            total = sum(len(r[1]) for r in rows)
            n = int(total * clamp((t - bt(26.3)) / (2.2 * BEAT)))
            for i, (k_, v) in enumerate(rows):
                y = y0 + 190 + i * 150 + oy; tagw = 150 if i == 0 else 100
                pop = back((t - bt(26.3 + i * 1.2)) / (0.4 * BEAT))
                cv.shape("rounded_rectangle", [x0 + 60, y - 40 * pop, x0 + 60 + tagw, y + 40 * pop], GOLD, a, glow=True, radius=14)
                if pop > 0.5: cv.text((x0 + 60 + tagw / 2, y), k_, F(SANSB, 42), (18, 20, 26), a)
                shown = v[:max(0, n)] if i == 0 else v[:max(0, n - len(rows[0][1]))]
                tx = x0 + 60 + tagw + 30
                cv.text((tx, y), shown, F(SANSB, 46), CREAM, a, anchor="lm")
                if (0 if n < len(rows[0][1]) else 1) == i and (n < total or int(t * 2.5) % 2 == 0):
                    cx = tx + cv.d.textlength(shown, font=F(SANSB, 46)) + 6
                    cv.shape("rectangle", [cx, y - 28, cx + 4, y + 28], GOLD, a)
    caption(cv, t, 23.8, 26.2, "「我要做」= 没写什么时候做")
    caption(cv, t, 26.3, 29.2, "写成：几点、在哪、遇到什么就做什么")
    # 94 dots + meter, beats 29.4..36
    b = pin(t, 29.4, 36.5, 0.6)
    if b > 0.01:
        cnt = 94 * eio((t - bt(29.8)) / (2.4 * BEAT))
        cols = 12; dx = 62; gx0 = W / 2 - (cols - 1) * dx / 2; gy0 = 640
        for i in range(94):
            c, r = i % cols, i // cols
            on = clamp(cnt - i)
            if on <= 0: continue
            cx, cy = gx0 + c * dx, gy0 + r * dx
            rr = 14 * back(on)
            cv.shape("ellipse", [cx - rr, cy - rr, cx + rr, cy + rr], GOLD if i % 7 else TEAL, b * 0.9, glow=i % 7 == 0)
        odometer(cv, W / 2 - 220, 1230, cnt, 0, 110, GOLD, b)
        cv.text((W / 2 - 220, 1320), "项独立检验", F(SANS, 34), GRAY, b)
        # effect size meter
        m = p(t, 32.0, 0.5) * b
        g = eio((t - bt(32.2)) / (1.8 * BEAT)) * 0.65
        mx0, mx1, my = W / 2 + 20, W / 2 + 400, 1240
        for lab, v in [("小", 0.2), ("中", 0.5), ("大", 0.8)]:
            xx = lerp(mx0, mx1, v / 1.0)
            cv.shape("line", [(xx, my - 30), (xx, my + 30)], GRAY, m, width=3)
            cv.text((xx, my + 60), lab, F(SANS, 30), GRAY, m)
        cv.shape("rounded_rectangle", [mx0, my - 10, mx1, my + 10], DIM, m, radius=10)
        cv.shape("rounded_rectangle", [mx0, my - 10, lerp(mx0, mx1, g), my + 10], GOLD, m, glow=True, radius=10)
        cv.text((lerp(mx0, mx1, g), my - 70), f"d = {g:.2f}", F(SANSB, 44), CREAM, m)
    caption(cv, t, 29.6, 32.0, "94 项检验合起来看")
    caption(cv, t, 32.0, 36.3, "目标达成率明显更高：中到大的效果")
    source(cv, t, 23.6, 36.4, "Gollwitzer & Sheeran (2006) · 证据等级 A")

def s_three(cv, t):
    section_title(cv, t, 36.2, 50.2, "03", "只看未来，不看已经花掉的")
    a = pin(t, 37.6, 50.5, 0.6)
    if a <= 0.01: return
    first = [4.11, 3.32, 3.29]
    m = eio((t - bt(43.2)) / (1.6 * BEAT))  # morph to second half: no clear difference
    labels = [("原价", "15 美元"), ("便宜 2 美元", "13 美元"), ("便宜 7 美元", "8 美元")]
    base = 1250
    for i, ((lab, price), v1) in enumerate(zip(labels, first)):
        cx = 230 + i * 310
        ai = a * p(t, 37.8 + i * 0.3, 0.5)
        ty = 640 + (1 - p(t, 37.8 + i * 0.3, 0.5)) * 50
        col = GOLD if i == 0 else GRAY
        cv.shape("rounded_rectangle", [cx - 125, ty, cx + 125, ty + 140], (30, 36, 48), ai, radius=18)
        cv.shape("rounded_rectangle", [cx - 125, ty, cx + 125, ty + 140], None, ai, outline=col, width=3, radius=18)
        cv.text((cx, ty + 46), lab, F(SANS, 30), GRAY, ai)
        cv.text((cx, ty + 98), price, F(SANSB, 40), CREAM, ai)
        g = eio((t - bt(39.4 + i * 0.6)) / (1.4 * BEAT))
        if g <= 0: continue
        h = 330 * (v1 / 4.11) * g * (1 - m) + 330 * 0.78 * g * m
        cv.shape("rounded_rectangle", [cx - 66, base - h, cx + 66, base], TEAL if m > 0.5 else col, ai, glow=(i == 0 and m < 0.5), radius=14)
        if m < 0.4 and g > 0.12: odometer(cv, cx, base - h - 50, v1 * g, 2, 46, CREAM, ai * clamp(1 - m * 3) * clamp((g - 0.12) * 5), glow=False)
    cv.shape("line", [(90, base + 2), (W - 90, base + 2)], DIM, a, width=3)
    half_a = 1 - m
    cv.text((W / 2, base + 60), "前半季平均看了几场", F(SANS, 34), GRAY, a * half_a)
    cv.text((W / 2, base + 60), "后半季：三组没有明显差别", F(SANSB, 36), TEAL, a * m)
    e = pin(t, 46.2, 50.5, 0.6)
    k = back((t - bt(46.2)) / (0.5 * BEAT))
    cv.shape("rounded_rectangle", [W / 2 - 300 * k, 560, W / 2 + 300 * k, 640], (64, 30, 26), e, radius=40)
    if k > 0.6: cv.text((W / 2, 600), "沉没成本效应", F(SANSB, 42), RED, e, glow=True)
    caption(cv, t, 39.0, 43.0, "原价买季票的人，看得最多")
    caption(cv, t, 43.2, 46.0, "花掉的钱一淡，差别就没了")
    caption(cv, t, 46.2, 50.3, "已经花掉的，会推着你继续花")
    source(cv, t, 37.6, 50.4, "Arkes & Blumer (1985) · 证据等级 B")

def s_end(cv, t):
    a = pin(t, 49.9, 54.6, 0.5)
    clock(cv, W / 2, 700, 200, t, a * p(t, 49.9, 1.0), 0.25 * t)
    cv.text((W / 2, 1030 + (1 - p(t, 50.4, 0.6)) * 30), "花掉的时间拿不回来", F(SERIF, 76), CREAM, pin(t, 50.4, 54.6, 0.4))
    cv.text((W / 2, 1150 + (1 - p(t, 51.8, 0.6)) * 30), "往后的，还来得及", F(SERIF, 80), GOLD, pin(t, 51.8, 54.6, 0.4), glow=True)
    b = pin(t, 54.8, END_B - 0.2, 0.6)
    if b > 0.01:
        cv.text((W / 2, 700), "内容改编自", F(SANS, 36), GRAY, b)
        cv.text((W / 2, 795), "《高性价比人生指南》", F(SERIF, 72), CREAM, b)
        cv.text((W / 2, 885), "第 4 节「不要浪费时间」第 1、3、4 条", F(SANS, 34), GRAY, b)
        cv.text((W / 2, 965), "github.com/eternity4719/HowToLiveBetter", F(SANSB, 34), GOLD, b)
        cv.text((W / 2, 1045), "许可：CC BY 4.0 · creativecommons.org/licenses/by/4.0/", F(SANS, 28), CREAM, b)
        cv.text((W / 2, 1105), "改动：节选三条并制作成动画（依据 2026-12-17 的版本）", F(SANS, 28), GRAY, b)

SCENES = [(-1, 7.4, s_hook), (7.0, 22.4, s_one), (22.0, 36.4, s_two), (36.0, 50.4, s_three), (50.0, END_B + 1, s_end)]

def compose(t):
    global BG
    if BG is None: BG = make_bg()
    cv = Canvas()
    intro = clamp(t / 1.4)
    draw_bg_motion(cv, t, intro)
    header(cv, t)
    for (b0, b1, fn) in SCENES:
        if bt(b0) - 0.1 <= t <= bt(b1) + 0.1: fn(cv, t)
    # transitions: soft zoom push around each scene boundary
    zoom = 1.0
    for bb in [7.2, 22.2, 36.2, 50.2]:
        dtb = (t - bt(bb)) / BEAT
        if -0.6 < dtb < 0.6: zoom += 0.035 * math.cos(dtb / 0.6 * math.pi / 2)
    out = BG.copy()
    glow = cv.gl.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    out = Image.alpha_composite(out, glow)
    out = Image.alpha_composite(out, glow)
    out = Image.alpha_composite(out, cv.img)
    if zoom > 1.001:
        zw, zh = int(W * zoom), int(H * zoom)
        out = out.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    # global fade in from black / out to black
    fade = clamp(t / 1.2) * clamp((DUR - t) / 1.6)
    rgb = out.convert("RGB")
    if fade < 1: rgb = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), rgb, fade)
    d = ImageDraw.Draw(rgb); d.rectangle([0, H - 6, W * t / DUR, H], fill=GOLD)
    return rgb

def frame(i): return compose(i / FPS).tobytes()

if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for ts in sys.argv[2:]: compose(float(ts)).save(out.replace(".mp4", f"_{ts}.png"))
        sys.exit()
    n = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, b in enumerate(pool.imap(frame, range(n), chunksize=6)):
            ff.stdin.write(b)
            if k % 400 == 0: print("frame", k, "/", n, flush=True)
    ff.stdin.close(); ff.wait(); print("done", ff.returncode, "dur", round(DUR, 2))
