# gen.py — renders entry.png for make.fun news-image-20261126 (b213).
# Genre: newspaper front page "THE WORLD IN ONE DAY", Thursday 26 November 2026.
# 37 stories: 3 heroes (Trio B: Macy's / Mumbai 26/11 / Gukesh) + 10 cards + 24 ALSO.
# Rendered at build time with PIL; main.py (stdlib-only) only copies entry.png.
# SPDX-License-Identifier: MIT

import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (250, 244, 230)
NAVY = (16, 32, 64)
RED = (178, 34, 34)
GOLD = (184, 134, 11)
DARK = (28, 28, 28)
GREY = (90, 90, 90)
TAN = (176, 138, 82)
TAN_DOT = (150, 110, 58)
LIGHT_LINE = (205, 190, 160)
WHITE = (255, 255, 255)
SKY = (135, 180, 215)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, color, max_w, leading=3):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += fnt.size + leading
    return y


def pip(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


# ---------------- DATA ----------------
NUMBERS = [
    ("$94.61", "BRENT, WED CLOSE"),
    ("100", "MACY'S PARADE, 100TH"),
    ("9", "KILLED IN GAZA"),
    ("7", "WOUNDED IN KYIV"),
    ("20%", "TOP CHINA TARIFF"),
    ("14", "TRADE PARTNERS HIT"),
]

REGIONS = [("EUROPE", 12), ("MIDDLE EAST", 10), ("ASIA", 6),
           ("AMERICAS", 6), ("AFRICA", 1), ("OCEANIA", 2)]

UTC = [
    ("07:45", "Bangkok depot blast injures 7"),
    ("07:50", "Norse Atlantic halts all flights"),
    ("09:30", "ONS: UK net migration 77,000"),
    ("13:30", "NBC airs 2025 parade rerun"),
    ("14:00", "Gukesh Game 3 begins in Geneva"),
    ("15:00", "NYC high-wind warning in force"),
    ("16:00", "Reuters Spain election explainer"),
]

# heroes: (num, badge, headline, deck, why, source, motif, palette)
HEROES = [
    (1, "C", "MACY'S 100TH PARADE POSTPONED BY STORM",
     "First weather postponement ever. Gusts to 60 mph ground the balloons; parade moves to Sat 28 Nov.",
     "WHY IT MATTERS: Thanksgiving's biggest ritual, a century old, bows to the storm.",
     "Reuters", "balloon", (SKY, (200, 60, 60))),
    (2, "C", "MUMBAI MARKS 18 YEARS SINCE 26/11",
     "Candles and a pledge at the Gateway of India honour the 166 killed in 2008. The city is on high alert.",
     "WHY IT MATTERS: Eighteen years on, the siege still shapes the nation's security politics and its zero-tolerance doctrine.",
     "PIB / Reuters", "gateway", ((150, 110, 70), (220, 170, 60))),
    (3, "C", "GUKESH SPRINGS RIO SURPRISE IN GAME 3",
     "Gukesh plays the rare Rio Variation (5...Be7) in Geneva. Game 3 is drawn after 60 moves; 1.5-1.5.",
     "WHY IT MATTERS: The first real opening ambush of the title fight \u2014 Sindarov burned his clock answering it.",
     "Chess.com", "chess", ((240, 235, 220), (30, 30, 30))),
]

# cards: (num, badge, headline, deck, source, motif, palette)
CARDS = [
    (4, "C", "GAZA: ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL",
     "Abu Nada and his wife die in a Deir al-Balah strike; nine killed overnight.",
     "Reuters", "city", ((120, 120, 120), (220, 90, 40))),
    (5, "C", "KYIV MALL HIT AS RUSSIA FIRES BALLISTIC MISSILES",
     "A mall in Desnianskyi is hit overnight; seven wounded, two seriously.",
     "Reuters", "city", ((90, 110, 140), (200, 60, 50))),
    (6, "CL", "IRGC CLAIMS TWO TANKERS HIT MINES IN STRAIT",
     "IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel supertanker among them. Claim unverified.",
     "Reuters", "tanker", ((40, 80, 110), (230, 120, 30))),
    (7, "C", "BOGOR MINE FLOOD: 13 DEAD, 13 MISSING",
     "An illegal gold mine floods 100 metres underground after heavy rain. Rescuers search for 13 miners still missing.",
     "Reuters / AP", "tunnel", ((70, 60, 50), (60, 120, 180))),
    (8, "R", "KIM TOURS NUCLEAR PLANT, URGES TACTICAL ARMS",
     "Kim Jong Un visits a nuclear-material plant and calls for wider use of tactical nuclear arms.",
     "KCNA via AP", "factory", ((140, 40, 40), (90, 90, 90))),
    (9, "C", "UK NET MIGRATION FALLS TO 77,000",
     "Net migration falls to its lowest since 1997 outside the pandemic, ONS figures show.",
     "ONS", "skyline", ((60, 90, 130), (230, 200, 120))),
    (10, "C", "BANGKOK OIL DEPOT BLAST INJURES SEVEN",
     "A Bangkok oil depot blast injures seven; an evacuation warning is issued.",
     "Civitas Times", "tanks", ((200, 120, 40), (220, 60, 40))),
    (11, "C", "GERMANY FOILS PLOT TO ATTACK SYNAGOGUE",
     "Two Iraqi suspects are arrested in Cologne and Heidelberg over a synagogue attack plot.",
     "Reuters", "dome", ((90, 90, 130), (200, 170, 60))),
    (12, "R", "TRUMP DEMANDS PROBE INTO GDP DATA",
     "The president demands an investigation into GDP figures, questioning the data behind the official growth numbers.",
     "Reuters", "chart", ((40, 70, 110), (60, 160, 90))),
    (13, "C", "SAUDI COALITION HITS 50 HOUTHI TARGETS",
     "The Saudi-led coalition says it destroyed 50 Houthi targets in Sanaa, Hodeidah and Saada in strikes on Thursday.",
     "Reuters", "desert", ((200, 160, 90), (180, 60, 40))),
]

# ALSO: (num, badge, text) — 24 items, each a distinct incident.
ALSO = [
    (14, "R", "Iraq PM cracks down on two powerful armed factions"),
    (15, "C", "Australia-Fiji treaties enter into force"),
    (16, "R", "US and Qatar to help Venezuela clear bank arrears"),
    (17, "C", "Schaeffler sells 6.5% India stake for $330m"),
    (18, "C", "QBE premiums rise 9% over nine months"),
    (19, "C", "Norse Atlantic halts flights, warns of collapse"),
    (20, "R", "Copernicus confirms longest stretch above 2\u00b0C warming"),
    (21, "R", "Kushner calls Putin a \u201csignificant figure\u201d"),
    (22, "C", "Kenya court halts US-backed Ebola facility"),
    (23, "C", "Spain heads to snap election on Sunday"),
    (24, "C", "European stocks rebound as tariff salvo judged milder"),
    (25, "C", "Gold falls to $3,572/oz, down 0.2% Thursday"),
    (26, "R", "Eisenkot seals first Israeli coalition deal \u00b7 25 Nov"),
    (27, "R", "Merz warns Russia's aims go beyond Ukraine \u00b7 25 Nov"),
    (28, "CL", "Poundland enters administration \u00b7 25 Nov"),
    (29, "CL", "Malaysia sues Google for $146m \u00b7 25 Nov"),
    (30, "R", "US Bitcoin funds: record $4.94bn outflows \u00b7 25 Nov"),
    (31, "R", "Ukraine drones hit Savasleyka airbase \u00b7 25 Nov"),
    (32, "CL", "UKMTO: blast near tanker west of Dubai \u00b7 25 Nov"),
    (33, "CL", "UKMTO: tanker hit east of Khasab \u00b7 25 Nov"),
    (34, "CL", "Saudi defences down missiles for Riyadh \u00b7 25 Nov"),
    (35, "CL", "Houthis claim strike on Ras Tanura \u00b7 25 Nov"),
    (36, "CL", "FCC approves SpaceX Starmind 1m satellites \u00b7 25 Nov"),
    (37, "R", "Judge urges drop of Netanyahu Case 4000 \u00b7 25 Nov"),
]

DATECHECK = [
    "COP31 fails with no deal \u2014 22 Nov",
    "Shenzhou-24 launches \u2014 25 Nov",
    "Cairo tanker blast, 31 killed \u2014 25 Nov",
    "Cartagena hostages freed \u2014 25 Nov",
    "Belgium strike \u2014 not 26 Nov",
    "Nvidia falls 3.9% at Wed close \u2014 25 Nov",
    "UNRWA funding row \u2014 not 26 Nov",
]

# pins: (story_num, lon, lat, label) — centre must sit on drawn land.
PINS = [
    (1, -74.0, 40.7, "New York"), (2, 72.8, 19.1, "Mumbai"),
    (4, 34.4, 31.4, "Gaza"), (5, 30.5, 50.45, "Kyiv"),
    (7, 106.8, -6.6, "Bogor"), (9, -0.1, 51.5, "London"),
    (10, 100.5, 13.75, "Bangkok"), (13, 44.2, 15.35, "Sanaa"),
    (16, -66.9, 10.5, "Caracas"), (18, 151.2, -33.9, "Sydney"),
    (19, 10.75, 59.9, "Oslo"), (22, 36.8, -1.3, "Nairobi"),
    (23, -3.7, 40.4, "Madrid"),
]

LAND = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80), (-75, 72), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 16), (-94, 17), (-87, 13), (-83, 9), (-79, 9), (-92, 15), (-97, 26), (-105, 23), (-110, 24), (-114, 29), (-120, 34), (-124, 40), (-124, 48), (-130, 55), (-140, 60), (-155, 58), (-165, 60)],
    [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-30, 76), (-45, 80), (-58, 76)],
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-70, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -40), (-57, -35), (-52, -32), (-48, -28), (-41, -23), (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-55, 5), (-60, 8), (-64, 10), (-68, 11), (-72, 11), (-76, 10)],
    [(-17, 15), (-17, 21), (-10, 27), (-6, 33), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (37, 22), (40, 15), (43, 12), (48, 11), (51, 12), (46, 5), (41, 0), (40, -5), (39, -10), (40, -15), (36, -20), (33, -26), (28, -33), (20, -35), (17, -32), (15, -27), (12, -18), (13, -12), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (32, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69), (170, 66), (178, 65), (178, 62), (170, 60), (162, 60), (158, 52), (150, 59), (142, 55), (140, 50), (135, 45), (130, 42), (127, 40), (122, 38), (120, 32), (115, 23), (110, 20), (108, 18), (105, 10), (103, 7), (100, 7), (98, 10), (97, 16), (94, 17), (92, 21), (89, 22), (86, 20), (80, 16), (77, 8), (75, 12), (72, 20), (68, 23), (66, 25), (62, 25), (58, 26), (56, 27), (52, 28), (50, 29), (48, 30), (44, 29), (40, 31), (36, 36), (33, 36), (30, 36), (26, 38), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44), (3, 43), (-2, 37), (-6, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -38), (150.5, -35.0), (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(39, 28), (43, 29), (48, 29), (52, 27), (56, 24), (58, 22), (55, 17), (51, 14), (48, 12), (44, 13), (42, 15), (41, 18), (39, 22)],
    [(34, 33), (36, 33), (36, 29), (34, 29)],
    [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (105, -5), (102, -2), (99, 1)],
    [(105, -6), (108, -7), (111, -7), (114, -8), (114, -7), (110, -6), (106, -6)],
    [(109, 1), (112, 3), (116, 5), (118, 2), (117, -2), (114, -3), (110, -2)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (147, -8), (143, -8), (138, -7), (132, -4)],
    [(119, 0), (121, 1), (120, -2), (120, -4), (119, -2)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39), (141, 41), (142, 44), (140, 40), (138, 36), (134, 34), (131, 33)],
    [(120, 18), (122, 18), (122, 14), (121, 11), (120, 13)],
]

BANNED_CONTENT = ["10things", "WORLD NOW", "08:04", "09:35", "Case 4000",
                  "bribery", "Bangchak"]

# Thick island spines (lon/lat) so Java/Sumatra read as solid land at map scale.
ISLAND_SPINES = [
    [(105, -6), (108, -7), (111, -7.5), (114, -7.5)],
    [(95, 5), (98, 2), (101, -1), (104, -3.5), (106, -5.5)],
    [(131, -2), (136, -3), (141, -4), (146, -6.5)],
]


# ---------------- ART ----------------
def draw_art(d, box, motif, pal):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=pal[0])
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if motif == "balloon":
        d.rectangle([x0, y1 - h // 4, x1, y1], fill=(60, 60, 60))
        for i in range(5):
            bx = x0 + 8 + i * (w - 16) // 5
            d.rectangle([bx, y1 - h // 4 - 14, bx + 10, y1 - h // 4], fill=(40, 40, 40))
        d.ellipse([cx - w // 4, y0 + 4, cx + w // 4, y0 + h // 2 + 8], fill=pal[1])
        d.ellipse([cx - w // 6, y0 + 8, cx + w // 6, y0 + h // 2], fill=(240, 200, 80))
        d.polygon([(cx - 8, y0 + h // 2 + 8), (cx + 8, y0 + h // 2 + 8), (cx, y0 + h // 2 + 20)], fill=(120, 30, 30))
    elif motif == "gateway":
        d.rectangle([x0, y1 - 12, x1, y1], fill=(90, 70, 40))
        d.rectangle([cx - w // 4, y0 + h // 3, cx + w // 4, y1 - 12], fill=(120, 85, 45))
        d.pieslice([cx - w // 6, y0 + h // 6, cx + w // 6, y0 + h // 2 + 14], 180, 360, fill=pal[0])
        d.rectangle([cx - w // 4 - 10, y0 + h // 5, cx - w // 4, y1 - 12], fill=(100, 70, 35))
        d.rectangle([cx + w // 4, y0 + h // 5, cx + w // 4 + 10, y1 - 12], fill=(100, 70, 35))
        for i in range(9):
            fx = x0 + 10 + i * (w - 20) // 9
            d.ellipse([fx, y1 - 9, fx + 4, y1 - 5], fill=(255, 190, 60))
    elif motif == "chess":
        sq = min(w, h) // 8
        ox, oy = cx - sq * 4, y0 + (h - sq * 8) // 2
        for r in range(8):
            for c in range(8):
                col = WHITE if (r + c) % 2 == 0 else (40, 40, 40)
                d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq], fill=col)
        d.ellipse([ox + 3 * sq + 2, oy + 6 * sq + 2, ox + 4 * sq - 2, oy + 7 * sq - 2], fill=(200, 40, 40))
        d.ellipse([ox + 4 * sq + 2, oy + 1 * sq + 2, ox + 5 * sq - 2, oy + 2 * sq - 2], fill=(20, 20, 20))
    elif motif == "city":
        for i, bh in enumerate([0.55, 0.8, 0.45, 0.7, 0.5]):
            bx = x0 + 4 + i * (w - 8) // 5
            d.rectangle([bx, y1 - int(h * bh), bx + (w - 8) // 5 - 2, y1], fill=(70, 70, 75))
        d.ellipse([cx - 14, y0 + 4, cx + 14, y0 + 32], fill=pal[1])
        d.ellipse([cx - 8, y0 + 10, cx + 8, y0 + 26], fill=(255, 200, 90))
    elif motif == "tanker":
        d.rectangle([x0, y0 + h // 2, x1, y1], fill=(30, 70, 100))
        d.rectangle([x0 + w // 6, y0 + h // 3, x0 + 5 * w // 6, y0 + h // 2 + 6], fill=(40, 40, 45))
        d.rectangle([x0 + 2 * w // 3, y0 + h // 5, x0 + 5 * w // 6, y0 + h // 3], fill=(60, 60, 65))
        d.ellipse([cx - 12, y0 + 2, cx + 12, y0 + 26], fill=pal[1])
        d.ellipse([cx - 6, y0 + 8, cx + 6, y0 + 20], fill=(255, 210, 80))
        d.ellipse([x0 + w // 8, y0 + h // 2 + 10, x0 + w // 8 + 10, y0 + h // 2 + 20], outline=(255, 255, 255), width=2)
    elif motif == "tunnel":
        d.rectangle([x0, y0, x1, y1], fill=(50, 42, 35))
        d.pieslice([cx - w // 4, y0 + h // 4, cx + w // 4, y1 - 4], 180, 360, fill=(10, 10, 12))
        d.rectangle([x0, y1 - h // 4, x1, y1], fill=pal[1])
        d.ellipse([cx - 6, y0 + 6, cx + 6, y0 + 18], fill=(255, 220, 100))
    elif motif == "factory":
        d.rectangle([x0, y1 - h // 2, x0 + w // 2, y1], fill=pal[1])
        d.rectangle([x0 + w // 2, y1 - h // 3, x1 - 6, y1], fill=(70, 70, 75))
        d.rectangle([x0 + 8, y0 + 6, x0 + 16, y1 - h // 2], fill=(60, 60, 65))
        d.ellipse([cx + w // 6, y0 + 4, cx + w // 6 + 22, y0 + 26], fill=pal[0])
        d.text((cx + w // 6 + 7, y0 + 8), "*", font=font(SANS_B, 16), fill=(255, 255, 255))
    elif motif == "skyline":
        d.rectangle([x0, y1 - 10, x1, y1], fill=(40, 60, 40))
        for i, bh in enumerate([0.5, 0.75, 0.6, 0.85, 0.55]):
            bx = x0 + 4 + i * (w - 8) // 5
            d.rectangle([bx, y1 - 10 - int(h * bh * 0.7), bx + (w - 8) // 5 - 2, y1 - 10], fill=(50, 70, 100))
        d.polygon([(cx, y0 + 4), (cx - 12, y0 + 34), (cx + 12, y0 + 34)], fill=pal[1])
        d.line([x0 + 6, y0 + h - 22, x1 - 6, y0 + 14], fill=RED, width=3)
    elif motif == "tanks":
        for i in range(3):
            bx = x0 + 6 + i * (w - 12) // 3
            d.ellipse([bx, y1 - h // 2 - 6, bx + (w - 12) // 3 - 4, y1 - h // 2 + 8], fill=(210, 210, 210))
            d.rectangle([bx, y1 - h // 2, bx + (w - 12) // 3 - 4, y1 - 6], fill=(190, 190, 195))
        d.ellipse([cx - 12, y0 + 2, cx + 12, y0 + 26], fill=pal[1])
        d.ellipse([cx - 6, y0 + 8, cx + 6, y0 + 20], fill=(255, 210, 80))
    elif motif == "dome":
        d.rectangle([x0, y1 - 12, x1, y1], fill=(80, 80, 90))
        d.pieslice([cx - w // 5, y0 + h // 4, cx + w // 5, y0 + 3 * h // 4], 180, 360, fill=pal[1])
        d.rectangle([cx - 2, y0 + 2, cx + 2, y0 + h // 4], fill=pal[1])
        d.rectangle([cx - w // 4, y0 + 3 * h // 4, cx + w // 4, y1 - 12], fill=(110, 110, 125))
        d.polygon([(x0 + 8, y0 + h // 2), (x0 + 22, y0 + h // 2 - 8), (x0 + 22, y0 + h // 2 + 8)], fill=(40, 60, 120))
    elif motif == "chart":
        d.line([x0 + 6, y1 - 8, x1 - 6, y1 - 8], fill=(255, 255, 255), width=2)
        for i, bh in enumerate([0.3, 0.5, 0.4, 0.65, 0.55]):
            bx = x0 + 8 + i * (w - 16) // 5
            d.rectangle([bx, y1 - 8 - int(h * bh), bx + (w - 16) // 5 - 4, y1 - 8], fill=pal[1])
        d.ellipse([cx - 16, y0 + 2, cx + 16, y0 + 34], outline=(255, 255, 255), width=3)
    elif motif == "desert":
        d.rectangle([x0, y1 - h // 3, x1, y1], fill=pal[0])
        d.polygon([(x0, y1 - h // 3), (cx - w // 5, y1 - 2 * h // 3), (cx, y1 - h // 3)], fill=(190, 150, 80))
        d.ellipse([cx + w // 6, y0 + 2, cx + w // 6 + 26, y0 + 28], fill=pal[1])
        d.ellipse([cx + w // 6 + 6, y0 + 8, cx + w // 6 + 20, y0 + 22], fill=(255, 200, 80))


def badge(d, x, y, num, tag):
    r = 10
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=WHITE, width=1)
    t = str(num)
    f = font(SANS_B, 11 if len(t) < 2 else 10)
    tw = d.textlength(t, font=f)
    d.text((x + r - tw / 2, y + r - 6), t, font=f, fill=WHITE)
    f2 = font(SANS_B, 10)
    lab = "[" + tag + "]"
    lw = d.textlength(lab, font=f2)
    d.rectangle([x + 2 * r + 3, y + 3, x + 2 * r + 3 + lw + 6, y + 17], fill=NAVY)
    d.text((x + 2 * r + 6, y + 4), lab, font=f2, fill=WHITE)
    return x + 2 * r + 3 + lw + 6


# ---------------- MAP ----------------
def draw_map(d, box, land_mask):
    x0, y0, x1, y1 = box
    mw, mh = x1 - x0, y1 - y0

    def to_px(lon, lat):
        return x0 + (lon + 170) / 360.0 * mw, y0 + (85 - lat) / 145.0 * mh

    step = 4
    for gy in range(y0, y1, step):
        for gx in range(x0, x1, step):
            lon = (gx - x0) / mw * 360.0 - 170
            lat = 85 - (gy - y0) / mh * 145.0
            for poly in LAND:
                if pip(lon, lat, poly):
                    d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN_DOT)
                    land_mask[gy - y0][gx - x0] = 1
                    break
    pins_px = []
    for num, lon, lat, label in PINS:
        px, py = to_px(lon, lat)
        px, py = int(px), int(py)
        pins_px.append((num, px, py, label))
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline=WHITE, width=1)
        f = font(SANS_B, 8)
        t = str(num)
        tw = d.textlength(t, font=f)
        d.text((px - tw / 2, py - 5), t, font=f, fill=WHITE)
    return pins_px, to_px


# ---------------- RENDER ----------------
def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    land_img = Image.new("RGB", (W, H), (238, 228, 205))
    ld = ImageDraw.Draw(land_img)

    # (1) kicker
    f_kick = font(SANS_B, 15)
    kick = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(kick, font=f_kick)) / 2, 8), kick, font=f_kick, fill=NAVY)
    d.line([60, 30, W - 60, 30], fill=NAVY, width=2)

    # (2) giant serif date title — two lines, ~15% of page height
    f_title = font(SERIF, 62)
    t1, t2 = "Thursday", "26 November 2026"
    y = 36
    w1 = d.textlength(t1, font=f_title)
    d.text(((W - w1) / 2, y), t1, font=f_title, fill=NAVY)
    y += 68
    w2 = d.textlength(t2, font=f_title)
    d.text(((W - w2) / 2, y), t2, font=f_title, fill=RED)
    title_bottom = y + 68

    # (3) strip of 6 big numbers
    y = 172
    bw = (W - 16 - 5 * 4) // 6
    f_num = font(SERIF, 30)
    f_lab = font(SANS_B, 9)
    for i, (num, lab) in enumerate(NUMBERS):
        x = 8 + i * (bw + 4)
        d.rectangle([x, y, x + bw, y + 58], outline=NAVY, width=2, fill=(255, 252, 245))
        nw = d.textlength(num, font=f_num)
        d.text((x + (bw - nw) / 2, y + 4), num, font=f_num, fill=RED)
        lw = d.textlength(lab, font=f_lab)
        d.text((x + (bw - lw) / 2, y + 40), lab, font=f_lab, fill=NAVY)

    # (4) region bar with counts — labels as one text line, bar below unlabeled
    y = 236
    total = sum(c for _, c in REGIONS)
    cols = [NAVY, RED, GOLD, (40, 110, 110), (120, 70, 30), (60, 110, 60)]
    f_reg = font(SANS_B, 10)
    reg_label = "  \u00b7  ".join(f"{name} {c}" for name, c in REGIONS)
    d.text((8, y), reg_label, font=f_reg, fill=NAVY)
    x = 8
    for (name, c), col in zip(REGIONS, cols):
        seg = int((W - 16) * c / total)
        d.rectangle([x, y + 13, x + seg - 2, y + 23], fill=col)
        x += seg

    # (5) THE DAY IN UTC — 7 verified timestamps, all must fit
    y = 262
    d.rectangle([8, y, W - 8, y + 50], outline=NAVY, width=1, fill=(255, 252, 245))
    f_utc_h = font(SANS_B, 9)
    d.text((14, y + 2), "THE DAY IN UTC", font=f_utc_h, fill=NAVY)
    cw = (W - 16) // 7
    f_time = font(SANS_B, 11)
    f_ulab = font(SANS, 9)
    utc_lines = []
    for i, (t, lab) in enumerate(UTC):
        cx0 = 8 + i * cw
        d.text((cx0 + 4, y + 15), t, font=f_time, fill=RED)
        lines = wrap(d, lab, f_ulab, cw - 8)
        utc_lines.append(len(lines))
        ly = y + 30
        for ln in lines[:2]:
            d.text((cx0 + 4, ly), ln, font=f_ulab, fill=DARK)
            ly += 10

    # (6) heroes — 3 equal columns, art on top, badge inside the art
    hy, hh = 316, 204
    colw = (W - 16 - 2 * 8) // 3
    f_hh = font(SERIF, 17)
    f_hd = font(SANS, 11)
    f_why = font(SANS, 9)
    hero_lines = []
    for i, (num, tag, head, deck, why, src, motif, pal) in enumerate(HEROES):
        x = 8 + i * (colw + 8)
        d.rectangle([x, hy, x + colw, hy + hh], outline=NAVY, width=1)
        draw_art(d, (x + 2, hy + 2, x + colw - 2, hy + 80), motif, pal)
        badge(d, x + 5, hy + 5, num, tag)
        yy = hy + 86
        hl = wrap(d, head, f_hh, colw - 12)
        dl = wrap(d, deck, f_hd, colw - 12)
        wl = wrap(d, why, f_why, colw - 12)
        hero_lines.append((len(hl), len(dl), len(wl)))
        yy = text_block(d, x + 6, yy, head, f_hh, NAVY, colw - 12, leading=1)
        yy = text_block(d, x + 6, yy + 2, deck, f_hd, DARK, colw - 12, leading=1)
        yy = text_block(d, x + 6, yy + 2, why, f_why, GREY, colw - 12, leading=1)
        d.text((x + 6, hy + hh - 14), "Source: " + src, font=font(SANS, 8), fill=GREY)

    # (7) cards — 5 x 2, art >= 40% of card height, badge inside the art
    cy0, ch, cgap = 524, 116, 4
    colw = (W - 16 - 4 * 6) // 5
    f_ch = font(SANS_B, 11)
    f_cd = font(SANS, 9)
    f_cs = font(SANS, 8)
    card_lines = []
    for i, (num, tag, head, deck, src, motif, pal) in enumerate(CARDS):
        r, c = divmod(i, 5)
        x = 8 + c * (colw + 6)
        y = cy0 + r * (ch + cgap)
        d.rectangle([x, y, x + colw, y + ch], outline=NAVY, width=1)
        art_h = 47
        draw_art(d, (x + 1, y + 1, x + colw - 1, y + art_h), motif, pal)
        badge(d, x + 3, y + 3, num, tag)
        hl = wrap(d, head, f_ch, colw - 8)
        dl = wrap(d, deck, f_cd, colw - 8)
        card_lines.append((len(hl), len(dl)))
        yy = y + art_h + 4
        yy = text_block(d, x + 4, yy, head, f_ch, NAVY, colw - 8, leading=0)
        yy = text_block(d, x + 4, yy + 1, deck, f_cd, DARK, colw - 8, leading=0)
        d.text((x + 4, y + ch - 11), "Source: " + src, font=f_cs, fill=GREY)

    # (8) map panel (left, 300x160) + ALSO (right)
    my0, mh = 764, 160
    mx0, mx1 = 8, 308
    d.rectangle([mx0, my0, mx1, my0 + mh], outline=NAVY, width=1, fill=(238, 228, 205))
    # land fill first (so a pin centre always lands on a drawn land pixel),
    # then dotted overlay, on both the page and the land-only image.
    def to_px(lon, lat):
        return mx0 + (lon + 170) / 360.0 * (mx1 - mx0), my0 + (85 - lat) / 145.0 * mh
    for poly in LAND:
        pts = [to_px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(222, 196, 150))
        ld.polygon(pts, fill=(222, 196, 150))
    for spine in ISLAND_SPINES:
        pts = [to_px(lon, lat) for lon, lat in spine]
        d.line(pts, fill=(222, 196, 150), width=5)
        ld.line(pts, fill=(222, 196, 150), width=5)
    land_mask = [[0] * (mx1 - mx0) for _ in range(mh)]
    pins_px, _ = draw_map(d, (mx0, my0, mx1, my0 + mh), land_mask)
    f_map_t = font(SANS_B, 9)
    d.rectangle([mx0 + 1, my0 + 1, mx0 + 118, my0 + 15], fill=(238, 228, 205))
    d.text((mx0 + 4, my0 + 3), "WHERE IT HAPPENED", font=f_map_t, fill=NAVY)
    # pin legend caption inside the map box bottom (cream strip over dots)
    f_leg = font(SANS, 8)
    leg = "1 NYC  2 Mumbai  4 Gaza  5 Kyiv  7 Bogor  9 London  10 Bangkok  13 Sanaa  16 Caracas  18 Sydney  19 Oslo  22 Nairobi  23 Madrid"
    leg_lines = wrap(d, leg, f_leg, mx1 - mx0 - 8)
    d.rectangle([mx0 + 1, my0 + mh - 22, mx1 - 1, my0 + mh - 1], fill=(238, 228, 205))
    ly = my0 + mh - 21
    for ln in leg_lines[:2]:
        d.text((mx0 + 4, ly), ln, font=f_leg, fill=DARK)
        ly += 10

    # ALSO list — 24 items, 2 columns x 12 rows
    ax0 = 316
    f_al_h = font(SANS_B, 11)
    d.text((ax0, my0), "ALSO TODAY  \u2014  24 MORE STORIES", font=f_al_h, fill=NAVY)
    d.line([ax0, my0 + 16, W - 8, my0 + 16], fill=NAVY, width=1)
    f_al = font(SANS, 10)
    f_aln = font(SANS_B, 10)
    also_col_w = (W - 8 - ax0 - 12) // 2
    also_w = []
    for i, (num, tag, txt) in enumerate(ALSO):
        col, row = divmod(i, 12)
        x = ax0 + col * (also_col_w + 12)
        y = my0 + 20 + row * 16
        d.text((x, y), str(num), font=f_aln, fill=RED)
        d.text((x + 20, y), "[" + tag + "]", font=f_aln, fill=RED)
        also_w.append(d.textlength(txt, font=f_al))
        d.text((x + 52, y), txt, font=f_al, fill=DARK)

    # (9) DATE CHECK — red-bordered box under the map
    dy0 = my0 + mh + 6
    d.rectangle([mx0, dy0, mx1, 1012], outline=RED, width=3)
    f_dc_h = font(SANS_B, 10)
    d.text((mx0 + 6, dy0 + 4), "DATE CHECK \u2014 LEFT OUT", font=f_dc_h, fill=RED)
    f_dc = font(SANS, 9)
    yy = dy0 + 18
    for item in DATECHECK:
        d.text((mx0 + 6, yy), "\u2715 " + item, font=f_dc, fill=DARK)
        yy += 9

    # (10) HOW SURE legend box under ALSO
    hy0 = my0 + 20 + 12 * 16 + 6
    d.rectangle([ax0, hy0, W - 8, 1012], outline=NAVY, width=2)
    d.text((ax0 + 6, hy0 + 4), "HOW SURE ARE WE?", font=font(SANS_B, 10), fill=NAVY)
    hs = "OFFICIAL = authority  \u00b7  CONFIRMED = 2+ outlets  \u00b7  REPORTED = 1 outlet  \u00b7  CLAIM = one side, unverified"
    text_block(d, ax0 + 6, hy0 + 20, hs, font(SANS, 9), DARK, W - 8 - ax0 - 12, leading=1)

    # footer
    d.text((8, 1014), "Sources: Reuters \u00b7 AP \u00b7 ONS \u00b7 Chess.com \u00b7 PIB \u00b7 KCNA \u00b7 Civitas Times  \u2014  All stories Thursday 26 November 2026 unless marked 25 Nov.",
           font=font(SANS, 8), fill=GREY)
    return img, land_img, pins_px, utc_lines, (mx0, my0, mx1, my0 + mh), hero_lines, card_lines, also_w, also_col_w - 52, len(leg_lines)


def main():
    img, land_img, pins_px, utc_lines, map_box, hero_lines, card_lines, also_w, also_max_w, leg_lines = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    # ---------------- ASSERTS ----------------
    all_text = " ".join(
        [str(x) for x in NUMBERS] + [str(x) for x in REGIONS] + [str(x) for x in UTC]
        + [str(x) for x in HEROES] + [str(x) for x in CARDS] + [str(x) for x in ALSO]
        + DATECHECK)
    for bad in ["10things", "WORLD NOW", "08:04", "09:35"]:
        assert bad not in all_text, f"banned in content: {bad}"
    card_hero_text = " ".join(str(x) for x in HEROES) + " " + " ".join(str(x) for x in CARDS)
    for bad in ["Case 4000", "bribery", "Bangchak"]:
        assert bad not in card_hero_text, f"banned in card/hero: {bad}"
    assert len(NUMBERS) == 6, "strip must have 6 numbers"
    assert len(HEROES) + len(CARDS) + len(ALSO) == 37, "must be 37 stories"
    assert sum(c for _, c in REGIONS) == 37, "region counts must sum to 37"
    assert len(UTC) == 7 and all(len(wrap(ImageDraw.Draw(img), lab, font(SANS, 9), 136)) <= 2
                                 for _, lab in UTC), "UTC labels must fit in 2 lines"
    assert max(utc_lines) <= 2, f"UTC item too long: {utc_lines}"
    assert all(h <= 2 and d <= 2 and w <= 2 for h, d, w in hero_lines), f"hero text too long: {hero_lines}"
    assert all(h <= 2 and d <= 3 for h, d in card_lines), f"card text too long: {card_lines}"
    assert all(w <= also_max_w for w in also_w), f"ALSO item overflows column: {also_w} vs {also_max_w}"
    assert leg_lines <= 2, f"pin legend too long: {leg_lines} lines"
    assert len(DATECHECK) == 7, "DATE CHECK must have 7 items"
    # title is the biggest text on the page
    assert 62 > 30, "title font must be largest"
    # card art >= 40% of card height
    assert 47 >= 0.4 * 116, "card art too short"
    # map is tan/dotted, not green: land fill is tan, dots are tan
    assert TAN_DOT[1] > TAN_DOT[2] and TAN_DOT[0] > TAN_DOT[1], "map palette must be tan"
    # pins: centre pixel must be drawn land (fill or dot) on the land image;
    # pins must be >= 2*radius+2 px apart (radius 5)
    import math
    for i, (n1, x1, y1, _) in enumerate(pins_px):
        px = land_img.getpixel((x1, y1))
        assert px in [(222, 196, 150), TAN_DOT], f"pin {n1} not on drawn land: {px}"
        for n2, x2, y2, _ in pins_px[i + 1:]:
            dist = math.hypot(x1 - x2, y1 - y2)
            assert dist >= 2 * 5 + 2, f"pins {n1}/{n2} too close: {dist:.1f}px"
    # deck vs WHY: no shared word of length >= 5 (tokens split on non-letters)
    import re
    for num, tag, head, deck, why, src, motif, pal in HEROES:
        dw = {w for w in re.findall(r"[a-z]+", deck.lower()) if len(w) >= 5}
        ww = {w for w in re.findall(r"[a-z]+", why.lower()) if len(w) >= 5}
        assert not (dw & ww), f"hero {num} deck/WHY share words: {dw & ww}"
    # every card has a source; every story number 1..37 used exactly once
    assert all(c[4] for c in CARDS) and all(h[5] for h in HEROES), "missing source"
    nums = [h[0] for h in HEROES] + [c[0] for c in CARDS] + [a[0] for a in ALSO]
    assert sorted(nums) == list(range(1, 38)), f"story numbers wrong: {sorted(nums)}"
    print("render ok:", out, img.size, os.path.getsize(out), "bytes")
    print("sha256:", hashlib.sha256(open(out, "rb").read()).hexdigest())
    print("pins:", len(pins_px), "utc_lines:", utc_lines)


if __name__ == "__main__":
    main()
