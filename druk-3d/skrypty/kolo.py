import math, numpy as np, trimesh, os, sys
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from manifold3d import Manifold, CrossSection, FillRule
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from klocki import cs_from, save as _save

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kolo-solmizacji'); os.makedirs(OUT, exist_ok=True)
BOLD = FontProperties(family='DejaVu Sans', weight='bold')
# font that contains the treble clef glyph (U+1D11E); override with CLEF_FONT=/path/to/font.ttf
CLEF = FontProperties(fname=os.environ.get('CLEF_FONT', '/usr/share/fonts/truetype/freefont/FreeSerif.ttf'))

def save(m, name):
    import klocki; klocki.OUT = OUT; return _save(m, name)

def glyph(s, prop, size):
    tp = TextPath((0, 0), s, size=size, prop=prop)
    g = None
    for p in tp.to_polygons():
        if len(p) < 3: continue
        p = Polygon(p).buffer(0)
        g = p if g is None else g.symmetric_difference(p)
    return g

def centered(g, cx, cy):
    b = g.bounds
    return affinity.translate(g, cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2)

def text(s, h, cx, cy):
    return centered(glyph(s, BOLD, h * 1.37), cx, cy)

def wedge(r0, r1, a0, a1, n=64):
    a = np.radians(np.linspace(a0, a1, n))
    outer = [(r1 * math.cos(t), r1 * math.sin(t)) for t in a]
    inner = [(r0 * math.cos(t), r0 * math.sin(t)) for t in a[::-1]]
    return Polygon(outer + inner)

def arc(r, w, a0, a1): return wedge(r - w / 2, r + w / 2, a0, a1)

def disc(r, n=180): return Point(0, 0).buffer(r, n)

def ext(g, z0, h): return cs_from(g).extrude(h).translate((0, 0, z0))

# ---------- staff geometry ----------
STEP = 2.6                     # half of a staff space
R0 = 32.0                      # radius of g (lowest note, p=-5)
def rp(p): return R0 + (p + 5) * STEP
LINES = [0, 2, 4, 6, 8]        # e1 g1 h1 d2 f2
WIN = 9.0                      # half-angle of the staff window
NOTES = [  # (p, sharp, syllable) – mixed order around the wheel
    (-2, False, 'do'), (2, False, 'sol'), (7, False, 'mi'), (-4, False, 'la'), (1, False, 'fa'),
    (6, False, 're'), (-3, False, 'si'), (1, True, 'fa♯'), (3, False, 'la'), (-1, False, 're'),
    (5, False, 'do'), (-5, False, 'sol'), (0, False, 'mi'), (-1, True, 're♯'), (4, False, 'si')]
SECT = 360 / len(NOTES)

# ---------- dimensions ----------
RB = 76.0          # base & cover radius
RW_IN = 72.0       # base wall inner radius
RR = 71.2          # rotor radius
TB, TR, TC = 2.4, 3.0, 2.4
SPACER = 0.4
REL = 1.0          # note relief
Z_ROT = TB + SPACER
WALL_TOP = Z_ROT + TR + REL + 0.8
HUB_D, HUB_TOP = 18.0, WALL_TOP + TC + 6.0
PIN_D = 8.0
PEGS = [45, 135, 225, 315]

def note_shape(p, sharp):
    y = rp(p); x = 2.6 if sharp else 0.0
    head = affinity.rotate(affinity.scale(Point(0, 0).buffer(1, 48), 3.0, 2.25), 20)
    g = [affinity.translate(head, x, y)]
    for lp in (-2, -4):
        if p <= lp:
            g.append(box(x - 5.0, rp(lp) - .55, x + 5.0, rp(lp) + .55))
    if sharp:
        g.append(centered(glyph('♯', BOLD, 12.5), x - 5.3, y))
    return unary_union(g)

def rotor():
    body = disc(RR).difference(Point(0, 0).buffer(PIN_D / 2 + .35, 64))
    # grip scallops on the rim
    for k in range(36):
        a = math.radians(k * 10)
        body = body.difference(Point(RR * math.cos(a), RR * math.sin(a)).buffer(1.2, 16))
    m = ext(body, 0, TR)
    tops, bottoms = [], []
    for k, (p, sh, syl) in enumerate(NOTES):
        ang = k * SECT
        tops.append(affinity.rotate(note_shape(p, sh), ang, origin=(0, 0)))
        t = text(syl, 7.0, 0, 46.0)
        t = affinity.scale(t, -1, 1, origin=(0, 46.0))      # mirrored: reads right from below
        bottoms.append(affinity.rotate(t, ang, origin=(0, 0)))
    m = m + ext(unary_union(tops), TR - .01, REL)
    m = m - ext(unary_union(bottoms), -0.1, 0.7)
    hub = Point(0, 0).buffer(HUB_D / 2, 96)
    for k in range(16):
        a = math.radians(k * 22.5)
        hub = hub.union(Point(HUB_D / 2 * math.cos(a), HUB_D / 2 * math.sin(a)).buffer(1.1, 16))
    hub = hub.difference(Point(0, 0).buffer(PIN_D / 2 + .35, 64))
    m = m + ext(hub, TR - .01, HUB_TOP - Z_ROT - TR)
    # pointer arrow on top of the knob
    arrow = Polygon([(-2.2, 2), (2.2, 2), (0, 8.2)])
    m = m + ext(arrow.difference(Point(0, 0).buffer(PIN_D / 2 + .8)), HUB_TOP - Z_ROT - .01, .8)
    return m

def base():
    m = ext(disc(RB).difference(wedge(36, 56, 90 - 12, 90 + 12)), 0, TB)
    m = m + ext(disc(RB).difference(disc(RW_IN)), TB - .01, WALL_TOP - TB)
    for a in PEGS:
        r = (RB + RW_IN) / 2
        m = m + ext(Point(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))).buffer(1.25, 32), WALL_TOP - .01, 2.0)
    m = m + ext(Point(0, 0).buffer(10).difference(Point(0, 0).buffer(6)), TB - .01, SPACER)
    m = m + ext(Point(0, 0).buffer(PIN_D / 2, 64), TB - .01, HUB_TOP - TB - .3)
    # label on the bottom face, mirrored so it reads from below
    lab = unary_union([text('sprawdź', 5.5, 0, 63.0), text('↑', 6, 0, 31.5)])
    lab = affinity.scale(lab, -1, 1, origin=(0, 0))
    m = m - ext(lab, -0.1, 0.6)
    return m

def cover():
    win = wedge(rp(-5) - 5.5, rp(8) + 3.5, 90 - WIN, 90 + WIN)
    bridges = unary_union([arc(rp(l), 1.3, 90 - WIN - 1, 90 + WIN + 1) for l in LINES])
    plate = disc(RB).difference(Point(0, 0).buffer(HUB_D / 2 + 1.8, 96)).difference(win).union(bridges.intersection(disc(RB)))
    for a in PEGS:
        r = (RB + RW_IN) / 2
        plate = plate.difference(Point(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))).buffer(1.45, 32))
    m = ext(plate, 0, TC)
    # raised staff continuing left and right of the window, treble clef, title
    staff = unary_union([arc(rp(l), 1.2, 90 + WIN, 128) for l in LINES] +
                        [arc(rp(l), 1.2, 74, 90 - WIN) for l in LINES])
    clef = glyph('\U0001D11E', CLEF, 50)
    b = clef.bounds; h = b[3] - b[1]
    clef = affinity.translate(clef, -(b[0] + b[2]) / 2, -b[1])
    clef = affinity.scale(clef, 34.0 / h, 34.0 / h, origin=(0, 0))
    clef = affinity.translate(clef, 0, rp(-2.7))
    clef = affinity.rotate(clef, 23, origin=(0, 0))
    title = unary_union([text('KOŁO SOLMIZACJI', 6.0, 0, -38), text('kręć gałką, nazwij nutę,', 4.2, 0, -50),
                         text('odwróć w bok i sprawdź', 4.2, 0, -57)])
    m = m + ext(unary_union([staff, clef, title]), TC - .01, .8)
    return m, clef

if __name__ == '__main__':
    r = rotor(); b = base(); c, _ = cover()
    for m, n in ((b, 'kolo_1_podstawa'), (r, 'kolo_2_tarcza_z_galka'), (c, 'kolo_3_pokrywa')):
        tm = save(m, n); print(n, tm.is_watertight, np.round(tm.bounds, 1).tolist())
    # interference check: rotor (placed) vs base, cover (placed)
    rp_ = r.translate((0, 0, Z_ROT)); cp = c.translate((0, 0, WALL_TOP))
    print('rotor∩base', (rp_ ^ b).volume(), 'rotor∩cover', (rp_ ^ cp).volume(), 'base∩cover', (b ^ cp).volume())
