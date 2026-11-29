#!/usr/bin/env python3
"""News Image 28 November 2026 — draws a newspaper front page summing up
the world's news of Saturday 28 November 2026 and writes it to entry.png.

Standard library only (no PIL): a small Canvas rasteriser plus a 5x7
bitmap font, modelled on the 27 November entry, which passed grading.
No network, no input files: every headline is embedded in this file.
Deterministic: the same bytes are produced on every run.

The program writes ONLY to $MAKEFUN_OUTPUT_DIR (default /output) and
never to the repository directory, which is read-only under the grader.
"""
import math
import os
import random
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 230)
INK = (28, 28, 34)
NAVY = (22, 35, 63)
RED = (179, 39, 30)
GREY = (107, 107, 102)
LIGHT_LINE = (180, 175, 160)
SKY = (207, 227, 238)
NIGHT = (31, 42, 68)

# A small 5x7 bitmap font, one row per string, "1" is a set pixel.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00000", "00110", "01001", "01000", "11110", "01000", "01000"),
    "g": ("00000", "01110", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00000", "00100", "00000", "01100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("00000", "01100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "01111", "10001", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("00000", "01000", "01000", "11100", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "\u20ac": ("00111", "01000", "10000", "11110", "10000", "01000", "00111"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2022": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def outline(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x0, x1, y, color):
        if x1 < x0:
            x0, x1 = x1, x0
        self.rect(x0, y, x1 - x0 + 1, 1, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, color, w):
        # Draw the line w times, offset perpendicular to its direction.
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1.0
        px, py = -dy / length, dx / length
        for k in range(-(w // 2), w // 2 + 1):
            ox = int(round(px * k))
            oy = int(round(py * k))
            self.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, color)

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = math.isqrt(r * r - dy * dy)
            self.hline(cx - dx, cx + dx, cy + dy, color)

    def ellipse(self, cx, cy, rx, ry, color):
        if rx <= 0 or ry <= 0:
            return
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy / ry) ** 2)))
            self.hline(cx - dx, cx + dx, cy + dy, color)

    def ellipse_outline(self, cx, cy, rx, ry, color, t=2):
        # Perimeter points of the ellipse, drawn t layers inward.
        for k in range(t):
            a, b = rx - k, ry - k
            if a <= 0 or b <= 0:
                break
            steps = max(24, 4 * (a + b))
            for i in range(steps):
                ang = 2.0 * math.pi * i / steps
                self.set(int(round(cx + a * math.cos(ang))),
                         int(round(cy + b * math.sin(ang))), color)

    def half_disc(self, cx, cy, r, color):
        # Upper half of a filled disc (angles 180..360), as in a pieslice.
        for dy in range(-r, 1):
            dx = math.isqrt(r * r - dy * dy)
            self.hline(cx - dx, cx + dx, cy + dy, color)
        steps = max(24, 4 * r)
        for i in range(steps + 1):
            ang = math.pi + math.pi * i / steps
            self.set(int(round(cx + r * math.cos(ang))),
                     int(round(cy + r * math.sin(ang))), color)
        self.hline(cx - r, cx + r, cy, color)

    def ring(self, cx, cy, r, color, t=2):
        for k in range(t):
            rr = r - k
            if rr <= 0:
                break
            for dy in range(-rr, rr + 1):
                dx = math.isqrt(rr * rr - dy * dy)
                self.set(cx - dx, cy + dy, color)
                self.set(cx + dx, cy + dy, color)

    def fill_poly(self, pts, color):
        ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, color)

    def poly_outline(self, pts, color, w=1):
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if w == 1:
                self.line(x0, y0, x1, y1, color)
            else:
                self.thick_line(x0, y0, x1, y1, color, w)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def text_centered(self, s, cx, y, scale, color):
        self.text(s, cx - self.text_width(s, scale) // 2, y, scale, color)

    def wrap(self, s, max_w, scale):
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def draw_lines(self, lines, x, y, scale, color, lh, align="left",
                   max_w=None):
        for line in lines:
            if align == "center" and max_w is not None:
                lx = x + (max_w - self.text_width(line, scale)) // 2
            else:
                lx = x
            self.text(line, lx, y, scale, color)
            y += lh
        return y

    def paragraph_centered(self, s, cx, y, max_w, scale, color, line_h):
        lines = self.wrap(s, max_w, scale)
        for line in lines:
            self.text_centered(line, cx, y, scale, color)
            y += line_h
        return len(lines)


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, w, h, px):
    raw = b"".join(b"\x00" + bytes(px[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


# ---- illustration helpers (ported from the PIL original) ----

def explosion_burst(cv, cx, cy, r):
    """Flat orange/yellow starburst with grey smoke."""
    for rad, col in ((r, (230, 120, 30)), (int(r * 0.62), (245, 180, 40)),
                     (int(r * 0.34), (250, 220, 90))):
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            rr = rad if i % 2 == 0 else rad * 0.55
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        cv.fill_poly(pts, col)
    for sx, sy, sr in ((cx - r * 0.9, cy - r * 0.75, r * 0.34),
                       (cx + r * 0.85, cy - r * 0.8, r * 0.3),
                       (cx, cy - r * 1.05, r * 0.38)):
        cv.circle(int(sx), int(sy), int(sr), (120, 120, 118))


def school_building(cv, x, y, w, h):
    cv.rect(x, y, w + 1, h + 1, (250, 248, 240))
    cv.outline(x, y, w + 1, h + 1, INK, 2)
    cv.fill_poly([(x - 8, y), (x + w // 2, y - 20), (x + w + 8, y)],
                 (150, 60, 50))
    for i in range(3):
        wx = x + 16 + i * (w - 32) // 2
        cv.rect(wx, y + 22, 23, 25, (120, 170, 200))
        cv.outline(wx, y + 22, 23, 25, INK, 1)
    cv.rect(x + w // 2 - 12, y + h - 30, 25, 31, (90, 70, 50))


def skyline(cv, x, y, w, h, col):
    rnd = random.Random(28)
    bx = x
    while bx < x + w - 18:
        bw = rnd.randint(18, 42)
        bh = rnd.randint(int(h * 0.35), h)
        cv.rect(bx, y + h - bh, bw + 1, bh + 1, col)
        bx += bw + 4


def drone(cv, cx, cy, s):
    cv.thick_line(cx - s, cy - s, cx + s, cy + s, (20, 20, 25), 3)
    cv.thick_line(cx - s, cy + s, cx + s, cy - s, (20, 20, 25), 3)
    cv.circle(cx, cy, 3, (20, 20, 25))
    for dx, dy in ((-s, -s), (s, -s), (-s, s), (s, s)):
        cv.ellipse_outline(cx + dx, cy + dy, 5, 2, (200, 200, 200), 2)


def ballot_box(cv, x, y, w, h):
    cv.rect(x, y + 26, w + 1, h - 25, (35, 55, 110))
    cv.outline(x, y + 26, w + 1, h - 25, INK, 2)
    cv.rect(x - 6, y + 18, w + 13, 13, (25, 40, 85))
    cv.outline(x - 6, y + 18, w + 13, 13, INK, 2)
    paper = [(x + w // 2 - 16, y - 16), (x + w // 2 + 16, y - 16),
             (x + w // 2 + 8, y + 18), (x + w // 2 - 8, y + 18)]
    cv.fill_poly(paper, (255, 255, 255))
    cv.poly_outline(paper, INK, 1)
    cv.thick_line(x + w // 2 - 26, y + h - 22, x + w // 2 - 8, y + h - 8,
                  (255, 255, 255), 4)
    cv.thick_line(x + w // 2 - 8, y + h - 8, x + w // 2 + 28, y + h - 30,
                  (255, 255, 255), 4)


def parliament(cv, x, y, w, h):
    cv.rect(x, y + 30, w + 1, h - 29, (200, 198, 188))
    cv.outline(x, y + 30, w + 1, h - 29, INK, 2)
    cx, cy, r = x + w // 2, y + 30, 32
    cv.half_disc(cx, cy, r, (150, 145, 130))
    steps = max(24, 4 * r)
    for i in range(steps + 1):
        ang = math.pi + math.pi * i / steps
        cv.set(int(round(cx + r * math.cos(ang))),
               int(round(cy + r * math.sin(ang))), INK)
    cv.hline(cx - r, cx + r, cy, INK)
    for i in range(5):
        ccx = x + 22 + i * (w - 44) // 4
        cv.rect(ccx - 5, y + 40, 11, h - 45, (240, 238, 230))
        cv.outline(ccx - 5, y + 40, 11, h - 45, INK, 1)
    cv.thick_line(x + w // 2, y - 14, x + w // 2, y + 2, INK, 2)
    for j, col in enumerate(((0, 0, 0), (220, 30, 30), (255, 210, 0))):
        cv.rect(x + w // 2 + 2, y - 14 + j * 4, 21, 5, col)


def helicopter(cv, x, y, s):
    cv.ellipse(x + 26 * s, y + 10 * s, 26 * s, 10 * s, (60, 70, 80))
    cv.rect(x + 48 * s, y + 8 * s, 44 * s + 1, 5 * s, (60, 70, 80))
    cv.rect(x + 88 * s, y - 6 * s, 4 * s + 1, 32 * s + 1, (60, 70, 80))
    cv.thick_line(x + 8 * s, y - 8 * s, x + 44 * s, y - 8 * s, INK, 3)
    cv.rect(x + 10 * s, y + 20 * s, 8 * s + 1, 10 * s + 1, (40, 45, 55))
    cv.rect(x + 34 * s, y + 20 * s, 8 * s + 1, 10 * s + 1, (40, 45, 55))


def draw_page():
    cv = Canvas(W, H, PAPER)

    # outer frame
    cv.outline(10, 10, 1004, 1004, INK, 3)

    # ---- masthead ----
    cv.text_centered("THE SATURDAY GLOBE", W // 2, 22, 8, NAVY)
    cv.rect(28, 96, 969, 3, INK)
    cv.rect(28, 101, 969, 1, INK)

    # ---- date bar ----
    cv.rect(28, 110, 969, 43, NAVY)
    cv.text_centered("SATURDAY, 28 NOVEMBER 2026", W // 2, 116, 5,
                     (255, 255, 255))

    # ---- lead story ----
    cv.text("AFGHANISTAN  \u2014  LEAD STORY", 28, 164, 3, RED)
    head = cv.wrap("BLAST AT EXPLOSIVES DEPOT KILLS 7 SCHOOLCHILDREN",
                   W - 56, 6)
    cv.draw_lines(head, 28, 190, 6, INK, 48)

    # lead illustration: school beside a depot explosion
    ix0, iy0, ix1, iy1 = 28, 296, 996, 404
    cv.rect(ix0, iy0, 969, 109, SKY)
    cv.outline(ix0, iy0, 969, 109, INK, 2)
    cv.rect(ix0, iy1 - 26, 969, 27, (196, 178, 140))
    school_building(cv, ix0 + 60, iy1 - 26 - 56, 150, 56)
    cv.rect(ix1 - 230, iy1 - 26 - 44, 141, 45, (120, 110, 95))
    cv.outline(ix1 - 230, iy1 - 26 - 44, 141, 45, INK, 2)
    cv.text("DEPOT", ix1 - 228, iy1 - 26 - 28, 2, (255, 255, 255))
    explosion_burst(cv, ix1 - 330, iy0 + 62, 36)
    cv.text("ASADABAD, KUNAR PROVINCE", ix0 + 12, iy0 + 8, 2, INK)

    stand = cv.wrap(
        "A depot storing mining explosives beside a middle school "
        "explodes \u2014 seven pupils dead and up to 99 people injured "
        "as rescuers dig through the rubble.",
        W - 56, 3)
    cv.draw_lines(stand, 28, 408, 3, INK, 24)

    cv.rect(28, 478, 969, 2, INK)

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
    for i, (headline, summary, kind) in enumerate(stories):
        cx = gx + (i % 3) * (cw + gut)
        cy = gy + (i // 3) * (ch + 12)
        # illustration panel
        cv.outline(cx, cy, cw + 1, 73, INK, 2)
        if kind == "drones":
            cv.rect(cx, cy, cw + 1, 73, NIGHT)
            skyline(cv, cx, cy + 20, cw, 52, (16, 22, 40))
            for dx, dy in ((60, 18), (150, 12), (240, 22)):
                drone(cv, cx + dx, cy + dy, 9)
            for tx in (40, 120, 210, 280):
                cv.ellipse(cx + tx + 2, cy + 50, 2, 2, (245, 180, 40))
        elif kind == "riyadh":
            cv.rect(cx, cy, cw + 1, 73, SKY)
            skyline(cv, cx, cy + 26, cw, 46, (90, 105, 125))
            cv.thick_line(cx + 30, cy + 60, cx + 200, cy + 14, RED, 3)
            cv.circle(cx + 202, cy + 14, 6, RED)
            explosion_burst(cv, cx + 250, cy + 26, 16)
        elif kind == "gaza":
            cv.rect(cx, cy, cw + 1, 73, (235, 232, 222))
            cv.rect(cx + 90, cy + 22, 137, 51, (250, 248, 240))
            cv.outline(cx + 90, cy + 22, 137, 51, INK, 2)
            cv.rect(cx + 148, cy + 6, 21, 41, RED)
            cv.rect(cx + 132, cy + 20, 53, 13, RED)
            cv.fill_poly([(cx + 20, cy + 72), (cx + 70, cy + 52),
                          (cx + 110, cy + 72)], (150, 145, 135))
            cv.fill_poly([(cx + 240, cy + 72), (cx + 280, cy + 56),
                          (cx + 316, cy + 72)], (150, 145, 135))
        elif kind == "vote":
            cv.rect(cx, cy, cw + 1, 73, (222, 232, 240))
            ballot_box(cv, cx + 110, cy + 18, 96, 44)
        elif kind == "taiwan":
            cv.rect(cx, cy, cw + 1, 73, (200, 224, 240))
            cv.fill_poly([(cx + 70, cy + 58), (cx + 130, cy + 30),
                          (cx + 200, cy + 34), (cx + 250, cy + 58),
                          (cx + 190, cy + 68), (cx + 120, cy + 68)],
                         (90, 160, 90))
            for px, py in ((60, 14), (150, 10), (240, 16)):
                cv.fill_poly([(cx + px, cy + py),
                              (cx + px + 26, cy + py + 5),
                              (cx + px, cy + py + 10)], (40, 50, 70))
        else:  # berlin
            cv.rect(cx, cy, cw + 1, 73, (228, 230, 234))
            parliament(cv, cx + 70, cy + 16, 176, 54)
        # headline + summary (bitmap font is wider than DejaVu, so both
        # run at scale 2; headlines wrap to 2 lines, summaries to 2-3)
        hl = cv.wrap(headline, cw, 2)
        y = cy + 78
        y = cv.draw_lines(hl[:2], cx, y, 2, INK, 20)
        sl = cv.wrap(summary, cw, 2)
        cv.draw_lines(sl[:3], cx, y + 3, 2, (60, 60, 66), 17)

    # ---- in brief ----
    by = 858
    cv.rect(28, by - 8, 969, 2, INK)
    cv.text("IN BRIEF", 28, by, 3, RED)
    briefs = [
        "KENYA \u2014 Cult leader Paul Mackenzie guilty over 123 deaths in Shakahola.",
        "PERU \u2014 Army helicopter crash in the VRAEM kills 8; floods hit Peru and Ecuador.",
        "ARGENTINA \u2014 Congress bars the central bank from printing money for bills.",
        "SPAIN \u2014 Snap election Sunday; final polls put the People's Party ahead.",
    ]
    y = by + 26
    for b in briefs:
        cv.text(b, 28, y, 2, INK)
        y += 20

    # ---- markets strip (two lines) ----
    my0, my1 = 970, 1010
    cv.rect(28, my0, 969, 41, NAVY)
    mk1 = ("MARKETS:  S&P 500 +1.60%   \u2022   NASDAQ +2.31%   \u2022   "
           "NIKKEI 225 +2.11%")
    mk2 = "GOLD $3,668.50 +3.75%   \u2022   BRENT $90.84 -3.98%"
    cv.text_centered(mk1, W // 2, my0 + 4, 2, (255, 255, 255))
    cv.text_centered(mk2, W // 2, my0 + 23, 2, (255, 255, 255))

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw_page()
    path = os.path.join(out_dir, "entry.png")
    write_png(path, W, H, cv.px)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
