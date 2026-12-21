"""Draw a post's cover image and (optionally) its chart, for free, in code.

Usage: python3 scripts/make_images.py posts/<slug>.json

Reads from the post's .json:
  title, topic, date
  cover: {"stat": "$1,000+", "stat_label": "saved by doubling your payment"}   (optional)
  chart: {"title": "...", "labels": [...], "values": [...], "prefix": "$", "suffix": "",
          "note": "Illustration: ..."}                                           (optional)
Writes images/<slug>-cover.png (1200x630) and images/<slug>-chart.png (1200x675),
and adds "image"/"chart_image" paths to the .json.
Needs: pip install cairocffi ; fonts Inter / Inter Display (installed in Claude's workspace).
"""
import json
import math
import pathlib
import sys

import cairocffi as cairo

SEA, LAND, INK, BROWN, MAG = "#bfe3ee", "#fbfbf2", "#13242e", "#a8551b", "#d6127e"
HEAD, BODY = "Inter Display ExtraBold", "Inter SemiBold"
TOPIC_TINT = {
    "Budgeting": "#bfe3ee", "Frugal living": "#d8ecc9", "Saving for retirement": "#f3dfc4",
    "Investing": "#cfe0f7", "Cryptocurrency": "#e5d9f2", "Financial independence": "#f6d6e6",
    "Side hustles": "#fbe7b5", "Personal finance": "#d9ece6",
}


def rgb(h, a=1):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def font(c, face, size):
    c.select_font_face(face)
    c.set_font_size(size)


def wrap(c, text, width):
    lines, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if c.text_extents(t)[4] > width and line:
            lines.append(line)
            line = w
        else:
            line = t
    return lines + [line]


def text(c, s, x, y, color=INK):
    c.set_source_rgba(*rgb(color))
    c.move_to(x, y)
    c.show_text(s)


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def fill(c, color, stroke=True, lw=5):
    c.set_source_rgba(*rgb(color))
    c.fill_preserve() if stroke else c.fill()
    if stroke:
        c.set_source_rgba(*rgb(INK))
        c.set_line_width(lw)
        c.stroke()


def contours(c, x, y, w, h):
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    c.set_source_rgba(*rgb(BROWN, .22))
    c.set_line_width(2)
    for k in range(9):
        c.move_to(x - 20, y + h - 40 - k * 46)
        c.curve_to(x + w * .3, y + h - 140 - k * 46, x + w * .6, y + h + 20 - k * 46, x + w + 20, y + h - 120 - k * 46)
        c.stroke()
    c.restore()


# ---- one simple motif per topic, drawn in a 360x360 box at (x, y) ----
def m_card(c, x, y):
    rrect(c, x + 40, y + 80, 280, 180, 22); fill(c, MAG)
    c.rectangle(x + 40, y + 120, 280, 38); c.set_source_rgba(*rgb(INK)); c.fill()
    rrect(c, x + 70, y + 190, 60, 42, 8); fill(c, "#f2c14e", lw=4)
    for i in range(3):
        rrect(c, x + 160 + i * 50, y + 205, 38, 12, 6); c.set_source_rgba(*rgb(LAND)); c.fill()
    c.set_source_rgba(*rgb(MAG)); c.set_line_width(8)
    c.move_to(x + 200, y + 330); c.line_to(x + 250, y + 290); c.line_to(x + 290, y + 310); c.line_to(x + 340, y + 270); c.stroke()


def m_piggy(c, x, y):
    c.save(); c.translate(x + 180, y + 200); c.scale(1.25, 1); c.arc(0, 0, 110, 0, 2 * math.pi); c.restore(); fill(c, "#f4a7c4")
    c.move_to(x + 110, y + 120); c.line_to(x + 120, y + 70); c.line_to(x + 160, y + 105); c.close_path(); fill(c, "#f4a7c4", lw=4)
    rrect(c, x + 300, y + 170, 46, 56, 16); fill(c, "#f4a7c4", lw=4)
    c.arc(x + 250, y + 170, 9, 0, 2 * math.pi); c.set_source_rgba(*rgb(INK)); c.fill()
    rrect(c, x + 150, y + 92, 70, 12, 6); c.fill()
    for lx in (110, 230):
        rrect(c, x + lx, y + 285, 34, 50, 8); fill(c, "#f4a7c4", lw=4)
    c.arc(x + 185, y + 40, 34, 0, 2 * math.pi); fill(c, "#f2c14e", lw=4)


def m_hourglass(c, x, y):
    for yy in (40, 320):
        rrect(c, x + 80, y + yy, 200, 24, 10); fill(c, BROWN, lw=4)
    c.move_to(x + 100, y + 64); c.line_to(x + 260, y + 64); c.line_to(x + 190, y + 180)
    c.line_to(x + 260, y + 320); c.line_to(x + 100, y + 320); c.line_to(x + 170, y + 180); c.close_path(); fill(c, LAND)
    c.move_to(x + 125, y + 316); c.line_to(x + 235, y + 316); c.line_to(x + 180, y + 250); c.close_path()
    c.set_source_rgba(*rgb("#f2c14e")); c.fill()
    c.move_to(x + 140, y + 100); c.line_to(x + 220, y + 100); c.line_to(x + 180, y + 165); c.close_path(); c.fill()


def m_bars(c, x, y):
    for i, h in enumerate((90, 140, 200, 270)):
        c.rectangle(x + 40 + i * 75, y + 330 - h, 55, h); fill(c, MAG if i == 3 else SEA, lw=4)
    c.set_source_rgba(*rgb(INK)); c.set_line_width(8)
    c.move_to(x + 40, y + 230); c.line_to(x + 150, y + 160); c.line_to(x + 220, y + 190); c.line_to(x + 330, y + 60); c.stroke()
    c.move_to(x + 330, y + 60); c.line_to(x + 290, y + 66); c.line_to(x + 322, y + 98); c.close_path(); c.fill()


def m_coin(c, x, y):
    c.set_source_rgba(*rgb(INK)); c.set_line_width(5)
    pts = [(60, 70), (300, 60), (320, 300), (50, 290), (180, 30), (340, 180), (20, 180)]
    for px, py in pts:
        c.move_to(x + 180, y + 180); c.line_to(x + px, y + py); c.stroke()
    for px, py in pts:
        c.arc(x + px, y + py, 18, 0, 2 * math.pi); fill(c, SEA, lw=4)
    c.arc(x + 180, y + 180, 105, 0, 2 * math.pi); fill(c, "#f2c14e")
    c.arc(x + 180, y + 180, 78, 0, 2 * math.pi); c.set_source_rgba(*rgb(INK)); c.set_line_width(4); c.stroke()
    font(c, HEAD, 90); e = c.text_extents("$"); text(c, "$", x + 180 - e[4] / 2, y + 212)


def m_mountain(c, x, y):
    c.move_to(x + 10, y + 330); c.line_to(x + 150, y + 110); c.line_to(x + 210, y + 190)
    c.line_to(x + 260, y + 140); c.line_to(x + 350, y + 330); c.close_path(); fill(c, "#d8ecc9")
    c.set_source_rgba(*rgb(MAG)); c.set_line_width(7); c.set_dash([14, 10])
    c.move_to(x + 40, y + 320); c.curve_to(x + 140, y + 290, x + 90, y + 200, x + 150, y + 112); c.stroke(); c.set_dash([])
    c.set_source_rgba(*rgb(INK)); c.set_line_width(6); c.move_to(x + 150, y + 112); c.line_to(x + 150, y + 30); c.stroke()
    c.move_to(x + 150, y + 30); c.line_to(x + 220, y + 50); c.line_to(x + 150, y + 72); c.close_path(); fill(c, MAG, lw=4)


def m_laptop(c, x, y):
    rrect(c, x + 60, y + 60, 240, 170, 14); fill(c, INK)
    c.rectangle(x + 78, y + 78, 204, 134); c.set_source_rgba(*rgb(SEA)); c.fill()
    c.move_to(x + 20, y + 250); c.line_to(x + 340, y + 250); c.line_to(x + 310, y + 290); c.line_to(x + 50, y + 290); c.close_path(); fill(c, "#d9dccd")
    font(c, HEAD, 64); text(c, "+$", x + 125, y + 170, MAG)
    c.arc(x + 300, y + 330, 26, 0, 2 * math.pi); fill(c, "#f2c14e", lw=4)
    c.arc(x + 250, y + 340, 20, 0, 2 * math.pi); fill(c, "#f2c14e", lw=4)


def m_wallet(c, x, y):
    rrect(c, x + 80, y + 60, 200, 110, 10); fill(c, "#9fd49a", lw=4)
    rrect(c, x + 40, y + 110, 290, 200, 24); fill(c, BROWN)
    rrect(c, x + 240, y + 175, 110, 70, 18); fill(c, "#c97a3e")
    c.arc(x + 275, y + 210, 12, 0, 2 * math.pi); c.set_source_rgba(*rgb("#f2c14e")); c.fill()


MOTIFS = {"Budgeting": m_card, "Frugal living": m_piggy, "Saving for retirement": m_hourglass,
          "Investing": m_bars, "Cryptocurrency": m_coin, "Financial independence": m_mountain,
          "Side hustles": m_laptop, "Personal finance": m_wallet}


def cover(meta, out):
    W, H = 1200, 630
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_rgba(*rgb(LAND)); c.paint()
    tint = TOPIC_TINT.get(meta["topic"], SEA)
    c.rectangle(760, 0, 440, H); c.set_source_rgba(*rgb(tint)); c.fill()
    contours(c, 760, 0, 440, H)
    MOTIFS.get(meta["topic"], m_wallet)(c, 800, 150)
    c.rectangle(0, 0, W, 14); c.set_source_rgba(*rgb(INK)); c.fill()
    font(c, BODY, 24); text(c, meta["topic"].upper(), 64, 84, BROWN)
    font(c, HEAD, 56)
    lines = wrap(c, meta["title"], 640)
    while len(lines) > 4:
        c.set_font_size(c.get_font_matrix().xx - 4); lines = wrap(c, meta["title"], 640)
    size = c.get_font_matrix().xx
    y = 150
    for ln in lines:
        text(c, ln, 64, y); y += size * 1.12
    cv = meta.get("cover") or {}
    if cv.get("stat"):
        y += 20
        font(c, HEAD, 64); text(c, cv["stat"], 64, y + 40, MAG)
        w = c.text_extents(cv["stat"])[4]
        font(c, BODY, 24)
        for i, ln in enumerate(wrap(c, cv.get("stat_label", ""), 640 - w)[:3]):
            text(c, ln, 64 + w + 20, y + 10 + i * 30)
    font(c, BODY, 22); text(c, "Finance in Everyday Life", 64, H - 44)
    c.set_source_rgba(*rgb(MAG)); c.arc(48, H - 52, 7, 0, 2 * math.pi); c.fill()
    s.write_to_png(str(out))


def chart(meta, out):
    ch = meta["chart"]
    W, n = 1200, len(ch["values"])
    H = 200 + n * 96
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_rgba(*rgb(LAND)); c.paint()
    font(c, HEAD, 40); text(c, ch["title"], 60, 86)
    top, mx = 130, max(ch["values"]) or 1
    font(c, BODY, 26)
    lw = max(c.text_extents(l)[4] for l in ch["labels"]) + 30
    bw = W - 60 - lw - 60 - 160
    for i, (lab, v) in enumerate(zip(ch["labels"], ch["values"])):
        y = top + i * 96
        font(c, BODY, 26); text(c, lab, 60, y + 44)
        c.rectangle(60 + lw, y + 10, max(6, bw * v / mx), 50)
        c.set_source_rgba(*rgb(MAG if v == mx else SEA)); c.fill()
        val = f'{ch.get("prefix", "")}{v:,.0f}{ch.get("suffix", "")}'
        font(c, HEAD, 30); text(c, val, 60 + lw + bw * v / mx + 16, y + 46)
    font(c, BODY, 20); text(c, ch.get("note", ""), 60, H - 34, "#4d5e66")
    s.write_to_png(str(out))


def main(path):
    p = pathlib.Path(path)
    meta = json.loads(p.read_text())
    imgdir = p.parent.parent / "images"; imgdir.mkdir(exist_ok=True)
    cover(meta, imgdir / f"{p.stem}-cover.png")
    meta["image"] = f"images/{p.stem}-cover.png"
    if meta.get("chart"):
        chart(meta, imgdir / f"{p.stem}-chart.png")
        meta["chart_image"] = f"images/{p.stem}-chart.png"
    p.write_text(json.dumps(meta, indent=2) + "\n")
    print("wrote", meta["image"], meta.get("chart_image", ""))


if __name__ == "__main__":
    main(sys.argv[1])
