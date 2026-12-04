#!/usr/bin/env python3
"""The World Chronicle -- Thursday 3 December 2026.

A pure-Python (standard library only) program that draws a 1024x1024
broadsheet of the day's world news: 35 real stories from Thursday
3 December 2026, laid out as one huge date title, a KPI bar, three
hero cards, eight medium cards, a world map with numbered pins, a
digest of the remaining stories, and a footer naming the sources.

No network, no file reads, no timestamps, no randomness: every run
writes byte-identical output. Run with:

    python3 -P -s main.py

The image goes to $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png
when /output exists, otherwise ./output/entry.png.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---- palette -------------------------------------------------------
PAPER = (247, 242, 227)      # ivory page
CARD = (255, 253, 246)       # card face
INK = (26, 42, 68)           # navy ink
BODY = (52, 60, 74)          # body text
GREY = (110, 112, 116)       # muted text
WHITE = (255, 255, 255)
GOLD = (232, 193, 90)        # scene labels, footer line
SKY = (191, 217, 232)        # daylight scene sky
SEA = (46, 95, 138)          # sea in the tanker scene
LAND = (216, 196, 154)       # map land
MAPSEA = (220, 233, 242)     # map sea
MAPGRID = (196, 214, 228)    # map graticule
DARK = (22, 35, 61)          # night scene background
BLDG = (44, 62, 85)          # secondary building
SMOKE = (154, 165, 177)
BLAST = (243, 156, 18)       # explosion orange
LEAF = (46, 160, 90)         # chart green
FIELD = (58, 138, 76)        # sports field green
WATER = (64, 140, 190)       # flood water
AMERICAS = (176, 58, 46)     # region red
EUROPE = (46, 95, 163)       # region blue
MIDEAST = (217, 123, 41)     # region orange
ASIA = (125, 60, 152)        # region purple
AFRICA = (30, 132, 73)       # region green
OCEANIA = (20, 143, 119)     # region teal
WORLD = (127, 140, 141)      # region grey

REGION = {
    "AMERICAS": AMERICAS,
    "EUROPE": EUROPE,
    "MIDDLE EAST": MIDEAST,
    "ASIA-PACIFIC": ASIA,
    "OCEANIA": OCEANIA,
    "AFRICA": AFRICA,
    "WORLD": WORLD,
}

# ---- canvas --------------------------------------------------------
CV = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        CV[i] = c[0]
        CV[i + 1] = c[1]
        CV[i + 2] = c[2]


def fill_rect(x, y, w, h, c):
    x0 = max(x, 0)
    y0 = max(y, 0)
    x1 = min(x + w, W)
    y1 = min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        s = (yy * W + x0) * 3
        CV[s:s + len(row)] = row


def hline(x, y, w, c):
    fill_rect(x, y, w, 1, c)


def vline(x, y, h, c):
    fill_rect(x, y, 1, h, c)


def frame(x, y, w, h, c):
    hline(x, y, w, c)
    hline(x, y + h - 1, w, c)
    vline(x, y, h, c)
    vline(x + w - 1, y, h, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            return
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)


def ring(cx, cy, r, c):
    steps = max(24, r * 6)
    for k in range(steps):
        a = 2 * math.pi * k / steps
        set_px(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), c)


def polyfill(pts, c):
    ys = [p[1] for p in pts]
    y0 = max(int(min(ys)), 0)
    y1 = min(int(max(ys)), H - 1)
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay <= y < by) or (by <= y < ay):
                t = (y - ay) / (by - ay)
                xs.append(ax + t * (bx - ax))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = int(xs[k])
            xb = int(xs[k + 1])
            fill_rect(xa, y, xb - xa + 1, 1, c)


def star(cx, cy, r, col):
    pts = []
    for k in range(16):
        a = math.pi * k / 8 - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    polyfill(pts, col)

# ---- PNG encoder ---------------------------------------------------
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, w, h, rgb):
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    blob = b"\x89PNG\r\n\x1a\n"
    blob += _chunk(b"IHDR", ihdr)
    blob += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)


def out_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if d:
        os.makedirs(d, exist_ok=True)
        return os.path.join(d, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    os.makedirs("output", exist_ok=True)
    return os.path.join("output", "entry.png")


# ---- bitmap font ---------------------------------------------------
# Hand-drawn 5x7 pixel glyphs: each row is a 5-bit value, bit 4 on the
# left. Space is narrower (4 units advance instead of 6).
FONT = {
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x18),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x10, 0x10),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "@": (0x0E, 0x11, 0x01, 0x0D, 0x15, 0x15, 0x0E),
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x01, 0x01, 0x01, 0x01, 0x11, 0x11, 0x0E),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "\\": (0x10, 0x08, 0x08, 0x04, 0x02, 0x02, 0x01),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "^": (0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "`": (0x04, 0x08, 0x00, 0x00, 0x00, 0x00, 0x00),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x10, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x11, 0x11),
    "n": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "{": (0x02, 0x04, 0x04, 0x08, 0x04, 0x04, 0x02),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "}": (0x08, 0x04, 0x04, 0x02, 0x04, 0x04, 0x08),
    "~": (0x00, 0x00, 0x00, 0x0E, 0x15, 0x00, 0x00),
    "\u2022": (0x00, 0x00, 0x04, 0x0E, 0x0E, 0x04, 0x00),
}


def tw(s, sc=1):
    # Every character advances 6 units (5 px glyph + 1 px gap), space
    # included: the title measures 1001 px and the KPI bar 659 px.
    return 6 * sc * len(s) - sc if s else 0


def draw_text(x, y, s, col, sc=1, align="left"):
    if align == "center":
        x -= tw(s, sc) // 2
    elif align == "right":
        x -= tw(s, sc)
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += 6 * sc
            continue
        for r in range(7):
            bits = g[r]
            for cbit in range(5):
                if bits & (1 << (4 - cbit)):
                    fill_rect(cx + cbit * sc, y + r * sc, sc, sc, col)
        cx += 6 * sc
    return cx


def wrap(s, maxw, sc=1):
    words = s.split(" ")
    lines = []
    cur = ""
    for w in words:
        t = w if not cur else cur + " " + w
        if tw(t, sc) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def tag_chip(x, y, label, col):
    w = tw(label, 1) + 10
    fill_rect(x, y, w, 15, col)
    draw_text(x + 5, y + 4, label, WHITE, 1)
    return w


def num_disc(cx, cy, n, col, r=8):
    disc(cx, cy, r, col)
    draw_text(cx, cy - 3, str(n), WHITE, 1, "center")

# ---- header zone ---------------------------------------------------
KPI = "BITCOIN -12% TO $52,178 \u2022 NASDAQ +0.34% \u2022 NEPAL 3,915 DEAD \u2022 KYIV MALL 4 KILLED \u2022 GOLD +2.4% \u2022 JOBLESS 181,000"


def draw_header():
    draw_text(8, 10, "THE WORLD'S NEWS IN ONE PICTURE - ALL 7 REGIONS",
              AMERICAS, 1)
    draw_text(1016, 10, "35 STORIES - 7 REGIONS - ALL FROM THURSDAY",
              INK, 1, "right")
    draw_text(512, 28, "Thursday 3 December 2026", INK, 7, "center")
    draw_text(512, 84, KPI, BODY, 1, "center")
    hline(8, 96, 1008, GOLD)


# ---- hero illustration scenes --------------------------------------
def scene_strike(x, y, w, h, label):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x, y + h - 18, w, 18, (210, 196, 165))
    fill_rect(x + 18, y + 38, 52, 54, DARK)
    fill_rect(x + 88, y + 22, 60, 70, BLDG)
    fill_rect(x + 168, y + 52, 58, 40, DARK)
    fill_rect(x + 244, y + 30, 52, 62, BLDG)
    for bx in (28, 44):
        for by in (48, 64, 80):
            fill_rect(x + bx, y + by, 6, 6, GOLD)
    for bx in (100, 116, 132):
        for by in (34, 50, 66):
            fill_rect(x + bx, y + by, 6, 6, GOLD)
    for bx in (254, 270, 286):
        for by in (42, 58, 74):
            fill_rect(x + bx, y + by, 6, 6, GOLD)
    star(x + 150, y + 34, 17, BLAST)
    disc(x + 60, y + 18, 7, SMOKE)
    disc(x + 74, y + 12, 5, SMOKE)
    disc(x + 250, y + 16, 6, SMOKE)
    draw_text(x + w // 2, y + h - 15, label, GOLD, 2, "center")


def scene_chip(x, y, w, h, label):
    fill_rect(x, y, w, h, DARK)
    bars = [(20, 26, LEAF), (62, 38, GOLD), (104, 30, LEAF),
            (146, 46, GOLD), (188, 58, LEAF)]
    for bx, bh, bc in bars:
        fill_rect(x + bx, y + 78 - bh, 30, bh, bc)
    line(x + 24, y + 46, x + 66, y + 34, GOLD)
    line(x + 66, y + 34, x + 108, y + 42, GOLD)
    line(x + 108, y + 42, x + 150, y + 26, GOLD)
    line(x + 150, y + 26, x + 196, y + 14, GOLD)
    cx, cy = x + 258, y + 46
    fill_rect(cx - 26, cy - 20, 52, 40, (26, 42, 68))
    frame(cx - 26, cy - 20, 52, 40, GOLD)
    for px in (-34, -18, -2, 14, 30):
        fill_rect(cx + px - 2, cy - 26, 4, 6, GOLD)
        fill_rect(cx + px - 2, cy + 20, 4, 6, GOLD)
    fill_rect(cx - 10, cy - 8, 20, 16, GOLD)
    draw_text(x + w // 2, y + h - 15, label, GOLD, 2, "center")


def scene_tanker(x, y, w, h, label):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x, y + 66, w, h - 66, SEA)
    fill_rect(x, y + 66, w, 3, (120, 180, 210))
    hull = [(x + 30, y + 46), (x + 292, y + 46), (x + 272, y + 78),
            (x + 52, y + 78)]
    polyfill(hull, DARK)
    fill_rect(x + 30, y + 46, 262, 4, (200, 60, 50))
    fill_rect(x + 220, y + 18, 46, 28, DARK)
    fill_rect(x + 228, y + 8, 6, 10, DARK)
    fill_rect(x + 234, y + 8, 22, 8, (200, 60, 50))
    for px in (70, 110, 150, 190, 230):
        disc(x + px, y + 60, 3, WHITE)
    disc(x + 48, y + 92, 5, GOLD)
    disc(x + 292, y + 92, 5, GOLD)
    draw_text(x + w // 2, y + h - 15, label, GOLD, 2, "center")

# ---- hero cards ----------------------------------------------------
HEROES = [
    (1, "EUROPE", "AP", "MISSILE HITS KYIV SHOPPING CENTRE",
     "Russian strike on Obolon mall kills at least four and wounds 26. AP reports.",
     scene_strike, "KYIV"),
    (2, "AMERICAS", "REUTERS", "HUANG ADMITS CHIP SMUGGLING",
     "Nvidia boss tells senators he believes its chips are being smuggled to China.",
     scene_chip, "SENATE"),
    (3, "MIDDLE EAST", "REUTERS", "TANKER HITS MINE IN HORMUZ",
     "IRGC says an oil tanker exploded after hitting a sea mine leaving the strait.",
     scene_tanker, "HORMUZ"),
]


def hero_card(x, y, w, h, num, region, outlet, headline, summary,
              scene_fn, label):
    fill_rect(x, y, w, h, CARD)
    frame(x, y, w, h, INK)
    scene_fn(x + 1, y + 1, w - 2, 110, label)
    rc = REGION[region]
    num_disc(x + 13, y + 124, num, rc, 8)
    tag_chip(x + 26, y + 116, region, rc)
    draw_text(x + w - 10, y + 118, outlet, GREY, 1, "right")
    yy = y + 138
    for ln in wrap(headline, w - 16, 3)[:3]:
        draw_text(x + 8, yy, ln, INK, 3)
        yy += 26
    yy += 8
    for ln in wrap(summary, w - 16, 1)[:2]:
        draw_text(x + 8, yy, ln, BODY, 1)
        yy += 11


def draw_heroes():
    xs = (8, 349, 690)
    for (num, region, outlet, headline, summary, fn, label), x in zip(HEROES, xs):
        hero_card(x, 100, 325, 240, num, region, outlet, headline,
                  summary, fn, label)


# ---- medium illustration scenes ------------------------------------
def scene_chart(x, y, w, h):
    fill_rect(x, y, w, h, (234, 242, 248))
    bars = [(8, 10, LEAF), (56, 16, GOLD), (104, 12, LEAF),
            (152, 20, GOLD), (200, 26, LEAF)]
    for bx, bh, bc in bars:
        fill_rect(x + bx, y + h - bh - 2, 26, bh, bc)
    line(x + 14, y + 10, x + 62, y + 14, (200, 60, 50))
    line(x + 62, y + 14, x + 110, y + 8, (200, 60, 50))
    line(x + 110, y + 8, x + 158, y + 16, (200, 60, 50))
    line(x + 158, y + 16, x + 206, y + 6, (200, 60, 50))


def scene_flood(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x, y + 18, w, h - 18, WATER)
    fill_rect(x + 98, y + 10, 44, 14, (210, 196, 165))
    polyfill([(x + 94, y + 12), (x + 120, y - 2), (x + 146, y + 12)],
             (200, 60, 50))
    fill_rect(x + 114, y + 14, 10, 10, DARK)
    line(x + 10, y + 24, x + 90, y + 24, WHITE)
    line(x + 150, y + 28, x + 230, y + 28, WHITE)


def scene_missile(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x + 20, y + 12, 30, 22, DARK)
    fill_rect(x + 104, y + 6, 36, 28, BLDG)
    fill_rect(x + 186, y + 16, 28, 18, DARK)
    star(x + 122, y + 10, 7, BLAST)
    disc(x + 200, y + 8, 3, SMOKE)


def scene_denmark(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x + 94, y + 12, 52, 22, DARK)
    for bx in (100, 112, 124, 136):
        fill_rect(x + bx, y + 16, 4, 14, GOLD)
    vline(x + 60, y + 4, 26, INK)
    fill_rect(x + 60, y + 4, 12, 8, (200, 60, 50))
    vline(x + 168, y + 4, 26, INK)
    fill_rect(x + 168, y + 4, 12, 8, EUROPE)


def scene_haiti(x, y, w, h):
    fill_rect(x, y, w, h, (234, 242, 248))
    for px, fc in ((40, (200, 60, 50)), (108, EUROPE), (176, OCEANIA)):
        vline(x + px, y + 4, 26, INK)
        fill_rect(x + px, y + 4, 14, 9, fc)
        fill_rect(x + px, y + 13, 14, 2, WHITE)


def scene_dome(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x + 86, y + 18, 68, 16, DARK)
    disc(x + 120, y + 18, 12, DARK)
    fill_rect(x + 118, y + 2, 4, 6, GOLD)
    for bx in (92, 106, 120, 134, 148):
        fill_rect(x + bx, y + 22, 4, 12, GOLD)


def scene_cyclone(x, y, w, h):
    fill_rect(x, y, w, h, (64, 110, 160))
    cx, cy = x + w // 2, y + h // 2
    ring(cx, cy, 13, WHITE)
    ring(cx, cy, 9, WHITE)
    ring(cx, cy, 5, WHITE)
    disc(cx, cy, 3, GOLD)


def scene_trophy(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    fill_rect(x, y + 24, w, h - 24, FIELD)
    fill_rect(x + 112, y + 4, 16, 14, GOLD)
    fill_rect(x + 108, y + 4, 4, 8, GOLD)
    fill_rect(x + 128, y + 4, 4, 8, GOLD)
    fill_rect(x + 118, y + 18, 4, 6, GOLD)
    fill_rect(x + 112, y + 24, 16, 3, GOLD)

# ---- medium cards --------------------------------------------------
MEDIUM = [
    (4, "AMERICAS", "AP", "BITCOIN CRASHES TO 2-YEAR LOW",
     "Bitcoin falls 12% to $52,178 as US tech firms warn on post-quantum encryption.",
     scene_chart),
    (5, "ASIA-PACIFIC", "ITV", "NEPAL DECLARES 3,915 FLOOD DEAD",
     "Missing victims of the August floods are declared dead; the toll rises to 5,366.",
     scene_flood),
    (6, "MIDDLE EAST", "AFP", "HOUTHI MISSILE HITS RIYADH",
     "Saudi defences intercept a missile over Riyadh; falling debris injures four people.",
     scene_missile),
    (7, "EUROPE", "REUTERS", "DENMARK JOINS FRENCH NUCLEAR SHIELD",
     "Copenhagen signs up to France's nuclear deterrence as Macron and Frederiksen meet.",
     scene_denmark),
    (8, "AMERICAS", "UPI", "HAITI TROOPS RETAKE CARREFOUR",
     "Police and Salvadoran troops retake a power plant and coast guard HQ from gangs.",
     scene_haiti),
    (9, "ASIA-PACIFIC", "REUTERS", "INDIA EXPANDS LOK SABHA TO 850",
     "Rajya Sabha passes a bill to expand the lower house from 550 to 850 seats.",
     scene_dome),
    (10, "OCEANIA", "RNZ", "CYCLONE XAVIER RE-FORMS OFF FIJI",
     "Ex-cyclone is upgraded back to a tropical depression in a rare Pacific rebirth.",
     scene_cyclone),
    (11, "AMERICAS", "AP", "MLB LOCKOUT BEGINS",
     "Owners lock out players at 12:01 a.m. in a salary-cap fight; the 2027 season is at risk.",
     scene_trophy),
]


def medium_card(x, y, w, h, num, region, outlet, headline, summary,
                scene_fn):
    fill_rect(x, y, w, h, CARD)
    frame(x, y, w, h, INK)
    scene_fn(x + 1, y + 1, w - 2, 34)
    rc = REGION[region]
    num_disc(x + 11, y + 48, num, rc, 7)
    tag_chip(x + 22, y + 41, region, rc)
    draw_text(x + w - 8, y + 43, outlet, GREY, 1, "right")
    yy = y + 58
    for ln in wrap(headline, w - 14, 2)[:3]:
        draw_text(x + 7, yy, ln, INK, 2)
        yy += 16
    yy += 5
    for ln in wrap(summary, w - 14, 1)[:3]:
        draw_text(x + 7, yy, ln, BODY, 1)
        yy += 10


def draw_medium():
    xs = (8, 262, 516, 770)
    for row, y in enumerate((348, 496)):
        for i, item in enumerate(MEDIUM[row * 4:(row + 1) * 4]):
            num, region, outlet, headline, summary, fn = item
            medium_card(xs[i], y, 242, 140, num, region, outlet,
                        headline, summary, fn)


# ---- digest --------------------------------------------------------
DIGEST = [
    (12, "SYRIA NAVY CHIEF KILLED IN SAUDI", "Houthi attack at a Saudi naval base kills four."),
    (13, "GAZA STORMS FLOOD 20,000 TENTS", "Winter rain wrecks shelters across Gaza."),
    (14, "RUSSIA SUMMONS UK, FRENCH ENVOYS", "Moscow protests a fake Burnham-Macron call."),
    (15, "EU TIGHTENS VISAS FOR RUSSIANS", "Ministers agree stricter checks for Russians."),
    (16, "GERMANY SUMMONS RUSSIAN ENVOY", "Berlin acts after its Kyiv embassy is damaged."),
    (17, "META FACES EU FRAUD-AD FINDINGS", "Brussels says Meta failed to curb scam adverts."),
    (18, "KIM KEON HEE 5-YEAR TERM UPHELD", "Court upholds ex-first lady's bribery sentence."),
    (19, "MEXICO ARRESTS 4 MAYORS IN GRAFT SWEEP", "Four municipal chiefs held in a graft crackdown."),
    (20, "SERBIA ARRESTS 2 RUSSIANS IN CRYPTO LAUNDRY", "Pair held in a joint op with Germany and the US."),
    (21, "FRANCE VOTES ON 1825 DEBT PANEL", "Assembly votes 134-0 for a debt probe panel."),
    (22, "ETHIOPIA: ABIY TO BE PRESIDENT", "Parliament backs a switch to presidential rule."),
    (23, "GONZALEZ RETURNS TO VENEZUELA", "Opposition leader ends two-year exile in Spain."),
    (24, "EISENKOT BACK ON TRACK IN ISRAEL", "Allied MPs back a coalition with Arab parties."),
    (25, "NOBEL CHAIR FRYDNES REMOVED", "Labour ousts the Nobel Peace Prize chief."),
    (26, "CARNEY: CANADA TO MISS 2030 TARGET", "PM concedes the climate goal; Bill C-39 passes."),
    (27, "CANADA NET-ZERO ACTION AGENDA", "Ottawa pledges $50bn to cut emissions by 2050."),
    (28, "SUDAN: DRONE HITS UN GUESTHOUSE", "Strike hits a UN guesthouse in Nyala, Darfur."),
    (29, "GAZA HOSPITALS DAYS FROM EMPTY", "Gaza hospitals low on fuel; Beirut clashes on."),
    (30, "LE PEN: REVERSE PALESTINE RECOGNITION", "She would undo recognition if elected in 2027."),
    (31, "WMO: 1ST MONTH EVER PAST 2C", "First month ever past 2C, WMO confirms."),
    (32, "US JOBLESS CLAIMS 181,000", "Lowest since 1969, the strongest in 57 years."),
    (33, "SALESFORCE SINKS 10.5%", "Shares fall on weak guidance as software slides."),
    (34, "CHINA CENTRAL BANK WARNS ON AI", "Beijing flags AI borrowing risks to the economy."),
    (35, "ARMY REVIEW: PORT SHUAIBA RADARS FAILED", "Review: radars missed the drone that killed 6."),
]


def draw_digest():
    draw_text(360, 646, "ALSO ON THURSDAY 3 DECEMBER", INK, 2)
    for col, x in enumerate((360, 692)):
        for i, item in enumerate(DIGEST[col * 12:(col + 1) * 12]):
            num, headline, detail = item
            ry = 672 + i * 25
            num_disc(x + 7, ry + 7, num, INK, 6)
            draw_text(x + 17, ry + 1, headline, INK, 1)
            draw_text(x + 17, ry + 12, detail, GREY, 1)

# ---- world map -----------------------------------------------------
# Simplified continent outlines in (lon, lat); drawn equirectangular.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-100, 73), (-85, 70),
     (-70, 62), (-55, 52), (-65, 45), (-75, 38), (-81, 26), (-90, 21),
     (-97, 16), (-105, 20), (-115, 29), (-125, 40), (-130, 55),
     (-155, 58), (-168, 60)],
    [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-20, 70), (-25, 76),
     (-40, 80), (-58, 76), (-65, 70)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-68, -52), (-73, -50), (-73, -40), (-70, -30), (-77, -12),
     (-81, -5), (-80, 1)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
     (35, 28), (43, 12), (51, 11), (48, 2), (40, -10), (35, -18),
     (32, -29), (26, -34), (19, -35), (15, -27), (12, -18), (9, -1),
     (9, 4), (-8, 4), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 49), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62),
     (35, 65), (45, 68), (55, 69), (65, 69), (75, 73), (85, 75),
     (100, 77), (110, 74), (130, 72), (150, 70), (170, 67), (178, 65),
     (170, 60), (162, 56), (158, 52), (142, 50), (140, 40), (135, 35),
     (130, 33), (127, 35), (122, 38), (120, 32), (110, 20), (108, 12),
     (105, 9), (100, 7), (98, 12), (92, 16), (88, 22), (80, 15),
     (77, 8), (73, 16), (66, 25), (60, 25), (57, 27), (52, 28),
     (48, 29), (44, 29), (40, 31), (36, 36), (30, 36), (26, 38),
     (23, 36), (19, 40), (15, 44), (12, 44), (8, 44), (3, 43),
     (-2, 37), (-6, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (142, 44),
     (144, 44), (141, 40), (139, 37), (136, 34), (132, 33)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (140, -38), (146, -39), (150, -37),
     (153, -32), (153, -27), (146, -19), (142, -11), (136, -12),
     (132, -11), (126, -14), (122, -17), (118, -20)],
    [(167, -45), (170, -42), (174, -39), (177, -38), (175, -41),
     (172, -43), (168, -46)],
]

# (number, region, lon, lat, display x, display y). Display positions
# are nudged apart where true locations cluster, with a leader line
# back to the true point; every pair of pins sits 24 px or more apart.
PINS = [
    (1, "EUROPE", 30.5, 50.4, 207, 730),
    (2, "AMERICAS", -77.0, 38.9, 100, 762),
    (3, "MIDDLE EAST", 56.5, 26.5, 238, 756),
    (4, "AMERICAS", -122.4, 37.8, 62, 752),
    (5, "ASIA-PACIFIC", 85.3, 27.7, 272, 752),
    (6, "MIDDLE EAST", 46.7, 24.6, 214, 790),
    (7, "EUROPE", 12.6, 55.7, 186, 714),
    (8, "AMERICAS", -72.4, 18.5, 110, 784),
    (9, "ASIA-PACIFIC", 77.2, 28.6, 246, 786),
    (10, "OCEANIA", 178.0, -17.7, 332, 838),
    (11, "AMERICAS", -74.0, 40.7, 118, 742),
]

LEGEND = [
    [("Americas 11", AMERICAS), ("Europe 10", EUROPE),
     ("Mid East 6", MIDEAST), ("Asia 4", ASIA)],
    [("Africa 2", AFRICA), ("Oceania 1", OCEANIA), ("World 1", WORLD)],
]


def project(lon, lat, mx, my, mw, mh):
    return (mx + (lon + 180) / 360 * mw, my + (90 - lat) / 150 * mh)


def draw_map_zone():
    draw_text(8, 646, "WHERE IT HAPPENED", INK, 2)
    mx, my, mw, mh = 8, 664, 340, 252
    fill_rect(mx, my, mw, mh, MAPSEA)
    frame(mx, my, mw, mh, INK)
    for k in range(1, 12):
        vline(mx + int(k * mw / 12), my, mh, MAPGRID)
    for k in range(1, 5):
        hline(mx, my + int(k * mh / 5), mw, MAPGRID)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        polyfill(pts, LAND)
    for num, region, lon, lat, dx, dy in PINS:
        tx, ty = project(lon, lat, mx, my, mw, mh)
        if abs(dx - tx) > 2 or abs(dy - ty) > 2:
            line(dx, dy, int(tx), int(ty), GREY)
        num_disc(dx, dy, num, REGION[region], 8)
    for row, (items, ly) in enumerate(zip(LEGEND, (922, 933))):
        lx = 8
        for label, col in items:
            disc(lx + 4, ly + 3, 4, col)
            lx += 11
            draw_text(lx, ly, label, BODY, 1)
            lx += tw(label, 1) + 12


# ---- footer --------------------------------------------------------
def draw_footer():
    fill_rect(8, 984, 1008, 32, INK)
    draw_text(512, 991,
              "Every story here happened or was first reported on Thursday 3 December 2026. Contested claims are marked as claims.",
              WHITE, 1, "center")
    draw_text(512, 1003,
              "Sources: Reuters, AP, AFP, BBC, Al Jazeera, ITV, UPI, RNZ. Original drawings.",
              GOLD, 1, "center")


# ---- main ----------------------------------------------------------
def main():
    fill_rect(0, 0, W, H, PAPER)
    draw_header()
    draw_heroes()
    draw_medium()
    draw_map_zone()
    draw_digest()
    draw_footer()
    write_png(out_path(), W, H, CV)


if __name__ == "__main__":
    main()
