#!/usr/bin/env python3
"""Draw a 1024x1024 editorial news poster summing up the world news of
Wednesday 25 November 2026, and write it to /output/entry.png.

Pure Python 3 standard library: a hand-written PNG encoder (zlib + CRC32),
a small raster canvas and a 5x7 bitmap font. No network, no third-party
packages, no clock or randomness — two runs write the same bytes.
"""

import os
import sys

# The grader runs `python3 -P -s /bot/main.py`, and -P keeps the script
# directory off sys.path, so sibling imports need this bootstrap first.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import struct
import zlib

from font5x7 import glyph_rows, text_width
import stories

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (22, 32, 54)
RED = (192, 57, 43)
GOLD = (201, 162, 39)
TEAL = (31, 122, 110)
SKY = (141, 182, 205)
SKY_DARK = (70, 120, 150)
ORANGE = (230, 126, 34)
YELLOW = (241, 196, 15)
GREEN = (39, 174, 96)
WHITE = (255, 255, 255)
GREY = (110, 110, 100)

WIDTH = 1024
HEIGHT = 1024


# ------------------------------------------------------------------- PNG
def _chunk(kind, data):
    body = kind + data
    return (
        struct.pack(">I", len(data))
        + body
        + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    )


def encode_png(width, height, pixels):
    """pixels: bytes of RGB triples, row-major. Returns whole PNG bytes."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none
        raw += pixels[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.pixels = bytearray(background * (width * height))

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pixels[i] = color[0]
            self.pixels[i + 1] = color[1]
            self.pixels[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.pixels[base:base + (x1 - x0) * 3] = row

    def hline(self, x0, x1, y, color, thick=1):
        self.fill_rect(min(x0, x1), y, abs(x1 - x0) + 1, thick, color)

    def vline(self, x, y0, y1, color, thick=1):
        self.fill_rect(x, min(y0, y1), thick, abs(y1 - y0) + 1, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_pixel(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx2 = r * r - dy * dy
            if dx2 < 0:
                continue
            dx = int(dx2 ** 0.5)
            self.fill_rect(cx - dx, y, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=3, inner=None):
        self.fill_circle(cx, cy, r, color)
        self.fill_circle(cx, cy, r - thick, SKY if inner is None else inner)

    def ellipse_outline(self, cx, cy, rx, ry, color):
        import math

        steps = max(48, 4 * (rx + ry))
        for i in range(steps + 1):
            a = 2.0 * math.pi * i / steps
            x = int(cx + rx * math.cos(a))
            y = int(cy + ry * math.sin(a))
            self.fill_rect(x - 1, y - 1, 3, 3, color)

    def fill_triangle(self, x0, y0, x1, y1, x2, y2, color):
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return

        def interp(y, xt, yt, xb, yb):
            if yb == yt:
                return float(xt)
            return xt + (xb - xt) * (y - yt) / (yb - yt)

        for y in range(ay, cy + 1):
            if y < by:
                xa = interp(y, ax, ay, bx, by)
                xb = interp(y, ax, ay, cx, cy)
            else:
                xa = interp(y, bx, by, cx, cy)
                xb = interp(y, ax, ay, cx, cy)
            lo = int(min(xa, xb))
            hi = int(max(xa, xb))
            self.fill_rect(lo, y, hi - lo + 1, 1, color)

    def text(self, s, x, y, scale, color):
        # The font covers capitals only, so all poster copy renders upper
        # case even when a story line was written in sentence case.
        cx = x
        for ch in s.upper():
            rows = glyph_rows(ch)
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == "#":
                        self.fill_rect(
                            cx + rx * scale, y + ry * scale,
                            scale, scale, color,
                        )
            cx += 6 * scale

    def text_centered(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)


# ------------------------------------------------------------------ icons
def icon_scales(cv, x, y):
    """Scales of justice, for the Huawei verdict. Fits ~64x96 at (x, y)."""
    cx = x + 32
    cv.vline(cx, y + 8, y + 78, INK, 3)
    cv.hline(x + 2, x + 62, y + 14, INK, 3)
    cv.fill_triangle(x + 4, y + 20, x + 22, y + 20, x + 13, y + 44, GOLD)
    cv.fill_triangle(x + 42, y + 20, x + 60, y + 20, x + 51, y + 44, GOLD)
    cv.line(x + 4, y + 20, x + 13, y + 44, INK)
    cv.line(x + 22, y + 20, x + 13, y + 44, INK)
    cv.line(x + 42, y + 20, x + 51, y + 44, INK)
    cv.line(x + 60, y + 20, x + 51, y + 44, INK)
    cv.fill_rect(cx - 20, y + 78, 40, 6, INK)


def icon_rocket(cv, x, y):
    """A rocket lifting off, for Shenzhou-24. Fits ~64x96 at (x, y)."""
    cx = x + 32
    cv.fill_triangle(cx - 10, y + 26, cx + 10, y + 26, cx, y + 2, RED)
    cv.fill_rect(cx - 10, y + 26, 20, 42, WHITE)
    cv.vline(cx - 10, y + 26, y + 68, INK)
    cv.vline(cx + 10, y + 26, y + 68, INK)
    cv.hline(cx - 10, cx + 10, y + 68, INK, 2)
    cv.fill_circle(cx, y + 44, 6, SKY)
    cv.fill_circle(cx, y + 44, 3, INK)
    cv.fill_triangle(cx - 10, y + 56, cx - 22, y + 76, cx - 10, y + 68, RED)
    cv.fill_triangle(cx + 10, y + 56, cx + 22, y + 76, cx + 10, y + 68, RED)
    cv.fill_triangle(cx - 7, y + 70, cx + 7, y + 70, cx, y + 94, ORANGE)
    cv.fill_triangle(cx - 3, y + 70, cx + 3, y + 70, cx, y + 84, YELLOW)
    cv.fill_rect(x + 2, y + 30, 4, 4, GOLD)
    cv.fill_rect(x + 56, y + 12, 4, 4, GOLD)
    cv.fill_rect(x + 58, y + 52, 4, 4, GOLD)


def icon_tower(cv, x, y):
    """A tower with a flame on top, for the Riyadh strike. ~64x96."""
    cx = x + 32
    cv.fill_triangle(cx - 12, y + 6, cx + 12, y + 6, cx, y + 26, ORANGE)
    cv.fill_triangle(cx - 6, y + 12, cx + 6, y + 12, cx, y + 26, YELLOW)
    cv.fill_rect(cx - 16, y + 26, 32, 66, INK)
    cv.fill_rect(cx - 10, y + 20, 20, 8, INK)
    for wy in (36, 50, 64, 78):
        cv.fill_rect(cx - 10, y + wy, 6, 8, GOLD)
        cv.fill_rect(cx + 4, y + wy, 6, 8, GOLD)


def icon_tanker(cv, x, y):
    """A fuel tanker with a flame, for the Cairo fire. ~64x96."""
    cv.fill_triangle(x + 8, y + 8, x + 24, y + 8, x + 16, y + 28, ORANGE)
    cv.fill_triangle(x + 12, y + 14, x + 20, y + 14, x + 16, y + 28, YELLOW)
    cv.fill_rect(x + 2, y + 30, 40, 26, TEAL)
    cv.fill_rect(x + 42, y + 38, 16, 18, RED)
    cv.fill_rect(x + 46, y + 42, 8, 8, SKY)
    cv.fill_circle(x + 12, y + 60, 6, INK)
    cv.fill_circle(x + 32, y + 60, 6, INK)
    cv.fill_circle(x + 50, y + 60, 6, INK)
    cv.hline(x + 2, x + 58, y + 56, INK, 2)


def draw_globe(cv, cx, cy, r):
    """A stylised globe with a red 20% tariff badge and containers."""
    cv.fill_circle(cx, cy, r, SKY)
    cv.ring(cx, cy, r, INK, 3)
    cv.ellipse_outline(cx, cy, 35, r, SKY_DARK)
    cv.ellipse_outline(cx, cy, 70, r, SKY_DARK)
    cv.vline(cx, cy - r, cy + r, SKY_DARK)
    for dy in (-45, 0, 45):
        dx = int((r * r - dy * dy) ** 0.5)
        cv.hline(cx - dx, cx + dx, cy + dy, SKY_DARK, 2)
    cv.fill_circle(cx - 38, cy - 30, 14, GREEN)
    cv.fill_circle(cx + 34, cy + 34, 16, GREEN)
    cv.fill_circle(cx - 8, cy + 52, 10, GREEN)
    cv.fill_circle(cx + 42, cy - 42, 10, GREEN)
    # Red badge: the tariff rate.
    bx, by, br = cx + 95, cy - 85, 46
    cv.ring(bx, by, br, WHITE, 3, RED)
    cv.text_centered("20%", bx, by - 14, 4, WHITE)
    # Shipping containers below the globe.
    for i, color in enumerate((TEAL, GOLD, RED)):
        x = 700 + i * 78
        cv.fill_rect(x, 362, 72, 32, color)
        cv.hline(x, x + 71, 372, WHITE, 2)
        cv.hline(x, x + 71, 384, WHITE, 2)
        cv.vline(x + 24, 362, 394, WHITE, 2)
        cv.vline(x + 48, 362, 394, WHITE, 2)


# ----------------------------------------------------------------- poster
def draw_panel(cv, x0, y0, story, icon, compact=False):
    """One of the four smaller story panels (460 wide).

    The bottom row is shorter (its strip starts at y=928), so it uses a
    compact layout: tighter kicker, headline and deck spacing.
    """
    if compact:
        kick, head, hpitch, deck, dpitch, rule = 8, 30, 26, 124, 20, 206
        icon_y = y0 + 2
    else:
        kick, head, hpitch, deck, dpitch, rule = 12, 38, 28, 140, 24, 244
        icon_y = y0 + 4
    cv.text(story["kicker"], x0, y0 + kick, 2, RED)
    y = y0 + head
    for line in story["headline"]:
        cv.text(line, x0, y, 3, INK)
        y += hpitch
    y = y0 + deck
    for line in story["deck"]:
        cv.text(line, x0, y, 2, INK)
        y += dpitch
    cv.hline(x0, x0 + 459, y0 + rule, GOLD, 2)
    icon(cv, x0 + 396, icon_y)


def draw_poster(cv):
    # Masthead.
    cv.fill_rect(0, 0, WIDTH, 104, INK)
    cv.text_centered(stories.MASTHEAD_TITLE, WIDTH // 2, 22, 4, WHITE)
    cv.text_centered(stories.MASTHEAD_DATE, WIDTH // 2, 64, 2, GOLD)
    cv.fill_rect(0, 104, WIDTH, 6, RED)

    # Lead story: US tariff proposal.
    lead = stories.LEAD
    cv.text(lead["kicker"], 28, 128, 2, RED)
    y = 156
    for line in lead["headline"]:
        cv.text(line, 28, y, 4, INK)
        y += 36
    y = 312
    for line in lead["deck"]:
        cv.text(line, 28, y, 2, INK)
        y += 20
    draw_globe(cv, 810, 250, 100)

    # Dividers and the four panels.
    cv.hline(24, 1000, 416, GREY, 2)
    cv.hline(24, 1000, 696, GREY, 2)
    cv.vline(512, 424, 688, GREY, 2)
    cv.vline(512, 704, 920, GREY, 2)
    draw_panel(cv, 28, 424, stories.PANEL_HUAWEI, icon_scales)
    draw_panel(cv, 536, 424, stories.PANEL_SPACE, icon_rocket)
    draw_panel(cv, 28, 704, stories.PANEL_RIYADH, icon_tower, compact=True)
    draw_panel(cv, 536, 704, stories.PANEL_CAIRO, icon_tanker, compact=True)

    # Bottom strip: four more stories from the same day.
    cv.fill_rect(0, 928, WIDTH, 88, INK)
    cv.text(stories.STRIP_LABEL, 28, 940, 2, GOLD)
    y = 966
    for line in stories.STRIP_LINES:
        cv.text(line, 28, y, 2, WHITE)
        y += 24


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    # Clear only the contents of the output directory, never the directory
    # itself: it may be a mount point the grader owns.
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path):
            os.remove(path)
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    draw_poster(cv)
    png = encode_png(WIDTH, HEIGHT, bytes(cv.pixels))
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
