#!/usr/bin/env python3
"""News Image 28 November 2026 — draws a newspaper front page summing up
the world's news of Saturday 28 November 2026 and writes it to entry.png.

No network, no input files: every headline is embedded in this file.
Deterministic: the same bytes are produced on every run.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 242, 230)
INK = (28, 28, 34)
NAVY = (22, 35, 63)
RED = (179, 39, 30)
GREY = (107, 107, 102)
LIGHT_LINE = (180, 175, 160)
SKY = (207, 227, 238)
NIGHT = (31, 42, 68)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, lh, align="left", max_w=None):
    for line in lines:
        if align == "center" and max_w is not None:
            lx = x + (max_w - draw.textlength(line, font=fnt)) // 2
        else:
            lx = x
        draw.text((lx, y), line, font=fnt, fill=fill)
        y += lh
    return y


def explosion_burst(draw, cx, cy, r):
    """Flat orange/yellow starburst with grey smoke."""
    import math

    for rad, col in ((r, (230, 120, 30)), (int(r * 0.62), (245, 180, 40)),
                     (int(r * 0.34), (250, 220, 90))):
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            rr = rad if i % 2 == 0 else rad * 0.55
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        draw.polygon(pts, fill=col)
    for sx, sy, sr in ((cx - r * 0.9, cy - r * 0.75, r * 0.34),
                       (cx + r * 0.85, cy - r * 0.8, r * 0.3),
                       (cx, cy - r * 1.05, r * 0.38)):
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 120, 118))


def school_building(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(250, 248, 240),
                   outline=INK, width=2)
    draw.polygon([(x - 8, y), (x + w // 2, y - 20), (x + w + 8, y)],
                 fill=(150, 60, 50))
    for i in range(3):
        wx = x + 16 + i * (w - 32) // 2
        draw.rectangle([wx, y + 22, wx + 22, y + 46], fill=(120, 170, 200),
                       outline=INK, width=1)
    draw.rectangle([x + w // 2 - 12, y + h - 30, x + w // 2 + 12, y + h],
                   fill=(90, 70, 50))


def skyline(draw, x, y, w, h, col):
    import random

    rnd = random.Random(28)
    bx = x
    while bx < x + w - 18:
        bw = rnd.randint(18, 42)
        bh = rnd.randint(int(h * 0.35), h)
        draw.rectangle([bx, y + h - bh, bx + bw, y + h], fill=col)
        bx += bw + 4


def drone(draw, cx, cy, s):
    draw.line([cx - s, cy - s, cx + s, cy + s], fill=(20, 20, 25), width=3)
    draw.line([cx - s, cy + s, cx + s, cy - s], fill=(20, 20, 25), width=3)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(20, 20, 25))
    for dx, dy in ((-s, -s), (s, -s), (-s, s), (s, s)):
        draw.ellipse([cx + dx - 5, cy + dy - 2, cx + dx + 5, cy + dy + 2],
                     outline=(200, 200, 200), width=2)


def ballot_box(draw, x, y, w, h):
    draw.rectangle([x, y + 26, x + w, y + h], fill=(35, 55, 110),
                   outline=INK, width=2)
    draw.rectangle([x - 6, y + 18, x + w + 6, y + 30], fill=(25, 40, 85),
                   outline=INK, width=2)
    draw.polygon([(x + w // 2 - 16, y - 16), (x + w // 2 + 16, y - 16),
                  (x + w // 2 + 8, y + 18), (x + w // 2 - 8, y + 18)],
                 fill=(255, 255, 255), outline=INK)
    draw.line([x + w // 2 - 26, y + h - 22, x + w // 2 - 8, y + h - 8],
              fill=(255, 255, 255), width=4)
    draw.line([x + w // 2 - 8, y + h - 8, x + w // 2 + 28, y + h - 30],
              fill=(255, 255, 255), width=4)


def parliament(draw, x, y, w, h):
    draw.rectangle([x, y + 30, x + w, y + h], fill=(200, 198, 188),
                   outline=INK, width=2)
    draw.pieslice([x + w // 2 - 32, y + 2, x + w // 2 + 32, y + 58],
                  180, 360, fill=(150, 145, 130), outline=INK)
    for i in range(5):
        cx = x + 22 + i * (w - 44) // 4
        draw.rectangle([cx - 5, y + 40, cx + 5, y + h - 6],
                       fill=(240, 238, 230), outline=INK, width=1)
    draw.line([x + w // 2, y - 14, x + w // 2, y + 2], fill=INK, width=2)
    for j, col in enumerate(((0, 0, 0), (220, 30, 30), (255, 210, 0))):
        draw.rectangle([x + w // 2 + 2, y - 14 + j * 4,
                        x + w // 2 + 22, y - 10 + j * 4], fill=col)


def helicopter(draw, x, y, s):
    draw.ellipse([x, y, x + 52 * s, y + 20 * s], fill=(60, 70, 80))
    draw.rectangle([x + 48 * s, y + 8 * s, x + 92 * s, y + 12 * s],
                   fill=(60, 70, 80))
    draw.rectangle([x + 88 * s, y - 6 * s, x + 92 * s, y + 26 * s],
                   fill=(60, 70, 80))
    draw.line([x + 8 * s, y - 8 * s, x + 44 * s, y - 8 * s], fill=INK, width=3)
    draw.rectangle([x + 10 * s, y + 20 * s, x + 18 * s, y + 30 * s],
                   fill=(40, 45, 55))
    draw.rectangle([x + 34 * s, y + 20 * s, x + 42 * s, y + 30 * s],
                   fill=(40, 45, 55))


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)

    # ---- masthead ----
    f_mast = font(SERIF_BOLD, 62)
    title = "THE SATURDAY GLOBE"
    tw = d.textlength(title, font=f_mast)
    d.text(((W - tw) / 2, 22), title, font=f_mast, fill=NAVY)
    d.line([28, 96, W - 28, 96], fill=INK, width=3)
    d.line([28, 101, W - 28, 101], fill=INK, width=1)

    # ---- date bar ----
    d.rectangle([28, 110, W - 28, 152], fill=NAVY)
    f_date = font(SANS_BOLD, 34)
    date = "SATURDAY, 28 NOVEMBER 2026"
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, 116), date, font=f_date, fill=(255, 255, 255))

    # ---- lead story ----
    f_kick = font(SANS_BOLD, 20)
    d.text((28, 164), "AFGHANISTAN  —  LEAD STORY", font=f_kick, fill=RED)
    f_head = font(SANS_BOLD, 46)
    head = wrap(d, "BLAST AT EXPLOSIVES DEPOT KILLS 7 SCHOOLCHILDREN",
                f_head, W - 56)
    draw_lines(d, head, 28, 190, f_head, INK, 52)

    # lead illustration: school beside a depot explosion
    ix0, iy0, ix1, iy1 = 28, 296, W - 28, 404
    d.rectangle([ix0, iy0, ix1, iy1], fill=SKY, outline=INK, width=2)
    d.rectangle([ix0, iy1 - 26, ix1, iy1], fill=(196, 178, 140))
    school_building(d, ix0 + 60, iy1 - 26 - 56, 150, 56)
    d.rectangle([ix1 - 230, iy1 - 26 - 44, ix1 - 90, iy1 - 26],
                fill=(120, 110, 95), outline=INK, width=2)
    d.text((ix1 - 228, iy1 - 26 - 28), "DEPOT", font=font(SANS_BOLD, 15),
           fill=(255, 255, 255))
    explosion_burst(d, ix1 - 330, iy0 + 62, 36)
    d.text((ix0 + 12, iy0 + 8), "ASADABAD, KUNAR PROVINCE",
           font=font(SANS_BOLD, 16), fill=INK)

    f_stand = font(SANS, 23)
    stand = wrap(
        d,
        "A depot storing mining explosives beside a middle school explodes — "
        "seven pupils dead and up to 99 people injured as rescuers dig "
        "through the rubble.",
        f_stand, W - 56)
    draw_lines(d, stand, 28, 412, f_stand, INK, 28)

    d.line([28, 478, W - 28, 478], fill=INK, width=2)

    # ---- secondary grid: 3 cols x 2 rows ----
    stories = [
        ("RUSSIA CLAIMS RECORD 1,246 DRONES DOWNED",
         "Kyiv proposes a Black Sea ceasefire so grain can sail again.",
         "drones"),
        ("SAUDI DEFENCES DOWN HOUTHI MISSILE OVER RIYADH",
         "Third weapon fired at the kingdom in 72 hours.",
         "riyadh"),
        ("ISRAELI STRIKE KILLS TWO MSF STAFF IN GAZA",
         "Seventeen aid workers of the charity now killed in the war.",
         "gaza"),
        ("CONSERVATIVES SWEEP VICTORIA IN LANDSLIDE",
         "Twelve years of Labor rule end in Australia's state vote.",
         "vote"),
        ("TAIWAN VOTES AS CHINA SENDS 33 WARPLANES",
         "Referendum asks voters to reverse the nuclear-free policy.",
         "taiwan"),
        ("GERMANY PASSES RECORD \u20ac556BN BUDGET",
         "Bundestag backs \u20ac210.4bn of new borrowing for 2027.",
         "berlin"),
    ]
    gx, gy = 28, 490
    cw, ch, gut = 316, 170, 14
    f_sh = font(SANS_BOLD, 22)
    f_ss = font(SANS, 17)
    for i, (headline, summary, kind) in enumerate(stories):
        cx = gx + (i % 3) * (cw + gut)
        cy = gy + (i // 3) * (ch + 12)
        # illustration panel
        d.rectangle([cx, cy, cx + cw, cy + 72], outline=INK, width=2)
        if kind == "drones":
            d.rectangle([cx, cy, cx + cw, cy + 72], fill=NIGHT)
            skyline(d, cx, cy + 20, cw, 52, (16, 22, 40))
            for dx, dy in ((60, 18), (150, 12), (240, 22)):
                drone(d, cx + dx, cy + dy, 9)
            for tx in (40, 120, 210, 280):
                d.ellipse([cx + tx, cy + 48, cx + tx + 4, cy + 52],
                          fill=(245, 180, 40))
        elif kind == "riyadh":
            d.rectangle([cx, cy, cx + cw, cy + 72], fill=SKY)
            skyline(d, cx, cy + 26, cw, 46, (90, 105, 125))
            d.line([cx + 30, cy + 60, cx + 200, cy + 14], fill=RED, width=3)
            d.ellipse([cx + 196, cy + 8, cx + 208, cy + 20], fill=RED)
            explosion_burst(d, cx + 250, cy + 26, 16)
        elif kind == "gaza":
            d.rectangle([cx, cy, cx + cw, cy + 72], fill=(235, 232, 222))
            d.rectangle([cx + 90, cy + 22, cx + 226, cy + 72],
                        fill=(250, 248, 240), outline=INK, width=2)
            d.rectangle([cx + 148, cy + 6, cx + 168, cy + 46], fill=RED)
            d.rectangle([cx + 132, cy + 20, cx + 184, cy + 32], fill=RED)
            d.polygon([(cx + 20, cy + 72), (cx + 70, cy + 52),
                       (cx + 110, cy + 72)], fill=(150, 145, 135))
            d.polygon([(cx + 240, cy + 72), (cx + 280, cy + 56),
                       (cx + 316, cy + 72)], fill=(150, 145, 135))
        elif kind == "vote":
            d.rectangle([cx, cy, cx + cw, cy + 72], fill=(222, 232, 240))
            ballot_box(d, cx + 110, cy + 18, 96, 44)
        elif kind == "taiwan":
            d.rectangle([cx, cy, cx + cw, cy + 72], fill=(200, 224, 240))
            d.polygon([(cx + 70, cy + 58), (cx + 130, cy + 30),
                       (cx + 200, cy + 34), (cx + 250, cy + 58),
                       (cx + 190, cy + 68), (cx + 120, cy + 68)],
                      fill=(90, 160, 90))
            for px, py in ((60, 14), (150, 10), (240, 16)):
                d.polygon([(cx + px, cy + py), (cx + px + 26, cy + py + 5),
                           (cx + px, cy + py + 10)], fill=(40, 50, 70))
        else:  # berlin
            d.rectangle([cx, cy, cx + cw, cy + 72], fill=(228, 230, 234))
            parliament(d, cx + 70, cy + 16, 176, 54)
        # headline + summary
        hl = wrap(d, headline, f_sh, cw)
        y = cy + 78
        y = draw_lines(d, hl[:2], cx, y, f_sh, INK, 26)
        sl = wrap(d, summary, f_ss, cw)
        draw_lines(d, sl[:2], cx, y + 3, f_ss, (60, 60, 66), 21)

    # ---- in brief ----
    by = 858
    d.line([28, by - 8, W - 28, by - 8], fill=INK, width=2)
    d.text((28, by), "IN BRIEF", font=font(SANS_BOLD, 20), fill=RED)
    briefs = [
        "KENYA — Cult leader Paul Mackenzie guilty over 123 deaths in Shakahola.",
        "PERU — Army helicopter crash in the VRAEM kills 8; floods hit Peru and Ecuador.",
        "ARGENTINA — Congress bars the central bank from printing money for bills.",
        "SPAIN — Snap election Sunday; final polls put the People's Party ahead.",
    ]
    f_br = font(SANS, 16)
    y = by + 26
    for b in briefs:
        d.text((28, y), b, font=f_br, fill=INK)
        y += 20

    # ---- markets strip (two lines) ----
    my0, my1 = 970, 1010
    d.rectangle([28, my0, W - 28, my1], fill=NAVY)
    f_mk = font(SANS_BOLD, 16)
    mk1 = ("MARKETS:  S&P 500 +1.60%   \u2022   NASDAQ +2.31%   \u2022   "
           "NIKKEI 225 +2.11%")
    mk2 = "GOLD $3,668.50 +3.75%   \u2022   BRENT $90.84 -3.98%"
    for j, mk in enumerate((mk1, mk2)):
        mw = d.textlength(mk, font=f_mk)
        d.text(((W - mw) / 2, my0 + 4 + j * 19), mk, font=f_mk,
               fill=(255, 255, 255))

    return img


def main():
    img = draw_page()
    here = os.path.dirname(os.path.abspath(__file__))
    paths = [os.path.join(here, "entry.png")]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        paths.append(os.path.join(out_dir, "entry.png"))
    if os.path.isdir("/output"):
        paths.append("/output/entry.png")
    for p in dict.fromkeys(paths):
        img.save(p, format="PNG", optimize=True)
        print("wrote", p, os.path.getsize(p), "bytes")


if __name__ == "__main__":
    main()
