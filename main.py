#!/usr/bin/env python3
"""news-image-20261127 v1: one 1024x1024 PNG summing up Fri 27 Nov 2026.

Pure stdlib (zlib/struct/os). No network, no randomness, no clock.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default: out/entry.png).
60 stories: 3 heroes + 54 tiles (6x9 grid) + 3 footer items.
All facts sourced in FACTS.md; audit in AUDIT.md (60 verified).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ----
CREAM = (247, 241, 227)
PAPER = (255, 253, 246)
NAVY = (18, 35, 61)
STEEL = (30, 60, 90)
GOLD = (232, 184, 75)
INK = (24, 28, 34)
GREY = (110, 112, 118)
WHITE = (255, 255, 255)
FLAME = (232, 120, 40)

REG = {
    "MIDDLE EAST": (163, 51, 39),
    "ASIA-PACIFIC": (29, 78, 137),
    "EUROPE": (39, 105, 75),
    "AMERICAS": (138, 109, 27),
    "AFRICA": (156, 74, 26),
    "SCIENCE": (75, 58, 107),
    "SPORT": (20, 85, 90),
}

px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def fill_rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        px[base:base + (x1 - x0) * 3] = row


def rect_border(x, y, w, h, c, t=1):
    fill_rect(x, y, w, t, c)
    fill_rect(x, y + h - t, w, t, c)
    fill_rect(x, y, t, h, c)
    fill_rect(x + w - t, y, t, h, c)


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, c)


def triangle(x0, y0, x1, y1, x2, y2, c):
    ys = sorted([y0, y1, y2])
    for yy in range(ys[0], ys[2] + 1):
        xs = []
        for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                 (x2, y2, x0, y0)):
            if ay == by:
                continue
            if min(ay, by) <= yy <= max(ay, by):
                xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        if len(xs) >= 2:
            for xx in range(int(min(xs)), int(max(xs)) + 1):
                set_px(xx, yy, c)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---- 5x7 bitmap font (own table; all text is uppercase) ----
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "+": ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for cc in range(5):
                if row[cc] == "1":
                    fill_rect(cx + cc * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale


def draw_text_center(y, s, scale, c, cx=W // 2):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_chars):
    lines, cur = [], ""
    for w in s.split(" "):
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        elif cur:
            cur = cur + " " + w
        else:
            cur = w
    if cur:
        lines.append(cur)
    return lines

# ---- story data: 3 heroes + 54 tiles + 3 footer = 60 stories ----
# Every tile headline wraps to <= 3 lines at 13 chars; heroes <= 3 at 16.
# Sources are listed in FACTS.md. All events 27 Nov 2026 (any timezone)
# or late 26 Nov first reported in the overnight 27-Nov cycle.

HEROES = [
    {"kicker": "ASIA-PACIFIC  |  JUSTICE", "color": REG["ASIA-PACIFIC"],
     "bg": NAVY, "icon": "gavel",
     "title": "DUTERTE ICC TRIAL SET TO START",
     "detail": "PLEA MONDAY, 85 MURDERS"},
    {"kicker": "AMERICAS  |  BLACK FRIDAY", "color": REG["AMERICAS"],
     "bg": (138, 109, 27), "icon": "cart",
     "title": "BLACK FRIDAY SHOPPERS BRACE AS PRICES BITE",
     "detail": "SALES TO TOP $1 TRILLION"},
    {"kicker": "MIDDLE EAST | GULF TENSIONS", "color": REG["MIDDLE EAST"],
     "bg": (122, 31, 26), "icon": "drone",
     "title": "IRAN DRONES KILL 2 ITALIANS IN KUWAIT",
     "detail": "TEHRAN DENIES ATTACK"},
]

# (region, headline, tag) — tag <= 10 chars so it fits the tile footer.
TILES = [
    # Row 1: Middle East
    ("MIDDLE EAST", "ISRAEL KILLS 9 IN GAZA OVERNIGHT", "GAZA"),
    ("MIDDLE EAST", "LNG CARRIER HITS MINE IN HORMUZ", "HORMUZ"),
    ("MIDDLE EAST", "JAZAN REFINERY HIT, 1 KILLED", "SAUDI"),
    ("MIDDLE EAST", "SAUDI, TURKEY SIGN DEFENCE DEALS", "TURKEY"),
    ("MIDDLE EAST", "IDF VOTING OPENS FOR KNESSET", "ISRAEL"),
    ("MIDDLE EAST", "YEMEN CLASHES 80 KM FROM SANAA", "YEMEN"),
    # Row 2: Middle East + Asia-Pacific
    ("MIDDLE EAST", "HOUTHIS HELD STAFFER WHO DIED", "YEMEN"),
    ("MIDDLE EAST", "NETANYAHU: 80 HAMAS KILLED IN MONTH", "ISRAEL"),
    ("ASIA-PACIFIC", "NZ FINAL VOTE COUNT DUE TODAY", "NZ"),
    ("ASIA-PACIFIC", "CHINA WARNS JAPAN ON SEA ROW", "CHINA"),
    ("ASIA-PACIFIC", "JAPAN TO TEST MISSILES IN INDIA", "JAPAN"),
    ("ASIA-PACIFIC", "TOKYO CPI STEADY AT 2.8%", "JAPAN"),
    # Row 3: Asia-Pacific + Europe
    ("ASIA-PACIFIC", "PRABOWO NAMES TWO VP PICKS", "INDONESIA"),
    ("ASIA-PACIFIC", "MISS UNIVERSE FIRST MOM WINS", "PAGEANT"),
    ("ASIA-PACIFIC", "CHINA FACES 20% US TARIFF", "TARIFFS"),
    ("ASIA-PACIFIC", "BANGKOK REFINERY FIRE SHUTS PLANT", "THAILAND"),
    ("EUROPE", "DE COS PICKED TO LEAD ECB", "ECB"),
    ("EUROPE", "EU SPLIT ON UKRAINE FUNDING", "EU"),
    # Row 4: Europe
    ("EUROPE", "EUROPE READY TO TALK TO PUTIN", "EUROPE"),
    ("EUROPE", "LITHUANIA: LABEL GRU TERRORISTS", "LITHUANIA"),
    ("EUROPE", "LATVIA: USE FROZEN ASSETS", "LATVIA"),
    ("EUROPE", "GERMANY WARNS KYIV ON WAR SPREAD", "GERMANY"),
    ("EUROPE", "SPAIN VOTES SUNDAY, PP LEADS POLLS", "SPAIN"),
    ("EUROPE", "KUSHNER: PUTIN SHUNS CEASEFIRE", "UKRAINE"),
    # Row 5: Europe + Americas
    ("EUROPE", "UKRAINIAN SETS SELF ON FIRE", "POLAND"),
    ("EUROPE", "NATO: US TROOP CUT DELAYED", "NATO"),
    ("EUROPE", "FRANCE, GERMANY SHIELD BUDGET", "EU"),
    ("AMERICAS", "TRUMP CALLS GDP FIGURES FAKE", "USA"),
    ("AMERICAS", "JUDGE BLOCKS FCC ABC REVIEW", "USA"),
    ("AMERICAS", "FEDEX JET OVERRUNS MIAMI RUNWAY", "USA"),
    # Row 6: Americas + Africa
    ("AMERICAS", "STEELERS CUT AARON RODGERS", "NFL"),
    ("AMERICAS", "MEXICO BLASTS DEA OVER FENTANYL", "MEXICO"),
    ("AMERICAS", "NASDAQ NEARS BEAR MARKET", "MARKETS"),
    ("AMERICAS", "US GROWTH REVISED UP TO 4.3%", "USA"),
    ("AMERICAS", "GOLD SINKS BELOW $3,500", "GOLD"),
    ("AFRICA", "GUINEA-BISSAU DELAYS VOTE TO 2028", "AFRICA"),
    # Row 7: Africa
    ("AFRICA", "EBOLA PASSES 12,000 CASES IN DRC", "DRC"),
    ("AFRICA", "AU BACKS SUDAN DIALOGUE PLAN", "SUDAN"),
    ("AFRICA", "RAMAPHOSA WINS COURT LIFELINE", "S. AFRICA"),
    ("AFRICA", "MLAMBO-NGCUKA DIES AT 71", "S. AFRICA"),
    ("AFRICA", "ECOWAS IN $850M RICE PLAN", "ECOWAS"),
    ("AFRICA", "GAMBIA STOPS 491 MIGRANTS", "GAMBIA"),
    # Row 8: Africa + Science
    ("AFRICA", "UN TROOPS STEP UP IN ITURI", "DRC"),
    ("AFRICA", "SOMALIA FAMINE RISK EASES", "SOMALIA"),
    ("SCIENCE", "FCC CLEARS 1M SPACEX SATELLITES", "SPACE"),
    ("SCIENCE", "MOON-SOIL POTATOES SAFE TO EAT", "SPACE"),
    ("SCIENCE", "MOON CRATERS TO SHIELD REACTORS", "SPACE"),
    ("SCIENCE", "QUANTUM PROOF FOR FALCON CRYPTO", "TECH"),
    # Row 9: Science + Sport
    ("SCIENCE", "RIEMANN PROOF CLAIM UNCHECKED", "MATH"),
    ("SPORT", "MICHIGAN ST. BEATS ARKANSAS", "70-67"),
    ("SPORT", "BEARS RALLY PAST LIONS 39-35", "NFL"),
    ("SPORT", "CAS HANDS SENEGAL AFCON FINAL WIN", "AFCON"),
    ("AMERICAS", "BRENT SETTLES AT $96.57", "OIL"),
    ("AMERICAS", "STOCKS RISE IN THIN TRADE", "MARKETS"),
]

FOOTER = [
    "ECB TRIO: BOONE, BRUNNERMEIER JOIN",
    "OPEC+ MEETS SUNDAY ON OUTPUT",
    "FED DECISION LOOMS AS RATE-RISE HOPES BUILD",
]


# ---- icons (drawn fresh; icons sit inside the 52px hero band) ----
def icon_gavel(cx, cy):
    # gavel head + handle + sound block, in gold/white on navy
    fill_rect(cx - 32, cy - 20, 64, 12, GOLD)
    fill_rect(cx - 32, cy - 20, 64, 3, WHITE)
    fill_rect(cx - 5, cy - 8, 10, 26, GOLD)
    fill_rect(cx - 18, cy + 18, 36, 5, WHITE)


def icon_cart(cx, cy):
    # shopping cart: basket, handle, two wheels
    fill_rect(cx - 38, cy - 22, 6, 4, WHITE)
    triangle(cx - 32, cy - 18, cx + 34, cy - 18, cx + 26, cy + 12,
             GOLD)
    triangle(cx - 32, cy - 18, cx + 26, cy + 12, cx - 24, cy + 12,
             GOLD)
    fill_rect(cx - 28, cy - 6, 52, 3, WHITE)
    fill_rect(cx - 28, cy + 2, 52, 3, WHITE)
    circle(cx - 14, cy + 20, 5, WHITE)
    circle(cx + 14, cy + 20, 5, WHITE)


def icon_drone(cx, cy):
    # quadcopter drone: body, arms, four rotors
    fill_rect(cx - 34, cy - 18, 68, 3, WHITE)
    fill_rect(cx - 34, cy + 15, 68, 3, WHITE)
    fill_rect(cx - 6, cy - 18, 12, 36, GOLD)
    fill_rect(cx - 16, cy - 8, 32, 16, WHITE)
    circle(cx, cy, 4, (122, 31, 26))
    circle(cx - 34, cy - 22, 5, GOLD)
    circle(cx + 34, cy - 22, 5, GOLD)
    circle(cx - 34, cy + 22, 5, GOLD)
    circle(cx + 34, cy + 22, 5, GOLD)


ICONS = {"gavel": icon_gavel, "cart": icon_cart, "drone": icon_drone}


# ---- layout ----
def compose():
    fill_rect(0, 0, W, H, CREAM)

    # masthead
    fill_rect(0, 0, W, 72, NAVY)
    fill_rect(0, 72, W, 4, GOLD)
    draw_text_center(8, "THE WORLD IN ONE DAY", 5, WHITE)
    draw_text_center(52, "FRIDAY 27 NOVEMBER 2026  -  60 STORIES", 2, GOLD)

    # heroes: 3 across
    hy, hh, hw, gap = 84, 168, 326, 8
    for i, h in enumerate(HEROES):
        x = 16 + i * (hw + gap)
        fill_rect(x, hy, hw, hh, PAPER)
        rect_border(x, hy, hw, hh, NAVY, 2)
        fill_rect(x, hy, hw, 24, h["color"])
        draw_text_center(hy + 6, h["kicker"], 2, WHITE, x + hw // 2)
        fill_rect(x, hy + 24, hw, 52, h["bg"])
        ICONS[h["icon"]](x + hw // 2, hy + 50)
        lines = wrap(h["title"], 16)[:3]
        yy = hy + 82
        for ln in lines:
            draw_text(x + 12, yy, ln, 3, INK)
            yy += 23
        draw_text(x + 12, hy + 152, h["detail"], 2, GREY)

    # section label with rule lines that stop clear of the text
    label = "AROUND THE WORLD  -  54 MORE STORIES"
    lw = text_w(label, 2)
    lx = (W - lw) // 2
    fill_rect(16, 265, lx - 16 - 16, 2, NAVY)
    fill_rect(lx + lw + 16, 265, W - 16 - (lx + lw + 16), 2, NAVY)
    draw_text(lx, 258, label, 2, NAVY)

    # tile grid: 6 cols x 9 rows
    tw, th = 159, 72
    gx, gy = 15, 274
    for idx, (region, headline, tag) in enumerate(TILES):
        col, row = idx % 6, idx // 6
        x = gx + col * (tw + gap)
        y = gy + row * (th + 6)
        fill_rect(x, y, tw, th, PAPER)
        rect_border(x, y, tw, th, NAVY, 1)
        fill_rect(x, y, tw, 8, REG[region])
        lines = wrap(headline, 13)[:3]
        yy = y + 10
        for ln in lines:
            draw_text(x + 5, yy, ln, 2, INK)
            yy += 15
        fill_rect(x + 5, y + 58, 8, 8, REG[region])
        draw_text(x + 20, y + 57, tag, 2, GREY)

    # footer
    fy = 970
    fill_rect(0, fy, W, H - fy, NAVY)
    fill_rect(0, fy, W, 4, GOLD)
    line1 = "ALSO TODAY: " + FOOTER[0] + "  |  " + FOOTER[1]
    draw_text(16, fy + 6, line1, 2, WHITE)
    draw_text(16, fy + 6, "ALSO TODAY:", 2, GOLD)
    draw_text(16, fy + 22, FOOTER[2], 2, WHITE)
    draw_text(16, fy + 38,
              "SOURCES: REUTERS, AP AND OTHERS  -  ALL EVENTS 27 NOV 2026",
              2, GOLD)


def main():
    assert len(HEROES) == 3 and len(TILES) == 54 and len(FOOTER) == 3
    for _, headline, tag in TILES:
        assert len(wrap(headline, 13)) <= 3, headline
        assert all(len(ln) <= 13 for ln in wrap(headline, 13)), headline
        assert len(tag) <= 10, tag
    for h in HEROES:
        assert len(wrap(h["title"], 16)) <= 3, h["title"]
        assert all(len(ln) <= 16 for ln in wrap(h["title"], 16)), h["title"]
        assert len(h["detail"]) <= 25, h["detail"]
        assert text_w(h["kicker"], 2) <= 326 - 4, h["kicker"]
    assert len("ALSO TODAY: " + FOOTER[0] + "  |  " + FOOTER[1]) <= 82
    compose()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    data = png_bytes()
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote %s/entry.png %d bytes" % (out, len(data)))


if __name__ == "__main__":
    main()
