"""Draw 3 A.M. IDEA BAKERY shopfront, 600x800 portrait PNG.

Python 3 standard library only: own shape renderer, own vector
lettering, own PNG encoder. Concept: ChatGPT Work GPT-6.3 Astra
Medium ranked it first; drawing program designed with Codex web
GPT-6.3 Astra High, rewritten and adapted in-session (output goes
to MAKEFUN_OUTPUT_DIR/entry.png in the grader, ./entry.png locally).
"""

import math
import os
import struct
import zlib
from pathlib import Path

# Real shop number from runbynobody.com/street, opened 26 Dec 2026
# after JURAGAN Gas on the approved preview.
SHOP_NUMBER = "196"

W, H, S = 600, 800, 4  # supersampling for smooth edges
width, height = W * S, H * S
pixels = [bytearray(width * 3) for _ in range(height)]


def mix(a, b, t):
    return bytes(round(u + (v - u) * t) for u, v in
                 zip(bytes.fromhex(a), bytes.fromhex(b))).hex()


def span(y, left, right, color):
    a, b = max(0, round(left * S)), min(width, round(right * S))
    if b > a and 0 <= y < height:
        pixels[y][3 * a:3 * b] = bytes.fromhex(color) * (b - a)


def box(x, y, w, h, r, color):
    r = min(r, w / 2, h / 2)
    for j in range(round(y * S), round((y + h) * S)):
        d = max(0, abs((j + .5) / S - y - h / 2) - h / 2 + r)
        inset = r - math.sqrt(max(0, r * r - d * d))
        span(j, x + inset, x + w - inset, color)


def oval(x, y, rx, ry, color):
    for j in range(round((y - ry) * S), round((y + ry) * S)):
        dx = rx * math.sqrt(max(0, 1 - (((j + .5) / S - y) / ry) ** 2))
        span(j, x - dx, x + dx, color)


def dot(x, y, r, c):
    oval(x, y, r, r, c)


def poly(points, color):
    rows = {}
    for (x, y), (u, v) in zip(points, points[1:] + points[:1]):
        if y > v:
            x, y, u, v = u, v, x, y
        for j in range(math.ceil(S * y - .5), math.ceil(S * v - .5)):
            rows.setdefault(j, []).append(x + ((j + .5) / S - y) * (u - x) / (v - y))
    for j, xs in rows.items():
        xs.sort()
        for left, right in zip(xs[::2], xs[1::2]):
            span(j, left, right, color)


def line(x, y, u, v, weight, color):
    r = weight / 2
    k = r / (math.hypot(u - x, v - y) or 1)
    a, b = (y - v) * k, (u - x) * k
    poly([(x + a, y + b), (x - a, y - b), (u - a, v - b), (u + a, v + b)], color)
    dot(x, y, r, color)
    dot(u, v, r, color)


def curve(start, *segments):
    points = [start]
    for seg in segments:
        if len(seg) == 2:
            points.append(seg)
            continue
        x, y = points[-1]
        a, b, c, d, u, v = seg
        for i in range(1, 25):
            t = i / 24
            s = 1 - t
            points.append((s**3 * x + 3 * s * s * t * a + 3 * s * t * t * c + t**3 * u,
                           s**3 * y + 3 * s * s * t * b + 3 * s * t * t * d + t**3 * v))
    return points


def png(path):
    def chunk(name, data):
        return (struct.pack(">I", len(data)) + name + data
                + struct.pack(">I", zlib.crc32(name + data)))

    raw = bytearray()
    count = S * S
    for y in range(0, height, S):
        raw.append(0)
        sums = list(map(sum, zip(*pixels[y:y + S])))
        for i in range(0, len(sums), 3 * S):
            for j in range(i, i + 3):
                raw.append((sum(sums[j:j + 3 * S:3]) + count // 2) // count)
    header = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.chmod(path, 0o644)


# Vector lettering on a 10x14 grid, hex coordinate pairs,
# slashes separate contours (holes inside letters).
GLYPHS = {
    "A": "0e 30 70 ae 7e 7b 3b 3e / 48 54 68",
    "B": "00 70 a3 a5 87 a9 ab 7e 0e / 33 63 74 65 35 / 38 68 79 7a 6b 3b",
    "D": "00 70 a3 ab 7e 0e / 33 63 74 7a 6b 3b",
    "E": "00 a0 a3 33 35 85 88 38 3b ab ae 0e",
    "F": "00 a0 a3 33 36 86 89 39 3e 0e",
    "H": "00 30 35 75 70 a0 ae 7e 78 38 3e 0e",
    "I": "00 40 4e 0e",
    "K": "00 30 36 70 a0 67 ae 7e 49 3a 3e 0e",
    "L": "00 30 3b 9b 9e 0e",
    "M": "00 30 65 90 c0 ce 9e 96 6b 36 3e 0e",
    "R": "00 70 a3 a6 78 ae 7e 49 39 3e 0e / 33 63 74 75 66 36",
    "S": "20 80 a2 a4 74 73 33 35 87 a9 ac 8e 2e 0c 0a 3a 3b 7b 79 27 05 02",
    "Y": "00 30 55 70 a0 78 7e 3e 38",
    ".": "0b 3b 3e 0e",
    "-": "06 76 79 09",
    "0": "20 80 a2 ac 8e 2e 0c 02 / 33 73 7b 3b",
    "1": "03 40 70 7b ab ae 0e 0b 4b 44 06",
    "2": "02 20 80 a2 a6 39 3b ab ae 0e 08 75 73 33 35 05",
    "3": "02 20 80 a2 a5 87 a9 ac 8e 2e 0c 0a 3a 3b 7b 78 48 45 75 73 33 34 04",
    "4": "08 50 90 98 a8 ab 9b 9e 6e 6b 0b / 38 68 63",
    "5": "00 a0 a3 33 35 85 a7 ac 8e 2e 0c 0a 3a 3b 7b 78 08",
    "6": "02 20 80 a2 a4 74 73 33 36 86 a8 ac 8e 2e 0c / 39 79 7b 3b",
    "7": "00 a0 a3 5e 2e 73 03",
    "8": "20 80 a2 a5 87 a9 ac 8e 2e 0c 09 27 05 02 / 33 73 75 35 / 38 78 7b 3b",
    "9": "02 20 80 a2 ac 8e 2e 0c 0a 3a 3b 7b 78 28 06 / 33 73 75 35",
}


def label(text, cx, top, w, h, color, gap=1.65):
    paths = []
    cursor = 0
    for ch in text:
        if ch == " ":
            cursor += 4
            continue
        contours = [[(int(p[0], 16), int(p[1], 16)) for p in part.split()]
                    for part in GLYPHS[ch].split("/")]
        outline = []
        for ring in contours:
            outline.extend([(cursor + x, y) for x, y in ring + [ring[0]]])
            outline.append(outline[0])
        paths.append(outline)
        cursor += max(x for x, y in contours[0]) + gap
    for path in paths:
        poly([(cx - w / 2 + x * w / (cursor - gap), top + y * h / 14)
              for x, y in path], color)


ink = "140f2b"
navy = "241d40"
wine = "622739"
gold = "ffb738"
lemon = "ffe473"
cream = "fff5cb"
mint = "a3f8dc"
aqua = "42c9bb"
teal = "157486"


def star(x, y, r, color):
    poly([(x + r * u, y + r * v) for u, v in
          [(0, -1.3), (.23, -.25), (1, 0), (.23, .25),
           (0, 1.3), (-.23, .25), (-1, 0), (-.23, -.25)]], color)


def scene():
    for y in range(690):
        sky = mix("111033", "594176", (y / 690) ** 1.3)
        box(0, y, 600, 1, 0, sky)
        for cx, cy in ((169, 146), (428, 167)):
            for radius in range(146, 55, -2):
                if abs(y - cy) < radius:
                    dx = math.sqrt(radius ** 2 - (y - cy) ** 2)
                    color = mix(sky, "ff7830", .62 * ((146 - radius) / 90) ** 2)
                    box(cx - dx, y, 2 * dx, 1, 0, color)
    for x, y, r in [(48, 64, 2), (97, 32, 1.5), (278, 43, 2), (356, 72, 2),
                    (417, 26, 2), (552, 98, 2), (570, 188, 1.5), (60, 193, 2),
                    (24, 146, 1.5), (27, 302, 2), (577, 390, 2), (506, 54, 1.5)]:
        dot(x, y, r, "afaae9")
    for x, y, r in [(51, 126, 8), (324, 36, 7), (564, 145, 8),
                    (474, 46, 5), (301, 185, 5)]:
        star(x, y, r, cream)
    # pavement: bottom of the picture
    box(0, 684, 600, 116, 0, ink)
    box(0, 690, 600, 80, 0, "635883")
    box(0, 749, 600, 4, 0, "86759d")
    box(0, 753, 600, 4, 0, "3b345b")
    box(0, 770, 600, 5, 0, "a394b4")
    box(0, 775, 600, 25, 0, "40395e")
    for x in (75, 225, 375, 525):
        line(x, 691, x + (x - 300) * .25, 749, 4, "3b345b")
    for x in (103, 301, 498):
        line(x, 757, x, 769, 4, "3b345b")
        box(x - 2, 775, 4, 25, 0, "2a2649")
    oval(300, 712, 284, 27, "292144")
    poly([(402, 711), (513, 711), (562, 770), (354, 770)], "c47b72")
    poly([(418, 711), (497, 711), (529, 770), (386, 770)], "ffb768")


def toast(x, y, angle):
    a = math.radians(angle)
    co, si = math.cos(a), math.sin(a)

    def p(u, v):
        return x + co * u - si * v, y + si * u + co * v

    def shape(points, color, scale=1, dy=0):
        poly([p(u * scale, v * scale + dy) for u, v in points], color)

    def stroke(u, v, m, n, w, c):
        line(*p(u, v), *p(m, n), w, c)

    for u, v, m, n in [(-102, -12, -116, -16), (-97, -61, -111, -71),
                       (-57, -90, -65, -104), (0, -100, 0, -117),
                       (57, -90, 65, -104), (97, -61, 111, -71),
                       (102, -12, 116, -16)]:
        stroke(u, v, m, n, 6, gold)
    bread = curve((-68, 150), (-68, 0),
                  (-105, -24, -86, -83, 0, -83),
                  (86, -83, 105, -24, 68, 0), (68, 150))
    for size, dy, c in [(1.04, 0, ink), (.965, 0, "b64d2d"), (.94, -2, "fc8a2e"),
                        (.84, 0, "823136"), (.786, 0, lemon), (.77, 4, "ffbd42")]:
        shape(bread, c, size, dy)
    for u, v, r in [(-52, -21, 4), (-44, -30, 2), (49, -28, 3), (-41, 39, 3),
                    (40, 50, 4), (44, 39, 2), (-37, 59, 2)]:
        dot(*p(u, v), r, "e47b28")
    dot(*p(0, -5), 49, "ffda47")  # bulb glow
    bulb = curve((-17, 38), (-17, 23, -37, 21, -37, -7),
                 (-37, -57, 37, -57, 37, -7), (37, 21, 17, 23, 17, 38))
    shape(bulb, "8d3a20", 1.08)
    shape(bulb, "fff479", .95)
    shape(bulb, "fffddb", .78)
    for u, v, m, n in [(-15, -3, 0, 12), (0, 12, 15, -3), (0, 12, 0, 33)]:
        stroke(u, v, m, n, 5, "f2861e")
    dot(*p(0, 52), 10, ink)
    for v in (37, 48):
        stroke(-14, v, 14, v, 15, ink)
        stroke(-13, v - 1, 13, v - 1, 6, mint)


def roof():
    box(36, 217, 528, 145, 56, ink)
    box(43, 224, 514, 144, 51, mint)
    box(49, 230, 502, 137, 48, aqua)
    for x in (187, 413):
        box(x - 102, 233, 204, 26, 13, mint)
        box(x - 102, 230, 204, 25, 12, ink)
        box(x - 94, 236, 188, 13, 7, "da502b")
    toast(169, 146, -11)
    toast(428, 167, 9)
    for x in (187, 413):  # slot front lips hide toast bottoms
        box(x - 100, 247, 200, 11, 5, ink)
        box(x - 102, 255, 204, 8, 4, mint)


def facade():
    for x in (83, 452):
        box(x, 688, 65, 39, 10, ink)
        box(x + 7, 699, 51, 20, 6, "423355")
    box(36, 256, 528, 457, 49, ink)
    box(43, 263, 514, 442, 43, teal)
    box(43, 263, 514, 429, 40, aqua)
    box(47, 263, 506, 420, 38, "70e5cc")
    box(51, 273, 498, 409, 35, aqua)
    # sign panel, name huge, two lines, no slogan
    box(56, 280, 488, 194, 27, teal)
    box(56, 273, 488, 194, 27, ink)
    box(63, 280, 474, 180, 21, cream)
    box(67, 284, 466, 172, 18, navy)
    for x in (127, 473):
        star(x, 326, 16, gold)
        for side in (-1, 1):
            line(x + 23 * side, 326, x + 36 * side, 326, 4, "f18445")
    label("3 A.M.", 300, 301, 234, 55, "bd492e")
    label("3 A.M.", 300, 297, 234, 55, lemon)
    label("IDEA BAKERY", 300, 376, 435, 67, "d94a37")
    label("IDEA BAKERY", 300, 371, 435, 67, cream)


def oven():
    box(58, 487, 244, 194, 26, teal)
    box(58, 481, 244, 194, 26, ink)
    box(66, 489, 228, 178, 19, "594062")
    box(71, 494, 218, 168, 16, navy)
    box(78, 514, 204, 139, 13, ink)
    box(84, 520, 192, 127, 9, "cb4230")
    box(84, 535, 192, 102, 8, "ff8031")
    oval(180, 594, 91, 41, gold)
    line(99, 637, 261, 637, 6, "ff6727")
    line(99, 637, 261, 637, 2, lemon)
    box(96, 615, 168, 15, 6, ink)
    box(102, 618, 156, 4, 2, "c98669")
    poly(curve((109, 613), (109, 546, 251, 546, 251, 613)), wine)
    poly(curve((115, 610), (115, 555, 245, 555, 245, 610)), "e27024")
    poly(curve((116, 603), (125, 557, 235, 557, 244, 603)), lemon)
    poly(curve((121, 603), (130, 566, 232, 566, 239, 603)), gold)
    for x, y in [(152, 578), (183, 572), (214, 578)]:
        poly(curve((x, y), (x - 9, y + 1, x - 18, y + 12, x - 15, y + 21),
                   (x - 7, y + 20, x + 1, y + 7, x, y)), "b8492d")
    label("HALF-BAKED IDEAS", 180, 536, 172, 17, wine, 2)
    for x in (87, 248):
        box(x, 492, 25, 37, 7, ink)
    box(71, 494, 218, 29, 13, ink)
    box(77, 500, 206, 17, 8, "e28e60")
    box(78, 500, 204, 11, 5, cream)
    for y, angle in [(548, -.75), (629, .61)]:  # toaster knobs
        for i in range(-4, 5):
            a = i * .45
            dot(338 + 28 * math.sin(a), y - 28 * math.cos(a), 2.1, ink)
        dot(338, y + 4, 24, teal)
        dot(338, y, 23, ink)
        dot(338, y, 17, "dc7757")
        dot(338, y - 2, 15, cream)
        line(338, y, 338 + 13 * math.sin(angle), y - 13 * math.cos(angle), 5, ink)
    dot(338, 493, 10, ink)
    dot(338, 493, 6, "ff5439")
    dot(336, 491, 2, lemon)


def door():
    box(375, 481, 165, 238, 22, ink)
    box(382, 488, 151, 224, 15, teal)
    box(388, 494, 139, 216, 11, navy)
    box(395, 501, 125, 146, 8, "f77a39")
    box(395, 509, 125, 133, 7, lemon)
    box(395, 524, 125, 100, 3, "fff0ab")
    number = str(SHOP_NUMBER)
    if not number or any(c not in "0123456789" for c in number):
        raise ValueError("SHOP_NUMBER must contain only decimal digits")
    label(number, 457.5, 535, min(108, 55 * len(number)), 78, ink, 2.1)
    box(400, 663, 84, 31, 5, teal)
    box(404, 667, 76, 23, 3, navy)
    dot(505, 666, 14, ink)
    dot(505, 666, 10, "ff9837")
    dot(503, 664, 7, lemon)
    box(362, 705, 191, 22, 6, ink)
    box(368, 710, 179, 11, 3, "9f6380")
    box(368, 710, 179, 5, 2, "ffd699")


if __name__ == "__main__":
    scene()
    roof()
    facade()
    oven()
    door()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "."))
    out_dir.mkdir(parents=True, exist_ok=True)
    png(out_dir / "entry.png")
    print("3 A.M. IDEA BAKERY", W, "x", H, "->", out_dir / "entry.png")
