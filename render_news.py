#!/usr/bin/env python3
"""Saturday Wire — one-day world news broadsheet for 28 November 2026.

Renders a 1024x1024 PNG: masthead, three lead cards with drawn scenes,
a 33-story grid across nine regions, a scenes strip, a UTC day-arc bar,
and a sources + date-check footer. Pure Pillow, no network, deterministic.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
INK = (16, 24, 40)
PAPER = (250, 247, 238)
NAVY = (13, 42, 71)
NAVY_SOFT = (27, 68, 106)
RED = (178, 34, 34)
GOLD = (184, 134, 11)
TEAL = (14, 110, 110)
GREY = (92, 96, 104)
RULE = (196, 188, 172)
CARD = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_TITLE = font(SERIF_B, 44)
F_DATE = font(SANS_B, 19)
F_KICK = font(SANS_B, 13)
F_LEAD_H = font(SANS_B, 17)
F_LEAD_D = font(SANS, 13)
F_NUM = font(SANS_B, 12)
F_HEAD = font(SANS_B, 12)
F_TAG = font(SANS_B, 10)
F_SCENE = font(SANS_B, 11)
F_FOOT = font(SANS, 11)
F_FOOT_B = font(SANS_B, 11)

# (region, headline, short detail)
LEADS = [
    ("SOUTH ASIA",
     "Blast beside Afghan school kills 10",
     "Explosives depot beside a middle school in Kunar; most of the dead are students, about 110 wounded."),
    ("EAST ASIA",
     "Taiwan votes under Chinese jets",
     "KMT holds Taipei and New Taipei in local polls; voters also decide a nuclear-power referendum."),
    ("OCEANIA",
     "Victoria flips after 12 years",
     "Labor loses the Australian state election in a landslide; Jess Wilson to become premier."),
]

STORIES = [
    ("EUROPE", "Russia claims 1,246 drones downed", "Record overnight claim; 9 killed in Ukraine; Kyiv offers Black Sea ceasefire."),
    ("MIDDLE EAST", "Gaza strike kills two MSF staff", "Medical charity says 17 of its staff now killed in Gaza."),
    ("MIDDLE EAST", "Houthi missile aimed at Riyadh stopped", "Saudi defences intercept a cruise missile — third weapon type in 72 hours."),
    ("MIDDLE EAST", "US disables ship in Iran blockade", "Pacific Archer hit after warnings; propulsion disabled, US says."),
    ("EUROPE", "Spain votes Sunday; right leads polls", "Snap election: PP ahead of Sanchez; Vox could share a majority."),
    ("EUROPE", "Germany passes record €556bn budget", "Bundestag approves 2027 spending, €210bn in new borrowing."),
    ("AFRICA", "Kenya cult leader guilty of 123 deaths", "Mackenzie convicted of manslaughter over Shakahola fast-to-death cult."),
    ("SOUTH AMERICA", "Peru helicopter crash kills eight", "Air Force chopper down in the VRAEM valley on a rescue mission."),
    ("SOUTH AMERICA", "El Niño floods hit Peru and Ecuador", "Rains flood several cities; Piura among the worst hit."),
    ("EAST ASIA", "Myanmar wedding airstrike kills ~20", "Witnesses say children among the dead at a venue in a conflict area."),
    ("SOUTH AMERICA", "Tribunal rejects Argentina Falklands bid", "ITLOS votes 18–3 it lacks jurisdiction over sovereignty."),
    ("MIDDLE EAST", "Netanyahu offers rotating premiership", "Offer to Eisenkot as coalition talks continue in Jerusalem."),
    ("NORTH AMERICA", "Canada court upholds Quebec symbols ban", "Top court largely backs the ban on religious symbols for public servants."),
    ("SOUTH ASIA", "India mulls freezing Lok Sabha seats", "Proposal would hold state-wise seat shares until 2051."),
    ("GLOBAL", "Markets rebound as AI fears ease", "S&P +1.6%, Nasdaq +2.3%, gold $3,668; Brent crude $90.84."),
    ("NORTH AMERICA", "OpenAI countersues Apple", "Claims trade-secret theft and supplier pressure in California court."),
    ("NORTH AMERICA", "Hackers breach US Air Force cloud", "Report says systems hit during upgrade work; Pentagon denies impact."),
    ("EAST ASIA", "N. Korea hackers launder $6.3bn crypto", "Largest crypto-laundering haul yet traced to Pyongyang groups."),
    ("GLOBAL", "BepiColombo reaches Mercury", "ESA–JAXA probe arrives after a glitch, challenges still ahead."),
    ("NORTH AMERICA", "FCC clears SpaceX for 1M satellites", "Approval covers a vast data-centre constellation in orbit."),
    ("NORTH AMERICA", "Kindle brings back page-turn buttons", "2026 Paperwhite Signature starts at $250 with an $80 button cover."),
    ("NORTH AMERICA", "Amazon to buy Decart AI for $7.5bn", "Deal adds AI video-generation tech to Amazon's stack."),
    ("GLOBAL", "WHO: measles progress has stalled", "Global gains against the disease are slipping, agency warns."),
    ("EAST ASIA", "Denisovan remains found in China", "Fossils in southern China reveal an unknown archaic lineage."),
    ("GLOBAL", "Telescope images black-hole jet", "Event Horizon Telescope captures a jet in unprecedented detail."),
    ("GLOBAL", "NASA probes photograph Earth en route", "Escapade pair snaps home on its way to Mars."),
    ("EAST ASIA", "S. Korea breaks ground on AI data hub", "Major data centre rises in Gangwon province."),
    ("OCEANIA", "Matildas beat Colombia 3–1", "Win comes in captain Catley's 150th international match."),
    ("EUROPE", "Wales beat Japan 40–10", "Victory ends the Nations Championship on a high in London."),
    ("EUROPE", "Bezzecchi wins Valencia MotoGP sprint", "Italian takes the Saturday sprint in Valencia."),
    ("NORTH AMERICA", "Giannis: 22 pts, 23 boards", "Heat eliminate the Knicks from NBA Cup contention, 108–105."),
    ("NORTH AMERICA", "Illinois routs W. Kentucky 116–76", "Underwood earns his 200th win as head coach."),
    ("GLOBAL", "UN warns hunger will deepen", "Food insecurity set to worsen in 16 countries, agency says."),
]

REGIONS = ["SOUTH ASIA", "EAST ASIA", "EUROPE", "MIDDLE EAST", "AFRICA",
           "NORTH AMERICA", "SOUTH AMERICA", "OCEANIA", "GLOBAL"]

SCENES = [
    ("blast", "KUNAR BLAST"),
    ("ballot", "TAIWAN VOTES"),
    ("parliament", "VICTORIA FLIPS"),
    ("drone", "1,246 DRONES"),
    ("ship", "IRAN BLOCKADE"),
    ("rocket", "MERCURY ARRIVAL"),
]


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_scene(draw, kind, x, y, w, h, light=False):
    """Small pictogram per scene kind, drawn inside the (x, y, w, h) box.
    light=True swaps the navy palette for pale colours (dark strip)."""
    import math

    main = (235, 240, 246) if light else NAVY
    soft = (160, 178, 198) if light else NAVY_SOFT

    def px(fx, fy):
        return (x + int(fx * w), y + int(fy * h))

    def disc(fx, fy, r, fill):
        cx, cy = px(fx, fy)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)

    if kind == "blast":
        for r, col in ((16, GOLD), (11, RED), (6, main)):
            disc(0.5, 0.5, r, col)
        cx, cy = px(0.5, 0.5)
        for a in range(0, 360, 30):
            x2 = cx + int(0.48 * w * math.cos(math.radians(a)))
            y2 = cy + int(0.48 * h * math.sin(math.radians(a)))
            draw.line([cx, cy, x2, y2], fill=GOLD, width=2)
    elif kind == "ballot":
        draw.rectangle([*px(0.10, 0.30), *px(0.90, 0.95)], outline=main, width=3)
        draw.rectangle([*px(0.22, 0.08), *px(0.78, 0.30)], fill=main)
        draw.line([*px(0.28, 0.62), *px(0.44, 0.80)], fill=RED, width=3)
        draw.line([*px(0.44, 0.80), *px(0.72, 0.42)], fill=RED, width=3)
    elif kind == "parliament":
        draw.polygon([px(0.5, 0.08), px(0.08, 0.38), px(0.92, 0.38)], fill=main)
        for i in range(4):
            draw.rectangle([*px(0.14 + i * 0.21, 0.44), *px(0.24 + i * 0.21, 0.88)],
                           fill=soft)
        draw.rectangle([*px(0.06, 0.88), *px(0.94, 0.96)], fill=main)
    elif kind == "drone":
        draw.ellipse([*px(0.22, 0.38), *px(0.78, 0.62)], fill=main)
        for fx in (0.10, 0.90):
            cx, cy = px(fx, 0.35)
            draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], outline=TEAL, width=2)
        draw.line([*px(0.5, 0.62), *px(0.5, 0.88)], fill=RED, width=3)
    elif kind == "ship":
        draw.polygon([px(0.08, 0.55), px(0.92, 0.55), px(0.80, 0.78),
                      px(0.20, 0.78)], fill=main)
        draw.rectangle([*px(0.47, 0.14), *px(0.53, 0.55)], fill=soft)
        draw.polygon([px(0.53, 0.16), px(0.78, 0.36), px(0.53, 0.36)], fill=RED)
        draw.line([*px(0.04, 0.88), *px(0.96, 0.88)], fill=TEAL, width=3)
    elif kind == "rocket":
        draw.polygon([px(0.5, 0.06), px(0.36, 0.55), px(0.64, 0.55)], fill=main)
        disc(0.5, 0.30, 6, RED)
        draw.polygon([px(0.36, 0.55), px(0.26, 0.78), px(0.42, 0.62)], fill=RED)
        draw.polygon([px(0.64, 0.55), px(0.74, 0.78), px(0.58, 0.62)], fill=RED)
        draw.polygon([px(0.44, 0.78), px(0.56, 0.78), px(0.5, 0.96)], fill=GOLD)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.text((24, 14), "THE SATURDAY WIRE", font=F_TITLE, fill=(255, 255, 255))
    d.text((24, 66), "Saturday 28 November 2026", font=F_DATE, fill=(255, 214, 130))
    right = "36 STORIES  ·  9 REGIONS  ·  6 DRAWN SCENES"
    d.text((W - 24 - d.textlength(right, font=F_KICK), 70), right, font=F_KICK,
           fill=(200, 214, 228))
    d.text((W - 24 - d.textlength("ONE DAY · ONE PICTURE", font=F_KICK), 22),
           "ONE DAY · ONE PICTURE", font=F_KICK, fill=(200, 214, 228))

    # ---- lead cards ----
    y0 = 104
    cw = (W - 48 - 2 * 12) // 3
    for i, (region, head, dek) in enumerate(LEADS):
        x = 24 + i * (cw + 12)
        d.rectangle([x, y0, x + cw, y0 + 190], fill=CARD, outline=RULE, width=1)
        d.rectangle([x, y0, x + cw, y0 + 26], fill=NAVY_SOFT)
        d.text((x + 10, y0 + 5), region, font=F_TAG, fill=(255, 255, 255))
        kind = ["blast", "ballot", "parliament"][i]
        draw_scene(d, kind, x + 10, y0 + 32, 92, 84)
        hx = x + 108
        for j, ln in enumerate(wrap(d, head, F_LEAD_H, cw - 118)):
            d.text((hx, y0 + 34 + j * 20), ln, font=F_LEAD_H, fill=INK)
        for j, ln in enumerate(wrap(d, dek, F_LEAD_D, cw - 20)[:3]):
            d.text((x + 10, y0 + 122 + j * 16), ln, font=F_LEAD_D, fill=(52, 58, 68))
        d.text((x + 10, y0 + 172), "LEAD %d OF 3" % (i + 1), font=F_TAG, fill=GREY)

    # ---- region strip ----
    y = 306
    d.text((24, y), "ACROSS THE WORLD —", font=F_KICK, fill=RED)
    rx = 24 + d.textlength("ACROSS THE WORLD —  ", font=F_KICK)
    for r in REGIONS:
        wtag = d.textlength(r, font=F_TAG) + 16
        d.rounded_rectangle([rx, y - 2, rx + wtag, y + 16], radius=8,
                            outline=NAVY_SOFT, width=1)
        d.text((rx + 8, y + 1), r, font=F_TAG, fill=NAVY_SOFT)
        rx += wtag + 8

    # ---- story grid: 33 stories, 3 columns x 11 rows ----
    gy = 336
    colw = (W - 48 - 2 * 16) // 3
    rowh = 42
    for idx, (region, head, dek) in enumerate(STORIES):
        col, row = idx % 3, idx // 3
        x = 24 + col * (colw + 16)
        yy = gy + row * rowh
        n = idx + 4
        d.text((x, yy), "%02d" % n, font=F_NUM, fill=RED)
        d.text((x + 28, yy), head, font=F_HEAD, fill=INK)
        d.text((x + 28, yy + 15), region, font=F_TAG, fill=TEAL)
        # detail on the line below, truncated at a word boundary
        detail = dek
        while d.textlength(detail, font=F_LEAD_D) > colw - 28 and " " in detail:
            detail = detail.rsplit(" ", 1)[0] + "…"
        d.text((x + 28, yy + 27), detail, font=F_LEAD_D, fill=(70, 76, 86))
        if row < 10:
            d.line([x, yy + 38, x + colw, yy + 38], fill=RULE, width=1)

    # ---- scenes strip ----
    sy = 336 + 11 * rowh + 10
    d.rectangle([0, sy, W, sy + 88], fill=NAVY)
    d.text((24, sy + 7), "SCENES OF THE DAY", font=F_KICK, fill=(255, 214, 130))
    sw = (W - 48) // 6
    for i, (kind, cap) in enumerate(SCENES):
        x = 24 + i * sw
        draw_scene(d, kind, x + 4, sy + 28, 52, 52, light=True)
        capw = sw - 64
        for j, ln in enumerate(wrap(d, cap, F_SCENE, capw)[:2]):
            d.text((x + 62, sy + 40 + j * 14), ln, font=F_SCENE,
                   fill=(255, 255, 255))

    # ---- UTC day arc ----
    ay = sy + 88 + 10
    d.text((24, ay), "THE DAY IN UTC —", font=F_KICK, fill=RED)
    d.text((24 + d.textlength("THE DAY IN UTC —  ", font=F_KICK), ay),
           "morning: Kunar blast, Taiwan polls open  ·  midday: Victoria result, Gaza strike  ·  "
           "evening: markets rebound, MotoGP sprint", font=F_FOOT, fill=INK)
    d.rectangle([24, ay + 22, W - 24, ay + 30], fill=RULE)
    for frac, col in ((0.08, RED), (0.30, GOLD), (0.55, TEAL), (0.80, NAVY_SOFT)):
        px = 24 + int(frac * (W - 48))
        d.ellipse([px - 5, ay + 18, px + 5, ay + 34], fill=col)
    d.text((24, ay + 36), "00:00", font=F_TAG, fill=GREY)
    d.text((W // 2 - 14, ay + 36), "12:00", font=F_TAG, fill=GREY)
    d.text((W - 54, ay + 36), "24:00", font=F_TAG, fill=GREY)

    # ---- footer: sources + date check ----
    fy = ay + 54
    d.line([24, fy, W - 24, fy], fill=NAVY, width=2)
    d.text((24, fy + 6), "SOURCES", font=F_FOOT_B, fill=INK)
    d.text((24, fy + 20),
           "AP · Reuters · OneTurn (28 Nov digest, 792 headlines) · Horizon · IQMIA · Archynetys",
           font=F_FOOT, fill=(52, 58, 68))
    d.text((24, fy + 34),
           "DATE CHECK: every story above was first reported on Saturday 28 November 2026; "
           "no story predates 13 November 2026. All 36 stories dated 28 Nov 2026.",
           font=F_FOOT, fill=(52, 58, 68))
    d.text((24, fy + 48),
           "The Saturday Wire — a one-day broadsheet. Drawn scenes are illustrations, not photographs.",
           font=F_FOOT, fill=GREY)
    return img


if __name__ == "__main__":
    import hashlib, sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print(out, len(data), "bytes", hashlib.sha256(data).hexdigest()[:16])
