#!/usr/bin/env python3
"""Render the 28 November 2026 world-news broadsheet (1024x1024 PNG).

Draws 50 verified stories from the day: 3 illustrated leads, 13 illustrated
medium stories, a 34-item numbered list, a pinned world map, a date-check box
and a sources line. Pure PIL, no network, fully deterministic.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 24  # outer margin

# --- palette: saturated, dark navy paper with cream text -------------------
NAVY = (10, 26, 51)
NAVY2 = (16, 40, 76)
PANEL = (19, 47, 88)
PANEL2 = (24, 56, 102)
CREAM = (245, 239, 224)
GOLD = (242, 183, 5)
RED = (230, 57, 70)
TEAL = (46, 196, 182)
LILAC = (179, 136, 235)
SKY = (96, 165, 250)
ORANGE = (249, 115, 22)
GREEN = (74, 222, 128)
MUTED = (168, 186, 214)
LINE = (242, 183, 5)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, f, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, text, f, x, y, max_w, fill, leading=None, max_lines=None):
    """Draw wrapped text; returns the y just below the last line."""
    if leading is None:
        leading = int(f.size * 1.22)
    lines = wrap(d, text, f, max_w)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        # trim the last line and add an ellipsis
        while lines and d.textlength(lines[-1] + "...", font=f) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "..."
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def panel(d, box, fill=PANEL, outline=None, width=1):
    d.rounded_rectangle(box, radius=8, fill=fill,
                        outline=outline, width=width)


# --------------------------------------------------------------------------
# Lead illustrations (simple flat drawings inside each lead panel)
# --------------------------------------------------------------------------
def ill_gulf(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(13, 48, 84))
    d.ellipse([x1 - 46, y0 + 4, x1 - 12, y0 + 32], fill=ORANGE)  # low sun
    for i, wy in enumerate((y1 - 22, y1 - 13, y1 - 6)):
        d.arc([x0 + 4, wy - 7, x1 - 4, wy + 8], 0, 180,
              fill=TEAL if i % 2 == 0 else SKY, width=3)
    # ship: hull, deck, containers, funnel
    d.polygon([(x0 + 30, y1 - 32), (x0 + 210, y1 - 32),
               (x0 + 196, y1 - 12), (x0 + 44, y1 - 12)], fill=(226, 232, 240))
    d.rectangle([x0 + 52, y1 - 52, x0 + 96, y1 - 32], fill=RED)
    d.rectangle([x0 + 102, y1 - 52, x0 + 146, y1 - 32], fill=GOLD)
    d.rectangle([x0 + 152, y1 - 52, x0 + 186, y1 - 32], fill=TEAL)
    d.rectangle([x0 + 196, y1 - 56, x0 + 208, y1 - 32], fill=(40, 40, 40))
    # small drone silhouette above the strait
    d.ellipse([x0 + 236, y0 + 12, x0 + 256, y0 + 22], fill=CREAM)
    d.line([x0 + 230, y0 + 17, x0 + 262, y0 + 17], fill=CREAM, width=2)


def ill_taiwan(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(18, 58, 66))
    # ballot box
    d.rounded_rectangle([x0 + 96, y0 + 30, x0 + 204, y1 - 6], radius=6,
                        fill=(226, 232, 240))
    d.rectangle([x0 + 122, y0 + 26, x0 + 178, y0 + 32], fill=(40, 40, 40))
    # ballot paper sliding in, with a check mark
    d.polygon([(x0 + 130, y0 + 4), (x0 + 170, y0 + 2),
               (x0 + 174, y0 + 28), (x0 + 134, y0 + 30)], fill=CREAM,
              outline=(40, 40, 40))
    d.line([x0 + 140, y0 + 18, x0 + 148, y0 + 25, x0 + 164, y0 + 8],
           fill=GREEN, width=4)
    # small flag stripes top-left
    d.rectangle([x0 + 10, y0 + 6, x0 + 66, y0 + 14], fill=RED)
    d.rectangle([x0 + 10, y0 + 16, x0 + 66, y0 + 24], fill=CREAM)
    d.rectangle([x0 + 10, y0 + 26, x0 + 66, y0 + 34], fill=SKY)
    d.text((x0 + 12, y1 - 20), "53.7%", font=font(SANS_B, 14), fill=GOLD)


def ill_parade(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(38, 64, 120))
    # storm cloud with rain, top right
    d.ellipse([x1 - 96, y0 + 4, x1 - 40, y0 + 34], fill=(90, 100, 120))
    d.ellipse([x1 - 116, y0 + 12, x1 - 62, y0 + 40], fill=(110, 120, 140))
    for rx in range(x1 - 108, x1 - 44, 12):
        d.line([rx, y0 + 44, rx - 3, y0 + 54], fill=SKY, width=2)
    # big red parade balloon
    d.ellipse([x0 + 30, y0 + 6, x0 + 112, y0 + 46], fill=RED)
    d.ellipse([x0 + 42, y0 + 11, x0 + 64, y0 + 25], fill=(255, 120, 120))
    d.line([x0 + 71, y0 + 46, x0 + 71, y1 - 8], fill=CREAM, width=2)
    d.polygon([(x0 + 62, y1 - 10), (x0 + 80, y1 - 10),
               (x0 + 76, y1 - 2), (x0 + 66, y1 - 2)], fill=GOLD)
    # skyline + confetti
    for bx, bw, bh in ((x0 + 150, 34, 30), (x0 + 190, 26, 44),
                       (x0 + 222, 30, 26), (x0 + 258, 24, 38)):
        d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(20, 36, 66))
    for cx, cy, c in ((x0 + 140, y0 + 18, GOLD), (x0 + 210, y0 + 12, TEAL),
                      (x0 + 250, y0 + 30, LILAC), (x0 + 170, y0 + 44, ORANGE)):
        d.ellipse([cx, cy, cx + 6, cy + 6], fill=c)


# --------------------------------------------------------------------------
# Medium-story stamp icons (small white glyphs on a coloured disc)
# --------------------------------------------------------------------------
def icon_oil(d, cx, cy):
    d.line([cx - 8, cy + 8, cx, cy - 10, cx + 8, cy + 8], fill=CREAM, width=2)
    d.line([cx - 8, cy + 8, cx + 8, cy + 8], fill=CREAM, width=2)


def icon_blast(d, cx, cy):
    for a in range(0, 360, 45):
        import math
        x2 = cx + 9 * math.cos(math.radians(a))
        y2 = cy + 9 * math.sin(math.radians(a))
        d.line([cx, cy, x2, y2], fill=CREAM, width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=CREAM)


def icon_march(d, cx, cy):
    for dx in (-7, 0, 7):
        d.ellipse([cx + dx - 2, cy - 9, cx + dx + 2, cy - 5], fill=CREAM)
        d.line([cx + dx, cy - 4, cx + dx, cy + 5], fill=CREAM, width=2)


def icon_laptop(d, cx, cy):
    d.rectangle([cx - 8, cy - 6, cx + 8, cy + 4], outline=CREAM, width=2)
    d.line([cx - 10, cy + 7, cx + 10, cy + 7], fill=CREAM, width=2)


def icon_talk(d, cx, cy):
    d.ellipse([cx - 9, cy - 8, cx + 9, cy + 5], outline=CREAM, width=2)
    d.polygon([(cx - 3, cy + 5), (cx + 2, cy + 5), (cx - 4, cy + 10)],
              fill=CREAM)


def icon_troop(d, cx, cy):
    d.arc([cx - 8, cy - 8, cx + 8, cy + 4], 180, 360, fill=CREAM, width=2)
    d.line([cx - 8, cy + 2, cx + 8, cy + 2], fill=CREAM, width=2)
    d.line([cx - 6, cy + 6, cx + 6, cy + 6], fill=CREAM, width=2)


def icon_cross(d, cx, cy):
    d.line([cx, cy - 9, cx, cy + 9], fill=CREAM, width=3)
    d.line([cx - 9, cy, cx + 9, cy], fill=CREAM, width=3)


def icon_ballot(d, cx, cy):
    d.rectangle([cx - 8, cy - 2, cx + 8, cy + 8], outline=CREAM, width=2)
    d.line([cx - 4, cy + 3, cx - 1, cy + 6, cx + 6, cy - 4],
           fill=CREAM, width=2)


def icon_fuel(d, cx, cy):
    d.polygon([(cx, cy - 10), (cx + 7, cy + 2), (cx + 7, cy + 8),
               (cx - 7, cy + 8), (cx - 7, cy + 2)], fill=CREAM)


def icon_whistle(d, cx, cy):
    d.ellipse([cx - 8, cy - 3, cx + 3, cy + 8], outline=CREAM, width=2)
    d.line([cx + 3, cy - 1, cx + 9, cy - 5], fill=CREAM, width=2)


def icon_bag(d, cx, cy):
    d.rectangle([cx - 7, cy - 3, cx + 7, cy + 9], outline=CREAM, width=2)
    d.arc([cx - 4, cy - 8, cx + 4, cy + 0], 180, 360, fill=CREAM, width=2)


def icon_ball(d, cx, cy):
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=CREAM, width=2)
    d.polygon([(cx, cy - 4), (cx + 4, cy - 1), (cx + 2, cy + 4),
               (cx - 2, cy + 4), (cx - 4, cy - 1)], fill=CREAM)


def icon_bike(d, cx, cy):
    d.ellipse([cx - 9, cy + 1, cx - 1, cy + 9], outline=CREAM, width=2)
    d.ellipse([cx + 1, cy + 1, cx + 9, cy + 9], outline=CREAM, width=2)
    d.line([cx - 5, cy + 5, cx + 5, cy + 5], fill=CREAM, width=2)
    d.line([cx, cy + 5, cx + 2, cy - 6], fill=CREAM, width=2)


ICONS = [icon_oil, icon_blast, icon_march, icon_laptop, icon_talk,
         icon_troop, icon_cross, icon_ballot, icon_fuel, icon_whistle,
         icon_bag, icon_ball, icon_bike]
ICON_COLORS = [ORANGE, RED, GOLD, SKY, LILAC, GREEN, TEAL, GOLD, SKY,
               RED, GREEN, ORANGE, LILAC]

# --------------------------------------------------------------------------
# Content (from the 28 November 2026 slate)
# --------------------------------------------------------------------------
LEADS = [
    ("GULF WAR ESCALATES",
     "US disables a ship leaving Iran's Bandar Abbas; Iran says it "
     "downed a drone over Hormuz; Saudi Arabia downs a Houthi missile "
     "aimed at Riyadh.",
     ill_gulf, "THE GULF"),
    ("TAIWAN VOTES — KMT HOLDS TAIPEI",
     "Chiang Wan-an is re-elected Taipei mayor with 53.7%; KMT wins 11 of "
     "22 seats, DPP takes Taichung. Nuclear referendum passes.",
     ill_taiwan, "TAIPEI"),
    ("MACY'S 100TH PARADE RETURNS",
     "The centenary parade is finally held after its first-ever "
     "postponement. Over 400,000 still lack power on the US East Coast.",
     ill_parade, "NEW YORK"),
]

MEDIUMS = [
    "Falklands oil: tribunal rules 18–3 against Argentina; Sea Lion drilling from March 2027",
    "School blast in Kunar, Afghanistan kills 7 and wounds 97",
    "Thousands march in Tirana on Independence Day demanding PM Rama resign",
    "Cyberattack hits Britain's DWP; benefit and pension services go offline",
    "Trump says he asked Putin to “pull back” in Europe; Zelenskyy urges US pressure",
    "Pakistan announces troop deployment to Saudi Arabia; troops leave on Saturday",
    "MSF mourns staff killed in Gaza; its Gaza City clinic suspends services",
    "Spain enters reflection day ahead of Sunday's general election",
    "Russia extends its jet-fuel export ban until 31 March 2027",
    "UEFA probes violence at Besiktas–Hapoel Beer-Sheva and Marseille–Levski Sofia",
    "Black Friday online sales hit a record $13.1bn, up 11% — Adobe",
    "Brentford stun Man Utd 4–0 at Old Trafford, first win there since 1937",
    "Marc Marquez announces MotoGP retirement after an 8th world title",
]

BRIEF = [
    "Qatar's LNG exports hit their highest since the US–Iran war began.",
    "Akasa Air extends Saudi flight suspensions to January 2027.",
    "Cargo ship hijacked off the Yemen coast is now free; crew safe (UKMTO).",
    "“Millions starving” in Yemen's north, an NGO warns.",
    "Eight countries call for Palestinian elections in the first quarter of 2027.",
    "Canada condemns the Iran drone strikes on Kuwait; Italy links the drones to Iran.",
    "Bahrain summons Lebanon's ambassador after a 26 Nov religious gathering.",
    "Iran's security chief warns against “foreigners” harming economic ties with Iraq.",
    "Iran's president warns against wasting gas ahead of winter.",
    "Ukraine marks Holodomor remembrance day; Zelenskyy attends the Kyiv ceremony.",
    "Peru: defence ministry confirms the deaths of eight military personnel.",
    "Canada's court largely upholds Quebec's Bill 21 ban on religious symbols.",
    "Strobe Talbott, key US negotiator in the 1998 nuclear standoff, dies at 80.",
    "Anita DeFrantz, first female vice-president of the IOC, dies at 74.",
    "Global fashion brands shift orders from Bangladesh to India amid unrest.",
    "Eight found dead on a migrant boat off the Canary Islands.",
    "Serbia's victorious students pick an academic as presidential candidate.",
    "DR Congo Ebola outbreak passes 12,021 cases, nearly 5,900 dead.",
    "DR Congo to halt all cobalt exports from 30 November.",
    "Rahul Gandhi calls the proposed 850-seat Lok Sabha expansion the BJP's “escape plan”.",
    "INDIA bloc decides to oppose the Delimitation Bill in Parliament.",
    "27 Bangladeshi nationals held in Gurugram are deported.",
    "Philippine VP not hopeful of a fair hearing in her father's trial.",
    "France issues a warrant for a German man in a migrant probe.",
    "164 foreigners trafficked for cyber fraud rescued in India.",
    "AI model fills the void in an unfinished Gogol novel, angering purists.",
    "Kremlin not happy with Armenia's EU ambitions.",
    "Fleeing murder suspect crashes into an elephant.",
    "Leeds beat Coventry 3–0; Ipswich draw 2–2 with Aston Villa.",
    "Alavés shock Real Madrid 2–1 at the Bernabéu; Inter thrash Genoa 4–0.",
    "Rayners hits a hat-trick as Sundowns beat Kruger United 5–1.",
    "Salesforce: Black Friday global online sales $82.7bn, US $19.1bn.",
    "Mastercard: Black Friday retail sales +5.8% excluding autos and fuel.",
    "Shopify merchants did $7.6bn on Black Friday, up 21%.",
]

SOURCES = ("Sources: Reuters · AP · Al Jazeera · CNA · Anadolu · Dawn · "
           "The Hindu · Gulf News · UN News · Taipei Times · Open Chronicle "
           "· PowerOutage.us · Adobe · BBC")

# --------------------------------------------------------------------------
# World map (simplified continent outlines, normalised coords)
# --------------------------------------------------------------------------
CONTINENTS = [
    [(0.05, 0.28), (0.10, 0.18), (0.20, 0.12), (0.30, 0.16), (0.32, 0.24),
     (0.26, 0.30), (0.22, 0.38), (0.16, 0.42), (0.10, 0.38), (0.05, 0.33)],
    [(0.33, 0.10), (0.37, 0.08), (0.38, 0.13), (0.34, 0.15)],  # Greenland
    [(0.24, 0.50), (0.30, 0.48), (0.34, 0.54), (0.32, 0.66),
     (0.27, 0.78), (0.24, 0.70), (0.22, 0.58)],  # South America
    [(0.47, 0.20), (0.52, 0.16), (0.56, 0.20), (0.55, 0.26),
     (0.50, 0.28), (0.47, 0.25)],  # Europe
    [(0.47, 0.38), (0.54, 0.36), (0.58, 0.42), (0.56, 0.54),
     (0.52, 0.64), (0.48, 0.56), (0.46, 0.46)],  # Africa
    [(0.58, 0.16), (0.68, 0.10), (0.82, 0.12), (0.92, 0.18), (0.95, 0.26),
     (0.88, 0.32), (0.80, 0.36), (0.72, 0.30), (0.64, 0.32),
     (0.58, 0.26)],  # Asia
    [(0.82, 0.62), (0.90, 0.60), (0.94, 0.66), (0.90, 0.72),
     (0.83, 0.70)],  # Australia
]
# (nx, ny, label, label dx, label dy) — None label means an unlabeled dot
PINS = [
    (0.24, 0.30, "NEW YORK", 7, -6),
    (0.48, 0.22, "LONDON", 7, -14),
    (0.46, 0.28, None, 0, 0),
    (0.53, 0.27, None, 0, 0),
    (0.58, 0.34, None, 0, 0),
    (0.66, 0.34, "HORMUZ", 7, 8),
    (0.70, 0.30, "KABUL", 7, -14),
    (0.85, 0.36, "TAIPEI", 7, -6),
]


def draw_map(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(13, 48, 84))
    w, h = x1 - x0, y1 - y0
    for poly in CONTINENTS:
        pts = [(x0 + nx * w, y0 + ny * h) for nx, ny in poly]
        d.polygon(pts, fill=TEAL)
    for nx, ny, label, dx, dy in PINS:
        px, py = x0 + nx * w, y0 + ny * h
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                  outline=CREAM, width=1)
        if label:
            d.text((px + dx, py + dy), label, font=font(SANS_B, 9),
                   fill=CREAM)


# --------------------------------------------------------------------------
def render():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 7], fill=GOLD)

    # ---- masthead ---------------------------------------------------------
    title_f = font(SERIF_B, 52)
    d.text((W // 2, 14), "THE WORLD TODAY", font=title_f, fill=CREAM,
           anchor="ma")
    sub_f = font(SANS_B, 22)
    d.text((W // 2, 76), "SATURDAY  ·  28 NOVEMBER 2026",
           font=sub_f, fill=GOLD, anchor="ma")
    d.line([M, 106, W - M, 106], fill=LINE, width=2)
    d.text((M, 112), "50 STORIES FROM ONE DAY — WORLD NEWS IN ONE IMAGE",
           font=font(SANS_B, 12), fill=MUTED)

    # ---- three illustrated leads ------------------------------------------
    lead_y0, lead_y1 = 134, 288
    col_w = 301
    for i, (headline, summary, ill, tag) in enumerate(LEADS):
        x0 = M + i * (col_w + 24)
        x1 = x0 + col_w
        panel(d, [x0, lead_y0, x1, lead_y1], outline=GOLD, width=1)
        ill(d, x0 + 6, lead_y0 + 6, x1 - 6, lead_y0 + 62)
        d.text((x0 + 10, lead_y0 + 66), tag,
               font=font(SANS_B, 11), fill=GOLD)
        y = lead_y0 + 78
        y = draw_wrapped(d, headline, font(SANS_B, 16), x0 + 10, y,
                         col_w - 20, CREAM, leading=17, max_lines=2)
        draw_wrapped(d, summary, font(SANS, 11), x0 + 10, y + 2,
                     col_w - 20, MUTED, leading=12, max_lines=3)

    # ---- medium stories ---------------------------------------------------
    d.text((M, 296), "ALSO TODAY", font=font(SANS_B, 15), fill=GOLD)
    d.line([M + 108, 305, W - M, 305], fill=(60, 80, 120), width=1)
    med_y0, med_y1 = 314, 494
    rows = 7
    row_h = (med_y1 - med_y0) // rows
    col_x = [M, M + 500]
    col_wm = 476
    for idx, text in enumerate(MEDIUMS):
        col = 0 if idx < 7 else 1
        row = idx if idx < 7 else idx - 7
        x0 = col_x[col]
        y0 = med_y0 + row * row_h
        cx, cy = x0 + 12, y0 + row_h // 2
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12],
                  fill=ICON_COLORS[idx])
        ICONS[idx](d, cx, cy)
        draw_wrapped(d, text, font(SANS, 12), x0 + 30, y0 + 0,
                     col_wm - 30, CREAM, leading=12, max_lines=2)

    d.line([M, 502, W - M, 502], fill=LINE, width=2)

    # ---- bottom: map + date check + numbers (left), brief list (right) ----
    left_x0, left_x1 = M, 336
    d.text((left_x0, 510), "WHERE IT HAPPENED",
           font=font(SANS_B, 14), fill=GOLD)
    draw_map(d, left_x0, 532, left_x1, 696)

    # date-check box
    panel(d, [left_x0, 706, left_x1, 768], fill=PANEL2, outline=GOLD,
          width=1)
    d.text((left_x0 + 10, 712), "DATE CHECK",
           font=font(SANS_B, 13), fill=GOLD)
    draw_wrapped(d, "Saturday 28 November 2026 — every story here happened "
                 "or was first reported on this day.",
                 font(SANS, 12), left_x0 + 10, 730, left_x1 - left_x0 - 20,
                 CREAM, leading=15, max_lines=2)

    # the day in numbers
    panel(d, [left_x0, 778, left_x1, 968], fill=PANEL, outline=None)
    d.text((left_x0 + 10, 786), "THE DAY IN NUMBERS",
           font=font(SANS_B, 13), fill=GOLD)
    nums = [("$13.1bn", "record Black Friday online sales (Adobe)"),
            ("656,377", "peak US homes without power in the storm"),
            ("53.7%", "Chiang Wan-an's winning share in Taipei"),
            ("12,021", "cases in the DR Congo Ebola outbreak")]
    y = 812
    for big, small in nums:
        d.text((left_x0 + 10, y), big, font=font(SANS_B, 15), fill=CREAM)
        draw_wrapped(d, small, font(SANS, 11), left_x0 + 92, y + 2, 200,
                     MUTED, leading=13, max_lines=2)
        y += 38

    # numbered list, two columns, auto-fit the font size
    list_x0, list_x1 = 352, W - M
    d.text((list_x0, 510), "THE DAY IN BRIEF — 34 MORE STORIES",
           font=font(SANS_B, 14), fill=GOLD)
    list_y0, list_y1 = 534, 968
    gap = 16
    colw = (list_x1 - list_x0 - gap) // 2
    chosen = None
    for size in (11, 10.5, 10, 9.5):
        f = font(SANS, size)
        lead = int(size * 1.25)
        heights = []
        for item in BRIEF:
            n = len(wrap(d, item, f, colw - 26))
            heights.append(n * lead + 3)
        if max(sum(heights[:17]), sum(heights[17:])) <= list_y1 - list_y0:
            chosen = (size, f, lead)
            break
    if chosen is None:
        size = 9.5
        chosen = (size, font(SANS, size), int(size * 1.25))
    size, f, lead = chosen
    for half_idx in range(2):
        x = list_x0 + half_idx * (colw + gap)
        y = list_y0
        for j, item in enumerate(BRIEF[half_idx * 17:(half_idx + 1) * 17]):
            num = half_idx * 17 + j + 1
            d.text((x, y), f"{num}.", font=font(SANS_B, size), fill=GOLD)
            y = draw_wrapped(d, item, f, x + 26, y, colw - 26, CREAM,
                             leading=lead)

    # ---- footer ------------------------------------------------------------
    d.line([M, 978, W - M, 978], fill=LINE, width=1)
    draw_wrapped(d, SOURCES, font(SANS, 11), M, 986, W - 2 * M, MUTED,
                 leading=14, max_lines=2)

    img.save("entry.png", format="PNG", optimize=True)
    return img


if __name__ == "__main__":
    render()
    print("wrote entry.png")
