"""Wall box for the power bricks of two Govee Permanent Outdoor Lights sets.

All dimensions are millimetres. X is right, Y is up, Z points out from the
wall; Z=0 is the back of the box. The wall plate sits behind it (Z<0).

    pip install build123d
    python govee_power_box.py                 # every part, STL + STEP
    python govee_power_box.py body door       # just these
    python govee_power_box.py --clip 62 38    # click-in clip for a 62 x 38 brick
    python govee_power_box.py --plug small 7  # rubber plug for a 7 mm cable

The brick, splitter and cable sizes are PLACEHOLDERS: Govee does not publish
them. Measure yours, then use --clip and --plug to get parts that fit.
"""
import sys
from math import cos, pi, radians, sin, sqrt, tan
from pathlib import Path

from build123d import *

# ---- Box -------------------------------------------------------------------
W, H, R = 224.0, 234.0, 22.0        # outside, without hinges and lugs
WALL, BACK = 3.2, 3.2
RIM = 94.0                          # top of the body
FRONT = 112.0                       # outside of the door
FACE = 3.6
LIP = 11.0                          # width of the sealing rim
STEP, STEP_Z = 2.4, 88.5            # the door skirt overlaps the body here
GROOVE_C, GROOVE_W, GROOVE_D = 6.6, 4.2, 2.6
GAP = 0.3                           # door land to rim when latched
HX, HY = W / 2, H / 2
IX, IY = HX - WALL, HY - WALL

# ---- Pegboard --------------------------------------------------------------
BOARD_T, BOARD_Z = 5.0, 28.2        # 25 mm of cable space behind it
SLOT_W, SLOT_H, PITCH = 5.0, 15.0, 20.0
BOARD = (-97.0, 97.0, -86.0, 104.0)
POSTS = [(-72, 92), (72, 92), (-90, -78), (90, -78)]

# ---- Hinge, latch ----------------------------------------------------------
AX, AZ, KR = -(HX + 4.5), RIM + 0.15, 4.6
HINGES = (-68.0, 68.0)
LATCHES = (45.0, -60.0)
PIVOT_Z, PEG_Z, PIN_R = 80.0, 103.0, 3.0

# ---- Cable glands: bore, mouth, tube, thread, cap, flange ----------------
GLANDS = {"small": dict(bore=22.0, mouth=26.5, tube=29.6, major=32.0, cap=38.0, flange=38.0),
          "mains": dict(bore=42.0, mouth=47.0, tube=50.6, major=53.0, cap=59.6, flange=60.0)}
HOLES = [("small", -69.0, 61.0), ("small", -28.5, 61.0),   # lights
         ("small", -69.0, 22.6), ("small", -28.5, 22.6),   # spare
         ("mains", 57.5, 42.0)]
THREAD_P, THREAD_L, TAPER = 4.0, 13.0, 8.0

# ---- Vents -----------------------------------------------------------------
VENT_X, VENT_Z = 10.0, (26.0, 76.0)
TRAP_Z = 62.0                       # rain traps end here
TRAP = dict(skin=105.8, wall=95.8, wall_in=93.6, shield=83.6, shield_in=81.4,
            wall_top=101.0, shield_bot=76.0)

# ---- Wall plate ------------------------------------------------------------
PLATE_T, PLATE_GAP = 5.0, 0.5
HOOKS = [(-60, 75), (60, 75), (-60, -25), (60, -25)]   # x, top of the dovetail
LOCK = (10.0, -124.0)

# ---- Placeholder sizes -----------------------------------------------------
BRICKS = {"pro": (60.0, 36.0), "lights2": (54.0, 33.0)}     # height, depth
CABLES = {"small": 6.0, "mains": 8.0}


def rr(inset, z0, z1, w=W, h=H, r=R):
    """Rounded box, inset from the outside of the case."""
    return Pos(0, 0, z0) * extrude(
        RectangleRounded(w - 2 * inset, h - 2 * inset, max(r - inset, 0.5)), z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl(r, h, p, axis="z"):
    """Cylinder starting at p and running along +axis."""
    rot = {"z": Rot(0, 0, 0), "x": Rot(0, 90, 0), "y": Rot(-90, 0, 0)}[axis]
    return Pos(*p) * rot * Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def prism_xy(pts, z0, z1):
    return Pos(0, 0, z0) * extrude(make_face(Polyline(*pts, close=True)), z1 - z0)


def prism_xz(pts, y0, y1):
    f = make_face(Polyline(*[(x, y0, z) for x, z in pts], close=True))
    return extrude(f, y1 - y0, dir=(0, 1, 0))


def prism_yz(pts, x0, x1):
    f = make_face(Polyline(*[(x0, y, z) for y, z in pts], close=True))
    return extrude(f, x1 - x0, dir=(1, 0, 0))


def octagon_y(af, x, z, y0, y1):
    """Octagonal bar along Y with flats up and down, so its hole needs no support."""
    k = af / 2 * tan(pi / 8)
    a = af / 2
    pts = [(k, -a), (a, -k), (a, k), (k, a), (-k, a), (-a, k), (-a, -k), (-k, -a)]
    return prism_xz([(x + p, z + q) for p, q in pts], y0, y1)


def one(p):
    s = p.solids()
    assert len(s) == 1, f"{len(s)} solids"
    return s[0]


# ---- Body ------------------------------------------------------------------
def knuckle(y0, y1, body=True):
    """Hinge knuckle blended into the case at 45 degrees or steeper."""
    a = [(AX + KR * cos(t * pi / 16), AZ + KR * sin(t * pi / 16)) for t in range(32)]
    s = -1 if body else 1
    edge = AZ + s * 15
    # tangent on the outside, down (or up) to the wall
    t = radians(180 + 40) if body else radians(180 - 40)
    q = (AX + KR * cos(t), AZ + KR * sin(t))
    web = [(-HX + 2.5, AZ + s * 0.4), (-HX + 2.5, edge), (-HX, edge), q, (AX, AZ)]
    return prism_xz(a, y0, y1) + prism_xz(web, y0, y1)


def trap(s):
    """Rain trap behind one side vent. Every wall stands on the back plate."""
    t, z0, z1 = TRAP, BACK, TRAP_Z
    m = lambda pts: [(s * x, y) for x, y in pts]
    inside = rr(WALL - 0.4, 0, z1)
    p = prism_xy(m([(t["skin"], 57), (HX - 1, 57), (HX - 1, 97), (t["skin"], 97)]), z0, z1)
    p += prism_xy(m([(t["wall_in"], 59), (t["wall"], 59), (t["wall"], t["wall_top"]),
                     (t["wall_in"], t["wall_top"])]), z0, z1)
    p += prism_xy(m([(t["wall_in"], 58.5), (t["wall_in"], 64.6), (t["skin"] + 1, 62.2),
                     (t["skin"] + 1, 57)]), z0, z1)
    p += prism_xy(m([(t["shield_in"], t["shield_bot"]), (t["shield"], t["shield_bot"]),
                     (t["shield"], HY), (t["shield_in"], HY)]), z0, z1)
    roof = prism_xy(m([(t["shield_in"], t["shield_bot"]), (t["wall_in"], t["shield_bot"]),
                       (t["wall_in"], 58.5), (HX, 57), (HX, HY), (t["shield_in"], HY)]), z1 - 2.4, z1)
    return (p + roof) & inside


def trap_slots(s):
    p = Part()
    for i in range(5):
        y = 62.4 + 5.6 * i
        pts = [(105.0, y), (105.0, y + 2.9), (HX + 1, y - 2.7), (HX + 1, y - 5.6)]
        p += prism_xy([(s * x, q) for x, q in pts], 12, 56)
    return p


def dovetail(x, top, length, grow=0.0):
    """Wall hook (grow<0) or the pocket for it (grow=0), in box coordinates."""
    a, b = 5.2 + grow, 1.2
    zt = 7.0 + grow
    w = a + (zt - b)
    pts = [(x - a, -1), (x - a, b), (x - w, zt), (x - w, zt + 0.4), (x + w, zt + 0.4),
           (x + w, zt), (x + a, b), (x + a, -1)]
    return prism_xz(pts, top - length, top)


def body():
    b = rr(0, 0, RIM)
    b = chamfer(b.faces().sort_by(Axis.Z)[0].edges(), 1.2)
    b -= rr(WALL, BACK, RIM + 1)
    # sealing rim, carried by a 45 degree slope
    z1 = RIM - 5.5
    rim = rr(WALL - 0.4, z1 - (LIP - WALL), RIM)
    rim -= loft([Pos(0, 0, z1 - (LIP - WALL)) * RectangleRounded(2 * IX, 2 * IY, R - WALL),
                 Pos(0, 0, z1) * RectangleRounded(W - 2 * LIP, H - 2 * LIP, R - LIP)])
    rim -= rr(LIP, z1 - 0.01, RIM + 1)
    b += rim
    # latch pivots
    for y in LATCHES:
        b += prism_xz([(IX + 1, 60), (IX, 60), (HX - LIP, 68), (HX - LIP, 88), (IX + 1, 88)], y - 10, y + 10)
    # rain traps
    for s in (-1, 1):
        b += trap(s)
    # pegboard posts, winding posts, wall hook pockets
    for x, y in POSTS:
        b += cyl(5, BOARD_Z - BACK, (x, y, BACK))
        b += cyl(2.9, 8.6, (x, y, BOARD_Z - 0.5))
        b += Pos(x, y, BOARD_Z + 5.4) * Cone(2.9, 3.5, 0.7, align=(Align.CENTER, Align.CENTER, Align.MIN))
        b += Pos(x, y, BOARD_Z + 6.1) * Cone(3.5, 2.2, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        b -= box(x - 0.8, x + 0.8, y - 5, y + 5, BOARD_Z - 5, BOARD_Z + 9)
    for x in (-48, 48):
        b += cyl(11, 13, (x, 14, BACK))
        b += Pos(x, 14, 12.2) * Cone(11, 16, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        b += cyl(16, 2.4, (x, 14, 17.2))
    for x, top in HOOKS:
        b += box(x - 14, x + 14, top - 48, top + 4, BACK - 1, 11)
    # bottom vent: thicker wall with sockets for the mesh frame
    b += box(VENT_X - 14.5, VENT_X + 14.5, -HY + 1, -IY + 3, BACK, 86)
    # wind lock lug
    lx, ly = LOCK
    b += box(lx - 12, lx + 12, ly - 6, -HY + 3, 0, 8)

    # ---- cuts
    for x, top in HOOKS:
        b -= dovetail(x, top, 23)
        b -= box(x - 11.6, x + 11.6, top - 44, top - 22, -1, 7.4)
    for s in (-1, 1):
        b -= trap_slots(s)
    for kind, x, z in HOLES:
        b -= octagon_y(GLANDS[kind]["major"] + 0.6, x, z, -HY - 1, -IY + 0.6)
    for i in range(4):
        x = VENT_X + 6.6 * (i - 1.5)
        b -= box(x - 2.2, x + 2.2, -HY - 1, -IY + 4, *VENT_Z)
    for dx in (-12, 12):
        for z in (32, 70):
            b -= cyl(1.6, 5, (VENT_X + dx, -IY + 3 - 4, z), "y")
    b -= cyl(3.3, 10, (lx, ly, -1))
    # overlap step (not along the hinge), gasket groove
    ring = rr(-1, STEP_Z, RIM + 1) - rr(STEP, STEP_Z, RIM + 1)
    b -= ring - box(-HX - 2, -HX + 23.5, -HY - 2, HY + 2, STEP_Z - 1, RIM + 2)
    b -= rr(GROOVE_C - GROOVE_W / 2, RIM - GROOVE_D, RIM + 1) - rr(GROOVE_C + GROOVE_W / 2, RIM - GROOVE_D, RIM + 1)
    for y in LATCHES:
        b -= cyl(PIN_R + 0.1, 9, (HX - 9, y, PIVOT_Z), "x")
    # hinge
    for y in HINGES:
        b -= cyl(KR + 0.6, 24, (AX, y - 12, AZ), "y")
        for a in (y - 22, y + 12):
            b += knuckle(a, a + 10) - box(-HX, 0, -HY, HY, RIM, RIM + 10)
        b -= cyl(2.7, 60, (AX, y - 30, AZ), "y")
    # padlock ear
    b += prism_xz([(HX - 3, 66), (HX - 0.5, 66), (124, 78.5), (124, 99.5), (HX + 0.8, 99.5),
                   (HX + 0.8, STEP_Z - 0.5), (HX - 3, STEP_Z - 0.5)], -10, -5)
    b -= cyl(3.4, 8, (118.2, -11, 93), "y")
    return one(b)


# ---- Door ------------------------------------------------------------------
def door():
    d = rr(0, RIM + GAP, FRONT)
    d = chamfer(d.faces().sort_by(Axis.Z)[-1].edges(), 2.4)
    d -= rr(LIP, RIM, FRONT - FACE)
    for x in (-50, 0, 50):              # stiffeners
        d += box(x - 0.9, x + 0.9, -HY + LIP - 1, HY - LIP + 1, FRONT - FACE - 5, FRONT - FACE + 1)
    skirt = rr(0, STEP_Z + 0.4, RIM + 1) - rr(STEP - 0.4, STEP_Z, RIM + 2)
    d += skirt - box(-HX - 1, -HX + 24, -HY - 1, HY + 1, 0, RIM + GAP)
    for y in LATCHES:
        d -= cyl(PIN_R + 0.1, 9, (HX - 9, y, PEG_Z), "x")
    for y in HINGES:
        for a in (y - 22.5, y + 11.5):
            d -= cyl(KR + 0.6, 11, (AX, a, AZ), "y")
        d += knuckle(y - 11.5, y + 11.5, body=False) - box(-HX, 0, -HY, HY, 0, RIM + GAP)
        d -= cyl(2.7, 60, (AX, y - 30, AZ), "y")
    d += prism_xz([(HX - 4, FRONT - 3), (HX - 0.5, FRONT - 3), (124, 98.5), (124, 86.5), (HX + 0.8, 86.5),
                   (HX + 0.8, RIM + 1), (HX - 4, RIM + 1)], -4.5, 0.5)
    d -= cyl(3.4, 8, (118.2, -6, 93), "y")
    return one(d)


def gasket():
    """TPU: a foot for the groove and a thin lip that folds under the door."""
    lo, hi = GROOVE_C - 1.9, GROOVE_C + 1.9
    z = RIM - GROOVE_D
    g = rr(lo, z, z + 2.4) - rr(hi, z, z + 2.4)
    f = lambda i, q: Pos(0, 0, q) * RectangleRounded(W - 2 * i, H - 2 * i, R - i)
    rise = 3.0
    lip = loft([f(hi - 0.9, z + 2.2), f(hi - 0.9 - rise, z + 2.2 + rise)])
    lip -= loft([f(hi, z + 2.19), f(hi - rise, z + 2.21 + rise)])
    return one(g + lip)


# ---- Latch -----------------------------------------------------------------
def latch():
    """Cam hook, drawn flat. Origin is the pivot, +Y points at the door peg.

    The slot closes in by 2 mm over 40 degrees: about 6 degrees of slope, so
    it pulls the door in and cannot be pushed open from the inside."""
    d = PEG_Z - PIVOT_Z
    pol = lambda r, a: (r * sin(radians(a)), r * cos(radians(a)))
    def cam(a):
        # tight at about 8 degrees; the rest takes up play in the print
        return d + PIN_R - 0.4 + 2.0 * max(a, 0) / 40
    angs = list(range(-24, 49, 2))
    band = [pol(cam(a), a) for a in angs] + [pol(d + PIN_R + 8.0, a) for a in reversed(angs)]
    p = make_face(Polyline(*band, close=True))
    spoke = [pol(0, 0)] + [pol(d + PIN_R + 4, a) for a in range(-24, -9, 2)]
    p += make_face(Polyline(*spoke, close=True))
    p += Circle(8.5)
    tip = pol(36, -140)
    p += make_hull((Circle(6).edges() + (Pos(*tip) * Circle(5.5)).edges()))
    p -= Circle(PIN_R + 0.2)
    p -= Pos(*pol(d, 0)) * Circle(PIN_R + 0.15) & Pos(*pol(d, 0)) * Pos(0, -6) * Rectangle(20, 12)
    return one(extrude(p, 5))


def pin(r, length, head_r, head=2.4):
    """Printed lying down on its flat, so it is strong across the layers."""
    p = cyl(r, length + head, (0, 0, 0), "x")
    p = chamfer(p.edges().group_by(Axis.X)[-1], 0.6) + cyl(head_r, head, (0, 0, 0), "x")
    p -= box(-1, length + head + 1, -20, 20, -20, -r + 0.5)
    return one(p)


def lock_pin():
    """Holds the box down on its hooks. Prongs click behind the wall plate."""
    grip = 8 + PLATE_GAP + 2.8 + 0.3
    s = cyl(3.0, grip + 2.2, (0, 0, 0), "x")
    s += Pos(grip, 0, 0) * Rot(0, 90, 0) * Cone(3.0, 3.7, 0.7, align=(Align.CENTER, Align.CENTER, Align.MIN))
    s += Pos(grip + 0.7, 0, 0) * Rot(0, 90, 0) * Cone(3.7, 2.6, 1.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    s -= box(1.5, grip + 5, -0.9, 0.9, -5, 5)
    s += cyl(7, 3, (-3, 0, 0), "x") + box(-13, -2, -7, 7, -2.4, 1)
    s -= box(-20, 40, -20, 20, -20, -2.4)
    return one(s & box(-20, 40, -20, 20, -2.4, 7))


# ---- Pegboard and holders --------------------------------------------------
def slots():
    out = []
    for i in range(-4, 5):
        for k in range(-3, 4):
            x, y = i * PITCH, 40 * k + (30 if i % 2 else 10)
            if not BOARD[2] + 12 < y < BOARD[3] - 10 or (abs(x) >= 79 and y > 45):
                continue
            out.append((x, y))
    return out


def board():
    x0, x1, y0, y1 = BOARD
    b = Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, 8)
    for s in (-1, 1):                    # room for the rain traps
        b -= Pos(s * 95, 85) * Rectangle(30.5, 60)
    b = extrude(b, BOARD_T)
    b -= extrude(Sketch() + [Pos(x, y) * SlotOverall(SLOT_H, SLOT_W, rotation=90) for x, y in slots()], BOARD_T)
    for x, y in POSTS:
        b -= cyl(3.2, BOARD_T + 2, (x, y, -1))
    return one(Pos(0, 0, BOARD_Z) * b)


def hook_profile(yc):
    """Hook for one slot centred on yc: goes in, then drops 7 mm. (y, z) points."""
    n0, n1, tail = yc - 6.2, yc - 0.8, yc - 13.0
    return [(n0, 1), (n1, 1), (n1, -8.6), (tail + 1.2, -8.6), (tail, -7.4), (tail, -5.4), (n0, -5.4)]


def holder(pts, width, hooks):
    p = prism_yz(pts, 0, width)
    for yc in hooks:
        p += chamfer(prism_yz(hook_profile(yc), 0, 4.4).edges().filter_by(Axis.Z).group_by(Axis.Y)[0], 0.4)
    return p


def clip(h, d, shift=0.0, width=19):
    """Click-in bracket for a brick h high and d deep; use two per brick.

    Origin is midway between its two hooks. The lower arm is stiff, the upper
    one springs. Printed on its side, so the spring bends along the layers."""
    a, b = shift - h / 2 - 0.3, shift + h / 2 + 0.3
    lo, hi, z = a - 4.0, b + 2.8, 4.0
    f = z + d + 0.4
    pts = [(lo, 0), (hi, 0), (hi, f + 0.4), (hi - 1.6, f + 5.2), (b - 2.2, f + 1.8), (b - 2.2, f + 1.0), (b, f - 0.4),
           (b, z), (a, z), (a, f), (a + 2.2, f + 1.0), (a + 2.2, f + 2.4), (a, f + 4.4), (lo, f + 4.4)]
    lowest, highest = min(lo, -26), max(hi, 24)
    p = holder(pts, width, (-20, 20))
    p += box(0, width, lowest, highest, 0, z)
    return one(p)


def strap(width=30):
    """Shelf bracket for anything up to 46 mm deep, held by 20 mm velcro."""
    lo, hi, z, dp = -20.0, 36.0, 5.0, 46.0
    pts = [(lo, 0), (hi, 0), (hi, z), (lo + 4, z), (lo + 4, z + dp), (lo + 8, z + dp + 1.5),
           (lo + 8, z + dp + 4), (lo, z + dp + 4)]
    p = holder(pts, width, (-20, 20))
    p += box(0, 4.4, -26, lo + 1, 0, 3.6)
    for y in (31, lo + 6.5):
        p -= box(6.5, 27.5, y - 2, y + 2, -1, z + 1)
    p -= box(6.5, width + 1, lo + 5, 32, -1, 1.8)
    return one(p)


def cable_clip():
    p = holder([(-7, 0), (7, 0), (7, 4), (-7, 4)], 9, (0,))
    ring = Pos(0, 0, 11) * Rot(0, 90, 0) * (Cylinder(7.4, 9, align=(Align.CENTER, Align.CENTER, Align.MIN))
                                            - Cylinder(4.8, 9, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    p += ring - prism_yz([(0, 11), (6, 22), (-6, 22)], -1, 10) - box(-1, 10, -8, 8, 0, 3)
    return one(p)


# ---- Wall plate ------------------------------------------------------------
def plate():
    """In box coordinates, hooked on: its front face is at Z = -PLATE_GAP."""
    z1, z0 = -PLATE_GAP, -PLATE_GAP - PLATE_T
    p = Pos(0, 0, z0) * extrude(RectangleRounded(174, 176, 14), PLATE_T)
    lx, ly = LOCK
    p += box(lx - 16, lx + 16, ly - 9, -80, z0, z1)
    for x, top in HOOKS:
        p += dovetail(x, top - 0.3, 18, grow=-0.35)
    for x in (-78, 78):
        for y in (-76, 76):
            p -= cyl(2.4, 9, (x, y, z0 - 1))
            p -= Pos(x, y, z1 - 2.6) * Cone(2.4, 5.0, 2.61, align=(Align.CENTER, Align.CENTER, Align.MIN))
    p -= cyl(3.3, 9, (lx, ly, z0 - 1)) + cyl(4.6, 2.2, (lx, ly, z0))
    return one(p)


# ---- Cable glands ----------------------------------------------------------
def thread(r0, r1, length):
    """One trapezoid thread from r0 (root) to r1 (crest), 45 degree flanks."""
    h = abs(r1 - r0)
    s = 1 if r1 > r0 else -1
    path = Helix(THREAD_P, length, r0)
    w0, w1 = THREAD_P * 0.36, THREAD_P * 0.36 - h * 0.8
    root = path @ 0
    prof = Plane(origin=root, x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    pts = [(-s * 0.3, -w0), (-s * 0.3, w0), (s * h, w1), (s * h, -w1)]
    return sweep(prof * make_face(Polyline(*pts, close=True)), path=path, is_frenet=True)


def gland(kind):
    """Goes in from inside the box. Drawn upright, flange at Z=0."""
    g = GLANDS[kind]
    z1 = 3.5 + 1.2 + WALL + 0.4            # flange, washer, wall
    L = z1 + THREAD_L + 3
    k = g["flange"] / 2 / cos(pi / 8)
    p = extrude(RegularPolygon(k, 8, rotation=22.5), 3.5)
    neck = (g["major"] + 0.2) / 2 / cos(pi / 8)
    p += Pos(0, 0, 3.5) * extrude(RegularPolygon(neck, 8, rotation=22.5), 1.2 + WALL - 0.3)
    p += cyl(g["tube"] / 2, L, (0, 0, 0))
    t = Pos(0, 0, z1 + 0.6) * thread(g["tube"] / 2, g["major"] / 2, THREAD_L)
    p += t & cyl(g["major"] / 2 + 1, L - 0.01, (0, 0, 0))
    p -= cyl(g["bore"] / 2, L + 2, (0, 0, -1))
    p -= Pos(0, 0, L - TAPER) * Cone(g["bore"] / 2, g["mouth"] / 2, TAPER + 0.01,
                                     align=(Align.CENTER, Align.CENTER, Align.MIN))
    return one(p)


def cap(kind):
    """Clamps the gland to the wall and squeezes the plug. Drawn ledge down."""
    g = GLANDS[kind]
    c = 0.35
    depth = THREAD_L + 3 + 0.4 + 2.2
    L = depth + 2.6
    p = cyl(g["cap"] / 2, L, (0, 0, 0))
    p = chamfer(p.edges().group_by(Axis.Z)[0], 1.0)
    for i in range(12):
        p -= Pos(0, 0, -1) * Rot(0, 0, 30 * i) * cyl(2.2, L + 2, (g["cap"] / 2 + 1.1, 0, 0))
    p -= cyl(g["major"] / 2 + c, L, (0, 0, 2.6))
    p -= cyl(g["bore"] / 2 + 0.6, 9, (0, 0, -1))
    t = thread(g["major"] / 2 + c, g["tube"] / 2 + c + 0.1, THREAD_L - 3)
    p += Pos(0, 0, L - THREAD_L + 0.6) * t & cyl(g["cap"] / 2, L, (0, 0, 0))
    return one(p)


def plug(kind, cable=None):
    """TPU, split so it goes on after the connector. cable=0 gives a blank."""
    g = GLANDS[kind]
    d = CABLES[kind] if cable is None else cable
    p = cyl(g["mouth"] / 2 - 0.1, 3.6, (0, 0, 0))
    p += Pos(0, 0, 3.6) * Cone(g["mouth"] / 2 - 0.1, g["bore"] / 2 + 0.25, TAPER,
                               align=(Align.CENTER, Align.CENTER, Align.MIN))
    if d:
        p -= cyl(d / 2 - 0.1, 30, (0, 0, -1))
        p -= box(0, 60, -0.1, 0.1, -1, 30)
    return one(p)


def washer(kind):
    g = GLANDS[kind]
    a, b = g["flange"] / 2 / cos(pi / 8), (g["major"] + 0.5) / 2 / cos(pi / 8)
    return one(extrude(RegularPolygon(a, 8, rotation=22.5) - RegularPolygon(b, 8, rotation=22.5), 1.4))


# ---- Insect mesh frames ----------------------------------------------------
def mesh_bottom():
    """Pins press into the bottom wall and trap the mesh. Drawn frame down."""
    z0, z1 = VENT_Z[0] - 2.5, VENT_Z[1] + 2.5
    c = (z0 + z1) / 2
    f = box(-14, 14, z0 - c, z1 - c, 0, 2)
    for i in range(4):
        x = 6.6 * (i - 1.5)
        f -= box(x - 2.2, x + 2.2, VENT_Z[0] - c, VENT_Z[1] - c, -1, 3)
    for dx in (-12, 12):
        for z in (32, 70):
            f += Pos(dx, z - c, 0) * Cylinder(1.55, 5.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return one(f)


def mesh_side():
    """Plugs the inlet of a rain trap with the mesh folded over it."""
    w, l = TRAP["wall_in"] - TRAP["shield"], TRAP_Z - 2.4 - BACK
    p = Pos(-0.95, 0) * Rectangle(w + 1.1, l) - Rectangle(w - 4, l - 6)
    p = extrude(p, 1.8)
    p += extrude(Rectangle(w - 0.8, l - 1.0) - Rectangle(w - 4, l - 6), 8)
    for s in (-1, 1):                    # grip ribs
        for y in (-18, 0, 18):
            p += Pos(s * (w / 2 - 0.4), y, 1.8) * Cylinder(0.45, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return one(p)


SHIFT = {"pro": 5.0, "lights2": 0.0}
PARTS = {
    "body": body, "door": lambda: door(), "gasket_tpu": gasket, "wall_plate": plate, "pegboard": board,
    "latch": latch, "latch_pin": lambda: pin(PIN_R, 14.4, 5.0), "hinge_pin": lambda: pin(2.5, 45, 4.4),
    "lock_pin": lock_pin, "strap_bracket": strap, "cable_clip": cable_clip,
    "clip_pro_60x36": lambda: clip(*BRICKS["pro"], SHIFT["pro"]),
    "clip_lights2_54x33": lambda: clip(*BRICKS["lights2"], SHIFT["lights2"]),
    "gland_small": lambda: gland("small"), "gland_mains": lambda: gland("mains"),
    "cap_small": lambda: cap("small"), "cap_mains": lambda: cap("mains"),
    "plug_small_6mm_tpu": lambda: plug("small"), "plug_mains_8mm_tpu": lambda: plug("mains"),
    "plug_small_blank_tpu": lambda: plug("small", 0),
    "washer_small_tpu": lambda: washer("small"), "washer_mains_tpu": lambda: washer("mains"),
    "mesh_frame_bottom": mesh_bottom, "mesh_frame_side": mesh_side,
}
# How each part lies on the print bed
TURN = {"door": Rot(180, 0, 0), "strap_bracket": Rot(0, -90, 0), "cable_clip": Rot(0, -90, 0)}


def printable(name, p):
    r = TURN.get(name) or (Rot(0, -90, 0) if name.startswith("clip_") else None)
    p = r * p if r else p
    b = p.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * p


def save(name, p, folder):
    for sub in ("stl", "step"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    p = printable(name, p)
    export_stl(p, str(folder / "stl" / f"{name}.stl"), tolerance=0.03, angular_tolerance=0.15)
    export_step(p, str(folder / "step" / f"{name}.step"))
    b = p.bounding_box().size
    print(f"{name}: {b.X:.1f} x {b.Y:.1f} x {b.Z:.1f} mm")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    out = here.parent if here.name == "source" else here
    a = sys.argv[1:]
    if a[:1] == ["--clip"]:
        h, d = float(a[1]), float(a[2])
        save(f"clip_custom_{h:g}x{d:g}", clip(h, d), out)
    elif a[:1] == ["--plug"]:
        save(f"plug_{a[1]}_{float(a[2]):g}mm_tpu", plug(a[1], float(a[2])), out)
    else:
        for n in a or PARTS:
            save(n, PARTS[n](), out)
