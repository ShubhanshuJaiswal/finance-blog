"""Draw cover (1200x630) and optional chart for a habits post. Usage: python3 habits/scripts/make_images.py habits/posts/<slug>.json"""
import json, math, pathlib, sys
import cairocffi as cairo
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import make_images as mi
mi.SEA, mi.LAND, mi.INK, mi.MAG = "#a9cfa0", "#fffdf6", "#1f3d36", "#e4572e"
mi.HEAD, mi.BODY = "Poppins SemiBold", "Poppins Medium"
INK, CORAL, GREEN, SUN, CREAM = "#1f3d36", "#e4572e", "#a9cfa0", "#f6c445", "#fffdf6"
rgb, rrect = mi.rgb, mi.rrect

def solid(c, col): c.set_source_rgba(*rgb(col)); c.fill()
def circ(c, x, y, r, col): c.new_sub_path(); c.arc(x, y, r, 0, 2*math.pi); solid(c, col)

def grid(c):
    for i in range(30):
        x, y = 800+(i%5)*72, 105+(i//5)*72
        if i == 12: c.new_sub_path(); c.arc(x, y, 22, 0, 2*math.pi); c.set_source_rgba(*rgb(CREAM)); c.set_line_width(5); c.stroke()
        else: circ(c, x, y, 25, CORAL if i == 29 else SUN if i < 21 else CREAM)
def sunrise(c):
    c.save(); c.rectangle(740, 0, 460, 410); c.clip()
    for k in range(13):
        a = math.pi + k*math.pi/12
        c.move_to(970+165*math.cos(a), 410+165*math.sin(a)); c.line_to(970+215*math.cos(a), 410+215*math.sin(a))
        c.set_source_rgba(*rgb(CREAM)); c.set_line_width(12); c.set_line_cap(1); c.stroke()
    circ(c, 970, 410, 135, SUN); c.restore()
    for i, col in enumerate((CORAL, "#7fb08a", GREEN)): c.rectangle(740, 410+i*74, 460, 74); solid(c, col)
def stack(c):
    for i, (w, col) in enumerate(((340, CREAM), (285, GREEN), (225, SUN), (160, CORAL))):
        rrect(c, 970-w/2, 450-i*98, w, 86, 16); solid(c, col)
def moon(c):
    circ(c, 970, 300, 150, SUN); circ(c, 1035, 255, 130, INK)
    for x, y in ((830,120),(1110,420),(1120,110),(810,480)): circ(c, x, y, 9, CREAM)
def clock(c):
    circ(c, 970, 315, 180, CREAM); c.set_source_rgba(*rgb(INK)); c.set_line_cap(1); c.set_line_width(16)
    c.move_to(970,315); c.line_to(970,195); c.stroke(); c.set_source_rgba(*rgb(CORAL)); c.move_to(970,315); c.line_to(1055,365); c.stroke()
def chain(c):
    for x, col in ((860, CREAM), (1080, CORAL)):
        rrect(c, x-85, 255, 170, 110, 55); c.set_source_rgba(*rgb(col)); c.set_line_width(28); c.stroke()
    c.set_source_rgba(*rgb(SUN)); c.set_line_width(10); c.set_line_cap(1)
    for a,b,d,e in ((970,215,970,165),(945,220,920,180),(995,220,1020,180)): c.move_to(a,b); c.line_to(d,e); c.stroke()
MOTIF = {"Habit building": grid, "Habit stacking": stack, "Morning routine": sunrise, "Evening routine": moon,
         "Daily routine": clock, "Breaking bad habits": chain, "Healthy habits": sunrise, "Habit tracking": grid}

def cover(m, out):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1200, 630); c = cairo.Context(s)
    c.set_source_rgba(*rgb(CREAM)); c.paint()
    c.rectangle(740, 0, 460, 630); solid(c, INK)
    MOTIF.get(m["topic"], grid)(c)
    mi.font(c, "Poppins Medium", 25); mi.text(c, m["topic"], 60, 82, CORAL)
    size = 62
    while True:
        mi.font(c, mi.HEAD, size); lines = mi.wrap(c, m.get("cover_title") or m["title"], 620)
        if len(lines) <= 5: break
        size -= 4
    y = 160
    for l in lines: mi.text(c, l, 60, y, INK); y += size*1.14
    mi.font(c, "Poppins Medium", 24); mi.text(c, "One Small Habit a Day", 60, 582, INK)
    s.write_to_png(str(out))

p = pathlib.Path(sys.argv[1]).resolve(); m = json.loads(p.read_text())
cover(m, HERE/"images"/f"{p.stem}-cover.png"); m["image"] = f"images/{p.stem}-cover.png"
if m.get("chart"):
    mi.chart(m, HERE/"images"/f"{p.stem}-chart.png"); m["chart_image"] = f"images/{p.stem}-chart.png"
p.write_text(json.dumps(m, indent=2, ensure_ascii=False)+"\n"); print("ok", m["image"])
