#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, 3:07 a.m.

One square editorial cartoon, drawn from scratch with the standard library
only, written to $MAKEFUN_OUTPUT_DIR/entry.png (1024x1024 PNG).

Three candidate denial lines were drafted for this final-round polish:

  A. "3:07 a.m. The cushion confessed first."
     CHOSEN. A specific time, a specific object, and a deadpan legal twist:
     the wall clock reads 3:07, the speech bubble blames the cushion, and
     the dog sits chin-up in the middle of the evidence with one paw raised
     in denial and a tuft of fluff still perched on its head.
  B. "I was guarding it from the vacuum cleaner."
     Rejected: the vacuum would need screen space and a second gag, which
     steals the one-glance read from the dog in the burst cushion.
  C. "The fluff is wearing me. I am not wearing the fluff."
     Rejected: clever on paper, abstract in a picture; a judge comparing
     thumbnails could miss the denial entirely.

So the picture carries candidate A: proud golden retriever planted in the
burst cushion, jagged torn seam, white fluff drifting over sofa and floor,
eyes slid sideways, raised paw, fluff toupee, clock at 3:07.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# Limited, punchy palette: cream wall, teal sofa, golden dog, white fluff.
WALL = (246, 231, 200)
WALL_SHADE = (238, 214, 170)
FLOOR = (166, 106, 66)
FLOOR_LINE = (128, 78, 46)
INK = (24, 38, 44)
SOFA = (20, 112, 122)
SOFA_DARK = (14, 82, 94)
SOFA_LIGHT = (42, 140, 148)
CUSHION = (214, 96, 64)          # terracotta: the victim must not match the sofa
CUSHION_DOT = (246, 201, 150)
GOLD = (232, 163, 61)
GOLD_DARK = (185, 111, 36)
GOLD_DEEP = (150, 84, 26)
CREAM = (251, 227, 176)
FLUFF = (255, 255, 255)
FLUFF_SHADE = (214, 226, 232)
RED = (196, 52, 44)
PINK = (232, 140, 140)


class Canvas:
    """A tiny RGB raster with the few shape primitives a cartoon needs."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def span(self, y, x0, x1, colour):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0))
        x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        row = y * self.w * 3
        self.px[row + x0 * 3:row + (x1 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, colour)

    def circle(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def ring_ellipse(self, cx, cy, rx, ry, colour, inner):
        self.ellipse(cx, cy, rx, ry, colour)
        self.ellipse(cx, cy, rx - inner, ry - inner, FLUFF)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(points)):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % len(points)]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, nodes[i], nodes[i + 1], colour)

    def thick_line(self, x0, y0, x1, y1, width, colour):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, colour)

    def polyline(self, points, width, colour):
        for a, b in zip(points, points[1:]):
            self.thick_line(a[0], a[1], b[0], b[1], width, colour)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, width, colour):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.thick_line(prev[0], prev[1], p[0], p[1], width, colour)
            prev = p

    def outlined_ellipse(self, cx, cy, rx, ry, fill, line=7):
        self.ellipse(cx, cy, rx + line, ry + line, INK)
        self.ellipse(cx, cy, rx, ry, fill)

    def outlined_polygon(self, points, fill, line=7):
        # Cheap cartoon outline: stamp the polygon's edges with thick lines.
        self.polygon(points, fill)
        closed = points + [points[0]]
        self.polyline(closed, line, INK)

    def rounded_rect(self, x0, y0, x1, y1, r, colour):
        self.rect(x0 + r, y0, x1 - r, y1, colour)
        self.rect(x0, y0 + r, x1, y1 - r, colour)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, colour)

    def outlined_rounded_rect(self, x0, y0, x1, y1, r, fill, line=8):
        self.rounded_rect(x0 - line, y0 - line, x1 + line, y1 + line, r + line, INK)
        self.rounded_rect(x0, y0, x1, y1, r, fill)


# A hand-cut 5x7 bitmap font, only the glyphs the speech bubble needs.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    " ": ("00000",) * 7,
}


def draw_text(c, text, cx, cy, scale, colour):
    width = len(text) * 6 * scale - scale
    x = cx - width // 2
    y = cy - 7 * scale // 2
    for ch in text:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    c.rect(x + col * scale, y + row * scale,
                           x + (col + 1) * scale - 1, y + (row + 1) * scale - 1,
                           colour)
        x += 6 * scale


def fluff_tuft(c, cx, cy, r):
    """One cloud of cushion stuffing: white lobes, pale shade, ink rim."""
    lobes = [(-0.55, 0.15, 0.62), (0.0, -0.25, 0.78), (0.55, 0.15, 0.62),
             (-0.25, 0.35, 0.55), (0.3, 0.35, 0.55)]
    for dx, dy, s in lobes:
        c.circle(cx + dx * r, cy + dy * r, r * s + 5, INK)
    for dx, dy, s in lobes:
        c.circle(cx + dx * r, cy + dy * r, r * s, FLUFF)
    c.arc(cx - r * 0.25, cy + r * 0.1, r * 0.42, r * 0.3, 20, 150, 5, FLUFF_SHADE)
    c.arc(cx + r * 0.3, cy + r * 0.25, r * 0.36, r * 0.26, 30, 160, 5, FLUFF_SHADE)


def fluff_drift(c, cx, cy, rx, ry):
    """A wide drift of stuffing pooled on a surface."""
    c.ellipse(cx, cy, rx + 6, ry + 6, INK)
    c.ellipse(cx, cy, rx, ry, FLUFF)
    for dx, s in ((-0.62, 0.4), (-0.2, 0.52), (0.28, 0.46), (0.66, 0.36)):
        c.ellipse(cx + dx * rx, cy - ry * 0.45, rx * s, ry * 0.72, FLUFF)
    c.arc(cx - rx * 0.35, cy + ry * 0.15, rx * 0.3, ry * 0.5, 15, 165, 5, FLUFF_SHADE)
    c.arc(cx + rx * 0.35, cy + ry * 0.2, rx * 0.26, ry * 0.44, 15, 165, 5, FLUFF_SHADE)


def draw_room(c):
    c.rect(0, 0, W - 1, 760, WALL)
    c.rect(0, 760, W - 1, H - 1, FLOOR)
    for i, y in enumerate(range(800, H, 56)):
        c.rect(0, y, W - 1, y + 5, FLOOR_LINE)
    c.rect(0, 752, W - 1, 764, WALL_SHADE)
    # A crooked picture frame, knocked sideways by the blast.
    frame = [(742, 84), (946, 118), (922, 262), (718, 228)]
    c.outlined_polygon(frame, (250, 244, 228), line=10)
    inner = [(766, 112), (918, 138), (900, 236), (748, 210)]
    c.polygon(inner, (176, 208, 216))
    c.circle(862, 158, 24, (244, 196, 84))          # little sun in the picture
    c.polygon([(748, 210), (812, 152), (862, 196), (900, 236)], (96, 150, 110))


def draw_clock(c):
    """Wall clock stopped at 3:07, the exact minute of the incident."""
    cx, cy, r = 150, 160, 92
    c.circle(cx, cy, r + 10, INK)
    c.circle(cx, cy, r, RED)
    c.circle(cx, cy, r - 16, FLUFF)
    for k in range(12):
        a = math.radians(k * 30)
        c.thick_line(cx + (r - 34) * math.sin(a), cy - (r - 34) * math.cos(a),
                     cx + (r - 24) * math.sin(a), cy - (r - 24) * math.cos(a),
                     6, INK)
    hour = math.radians((3 + 7 / 60) * 30)          # hour hand just past 3
    minute = math.radians(7 * 6)                    # minute hand on 7 minutes
    c.thick_line(cx, cy, cx + 44 * math.sin(hour), cy - 44 * math.cos(hour), 13, INK)
    c.thick_line(cx, cy, cx + 64 * math.sin(minute), cy - 64 * math.cos(minute), 9, INK)
    c.circle(cx, cy, 10, RED)



def draw_sofa(c):
    # Backrest with two surviving back cushions.
    c.outlined_rounded_rect(120, 330, 904, 660, 70, SOFA, line=9)
    c.outlined_rounded_rect(168, 372, 470, 600, 46, SOFA_LIGHT, line=7)
    c.outlined_rounded_rect(554, 372, 856, 600, 46, SOFA_LIGHT, line=7)
    for cx in (319, 705):                            # button tufts
        for cy in (440, 530):
            c.circle(cx, cy, 11, SOFA_DARK)
    # Seat base and front rail.
    c.outlined_rounded_rect(120, 620, 904, 830, 42, SOFA_DARK, line=9)
    c.rect(150, 800, 874, 812, SOFA)
    # Chunky arms.
    c.outlined_rounded_rect(56, 500, 196, 830, 58, SOFA, line=9)
    c.outlined_rounded_rect(828, 500, 968, 830, 58, SOFA, line=9)
    c.ellipse(126, 540, 58, 34, SOFA_LIGHT)
    c.ellipse(898, 540, 58, 34, SOFA_LIGHT)
    # Stubby wooden feet.
    for x in (150, 830):
        c.outlined_polygon([(x, 828), (x + 44, 828), (x + 36, 884), (x + 8, 884)],
                           FLOOR_LINE, line=6)


def draw_burst_cushion(c):
    """The victim: one seat cushion torn in two, jagged seam, fluff escaping."""
    # A jagged starburst of stuffing blasting out behind where the dog sits,
    # so the explosion reads at thumbnail size before any detail does.
    burst = []
    for k in range(28):
        a = math.radians(k * 360 / 28)
        reach = 1.0 if k % 2 == 0 else 0.78
        burst.append((512 + 336 * reach * math.cos(a),
                      672 + 156 * reach * math.sin(a)))
    c.outlined_polygon(burst, FLUFF, line=7)
    # Left half, tilted up like a wing, its inner edge a row of fabric teeth.
    left = [(196, 596), (368, 572), (398, 612), (356, 634), (402, 662),
            (358, 688), (400, 718), (352, 740), (196, 748)]
    c.outlined_polygon(left, CUSHION, line=8)
    # Right half, mirrored teeth, sitting slightly askew.
    right = [(828, 572), (656, 596), (626, 634), (672, 654), (624, 684),
             (668, 708), (628, 736), (676, 756), (828, 736)]
    c.outlined_polygon(right, CUSHION, line=8)
    # White stuffing spilling over each torn edge.
    for cx, cy in ((372, 612), (380, 676), (368, 728),
                   (652, 612), (644, 676), (656, 730)):
        fluff_tuft(c, cx, cy, 27)
    # Polka dots on the surviving fabric, so both halves read as one cushion.
    for cx, cy in ((250, 630), (310, 660), (252, 706), (322, 716),
                   (772, 630), (712, 660), (772, 700), (700, 716)):
        c.circle(cx, cy, 13, CUSHION_DOT)
    # Piping along the surviving outer edges.
    c.polyline([(222, 626), (368, 616)], 7, CREAM)
    c.polyline([(656, 628), (800, 616)], 7, CREAM)
    # Loose seam thread curling out of the tear, needle still attached.
    c.arc(452, 700, 46, 30, 180, 430, 5, RED)
    c.thick_line(496, 716, 528, 736, 6, (120, 130, 138))
    c.circle(500, 718, 7, FLUFF)
    # The zipper, ripped clean off, lying in the fluff at the dog's feet.
    c.polyline([(392, 812), (452, 796), (512, 812)], 10, (90, 100, 108))
    for x in range(404, 508, 16):
        c.rect(x, 796, x + 6, 812, (170, 180, 188))
    c.outlined_rounded_rect(512, 796, 548, 826, 8, (170, 180, 188), line=5)



def draw_dog(c):
    """Proud golden retriever planted in the wreckage, denying everything."""
    # Tail thumping out to the right, far too pleased with itself.
    c.arc(716, 740, 120, 84, -70, 130, 46, INK)
    c.arc(716, 740, 120, 84, -70, 130, 32, GOLD_DARK)
    c.circle(820, 668, 30, GOLD_DARK)

    # Haunches splayed either side, sitting square in the burst cushion.
    c.outlined_ellipse(352, 752, 104, 92, GOLD, line=8)
    c.outlined_ellipse(672, 752, 104, 92, GOLD, line=8)
    # Hind paws poking forward out of the fluff.
    c.outlined_ellipse(300, 834, 66, 34, GOLD, line=7)
    c.outlined_ellipse(724, 834, 66, 34, GOLD, line=7)
    for x in (272, 300, 328, 696, 724, 752):
        c.thick_line(x, 820, x, 844, 6, GOLD_DEEP)

    # Barrel chest, chin up.
    c.outlined_ellipse(512, 626, 176, 216, GOLD, line=9)
    # Cream chest ruff with scalloped edges, wide and soft, never a necktie.
    c.ellipse(512, 618, 92, 150, CREAM)
    for cy in (520, 580, 640, 700):
        c.circle(438, cy, 34, CREAM)
        c.circle(586, cy, 34, CREAM)
    c.circle(512, 756, 52, CREAM)

    # Planted front leg (viewer right), paw pressed into the evidence.
    c.polyline([(596, 620), (612, 782)], 74, INK)
    c.polyline([(596, 620), (612, 782)], 58, GOLD)
    c.outlined_ellipse(618, 806, 56, 34, GOLD, line=7)
    for x in (592, 618, 644):
        c.thick_line(x, 792, x, 818, 6, GOLD_DEEP)

    # Raised front paw (viewer left): the universal sign for "not me".
    c.polyline([(428, 612), (292, 556)], 74, INK)
    c.polyline([(428, 612), (292, 556)], 58, GOLD)
    c.outlined_ellipse(268, 528, 52, 62, GOLD, line=8)
    for dx, dy in ((-34, -52), (-12, -64), (12, -64), (34, -50)):
        c.outlined_ellipse(268 + dx, 528 + dy, 15, 24, GOLD, line=6)
    c.ellipse(268, 544, 26, 30, PINK)                 # paw pad facing viewer
    for dx in (-30, -10, 10, 30):
        c.ellipse(268 + dx, 504, 9, 12, PINK)

    # Floppy retriever ears, darker than the coat.
    c.outlined_ellipse(366, 372, 62, 128, GOLD_DARK, line=8)
    c.outlined_ellipse(658, 372, 62, 128, GOLD_DARK, line=8)
    c.arc(366, 372, 34, 92, 60, 300, 7, GOLD_DEEP)
    c.arc(658, 372, 34, 92, -120, 120, 7, GOLD_DEEP)

    # Head held high.
    c.outlined_ellipse(512, 336, 152, 140, GOLD, line=9)
    c.ellipse(512, 252, 104, 52, (240, 180, 84))      # sunlit crown

    # Cream muzzle, broad black nose, one incriminating tuft on the nose.
    c.outlined_ellipse(512, 420, 88, 62, CREAM, line=7)
    c.outlined_ellipse(512, 390, 38, 27, INK, line=4)
    c.ellipse(498, 380, 13, 8, (110, 124, 132))
    fluff_tuft(c, 552, 368, 26)

    # Smug, lopsided mouth: half smile, half confession.
    c.thick_line(512, 416, 512, 440, 7, INK)
    c.arc(486, 436, 30, 22, 10, 150, 7, INK)
    c.arc(544, 432, 26, 18, 30, 165, 7, INK)
    c.ellipse(560, 462, 20, 12, PINK)                 # tongue tip, unbothered

    # Eyes slid hard sideways, away from the clock and the cushion alike.
    for cx in (448, 576):
        c.outlined_ellipse(cx, 322, 34, 30, FLUFF, line=6)
        c.circle(cx - 15, 328, 13, INK)
        c.circle(cx - 19, 322, 4, FLUFF)
        # Half-mast lids: unbothered, rehearsed, smug.
        lid = [(cx + 36 * math.cos(math.radians(a)),
                322 + 32 * math.sin(math.radians(a)))
               for a in range(180, 361, 15)]
        c.polygon(lid + [(cx + 36, 308), (cx - 36, 308)], GOLD)
        c.thick_line(cx - 36, 308, cx + 36, 308, 7, INK)
    # Raised, innocent brows.
    c.arc(448, 282, 40, 20, 195, 345, 9, GOLD_DEEP)
    c.arc(576, 282, 40, 20, 195, 345, 9, GOLD_DEEP)

    # The fluff toupee: a whole tuft perched on the crown, worn with pride.
    fluff_tuft(c, 470, 196, 62)
    fluff_tuft(c, 548, 182, 48)

    # Red collar with a brass tag, the picture of a respectable dog.
    c.arc(512, 452, 118, 58, 25, 155, 26, INK)
    c.arc(512, 452, 118, 58, 25, 155, 17, RED)
    c.circle(512, 516, 21, INK)
    c.circle(512, 516, 16, (244, 196, 84))
    c.circle(512, 516, 6, GOLD_DEEP)



def draw_fluff_field(c):
    """Stuffing everywhere it should not be: air, sofa, floor, dog."""
    # Drifts pooled on the seat around the dog.
    fluff_drift(c, 262, 762, 118, 44)
    fluff_drift(c, 766, 756, 112, 42)
    fluff_drift(c, 512, 846, 210, 46)
    # A trail escaping across the floor toward the viewer.
    fluff_drift(c, 196, 922, 150, 44)
    fluff_drift(c, 560, 946, 190, 48)
    fluff_drift(c, 872, 916, 132, 42)
    # Tufts still airborne, with little motion arcs.
    for cx, cy, r in ((238, 452, 44), (796, 420, 50), (150, 640, 38),
                      (884, 618, 42), (330, 250, 34), (712, 238, 36)):
        fluff_tuft(c, cx, cy, r)
    for cx, cy in ((196, 512), (842, 486), (292, 306)):
        c.arc(cx, cy, 44, 30, 200, 320, 6, INK)
    # Small scraps stuck to the sofa arms and back cushions.
    for cx, cy, r in ((126, 520, 30), (902, 512, 32), (250, 420, 26),
                      (782, 414, 28), (512, 372, 24)):
        fluff_tuft(c, cx, cy, r)


def draw_speech_bubble(c):
    """The denial itself, deadpan, in a bubble the dog clearly rehearsed."""
    c.polygon([(588, 196), (646, 128), (668, 204)], INK)
    c.polygon([(596, 190), (644, 140), (656, 196)], FLUFF)
    c.outlined_rounded_rect(300, 36, 972, 150, 44, FLUFF, line=8)
    draw_text(c, "THE CUSHION", 636, 74, 6, INK)
    draw_text(c, "CONFESSED FIRST.", 636, 118, 6, INK)


def write_png(c, path):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw.extend(c.px[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    c = Canvas(W, H, WALL)
    draw_room(c)
    draw_clock(c)
    draw_sofa(c)
    draw_burst_cushion(c)
    draw_fluff_field(c)
    draw_dog(c)
    # A last drift in front of the paws, so the dog is sunk in the evidence.
    fluff_drift(c, 452, 884, 170, 42)
    fluff_tuft(c, 662, 858, 40)
    draw_speech_bubble(c)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(c, os.path.join(out_dir, "entry.png"))
    print(f"entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
