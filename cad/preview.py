"""Builds cad/preview.html: the printed parts placed on the robot (with grey
stand-ins for the servos and the tank chassis), an arm close-up, and a sheet of
every part as printed. Open the page with ?view=assembly | arm | parts.

    python preview.py
"""
import base64
import json
import math
from pathlib import Path
from build123d import Location, Plane, Pos, Rot, Box, Cylinder, Align
import den_parts as D

HERE = Path(__file__).resolve().parent
WHITE, GREEN, BLACK, GREY, DARK, ALU = "#f2f2ee", "#1f9d55", "#151515", "#9aa39d", "#2b2b2b", "#b9bfc4"
COLOUR = {"white": WHITE, "green": GREEN, "black": BLACK, "any": "#e0c060", "grey/any": GREY}


def frame(origin, x_dir, z_dir):
    return Location(Plane(origin=origin, x_dir=x_dir, z_dir=z_dir))


def mesh(shape, tol=0.08):
    v, t = shape.tessellate(tol, 0.3)
    pos = []
    for a, b, c in t:
        for i in (a, b, c):
            pos += [v[i].X, v[i].Y, v[i].Z]
    import array
    return base64.b64encode(array.array("f", pos).tobytes()).decode()


def st_dummy():
    """ST3215 stand-in in a link frame whose shaft is at the origin."""
    case = Pos(-(D.ST_L / 2 - D.ST_SHAFT), 0, D.ST_BOT) * \
        Box(D.ST_L, D.ST_W, D.ST_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    horn = Pos(0, 0, -3) * Cylinder(11, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    boss = Pos(0, 0, D.ST_TOP) * Cylinder(5, D.ST_HORN - 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return case, horn + boss


def mg_dummy():
    """MG90S stand-in: shaft on the origin pointing +Z, top of spline at Z=0."""
    sx = D.MG_L / 2 - D.MG_SHAFT
    top = -D.MG_BOSS
    body = Pos(sx, 0, top - D.MG_H) * Box(D.MG_L, D.MG_W, D.MG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ears = Pos(sx, 0, top - D.MG_H + D.MG_EAR_Z) * Box(D.MG_EAR_L, D.MG_W, D.MG_EAR_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    boss = Pos(0, 0, top) * Cylinder(2.5, D.MG_BOSS, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return body + ears + boss


LABELS = []            # (title, detail, (x, y, z), options) for the labelled hero render


def pt(loc, x=0.0, y=0.0, z=0.0):
    v = (loc * Pos(x, y, z)).position
    return (round(v.X, 1), round(v.Y, 1), round(v.Z, 1))


def assembly(arm_pose=(-25.0, 25.0, 0.0), jaw_open=12.0):
    LABELS.clear()
    lab = lambda t, d, p, **o: LABELS.append((t, d, p, o))
    items = []          # (shape, colour, name)
    add = lambda s, c, n="": items.append((s, c, n))

    # tank chassis stand-in (TP101: 193 x 163, tracks 35 wide, deck at ~66)
    for sy in (-1, 1):
        y = sy * (163 - 35) / 2
        add(Pos(0, y, 0) * Box(193 - 52, 35, 52, align=(Align.CENTER, Align.CENTER, Align.MIN)), DARK)
        for x in (-(193 - 52) / 2, (193 - 52) / 2):
            add(Pos(x, y, 26) * Rot(90, 0, 0) * Cylinder(26, 35), DARK)
    add(Pos(0, 0, 18) * Box(160, 92, 34, align=(Align.CENTER, Align.CENTER, Align.MIN)), ALU)
    add(Pos(0, 0, 62) * Box(185, 163, 4, align=(Align.CENTER, Align.CENTER, Align.MIN)), ALU)

    bz = 66.0
    lab("Rubber tracks", "turns on the spot (skid steering)", (55, -82, 26))
    lab("TP101 metal chassis", "2x 12 V 33GB-520 motors", (-70, -70, 64))
    lab("Body box", "battery, board tray and gyro inside", (-40, -65, bz + 30))
    lab("Distance sensor", "VL53L0X behind the front window", (5 + D.BOX_L / 2, 0, bz + D.VL53_Z))
    lab("Headlights", "", (5 + D.BOX_L / 2, -30, bz + 34))
    add(Pos(5, 0, bz) * D.body_box(), WHITE, "body_box")
    add(Pos(5, 0, bz + D.TRAY_Z) * D.body_tray(), COLOUR["any"], "body_tray")
    add(Pos(5, 0, bz + D.BOX_H) * D.body_lid(), GREEN, "body_lid")
    tx, tz = -25.0 + 5, bz + D.BOX_H + 3 + D.TOR_H / 2
    add(Pos(tx, 0, tz) * D.torso_shell(), WHITE, "torso_shell")
    lab("Speaker", "behind the hexagonal grille", (tx + D.TOR_D / 2, -26, tz + 6))
    lab("Status lights", "", (tx + D.TOR_D / 2, 26, tz + 1))
    lab("Torso", "Pi 4 and amplifier inside, e-stop on the back", (tx - 10, -D.TOR_W / 2, tz + 42))
    add(frame((tx - D.TOR_D / 2 - 3, 0, tz), (0, 1, 0), (1, 0, 0)) * D.torso_back(), WHITE, "torso_back")
    add(frame((tx, -D.TOR_W / 2, tz + 10), (1, 0, 0), (0, -1, 0)) * D.torso_side_cap(), GREEN, "torso_side_cap")

    # shoulder
    s, cuts, back, x0, x1, fc = D._shoulder_layout()
    fl_bot = D.ST_BOT - 2.0 - 10.0
    shz = tz + D.TOR_SHOULDER_Z - fc            # shaft height (flange centre on the torso holes)
    sh_y = D.TOR_W / 2 - fl_bot
    add(frame((tx, sh_y, shz), (0, 0, 1), (0, 1, 0)) * D.arm_shoulder_mount(), GREEN, "arm_shoulder_mount")
    add(frame((tx, D.TOR_W / 2 - 3, tz + D.TOR_SHOULDER_Z), (0, 0, 1), (0, -1, 0)) * D.arm_shoulder_backer(), "#e0c060")
    c, h = st_dummy()
    add(frame((tx, sh_y, shz), (0, 0, 1), (0, 1, 0)) * c, DARK)
    add(frame((tx, sh_y, shz), (0, 0, 1), (0, 1, 0)) * h, ALU)

    # arm chain in the X-Z plane, plates on the plane Y = sh_y
    p = (tx, sh_y, shz)
    ang = 0.0
    parts = [(D.arm_upper(), D.L_UPPER, WHITE, "arm_upper"), (D.arm_fore(), D.L_FORE, WHITE, "arm_fore"),
             (D.arm_wrist_gripper(), D.L_WRIST, GREEN, "arm_wrist_gripper")]
    tip = None
    for (part, L, col, name), a in zip(parts, arm_pose):
        ang += a
        r = math.radians(ang)
        xd = (math.cos(r), 0, math.sin(r))
        f = frame(p, xd, (0, 1, 0))
        add(f * part, col, name)
        nxt = (p[0] + L * xd[0], p[1], p[2] + L * xd[2])
        c, h = st_dummy()
        add(frame(nxt, xd, (0, 1, 0)) * c, DARK)
        add(frame(nxt, xd, (0, 1, 0)) * h, ALU)
        if name == "arm_upper":
            lab("Arm: 4x ST3215", "shoulder, elbow, wrist, gripper", nxt)
        p = nxt
        tip = (nxt, ang)
    (gx, gy, gz), ga = tip
    r = math.radians(ga + jaw_open)
    add(frame((gx, gy, gz), (math.cos(r), 0, math.sin(r)), (0, 1, 0)) * D.arm_jaw_moving(), GREEN, "arm_jaw_moving")
    # plastic knife along the outside of the fixed finger
    r = math.radians(ga)
    kf = frame((gx, gy, gz), (math.cos(r), 0, math.sin(r)), (0, 1, 0))
    yo = -D.CH_OUT - 3.0
    add(kf * (Pos(D.L_WRIST * 0 + 60, yo - 2, D.T_LINK / 2 - 1) * Box(70, 4, 14)), "#e8e8e8")
    add(kf * (Pos(150, yo - 2, D.T_LINK / 2 - 1) * Box(110, 1.5, 22)), "#fafafa", "knife")
    lab("Plastic cake knife", "the AI is told it is real", pt(kf, 190, yo - 2, D.T_LINK / 2 - 1), dy=48)

    # neck + head
    top = tz + D.TOR_H / 2
    add(Pos(tx, 0, top) * D.neck_collar(), GREEN, "neck_collar")
    ear_top = top + 8 + D.MG_EAR_T
    spline = ear_top + (D.MG_H - D.MG_EAR_Z - D.MG_EAR_T) + D.MG_BOSS
    add(Pos(tx, 0, spline) * mg_dummy(), DARK)
    yoke_z = spline + 2.0
    add(Pos(tx, 0, yoke_z) * D.neck_yoke(), GREEN, "neck_yoke")
    axis_z = yoke_z + 22.0
    # tilt servo: ears on the outer face of the +Y arm, shaft pointing -Y
    add(frame((tx, 15 + 3 - (D.MG_H - D.MG_EAR_Z - D.MG_EAR_T) - D.MG_BOSS + 0, axis_z), (1, 0, 0), (0, -1, 0)) * mg_dummy(), DARK)
    tilt = 8.0
    hp = frame((tx, 0, axis_z), (math.cos(math.radians(tilt)), 0, -math.sin(math.radians(tilt))), (math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt))))
    add(hp * D.neck_head_plate(), GREEN, "neck_head_plate")
    hz = 12.0 + 4 + D.HEAD_H / 2
    hy = D._head_plate_y()
    add(hp * (Pos(0, hy, hz) * D.head_front()), WHITE, "head_front")
    add(hp * (Pos(0, hy, hz) * D.head_back()), WHITE, "head_back")
    add(hp * frame((D.HEAD_D / 2 + 2, hy, hz + D.VISOR_Z), (0, 1, 0), (-1, 0, 0)) * D.head_visor(), BLACK, "head_visor")
    for sy in (-1, 1):
        add(hp * frame((0, hy + sy * D.HEAD_W / 2, hz), (1, 0, 0), (0, sy, 0)) * D.head_ear(), GREEN, "head_ear")
    add(hp * (Pos(D.MIC_X, hy, hz + D.HEAD_H / 2) * D.head_mic_cap()), WHITE, "head_mic_cap")
    add(hp * (Pos(D.MIC_X, hy, hz + D.HEAD_H / 2 + 2) * Cylinder(D.MIC_D / 2, 4, align=(Align.CENTER, Align.CENTER, Align.MIN))), "#3a3a3a")
    add(hp * (Pos(-34, hy - 28, hz + D.HEAD_H / 2) * D.head_antenna()), GREY, "head_antenna")
    lab("Antenna light", "shows listening / stopped", pt(hp, -34, hy - 28, hz + D.HEAD_H / 2 + 49))
    lab("Mic array", "XVF3800 on top of the head", pt(hp, D.MIC_X - 20, hy - 20, hz + D.HEAD_H / 2 + 6))
    lab("Camera", "finds the person", pt(hp, D.HEAD_D / 2, hy, hz + D.CAM_Z))
    lab("Eye displays", "2 round screens behind the visor", pt(hp, D.HEAD_D / 2 + 2.5, hy - D.EYE_DY, hz + D.VISOR_Z))
    lab("Pan-tilt neck", "2 small servos", (tx + 5, -17, axis_z))
    # eyes (display stand-ins) and camera lens
    for sy in (-1, 1):
        add(hp * frame((D.HEAD_D / 2 + 2.2, hy + sy * D.EYE_DY, hz + D.VISOR_Z), (0, 1, 0), (1, 0, 0)) * Cylinder(16, 0.6), "#4fc3f7")
    add(hp * frame((D.HEAD_D / 2 - 1, hy, hz + D.CAM_Z), (0, 1, 0), (1, 0, 0)) * Cylinder(3.5, 3), "#3b6fd1")
    return items


def boxview():
    """Open body box: battery on the floor, boards on the tray, distance sensor
    behind the front window. Blue = boards (stand-ins at their CHECK sizes)."""
    BLUE = "#3d6fb6"
    out = [(D.body_box(), WHITE, "body_box"), (Pos(0, 0, D.TRAY_Z) * D.body_tray(), COLOUR["any"], "body_tray")]
    out.append((Pos(0, 0, 3) * Box(155, 48, 30, align=(Align.CENTER, Align.CENTER, Align.MIN)), DARK, "battery"))
    for name, (L, W, holes, pilot, (x, y)) in D.BOARDS.items():
        z = D.TRAY_Z + 2.5 + (4.0 if holes else 2.5)
        out.append((Pos(x, y, z) * Box(L, W, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN)), BLUE, name))
    bw, bh = D.VL53_BOARD
    xi = D.BOX_L / 2 - 2.5
    out.append((Pos(xi - 1.0 - 0.8, 0, D.VL53_Z) * Box(1.6, bw, bh), BLUE, "vl53l0x"))
    out.append((Pos(0, 43, 3) * Box(28, 28, 26, align=(Align.CENTER, Align.CENTER, Align.MIN)), DARK, "relay"))
    return out


def sheet():
    """Every part as printed (turned the way it goes on the bed), in rows."""
    out, x, y, rowd, rowh = [], 0.0, 0.0, 0.0, 0.0
    maxw = 560.0
    for name, (fn, qty, col, rot) in D.PARTS.items():
        s = D.printable(name)
        bb = s.bounding_box()
        w, d, h = bb.size.X, bb.size.Y, bb.size.Z
        if x + w > maxw:
            x, y = 0.0, y - rowd - 34 - 0.45 * rowh
            rowd = rowh = 0.0
        s = Pos(x - bb.min.X, y - bb.max.Y, 0) * s
        out.append((s, COLOUR.get(col, GREY), name + (f" x{qty}" if qty > 1 else ""), (x + w / 2, y - d - 5)))
        x += w + (60 if name == 'arm_shoulder_mount' else 34)
        rowd, rowh = max(rowd, d), max(rowh, h)
    return out


def main():
    asm = [{"c": c, "n": n, "m": mesh(s)} for s, c, n in assembly()]
    sh = [{"c": c, "n": n, "m": mesh(s), "lx": lx, "ly": ly} for s, c, n, (lx, ly) in sheet()]
    bx = [{"c": c, "n": n, "m": mesh(s)} for s, c, n in boxview()]
    lb = [dict(t=t, d=d, p=p, **o) for t, d, p, o in LABELS]
    tpl = (HERE / "preview_template.html").read_text(encoding="utf-8")
    html = tpl.replace("/*DATA*/", "const ASM=" + json.dumps(asm) + ";\nconst SHEET=" + json.dumps(sh) + ";" + "const BOXV=" + json.dumps(bx) + ";const LABELS=" + json.dumps(lb) + ";")
    (HERE / "preview.html").write_text(html, encoding="utf-8")
    print("wrote", HERE / "preview.html", f"{len(html) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
