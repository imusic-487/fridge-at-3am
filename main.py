#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Draws a 1024x1024 PNG of a fridge interior at 3 a.m. where the food is
living its secret night life: leftovers hold a meeting around a plate
table, a milk carton stands guard with a flashlight, a cake slice hides
behind a jar pretending it was never touched, and the pickles play poker.

Pure Python stdlib (zlib/struct/math/random with a fixed seed).
Deterministic: two runs are byte-identical.
"""
import math
import os
import random
import struct
import zlib

W = 1024
H = 1024
RNG = random.Random(20261211)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)

    def px(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(rgb)

    def blend(self, x, y, rgb, a):
        """Blend rgb over existing pixel with alpha a (0..1)."""
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            i = (y * self.w + x) * 3
            for c in range(3):
                self.buf[i + c] = int(self.buf[i + c] * (1 - a) + rgb[c] * a)

    def rect(self, x0, y0, x1, y1, rgb):
        x0 = max(0, int(x0)); y0 = max(0, int(y0))
        x1 = min(self.w, int(x1)); y1 = min(self.h, int(y1))
        row = bytes(rgb) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def blend_rect(self, x0, y0, x1, y1, rgb, a):
        x0 = max(0, int(x0)); y0 = max(0, int(y0))
        x1 = min(self.w, int(x1)); y1 = min(self.h, int(y1))
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.blend(x, y, rgb, a)

    def circle(self, cx, cy, r, rgb, alpha=1.0):
        r = int(r)
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for x in range(cx - dx, cx + dx + 1):
                if alpha >= 1.0:
                    self.px(x, y, rgb)
                else:
                    self.blend(x, y, rgb, alpha)

    def ellipse(self, cx, cy, rx, ry, rgb, alpha=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = int(rx * math.sqrt(1 - t * t))
            for x in range(int(cx - dx), int(cx + dx) + 1):
                if alpha >= 1.0:
                    self.px(x, y, rgb)
                else:
                    self.blend(x, y, rgb, alpha)

    def poly(self, pts, rgb, alpha=1.0):
        """Scanline fill of a polygon."""
        ys = [p[1] for p in pts]
        for y in range(int(max(0, min(ys))), int(min(self.h - 1, max(ys))) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    if alpha >= 1.0:
                        self.px(x, y, rgb)
                    else:
                        self.blend(x, y, rgb, alpha)

    def thick_line(self, x0, y0, x1, y1, w, rgb):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) * 2 + 1
        r = w / 2
        for s in range(steps + 1):
            t = s / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            self.circle(int(x), int(y), int(r), rgb)

    def glow(self, cx, cy, radius, rgb, peak=0.55):
        """Soft radial glow, strongest at centre."""
        for r in range(int(radius), 0, -4):
            a = peak * (1 - r / radius) ** 2
            self.circle(cx, cy, r, rgb, alpha=a)


# ---------------------------------------------------------------- helpers
def vgrad(c, y0, y1, top, bottom):
    """Vertical gradient background."""
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        rgb = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        c.rect(0, y, W, y + 1, rgb)


def eyes(c, cx, cy, dx, r, look=(0, 0)):
    """Two cute eyes looking in direction `look`."""
    for sx in (-dx, dx):
        c.circle(cx + sx, cy, r + 2, (255, 255, 255))
        c.circle(cx + sx + look[0], cy + look[1], r, (20, 20, 30))


def takeout_box(c, cx, base_y, w, h, body, lid, look=(0, 0)):
    """A takeout container character with a face, standing on base_y."""
    c.rect(cx - w // 2, base_y - h, cx + w // 2, base_y, body)
    # lid
    c.rect(cx - w // 2 - 6, base_y - h - 12, cx + w // 2 + 6, base_y - h + 4, lid)
    c.rect(cx - w // 2 - 6, base_y - h - 12, cx + w // 2 + 6, base_y - h - 6,
           tuple(min(255, v + 40) for v in lid))
    # little arms
    c.thick_line(cx - w // 2, base_y - h + 34, cx - w // 2 - 26, base_y - h + 52, 9,
                 body)
    c.thick_line(cx + w // 2, base_y - h + 34, cx + w // 2 + 26, base_y - h + 52, 9,
                 body)
    eyes(c, cx, base_y - h + 34, 22, 8, look)


def draw(c):
    # ---- fridge interior: dark blue night, warm at the bulb ----
    vgrad(c, 0, H, (10, 16, 34), (4, 7, 18))
    # back wall panel
    c.rect(70, 60, 954, 964, (16, 26, 52))
    c.rect(70, 60, 954, 70, (28, 44, 82))
    # side walls shading
    c.blend_rect(70, 60, 130, 964, (0, 0, 0), 0.35)
    c.blend_rect(894, 60, 954, 964, (0, 0, 0), 0.35)

    # ---- shelves ----
    for sy in (330, 620):
        c.rect(70, sy, 954, sy + 16, (52, 72, 110))
        c.rect(70, sy, 954, sy + 5, (88, 112, 152))
    # floor of fridge
    c.rect(70, 880, 954, 964, (30, 44, 74))
    c.rect(70, 880, 954, 888, (58, 80, 118))

    # ---- bulb + glow, top centre ----
    c.glow(512, 118, 330, (255, 214, 130), peak=0.5)
    c.glow(512, 118, 150, (255, 232, 170), peak=0.65)
    c.rect(492, 60, 532, 96, (90, 88, 100))
    c.circle(512, 108, 26, (255, 240, 190))
    c.circle(512, 108, 17, (255, 250, 220))

    # ---- clock on the back wall: 3:00 ----
    c.circle(880, 150, 46, (235, 228, 205))
    c.circle(880, 150, 46, (235, 228, 205))
    c.circle(880, 150, 40, (250, 246, 228))
    c.thick_line(880, 150, 880, 122, 5, (30, 30, 40))   # to 12
    c.thick_line(880, 150, 906, 150, 5, (30, 30, 40))   # to 3
    c.circle(880, 150, 5, (30, 30, 40))

    # ---- top shelf: sleepy jars and bottles ----
    # jam jar
    c.rect(150, 210, 230, 330, (150, 40, 55))
    c.ellipse(190, 212, 40, 12, (180, 60, 75))
    c.rect(150, 210, 230, 228, (210, 190, 90))
    eyes(c, 190, 268, 16, 6, (0, 2))
    # bottle
    c.rect(280, 190, 330, 330, (40, 110, 60))
    c.rect(296, 168, 314, 192, (40, 110, 60))
    c.rect(292, 158, 318, 170, (220, 60, 60))
    eyes(c, 305, 250, 12, 5, (0, 2))
    # butter dish
    c.rect(700, 260, 820, 330, (240, 215, 120))
    c.ellipse(760, 262, 60, 14, (250, 232, 150))
    eyes(c, 760, 296, 18, 6, (0, 2))

    # ---- milk carton standing guard on the floor, left of the meeting ----
    # flashlight beam first (behind the carton), aimed up at the meeting
    beam = [(336, 668), (336, 706), (520, 640), (520, 600)]
    c.poly(beam, (255, 240, 180), alpha=0.20)
    beam2 = [(336, 680), (336, 696), (500, 632), (500, 612)]
    c.poly(beam2, (255, 244, 200), alpha=0.28)
    # carton body: floor-standing, roof at top
    c.poly([(175, 880), (295, 880), (295, 600), (235, 540), (175, 600)],
           (245, 245, 238))
    c.poly([(175, 600), (295, 600), (235, 540), (205, 570)], (225, 225, 215))
    c.rect(205, 536, 265, 552, (70, 130, 200))
    # blue label band
    c.rect(175, 680, 295, 770, (70, 130, 200))
    c.rect(175, 680, 295, 692, (120, 175, 230))
    # face: stern guard eyes
    c.rect(191, 620, 219, 632, (20, 20, 30))
    c.rect(251, 620, 279, 632, (20, 20, 30))
    c.rect(227, 654, 243, 660, (20, 20, 30))
    # arm holding the flashlight, aimed at the meeting
    c.thick_line(295, 690, 336, 686, 14, (235, 235, 228))
    c.rect(330, 668, 372, 704, (50, 50, 58))
    c.circle(372, 686, 14, (255, 250, 210))

    # ---- meeting table: a plate sitting on the middle shelf ----
    # leftovers first (standing on the shelf, behind the plate)
    takeout_box(c, 348, 622, 96, 116, (205, 120, 60), (170, 95, 45), look=(6, 0))
    takeout_box(c, 676, 622, 96, 116, (60, 140, 90), (45, 110, 70), look=(-6, 0))
    # the plate table, on the shelf's front edge
    c.ellipse(512, 640, 170, 34, (225, 222, 208))
    c.ellipse(512, 634, 145, 26, (245, 243, 235))
    # tiny agenda paper on the table, left of the speaker
    c.poly([(428, 614), (472, 614), (466, 638), (434, 638)], (255, 252, 230))
    c.thick_line(436, 622, 464, 622, 3, (90, 90, 100))
    c.thick_line(438, 630, 462, 630, 3, (90, 90, 100))
    # chair / speaker at the head of the table: noodle cup standing on it
    c.rect(478, 530, 546, 640, (200, 60, 55))
    c.rect(472, 518, 552, 536, (225, 80, 70))
    c.ellipse(512, 520, 40, 10, (240, 110, 95))
    # noodle strands poking out like wild hair
    for dx, hgt in ((-24, 26), (-8, 34), (10, 28), (26, 20)):
        c.thick_line(512 + dx, 522, 512 + dx + 6, 522 - hgt, 5, (250, 220, 140))
    eyes(c, 512, 584, 16, 7, (0, 1))

    # ---- cake slice hiding behind a jar, right side ----
    # cake slice, leaning out from behind the jar (clearly visible)
    c.poly([(730, 880), (824, 880), (824, 780), (730, 820)], (250, 235, 210))
    c.poly([(730, 820), (824, 780), (824, 752), (730, 792)], (235, 90, 110))
    c.poly([(730, 792), (824, 752), (824, 726), (730, 766)], (250, 235, 210))
    c.circle(738, 762, 9, (220, 40, 70))
    # two nervous cake eyes peeking out
    c.circle(766, 812, 11, (255, 255, 255))
    c.circle(769, 813, 6, (20, 20, 30))
    c.circle(792, 806, 11, (255, 255, 255))
    c.circle(795, 807, 6, (20, 20, 30))
    # jar in front, doing the hiding
    c.rect(822, 700, 908, 880, (120, 160, 190))
    c.rect(822, 700, 908, 716, (90, 125, 155))
    c.ellipse(865, 702, 43, 10, (150, 190, 215))
    c.rect(834, 730, 896, 800, (235, 228, 200))
    eyes(c, 865, 760, 16, 6, (0, 0))

    # ---- pickles' poker game, bottom centre-right on the floor ----
    # pickle jar
    c.rect(600, 760, 695, 880, (90, 140, 70))
    c.ellipse(648, 762, 48, 10, (120, 170, 95))
    c.rect(600, 760, 695, 776, (200, 170, 90))
    # pickles inside
    c.ellipse(630, 816, 13, 28, (60, 110, 45))
    c.ellipse(666, 824, 13, 28, (70, 125, 50))
    eyes(c, 648, 810, 15, 5, (0, 1))
    # cards on the floor in front of the jar
    c.poly([(520, 900), (560, 892), (568, 922), (528, 930)], (250, 248, 240))
    c.circle(544, 910, 6, (200, 40, 50))
    c.poly([(706, 906), (746, 900), (752, 928), (712, 934)], (250, 248, 240))
    c.circle(729, 916, 6, (30, 30, 40))
    # poker chips
    for cx, col in ((566, (200, 40, 50)), (588, (240, 240, 235)),
                    (706, (40, 90, 180))):
        c.circle(cx, 940, 13, col)
        c.circle(cx, 940, 6, (255, 255, 255))

    # ---- warm light pool over the meeting ----
    c.glow(512, 620, 240, (255, 214, 130), peak=0.14)

    # ---- cold moonlight edge: faint blue rim on the right ----
    c.blend_rect(920, 60, 954, 964, (120, 160, 220), 0.10)

    # ---- condensation speckles on the back wall (fixed seed) ----
    for _ in range(120):
        x = RNG.randint(90, 930)
        y = RNG.randint(80, 940)
        r = RNG.randint(1, 3)
        c.circle(x, y, r, (180, 200, 230), alpha=0.12)


def encode_png(c):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)
        raw.extend(c.buf[y * c.w * 3:(y + 1) * c.w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as f:
            pass
    except OSError:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "output")
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
    c = Canvas(W, H)
    draw(c)
    data = encode_png(c)
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
