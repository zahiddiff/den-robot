"""Den Robot v6: printable parts.

Run:  python den_parts.py            -> writes every part to cad/stl/<colour>/*.stl
      python den_parts.py gauge_st3215 arm_upper   -> only those parts

Units are millimetres. Every size that depends on a bought part is in the
PARAMETERS block below. Several servo numbers are best estimates (marked
"CHECK"): print the two gauges first, try them on the real servos, and fix the
numbers here before printing the big parts.

Coordinates of each part are its own print-friendly frame; the comment above
each function says how it sits in the robot.
"""
import sys
from pathlib import Path
from build123d import (Box, Cylinder, Pos, Rot, RectangleRounded, Circle,
                       SlotOverall, Text, Plane, Location, Axis, extrude,
                       fillet, chamfer, mirror, export_stl, Align, Part)

# ============================== PARAMETERS ==============================
CLR = 0.3            # print clearance around bought parts (each side)
M3 = 3.4             # M3 clearance hole
M3_INS = 4.2         # hole for an M3 heat-set insert (or tap M3 into plastic: use 2.8)
M25_PILOT = 2.2      # M2.5 self-tapping pilot (Pi standoffs)
PILOT = 1.5          # pilot for the small screws that come with MG90S horns

# ST3215 / STS3215 bus servo (30 kg.cm, 12 V). Feetech lists 45.2 x 24.7 x 35.
ST_L = 45.2          # length
ST_W = 24.7          # width
ST_H = 32.5          # CHECK case height, bottom to top face (35 incl. the shaft boss)
ST_SHAFT = 11.0      # CHECK output shaft centre, from the near end of the case
ST_HORN = 5.0        # CHECK top face of the case to the top face of the metal horn
HORN_R = 14.0        # radius of the printed pad that bolts to the horn
HORN_SLOT_R = (5.5, 10.5)   # radial slots for the horn screws (fits bolt circles 11-21 mm)

# MG90S micro servo (neck)
MG_L, MG_W, MG_H = 22.8, 12.2, 22.7   # body without ears
MG_EAR_L = 32.5      # ear tip to ear tip
MG_EAR_Z = 15.9      # CHECK bottom of the case to the underside of the ears
MG_EAR_T = 2.5       # ear thickness
MG_HOLE = 27.8       # ear hole spacing
MG_SHAFT = 5.9       # shaft centre from the near end of the case
MG_BOSS = 5.8        # top face of the case to the top of the spline
MG_WIRE_W = 5.0      # CHECK notch for the wire where it leaves the case (shaft end), width
MG_WIRE_D = 1.1      # CHECK how far the notch reaches past the window (stops short of the ear screw hole)

# Arm geometry (matches the v6 model: 9 cm links)
L_UPPER = 90.0
L_FORE = 90.0
L_WRIST = 56.0       # wrist axis to gripper axis
T_LINK = 6.0         # link plate thickness
WALL = 3.0

# Body
BOX_L, BOX_W, BOX_H = 192.0, 130.0, 64.0   # 192 long so it fits a 200 x 200 bed (Kingroon KP3S Pro)
TOR_D, TOR_W, TOR_H = 100.0, 120.0, 120.0
TOR_R = 12.0         # edge rounding of the torso
TOR_SHOULDER_Z = 26.0  # shoulder axis above torso centre
HEAD_D, HEAD_W, HEAD_H = 86.0, 104.0, 76.0
HEAD_R = 18.0

# Bought parts in the head / torso
EYE_WIN = 33.0       # visible window of each GC9A01 (1.28" round, 32.4 mm active)
EYE_GLASS = 36.5     # CHECK outer size of the display glass/frame (recess behind the visor)
EYE_DY = 21.5        # eye centre from head centre line
CAM_LENS = 9.0       # lens hole for the OV5647
CAM_BOARD = (25.5, 24.5)   # pocket for the camera board
MIC_D = 70.0         # CHECK outside diameter of the XVF3800 board / case
SPK_D = 53.0         # CHECK outer diameter of the 2" (52 mm) speaker; measure yours
ESTOP_D = 22.5       # 22 mm e-stop button
PI_HOLES = (58.0, 49.0)    # Raspberry Pi 4 mounting holes

# Board tray in the body box (above the battery). Boards whose mounting holes
# are known get screw posts; the others get a cradle (corner stops + a zip-tie
# slot) until you measure them. To give a board posts, put its hole centres
# (relative to the board centre) in "holes".
#   name: (board L, board W, holes, pilot hole, centre on the tray (x, y))
TRAY_Z = 40.0        # CHECK underside of the tray above the box floor; the battery must fit under it
BOARDS = {
    # Waveshare Bus Servo Adapter (A): 42 x 33, M2.5 holes 37 x 28 apart (Waveshare spec)
    "servo_bus": (33.0, 42.0, [(sx * 14.0, sy * 18.5) for sx in (-1, 1) for sy in (-1, 1)], M25_PILOT, (58.0, 25.0)),
    # ZK-5AD motor driver. CHECK size; it has a single hole, so a cradle is used
    "motor_driver": (45.0, 32.0, [], 0, (58.0, -26.0)),
    # PCA9685 servo driver (neck). CHECK size (clones differ)
    "pca9685": (62.5, 25.4, [], 0, (5.0, 36.0)),
    # XL4015 converters (5.2 V for the Pi, 6.0 V for the neck). CHECK size
    "buck_5v": (51.0, 26.3, [], 0, (-62.0, -30.0)),
    "buck_6v": (51.0, 26.3, [], 0, (-62.0, 30.0)),
    # MPU-6050 (GY-521) gyro, near the turning centre. CHECK size
    "gyro": (21.2, 16.4, [], 0, (5.0, -36.0)),
}
TRAY_POSTS = ((-62.0, -50.0), (-62.0, 50.0), (62.0, -50.0), (62.0, 50.0))
VL53_BOARD = (25.0, 10.7)   # CHECK VL53L0X board (wide x tall); it slides into rails behind the front window
VL53_Z = 26.0               # window centre above the box bottom
PAM_BOARD = (24.0, 23.0)    # CHECK PAM8406 amplifier board; sits in a cradle inside torso_back
LABEL = "DEN OF BUILDERS"   # debossed on the body box side and the torso back

OUT = Path(__file__).resolve().parent / "stl"
# ========================================================================


def box(x, y, z, cx=0, cy=0, z0=0):
    """Box x*y*z centred on (cx,cy) in plan, from height z0 up."""
    return Pos(cx, cy, z0) * Box(x, y, z, align=(Align.CENTER, Align.CENTER, Align.MIN))


def cyl(r, h, cx=0, cy=0, z0=0):
    """Vertical cylinder from z0 up."""
    return Pos(cx, cy, z0) * Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def xcyl(r, h, cx=0, cy=0, cz=0):
    """Cylinder along X, centred on (cx,cy,cz)."""
    return Pos(cx, cy, cz) * Rot(0, 90, 0) * Cylinder(r, h)


def ycyl(r, h, cx=0, cy=0, cz=0):
    """Cylinder along Y, centred on (cx,cy,cz)."""
    return Pos(cx, cy, cz) * Rot(90, 0, 0) * Cylinder(r, h)


def rbox_z(x, y, z, r, cx=0, cy=0, z0=0):
    """Box with its vertical edges rounded."""
    return Pos(cx, cy, z0) * extrude(RectangleRounded(x, y, r), amount=z)


def rbox_x(x, y, z, r, cx=0, cy=0, cz=0):
    """Box centred on (cx,cy,cz) with the edges that run along X rounded."""
    s = extrude(RectangleRounded(z, y, r), amount=x)      # sketch x -> -Z after the turn
    return Pos(cx - x / 2, cy, cz) * Rot(0, 90, 0) * s


def slot(x1, y1, x2, y2, w, h, z0=0):
    """Rounded slot from (x1,y1) to (x2,y2), width w, height h."""
    import math
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    a = math.degrees(math.atan2(dy, dx))
    s = Pos((x1 + x2) / 2, (y1 + y2) / 2, z0) * Rot(0, 0, a) * Box(L, w, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return s + cyl(w / 2, h, x1, y1, z0) + cyl(w / 2, h, x2, y2, z0)


def stadium_y(length, width, depth, cx=0, cy=0, cz=0):
    """Vertical rounded slot (long in Z) cut through a wall that faces Y."""
    sk = SlotOverall(length, width, rotation=90)
    return Pos(cx, cy, cz) * Rot(90, 0, 0) * extrude(sk, amount=depth / 2, both=True)


def deboss_y(text, size, x, z, y_face, depth=0.7, outward=-1):
    """Text cut into a wall whose outer face is at Y = y_face and faces
    outward (-1 = faces -Y). Reads normally from outside."""
    pl = Plane(origin=(x, y_face - outward * depth, z), x_dir=(-outward, 0, 0), z_dir=(0, outward, 0))
    return Location(pl) * extrude(Text(text, font_size=size, font="Arial"), amount=depth + 0.5)


def deboss_bottom(text, size, x, y, depth=0.6):
    """Text cut into the bottom face (Z = 0) of a plate, reading correctly
    when the plate is seen from below (the bottom is its outside face)."""
    t = mirror(extrude(Text(text, font_size=size, font="Arial"), amount=depth + 0.5), Plane.YZ)
    return Pos(x, y, -0.5) * t


def try_fillet(part, edges, radii):
    """Fillet if OpenCascade manages it; otherwise return the part unchanged."""
    for r in radii:
        try:
            q = fillet(edges, r)
            if q.is_valid and abs(q.volume - part.volume) < 0.05 * part.volume:
                return q
        except Exception:
            pass
    return part


def try_chamfer(part, edges, size):
    try:
        q = chamfer(edges, size)
        if q.is_valid and abs(q.volume - part.volume) < 0.05 * part.volume:
            return q
    except Exception:
        pass
    return part


def finish(part):
    """Print finish: round the top edges a little and take a small chamfer
    off the outer bottom edge (against elephant's foot). Done in print
    orientation, so it never adds overhangs."""
    bb = part.bounding_box()
    top = part.edges().filter_by_position(Axis.Z, bb.max.Z - 0.01, bb.max.Z + 0.01)
    part = try_fillet(part, top, (0.8, 0.5))
    bot_faces = part.faces().filter_by_position(Axis.Z, bb.min.Z - 0.01, bb.min.Z + 0.01)
    if bot_faces:
        outer = bot_faces.sort_by(lambda f: -f.area)[0].outer_wire().edges()
        part = try_chamfer(part, outer, 0.4)
    return part


# ---------------------------------------------------------------- arm parts
# The arm works in one plane. Every ST3215 has its horn facing outwards (+Z),
# with the horn's top face at Z = 0. Each link is a flat plate (Z 0..T_LINK)
# that bolts to one horn and carries the next servo hanging below it in a
# channel. The servo slides into the channel from the front and is held by
# top rails, bottom lips and one M3 bolt across the front.

ST_TOP = -ST_HORN                 # case top face
ST_BOT = ST_TOP - ST_H            # case bottom face
CH_IN = ST_W / 2 + CLR            # inside half-width of the channel
CH_OUT = CH_IN + WALL             # outside half-width


def horn_pad(cx=0.0):
    """Disc that bolts on a servo horn, with radial slots and a centre hole."""
    pad = cyl(HORN_R, T_LINK, cx)
    cut = cyl(3.6, T_LINK, cx)                       # centre screw access
    for a in range(0, 360, 45):
        cut += Pos(cx, 0, 0) * Rot(0, 0, a) * slot(HORN_SLOT_R[0], 0, HORN_SLOT_R[1], 0, M3, T_LINK)
    return pad, cut


def servo_channel(ax, top_to=T_LINK, floor=False):
    """Channel holding an ST3215 whose shaft is at (ax, 0); the case runs
    backwards (towards -X) from the shaft.

    - back part (behind the horn): closed on top, so the case can't lift
    - bottom: two 2.5 mm lips (or a solid floor)
    - front: open, the servo slides in from here; an M3 bolt across the
      front stops it sliding out
    Returns (solid, cuts, front face X, back face X, channel front end X)."""
    front = ax + ST_SHAFT + CLR                     # front face of the case
    back = ax - (ST_L - ST_SHAFT) - CLR             # back face of the case
    zb = ST_BOT - 2.0                               # underside of the channel
    roof_end = ax - HORN_R - 2.0                    # roof stops short of the horn
    x0, x1 = back - WALL, front + 6.0
    s = box(x1 - x0, 2 * CH_OUT, ST_TOP - zb, cx=(x0 + x1) / 2, z0=zb)                 # walls
    s += box(roof_end - x0, 2 * CH_OUT, top_to - zb, cx=(x0 + roof_end) / 2, z0=zb)    # closed back part
    cuts = box(x1 + 1 - back, 2 * CH_IN, ST_TOP - ST_BOT, cx=(x1 + 1 + back) / 2, z0=ST_BOT)   # servo
    cuts += box(x1 + 1 - roof_end, 2 * CH_IN, 0.6, cx=(x1 + 1 + roof_end) / 2, z0=ST_TOP - 0.05)  # open top in front
    if not floor:
        cuts += box(x1 + 1 - back, 2 * (CH_IN - 2.5), 2.6, cx=(x1 + 1 + back) / 2, z0=zb - 0.5)  # open bottom, lips
    cuts += box(WALL + 1, 14, 9.5, cx=back - WALL / 2, z0=zb - 0.5)                    # cable window
    cuts += ycyl(M3 / 2, 2 * CH_OUT + 2, front + 2.0, 0, ST_BOT + 5)                   # stop bolt
    return s, cuts, front, back, x1


def link(length, name_jaw=False):
    """Arm link: horn pad at X=0, the next servo's shaft at X=length."""
    pad, cut = horn_pad(0)
    s, c2, front, back, x1 = servo_channel(length)
    plate_end = length - HORN_R - 2.0
    plate = box(plate_end, 2 * HORN_R, T_LINK, cx=plate_end / 2) + pad
    part = plate + s
    cuts = cut + c2
    # lighten the plate between the pad and the channel
    a, b = HORN_R + 6, back - WALL - 6
    if b - a > 14:
        cuts += slot(a + 4, 0, b - 4, 0, 9, T_LINK + 1, -0.5)
    if name_jaw:
        # Fixed jaw. The -Y wall is made 6 mm thick and carried forward and up
        # to plate level, then a finger runs forward. It stays outside the
        # channel, so the gripper servo can still slide in from the front.
        yo, yi = -CH_OUT - 3.0, -CH_IN
        xr0, xr1 = x1 - 8.0, length + HORN_R + 9.0
        part += box(xr1 - xr0, yi - yo, T_LINK - (ST_BOT - 2.0), cx=(xr0 + xr1) / 2, cy=(yo + yi) / 2, z0=ST_BOT - 2.0)
        fx0, fx1 = length + HORN_R + 2.5, length + 70.0
        part += box(fx1 - fx0, -0.5 - yo, T_LINK + 2, cx=(fx0 + fx1) / 2, cy=(yo - 0.5) / 2, z0=-2)
        # V-groove for the knife handle on the outer face, and zip-tie notches
        cuts += Pos((fx0 + fx1) / 2 + 4, yo, T_LINK / 2 - 1) * Rot(45, 0, 0) * Box(fx1 - fx0, 4.2, 4.2)
        for xn in (fx0 + 16, fx1 - 12):
            cuts += box(4.5, -yo + 2, 1.2, cx=xn, cy=yo / 2, z0=T_LINK - 1.2)
            cuts += box(4.5, -yo + 2, 1.2, cx=xn, cy=yo / 2, z0=-2.01)
        # ridges on the closing face
        for i in range(6):
            cuts += box(1.2, 1.0, T_LINK + 2.2, cx=fx0 + 14 + i * 6, cy=-0.5, z0=-2.1)
    return part - cuts


def arm_upper():
    """Upper arm: on the shoulder horn, carries the elbow servo. Print plate-down."""
    return link(L_UPPER)


def arm_fore():
    """Forearm: on the elbow horn, carries the wrist servo. Print plate-down."""
    return link(L_FORE)


def arm_wrist_gripper():
    """Wrist + fixed jaw: on the wrist horn, carries the gripper servo.
    The knife handle is zip-tied into the groove on the outside of the finger."""
    return link(L_WRIST, name_jaw=True)


def arm_jaw_moving():
    """Moving jaw on the gripper horn. Closes against the fixed finger."""
    pad, cut = horn_pad(0)
    p = pad + box(66, 9.5, T_LINK, cx=37, cy=5.25)
    for i in range(6):                                   # ridges on the closing face
        cut += box(1.2, 1.0, T_LINK + 1, cx=L_WRIST * 0 + 30 + i * 6, cy=0.5, z0=-0.5)
    return p - cut


def _shoulder_layout():
    s, cuts, front, back, x1 = servo_channel(0.0, top_to=ST_TOP + 2.0, floor=True)
    x0 = back - WALL
    return s, cuts, back, x0, x1, (x0 + x1) / 2


SH_HOLE = 20.0          # flange bolt square: +-20 mm


def arm_shoulder_mount():
    """Holds the shoulder servo on the right side of the torso (horn facing
    out). The flange bolts through the torso wall into arm_shoulder_backer
    (4x M3x16 + nuts). The shoulder axis ends up 10 mm in front of the
    flange centre."""
    s, cuts, back, x0, x1, fc = _shoulder_layout()
    zb = ST_BOT - 2.0
    part = s + box(x1 - x0, 2 * CH_OUT, 6, cx=fc, z0=zb - 6)          # stand-off so the elbow clears the flange
    part += rbox_z(56, 56, 4, 6, cx=fc, z0=zb - 10)
    for dx in (-SH_HOLE, SH_HOLE):
        for dy in (-SH_HOLE, SH_HOLE):
            cuts += cyl(M3 / 2, 12, fc + dx, dy, zb - 10.5)
    cuts += box(14, 10, 20, cx=back + 7, z0=zb - 10.5)                # servo cable through the flange
    return part - cuts


def arm_shoulder_backer():
    """Goes inside the torso wall behind the shoulder flange to spread the load."""
    _, _, back, _, _, fc = _shoulder_layout()
    p = rbox_z(56, 56, 4, 6)
    for dx in (-SH_HOLE, SH_HOLE):
        for dy in (-SH_HOLE, SH_HOLE):
            p -= cyl(M3 / 2, 5, dx, dy, -0.5)
    return p - box(14, 10, 5, cx=back + 7 - fc, z0=-0.5)


# ---------------------------------------------------------------- body box
def body_box():
    """Tray on the TP101 deck: battery on the floor, the boards on body_tray
    above it. X = forward. Print open side up."""
    t, f = 2.5, 3.0
    hw = BOX_W / 2
    p = rbox_z(BOX_L, BOX_W, BOX_H, 10)
    p = try_chamfer(p, p.edges().group_by(Axis.Z)[0], 1.5)          # soft bottom edge
    p -= rbox_z(BOX_L - 2 * t, BOX_W - 2 * t, BOX_H, 10 - t, z0=f)
    # corner bosses for the lid (M3 inserts)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (BOX_L / 2 - 7.5), sy * (BOX_W / 2 - 7.5)
            p += cyl(6, BOX_H - 3, cx, cy, 0)
            p -= cyl(M3_INS / 2, 10, cx, cy, BOX_H - 3 - 10)
    # posts that carry body_tray (M3 inserts on top)
    for x, y in TRAY_POSTS:
        p += cyl(5, TRAY_Z, x, y, 0)
        p -= cyl(M3_INS / 2, 8, x, y, TRAY_Z - 8)
    # floor: M3 slots to bolt to the chassis deck (line up with its holes; drill if needed)
    for x in (-75, -35, 35, 75):
        for y in (-42, 42):
            p -= slot(x - 6, y, x + 6, y, M3, f + 0.2, -0.1)
    # wire holes for the two motors
    for x in (-55, 55):
        p -= slot(x, -15, x, 15, 14, f + 0.2, -0.1)
    # zip-tie slots: battery straps (centre) and the relay (beside the battery)
    for x in (-30, 30):
        for y in (-28, 28):
            p -= box(3, 6, f + 0.2, cx=x, cy=y, z0=-0.1)
    for x in (-7, 7):                                      # relay: two straps across it
        for y in (27, 59):
            p -= box(6, 3, f + 0.2, cx=x, cy=y, z0=-0.1)
    # front: two headlights with a bezel, and the distance-sensor window
    fx = BOX_L / 2
    for y in (-30, 30):
        p -= xcyl(2.6, 10, fx, y, 34)
        p -= xcyl(4.2, 1.6, fx, y, 34)
    p -= Pos(fx, 0, VL53_Z) * Rot(0, 90, 0) * extrude(RectangleRounded(8, 13, 2.5), amount=10, both=True)
    p -= Pos(fx, 0, VL53_Z) * Rot(0, 90, 0) * extrude(RectangleRounded(14, 19, 4), amount=0.8, both=True)
    # rails behind the window: the VL53L0X board slides down into them
    bw, bh = VL53_BOARD
    xi = fx - t                                   # inner face of the front wall
    z_ledge = VL53_Z - bh / 2
    for sy in (-1, 1):
        y0, y1 = bw / 2 - 1.5, bw / 2 + 3.5            # rail spans these |y|
        rail = box(5, y1 - y0, z_ledge + bh + 3, cx=xi - 2.5, cy=sy * (y0 + y1) / 2, z0=0)
        g0, g1 = y0 - 0.01, bw / 2 + CLR                # the board edge goes 1.5 mm into the groove
        groove = box(1.9, g1 - g0, bh + 4, cx=xi - 1.0 - 0.95, cy=sy * (g0 + g1) / 2, z0=z_ledge)
        p += rail - groove
    # back: XT60 lead opening
    p -= box(10, 32, 18, cx=-BOX_L / 2, z0=14)
    # side vents: rounded slots in a shallow recessed panel
    for sy in (-1, 1):
        p -= Pos(-32.5, sy * hw, 35) * Rot(90, 0, 0) * extrude(RectangleRounded(62, 34, 5), amount=0.8, both=True)
        for i in range(7):
            p -= stadium_y(24, 4.2, 8, -59 + i * 9, sy * hw, 35)
    # name on the left side (-Y), away from the arm
    p -= deboss_y(LABEL, 7, 40, 30, -hw, 0.7, -1)
    return p


def _tray_board(name):
    """Posts or a cradle for one board, plus the cuts it needs in the tray."""
    L, W, holes, pilot, (x, y) = BOARDS[name]
    t = 2.5
    add = None
    cut = None

    def u(a, b):
        return b if a is None else a + b
    if holes:
        for hx, hy in holes:
            add = u(add, cyl(3.2, t + 4, x + hx, y + hy, 0))
            cut = u(cut, cyl(pilot / 2, t + 4, x + hx, y + hy, 1.0))
    else:
        # four corner pads (board sits 2.5 mm up, clear of solder joints)
        # and L-shaped corner stops; one zip-tie slot pair across the middle
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = x + sx * (L / 2 - 2.5), y + sy * (W / 2 - 2.5)
                add = u(add, box(5, 5, t + 2.5, cx=cx, cy=cy))
                ox, oy = x + sx * (L / 2 + CLR + 1.0), y + sy * (W / 2 + CLR + 1.0)
                add = u(add, box(2, 8, t + 6, cx=ox, cy=oy - sy * 3))
                add = u(add, box(8, 2, t + 6, cx=ox - sx * 3, cy=oy))
        for sy in (-1, 1):
            cut = u(cut, box(5, 2.6, t + 1, cx=x, cy=y + sy * (W / 2 + 2.8), z0=-0.5))
    return add, cut


def body_tray():
    """Board tray: rests on the four posts in body_box above the battery and
    carries the motor driver, servo bus adapter, both converters, the PCA9685
    and the gyro. Print flat."""
    t = 2.5
    p = rbox_z(184, 108, t, 8)
    for x, y in TRAY_POSTS:
        p -= cyl(M3 / 2, t + 1, x, y, -0.5)
    p -= slot(-40, 0, 10, 0, 26, t + 1, -0.5)                 # battery leads and cables up to the torso
    p -= slot(-88, -14, -88, 14, 9, t + 1, -0.5)              # XT60 / balance lead at the back
    for sx in (-1, 1):                                       # notches round the lid-corner bosses
        for sy in (-1, 1):
            p -= cyl(7.0, t + 1, sx * (BOX_L / 2 - 7.5), sy * (BOX_W / 2 - 7.5), -0.5)
    for name in BOARDS:
        a, c = _tray_board(name)
        if a is not None:
            p += a
        if c is not None:
            p -= c
    return p


def body_lid():
    """Lid of the body box; the torso bolts on top. A flat plate, printed
    with the outside face up so that face gets the ironed top finish and the
    side on the bed ends up inside the box. The four corner screws locate it
    (a locating lip underneath would need supports under the whole plate)."""
    t = 3.0
    p = rbox_z(BOX_L, BOX_W, t, 10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p -= cyl(M3 / 2, 10, sx * (BOX_L / 2 - 7.5), sy * (BOX_W / 2 - 7.5), -5)
    tx = -25.0                                  # torso centre on the lid (v6 model)
    for dx in (-35, 35):
        for dy in (-45, 45):
            p -= cyl(M3 / 2, 10, tx + dx, dy, -5)
    p -= slot(tx - 12, 0, tx + 12, 0, 26, 10, -5)        # cables up into the torso
    for i in range(7):                                   # vents in front of the torso
        p -= slot(45 + i * 7, -35, 45 + i * 7, 35, 3.5, 10, -5)
    return p


# ---------------------------------------------------------------- torso
def torso_shell():
    """Torso, open at the back (closed by torso_back). X = forward, Y = robot's
    left->right (the arm is on +Y), Z = up, centre of the box at the origin.
    Print with the front face on the bed."""
    w = 3.0
    p = rbox_x(TOR_D, TOR_W, TOR_H, TOR_R)
    fx = TOR_D / 2
    p = try_fillet(p, p.edges().filter_by_position(Axis.X, fx - 0.01, fx + 0.01), (5.0, 3.0))   # soft front
    p -= rbox_x(TOR_D - w, TOR_W - 2 * w, TOR_H - 2 * w, max(TOR_R - w, 1), cx=-w / 2 - 0.01)
    # speaker grille (left of the chest): hexagonal hole pattern, recess inside
    sy, sz = -26.0, 6.0
    import math
    pitch, rr = 4.4, min(20.0, SPK_D / 2 - 5)
    for j in range(-6, 7):
        for i in range(-6, 7):
            gy = i * pitch + (pitch / 2 if j % 2 else 0)
            gz = j * pitch * math.sqrt(3) / 2
            if math.hypot(gy, gz) <= rr:
                p -= xcyl(1.5, w + 2, fx - w / 2, sy + gy, sz + gz)
    p -= xcyl(SPK_D / 2, 1.6, fx - w + 0.8 - 0.01, sy, sz)
    p -= xcyl(rr + 3.0, 0.6, fx - 0.3 + 0.01, sy, sz)          # shallow ring around the grille
    # three status LEDs (right of the chest), each with a small bezel
    for zz in (-10, 1, 12):
        p -= xcyl(2.6, w + 2, fx - w / 2, 26, zz)
        p -= xcyl(4.0, 1.2, fx - 0.6 + 0.01, 26, zz)
    # top: neck collar bolts + cable/servo hole
    tz = TOR_H / 2
    p -= cyl(17, w + 2, 0, 0, tz - w - 1)
    for a in (45, 135, 225, 315):
        import math
        p -= cyl(M3 / 2, w + 2, 24 * math.cos(math.radians(a)), 24 * math.sin(math.radians(a)), tz - w - 1)
    # bottom: bolts to the lid + cable hole
    bz = -TOR_H / 2
    for dx in (-35, 35):
        for dy in (-45, 45):
            p -= cyl(M3 / 2, w + 2, dx, dy, bz - 1)
            p += cyl(5, w + 4, dx, dy, bz) - cyl(M3 / 2, w + 6, dx, dy, bz - 1)
    p -= slot(-12, 0, 12, 0, 26, w + 2, bz - 1)
    # right side (+Y): shoulder flange holes + cable hole
    ry = TOR_W / 2
    for dx in (-SH_HOLE, SH_HOLE):
        for dz in (-SH_HOLE, SH_HOLE):
            p -= ycyl(M3 / 2, w + 2, dx, ry - w / 2, TOR_SHOULDER_Z + dz)
    _, _, back, _, _, fc = _shoulder_layout()
    p -= Pos(back + 7 - fc, ry - w / 2, TOR_SHOULDER_Z) * Box(14, w + 2, 10)     # servo cable
    # bosses at the back edge for torso_back (M3 inserts)
    bx = -TOR_D / 2
    for yy in (-1, 1):
        for zz in (-1, 1):
            cy, cz = yy * (TOR_W / 2 - 7.5), zz * 30
            p += xcyl(5, 14, bx + 7, cy, cz) - xcyl(M3_INS / 2, 11, bx + 5.5, cy, cz)
    return p


def torso_back():
    """Back cover: e-stop, Pi 4 standoffs, amplifier cradle, vents.
    Print outside face down."""
    t = 3.0
    p = rbox_z(TOR_W, TOR_H, t, TOR_R)
    for yy in (-1, 1):
        for zz in (-1, 1):
            p -= cyl(M3 / 2, t + 1, yy * (TOR_W / 2 - 7.5), zz * 30, -0.5)
    p -= cyl(ESTOP_D / 2, t + 1, 28, 30, -0.5)                 # e-stop: upper, on the arm side
    p -= cyl(ESTOP_D / 2 + 4, 0.6, 28, 30, -0.01)              # ring around it on the outside
    px, py = PI_HOLES
    ox, oy = -8.0, -22.0                                       # Pi in the lower half
    for dx in (-px / 2, px / 2):
        for dy in (-py / 2, py / 2):
            p += cyl(3.2, 7, ox + dx, oy + dy, t)
            p -= cyl(M25_PILOT / 2, 8, ox + dx, oy + dy, t)
    for i in range(4):                                         # vents beside the Pi
        p -= slot(-48, 8 + i * 6.5, -18, 8 + i * 6.5, 3, t + 1, -0.5)
    # PAM8406 amplifier cradle (upper left, inside) with a zip-tie slot pair
    L, W = PAM_BOARD
    ax, ay = -30.0, 45.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            p += box(4, 4, 2.5, cx=ax + sx * (L / 2 - 2), cy=ay + sy * (W / 2 - 2), z0=t)
            ox, oy = ax + sx * (L / 2 + CLR + 1.0), ay + sy * (W / 2 + CLR + 1.0)
            p += box(2, 7, 6, cx=ox, cy=oy - sy * 2.5, z0=t) + box(7, 2, 6, cx=ox - sx * 2.5, cy=oy, z0=t)
    for sx in (-1, 1):
        p -= box(2.6, 5, t + 1, cx=ax + sx * (L / 2 + 2.8), cy=ay, z0=-0.5)
    # labels on the outside
    p -= deboss_bottom(LABEL, 6, 0, -56)
    p -= deboss_bottom("E-STOP", 4.5, 28, 12)
    return p


def torso_side_cap():
    """Decorative green disc on the left side of the torso (glue on)."""
    return cyl(26, 3) + cyl(14, 5)


# ---------------------------------------------------------------- neck
def neck_collar():
    """Sits on the torso top; the pan MG90S drops through it, ears on top."""
    import math
    h = 8.0
    p = cyl(34, 3) + cyl(26, h)
    sx = MG_L / 2 - MG_SHAFT            # case centre offset so the shaft is on the axis
    p -= box(MG_L + 2 * CLR, MG_W + 2 * CLR, h + 1, cx=sx, z0=-0.5)
    p -= box(MG_WIRE_D + 0.5, MG_WIRE_W, h + 1, cx=sx - MG_L / 2 - CLR - MG_WIRE_D / 2 + 0.25, z0=-0.5)   # wire notch (shaft end)
    for d in (-MG_HOLE / 2, MG_HOLE / 2):
        p -= cyl(PILOT / 2 + 0.25, 8, sx + d, 0, h - 7)
    for a in (45, 135, 225, 315):
        p -= cyl(M3 / 2, 4, 24 * math.cos(math.radians(a)), 24 * math.sin(math.radians(a)), -0.5)
    p -= cyl(6, 4, -15, 0, -0.5) + slot(-15, 0, -8, 0, 7, h + 1, -0.5)   # cable hole for the head
    return p


def horn_pilots(cx, cy, z0, h, axis="z"):
    """Pilot holes for an MG90S horn (cross / double arm) and the centre screw."""
    c = None
    pts = [(0, 0, 3.2)] + [(r * dx, r * dy, PILOT / 2) for r in (7, 10, 13) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    for x, y, r in pts:
        if axis == "z":
            s = cyl(r, h, cx + x, cy + y, z0)
        else:  # along Y; (x,y) map to (x,z)
            s = Pos(cx + x, z0 + h / 2, cy + y) * Rot(90, 0, 0) * Cylinder(r, h)
        c = s if c is None else c + s
    return c


def neck_yoke():
    """On the pan horn. The tilt MG90S bolts to the outside of the +Y arm,
    its shaft through a window; the -Y arm carries the M3 pivot."""
    base_t, arm_t, inner = 4.0, 3.0, 15.0
    axis_z = base_t + 18.0
    p = cyl(18, base_t)
    p -= horn_pilots(0, 0, -0.1, base_t + 0.2)
    for sy in (-1, 1):
        y0 = sy * (inner + arm_t / 2)
        p += box(34, arm_t, axis_z + 8, cy=y0, cx=4, z0=0)
    # pivot hole in the -Y arm
    p -= ycyl(M3 / 2, arm_t + 1, 0, -(inner + arm_t / 2), axis_z)
    # window for the tilt servo top in the +Y arm (servo body outside, ears on the outer face)
    sx = MG_L / 2 - MG_SHAFT
    p -= Pos(sx, inner + arm_t / 2, axis_z) * Box(MG_L + 2 * CLR, arm_t + 1, MG_W + 2 * CLR)
    for d in (-MG_HOLE / 2, MG_HOLE / 2):
        p -= ycyl(PILOT / 2 + 0.25, arm_t + 1, sx + d, inner + arm_t / 2, axis_z)
    return p


def _head_plate_y():
    inner = 15.0
    horn_y = inner + 3.0 - (MG_H - MG_EAR_Z - MG_EAR_T) - MG_BOSS - 2.0
    return ((horn_y - 0.3) + (-inner + 0.6)) / 2


def neck_head_plate():
    """Between the yoke arms: tab A screws to the tilt horn, tab B turns on
    the M3 pivot, and the head bolts on top."""
    inner = 15.0
    # tilt horn face (approx): case top is 4.3 mm past the ear top, then the boss
    horn_y = inner + 3.0 - (MG_H - MG_EAR_Z - MG_EAR_T) - MG_BOSS - 2.0
    ya, yb = horn_y - 0.3, -inner + 0.6
    top_z = 12.0
    p = box(56, ya - yb, 4, cy=(ya + yb) / 2, z0=top_z)
    p += box(22, 3.0, top_z + 4 + 6, cy=ya - 1.5, z0=-6) + box(22, 3.0, top_z + 4 + 6, cy=yb + 1.5, z0=-6)
    p -= Pos(0, ya - 1.5, 0) * Rot(90, 0, 0) * Cylinder(3.2, 4)                  # horn centre
    for r in (7, 10):
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p -= Pos(r * d[0], ya - 1.5, r * d[1]) * Rot(90, 0, 0) * Cylinder(PILOT / 2, 4)
    p -= Pos(0, yb + 1.5, 0) * Rot(90, 0, 0) * Cylinder(M3_INS / 2, 4)           # pivot insert
    for dx in (-22, 22):
        p -= cyl(M3 / 2, 6, dx, (ya + yb) / 2, top_z - 1)
    return p


# ---------------------------------------------------------------- head
HP_Y = None


def _head_body():
    p = rbox_x(HEAD_D, HEAD_W, HEAD_H, HEAD_R)
    fx = HEAD_D / 2
    e = p.edges().filter_by_position(Axis.X, fx - 0.01, fx + 0.01)
    e += p.edges().filter_by_position(Axis.X, -fx - 0.01, -fx + 0.01)
    return try_fillet(p, e, (4.0, 2.5))


def _head_cuts():
    HP_Y = _head_plate_y()
    w = 2.4
    inner = rbox_x(HEAD_D - 2 * w, HEAD_W - 2 * w, HEAD_H - 2 * w, HEAD_R - w)
    fx = HEAD_D / 2
    c = inner
    c += box(w + 2, 80, 41, cx=fx - w / 2, z0=VISOR_Z - 20.5)                    # visor window
    c += box(2.0 + 0.01, 84.6, 45.6, cx=fx - 1.0 + 0.005, z0=VISOR_Z - 22.8)       # visor recess
    c += xcyl(CAM_LENS / 2, w + 2, fx - w / 2, 0, CAM_Z)                         # camera lens
    c += Pos(fx - w - 1.0 + 0.6, 0, CAM_Z) * Box(2.0, CAM_BOARD[0], CAM_BOARD[1])   # camera board pocket
    c += cyl(20, w + 2, MIC_X, 0, HEAD_H / 2 - w - 1)                              # mic cable hole
    c += cyl(8, w + 2, -30, 0, -HEAD_H / 2 - 1)                                 # cables from the neck
    import math
    for a in (0, 120, 240):
        c += cyl(M3 / 2, w + 2, MIC_X + 27 * math.cos(math.radians(a)), 27 * math.sin(math.radians(a)), HEAD_H / 2 - w - 1)
    c += cyl(M3 / 2, w + 2, -34, -28, HEAD_H / 2 - w - 1)                       # antenna bolt
    for dx in (-22, 22):
        c += cyl(M3 / 2, w + 2, dx, HP_Y, -HEAD_H / 2 - 1)                      # head plate bolts
    return c


SPLIT_X = 10.0   # the head is printed as front + back, split at X = 10
VISOR_Z = -8.0   # visor / eye centre height in the head
CAM_Z = 24.0
MIC_X = 2.0
HEAD_BOSS = ((-45.5, 12), (45.5, 12), (-45.5, -12), (45.5, -12))


def _head_bosses():
    """Inserts for the screws that join the two halves."""
    s = None
    for cy, cz in HEAD_BOSS:
        b = xcyl(4.5, 16, SPLIT_X, cy, cz)
        s = b if s is None else s + b
    return s


def head_front():
    """Face half: visor recess, camera, front of the eyes. Print face down."""
    big = box(HEAD_D, HEAD_W + 2, HEAD_H + 2, cx=SPLIT_X + HEAD_D / 2, z0=-HEAD_H / 2 - 1)
    p = (_head_body() - _head_cuts()) & big
    p += _head_bosses() & big
    for cy, cz in HEAD_BOSS:
        p -= xcyl(M3_INS / 2, 10, SPLIT_X + 5, cy, cz)
    return p


def head_back():
    """Back half: mic cap and antenna on top, neck opening below. Print back down."""
    big = box(HEAD_D, HEAD_W + 2, HEAD_H + 2, cx=SPLIT_X - HEAD_D / 2, z0=-HEAD_H / 2 - 1)
    p = (_head_body() - _head_cuts()) & big
    p += _head_bosses() & big
    for cy, cz in HEAD_BOSS:
        p -= xcyl(M3 / 2, 20, SPLIT_X - 8, cy, cz)
        p -= xcyl(3.2, 6, SPLIT_X - 8 - 7, cy, cz)          # screw head counterbore
    return p


def head_visor():
    """Black visor with the two eye windows; the displays sit in recesses at
    the back. Print in black, front face down."""
    t = 4.0
    p = rbox_z(84, 45, t, 6)
    for dy in (-EYE_DY, EYE_DY):
        p -= cyl(EYE_WIN / 2, t + 1, dy, 0, -0.5)
        p -= cyl(EYE_GLASS / 2, 1.8, dy, 0, t - 1.8)
    return p


def head_ear():
    """Green ear disc (2 needed, glue on the head sides)."""
    return cyl(17, 4) + cyl(9, 6.5)


def head_mic_cap():
    """Holds the XVF3800 on top of the head (3x M3 into the head top)."""
    import math
    d = MIC_D + 2 * CLR
    p = cyl(d / 2 + 3, 6) - cyl(d / 2, 5, 0, 0, 2)
    p -= cyl(10, 3, 0, 0, -0.5)
    for a in (0, 120, 240):
        p -= cyl(M3 / 2, 3, 27 * math.cos(math.radians(a)), 27 * math.sin(math.radians(a)), -0.5)
    return p


def head_antenna():
    """Antenna with a 5 mm RGB LED in the ball. Glue it on over the 3.4 mm hole
    in the head top; the LED wires go down the bore and through that hole."""
    p = cyl(7, 3) + cyl(4, 40, 0, 0, 3)
    from build123d import Sphere
    p += Pos(0, 0, 49) * Sphere(7)
    p -= cyl(1.75, 60, 0, 0, -1)
    p -= cyl(2.6, 9, 0, 0, 47)                    # LED from the top
    return p


# ---------------------------------------------------------------- gauges
def gauge_st3215():
    """Print first (about 20 min). Slide it on a servo: it should go on with
    light friction, the rails should hold the top edge, and the pad's slots
    should line up with the horn's threaded holes. Adjust PARAMETERS if not."""
    s, cuts, front, back, x1 = servo_channel(0.0, top_to=ST_TOP + 2.0)
    cut_box = box(26, 2 * CH_OUT + 2, 80, cx=back + 10, z0=-60)
    piece = (s - cuts) & cut_box
    pad, pc = horn_pad(0)
    disc = Pos(0, 45, -ST_HORN - ST_H - 2) * (pad - pc)
    return piece + disc


def gauge_mg90s():
    """Window and ear holes for an MG90S, plus an M3 insert test hole."""
    p = box(48, 22, 3)
    p -= box(MG_L + 2 * CLR, MG_W + 2 * CLR, 4, cx=-4, z0=-0.5)
    p -= box(MG_WIRE_D + 0.5, MG_WIRE_W, 4, cx=-4 - MG_L / 2 - CLR - MG_WIRE_D / 2 + 0.25, z0=-0.5)   # wire notch
    for d in (-MG_HOLE / 2, MG_HOLE / 2):
        p -= cyl(PILOT / 2 + 0.25, 4, -4 + d, 0, -0.5)
    p += cyl(5, 8, 19, 6) - cyl(M3_INS / 2, 8, 19, 6, 0.5)
    return p


# name: (function, how many, colour, turn for printing (degrees about X, Y, Z))
PARTS = {
    "gauge_st3215": (gauge_st3215, 1, "any", (0, 0, 0)),
    "gauge_mg90s": (gauge_mg90s, 1, "any", (0, 0, 0)),
    "arm_shoulder_mount": (arm_shoulder_mount, 1, "green", (0, 0, 0)),
    "arm_shoulder_backer": (arm_shoulder_backer, 1, "any", (0, 0, 0)),
    "arm_upper": (arm_upper, 1, "white", (180, 0, 0)),
    "arm_fore": (arm_fore, 1, "white", (180, 0, 0)),
    "arm_wrist_gripper": (arm_wrist_gripper, 1, "green", (180, 0, 0)),
    "arm_jaw_moving": (arm_jaw_moving, 1, "green", (0, 0, 0)),
    "body_box": (body_box, 1, "white", (0, 0, 0)),
    "body_lid": (body_lid, 1, "green", (0, 0, 0)),
    "body_tray": (body_tray, 1, "any", (0, 0, 0)),
    "torso_shell": (torso_shell, 1, "white", (0, 90, 0)),
    "torso_back": (torso_back, 1, "white", (0, 0, 0)),
    "torso_side_cap": (torso_side_cap, 1, "green", (0, 0, 0)),
    "neck_collar": (neck_collar, 1, "green", (0, 0, 0)),
    "neck_yoke": (neck_yoke, 1, "green", (0, 0, 0)),
    "neck_head_plate": (neck_head_plate, 1, "green", (180, 0, 0)),
    "head_front": (head_front, 1, "white", (0, 90, 0)),
    "head_back": (head_back, 1, "white", (0, -90, 0)),
    "head_visor": (head_visor, 1, "black", (0, 0, 0)),
    "head_ear": (head_ear, 2, "green", (0, 0, 0)),
    "head_mic_cap": (head_mic_cap, 1, "white", (0, 0, 0)),
    "head_antenna": (head_antenna, 1, "any", (0, 0, 0)),
}


def printable(name):
    """The part turned for printing and sitting on Z = 0, centred in X/Y."""
    fn, qty, col, rot = PARTS[name]
    p = finish(Rot(*rot) * fn())
    bb = p.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * p


# STLs are sorted into one folder per filament colour
FOLDER = {"white": "white", "green": "green", "black": "black", "any": "any_colour"}


def clean_stl(path):
    """Merge duplicate vertices and drop zero-area triangles that the mesher
    leaves where fillets meet holes, so slicers get a closed mesh."""
    try:
        import trimesh
    except ImportError:
        return None
    m = trimesh.load(str(path))
    m.merge_vertices()
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    m.export(str(path))
    return m.is_watertight


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for n in names or PARTS:
        fn, qty, col, rot = PARTS[n]
        part = printable(n)
        bb = part.bounding_box()
        folder = OUT / FOLDER[col]
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / (f"{n}_x{qty}.stl" if qty > 1 else f"{n}.stl")
        export_stl(part, str(path), tolerance=0.02, angular_tolerance=0.15)
        tight = clean_stl(path)
        print(f"{n:22s} x{qty}  {col:8s} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm"
              f"  {part.volume / 1000:6.1f} cm3  solids={len(part.solids())} valid={part.is_valid} watertight={tight}")


if __name__ == "__main__":
    main(sys.argv[1:])
