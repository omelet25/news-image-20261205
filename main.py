#!/usr/bin/env python3
"""THE WORLD IN ONE DAY — a one-page newspaper of Saturday 5 December 2026.

Renders a 1024x1024 front page (drawn internally at 4096x4096 and
box-downsampled) and writes it as entry.png into MAKEFUN_OUTPUT_DIR.
Pure standard library. All glyph outlines (subsets of the DejaVu Serif
and DejaVu Sans families, free fonts) are embedded below as data, so the
program reads no file besides its own output path.
"""

import base64
import math
import os
import zlib
from array import array

# ---------------------------------------------------------------- fonts
# Font order: 0 = DejaVu Serif Bold, 1 = DejaVu Sans,
#             2 = DejaVu Sans Bold, 3 = DejaVu Serif.
SERIF_BOLD, SANS, SANS_BOLD, SERIF = 0, 1, 2, 3
_UPEM = 2048

_FONT_B64 = (
    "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"
)


def _read_varint(buf, pos):
    value = 0
    shift = 0
    while True:
        b = buf[pos]
        pos += 1
        value |= (b & 0x7F) << shift
        if not (b & 0x80):
            return value, pos
        shift += 7


def _unzigzag(v):
    return (v >> 1) ^ -(v & 1)


def _decode_fonts():
    raw = zlib.decompress(base64.b64decode(_FONT_B64))
    fonts = []
    pos = 0
    for _ in range(4):
        count, pos = _read_varint(raw, pos)
        glyphs = {}
        prev_cp = 0
        for _ in range(count):
            delta, pos = _read_varint(raw, pos)
            cp = prev_cp + delta
            prev_cp = cp
            adv, pos = _read_varint(raw, pos)
            ncont, pos = _read_varint(raw, pos)
            contours = []
            for _ in range(ncont):
                npts, pos = _read_varint(raw, pos)
                pts = []
                x = y = 0
                for _ in range(npts):
                    dx, pos = _read_varint(raw, pos)
                    dy, pos = _read_varint(raw, pos)
                    on, pos = _read_varint(raw, pos)
                    x += _unzigzag(dx)
                    y += _unzigzag(dy)
                    pts.append((x, y, on))
                contours.append(pts)
            glyphs[cp] = (adv, contours)
        fonts.append(glyphs)
    return fonts


_FONTS = _decode_fonts()
_SPACE_ADV = {f: _FONTS[f][0x20][0] for f in range(4)}


def _glyph(font, ch):
    g = _FONTS[font].get(ord(ch))
    if g is None:
        g = _FONTS[font][0x3F]  # '?'
    return g


def _contour_poly(pts, scale):
    """Flatten one TrueType contour (font units) into a polygon in
    internal pixels (y down)."""
    n = len(pts)
    if n < 2:
        return []
    p = [(x * scale, -y * scale, on) for (x, y, on) in pts]
    if p[0][2]:
        start = (p[0][0], p[0][1])
        order = p[1:]
    elif p[-1][2]:
        start = (p[-1][0], p[-1][1])
        order = p[:-1]
    else:
        start = ((p[0][0] + p[-1][0]) / 2.0, (p[0][1] + p[-1][1]) / 2.0)
        order = p[:]
    poly = [start]
    cur = start
    i = 0
    m = len(order)
    while i < m:
        q = order[i]
        if q[2]:
            poly.append((q[0], q[1]))
            cur = (q[0], q[1])
            i += 1
        else:
            if i + 1 < m:
                r = order[i + 1]
                if r[2]:
                    end = (r[0], r[1])
                    i += 2
                else:
                    end = ((q[0] + r[0]) / 2.0, (q[1] + r[1]) / 2.0)
                    i += 1
            else:
                end = start
                i += 1
            steps = 6
            for k in range(1, steps + 1):
                t = k / steps
                u = 1.0 - t
                poly.append((
                    u * u * cur[0] + 2 * u * t * q[0] + t * t * end[0],
                    u * u * cur[1] + 2 * u * t * q[1] + t * t * end[1],
                ))
            cur = end
    return poly


def _spans_for(font, ch, size_i):
    """Scanline spans of a glyph at internal em size_i.
    Returns (advance_i, [(row_offset, x0, x1), ...]) with coordinates in
    internal pixels relative to the baseline origin."""
    adv, contours = _glyph(font, ch)
    scale = size_i / _UPEM
    polys = []
    for contour in contours:
        poly = _contour_poly(contour, scale)
        if len(poly) >= 2:
            polys.append(poly)
    edges = []
    for poly in polys:
        for i in range(len(poly)):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % len(poly)]
            if y0 != y1:
                edges.append((x0, y0, x1, y1))
    spans = []
    if edges:
        ymin = int(math.floor(min(min(e[1], e[3]) for e in edges)))
        ymax = int(math.ceil(max(max(e[1], e[3]) for e in edges)))
        for row in range(ymin, ymax):
            yc = row + 0.5
            hits = []
            for (x0, y0, x1, y1) in edges:
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    x = x0 + (yc - y0) * (x1 - x0) / (y1 - y0)
                    hits.append((x, 1 if y1 > y0 else -1))
            if not hits:
                continue
            hits.sort()
            wind = 0
            prev = None
            for (x, d) in hits:
                if prev is not None and wind != 0 and x > prev:
                    spans.append((row, prev, x))
                wind += d
                prev = x
    return adv * scale, spans


_SPAN_CACHE = {}


def _glyph_spans(font, ch, size_i):
    key = (font, ch, size_i)
    got = _SPAN_CACHE.get(key)
    if got is None:
        got = _spans_for(font, ch, size_i)
        _SPAN_CACHE[key] = got
    return got


# ------------------------------------------------------- framebuffer
W = H = 4096          # internal resolution
SS = 4                # supersampling factor (4096 -> 1024)
FB = bytearray(W * H * 3)
_INK_CACHE = {}


def _ink(color):
    b = _INK_CACHE.get(color)
    if b is None:
        b = bytes(color)
        _INK_CACHE[color] = b
    return b


def _span_fill(row, x0, x1, color, clip):
    """Fill internal pixels [x0, x1) on a row (float bounds, pixel-centre
    rule), clipped to clip=(cx0, cy0, cx1, cy1) in internal pixels."""
    if row < clip[1] or row >= clip[3]:
        return
    p0 = int(math.ceil(x0 - 0.5))
    p1 = int(math.ceil(x1 - 0.5))
    if p0 < clip[0]:
        p0 = clip[0]
    if p1 > clip[2]:
        p1 = clip[2]
    if p1 <= p0:
        return
    base = row * (W * 3)
    FB[base + p0 * 3: base + p1 * 3] = _ink(color) * (p1 - p0)


FULL = (0, 0, W, H)


def fill_rect(x, y, w, h, color, clip=FULL):
    """Filled rectangle in final (1024-scale) coordinates."""
    ix0 = max(int(round(x * SS)), clip[0])
    iy0 = max(int(round(y * SS)), clip[1])
    ix1 = min(int(round((x + w) * SS)), clip[2])
    iy1 = min(int(round((y + h) * SS)), clip[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return
    rowbytes = _ink(color) * (ix1 - ix0)
    for row in range(iy0, iy1):
        base = row * (W * 3)
        FB[base + ix0 * 3: base + ix1 * 3] = rowbytes


def fill_polygon(points, color, clip=FULL):
    """Filled polygon (final coordinates, y down), nonzero winding."""
    pts = [(x * SS, y * SS) for (x, y) in points]
    edges = []
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        if y0 != y1:
            edges.append((x0, y0, x1, y1))
    if not edges:
        return
    ymin = max(int(math.floor(min(min(e[1], e[3]) for e in edges))), clip[1])
    ymax = min(int(math.ceil(max(max(e[1], e[3]) for e in edges))), clip[3])
    for row in range(ymin, ymax):
        yc = row + 0.5
        hits = []
        for (x0, y0, x1, y1) in edges:
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                x = x0 + (yc - y0) * (x1 - x0) / (y1 - y0)
                hits.append((x, 1 if y1 > y0 else -1))
        if not hits:
            continue
        hits.sort()
        wind = 0
        prev = None
        for (x, d) in hits:
            if prev is not None and wind != 0 and x > prev:
                _span_fill(row, prev, x, color, clip)
            wind += d
            prev = x


def fill_circle(cx, cy, r, color, clip=FULL):
    """Filled circle in final coordinates."""
    icx, icy, ir = cx * SS, cy * SS, r * SS
    y0 = max(int(math.floor(icy - ir)), clip[1])
    y1 = min(int(math.ceil(icy + ir)), clip[3])
    for row in range(y0, y1):
        dy = (row + 0.5) - icy
        half = math.sqrt(max(0.0, ir * ir - dy * dy))
        _span_fill(row, icx - half, icx + half, color, clip)


def stroke_line(x0, y0, x1, y1, width, color, clip=FULL):
    """Thick line segment in final coordinates."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length == 0:
        fill_circle(x0, y0, width / 2.0, color, clip)
        return
    nx, ny = -dy / length * width / 2.0, dx / length * width / 2.0
    fill_polygon([
        (x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
        (x1 - nx, y1 - ny), (x0 - nx, y0 - ny),
    ], color, clip)
    fill_circle(x0, y0, width / 2.0, color, clip)
    fill_circle(x1, y1, width / 2.0, color, clip)


# ------------------------------------------------------------- text
def trk(size):
    """Letter tracking (final px) by font size. DejaVu's tightest
    glyph pairs (r-t, K-r, ...) nearly touch at small sizes; tracking
    keeps every adjacent pair separated by more than 1 final pixel
    after downsampling (verified by measurement)."""
    if size <= 8.8:
        return 1.3
    if size <= 10.5:
        return 1.25
    if size <= 16:
        return 1.05
    if size <= 30:
        return 0.9
    return 0.5


def text_width(text, font, size, spacing=None):
    """Width in final pixels."""
    if spacing is None:
        spacing = trk(size)
    size_i = size * SS
    total = 0.0
    for ch in text:
        if ch == " ":
            total += _SPACE_ADV[font] * size_i / _UPEM
        else:
            adv, _ = _glyph_spans(font, ch, int(round(size_i)))
            total += adv
    if text:
        total += spacing * SS * (len(text) - 1)
    return total / SS


def draw_text(x, y, text, font, size, color, spacing=None, align="left",
              clip=FULL):
    """Draw text with baseline at y (final coordinates)."""
    if spacing is None:
        spacing = trk(size)
    if align != "left":
        w = text_width(text, font, size, spacing)
        if align == "center":
            x -= w / 2.0
        elif align == "right":
            x -= w
    size_i = int(round(size * SS))
    scale = size_i / _UPEM
    pen = x * SS
    base_row = int(round(y * SS))
    spc = spacing * SS
    for ch in text:
        if ch == " ":
            pen += _SPACE_ADV[font] * scale + spc
            continue
        adv, spans = _glyph_spans(font, ch, size_i)
        for (row_off, x0, x1) in spans:
            _span_fill(base_row + row_off, pen + x0, pen + x1, color, clip)
        pen += adv + spc
    return (pen - spc) / SS if text else x


def fit_text(text, font, size, max_w, spacing=None):
    """Truncate with an ellipsis so the text fits max_w final pixels."""
    if spacing is None:
        spacing = trk(size)
    if text_width(text, font, size, spacing) <= max_w:
        return text
    ell = "…"
    while text and text_width(text + ell, font, size, spacing) > max_w:
        text = text[:-1]
    return text + ell if text else ell


def wrap_text(text, font, size, max_w, spacing=None):
    """Greedy word wrap into lines of at most max_w final pixels."""
    if spacing is None:
        spacing = trk(size)
    lines = []
    cur = ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, font, size, spacing) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------- downsample + PNG
def _downsample_plane(plane):
    """Box-average one 4096x4096 byte plane down to 1024x1024 bytes.
    Uses wide-integer lane arithmetic: each byte is spread into a 16-bit
    lane so four rows and four columns can be summed without carries."""
    out = bytearray(1024 * 1024)
    for band in range(1024):
        acc = 0
        for r in range(4):
            row = plane[(band * 4 + r) * W:(band * 4 + r) * W + W]
            lanes = bytearray(8192)
            lanes[0::2] = row
            acc += int.from_bytes(lanes, "little")
        acc = acc + (acc >> 16) + (acc >> 32) + (acc >> 48)
        raw = array("H")
        raw.frombytes(acc.to_bytes(8192, "little"))
        vals = raw[0::4]
        base = band * 1024
        out[base:base + 1024] = bytes((v + 8) >> 4 for v in vals)
    return out


def downsample():
    """Return the 1024x1024 RGB image as bytes."""
    planes = []
    for c in range(3):
        plane = bytearray(W * H)
        plane[:] = FB[c::3]
        planes.append(_downsample_plane(bytes(plane)))
    out = bytearray(1024 * 1024 * 3)
    for c in range(3):
        out[c::3] = planes[c]
    return bytes(out)


def write_png(path, rgb, width=1024, height=1024):
    def chunk(tag, data):
        body = tag + data
        return (len(data).to_bytes(4, "big") + body
                + (zlib.crc32(body) & 0xFFFFFFFF).to_bytes(4, "big"))

    ihdr = (width.to_bytes(4, "big") + height.to_bytes(4, "big")
            + bytes([8, 2, 0, 0, 0]))
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ content
# Colours
PAPER = (247, 243, 234)
CARD = (253, 251, 245)
INK = (26, 26, 26)
NAVY = (20, 38, 76)
NAVY_D = (13, 24, 48)
RED = (163, 22, 33)
GOLD = (176, 141, 42)
GRAY = (84, 82, 74)
HAIR = (178, 168, 144)
CHIP_BG = (232, 226, 210)

# Top cards: (number, region tag, headline, summary, source, art key)
TOP_LEAD = (
    1, "AMERICAS — TEXAS",
    "U.S. Army Executes Fort Hood Gunman, First Since 1961",
    "Former major Nidal Hasan, 56, was executed by a firing squad at "
    "Fort Hood for the 2009 shooting that killed 13 and wounded more "
    "than 30. The Supreme Court cleared the way less than an hour "
    "before; 55 victims and relatives witnessed.",
    "CNN / AP / AL JAZEERA", "flag",
)
TOP_SIDE = (
    12, "ASIA — INDIA",
    "SpiceJet Grounds All Scheduled Flights for Six Days",
    "The cash-strapped airline halted scheduled services from 5 to "
    "10 December, keeping only charter flights, as a $129 million UK "
    "lease claim and soaring fuel costs bite.",
    "TIMES OF INDIA / THE HINDU BUSINESSLINE", "plane",
)
TOP_ROW_B = [
    (2, "ASIA — CHINA",
     "Truck Fire in Fujian Tunnel Kills 26",
     "A truck burst into flames in a Fujian highway tunnel, killing "
     "at least 26 people, state media said.",
     "STATE MEDIA", "tunnel"),
    (3, "ASIA — INDONESIA",
     "Papua Riots Kill 62; 11,000 Flee",
     "Unrest sparked by a false report killed 62 in Papua — 64 "
     "nationwide — and displaced more than 11,000.",
     "REUTERS / NHK", "islands"),
    (4, "EUROPE — RUSSIA",
     "Blast at Sarov Nuclear Centre Kills Five",
     "Five people died in a munitions explosion at Russia's nuclear "
     "weapons research centre in Sarov.",
     "AFP", "burst"),
    (5, "EUROPE — UKRAINE",
     "Ukraine Orders All-Day Power Cuts",
     "Ukrenergo imposed round-the-clock outages across most regions "
     "after Russian strikes on the grid.",
     "INTERFAX-UKRAINE / UKRENERGO", "bolt"),
]
TOP_ROW_C = [
    (6, "EUROPE — UKRAINE",
     "Missile Hits Kyiv Shopping Centre, Four Dead",
     "A Russian missile struck the Oasis shopping centre in Kyiv, "
     "killing four people and wounding 12.",
     "REUTERS", "city"),
    (7, "AFRICA — THE GAMBIA",
     "Gambia Votes as Barrow Seeks Third Term",
     "1.14 million voters cast marbles — the country's unique ballot "
     "— at 1,773 polling stations.",
     "AL JAZEERA / REUTERS / AFP", "marbles"),
    (11, "MIDDLE EAST — QATAR",
     "Doha Forum Opens on “Redefining Global Trust”",
     "Qatar's Amir opened the 24th Forum: 6,750 participants from "
     "126 countries; Guterres honoured.",
     "QNA / GULF TIMES", "skyline"),
    (13, "ASIA — CHINA · SPACE",
     "Tianwen-2 Samples Asteroid Kamo’oalewa",
     "China's probe sampled near-Earth asteroid 2016 HO3, the "
     "smallest body ever sampled; back in 2027.",
     "NEWS OBSERVATORY", "space"),
]

# Briefs: (number, headline, summary, source)
BRIEFS = [
    (8, "Houthi Missile Aimed at Riyadh Downed",
     "Third night running: Saudi-led defences downed a missile and a drone over the capital.",
     "REUTERS"),
    (9, "Separatists Seize 30 Hostages at Reko Diq Mine",
     "Militants took workers hostage, incl. two Australians, at Pakistan's copper-gold giant.",
     "HORIZON"),
    (10, "U.S. F-16 Down Near Hormuz; Pilot Rescued",
     "The jet crashed on Friday; a U.S. drone boat pulled the pilot from the sea off Oman.",
     "MANILA TIMES"),
    (14, "Riyadh Announces Military Response to Houthis",
     "Saudi Arabia vowed escalation to protect civilians; a missile hit Farasan Island's pier.",
     "REUTERS"),
    (15, "Tanker Attacked Near Fujairah",
     "The attack added to renewed uncertainty over Red Sea and Gulf shipping routes.",
     "OPEN CHRONICLE"),
    (16, "Bolton Sentenced to Six Months in Prison",
     "The former U.S. national security adviser was sentenced in the documents case.",
     "HORIZON"),
    (17, "U.S. Payrolls Flat; Jobless Rate Falls to 4.0%",
     "Employers shed 6,000 jobs in November, yet unemployment eased to 4.0%.",
     "BLS"),
    (18, "Trump Renews Push for $1.5tn Defence Budget",
     "The president defended his foreign policy in a Reagan Library speech.",
     "AP"),
    (19, "Waltz Named White House Press Secretary",
     "Mike Waltz moves from the UN ambassador role to the podium on January 1.",
     "HORIZON"),
    (20, "Wall Street Ends the Week Sharply Lower",
     "The S&P 500 fell 1.5% and the Nasdaq 2.4% as the AI hardware crunch weighed.",
     "MARKET DATA"),
    (21, "Nvidia Admits Control Failures",
     "The chipmaker cited internal control gaps; Trump publicly defended CEO Huang.",
     "AFP"),
    (22, "Belgium's De Wever Calls Talks for Monday",
     "Budget pressure threatens to bring down the government in Brussels.",
     "REUTERS"),
    (23, "AfD Seeks First State Premier",
     "The far-right party aims for a political milestone in Saxony-Anhalt.",
     "REUTERS"),
    (24, "Japan Scrambles Jets Near Senkaku Islands",
     "A Russian frigate's helicopter flew near the islands — a first in over 10 years.",
     "JAPAN TIMES"),
    (25, "Japan Eyes ¥70 Trillion Defence Budget",
     "The five-year plan sits at the heart of a revision of the three security documents.",
     "JIJI PRESS"),
    (26, "Kim Jong Un Returns Home from China",
     "The North Korean leader arrived back in Pyongyang after his trip, AFP said.",
     "AFP"),
    (27, "23 Migrants Die off Tunisia, Four Children",
     "The latest Mediterranean crossing disaster struck off the Tunisian coast.",
     "HORIZON"),
    (28, "$40 HIV Prevention Drug Reaches Zambia",
     "Twice-yearly lenacapavir, nearly 100% effective, arrives via Global Fund, Unitaid.",
     "GLOBAL FUND"),
    (29, "Ethiopia Approves Constitutional Overhaul",
     "Abiy Ahmed is set to become executive president in 2027; secession right removed.",
     "MORNING BRIEF"),
    (30, "First Nuclear Ban Treaty Review Ends",
     "States parties in New York declared elimination the only guarantee against use.",
     "KYODO"),
    (31, "France, Britain Denounce Kremlin Disinformation",
     "Paris and London jointly condemned Moscow over a fabricated call incident.",
     "HORIZON"),
    (32, "WEF Board Offers Chair to Lagarde",
     "The outgoing ECB president was unanimously offered the Davos chair from 2027.",
     "NEWS OBSERVATORY"),
    (33, "MI6 Chief Warns of AI Risks at Doha",
     "He cited over 1.6 million Russian casualties since 2022 in the same remarks.",
     "NEWS OBSERVATORY"),
    (34, "Four Texas Deputies Wounded in Standoff",
     "The suspect died after the Houston-area standoff; four deputies were wounded.",
     "AP"),
    (35, "Brazil Court Lets Discord Streams Resume",
     "A court lifted the suspension imposed after a teenager's death.",
     "AFP"),
    (36, "Bird Flu Confirmed at Miyazaki Farm",
     "About 53,000 broiler chickens in Miyakonojo; Japan's seventh outbreak this season.",
     "XINHUA / MAFF"),
    (37, "Indonesia Touts $260bn Rare Earth Reserves",
     "The president announced reserves valued at more than $260 billion.",
     "OXUZ"),
    (38, "Gaza Humanitarian Emergency Deepens",
     "The emergency stayed among the day's gravest concerns as escalation widened.",
     "OPEN CHRONICLE"),
    (39, "Australia Beat New Zealand 85–65 for U15 Title",
     "A fourth straight FIBA Oceania U15 crown in Auckland; Samoa took bronze.",
     "FIBA"),
    (40, "Clayton Handed Baggy Green No. 474",
     "The Queensland batter debuts against New Zealand in Perth on December 9.",
     "IANS"),
]

NUMBERS = [
    ("26", "people killed in the Fujian tunnel truck fire"),
    ("64", "dead in the Papua–Kendari unrest"),
    ("1961", "year of the last U.S. military execution"),
    ("1,146,474", "registered voters in The Gambia"),
    ("6,750", "Doha Forum participants, 126 countries"),
    ("$40", "a year for the HIV prevention drug"),
    ("¥70 trillion", "Japan's planned 5-year defence budget"),
    ("53,000", "chickens at the Miyazaki bird-flu farm"),
]

CHIPS = [("EUROPE", 8), ("ASIA", 10), ("AMERICAS", 10),
         ("MIDDLE EAST", 6), ("AFRICA", 4), ("OCEANIA", 2)]

# Timeline: (hour as float, label, side) side: +1 label above, -1 below
TIMELINE = [
    (2.5, "02:30 — Japan scrambles jets", 1),
    (8.0, "08:00 — Polls open in The Gambia", -1),
    (10.62, "10:37 — Japan ¥70tn defence plan reported", 1),
    (17.0, "17:00 — Polls close in The Gambia", -1),
    (19.28, "19:17 — Hasan pronounced dead at Fort Hood", 1),
]

# Dotted world map: land column ranges per row.
# Grid: 90 columns x 35 rows; column c covers longitude -180+4c .. -176+4c,
# row r covers latitude 82-4r .. 78-4r (row 0 is the far north).
MAP_LAND = [
    [(8, 12), (33, 37), (53, 54), (57, 59)],
    [(6, 16), (30, 40), (47, 48), (55, 57), (62, 66), (70, 80)],
    [(5, 20), (31, 41), (50, 60), (64, 88)],
    [(0, 6), (8, 26), (33, 40), (47, 50), (52, 89)],
    [(0, 8), (10, 23), (28, 30), (40, 41), (47, 52), (53, 89)],
    [(1, 9), (11, 33), (44, 44), (47, 53), (54, 88)],
    [(12, 32), (44, 45), (48, 85)],
    [(13, 30), (45, 52), (53, 82)],
    [(14, 31), (44, 53), (55, 80), (81, 81)],
    [(13, 29), (44, 52), (60, 79)],
    [(13, 29), (44, 56), (58, 78), (79, 81)],
    [(12, 28), (44, 50), (53, 58), (60, 77), (78, 80)],
    [(12, 27), (42, 52), (53, 63), (68, 76)],
    [(13, 26), (40, 53), (54, 58), (62, 67), (69, 75)],
    [(11, 16), (39, 53), (54, 57), (62, 66), (69, 72)],
    [(11, 15), (38, 52), (62, 66), (68, 72)],
    [(10, 13), (37, 51), (63, 65), (69, 72), (74, 75)],
    [(36, 53), (64, 64), (69, 72), (74, 74)],
    [(24, 30), (37, 51), (68, 71), (70, 76)],
    [(24, 31), (38, 48), (69, 80)],
    [(25, 32), (39, 47), (70, 82)],
    [(25, 33), (39, 47), (74, 84)],
    [(25, 33), (40, 47), (78, 85)],
    [(26, 34), (41, 48), (74, 80)],
    [(26, 34), (41, 48), (71, 81)],
    [(27, 33), (42, 48), (70, 82)],
    [(27, 32), (43, 47), (70, 82)],
    [(28, 32), (43, 46), (71, 81)],
    [(28, 31), (73, 80), (85, 86)],
    [(28, 30), (85, 87)],
    [(28, 30), (84, 86)],
    [(28, 29)],
    [(28, 29)],
    [(28, 29)],
    [(28, 29)],
]

# Story pins: number -> (latitude, longitude, city)
PINS = {
    1: (31.1, -97.8), 2: (26.0, 118.0), 3: (-4.1, 138.9),
    4: (55.2, 43.3), 5: (50.4, 30.5), 6: (50.4, 30.5),
    7: (13.5, -16.6), 8: (24.7, 46.7), 9: (29.0, 62.3),
    10: (26.5, 56.3), 11: (25.3, 51.5), 12: (28.6, 77.2),
    13: (39.9, 116.4), 14: (16.7, 41.8), 15: (25.1, 56.3),
    16: (38.9, -77.0), 17: (38.9, -77.0), 18: (38.9, -77.0),
    19: (38.9, -77.0), 20: (40.7, -74.0), 21: (38.9, -77.0),
    22: (50.8, 4.4), 23: (52.1, 11.6), 24: (25.9, 123.5),
    25: (35.7, 139.7), 26: (39.0, 125.8), 27: (36.8, 10.2),
    28: (-15.4, 28.3), 29: (9.0, 38.7), 30: (40.7, -74.0),
    31: (48.9, 2.3), 32: (46.8, 9.8), 33: (51.5, -0.1),
    34: (29.8, -95.4), 35: (-15.8, -47.9), 36: (31.7, 131.4),
    37: (-6.2, 106.8), 38: (31.5, 34.5), 39: (-36.8, 174.8),
    40: (-31.9, 115.9),
}


# ------------------------------------------------------- illustrations
def _clip_rect(x, y, w, h):
    return (int(x * SS), int(y * SS), int((x + w) * SS), int((y + h) * SS))


def _star(cx, cy, r, color, clip):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    fill_polygon(pts, color, clip)


def art_flag(x, y, w, h, clip):
    fill_rect(x, y, w, h, NAVY_D, clip)
    _star(x + w * 0.30, y + h * 0.38, h * 0.30, GOLD, clip)
    _star(x + w * 0.52, y + h * 0.30, h * 0.16, GOLD, clip)
    _star(x + w * 0.14, y + h * 0.22, h * 0.13, GOLD, clip)
    band = h / 7.0
    for i in range(3):
        fill_rect(x, y + h - band * (2 * i + 1), w, band, PAPER, clip)
        fill_rect(x, y + h - band * (2 * i + 2), w, band, RED, clip)


def art_plane(x, y, w, h, clip):
    fill_rect(x, y, w, h, (216, 230, 240), clip)
    for (cx, cy, r) in [(0.16, 0.66, 0.10), (0.26, 0.70, 0.13),
                        (0.78, 0.24, 0.09), (0.88, 0.28, 0.11)]:
        fill_circle(x + w * cx, y + h * cy, w * r * 0.55, (244, 248, 250),
                    clip)
    body = [(0.08, 0.62), (0.30, 0.50), (0.62, 0.30), (0.88, 0.16),
            (0.94, 0.18), (0.70, 0.40), (0.44, 0.56), (0.20, 0.68),
            (0.10, 0.68)]
    fill_polygon([(x + w * a, y + h * b) for (a, b) in body],
                 (196, 60, 30), clip)
    wing = [(0.36, 0.52), (0.52, 0.70), (0.60, 0.70), (0.50, 0.48)]
    fill_polygon([(x + w * a, y + h * b) for (a, b) in wing],
                 (150, 40, 22), clip)
    tail = [(0.08, 0.62), (0.02, 0.48), (0.10, 0.46), (0.18, 0.58)]
    fill_polygon([(x + w * a, y + h * b) for (a, b) in tail],
                 (150, 40, 22), clip)


def art_tunnel(x, y, w, h, clip):
    fill_rect(x, y, w, h, (52, 54, 58), clip)
    cx, by = x + w / 2.0, y + h
    pts = [(cx - w * 0.34, by)]
    for i in range(1, 16):
        ang = math.pi - i * math.pi / 16.0
        pts.append((cx + w * 0.34 * math.cos(ang),
                    by - h * 0.92 * math.sin(ang)))
    pts.append((cx + w * 0.34, by))
    fill_polygon(pts, (16, 16, 18), clip)
    fill_polygon([(cx - w * 0.30, by), (cx - w * 0.07, y + h * 0.42),
                  (cx + w * 0.07, y + h * 0.42), (cx + w * 0.30, by)],
                 (96, 94, 88), clip)
    for i in range(3):
        yy = y + h * (0.60 + 0.13 * i)
        fill_rect(cx - 0.7, yy, 1.4, h * 0.07, (232, 200, 90), clip)
    for (fx, fs, col) in [(0.44, 0.20, (232, 110, 30)),
                          (0.52, 0.30, (246, 150, 40)),
                          (0.60, 0.18, (200, 60, 20))]:
        px, py = x + w * fx, y + h * 0.30
        fill_polygon([(px - w * fs * 0.16, py), (px, py - h * fs),
                      (px + w * fs * 0.16, py)], col, clip)


def art_islands(x, y, w, h, clip):
    fill_rect(x, y, w, h, (58, 110, 128), clip)
    blobs = [(0.22, 0.40, 0.16), (0.34, 0.52, 0.12), (0.55, 0.36, 0.14),
             (0.68, 0.50, 0.17), (0.82, 0.38, 0.10), (0.48, 0.62, 0.09),
             (0.90, 0.60, 0.08)]
    for (cx, cy, r) in blobs:
        fill_circle(x + w * cx, y + h * cy, w * r * 0.5, (74, 128, 74),
                    clip)
    for (cx, cy) in [(0.68, 0.50), (0.34, 0.52)]:
        fill_circle(x + w * cx, y + h * cy, 3.2, RED, clip)
        fill_circle(x + w * cx, y + h * cy, 1.4, PAPER, clip)


def art_burst(x, y, w, h, clip):
    fill_rect(x, y, w, h, (44, 46, 54), clip)
    cx, cy = x + w / 2.0, y + h / 2.0
    for i in range(12):
        ang = i * math.pi / 6.0
        r1 = h * (0.46 if i % 2 == 0 else 0.26)
        fill_polygon([
            (cx + h * 0.10 * math.cos(ang - 0.16),
             cy + h * 0.10 * math.sin(ang - 0.16)),
            (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)),
            (cx + h * 0.10 * math.cos(ang + 0.16),
             cy + h * 0.10 * math.sin(ang + 0.16)),
        ], GOLD, clip)
    fill_circle(cx, cy, h * 0.13, RED, clip)


def art_bolt(x, y, w, h, clip):
    fill_rect(x, y, w, h, NAVY, clip)
    bolt = [(0.56, 0.06), (0.34, 0.54), (0.48, 0.54), (0.40, 0.94),
            (0.68, 0.40), (0.54, 0.40), (0.72, 0.06)]
    fill_polygon([(x + w * a, y + h * b) for (a, b) in bolt],
                 (240, 196, 60), clip)
    for fx in (0.12, 0.88):
        px = x + w * fx
        stroke_line(px, y + h * 0.16, px, y + h * 0.88, 1.6,
                    (150, 170, 200), clip)
        stroke_line(px - w * 0.05, y + h * 0.30, px + w * 0.05,
                    y + h * 0.30, 1.4, (150, 170, 200), clip)


def art_city(x, y, w, h, clip):
    fill_rect(x, y, w, h, (196, 198, 200), clip)
    base = y + h
    for (bx, bw, bh, col) in [
            (0.04, 0.16, 0.52, (90, 94, 104)), (0.23, 0.13, 0.68, (70, 74, 86)),
            (0.39, 0.18, 0.44, (100, 104, 114)), (0.60, 0.14, 0.60, (80, 84, 96)),
            (0.77, 0.19, 0.48, (94, 98, 108))]:
        fill_rect(x + w * bx, base - h * bh, w * bw, h * bh, col, clip)
    for (cx, cy, r) in [(0.46, 0.20, 0.10), (0.56, 0.13, 0.13),
                        (0.67, 0.19, 0.09)]:
        fill_circle(x + w * cx, y + h * cy, w * r * 0.5, (150, 150, 152),
                    clip)
    fill_circle(x + w * 0.47, y + h * 0.52, 2.6, RED, clip)


def art_marbles(x, y, w, h, clip):
    fill_rect(x, y, w, h, (238, 230, 210), clip)
    fill_polygon([(x + w * 0.18, y + h * 0.30), (x + w * 0.82, y + h * 0.30),
                  (x + w * 0.72, y + h * 0.92), (x + w * 0.28, y + h * 0.92)],
                 (120, 84, 50), clip)
    cols = [(200, 40, 40), (40, 80, 180), (240, 240, 235), (40, 140, 70),
            (240, 190, 40), (200, 40, 40), (240, 240, 235), (40, 80, 180),
            (40, 140, 70), (240, 190, 40)]
    spots = [(0.36, 0.52), (0.46, 0.62), (0.56, 0.50), (0.64, 0.64),
             (0.42, 0.76), (0.54, 0.80), (0.66, 0.78), (0.50, 0.40),
             (0.60, 0.86), (0.38, 0.88)]
    for (fx, fy), col in zip(spots, cols):
        fill_circle(x + w * fx, y + h * fy, h * 0.11, col, clip)


def art_skyline(x, y, w, h, clip):
    fill_rect(x, y, w, h, NAVY_D, clip)
    fill_circle(x + w * 0.82, y + h * 0.28, h * 0.16, GOLD, clip)
    base = y + h
    for (bx, bw, bh) in [(0.03, 0.10, 0.45), (0.15, 0.08, 0.62),
                         (0.25, 0.11, 0.52), (0.38, 0.07, 0.72),
                         (0.47, 0.10, 0.58), (0.59, 0.08, 0.66),
                         (0.69, 0.11, 0.48), (0.82, 0.09, 0.56),
                         (0.92, 0.07, 0.42)]:
        fill_rect(x + w * bx, base - h * bh, w * bw, h * bh,
                  (38, 62, 104), clip)
    for i in range(14):
        wx = x + w * (0.06 + 0.065 * (i % 7))
        wy = y + h * (0.52 + 0.13 * (i // 7))
        fill_rect(wx, wy, 2.2, 2.2, (250, 220, 130), clip)


def art_space(x, y, w, h, clip):
    fill_rect(x, y, w, h, (10, 14, 30), clip)
    stars = [(0.08, 0.2), (0.2, 0.7), (0.3, 0.3), (0.44, 0.8), (0.6, 0.15),
             (0.72, 0.6), (0.85, 0.3), (0.92, 0.75), (0.52, 0.45),
             (0.15, 0.45)]
    for (fx, fy) in stars:
        fill_circle(x + w * fx, y + h * fy, 1.3, (235, 238, 245), clip)
    rock = [(0.60, 0.30), (0.72, 0.18), (0.86, 0.26), (0.90, 0.44),
            (0.80, 0.58), (0.64, 0.56), (0.55, 0.44)]
    fill_polygon([(x + w * a, y + h * b) for (a, b) in rock],
                 (140, 138, 130), clip)
    fill_circle(x + w * 0.72, y + h * 0.38, h * 0.07, (110, 108, 100),
                clip)
    px, py = x + w * 0.24, y + h * 0.58
    fill_rect(px - 5, py - 3, 10, 6, GOLD, clip)
    fill_rect(px - 13, py - 5, 6, 10, (70, 110, 190), clip)
    fill_rect(px + 7, py - 5, 6, 10, (70, 110, 190), clip)
    for i in range(6):
        fx = 0.30 + 0.05 * i
        fy = 0.52 - 0.028 * i
        fill_circle(x + w * fx, y + h * fy, 1.1, (200, 210, 230), clip)


ART = {
    "flag": art_flag, "plane": art_plane, "tunnel": art_tunnel,
    "islands": art_islands, "burst": art_burst, "bolt": art_bolt,
    "city": art_city, "marbles": art_marbles, "skyline": art_skyline,
    "space": art_space,
}


# ------------------------------------------------------------- cards
def badge(cx, cy, num):
    fill_circle(cx, cy, 9.5, RED)
    label = str(num)
    draw_text(cx, cy + 3.6, label, SANS_BOLD, 10.5, PAPER, align="center")


def card_frame(x, y, w, h):
    fill_rect(x, y, w, h, CARD)
    fill_rect(x, y, w, 0.8, HAIR)
    fill_rect(x, y + h - 0.8, w, 0.8, HAIR)
    fill_rect(x, y, 0.8, h, HAIR)
    fill_rect(x + w - 0.8, y, 0.8, h, HAIR)


def top_card(x, y, w, h, item, art_h, head_size, sum_size, sum_lines):
    num, tag, head, summ, source, art = item
    card_frame(x, y, w, h)
    clip = _clip_rect(x + 1, y + 1, w - 2, h - 2)
    ART[art](x + 1, y + 1, w - 2, art_h, clip)
    badge(x + 13, y + 13, num)
    tag_w = text_width(tag, SANS_BOLD, 7.8)
    chip_x = x + w - 6 - tag_w - 12
    fill_rect(chip_x, y + 5, tag_w + 12, 15, CARD)
    fill_rect(chip_x, y + 5, tag_w + 12, 0.7, HAIR)
    fill_rect(chip_x, y + 19.3, tag_w + 12, 0.7, HAIR)
    draw_text(chip_x + 6, y + 15.5, tag, SANS_BOLD, 7.8, NAVY)
    ty = y + art_h + 6
    for line in wrap_text(head, SERIF_BOLD, head_size, w - 16):
        ty += head_size * 1.08
        draw_text(x + 8, ty, line, SERIF_BOLD, head_size, INK, clip=clip)
    ty += 3
    room = (y + h - 14) - ty
    max_lines = int(room // (sum_size * 1.3))
    lines = wrap_text(summ, SANS, sum_size, w - 16)
    lines = lines[:max(0, min(sum_lines, max_lines))]
    for line in lines:
        ty += sum_size * 1.3
        draw_text(x + 8, ty, line, SANS, sum_size, (52, 52, 48),
                  clip=clip)
    draw_text(x + 8, y + h - 5.5, source, SANS_BOLD, 7.2, GRAY)


def draw_map(x, y, w, h):
    draw_text(x, y + 2, "WHERE IT HAPPENED", SANS_BOLD, 10.5, NAVY)
    draw_text(x + w, y + 2, "40 STORIES · ONE PLANET", SANS_BOLD, 8,
              GRAY, align="right")
    top = y + 10
    mh = h - 12
    cellw = w / 90.0
    cellh = mh / 35.0
    dot = min(cellw, cellh) * 0.30
    land = (120, 128, 140)
    for r, ranges in enumerate(MAP_LAND):
        cy = top + (r + 0.5) * cellh
        for (c0, c1) in ranges:
            for c in range(c0, c1 + 1):
                fill_circle(x + (c + 0.5) * cellw, cy, dot, land)
    placed = []
    for num in sorted(PINS):
        lat, lon = PINS[num]
        placed.append((num, x + (lon + 180.0) / 360.0 * w,
                       top + (82.0 - lat) / 140.0 * mh))
    clusters = []
    for num, px, py in placed:
        for cluster in clusters:
            cx = sum(p[1] for p in cluster) / len(cluster)
            cy = sum(p[2] for p in cluster) / len(cluster)
            if abs(px - cx) < 15 and abs(py - cy) < 15:
                cluster.append((num, px, py))
                break
        else:
            clusters.append([(num, px, py)])
    offsets = [(0, 0), (11, -8), (-11, -8), (11, 8), (-11, 8), (0, -13),
               (0, 13), (18, -2), (-18, -2)]
    for cluster in clusters:
        cx = sum(p[1] for p in cluster) / len(cluster)
        cy = sum(p[2] for p in cluster) / len(cluster)
        for i, (num, _px, _py) in enumerate(cluster):
            ox, oy = offsets[i % len(offsets)]
            fx, fy = cx + ox, cy + oy
            fill_circle(fx, fy, 7.2, RED)
            draw_text(fx, fy + 3.0, str(num), SANS_BOLD, 8.2, PAPER,
                      align="center")


def text_card(x, y, w, h, item):
    num, tag, head, summ, source, _art = item
    card_frame(x, y, w, h)
    clip = _clip_rect(x + 1, y + 1, w - 2, h - 2)
    badge(x + 13, y + 13, num)
    draw_text(x + w - 8, y + 14, tag, SANS_BOLD, 7.8, NAVY,
              align="right")
    ty = y + 22
    for line in wrap_text(head, SERIF_BOLD, 13.5, w - 16)[:2]:
        ty += 13.5 * 1.08
        draw_text(x + 8, ty, line, SERIF_BOLD, 13.5, INK, clip=clip)
    ty += 2
    room = (y + h - 14) - ty
    max_lines = int(room // (9.2 * 1.28))
    for line in wrap_text(summ, SANS, 9.2, w - 16)[:max(0, max_lines)]:
        ty += 9.2 * 1.28
        draw_text(x + 8, ty, line, SANS, 9.2, (52, 52, 48), clip=clip)
    draw_text(x + 8, y + h - 5.5, source, SANS_BOLD, 7.2, GRAY)


def draw_numbers(x, y, w, h):
    card_frame(x, y, w, h)
    draw_text(x + 12, y + 17, "THE DAY IN NUMBERS", SANS_BOLD, 10.5,
              NAVY)
    fill_rect(x + 12, y + 22, w - 24, 0.8, HAIR)
    colw = (w - 24) / 2.0
    for i, (big, label) in enumerate(NUMBERS):
        cx = x + 12 + (i % 2) * colw
        cy = y + 26 + (i // 2) * 35
        draw_text(cx, cy + 13, big, SERIF_BOLD, 14.5, RED)
        ly = cy + 13
        for line in wrap_text(label, SANS, 8.2, colw - 8)[:2]:
            ly += 10.5
            draw_text(cx, ly, line, SANS, 8.2, (52, 52, 48))


def draw_brief(x, y, w, item):
    num, head, summ, source = item
    draw_text(x, y + 9, str(num), SANS_BOLD, 9.5, RED)
    hw = text_width(str(num), SANS_BOLD, 9.5) + 5
    headline = fit_text(head, SERIF_BOLD, 9.8, w - hw)
    draw_text(x + hw, y + 9, headline, SERIF_BOLD, 9.8, INK)
    line = fit_text(summ + " — " + source, SANS, 8.4, w)
    draw_text(x, y + 19.5, line, SANS, 8.4, (70, 68, 60))


def render_page():
    fill_rect(0, 0, 1024, 1024, PAPER)
    mx, right = 26, 998

    # Masthead
    draw_text(512, 30, "GLOBAL NEWS DESK · SATURDAY EDITION · ONE PAGE "
              "— THE WHOLE PLANET", SANS_BOLD, 10.5, RED, align="center")
    draw_text(512, 90, "THE WORLD IN ONE DAY", SERIF_BOLD, 62, NAVY,
              align="center")
    fill_rect(mx, 99, right - mx, 2.4, INK)
    fill_rect(mx, 104, right - mx, 0.9, INK)
    draw_text(mx, 120, "Vol. I · No. 157", SANS, 9.5, GRAY)
    draw_text(512, 121, "Saturday 5 December 2026", SERIF_BOLD, 15.5,
              NAVY, align="center")
    draw_text(right, 120, "40 stories · 6 regions · 1 day", SANS, 9.5,
              GRAY, align="right")
    fill_rect(mx, 127, right - mx, 0.9, HAIR)

    # Region chips
    chip_y, chip_h, gap = 133, 22, 8
    total_gap = gap * (len(CHIPS) - 1)
    cx = mx
    for i, (name, count) in enumerate(CHIPS):
        cw = (right - mx - total_gap) / len(CHIPS)
        x0 = mx + i * (cw + gap)
        fill_rect(x0, chip_y, cw, chip_h, CHIP_BG)
        draw_text(x0 + 10, chip_y + 15, name, SANS_BOLD, 10, NAVY)
        draw_text(x0 + cw - 10, chip_y + 15.5, str(count), SERIF_BOLD,
                  13, RED, align="right")
        cx = x0 + cw

    # Timeline
    tl_y = 184
    draw_text(mx, 168, "THE DAY IN UTC", SANS_BOLD, 9.5, RED)
    draw_text(right, 168, "ALL DAY — UKRAINE: ROUND-THE-CLOCK POWER "
              "CUTS IN MOST REGIONS", SANS_BOLD, 8.5, GRAY, align="right")
    stroke_line(mx, tl_y, right, tl_y, 1.1, GRAY)
    for hr in (0, 4, 8, 12, 16, 20, 24):
        tx = mx + (right - mx) * hr / 24.0
        stroke_line(tx, tl_y - 3, tx, tl_y + 3, 1.0, GRAY)
    draw_text(mx + 2, tl_y - 6, "00", SANS, 7.5, GRAY)
    draw_text(right - 2, tl_y - 6, "24", SANS, 7.5, GRAY, align="right")
    for hour, label, side in TIMELINE:
        tx = mx + (right - mx) * hour / 24.0
        fill_circle(tx, tl_y, 2.7, RED)
        if side > 0:
            draw_text(tx, tl_y - 6, label, SANS, 8.3, INK, align="center")
        else:
            draw_text(tx, tl_y + 18, label, SANS, 8.3, INK,
                      align="center")

    # Top stories
    top_card(mx, 210, 630, 160, TOP_LEAD, 48, 21.5, 10.4, 3)
    top_card(664, 210, 334, 160, TOP_SIDE, 48, 15.5, 9.4, 4)
    col_x = [26, 271, 516, 761]
    for x0, item in zip(col_x, TOP_ROW_B):
        top_card(x0, 378, 237, 106, item, 28, 13, 9.2, 2)
    for x0, item in zip(col_x, TOP_ROW_C):
        text_card(x0, 492, 237, 94, item)

    # Map + numbers
    draw_map(mx, 594, 606, 170)
    draw_numbers(648, 594, 350, 170)

    # Briefs: 3 columns x 10 rows
    col_w = 316
    col_xs = [26, 354, 682]
    for idx, item in enumerate(BRIEFS):
        col = idx // 10
        row = idx % 10
        x0 = col_xs[col]
        y0 = 774 + row * 21.2
        if row > 0:
            fill_rect(x0, y0 - 3.4, col_w, 0.6, (206, 198, 176))
        draw_brief(x0, y0, col_w, item)

    # Footer
    fill_rect(mx, 992, right - mx, 0.9, INK)
    draw_text(mx, 1004,
              "DATE CHECK — Every story on this page occurred on, or "
              "was first reported on, Saturday 5 December 2026, in "
              "some time zone. Clock times are UTC; figures are as "
              "reported by the sources credited on each story.",
              SANS, 8.6, (52, 52, 48))
    draw_text(mx, 1016,
              "Compiled from wire reports and newsroom dispatches · "
              "THE WORLD IN ONE DAY · Page 1 of 1",
              SANS_BOLD, 8.2, GRAY)


def main():
    render_page()
    rgb = downsample()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(outdir, exist_ok=True)
    except OSError:
        pass
    write_png(os.path.join(outdir, "entry.png"), rgb)


if __name__ == "__main__":
    main()
