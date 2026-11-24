import math, numpy as np, trimesh, os
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from manifold3d import Manifold, CrossSection, FillRule
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'klocki-rytmiczne'); os.makedirs(OUT, exist_ok=True)
U = 28.0      # one quarter-note beat = 28 mm
D = 32.0      # tile depth
T = 5.0       # tile base thickness
R = 1.0       # relief height
CL = 0.3      # width clearance per tile
FONT = FontProperties(family='DejaVu Sans', weight='bold')

# ---------- 2D helpers ----------
def text2d(s, h, cx, cy):
    tp = TextPath((0, 0), s, size=h * 1.37, prop=FONT)  # cap height ~ h
    polys = [Polygon(p) for p in tp.to_polygons() if len(p) > 2]
    g = None
    for p in polys:
        p = p.buffer(0)
        g = p if g is None else g.symmetric_difference(p)
    b = g.bounds
    return affinity.translate(g, cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2)

def head(cx, cy, hollow=False, rx=2.7, ry=1.95):
    e = affinity.scale(Point(0, 0).buffer(1, 48), rx, ry)
    if hollow:
        inner = affinity.rotate(affinity.scale(Point(0, 0).buffer(1, 48), rx * .78, ry * .42), 35)
        e = e.difference(inner)
    e = affinity.rotate(e, 20)
    return affinity.translate(e, cx, cy)

SW = 0.95  # stem width
def stem(cx, cy, top, rx=2.7):
    x = cx + rx * .93 - SW
    return box(x, cy + .3, x + SW, top)

def stem_x(cx, rx=2.7): return cx + rx * .93 - SW / 2

def beam(x1, x2, y, th=2.0):
    return box(x1 - SW / 2, y - th, x2 + SW / 2, y)

def flag(x, top):
    pts = [(0, 0), (1.0, -1.6), (3.0, -3.8), (3.5, -6.4), (2.7, -9.0), (2.6, -8.9), (2.9, -6.4), (2.2, -4.6), (0, -3.6)]
    return Polygon([(x - SW / 2 + px, top + py) for px, py in pts]).buffer(0)

def dot(x, y, r=.95): return Point(x, y).buffer(r, 24)

def quarter_rest(cx, cy):
    pts = [(-0.6, 7.2), (1.6, 4.2), (-0.8, 1.8), (1.7, -1.2), (-0.4, -1.6), (-1.2, -3.0), (-0.2, -4.6), (0.9, -5.0)]
    return LineString([(cx + x, cy + y) for x, y in pts]).buffer(.62, cap_style=1, join_style=1)

def eighth_rest(cx, cy):
    g = LineString([(cx - 1.4, cy + 3.6), (cx + 1.9, cy + 4.0), (cx - 0.3, cy - 4.0)]).buffer(.5, cap_style=1)
    return g.union(Point(cx - 1.3, cy + 3.8).buffer(1.3, 24))

HY = 13.5      # notehead centre height on tile
TOP = 27.0     # stem top
TY = 5.0       # syllable text centre
TH = 4.6       # syllable text cap height

# ---------- tile definitions (symbol, syllables) ----------
def tile_quarter(w):
    c = w / 2
    return unary_union([head(c - 1, HY), stem(c - 1, HY, TOP), text2d('ta', TH, c, TY)])

def tile_half(w):
    c = w / 2
    return unary_union([head(c - 1, HY, True), stem(c - 1, HY, TOP), text2d('ta – a', TH, c, TY)])

def tile_two_eighths(w):
    xs = [w * .27, w * .73]
    g = [head(x, HY) for x in xs] + [stem(x, HY, TOP) for x in xs]
    g.append(beam(stem_x(xs[0]), stem_x(xs[1]), TOP))
    g += [text2d('ti', TH, x, TY) for x in xs]
    return unary_union(g)

def tile_four_sixteenths(w):
    xs = [w * f for f in (.14, .38, .62, .86)]
    rx = 2.35
    g = [head(x, HY, rx=rx, ry=1.75) for x in xs] + [stem(x, HY, TOP, rx) for x in xs]
    g.append(beam(stem_x(xs[0], rx), stem_x(xs[3], rx), TOP, 1.8))
    g.append(beam(stem_x(xs[0], rx), stem_x(xs[3], rx), TOP - 3.0, 1.8))
    g += [text2d(s, TH * .9, x, TY) for s, x in zip(['ti', 'ri', 'ti', 'ri'], xs)]
    return unary_union(g)

def tile_dotted_eighth_sixteenth(w):
    xs = [w * .27, w * .78]
    g = [head(x, HY) for x in xs] + [stem(x, HY, TOP) for x in xs]
    g.append(dot(xs[0] + 4.3, HY + .3))
    g.append(beam(stem_x(xs[0]), stem_x(xs[1]), TOP))
    g.append(beam(stem_x(xs[1]) - 3.4, stem_x(xs[1]), TOP - 3.0, 1.8))
    g += [text2d('tim', TH, xs[0] + 1, TY), text2d('ri', TH, xs[1], TY)]
    return unary_union(g)

def tile_eighth(w):
    c = w / 2 - 1.3
    return unary_union([head(c, HY), stem(c, HY, TOP), flag(stem_x(c), TOP), text2d('ti', TH, w / 2, TY)])

def tile_quarter_rest(w):
    return unary_union([quarter_rest(w / 2, 17.5), text2d('sza', TH * .9, w / 2, TY)])

def tile_eighth_rest(w):
    return unary_union([eighth_rest(w / 2, 17.0), text2d('sz', TH * .9, w / 2, TY)])

TILES = {  # name: (beats, fn, how many to print, label)
    'ta_cwiercnuta':        (1,   tile_quarter,                 10),
    'ti-ti_dwie_osemki':    (1,   tile_two_eighths,             12),
    'ta-a_polnuta':         (2,   tile_half,                     4),
    'ti-ri-ti-ri_szesnastki': (1, tile_four_sixteenths,          3),
    'tim-ri_osemka_z_kropka': (1, tile_dotted_eighth_sixteenth,  2),
    'ti_osemka':            (.5,  tile_eighth,                   3),
    'pauza_cwiercnutowa':   (1,   tile_quarter_rest,             3),
    'pauza_osemkowa':       (.5,  tile_eighth_rest,              3),
}

# ---------- 3D helpers ----------
def cs_from(g):
    polys = []
    geoms = getattr(g, 'geoms', [g])
    for p in geoms:
        if p.is_empty: continue
        polys.append(np.array(p.exterior.coords[:-1]))
        polys += [np.array(i.coords[:-1]) for i in p.interiors]
    return CrossSection(polys, fillrule=FillRule.EvenOdd)

def slab(x0, y0, x1, y1, z0, z1, r=0.0):
    b = box(x0, y0, x1, y1)
    if r: b = b.buffer(-r).buffer(r, 16)
    return cs_from(b).extrude(z1 - z0).translate((0, 0, z0))

def relief(g, z0, h=R):
    return cs_from(g).extrude(h).translate((0, 0, z0))

def save(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))
    tm.export(f'{OUT}/{name}.stl')
    return tm

def make_tile(name):
    beats, fn, _ = TILES[name]
    w = beats * U - CL
    base = slab(0, 0, w, D, 0, T, r=1.2)
    # small chamfer-ish lip: finger notch on the back
    sym = fn(w)
    return base + relief(sym, T), w

# ---------- trays ----------
FLOOR, WALL_H, WALL = 2.0, 4.0, 2.4
FRONT = 9.0     # front ledge carrying the count numbers
LEFT = 15.0     # block with time signature
BARW = 2.4
IN_D = D + 0.8

def make_tray(bpb, bars=2):
    in_w = bpb * U + 0.6
    L = LEFT + bars * in_w + (bars - 1) * BARW + WALL
    Y0, Y1 = FRONT, FRONT + IN_D
    depth = Y1 + WALL
    H = FLOOR + WALL_H
    m = slab(0, 0, L, depth, 0, H, r=2.0)
    x = LEFT
    cut = None
    for b in range(bars):
        c = slab(x, Y0, x + in_w, Y1, FLOOR, H + 1)
        cut = c if cut is None else cut + c
        x += in_w + BARW
    m = m - cut
    # finger scoops so tiles can be lifted
    x = LEFT
    sc = None
    for b in range(bars):
        for k in range(bpb):
            cx = x + (k + .5) * U + .3
            s = Manifold.cylinder(6, 4.5, 4.5, 48).rotate((90, 0, 0)).translate((cx, depth + 1, H + 2.2))
            sc = s if sc is None else sc + s
        x += in_w + BARW
    m = m - sc
    # raised count numbers + 'i' on the front ledge
    g = []
    x = LEFT
    for b in range(bars):
        for k in range(bpb):
            g.append(text2d(str(k + 1), 5.2, x + (k + .25) * U + .3, FRONT / 2))
            g.append(text2d('i', 3.8, x + (k + .75) * U + .3, FRONT / 2))
        x += in_w + BARW
    # time signature on the left block
    g.append(text2d(str(bpb), 8.5, LEFT / 2, Y0 + IN_D * .70))
    g.append(text2d('4', 8.5, LEFT / 2, Y0 + IN_D * .30))
    g.append(box(2.5, Y0 + IN_D / 2 - .5, LEFT - 2.5, Y0 + IN_D / 2 + .5))
    m = m + relief(unary_union(g), H, 0.8)
    # bar lines slightly taller, end wall as final double bar
    x = LEFT + in_w
    for b in range(bars - 1):
        m = m + slab(x, Y0, x + BARW, Y1, H - .1, H + 1.5)
        x += in_w + BARW
    m = m + slab(L - WALL, Y0, L, Y1, H - .1, H + 1.5)
    m = m + slab(L - WALL - 2.6, Y0, L - WALL - 1.8, Y1, FLOOR - .1, FLOOR + 3.0)
    return m, L, depth

if __name__ == '__main__':
    info = {}
    for n in TILES:
        m, w = make_tile(n)
        tm = save(m, f'klocek_{n}')
        info[n] = (round(w, 1), TILES[n][2], tm.is_watertight)
    for bpb in (2, 3):
        m, L, d = make_tray(bpb)
        tm = save(m, f'podstawka_{bpb}-4_dwa_takty')
        info[f'tray{bpb}'] = (round(L, 1), round(d, 1), tm.is_watertight)
    for k, v in info.items(): print(k, v)
