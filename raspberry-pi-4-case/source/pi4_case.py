"""Bloom: a rounded, airy two-part case for the Raspberry Pi 4 Model B.

All dimensions are millimetres. Origin is the PCB corner nearest the USB-C
port and SD card; +X runs towards the USB/Ethernet end, +Y towards the GPIO
header, Z=0 is the underside of the case.

    pip install build123d
    python pi4_case.py            # all editions, STL + STEP next to this file
    python pi4_case.py fan hat    # just these

No screws: the board clicks into the base, and the lid hooks on at the SD card
end and snaps down at the USB end. One base fits every lid:
    classic  the plain vented lid
    gpio     slot above the 40-pin header for jumper wires
    fan      taller, a 40 x 40 x 10 mm fan clips under the roof
    hat        closed lid for a general HAT on 11 mm printed, pegged spacers
    hat_plus   HAT+ boards on 16 mm spacers
    hat_poe    vents centred on the Raspberry Pi PoE+ HAT fan
    hat_sense  Sense HAT: window over the LEDs, dished hole over the joystick
    hat_open   framed opening over the whole HAT, for small screens and LED panels
    hat_io     open front for jacks or screw terminals on the HAT's front edge
    hat_phat   half-size (65 x 30 mm) pHAT / uHAT
"""
import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

from build123d import *

# ---- Raspberry Pi 4B -------------------------------------------------------
PCB_X, PCB_Y, PCB_T, PCB_R = 85.0, 56.0, 1.4, 3.0
HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
SOC = (29.3, 32.5)          # the bloom of vents is centred here

# ---- Case ------------------------------------------------------------------
WALL = 2.0
FLOOR = 2.4
ROOF = 2.0
STANDOFF = 4.0              # space under the PCB for solder joints + SD slot
HEADROOM = 18.6             # PCB top to ceiling (USB stacks are 16)
GAP_L, GAP_R, GAP_F, GAP_B = 3.5, 1.4, 2.5, 2.5   # PCB edge to inner wall
R_OUT = 12.0                # corner radius seen from above
R_TOP, CUT_TOP = 7.0, 1.2   # top edge roll; the cut keeps it printable
R_BOT, CUT_BOT = 4.0, 0.8

PCB_Z = FLOOR + STANDOFF            # underside of PCB
SEAM = PCB_Z + PCB_T                # case splits level with the PCB top

HEADROOMS = {"classic": HEADROOM, "gpio": HEADROOM, "fan": 23.0, "hat": 30.0,
             "hat_plus": 35.0, "hat_poe": 30.0, "hat_sense": HEADROOM,
             "hat_open": HEADROOM, "hat_io": 30.0, "hat_phat": HEADROOM}

# GPIO slot: x0, x1, y0, y1
GPIO = (6.6, 58.4, 47.5, 56.5)
# Fan: centre is pulled forward of the SoC so it clears the GPIO header
FAN, FAN_SIZE, FAN_T, FAN_PITCH = (29.3, 28.0), 40.0, 10.0, 32.0
FAN_HOLES = [(FAN[0] + i * FAN_PITCH / 2, FAN[1] + j * FAN_PITCH / 2)
              for i in (-1, 1) for j in (-1, 1)]
# HAT: stands on pegged spacers; the lid posts hold the stack down
SPACER, HAT_T = 11.0, 1.6
SPACERS = {ed: 16.0 if ed == "hat_plus" else SPACER for ed in HEADROOMS if "hat" in ed}
# Read off the drawings in the HAT+ specification (x0, x1, y0, y1)
SENSE_LEDS, SENSE_STICK = (7.3, 38.8, 10.6, 45.7), (53.0, 6.9)
POE_FAN = (35.3, 24.4)
OPEN_TOP = (8.0, 57.0, 8.0, 48.0)
IO_BAY = (4.9, 58.5, 26.0)   # x0, x1, height above the seam

X0, X1 = -GAP_L - WALL, PCB_X + GAP_R + WALL
Y0, Y1 = -GAP_F - WALL, PCB_Y + GAP_B + WALL

BOSS_D, POST_D = 7.4, 5.6
POST_AIR = 0.2              # lid posts stop just short of the board


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0)


def rbox(x0, x1, y0, y1, z0, z1, r):
    b = box(x0, x1, y0, y1, z0, z1)
    return fillet(b.edges().filter_by(Axis.Z), r)


def cyl(x, y, z0, z1, d):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(d / 2, z1 - z0)


def pebble(inset, TOP):
    """Rounded shell volume, inset from the outside surface."""
    lo = -CUT_BOT + (FLOOR + CUT_BOT if inset else 0)
    hi = TOP + CUT_TOP - (ROOF + CUT_TOP if inset else 0)
    b = rbox(X0 + inset, X1 - inset, Y0 + inset, Y1 - inset, lo, hi, R_OUT - inset)
    b = fillet(b.edges().group_by(Axis.Z)[-1], R_TOP - inset)
    b = fillet(b.edges().group_by(Axis.Z)[0], R_BOT - inset)
    return b & box(-50, 150, -50, 150, 0, TOP)


def slot_y(x, z, w, h, y0, y1):
    """Pill/rounded opening running along Y."""
    b = box(x - w / 2, x + w / 2, y0, y1, z - h / 2, z + h / 2)
    return fillet(b.edges().filter_by(Axis.Y), min(w, h) / 2 - 0.01)


def slot_x(y, z, w, h, x0, x1, r=None):
    b = box(x0, x1, y - w / 2, y + w / 2, z - h / 2, z + h / 2)
    return fillet(b.edges().filter_by(Axis.X), r or min(w, h) / 2 - 0.01)


# ---- Openings --------------------------------------------------------------
def ports():
    front = (Y0 - 5, 0.0)
    out = [
        slot_y(11.2, SEAM + 1.6, 12.6, 8.4, *front),              # USB-C
        slot_y((26 + 39.5) / 2, SEAM + 1.6, 26.7, 8.4, *front),   # 2x micro HDMI
        slot_y(54, SEAM + 3.0, 9.0, 9.0, *front),                 # audio
    ]
    for y, w, h in ((9, 15.4, 18.2), (27, 15.4, 18.2), (45.75, 16.8, 15.8)):
        out.append(slot_x(y, SEAM - 1.7 + h / 2, w, h, PCB_X - 16, X1 + 5, 1.0))
    return out


def sd_notch():
    """Finger scoop: reach the card from the end or from underneath."""
    b = box(X0 - 10, 4.5, 28 - 8.5, 28 + 8.5, -5, SEAM + 5)
    return fillet(b.edges().filter_by(Axis.Z).group_by(Axis.X)[-1], 5)


def bloom(z0, z1, c, d_in, d_out, reach, n, margin, avoid, centre=SOC, slot=None):
    """Sunflower spiral of round vents, widest over the processor."""
    ga = pi * (3 - sqrt(5))
    out = []
    for i in range(n):
        r = c * sqrt(i + 0.5)
        x, y = centre[0] + r * cos(i * ga), centre[1] + r * sin(i * ga)
        d = d_in + (d_out - d_in) * min(1, r / reach)
        # stay inside a rounded rectangle, and off posts/feet
        rx, ry = R_OUT, R_OUT
        qx = max(X0 + rx - x, x - (X1 - rx), 0)
        qy = max(Y0 + ry - y, y - (Y1 - ry), 0)
        edge = R_OUT - margin - sqrt(qx * qx + qy * qy)
        if min(X1 - x, x - X0, Y1 - y, y - Y0) >= R_OUT:
            edge = 99
        if slot:
            sx = max(slot[0] - x, x - slot[1], 0)
            sy = max(slot[2] - y, y - slot[3], 0)
            edge = min(edge, sqrt(sx * sx + sy * sy) - 1.2)
        d *= min(1, 0.45 + edge / 11)   # fade out towards the rim
        if edge < d / 2 or d < 1.3:
            continue
        if any((x - ax) ** 2 + (y - ay) ** 2 < (ad / 2 + d / 2 + 0.8) ** 2
               for ax, ay, ad in avoid):
            continue
        out.append(cyl(x, y, z0, z1, d))
    return out


def window(x0, x1, y0, y1, z0, top, r, bevel=1.2):
    """Rounded opening through the roof with a bevelled outside edge."""
    cut = rbox(x0, x1, y0, y1, z0, top + 1, r)
    face = rbox(x0, x1, y0, y1, top - bevel, top, r).faces().sort_by(Axis.Z)[0]
    return cut + extrude(face, amount=bevel + 0.01, dir=(0, 0, 1), taper=-45)


def side_vents(headroom, front=True):
    """Vertical pills whose heights rise and fall in a slow wave."""
    out, pitch, w = [], 5.0, 2.6
    z0, k = SEAM + 3.2, (headroom - 2.6) / 16
    for i in range(15):
        x = 6.5 + i * pitch
        h = k * (9.2 + 3.6 * cos((x - SOC[0]) / 46 * 2 * pi))
        out.append(slot_y(x, z0 + h / 2, w, h, PCB_Y + 0.6, Y1 + 5))
    for i in range(9):
        y = 28 + (i - 4) * pitch
        h = k * (9.2 + 3.6 * cos((y - 28) / 46 * 2 * pi))
        out.append(slot_x(y, z0 + h / 2, w, h, X0 - 5, -0.6))
    if front and headroom > 28:                       # tall front wall: vents over the ports
        for i in range(15):
            x = 6.5 + i * pitch
            h = 9.0 + 3.6 * cos((x - SOC[0]) / 46 * 2 * pi)
            out.append(slot_y(x, SEAM + 11.5 + h / 2, w, h, Y0 - 5, -0.6))
    return out


FEET = [(14, 7.5), (79, 7.5), (14, 48.5), (79, 48.5)]
FOOT_D = 8.4


# ---- Click-in mounting ------------------------------------------------------
# Rigid hooks hold the SD card end; two sprung clips catch the long edges near
# the USB end. Each clip stands on a tongue cut into the floor, so the tongue
# does most of the bending and the plastic stays well inside its limits.
CLIP_X, CLIP_W = 69.0, 5.0
CLIP_GAP, CLIP_T, CLIP_GRIP = 0.25, 1.3, 0.6    # air, arm thickness, overlap on PCB
TONGUE_IN, TONGUE_T, SLIT = 7.0, 1.4, 0.8
HOOK_Y, HOOK_W, HOOK_GRIP = (15.0, 41.5), 5.0, 0.7


CATCH_X = (60.0, 65.0)      # lid snap tabs, front and back


def prism(points, x0, x1):
    """Extrude a (y, z) outline along X."""
    face = make_face(Polyline(*[(x0, y, z) for y, z in points], close=True))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


def both_edges(part):
    """The part at the front edge plus its mirror image at the back edge."""
    return [part, mirror(part, Plane.XZ.offset(-PCB_Y / 2))]


def spring_clip():
    a, b = -CLIP_GAP, -CLIP_GAP - CLIP_T
    g, x0, x1 = CLIP_GRIP, CLIP_X - CLIP_W / 2, CLIP_X + CLIP_W / 2
    arm = prism([(b, 0), (b, SEAM + 2.6), (b + 0.4, SEAM + 2.9), (a - 0.6, SEAM + 2.9),
                 (g, SEAM + 1.15), (g, SEAM + g + 0.15), (a, SEAM - 0.1), (a, 0)], x0, x1)
    return arm + box(x0, x1, b, TONGUE_IN + 0.5, 0, TONGUE_T)


def spring_clearance():
    x0, x1 = CLIP_X - CLIP_W / 2 - SLIT, CLIP_X + CLIP_W / 2 + SLIT
    return box(x0, x1, -CLIP_GAP - CLIP_T - SLIT, TONGUE_IN, -1, FLOOR + 3)


def rigid_hook(y):
    g, back = HOOK_GRIP, -GAP_L + 0.25
    pts = [(back, SEAM + 1.6), (back + 0.3, SEAM + 1.9), (g - 0.3, SEAM + 1.9), (g, SEAM + 1.6),
           (g, SEAM + g + 0.15), (-0.4, SEAM - 0.25), (-0.4, FLOOR - 0.5), (back, FLOOR - 0.5)]
    face = make_face(Polyline(*[(x, y - HOOK_W / 2, z) for x, z in pts], close=True))
    return extrude(face, amount=HOOK_W, dir=(0, 1, 0))


def lid_catch():
    """Fixed tab on the front edge; the lid wall springs over its ridge."""
    s = SEAM
    return prism([(-1.0, FLOOR - 0.5), (-1.0, s + 3.0), (-1.9, s + 3.0), (-2.3, s + 2.55),
                  (-2.9, s + 1.75), (-2.3, s + 1.15), (-2.3, s), (-2.8, s),
                  (-2.8, FLOOR - 0.5)], *CATCH_X)


def lid_catch_groove():
    s = SEAM
    return prism([(-2.4, s + 2.55), (-3.05, s + 1.8), (-3.05, s + 1.72), (-2.4, s + 1.07)],
                 CATCH_X[0] - 0.4, CATCH_X[1] + 0.4)


def end_profile(points, y, w):
    face = make_face(Polyline(*[(x, y - w / 2, z) for x, z in points], close=True))
    return extrude(face, amount=w, dir=(0, 1, 0))


def lid_hinge(y):
    """Ridge on the SD card end that the lid hooks under first."""
    s = SEAM
    return end_profile([(-2.2, s - 1), (-2.2, s + 3.0), (-2.9, s + 3.0), (-3.25, s + 2.6),
                        (-3.95, s + 1.8), (-3.25, s + 1.1), (-3.25, s - 1)], y, HOOK_W)


def lid_hinge_groove(y):
    s = SEAM
    return end_profile([(-3.4, s + 2.65), (-4.1, s + 1.85), (-4.1, s + 1.77), (-3.4, s + 1.07)],
                       y, HOOK_W + 0.8)


def make_base(springs=True, catches=True):
    top = SEAM + HEADROOM + ROOF
    shell = pebble(0, top) - pebble(WALL, top)
    relief = rbox(-0.4, PCB_X + 0.4, -0.4, PCB_Y + 0.4, PCB_Z - 0.3, SEAM + 0.3, PCB_R)
    openings = ports()

    # -- base --
    base = shell & box(-50, 150, -50, 150, -1, SEAM)
    # locating lip along the two sides without ports
    lip_b = box(8, 58, PCB_Y + GAP_B - 1.4, PCB_Y + GAP_B + 0.5, FLOOR - 0.5, SEAM)
    lip_b += box(8, 58, PCB_Y + GAP_B - 1.4, PCB_Y + GAP_B - 0.25, SEAM - 1, SEAM + 1.6)
    lip_l = box(-GAP_L - 0.5, -GAP_L + 1.4, 8, 48, FLOOR - 0.5, SEAM)
    lip_l += box(-GAP_L + 0.25, -GAP_L + 1.4, 8, 48, SEAM - 1, SEAM + 1.6)
    base = base + lip_b + lip_l
    for x, y in HOLES:
        base += cyl(x, y, FLOOR - 0.5, PCB_Z, BOSS_D)
    base -= relief
    base -= sd_notch()
    for x, y in FEET:
        base -= cyl(x, y, -1, 0.6, FOOT_D)
    avoid = [(x, y, BOSS_D) for x, y in HOLES] + [(x, y, FOOT_D) for x, y in FEET]
    avoid += [(-1, 28 + dy, 13) for dy in (-7, 0, 7)]
    avoid += [(CLIP_X, y, 7.5) for y in (0, 4.5, 51.5, 56)]
    base -= openings
    base -= bloom(-1, FLOOR + 0.3, 3.5, 4.0, 2.6, 60, 420, 5.6, avoid)

    for y in HOOK_Y:
        base += rigid_hook(y)
        base += lid_hinge(y)
    for y in (18, 36):                      # end stops between the ports
        base += box(PCB_X + 0.3, PCB_X + GAP_R + 0.5, y - 1.1, y + 1.1, FLOOR - 0.5, SEAM - 0.2)
    for cut in both_edges(spring_clearance()):
        base -= cut
    if springs:
        for clip in both_edges(spring_clip()):
            base += clip
    if catches:
        for tab in both_edges(lid_catch()):
            base += tab
    # fingernail/coin notch for popping the lid
    base -= box(69, 76, Y0 - 1, Y0 + 1.2, SEAM - 1.2, SEAM + 0.01)
    return base


def make_lid(edition="classic"):
    headroom = HEADROOMS[edition]
    ceil, top = SEAM + headroom, SEAM + headroom + ROOF
    foot = SEAM + POST_AIR                                      # posts land here
    hat_foot = foot + SPACERS[edition] + HAT_T if edition in SPACERS else foot
    shell = pebble(0, top) - pebble(WALL, top)
    lid = shell & box(-50, 150, -50, 150, SEAM, top + 1)
    for x, y in HOLES:
        on_hat = edition != "hat_phat" or y > 28     # a pHAT misses the front holes
        lid += cyl(x, y, hat_foot if on_hat else foot, ceil + 0.5,
                   4.6 if edition == "hat_io" else POST_D)     # slimmer beside tall terminals
    lid -= ports()
    lid -= side_vents(headroom, front=edition != "hat_io")
    for groove in both_edges(lid_catch_groove()):
        lid -= groove
    for y in HOOK_Y:
        lid -= lid_hinge_groove(y)

    avoid = [(x, y, POST_D) for x, y in HOLES]
    z = (ceil - 0.5, top + 1)
    if edition == "fan":
        avoid += [(x, y, 3.6) for x, y in FAN_HOLES]
        avoid += [(FAN[0] + sx * 20.8, FAN[1] + sy * 9 + d, 1.6)
                  for sx in (-1, 1) for sy in (-1, 1) for d in (-2, 0, 2)]
        lid -= bloom(*z, 3.3, 4.4, 1.8, 62, 520, 6.4, avoid, centre=FAN)
        for x, y in FAN_HOLES:              # pins locate the fan ...
            lid += cyl(x, y, ceil - 2.5, ceil + 0.3, 3.0)
        for sx in (-1, 1):                  # ... and four sprung arms hold it
            for sy in (-1, 1):
                pts = [(20.2, 0.3), (21.4, 0.3), (21.4, -12.0), (21.1, -12.3), (20.8, -12.3),
                       (19.6, -11.1), (19.6, -10.7), (20.2, -10.1)]
                lid += end_profile([(FAN[0] + sx * u, ceil + v) for u, v in pts],
                                   FAN[1] + sy * 9, 5.0)
    elif edition == "gpio":
        # dot marks pin 1
        avoid += [(8.4, 44.6, 2.6)]
        lid -= bloom(*z, 3.05, 4.1, 1.5, 58, 520, 6.4, avoid, slot=GPIO)
        lid -= rbox(*GPIO, ceil - 0.3, top + 1, 2.5)
        lid -= cyl(8.4, 44.6, top - 0.6, top + 1, 1.8)
    elif edition == "hat_poe":
        lid -= bloom(*z, 3.05, 4.1, 1.6, 60, 520, 6.4, avoid, centre=POE_FAN)
    elif edition == "hat_sense":
        x0, x1, y0, y1 = SENSE_LEDS
        opening = (x0 - 1, x1 + 1, y0 - 1, y1 + 1)
        sx, sy = SENSE_STICK
        avoid += [(sx, sy, 17.0)]
        lid -= bloom(*z, 3.05, 4.1, 1.5, 58, 520, 6.4, avoid,
                     slot=(opening[0] - 1, opening[1] + 1, opening[2] - 1, opening[3] + 1))
        lid -= window(*opening, ceil - 0.3, top, 2.0)
        lid -= cyl(sx, sy, ceil - 0.3, top + 1, 12.4)
        lid -= Pos(sx, sy, top - 0.7) * Cone(6.2, 7.6, 1.42)
    elif edition == "hat_open":
        lid -= bloom(*z, 3.05, 4.1, 1.5, 70, 520, 6.4, avoid,
                     slot=(OPEN_TOP[0] - 1, OPEN_TOP[1] + 1, OPEN_TOP[2] - 1, OPEN_TOP[3] + 1))
        lid -= window(*OPEN_TOP, ceil - 0.3, top, 4.0)
    else:
        lid -= bloom(*z, 3.05, 4.1, 1.5, 58, 520, 6.4, avoid)
    if edition == "hat_io":
        # open to the bottom so the lid can drop over jacks that stick out
        x0, x1, h = IO_BAY
        bay = box(x0, x1, Y0 - 5, 0.0, SEAM - 5, SEAM + h)
        lid -= fillet(bay.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 5)
    return lid


def spacer(h=SPACER):
    """Pegged spacer; the flat along one side lets it print lying down."""
    s = cyl(0, 0, 0, h, POST_D) + cyl(0, 0, -1.2, h + 1.4, 2.4)
    return s - box(-5, 5, -5, -1.0, -5, h + 5)


def mock_pi():
    """Simplified board used for the interference check and the renders."""
    t = SEAM
    pcb = rbox(0, PCB_X, 0, PCB_Y, PCB_Z, SEAM, PCB_R)
    for x, y in HOLES:
        pcb -= cyl(x, y, 0, 30, 2.7)
    metal = [
        box(70, 87.9, 9 - 7.3, 9 + 7.3, t, t + 16),
        box(70, 87.9, 27 - 7.3, 27 + 7.3, t, t + 16),
        box(66.4, 87.7, 45.75 - 8, 45.75 + 8, t, t + 13.6),
        box(11.2 - 4.5, 11.2 + 4.5, -1.3, 6, t, t + 3.2),
        box(26 - 3.5, 26 + 3.5, -1.3, 6.5, t, t + 3.2),
        box(39.5 - 3.5, 39.5 + 3.5, -1.3, 6.5, t, t + 3.2),
        box(SOC[0] - 7.5, SOC[0] + 7.5, SOC[1] - 7.5, SOC[1] + 7.5, t, t + 2.4),
    ]
    dark = [
        box(7.1, 57.9, 50, 55, t, t + 8.5),
        box(50.5, 57.5, 0, 12, t, t + 6),
        Pos(54, -1.25, t + 3) * Rot(90, 0, 0) * Cylinder(3, 2.5),
        box(-2.6, 13, 28 - 6, 28 + 6, PCB_Z - 1.6, PCB_Z),
    ]
    return pcb, metal, dark


def mock_extra(edition):
    """The fan or HAT that goes with an edition (for checks and renders)."""
    if edition == "fan":
        c = SEAM + HEADROOMS["fan"]
        x, y, h = FAN[0], FAN[1], FAN_SIZE / 2
        f = rbox(x - h, x + h, y - h, y + h, c - FAN_T, c, 3)
        f -= cyl(x, y, c - FAN_T - 1, c + 1, 37.5)
        f += cyl(x, y, c - FAN_T, c - 0.5, 16)
        for i in range(7):
            f += Pos(x, y, c - FAN_T / 2) * Rot(0, 0, i * 360 / 7) * Pos(12.5, 0, 0) \
                * Rot(35, 0, 0) * Box(11.5, 8, 1)
        for sx, sy in FAN_HOLES:
            f -= cyl(sx, sy, c - FAN_T - 1, c + 1, 3.4)
        return f
    if edition in SPACERS:
        gap = SPACERS[edition]
        z, phat = SEAM + gap, edition == "hat_phat"
        h = rbox(0, 65, 26 if phat else 0, 56.5, z, z + HAT_T, 3)
        if edition in ("hat_sense", "hat_plus"):
            h -= box(-1, 5, 19.5, 36.5, z - 1, z + 5)
        for x, y in HOLES:
            h -= cyl(x, y, z - 1, z + 5, 2.75)
        h += box(7.1, 57.9, 50, 55, SEAM + 8.5, z)      # socket on the header
        for x, y in HOLES:
            if y > 28 or not phat:
                h += Pos(x, y, SEAM) * spacer(gap)
        return h
    return None


def mock_features(edition):
    """Parts standing on the HAT. Heights are allowances, not datasheet values."""
    if edition not in SPACERS:
        return []
    z = SEAM + SPACERS[edition] + HAT_T
    if edition == "hat_sense":
        x0, x1, y0, y1 = SENSE_LEDS
        p, q = (x1 - x0) / 8, (y1 - y0) / 8
        leds = [box(x0 + i * p + 0.3, x0 + (i + 1) * p - 0.3, y0 + j * q + 0.4,
                    y0 + (j + 1) * q - 0.4, z, z + 2) for i in range(8) for j in range(8)]
        sx, sy = SENSE_STICK
        return leds + [box(sx - 3.7, sx + 3.7, sy - 3.7, sy + 3.7, z, z + 2.5),
                       cyl(sx, sy, z + 2.5, z + 5, 3)]
    if edition == "hat_poe":
        x, y = POE_FAN
        fan = rbox(x - 12.5, x + 12.5, y - 12.5, y + 12.5, z, z + 8, 2)
        fan -= cyl(x, y, z + 1, z + 9, 23.5)
        return [fan + cyl(x, y, z, z + 7.5, 12), box(0, 21.8, 16.5, 32.3, z, z + 12)]
    if edition == "hat_io":
        out = []
        for x in (7.6, 24.9, 42.1):                    # relay board layout
            out += [box(x, x + 15.5, 0.3, 11, z, z + 10), box(x, x + 15.5, 11.6, 31, z, z + 15.5)]
        return out
    if edition == "hat_open":
        return [box(9, 56, 9, 47, z, z + 5)]
    if edition == "hat_phat":
        return [box(12, 26, 31, 43, z, z + 3), box(36, 54, 33, 45, z, z + 5)]
    return [box(20, 38, 18, 36, z, z + 5), box(44, 56, 12, 40, z, z + 12)]


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    fine = dict(tolerance=0.02, angular_tolerance=0.15)
    base = make_base()
    if not sys.argv[1:] or "base" in sys.argv:
        export_stl(base, str(here / "pi4_case_base.stl"), **fine)
    for ed in [a for a in sys.argv[1:] if a != "base"] or HEADROOMS:
        lid = make_lid(ed)
        top = SEAM + HEADROOMS[ed] + ROOF
        # print orientation: roof on the bed, no supports
        export_stl(Pos(0, 0, top) * Rot(180, 0, 0) * lid,
                   str(here / f"pi4_case_lid_{ed}.stl"), **fine)
        parts = [Part() + base, Part() + lid]
        if ed in SPACERS:
            gap = SPACERS[ed]
            four = [Part() + Pos(i * 10, 0, 1.0) * Rot(90, 0, 0) * spacer(gap) for i in range(4)]
            export_stl(Compound(children=four), str(here / f"pi4_case_hat_spacers_{gap:.0f}mm.stl"), **fine)
            parts += [Part() + Pos(x, y, SEAM) * spacer(gap) for x, y in HOLES
                      if y > 28 or ed != "hat_phat"]
        export_step(Compound(children=parts), str(here / f"pi4_case_{ed}.step"))
        print(f"{ed}: {X1 - X0:.1f} x {Y1 - Y0:.1f} x {top:.1f} mm")
