#!/usr/bin/env python3
"""Build-time renderer for the regions-grid news image.

Renders entry.png (1024x1024) with PIL + DejaVu Sans at build time.
The shipped program (main.py) is a pure-stdlib copier and never touches
PIL or fonts at runtime.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
F_TITLE = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 36)
F_SUB = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 15)
F_PANEL = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 13)
F_TAG = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 10)
F_BODY = ImageFont.truetype(FONT_DIR + "DejaVuSans.ttf", 12)
F_LEAD = ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", 12)
F_FOOT = ImageFont.truetype(FONT_DIR + "DejaVuSans.ttf", 11)

NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
PAPER = (247, 243, 234)
PANEL_BG = (255, 255, 255)
PANEL_BORDER = (201, 194, 180)
INK = (26, 26, 26)
MUTED = (90, 86, 78)

# (region title, bar colour, [(lead, text), ...])
REGIONS = [
    ("WESTERN EUROPE", (31, 78, 121), [
        ("SPAIN: ", "PP wins snap election \u2014 132 seats; PSOE 116, Vox 52. S\u00e1nchez concedes defeat."),
        ("SPAIN: ", "Record turnout ends S\u00e1nchez's 8 years; right bloc takes 184 of 350 seats."),
        ("SWITZERLAND: ", "Voters ease arms-export rules, 54.3% yes, for 36 partner countries."),
        ("SWITZERLAND: ", "Loud fireworks banned in private use, 59.8% yes, in all 26 cantons."),
    ]),
    ("EASTERN EUROPE", (123, 45, 38), [
        ("GEORGIA: ", "Tens of thousands rally in Tbilisi for EU path, 2 years after talks froze."),
        ("UKRAINE: ", "Russia says 1,017 drones downed overnight; strikes kill at least 4."),
        ("UKRAINE: ", "Zelenskyy offers front-line ceasefire; Trump calls it \u201cprogress\u201d."),
    ]),
    ("MIDDLE EAST", (138, 109, 27), [
        ("GAZA: ", "UN \u201coutraged\u201d as Israeli strike kills 2 MSF staff at Gaza City clinic."),
        ("GAZA: ", "Israeli strikes kill 8 Palestinians on Saturday, civil defence says."),
        ("HORMUZ: ", "Guards claim a third tanker hit a mine; two tankers hit mines earlier."),
        ("IRAN: ", "Rial crosses 3,000,000 per dollar for the first time \u2014 a record low."),
    ]),
    ("EAST ASIA", (46, 107, 79), [
        ("TAIWAN: ", "Chiang Wan-an re-elected Taipei mayor with 53.7%; DPP doubles local seats."),
        ("TAIWAN: ", "Voters back dropping the nuclear-free policy in referendum."),
        ("SPACE: ", "Shenzhou-23 lands with Pakistan's first astronaut, Muhammad Zeeshan Ali."),
        ("MYANMAR: ", "Strikes kill 60+ in 3 days; wedding venue hit in Mobye, 21 dead."),
    ]),
    ("SOUTH ASIA & OCEANIA", (91, 74, 138), [
        ("PAKISTAN: ", "Gunmen abduct and kill 11 coal miners in Balochistan's Kohlu district."),
        ("AUSTRALIA: ", "Bondi hero Ahmed Al-Ahmed wins the Cross of Valour, top bravery honour."),
        ("AUSTRALIA: ", "Harry Styles fan hospitalised after balcony fall at Melbourne concert."),
    ]),
    ("AFRICA", (163, 84, 31), [
        ("SUDAN: ", "Drone strikes kill 14 civilians in West Kordofan, monitor says."),
        ("UGANDA: ", "Africa's first mRNA Ebola vaccine trial opens, enrolling 224 volunteers."),
        ("HEALTH: ", "WHO says measles deaths hit a historic low \u2014 72,000 in 2025."),
    ]),
    ("NORTH AMERICA", (15, 118, 110), [
        ("LOS ANGELES: ", "M5.0 quake off Manhattan Beach; 100+ aftershocks into Sunday."),
        ("USA: ", "Regulators seize United Fidelity Bank \u2014 biggest failure since 2024."),
        ("USA: ", "Supreme Court to hear AR-15 ban arguments on Wednesday."),
    ]),
    ("LATIN AMERICA", (157, 44, 90), [
        ("FOOTBALL: ", "Palmeiras beat Estudiantes 1-0 to win a fourth Copa Libertadores."),
        ("EL NI\u00d1O: ", "Floods swamp Peru and Ecuador; 34 dead in Ecuador since August."),
        ("PERU: ", "Piura gets a record 143mm of rain in 24 hours; 2,000 families affected."),
    ]),
    ("SPORT", (55, 65, 81), [
        ("F1: ", "Antonelli wins Qatar GP \u2014 his 10th win of a title-winning season."),
        ("MOTOGP: ", "Fernandez wins Valencia; Marquez bows out with a farewell P2."),
        ("TENNIS: ", "Italy beat Spain 2-1 to win a fourth straight Davis Cup in Bologna."),
    ]),
    ("MARKETS & MONEY", (21, 94, 117), [
        ("FRANCE: ", "Economy slips into recession as Q3 GDP falls 0.2%."),
        ("FRANCE: ", "S&P cuts outlook to negative; A+ affirmed as deficit hits 5.5% of GDP."),
        ("FRANCE: ", "Budget deficit seen at 5.3% of GDP in 2027, debt still rising."),
        ("SHIPPING: ", "17 tankers hit in the Strait of Hormuz in November, JMIC counts."),
    ]),
    ("HEALTH & SCIENCE", (77, 124, 15), [
        ("MEASLES: ", "US loses elimination status after 5,412 cases in 2026."),
        ("EBOLA: ", "DRC outbreak tops 11,000 cases; trials of 2 vaccines to start Monday."),
        ("VACCINES: ", "Measles shots have saved 60M+ lives since 2000, WHO says."),
    ]),
    ("ALSO TODAY", (120, 53, 15), [
        ("MUSIC: ", "Beach Boys co-founder Mike Love dies at 85."),
        ("SPAIN: ", "Vox set to enter government \u2014 first far-right role since Franco."),
        ("GEORGIA: ", "PM says ready to start EU accession talks \u201ctoday\u201d."),
    ]),
]


def wrap_segments(draw, segments, max_w):
    """Wrap [(text, font), ...] into lines of (text, font) runs."""
    lines, cur, cur_w = [], [], 0
    for text, font in segments:
        for word in text.split(" "):
            w = draw.textlength(word + " ", font=font)
            if cur and cur_w + w > max_w:
                lines.append(cur)
                cur, cur_w = [], 0
            cur.append((word + " ", font))
            cur_w += w
    if cur:
        lines.append(cur)
    return lines


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header ----
    d.rectangle([0, 0, W, 78], fill=NAVY)
    d.rectangle([0, 78, W, 82], fill=GOLD)
    d.text((18, 10), "SUNDAY 29 NOVEMBER 2026", font=F_TITLE, fill=(255, 255, 255))
    d.text((18, 52), "THE WORLD BY REGION  \u00b7  40 STORIES  \u00b7  12 REGIONS",
           font=F_SUB, fill=(201, 162, 39))

    # ---- grid ----
    gx, gy = 12, 90
    gap = 8
    col_w = (W - 2 * gx - 3 * gap) // 4
    row_h = (976 - gy - 2 * gap) // 3
    for i, (title, colour, stories) in enumerate(REGIONS):
        x = gx + (i % 4) * (col_w + gap)
        y = gy + (i // 4) * (row_h + gap)
        d.rectangle([x, y, x + col_w, y + row_h], fill=PANEL_BG,
                    outline=PANEL_BORDER, width=1)
        d.rectangle([x, y, x + col_w, y + 26], fill=colour)
        d.text((x + 8, y + 6), title, font=F_PANEL, fill=(255, 255, 255))
        tag = "29 NOV"
        tw = d.textlength(tag, font=F_TAG)
        d.text((x + col_w - tw - 8, y + 8), tag, font=F_TAG,
               fill=(255, 255, 255))
        sy = y + 34
        for lead, text in stories:
            lines = wrap_segments(
                d, [(lead, F_LEAD), (text, F_BODY)], col_w - 22)
            for li, line in enumerate(lines):
                lx = x + 12
                for word, font in line:
                    d.text((lx, sy), word, font=font, fill=INK)
                    lx += d.textlength(word, font=font)
                sy += 16
            sy += 8

    # ---- footer ----
    d.text((12, 984),
           "Every story above happened, or was first reported, on 29 November 2026.",
           font=F_FOOT, fill=MUTED)
    src = "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 WHO \u00b7 UN \u00b7 AFP"
    sw = d.textlength(src, font=F_FOOT)
    d.text((W - 12 - sw, 984), src, font=F_FOOT, fill=MUTED)

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
