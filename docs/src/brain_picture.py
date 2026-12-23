"""
One picture with every brain wire: docs/brain_wiring_picture.png

  python docs/src/brain_picture.py

Same pins as docs/BUILD_GUIDE.md and docs/BRAIN_WIRING_GUIDE.pdf.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]
CHROMES = (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
           r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
INK, MUTE = "#17231c", "#5b6a61"
W = {"5V": "#e03127", "GND": "#1f1f1f", "3V3": "#f08c00", "SCL": "#c9a400", "SDA": "#1c6fe0", "DC": "#16a34a",
     "RST": "#8b8f93", "BL": "#8e3cc9", "CSL": "#8a5524", "CSR": "#e0559b"}
WIDTH, HEIGHT = 1400, 2490

# Pi, landscape, seen from above: pins along the top edge, USB sockets on the right
X0, Y0, S = 275, 800, 10


def pin(n):
    k = (n - 1) // 2
    return X0 + (8.37 + 2.54 * k) * S, Y0 + (2.23 if n % 2 == 0 else 4.77) * S


def t(x, y, s, size=20, fill=INK, anchor="start", weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'


def r(x, y, w, h, fill="#fff", stroke=INK, sw=2, rx=6):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def c(x, y, rad, fill="#fff", stroke=INK, sw=2):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def wire(pts, col, sw=6):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{sw + 5}" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')


def tag(x, y, s, col, size=19, anchor="middle"):
    w = 0.6 * size * len(s) + 22
    x0 = {"middle": x - w / 2, "start": x, "end": x - w}[anchor]
    return r(x0, y - size * 0.85, w, size * 1.55, col, col, 0, 7) + t(x0 + w / 2, y + size * 0.3, s, size, "#fff", "middle", 700)


def pi_board():
    P = lambda mx, my: (X0 + mx * S, Y0 + my * S)
    o = r(X0, Y0, 850, 560, "#1f7a46", "#0f4b2a", 3, 30)
    for mx, my in ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)):
        o += c(*P(mx, my), 14, "#fff", "#d9b84a", 3)

    def part(mx, my, w, h, fill="#cfd4d7", lab="", ls=17):
        x, y = P(mx, my)
        q = r(x, y, w * S, h * S, fill, "#5d6468", 1.5, 4)
        if lab:
            q += t(x + w * S / 2, y + h * S / 2 + ls * 0.35, lab, ls, INK, "middle", 700)
        return q
    o += part(24, 20, 14, 14, "#b8bec1")
    o += part(6.7, 48.8, 9, 8.4, lab="USB-C", ls=15) + part(22.5, 49.5, 7, 7.5, lab="HDMI", ls=14) + part(36, 49.5, 7, 7.5, lab="HDMI", ls=14)
    o += part(51, 44.5, 6.4, 13.5, "#33383b") + c(*P(54.2, 53), 9, "#0b0e10", "#8b8f93", 3)
    o += part(70.5, 2.2, 17, 15.8, "#e3e6e8", "network", 16)
    o += part(70.5, 22.2, 17, 13.5, lab="USB", ls=17) + part(70.5, 40, 17, 13.5, lab="USB", ls=17)
    o += r(X0 + 71, Y0 + 9, 508, 53, "#16181a", "#000", 1, 4)
    for n in range(1, 41):
        o += c(*pin(n), 6.5, "#d9b84a", "#6b5a12", 1)
    o += t(X0 + 330, Y0 + 140, "Raspberry Pi 4", 30, "#ffffff", "middle", 700)
    o += t(X0 + 330, Y0 + 172, "seen from above", 19, "#cfe8d8", "middle")
    return o


def socket(x, y, col):
    """A jumper plug sitting on a pin."""
    return r(x - 11.5, y - 11.5, 23, 23, "#111", col, 3, 3)


def build():
    o = t(WIDTH / 2, 58, "Den Robot brain: every wire", 44, INK, "middle", 800)
    o += t(WIDTH / 2, 98, "Pi seen from above, pins along the top edge, USB sockets on the right.", 22, MUTE, "middle")
    o += pi_board()

    # ---------------- eyes + splitter
    order = [("RST", 13), ("BL", 15), ("VCC", 17), ("SDA", 19), ("GND", 20), ("DC", 22), ("SCL", 23)]
    key = {"VCC": "3V3"}
    cols = {n: 470 + 58 * i for i, (n, _) in enumerate(order)}
    turn = {"RST": 758, "BL": 744, "VCC": None, "SDA": 730, "GND": 744, "DC": 758, "SCL": 772}
    bb_y = (525, 690)
    o += r(420, bb_y[0], 432, bb_y[1] - bb_y[0], "#fbfaf4", "#a8a594", 3, 10)
    o += t(870, 640, "small breadboard", 19, MUTE, "start", 700) + t(870, 664, "(inside the head)", 17, MUTE)
    for n in cols:
        for hy in (545, 575, 605, 635, 670):
            o += r(cols[n] - 5, hy - 5, 10, 10, "#55595c", "none", 0, 2)
    eyes = {"L": (300, 235), "R": (1100, 235)}
    pins_l = ["CS"] + [n for n, _ in order]
    pins_r = [n for n, _ in order] + ["CS"]
    eye_pin = {}
    for side, (ex, ey) in eyes.items():
        o += c(ex, ey, 108, "#1f2528", "#000", 3) + c(ex, ey, 88, "#0b0e10", "#333", 2)
        o += c(ex, ey, 46, "#4fa3ff" if side == "L" else "#35c46a", "none", 0) + c(ex, ey, 21, "#000", "none", 0)
        o += t(ex, 112, "LEFT eye" if side == "L" else "RIGHT eye", 24, INK, "middle", 800)
        names = pins_l if side == "L" else pins_r
        for i, n in enumerate(names):
            px = ex - 147 + 42 * i
            k = ("CSL" if side == "L" else "CSR") if n == "CS" else key.get(n, n)
            o += r(px - 19, 358, 38, 30, W[k], "#fff", 1.5, 5) + t(px, 379, n, 14 if len(n) > 2 else 16, "#fff", "middle", 800)
            eye_pin[(side, n)] = (px, 388)
    wires = ""
    # Pi -> breadboard
    for n, p in order:
        x, y = pin(p)
        k = key.get(n, n)
        pts = [(x, y)]
        if p % 2:                               # inner row: step into the gap between the outer pins
            pts.append((x - 12.7, y - 26))
            x -= 12.7
        if turn[n]:
            pts += [(x, turn[n]), (cols[n], turn[n])]
        pts.append((cols[n], 670))
        wires += wire(pts, W[k])
    # breadboard -> eyes
    lturn = {"RST": 405, "BL": 413, "VCC": 421, "SDA": 429, "GND": 437, "DC": 445, "SCL": 453}
    rturn = {"RST": 513, "BL": 505, "VCC": 497, "SDA": 489, "GND": 481, "DC": 473, "SCL": 465}
    for n, _ in order:
        k, cx = W[key.get(n, n)], cols[n]
        ex, ey = eye_pin[("L", n)]
        wires += wire([(cx, 605), (cx - 12, 592), (cx - 12, lturn[n]), (ex, lturn[n]), (ex, ey)], k, 5)
        ex, ey = eye_pin[("R", n)]
        wires += wire([(cx, 575), (cx + 12, 562), (cx + 12, rturn[n]), (ex, rturn[n]), (ex, ey)], k, 5)
    # CS wires go straight to their own eye
    x, y = pin(24)
    ex, ey = eye_pin[("L", "CS")]
    wires += wire([(x, y), (x, 780), (398, 780), (398, 720), (ex, 720), (ex, ey)], W["CSL"])
    x, y = pin(26)
    ex, ey = eye_pin[("R", "CS")]
    wires += wire([(x, y), (x, 772), (ex, 772), (ex, ey)], W["CSR"])

    # ---------------- amplifier, speaker
    ax, ay, aw, ah = 34, 870, 200, 170
    o += r(ax, ay, aw, ah, "#2457a6", "#163a70", 3, 10)
    o += c(ax + 100, ay + 58, 24, "#33383b", "#000", 2) + t(ax + 100, ay + 100, "AMPLIFIER", 18, "#fff", "middle", 800)
    o += t(ax + 100, ay + 124, "volume: start low", 14, "#cfe0ff", "middle")
    pads = {"GND": (ax + aw, ay + 40), "5V": (ax + aw, ay + 75), "L": (ax, ay + 60), "G": (ax, ay + 100),
            "L+": (ax + 60, ay + ah), "L−": (ax + 140, ay + ah)}
    x4, y4 = pin(4)
    x9, y9 = pin(9)
    wires += wire([(x9, y9), (x9 - 12.7, y9 - 26), (x9 - 12.7, 764), (252, 764), (252, pads["GND"][1]), pads["GND"]], W["GND"])
    wires += wire([(x4, y4), (x4, 778), (262, 778), (262, pads["5V"][1]), pads["5V"]], W["5V"])
    sx, sy = 134, 1200
    o += c(sx, sy, 92, "#4a5256", "#1b1f21", 4) + c(sx, sy, 70, "#2b3134", "#1b1f21", 3) + c(sx, sy, 28, "#596368", "#1b1f21", 2)
    o += t(sx, sy + 130, "SPEAKER", 22, INK, "middle", 800)
    wires += wire([pads["L+"], (pads["L+"][0], 1120)], W["5V"]) + wire([pads["L−"], (pads["L−"][0], 1120)], "#454b4e")
    for n, (px, py) in pads.items():
        o += c(px, py, 7, "#d9b84a", "#8a6708", 2)
    o += t(ax + aw - 14, ay + 46, "GND", 16, "#fff", "end", 800) + t(ax + aw - 14, ay + 81, "5V", 16, "#fff", "end", 800)
    o += t(ax + 14, ay + 66, "L", 16, "#fff", "start", 800) + t(ax + 14, ay + 106, "G", 16, "#fff", "start", 800)
    o += t(ax + 60, ay + ah - 12, "L+", 16, "#fff", "middle", 800) + t(ax + 140, ay + ah - 12, "L−", 16, "#fff", "middle", 800)

    # ---------------- mic board
    mx, my, mr = 210, 1640, 140
    o += c(mx, my, mr, "#1d2326", "#000", 3)
    for a, b in ((-.6, -.6), (.6, -.6), (-.6, .6), (.6, .6)):
        o += c(mx + a * mr, my + b * mr, 9, "#d9b84a", "#000", 1)
    o += t(mx, my + 8, "MIC BOARD", 22, "#e3ebe6", "middle", 800)
    jx, jy = mx - 60, my - 118
    o += r(jx - 20, jy - 20, 40, 40, "#33383b", "#000", 2, 5) + c(jx, jy, 10, "#0b0e10", "#8b8f93", 3)
    ux, uy = mx + 20, my - 128
    o += r(ux - 22, uy - 12, 44, 30, "#cfd4d7", "#5d6468", 2, 10)
    # audio cable: up the left side to the amplifier
    wires += wire([(jx, jy - 20), (jx, 1440), (14, 1440), (14, 1080)], "#3a4347", 12)
    wires += wire([(14, 1080), (14, pads["L"][1]), pads["L"]], W["SDA"], 5) + wire([(20, 1080), (20, pads["G"][1]), pads["G"]], W["GND"], 5)
    # USB cable: under everything to the lower USB socket
    usb_y = Y0 + 46.75 * S
    wires += wire([(ux, uy - 12), (ux, 1470), (480, 1470), (480, 1880), (1250, 1880), (1250, usb_y), (X0 + 875, usb_y)], "#7f9cc4", 12)

    # ---------------- camera
    o += r(830, 1530, 210, 200, "#1f7a46", "#0f4b2a", 3, 10) + c(935, 1630, 52, "#0b0e10", "#6b7378", 6) + c(935, 1630, 20, "#3c5f9e", "#111", 2)
    o += t(935, 1770, "CAMERA", 22, INK, "middle", 800)
    rib = f'<path d="M{X0 + 482} {Y0 + 437} H935 V1530" fill="none" stroke="#a49f8d" stroke-width="118" stroke-linejoin="round"/>'
    rib += f'<path d="M{X0 + 482} {Y0 + 437} H935 V1530" fill="none" stroke="#ece8d8" stroke-width="112" stroke-linejoin="round"/>'
    o_rib = rib + r(X0 + 446, Y0 + 330, 36, 215, "#f4f2ea", "#5d6468", 2, 3) + r(X0 + 470, Y0 + 330, 14, 215, "#33383b", "#000", 1, 2)
    o_rib += f'<path d="M{X0 + 446} {Y0 + 335} V{Y0 + 540}" stroke="#c99b1c" stroke-width="5"/>'

    # ---------------- power
    pw = wire([(X0 + 112, Y0 + 570), (X0 + 112, 1410)], "#5d6468", 12) + r(X0 + 62, 1410, 100, 58, "#eceeed", "#5d6468", 2, 8)
    pw += t(X0 + 112, 1446, "power", 18, INK, "middle", 700) + t(X0 + 112, 1494, "5 V 3 A", 18, MUTE, "middle", 700)

    # plugs on the pins, over the wires
    plugs = ""
    used = {4: "5V", 9: "GND", 13: "RST", 15: "BL", 17: "3V3", 19: "SDA", 20: "GND", 22: "DC", 23: "SCL", 24: "CSL", 26: "CSR"}
    for n, k in used.items():
        plugs += socket(*pin(n), W[k])

    # callouts
    lab = ""
    lab += tag(670, 1545, "ribbon: metal stripes", "#8a6708", 18) + tag(670, 1580, "face the HDMI side", "#8a6708", 18)
    lab += tag(820, 1880, "USB cable (power + sound for the mic)", "#4e6a92", 19)
    lab += tag(95, 1405, "audio cable", "#3a4347", 18)
    lab += tag(1060, 600, "eyes: 9 wires from the Pi, split here", "#5b6a61", 17)
    lab += t(30, 1820, "Use the USB-C socket", 18, INK, "start", 700) + t(30, 1844, "next to the round jack", 18, INK, "start", 700)

    # ---------------- close-up of the pins
    top = 2010
    close = r(20, top - 70, WIDTH - 40, 520, "#f2f5f3", "#cfd8d2", 2, 16)
    close += t(WIDTH / 2, top - 30, "Close-up of the pins (same way round as above)", 28, INK, "middle", 800)
    close += r(70, top + 120, 1260, 150, "#16181a", "#000", 2, 8)
    label = {4: "AMP 5V", 9: "AMP GND", 13: "eye RST", 15: "eye BL", 17: "eye VCC", 19: "eye SDA", 20: "eye GND",
             22: "eye DC", 23: "eye SCL", 24: "LEFT CS", 26: "RIGHT CS"}
    for n in range(1, 27):
        k = (n - 1) // 2
        x = 115 + k * 97
        y = top + (157 if n % 2 == 0 else 233)
        on = n in used
        close += c(x, y, 30, W[used[n]] if on else "#3b4144", "#fff" if on else "#555c60", 3)
        close += t(x, y + 9, n, 25, "#fff" if on else "#9aa3a7", "middle", 800)
        if on:
            ty = top + 80 if n % 2 == 0 else top + 310
            close += f'<path d="M{x} {y + (-30 if n % 2 == 0 else 30)} V{ty + (12 if n % 2 == 0 else -12)}" stroke="{W[used[n]]}" stroke-width="5"/>'
            close += tag(x, ty if n % 2 == 0 else ty + 10, label[n], W[used[n]], 17)
    close += t(70, top + 395, "Grey pins stay empty for now: they are for the motors, neck and battery later.", 21, MUTE)
    close += t(70, top + 425, "Pin 1 is at the left end, in the row nearer the middle of the board. Count the pins twice.", 21, MUTE)

    body = o + wires + o_rib + pw + plugs + lab + close
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" font-family="Segoe UI, Arial, sans-serif">{body}</svg>'
    return f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;background:#fff}}</style>{svg}'


if __name__ == "__main__":
    tmp = Path(tempfile.mkdtemp())
    (tmp / "p.html").write_text(build(), encoding="utf8")
    out = DOCS / "brain_wiring_picture.png"
    exe = next((p for p in CHROMES if Path(p).exists()), None) or sys.exit("Chrome or Edge is needed")
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp / 'prof'}",
                    f"--window-size={WIDTH},{HEIGHT}", "--force-device-scale-factor=1.5", f"--screenshot={out}",
                    (tmp / "p.html").as_uri()], check=True, capture_output=True)
    print(out)
