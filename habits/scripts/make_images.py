"""Draw a habits post's cover illustration (1200x800, the blog theme's exact 3:2 thumbnail) and optional chart.
Usage: python3 -B habits/scripts/make_images.py habits/posts/<slug>.json

Colors are the Blogger theme's own (Notable, rockpool light). Covers carry no words: the theme prints the title under them.
Post .json: "scene": {"wall": one of WALL, "table": [2-4 of TABLE, left to right]}; without it the topic's default is used.
"""
import json, math, pathlib, sys
import cairocffi as cairo
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import make_images as mi

TEAL, MINT, WHITE, INK, DEEP, SOFT = "#25a186", "#e5f0ee", "#ffffff", "#292929", "#14584a", "#9fd3c6"
mi.SEA, mi.LAND, mi.INK, mi.MAG = SOFT, WHITE, INK, TEAL
mi.HEAD, mi.BODY = "Open Sans", "Open Sans"
W, H, T = 1200, 800, 690  # T = table top

def f(c, col, a=1): c.set_source_rgba(*mi.rgb(col, a)); c.fill()
def st(c, col, w): c.set_source_rgba(*mi.rgb(col)); c.set_line_width(w); c.set_line_cap(1); c.set_line_join(1); c.stroke()
def box(c, x, y, w, h, col, r=0): mi.rrect(c, x, y, w, h, r) if r else c.rectangle(x, y, w, h); f(c, col)
def dot(c, x, y, r, col): c.new_sub_path(); c.arc(x, y, r, 0, 2*math.pi); f(c, col)
def poly(c, pts, col): c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); f(c, col)
def leaf(c, x, y, l, a, col):
    c.save(); c.translate(x, y); c.rotate(math.radians(a)); c.move_to(0, 0)
    c.curve_to(l*.35, -l*.34, l*.8, -l*.26, l, 0); c.curve_to(l*.8, l*.26, l*.35, l*.34, 0, 0); f(c, col); c.restore()

# ---- wall ----
def window(c, night=False):
    box(c, 360, 70, 480, 440, WHITE, 10); box(c, 384, 94, 432, 392, DEEP if night else SOFT)
    c.save(); c.rectangle(384, 94, 432, 392); c.clip()
    if night:
        dot(c, 690, 200, 58, WHITE); dot(c, 716, 182, 50, DEEP)
        for x, y in ((440,150),(520,240),(570,130),(460,320),(640,330),(770,300)): dot(c, x, y, 5, SOFT)
    else:
        for k in range(13):
            a = math.pi + k*math.pi/12; c.move_to(600+118*math.cos(a), 410+118*math.sin(a)); c.line_to(600+158*math.cos(a), 410+158*math.sin(a)); st(c, WHITE, 9)
        dot(c, 600, 410, 92, WHITE)
    c.move_to(384, 430); c.curve_to(480, 370, 560, 400, 640, 425); c.curve_to(700, 440, 760, 400, 816, 390); c.line_to(816, 486); c.line_to(384, 486); f(c, TEAL)
    c.restore()
    box(c, 594, 94, 12, 392, WHITE); box(c, 384, 270, 432, 12, WHITE); box(c, 340, 504, 520, 22, WHITE, 6)
    for s in (1, -1):
        X = lambda v: 600 - s*v
        c.move_to(X(300), 62); c.line_to(X(165), 62); c.curve_to(X(175), 230, X(225), 330, X(262), 380)
        c.curve_to(X(250), 440, X(246), 500, X(240), 560); c.line_to(X(310), 560); c.close_path(); f(c, TEAL)
        for d in (205, 248): c.move_to(X(d), 80); c.curve_to(X(d+8), 220, X(d+28), 310, X(272), 372); st(c, DEEP, 4)
    box(c, 270, 48, 660, 16, INK, 8); dot(c, 270, 56, 15, INK); dot(c, 930, 56, 15, INK)
def night(c): window(c, True)
def clock(c):
    dot(c, 600, 280, 178, DEEP); dot(c, 600, 280, 156, WHITE)
    for k in range(12):
        a = k*math.pi/6; r = 118 if k % 3 == 0 else 128
        c.move_to(600+r*math.cos(a), 280+r*math.sin(a)); c.line_to(600+140*math.cos(a), 280+140*math.sin(a)); st(c, INK if k % 3 == 0 else SOFT, 8)
    c.move_to(600, 280); c.line_to(545, 225); st(c, INK, 14); c.move_to(600, 280); c.line_to(672, 208); st(c, TEAL, 10); dot(c, 600, 280, 14, INK)
def calendar(c):
    box(c, 372, 82, 470, 440, SOFT, 18); box(c, 360, 70, 470, 440, WHITE, 18)
    mi.rrect(c, 360, 70, 470, 110, 18); f(c, TEAL); box(c, 360, 130, 470, 50, TEAL)
    for x in (450, 595, 740): box(c, x-8, 42, 16, 66, INK, 8)
    for i in range(20):
        x, y = 416+(i % 5)*90, 222+(i//5)*70
        if i < 14 and i != 8:
            dot(c, x, y, 25, TEAL); c.move_to(x-11, y+1); c.line_to(x-3, y+9); c.line_to(x+12, y-9); st(c, WHITE, 6)
        else: c.new_sub_path(); c.arc(x, y, 23, 0, 2*math.pi); st(c, SOFT, 5)
def shelf(c):
    box(c, 300, 330, 600, 20, DEEP, 6)
    x = 340
    for w, h, col in ((38,170,TEAL),(30,140,INK),(44,185,SOFT),(34,155,DEEP),(40,175,WHITE)): box(c, x, 330-h, w, h, col, 4); x += w+4
    c.save(); c.translate(400, 330-T); sprout(c, 330); c.restore()
WALL = {"window": window, "night": night, "clock": clock, "calendar": calendar, "shelf": shelf}

# ---- table objects, standing on y = T, centered on x ----
def pot(c, x, w, h, col=WHITE): poly(c, [(x-w/2, T-h), (x+w/2, T-h), (x+w*.38, T), (x-w*.38, T)], col); box(c, x-w/2-7, T-h-16, w+14, 24, col, 5)
def seedling(c, x):
    c.move_to(x, T-70); c.line_to(x, T-122); st(c, DEEP, 7); leaf(c, x, T-118, 52, -35, TEAL); leaf(c, x, T-118, 52, -145, DEEP); pot(c, x, 90, 66)
def sprout(c, x):
    c.move_to(x, T-80); c.line_to(x, T-225); st(c, DEEP, 8)
    for i, y in enumerate((130, 175, 222)): leaf(c, x, T-y, 74-i*8, -32, TEAL); leaf(c, x, T-y, 74-i*8, -148, DEEP)
    pot(c, x, 108, 80)
def plant(c, x):
    for a, l, col in ((-90,235,DEEP),(-62,225,TEAL),(-118,225,TEAL),(-36,185,DEEP),(-144,185,DEEP),(-76,170,SOFT),(-104,170,SOFT)): leaf(c, x, T-88, l, a, col)
    pot(c, x, 132, 96)
def mug(c, x, y=T, col=WHITE):
    c.new_sub_path(); c.arc(x+62, y-58, 30, 0, 2*math.pi); st(c, col, 14); mi.rrect(c, x-62, y-116, 124, 116, 16); f(c, col); box(c, x-62, y-66, 124, 22, TEAL if col == WHITE else WHITE)
    for d in (-24, 14): c.move_to(x+d, y-138); c.curve_to(x+d+22, y-160, x+d-22, y-182, x+d, y-206); st(c, SOFT, 8)
def glass(c, x):
    poly(c, [(x-46, T-150), (x+46, T-150), (x+36, T), (x-36, T)], WHITE); poly(c, [(x-38, T-108), (x+38, T-108), (x+31, T-8), (x-31, T-8)], SOFT)
    c.move_to(x-24, T-96); c.line_to(x-19, T-34); st(c, WHITE, 6)
def books(c, x, top=None):
    y = T
    for w, h, col, dx in ((290,54,INK,0),(250,48,TEAL,-10),(268,52,DEEP,8),(214,44,SOFT,-6)):
        y -= h; box(c, x-w/2+dx, y, w, h, col, 7); box(c, x-w/2+dx+22, y+h/2-4, 46, 8, WHITE, 4)
    return y
def bookstack(c, x): mug(c, x, books(c, x))
def alarm(c, x):
    for s in (-1, 1): dot(c, x+s*52, T-172, 28, DEEP); c.move_to(x+s*48, T-34); c.line_to(x+s*66, T-6); st(c, INK, 13)
    dot(c, x, T-94, 84, TEAL); dot(c, x, T-94, 64, WHITE); c.move_to(x, T-94); c.line_to(x, T-134); st(c, INK, 8); c.move_to(x, T-94); c.line_to(x+27, T-80); st(c, INK, 8)
def lamp(c, x):
    box(c, x-62, T-14, 124, 14, INK, 7); box(c, x-6, T-220, 12, 210, INK); poly(c, [(x-56, T-310), (x+56, T-310), (x+100, T-196), (x-100, T-196)], WHITE); poly(c, [(x-96, T-208), (x+96, T-208), (x+100, T-196), (x-100, T-196)], TEAL)
def phone(c, x):
    c.save(); c.translate(x, T-12); c.rotate(math.radians(-9)); box(c, -50, -192, 100, 188, INK, 18); box(c, -41, -178, 82, 158, TEAL, 8)
    c.move_to(-20, -76); c.line_to(20, -116); st(c, WHITE, 9); c.new_sub_path(); c.arc(0, -96, 30, 0, 2*math.pi); st(c, WHITE, 9); c.restore(); box(c, x-62, T-22, 140, 22, DEEP, 8)
def openbook(c, x):
    for s in (-1, 1):
        c.move_to(x, T-20); c.curve_to(x+s*50, T-56, x+s*110, T-52, x+s*150, T-34); c.line_to(x+s*150, T-4); c.curve_to(x+s*110, T-18, x+s*50, T-20, x, T); f(c, WHITE)
        for d in (0, 10): c.move_to(x+s*26, T-34+d); c.curve_to(x+s*60, T-46+d, x+s*100, T-42+d, x+s*130, T-32+d); st(c, SOFT, 4)
    box(c, x-152, T-6, 304, 8, INK, 4)
def apple(c, x):
    dot(c, x-24, T-54, 52, TEAL); dot(c, x+24, T-54, 52, TEAL); c.move_to(x, T-98); c.line_to(x+8, T-128); st(c, INK, 8); leaf(c, x+8, T-116, 48, -25, DEEP)
def notebook(c, x):
    c.save(); c.translate(x, T); box(c, -92, -224, 184, 224, DEEP, 10); box(c, -74, -210, 156, 196, WHITE, 6)
    for i in range(4):
        y = -178+i*42; box(c, -56, y-12, 24, 24, TEAL if i < 3 else SOFT, 5); box(c, -18, y-5, 82, 10, SOFT, 5)
    c.restore()
def shoes(c, x):
    for d, col in ((46, DEEP), (-30, TEAL)):
        X = x+d; c.move_to(X-92, T-18); c.line_to(X-92, T-96); c.curve_to(X-60, T-78, X-40, T-88, X-26, T-104); c.curve_to(X+6, T-62, X+40, T-60, X+72, T-52); c.curve_to(X+98, T-44, X+98, T-28, X+96, T-18); c.close_path(); f(c, col)
        box(c, X-98, T-22, 200, 22, WHITE, 10)
        for k in range(3): c.move_to(X-14+k*20, T-84+k*11); c.line_to(X-24+k*20, T-64+k*10); st(c, WHITE, 6)
TABLE = {k: globals()[k] for k in "seedling sprout plant mug glass bookstack books alarm lamp phone openbook apple notebook shoes".split()}

DEFAULT = {"Habit building": ("calendar", ["seedling", "sprout", "plant"]), "Habit stacking": ("shelf", ["glass", "seedling", "bookstack"]),
           "Morning routine": ("window", ["plant", "glass", "mug"]), "Evening routine": ("night", ["lamp", "openbook", "mug"]),
           "Daily routine": ("clock", ["mug", "notebook", "plant"]), "Breaking bad habits": ("clock", ["phone", "openbook", "sprout"]),
           "Healthy habits": ("window", ["shoes", "apple", "glass"]), "Habit tracking": ("calendar", ["mug", "notebook", "seedling"])}

def cover(m, out):
    wall, table = DEFAULT.get(m["topic"], DEFAULT["Habit building"])
    sc = m.get("scene") or {}; wall, table = sc.get("wall", wall), sc.get("table", table)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_rgba(*mi.rgb(MINT)); c.paint()
    c.save(); c.translate(72, 8); c.scale(.88, .88); WALL[wall](c); c.restore()
    box(c, 0, T, W, H-T, DEEP); box(c, 0, T, W, 14, TEAL)
    xs = {2: (330, 870), 3: (225, 600, 975), 4: (170, 455, 745, 1030)}[len(table)]
    for x, t in zip(xs, table): TABLE[t](c, x)
    s.write_to_png(str(out))

if __name__ == "__main__":
    p = pathlib.Path(sys.argv[1]).resolve(); m = json.loads(p.read_text())
    # New file name when a picture's design changes: Blogger caches images by address.
    cover(m, HERE/"images"/f"{p.stem}-scene.png"); m["image"] = f"images/{p.stem}-scene.png"
    if m.get("chart"):
        mi.chart(m, HERE/"images"/f"{p.stem}-bars.png"); m["chart_image"] = f"images/{p.stem}-bars.png"
    p.write_text(json.dumps(m, indent=2, ensure_ascii=False)+"\n"); print("ok", m["image"])
