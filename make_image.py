#!/usr/bin/env python3
"""Draw the 7 December 2026 world-news front page as entry.png (1024x1024).

Newspaper front page: one lead story (Israel) plus four regional panels
(Pakistan, USA, Ukraine, Gambia). Bold shapes and large type only, so the
page stays legible shrunk to about 300 pixels. Needs Pillow locally:
    python3 make_image.py
Writes entry.png next to this script. The grader never runs this file;
main.py copies the finished entry.png.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2
W = 1024 * S
H = 1024 * S

CREAM = (247, 242, 231)
CARD = (255, 253, 246)
INK = (20, 20, 20)
RED = (193, 39, 45)
RED_BG = (250, 232, 226)
TEAL = (14, 90, 109)
NAVY = (27, 58, 95)
ORANGE = (232, 122, 26)
AMBER = (245, 178, 32)
GREEN = (34, 122, 62)
GRAY = (105, 105, 105)
DARKGRAY = (50, 50, 50)
MIDGRAY = (70, 70, 70)
WHITE = (255, 255, 255)
SAND = (232, 217, 176)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def fnt(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size * S)


def sb(size):
    return fnt("DejaVuSans-Bold.ttf", size)


def sn(size):
    return fnt("DejaVuSans.ttf", size)


def serif_b(size):
    return fnt("DejaVuSerif-Bold.ttf", size)


def p(v):
    return int(v * S)


def bx(x0, y0, x1, y1):
    return [p(x0), p(y0), p(x1), p(y1)]


def wrap(d, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if d.textlength(trial, font=font) <= p(max_w):
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def lines_at(d, x, y, lines, font, fill, lh):
    for line in lines:
        d.text((p(x), p(y)), line, font=font, fill=fill)
        y += lh
    return y


def centered(d, y, text, font, fill):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, p(y)), text, font=font, fill=fill)


def pill(d, x, y, text, fill, fg=WHITE, size=17):
    font = sb(size)
    w = d.textlength(text, font=font) / S
    d.rounded_rectangle(bx(x, y, x + w + 22, y + size + 13), radius=p(8), fill=fill)
    d.text((p(x + 11), p(y + 5)), text, font=font, fill=fg)
    return x + w + 22


def starburst(d, cx, cy, r, color):
    pts = []
    for i in range(16):
        ang = i * 3.14159265 / 8
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * __import__("math").cos(ang),
                    cy + rad * __import__("math").sin(ang)))
    d.polygon([(p(a), p(b)) for a, b in pts], fill=color)


def draw_parliament(d, cx, top):
    """Parliament pediment, columns and steps centred at cx."""
    d.polygon([(p(cx - 120), p(top + 38)), (p(cx + 120), p(top + 38)),
               (p(cx), p(top))], fill=NAVY)
    d.rectangle(bx(cx - 128, top + 38, cx + 128, top + 50), fill=NAVY)
    for i in range(6):
        x = cx - 105 + i * 42
        d.rectangle(bx(x, top + 56, x + 16, top + 128), fill=NAVY)
    d.rectangle(bx(cx - 128, top + 128, cx + 128, top + 140), fill=NAVY)
    d.rectangle(bx(cx - 140, top + 140, cx + 140, top + 152), fill=NAVY)
    d.ellipse(bx(cx - 11, top + 16, cx + 11, top + 38), fill=AMBER)


def draw_ballot(d, cx, top):
    """Ballot box with a ticked slip going in."""
    d.rectangle(bx(cx - 52, top, cx + 52, top + 62), fill=TEAL)
    d.rectangle(bx(cx - 34, top + 8, cx + 34, top + 16), fill=INK)
    slip = [(cx - 20, top - 34), (cx + 22, top - 26), (cx + 16, top + 6),
            (cx - 14, top + 2)]
    d.polygon([(p(a), p(b)) for a, b in slip], fill=WHITE, outline=INK, width=p(2))
    d.line([p(cx - 8), p(top - 14), p(cx - 1), p(top - 6)], fill=GREEN, width=p(4))
    d.line([p(cx - 1), p(top - 6), p(cx + 10), p(top - 20)], fill=GREEN, width=p(4))
    d.ellipse(bx(cx - 14, top + 26, cx + 14, top + 54), outline=WHITE, width=p(3))


def icon_mine(d, x, y):
    """Mine mountain, tunnel mouth and a blast."""
    d.polygon([(p(x + 44), p(y + 92)), (p(x + 92), p(y + 22)),
               (p(x + 128), p(y + 92))], fill=(150, 124, 94))
    d.polygon([(p(x + 4), p(y + 92)), (p(x + 54), p(y + 14)),
               (p(x + 104), p(y + 92))], fill=(120, 96, 70))
    d.pieslice(bx(x + 42, y + 56, x + 82, y + 96), start=180, end=360, fill=INK)
    d.rectangle(bx(x + 42, y + 76, x + 82, y + 92), fill=INK)
    starburst(d, x + 92, y + 44, 28, ORANGE)
    starburst(d, x + 92, y + 44, 15, AMBER)
    d.line([p(x + 18), p(y + 66), p(x + 40), p(y + 44)], fill=INK, width=p(4))
    d.rectangle(bx(x + 4, y + 92, x + 124, y + 98), fill=INK)


def icon_fed(d, x, y):
    """Rate chart: red line rising (market bet), green line falling (wanted)."""
    d.text((p(x + 2), p(y - 8)), "%", font=sb(56), fill=NAVY)
    ax, ay = x + 58, y + 96
    d.line([p(ax), p(y + 18), p(ax), p(ay)], fill=INK, width=p(3))
    d.line([p(ax), p(ay), p(x + 126), p(ay)], fill=INK, width=p(3))
    d.line([p(ax + 6), p(ay - 8), p(ax + 34), p(ay - 30), p(ax + 58), p(ay - 58)],
           fill=RED, width=p(6))
    d.polygon([(p(ax + 58), p(ay - 72)), (p(ax + 44), p(ay - 52)),
               (p(ax + 66), p(ay - 50))], fill=RED)
    d.line([p(ax + 6), p(ay - 52), p(ax + 30), p(ay - 36), p(ax + 52), p(ay - 14)],
           fill=GREEN, width=p(5))
    d.polygon([(p(ax + 52), p(ay - 2)), (p(ax + 40), p(ay - 20)),
               (p(ax + 60), p(ay - 22))], fill=GREEN)


def icon_ukraine(d, x, y):
    """Damaged apartment block with missile arcs."""
    d.rectangle(bx(x + 26, y + 22, x + 94, y + 98), fill=(150, 150, 150))
    d.polygon([(p(x + 60), p(y + 22)), (p(x + 94), p(y + 22)),
               (p(x + 94), p(y + 52))], fill=CREAM)
    for r in range(3):
        for c in range(3):
            wx, wy = x + 34 + c * 20, y + 30 + r * 22
            fill = AMBER if (r + c) % 2 == 0 else INK
            d.rectangle(bx(wx, wy, wx + 12, wy + 14), fill=fill)
    d.line([p(x + 2), p(y + 2), p(x + 34), p(y + 26)], fill=RED, width=p(4))
    d.polygon([(p(x + 38), p(y + 30)), (p(x + 24), p(y + 28)),
               (p(x + 30), p(y + 16))], fill=RED)
    d.line([p(x + 118), p(y - 2), p(x + 92), p(y + 20)], fill=RED, width=p(4))
    d.polygon([(p(x + 88), p(y + 24)), (p(x + 102), p(y + 22)),
               (p(x + 96), p(y + 10))], fill=RED)
    d.rectangle(bx(x + 16, y + 98, x + 104, y + 104), fill=INK)


def icon_gambia(d, x, y):
    """Marble ballot drum with a marble dropping in."""
    d.ellipse(bx(x + 22, y + 26, x + 102, y + 48), fill=TEAL)
    d.rectangle(bx(x + 22, y + 37, x + 102, y + 92), fill=TEAL)
    d.ellipse(bx(x + 22, y + 82, x + 102, y + 104), fill=TEAL)
    d.ellipse(bx(x + 42, y + 30, x + 82, y + 44), fill=INK)
    d.ellipse(bx(x + 52, y + 2, x + 72, y + 22), fill=RED)
    d.line([p(x + 62), p(y + 24), p(x + 62), p(y + 30)], fill=RED, width=p(3))
    d.text((p(x + 38), p(y + 56)), "VOTE", font=sb(17), fill=WHITE)


def panel(d, x, y, w, h, tag, tag_color, headline, sub, source, icon,
          fresh=None):
    d.rectangle(bx(x, y, x + w, y + h), fill=CARD, outline=INK, width=p(2))
    end_x = pill(d, x + 16, y + 12, tag, tag_color)
    if fresh:
        pill(d, end_x + 8, y + 12, fresh, INK)
    icon(d, x + w - 140, y + 66)
    hl = wrap(d, headline, sb(29), w - 168)
    yy = lines_at(d, x + 16, y + 52, hl, sb(29), INK, 35)
    lines_at(d, x + 16, yy + 6, wrap(d, sub, sn(20), w - 168), sn(20), INK, 26)
    d.text((p(x + 16), p(y + h - 30)), source, font=sb(20), fill=DARKGRAY)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    centered(d, 22, "THE WORLD TODAY", serif_b(62), INK)
    d.line([p(36), p(102), p(988), p(102)], fill=INK, width=p(3))
    d.text((p(36), p(112)), "MONDAY 7 DECEMBER 2026", font=sb(26), fill=INK)
    note = "WORLD NEWS IN ONE PAGE"
    d.text((p(988) - d.textlength(note, font=sn(18)), p(116)), note,
           font=sn(18), fill=GRAY)
    d.line([p(36), p(148), p(988), p(148)], fill=RED, width=p(4))

    # Lead story
    d.text((p(36), p(160)), "MIDDLE EAST · ISRAEL", font=sb(23), fill=RED)
    yy = lines_at(d, 36, 188, ["EISENKOT MOVES TO", "UNSEAT NETANYAHU"],
                  serif_b(46), INK, 52)
    deck = ("Ex-military chief Gadi Eisenkot told the president Sunday he has "
            "formed a government. A confidence vote in days could end "
            "Netanyahu's rule.")
    yy = lines_at(d, 36, yy + 4, wrap(d, deck, sn(21), 600), sn(21), INK, 26)
    box_top = yy + 8
    d.rectangle(bx(36, box_top, 642, box_top + 88), fill=RED_BG)
    d.rectangle(bx(36, box_top, 642, box_top + 88), outline=RED, width=p(2))
    d.text((p(50), p(box_top + 8)), "SAME DAY IN GAZA", font=sb(17), fill=RED)
    gaza = ("A strike Netanyahu ordered killed Hamas chief Nafez Sbeih and "
            "3 commanders. Six dead incl. 2 children, officials say.")
    lines_at(d, 50, box_top + 34, wrap(d, gaza, sn(19), 578), sn(19), INK, 24)
    d.text((p(36), p(box_top + 96)), "Reuters · AP · 6 Dec 2026",
           font=sb(20), fill=DARKGRAY)

    draw_parliament(d, 848, 188)
    draw_ballot(d, 848, 382)
    chip = "CONFIDENCE VOTE IN DAYS"
    cw = d.textlength(chip, font=sb(16)) / S
    d.rounded_rectangle(bx(848 - cw / 2 - 12, 452, 848 + cw / 2 + 12, 482),
                        radius=p(8), fill=RED)
    d.text((p(848 - cw / 2), p(457)), chip, font=sb(16), fill=WHITE)

    d.line([p(36), p(504), p(988), p(504)], fill=INK, width=p(3))

    panel(d, 36, 516, 468, 212, "ASIA · PAKISTAN", TEAL,
          "MINE BOMB KILLS NINE",
          "2,000-kg car bomb at Reko Diq mine. 19 hostages freed.",
          "Reuters · CNN · 6 Dec 2026", icon_mine, fresh="SUNDAY")
    panel(d, 520, 516, 468, 212, "AMERICAS · USA", NAVY,
          "TRUMP DEMANDS GIANT CUT",
          "Trump says cut hard. Markets bet 96% on a hike Wed.",
          "Bloomberg · 6 Dec 2026", icon_fed, fresh="SUNDAY")
    panel(d, 36, 742, 468, 212, "EUROPE · UKRAINE", RED,
          "FIVE DEAD AS TALKS WAIT",
          "Ukraine says five dead in 724 strikes. Talks await Russia.",
          "Moscow Times · Politico · 6 Dec 2026", icon_ukraine,
          fresh="SUNDAY")
    panel(d, 520, 742, 468, 212, "AFRICA · GAMBIA", GREEN,
          "BARROW WINS THIRD TERM",
          "Sunday: Barrow 39%, Darboe 35%. Turnout 68.8%.",
          "Reuters · 6 Dec 2026", icon_gambia)

    centered(d, 968, "Every story names its source and date · Monday 7 December 2026",
             sb(17), MIDGRAY)

    out = img.resize((1024, 1024), Image.LANCZOS)
    path = Path(__file__).resolve().parent / "entry.png"
    out.save(path, optimize=True)
    print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
