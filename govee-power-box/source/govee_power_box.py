"""Wall box for the power bricks of two Govee Permanent Outdoor Lights sets.

All dimensions are millimetres. X is right, Y is up, Z points out from the
wall; Z=0 is the back of the box. The wall plate sits behind it (Z<0).

    pip install build123d
    python govee_power_box.py                 # every part, STL + STEP
    python govee_power_box.py body door       # just these
    python govee_power_box.py --holder pro 62 38  # holder for a Pro brick 62 high, 38 deep
    python govee_power_box.py --plug small 7      # rubber plug for a 7 mm cable

The brick, splitter and cable sizes are PLACEHOLDERS: Govee does not publish
them. Measure yours, then use --holder and --plug to get parts that fit.
"""
import sys
from math import cos, pi, radians, sin, sqrt, tan
from pathlib import Path

from build123d import *

# ---- Box -------------------------------------------------------------------
W, H, R = 224.0, 234.0, 26.0        # outside, without hinges and lugs
WALL, BACK = 3.2, 3.2
RIM = 94.0                          # top of the body
FRONT = 112.0                       # outside of the door
FACE = 3.6
SOFT = 10.0                         # radius of the soft door edge
# Seal, from the outside in: the door skirt overlaps the body, a rubber seal
# with two lips sits on a flat ledge, and an upstand rises behind it.
LIP = 12.5                          # width of the sealing rim
STEP, STEP_Z = 2.4, 88.5            # the door skirt overlaps the body here
LEDGE = 92.8                        # the seal sits here; the door stops 1.5 mm above
UPSTAND, UP_Z = 10.5, 98.0          # inner wall that water would have to climb
CAVITY = 9.9                        # the hollow in the door, fits over the upstand
GROOVE_C, GROOVE_W, GROOVE_D = 6.15, 3.2, 3.0
GAP = 0.3
HX, HY = W / 2, H / 2
IX, IY = HX - WALL, HY - WALL

# ---- Pegboard --------------------------------------------------------------
BOARD_T, BOARD_Z = 5.0, 28.2        # 25 mm of cable space behind it
SLOT_W, SLOT_H, PITCH = 5.0, 15.0, 20.0
BOARD = (-97.0, 97.0, -86.0, 104.0)
POSTS = [(-72, 92), (72, 92), (-90, -78), (90, -78)]

# ---- Hinge, latch ----------------------------------------------------------
AX, AZ, KR = -(HX + 4.5), STEP_Z + 0.2, 4.6
HINGES = (-68.0, 68.0)
LATCHES = (50.0, -52.0)
LATCH_W, LUG_W = 26.0, 8.6
PX, PZ = HX + 5.6, 74.0             # latch pivot
CATCH_Z = 97.6                      # ledge in the door that the latch hooks over

# ---- Cable glands: bore, mouth, tube, thread, cap, flange ----------------
GLANDS = {"small": dict(bore=22.0, mouth=26.5, tube=29.6, major=32.0, cap=38.0, flange=38.0),
          "mains": dict(bore=42.0, mouth=47.0, tube=50.6, major=53.0, cap=59.6, flange=60.0)}
HOLES = [("small", -67.5, 61.0), ("small", -27.5, 61.0),   # lights
         ("small", -67.5, 22.6), ("small", -27.5, 22.6),   # spare
         ("mains", 56.5, 42.0)]
THREAD_P, THREAD_L, TAPER = 4.0, 13.0, 8.0

# ---- Vents -----------------------------------------------------------------
VENT_X, VENT_Z = 9.0, (26.0, 76.0)
TRAP_Z = 62.0                       # rain traps end here
TRAP = dict(skin=105.8, wall=95.8, wall_in=93.6, shield=83.6, shield_in=81.4,
            wall_top=101.0, shield_bot=76.0)

# ---- Wall plate ------------------------------------------------------------
PLATE_T, PLATE_GAP = 5.0, 0.5
HOOKS = [(-60, 75), (60, 75), (-60, -25), (60, -25)]   # x, top of the dovetail
LOCK = (9.0, -124.0)

# ---- Placeholder sizes -----------------------------------------------------
BRICKS = {"pro": (60.0, 36.0), "lights2": (54.0, 33.0)}     # height, depth
CABLES = {"small": 6.0, "mains": 8.0}


def rr(inset, z0, z1, w=W, h=H, r=R):
    """Rounded box, inset from the outside of the case."""
    return Pos(0, 0, z0) * extrude(
        RectangleRounded(w - 2 * inset, h - 2 * inset, max(r - inset, 0.5)), z1 - z0)


def soft(inset, z0, z1, edge, top=True, **k):
    """Rounded box with a soft edge. The curve stops at 60 degrees, so it
    prints cleanly with that side on the bed."""
    e = edge * (1 - sin(pi / 3))
    if top:
        p = rr(inset, z0, z1 + e, **k)
        p = fillet(p.faces().sort_by(Axis.Z)[-1].edges(), edge)
        return p & rr(inset - 1, z0 - 1, z1, **k)
    p = rr(inset, z0 - e, z1, **k)
    p = fillet(p.faces().sort_by(Axis.Z)[0].edges(), edge)
    return p & rr(inset - 1, z0, z1 + 1, **k)


def ring(i0, i1, z0, z1):
    return rr(i0, z0, z1) - rr(i1, z0 - 1, z1 + 1)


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
    s = -1 if body else 1
    edge = AZ + s * (15 if body else 13)
    t = radians(180 + 40) if body else radians(180 - 40)
    q = (AX + KR * cos(t), AZ + KR * sin(t))
    web = [(-HX + 1.6, AZ + s * 0.4), (-HX + 1.6, edge), (-HX, edge), q, (AX, AZ)]
    return cyl(KR, y1 - y0, (AX, y0, AZ), "y") + prism_xz(web, y0, y1)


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
    b = soft(0, 0, LEDGE, 8, top=False)
    b -= rr(WALL, BACK, RIM + 1)
    # sealing rim, carried by a 45 degree slope
    z1 = 88.0
    rim = rr(WALL - 0.4, z1 - (LIP - WALL), LEDGE)
    rim -= loft([Pos(0, 0, z1 - (LIP - WALL)) * RectangleRounded(2 * IX, 2 * IY, R - WALL),
                 Pos(0, 0, z1) * RectangleRounded(W - 2 * LIP, H - 2 * LIP, R - LIP)])
    rim -= rr(LIP, z1 - 0.01, RIM + 1)
    b += rim
    b += ring(UPSTAND, LIP, LEDGE - 1, UP_Z)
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
    b += box(VENT_X - 15.5, VENT_X + 15.5, -HY + 1, -IY + 3, BACK, 86)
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
            b -= cyl(1.6, 6, (VENT_X + dx, -HY - 1, z), "y")
    b -= cyl(3.3, 10, (lx, ly, -1))
    # overlap step, seal groove
    b -= ring(-1, STEP, STEP_Z, RIM + 1)
    b -= ring(GROOVE_C - GROOVE_W / 2, GROOVE_C + GROOVE_W / 2, LEDGE - GROOVE_D, LEDGE + 0.5)
    # hinge
    for y in HINGES:
        b -= cyl(KR + 0.6, 24, (AX, y - 12, AZ), "y")
        for a in (y - 22, y + 12):
            b += knuckle(a, a + 10) - box(-HX, 0, -HY, HY, STEP_Z, RIM + 10)
        b -= cyl(2.7, 60, (AX, y - 30, AZ), "y")
    # latch lugs; the lowest one carries the padlock eye
    lug = [(HX - 2, 76), (HX - 2, 61.9), (HX, 61.9), (PX + 3.25, PZ - 3.25), (PX, PZ), (PX, PZ + 4.6), (HX - 2, PZ + 4.6)]
    for y in LATCHES:
        for a in (y - LATCH_W / 2 - 0.4 - LUG_W, y + LATCH_W / 2 + 0.4):
            b += prism_xz(lug, a, a + LUG_W) + cyl(4.6, LUG_W, (PX, a, PZ), "y")
    a = LATCHES[1] - LATCH_W / 2 - 0.4
    eye = prism_xz([(HX - 2, 87.5), (HX + 1, 87.5), (HX + 4.5, 91), (HX + 18, 91), (HX + 18, 81), (HX, 63), (HX - 2, 63)], a - 6, a)
    b += fillet(eye.edges().filter_by(Axis.Y).group_by(Axis.X)[-1], 5)
    b -= cyl(3.4, 12, (HX + 14.2, a - 9, 85.5), "y")
    for y in LATCHES:
        b -= cyl(2.7, 60, (PX, y - 30, PZ), "y")
    return one(b)


# ---- Door ------------------------------------------------------------------
def catch(y):
    """Pocket for the latch hook. Its ledge has a small ridge to click over."""
    z = CATCH_Z
    pts = [(1, z + 0.2), (0, z + 0.2), (-0.4, z + 0.7), (-0.6, z + 0.7), (-1.3, z), (-4.2, z), (-4.2, 104.4), (1, 104.4)]
    w = LATCH_W / 2 + 0.7
    return prism_xz([(HX + a, b) for a, b in pts], y - w, y + w)


def door():
    d = soft(0, STEP_Z + 0.4, FRONT, SOFT)
    d -= rr(STEP - 0.4, STEP_Z, RIM + GAP)
    hollow = rr(CAVITY, RIM, FRONT - FACE)
    d -= fillet(hollow.faces().sort_by(Axis.Z)[-1].edges(), 6)
    for y in LATCHES:
        d -= catch(y)
    for y in HINGES:
        for a in (y - 22.5, y + 11.5):
            d -= cyl(KR + 0.6, 11, (AX, a, AZ), "y")
        d += knuckle(y - 11.5, y + 11.5, body=False)
        d -= cyl(2.7, 60, (AX, y - 30, AZ), "y")
    return one(d)


def gasket(pressed=False):
    """TPU seal: a foot for the groove and two thin lips, one leaning out and
    one leaning in. The closed door folds both down by 1.1 mm."""
    c, z = GROOVE_C, LEDGE
    rise, run = (1.05, 2.55) if pressed else (2.2, 1.9)
    f = lambda i, q: Pos(0, 0, q) * RectangleRounded(W - 2 * i, H - 2 * i, R - i)
    cone = lambda i0, i1: loft([f(i0, z + 0.4), f(i1, z + 0.4 + rise)])
    g = ring(c - 1.5, c + 1.5, z - GROOVE_D + 0.1, z + 0.4)
    g += cone(c - 1.5, c - 1.5 - run) - cone(c - 0.6, c - 0.6 - run)
    g += cone(c + 0.6, c + 0.6 + run) - cone(c + 1.5, c + 1.5 + run)
    return one(g)


# ---- Latch -----------------------------------------------------------------
def latch():
    """Flat latch in box coordinates, centred on Y=0. Its nose drops over a
    ridge in the door, and the seal then holds it there."""
    disc = lambda x, z, r: Pos(HX + x, z) * Circle(r)
    link = lambda a, b: make_hull(disc(*a).edges() + disc(*b).edges())
    knee = (7.6, 100.9, 2.3)
    p = link((PX - HX, PZ, 4.8), knee) + link(knee, (10.6, 107.4, 1.6))
    p += link(knee, (1.6, 101.1, 1.8)) + link((1.6, 101.1, 1.8), (-2.0, CATCH_Z - 0.25 + 1.7, 1.7))
    p -= disc(PX - HX, PZ, 2.7)
    s = extrude(p, LATCH_W)
    return one(Pos(0, LATCH_W / 2, 0) * Rot(90, 0, 0) * s)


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
    b = Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)
    for s in (-1, 1):                    # room for the rain traps
        b -= Pos(s * 95, 85) * Rectangle(30.5, 60)
    b = extrude(fillet(b.vertices(), 5), BOARD_T)
    b -= extrude(Sketch() + [Pos(x, y) * SlotOverall(SLOT_H, SLOT_W, rotation=90) for x, y in slots()], BOARD_T)
    for x, y in POSTS:
        b -= cyl(3.2, BOARD_T + 2, (x, y, -1))
    return one(Pos(0, 0, BOARD_Z) * b)


def hook_profile(yc):
    """Hook for one slot centred on yc: goes in, then drops 7 mm. (y, z) points."""
    n0, n1, tail = yc - 6.2, yc - 0.8, yc - 12.0
    return [(n0, 1), (n1, 1), (n1, -8.6), (tail + 1.2, -8.6), (tail, -7.4), (tail, -5.4), (n0, -5.4)]


def holder(pts, width, hooks):
    p = prism_yz(pts, 0, width)
    for yc in hooks:
        p += chamfer(prism_yz(hook_profile(yc), 0, 4.4).edges().filter_by(Axis.Z).group_by(Axis.Y)[0], 0.4)
    return p


PLATE_W, PLATE_B = 134.0, 4.0


def peg():
    """Goes through a holder from the front and hooks into the pegboard."""
    p = holder([(-12.0, 0), (-0.8, 0), (-0.8, 2.4), (2.0, 2.4), (2.0, 3.9), (-14.8, 3.9), (-14.8, 2.4), (-12.0, 2.4)], 4.4, ())
    return one(p + prism_yz(hook_profile(0), 0, 4.4))


def back_plate(y0, y1, pegs, window=True):
    p = extrude(Pos(0, (y0 + y1) / 2) * RectangleRounded(PLATE_W, y1 - y0, 8), PLATE_B)
    p = chamfer(p.faces().sort_by(Axis.Z)[-1].edges(), 0.8)
    if window:
        p -= extrude(Pos(0, (y0 + y1) / 2) * RectangleRounded(50, y1 - y0 - 24, 8), PLATE_B)
    for x, y in pegs:
        for s in (-1, 1):
            p -= box(s * x - 2.5, s * x + 2.5, y - 12.3, y - 0.5, -1, 5)
            p -= box(s * x - 2.5, s * x + 2.5, y - 15.1, y + 2.3, 2.3, 5)
    return p


# Peg positions, and where the middle of the brick sits, on the pegboard
SPOTS = {"pro": ([(40, 10), (60, 30)], 15.0), "lights2": ([(40, -30), (60, -50)], -50.0)}


def brick_holder(spot, h, d):
    """Click-in holder: stiff fingers below, springy ones above."""
    pegs, c = SPOTS[spot]
    a, b, f = c - h / 2 - 0.3, c + h / 2 + 0.3, PLATE_B + d + 0.4
    p = back_plate(a - 4, b + 2.8, pegs)
    low = [(a - 4, 1), (a, 1), (a, f), (a + 2.2, f + 1.8), (a + 2.2, f + 2.6), (a, f + 4.6), (a - 4, f + 4.6)]
    top = [(b, 1), (b, f), (b - 2.2, f + 1.8), (b - 2.2, f + 2.6), (b + 0.6, f + 5.6), (b + 2.8, f + 5.6), (b + 2.8, 1)]
    for x in (-46, 46):
        for q in (low, top):
            p += prism_yz(q, x - 13, x + 13)
    return one(p)


def velcro_holder():
    """Fits any brick up to 46 mm deep, in either brick position."""
    pegs = [(x, y - SPOTS[k][1] + h / 2) for k, h in (("pro", 60), ("lights2", 54)) for x, y in SPOTS[k][0]]
    return tray(pegs, 62, 46)


def tray(pegs, h, d):
    """Shelf with a front edge and slots for a 20 mm velcro strap. Y=0 is the
    top of the shelf."""
    p = back_plate(-3.6, h, pegs, window=False)
    p += prism_yz([(-3.6, 1), (0, 1), (0, PLATE_B + d), (3, PLATE_B + d + 3), (3, PLATE_B + d + 5), (-3.6, PLATE_B + d + 5)], -52, 52)
    for x in (-52, 52):                  # side cheeks
        p += prism_yz([(-3.6, 1), (16, 1), (16, 12), (3, PLATE_B + d + 5), (-3.6, PLATE_B + d + 5)], x - 1.5, x + 1.5)
    for y in (4, h - 9):
        p -= extrude(Pos(0, y + 2) * RectangleRounded(23, 4, 1.5), PLATE_B)
    for x in (-26, 26):
        p -= extrude(Pos(x, h / 2) * RectangleRounded(15, h - 20, 6), PLATE_B)
    return one(p)


SPLIT_Y = 54.0                          # shelf of the splitter tray


def splitter_tray():
    return tray([(60, 70 - SPLIT_Y), (40, 90 - SPLIT_Y)], 44, 46)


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
    p = Pos(0, 0, -0.47) * cyl(g["cap"] / 2, L + 0.47, (0, 0, 0))
    p = fillet(p.edges().group_by(Axis.Z)[0], 3.5) & cyl(99, L, (0, 0, 0))
    for i in range(16):                  # soft grip
        p -= Rot(0, 0, 22.5 * i) * cyl(3.4, L, (g["cap"] / 2 + 2.7, 0, 4))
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
    """Vent cover, pressed on from below with the mesh under it. Face down."""
    c = (VENT_Z[0] + VENT_Z[1]) / 2
    f = soft(0, 0, 2.6, 2.5, top=False, w=31, h=57, r=7)
    for i in range(4):
        x = 6.6 * (i - 1.5)
        f -= Pos(x, 0, 0) * extrude(SlotOverall(VENT_Z[1] - VENT_Z[0], 4.4, rotation=90), 3)
    for dx in (-12, 12):
        for z in (32, 70):
            f += Pos(dx, z - c, 2) * Cylinder(1.55, 5.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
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


PARTS = {
    "body": body, "door": lambda: door(), "gasket_tpu": gasket, "wall_plate": plate, "pegboard": board,
    "latch": latch, "hinge_pin": lambda: pin(2.5, 45, 4.4), "lock_pin": lock_pin,
    "peg": peg, "cable_clip": cable_clip, "splitter_tray": splitter_tray, "velcro_holder": velcro_holder,
    "holder_pro_60x36": lambda: brick_holder("pro", *BRICKS["pro"]),
    "holder_lights2_54x33": lambda: brick_holder("lights2", *BRICKS["lights2"]),
    "gland_small": lambda: gland("small"), "gland_mains": lambda: gland("mains"),
    "cap_small": lambda: cap("small"), "cap_mains": lambda: cap("mains"),
    "plug_small_6mm_tpu": lambda: plug("small"), "plug_mains_8mm_tpu": lambda: plug("mains"),
    "plug_small_blank_tpu": lambda: plug("small", 0),
    "washer_small_tpu": lambda: washer("small"), "washer_mains_tpu": lambda: washer("mains"),
    "vent_cover": mesh_bottom, "mesh_frame_side": mesh_side,
}
# How each part lies on the print bed
TURN = {"door": Rot(180, 0, 0), "latch": Rot(90, 0, 0), "peg": Rot(0, -90, 0), "cable_clip": Rot(0, -90, 0)}


def printable(name, p):
    r = TURN.get(name)
    p = r * p if r else p
    b = p.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * p


def save(name, p, folder):
    for sub in ("stl", "step"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    p = printable(name, p)
    export_stl(p, str(folder / "stl" / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.08)
    export_step(p, str(folder / "step" / f"{name}.step"))
    b = p.bounding_box().size
    print(f"{name}: {b.X:.1f} x {b.Y:.1f} x {b.Z:.1f} mm")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    out = here.parent if here.name == "source" else here
    a = sys.argv[1:]
    if a[:1] == ["--holder"]:
        h, d = float(a[2]), float(a[3])
        save(f"holder_{a[1]}_{h:g}x{d:g}", brick_holder(a[1], h, d), out)
    elif a[:1] == ["--plug"]:
        save(f"plug_{a[1]}_{float(a[2]):g}mm_tpu", plug(a[1], float(a[2])), out)
    else:
        for n in a or PARTS:
            save(n, PARTS[n](), out)
