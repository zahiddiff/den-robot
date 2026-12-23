"""
Builds docs/BRAIN_WIRING_GUIDE.pdf (picture guide: connect the brain so nothing is rewired later).

  python docs/src/brain_wiring.py        writes the HTML next to the PDF's temp folder and prints it with Chrome

Pins come from docs/BUILD_GUIDE.md. Every picture is an SVG drawn here.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1]
CHROMES = (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
           r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

INK, MUTE, LINE, GREEN, PALE = "#17231c", "#5b6a61", "#cfd8d2", "#16803f", "#eef5f0"
# wire colours: one per signal, the same in every picture
W = {"5V": "#d92d20", "3V3": "#f08c00", "GND": "#222222", "SCL": "#c9a400", "SDA": "#1c6fe0", "DC": "#16a34a",
     "RST": "#8b8f93", "BL": "#8e3cc9", "CSL": "#7a4a21", "CSR": "#e0559b", "AUD": "#1c6fe0", "SPK": "#d92d20"}

# ---------------------------------------------------------------- svg helpers


def t(x, y, s, size=11, fill=INK, anchor="start", weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'


def r(x, y, w, h, fill="#fff", stroke=INK, sw=1.2, rx=4, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def c(x, y, rad, fill="#fff", stroke=INK, sw=1.2):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def wire(d, col, sw=3.2, dash=""):
    """A wire with a thin white edge, so crossings stay readable."""
    da = f'stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{sw + 2.4}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" {da}/>')


def curve(x1, y1, x2, y2, col, sw=3.2, bend=0.5, dash=""):
    m = (x2 - x1) * bend
    return wire(f"M{x1} {y1} C{x1 + m} {y1} {x2 - m} {y2} {x2} {y2}", col, sw, dash)


def svg(w, h, body, cls=""):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


# ---------------------------------------------------------------- the Pi
NOW = {4: ("5V", "Amplifier 5V", "5V"), 9: ("GND", "Amplifier GND", "GND"), 17: ("3V3", "Eyes VCC (3.3 V)", "3V3"),
       20: ("GND", "Eyes GND", "GND"), 23: ("SCL", "Eyes SCL", "SCL"), 19: ("SDA", "Eyes SDA", "SDA"),
       22: ("DC", "Eyes DC", "DC"), 13: ("RST", "Eyes RST", "RST"), 15: ("BL", "Eyes BL", "BL"),
       24: ("CSL", "Left eye CS", "CSL"), 26: ("CSR", "Right eye CS", "CSR")}
LATER = {2: "Battery power 5.2 V", 6: "Battery power GND", 1: "Neck + sensors 3.3 V", 3: "Neck + sensors SDA",
         5: "Neck + sensors SCL", 14: "Neck + sensors GND", 32: "Left track IN1", 33: "Left track IN2",
         29: "Right track IN3", 31: "Right track IN4", 34: "Tracks GND", 36: "Antenna red", 37: "Antenna green",
         16: "Antenna blue", 39: "Antenna GND", 18: "Headlights", 25: "Headlights GND"}
assert not set(NOW) & set(LATER)
GPIO = {3: 2, 5: 3, 7: 4, 8: 14, 10: 15, 11: 17, 12: 18, 13: 27, 15: 22, 16: 23, 18: 24, 19: 10, 21: 9, 22: 25, 23: 11,
        24: 8, 26: 7, 27: 0, 28: 1, 29: 5, 31: 6, 32: 12, 33: 13, 35: 19, 36: 16, 37: 26, 38: 20, 40: 21}


def pi(x, y, s, hot=(), dim=False):
    """Pi 4 from above, USB sockets at the bottom, so the pins run down the right side. s = px per mm."""
    P = lambda mx, my: (x + mx * s, y + my * s)
    o = r(x, y, 56 * s, 85 * s, "#1f7a46" if not dim else "#8fb9a0", "#0f4b2a", 1.4, 3 * s)
    for mx, my in ((3.5, 3.5), (52.5, 3.5), (3.5, 61.5), (52.5, 61.5)):
        o += c(*P(mx, my), 1.4 * s, "#fff", "#d9b84a", 1.2)

    def part(mx, my, w, h, fill="#c9ced1", rx=1):
        return r(x + mx * s, y + my * s, w * s, h * s, fill, "#5d6468", 0.8, rx)
    o += part(-1.2, 6.7, 7.5, 9) + part(-1.2, 22.5, 7, 7) + part(-1.2, 36, 7, 7)          # USB-C, HDMI x2
    o += part(1.5, 44.6, 21.5, 3.6, "#f3f3ef") + part(1.5, 47.2, 21.5, 1.6, "#33383b")     # camera socket + its clip
    o += part(-2, 51, 13.5, 6.4, "#33383b")                                             # audio jack
    o += part(2.5, 70.5, 13.5, 17, "#c9ced1") + part(20.3, 70.5, 13.5, 17, "#c9ced1")    # USB pairs
    o += part(38, 67, 15.8, 20.5, "#dfe3e5")                                            # network
    o += part(22, 24, 14, 14, "#b8bec1")                                                # processor
    o += part(22, 43, 12, 9, "#23282b")
    o += r(*P(48.9, 7.1), 5.1 * s, 50.8 * s, "#1a1d1f", "#000", 0.6, 1)
    for n in range(1, 41):
        mx, my = pin_mm(n)
        o += c(*P(mx, my), 0.85 * s, dict(hot).get(n, "#d9b84a"), "#000", 0.3)
    return o


def pin_mm(n):
    return (50.2 if n % 2 else 52.75, 8.4 + 2.54 * ((n - 1) // 2))


def pin_xy(x, y, s, n):
    mx, my = pin_mm(n)
    return x + mx * s, y + my * s


def header_map():
    """All 40 pins, big, with what goes where."""
    o, y0, dy, xl, xr = "", 30, 24.6, 246, 274
    o += r(xl - 15, y0 - 15, xr - xl + 30, dy * 19 + 30, "#1a1d1f", "#000", 1, 5)
    o += t(260, 9, "SD card end of the Pi (top)", 10.5, MUTE, "middle")
    o += t(260, y0 + dy * 19 + 30, "USB socket end of the Pi (bottom)", 10.5, MUTE, "middle")
    for n in range(1, 41):
        odd = n % 2
        x, y = (xl if odd else xr), y0 + dy * ((n - 1) // 2)
        col = W[NOW[n][0]] if n in NOW else "#fff" if n in LATER else "#565c60"
        o += c(x, y, 9.6, col, "#fff" if n in NOW else GREEN if n in LATER else "#565c60", 1.6)
        o += t(x, y + 3.6, n, 10, "#fff" if n in NOW else GREEN if n in LATER else "#b9bfc3", "middle", 700)
        sx, an = (-1, "end") if odd else (1, "start")
        x1 = x + sx * 19
        if n in NOW:
            w = 148
            o += wire(f"M{x + sx * 10} {y} H{x1 + sx * 6}", W[NOW[n][0]], 3)
            o += r(x1 + 6 * sx - (w if odd else 0), y - 10, w, 20, W[NOW[n][0]], "none", 0, 4)
            o += t(x1 + sx * 14, y + 4, NOW[n][1], 11.5, "#fff", an, 700)
        elif n in LATER:
            o += f'<path d="M{x + sx * 10} {y} H{x1 + sx * 6}" stroke="{GREEN}" stroke-width="1.4" stroke-dasharray="3 3"/>'
            o += t(x1 + sx * 10, y + 4, LATER[n], 11, GREEN, an)
        else:
            lab = {7: "not used", 27: "never use", 28: "never use", 30: "spare GND"}.get(n, "not used")
            o += t(x1 + sx * 10, y + 4, lab, 9.5, "#a3aca6", an)
    return svg(520, 534, o)


# ---------------------------------------------------------------- the parts
def mic(x, y, rad):
    """XVF3800 board: USB-C next to the audio jack is the right one."""
    o = c(x, y, rad, "#1d2326", "#000", 1.4)
    for a, b in ((-.62, -.62), (.62, -.62), (-.62, .62), (.62, .62)):
        o += c(x + a * rad, y + b * rad, 4, "#d9b84a", "#000", .8)
    o += r(x - 13, y - 13, 26, 26, "#3a4347", "#000", .8, 2) + t(x, y + 3, "mic", 9, "#cfd8d2", "middle")
    return o


def camera(x, y, s=1.0):
    o = r(x, y, 62 * s, 58 * s, "#1f7a46", "#0f4b2a", 1.2, 4)
    o += r(x + 15 * s, y + 12 * s, 32 * s, 30 * s, "#22282b", "#000", 1, 3) + c(x + 31 * s, y + 27 * s, 10 * s, "#0b0e10", "#6b7378", 2)
    o += c(x + 31 * s, y + 27 * s, 4 * s, "#3c5f9e", "#111", 1)
    return o


def speaker(x, y, rad):
    return (c(x, y, rad, "#4a5256", "#1b1f21", 2) + c(x, y, rad * .78, "#2b3134", "#1b1f21", 1.4) +
            c(x, y, rad * .32, "#596368", "#1b1f21", 1.2))


def overview():
    """Robot outline with the parts and cables inside."""
    o = ""
    # tracks + box + torso + head (front view)
    o += r(88, 404, 344, 62, "#e4e7e5", "#a9b2ac", 1.4, 30)
    o += t(260, 440, "Tracks (later)", 11.5, MUTE, "middle", 600)
    o += r(112, 318, 296, 82, "#fff", "#8d9891", 1.6, 10) + t(104, 363, "BODY BOX", 10, MUTE, "end", 700)
    o += r(152, 168, 216, 142, "#fff", "#8d9891", 1.6, 16) + t(164, 186, "TORSO", 10, MUTE, "start", 700)
    o += r(170, 10, 180, 118, "#fff", "#8d9891", 1.6, 22) + t(184, 28, "HEAD", 10, MUTE, "start", 700)
    o += r(238, 128, 44, 40, "#d6efdf", "#8d9891", 1.4, 3) + t(292, 152, "NECK", 10, MUTE, "start", 700)
    # cables now
    o += wire("M260 116 V214", "#1c6fe0", 4) + wire("M252 116 V214", "#f08c00", 4) + wire("M268 116 V214", "#222", 4)
    # head parts
    o += c(229, 84, 21, "#111", "#333", 2) + c(229, 84, 12, "#4fc3f7", "#111", 2)
    o += c(291, 84, 21, "#111", "#333", 2) + c(291, 84, 12, "#4fc3f7", "#111", 2)
    o += r(250, 40, 20, 16, "#1f7a46", "#0f4b2a", 1, 2) + c(260, 48, 5, "#111", "#777", 1)
    o += r(212, 3, 96, 10, "#1d2326", "#000", 1, 4)
    # torso parts
    o += r(220, 214, 80, 54, "#1f7a46", "#0f4b2a", 1.4, 4) + t(260, 246, "Pi 4", 13, "#fff", "middle", 700)
    o += r(166, 218, 36, 26, "#2457a6", "#163a70", 1.2, 3) + t(184, 235, "amp", 10, "#fff", "middle", 700)
    o += speaker(184, 280, 19)
    o += wire("M220 230 H203", W["5V"], 3) + wire("M184 245 V262", W["SPK"], 3)
    # later parts, dashed
    d = 'stroke-dasharray="5 4"'
    for x, w, s in ((124, 70, "track driver"), (200, 64, "neck driver"), (270, 56, "battery"), (332, 64, "arm driver")):
        o += r(x, 350, w, 38, PALE, GREEN, 1.3, 4, d) + t(x + w / 2, 373, s, 9.8, GREEN, "middle", 600)
        o += f'<path d="M{x + w / 2} 350 C{x + w / 2} 318 {236 + (x - 124) / 4.4} 320 {236 + (x - 124) / 4.4} 269" fill="none" stroke="{GREEN}" stroke-width="1.8" {d}/>'
    # labels
    lab = [(212, 8, 96, 22, "Mic board"), (250, 48, 96, 52, "Camera"), (208, 88, 96, 88, "2 eye screens")]
    for x1, y1, x2, y2, s in lab:
        o += f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{MUTE}" stroke-width="1"/>' + t(x2 - 4, y2 + 4, s, 12, INK, "end", 600)
    o += f'<path d="M166 231 L96 220" stroke="{MUTE}"/>' + t(92, 224, "Amplifier", 12, INK, "end", 600)
    o += f'<path d="M166 284 L96 284" stroke="{MUTE}"/>' + t(92, 288, "Speaker", 12, INK, "end", 600)
    o += wire("M392 40 H420", "#1c6fe0", 4) + t(428, 44, "connect now", 11.5, INK, "start", 600)
    o += f'<path d="M392 64 H420" stroke="{GREEN}" stroke-width="2" {d}/>' + t(428, 68, "plug in later", 11.5, GREEN, "start", 600)
    return svg(520, 472, o)


def camera_pic():
    o = f'<g transform="translate(26 0)">' + pi(30, 12, 3.5)
    # ribbon
    o += r(38, 92, 70, 76, "#eceae2", "#9b988c", 1, 1) + r(38, 154, 70, 14, "#e9e6da", "#9b988c", .8, 0)
    for i in range(15):
        o += f'<path d="M{43 + i * 4.3} 156 V167" stroke="#b98d16" stroke-width="2"/>'
    o += r(35, 168, 76, 6, "#33383b", "#000", .8, 1)
    o += "</g>"
    for yy, s in ((53, "USB-C"), (107, "HDMI"), (154, "HDMI"), (204, "audio")):
        o += t(46, yy, s, 10.5, MUTE, "end", 600)
    # labels
    o += f'<path d="M137 171 L262 150" stroke="{INK}"/>' + t(268, 146, "Black clip: lift it up 2 mm first,", 12.5, INK, "start", 700)
    o += t(268, 163, "push it down after the ribbon is in", 12.5, INK, "start", 700)
    o += f'<path d="M134 160 L262 96" stroke="#b98d16" stroke-width="1.6"/>' + t(268, 92, "Metal stripes face the HDMI", 12.5, "#8a6708", "start", 700)
    o += t(268, 109, "sockets", 12.5, "#8a6708", "start", 700)
    o += f'<path d="M134 178 L262 206" stroke="{MUTE}"/>' + t(268, 204, "Blue side faces the round", 12.5, "#1c5fc0", "start", 700)
    o += t(268, 221, "audio jack and USB sockets", 12.5, "#1c5fc0", "start", 700)
    o += t(268, 44, "The Pi from above, with the USB", 10.5, MUTE) + t(268, 58, "sockets pointing at you", 10.5, MUTE)
    # side view
    ox, oy = 276, 244
    o += r(ox - 8, oy - 8, 232, 82, "#fff", LINE, 1, 6)
    o += t(ox, oy + 8, "Side view of the socket", 10.5, MUTE, "start", 600)
    o += r(ox + 92, oy + 42, 44, 18, "#f3f3ef", "#5d6468", 1, 2) + r(ox + 124, oy + 36, 12, 10, "#33383b", "#000", .8, 1)
    o += f'<path d="M{ox + 114} {oy + 12} V{oy + 54}" stroke="#1c6fe0" stroke-width="5"/><path d="M{ox + 110.5} {oy + 12} V{oy + 54}" stroke="#d9b84a" stroke-width="2.4"/>'
    o += t(ox + 84, oy + 34, "HDMI ←", 10.5, "#8a6708", "end", 700) + t(ox + 142, oy + 34, "→ audio", 10.5, "#1c5fc0", "start", 700)
    o += t(ox + 84, oy + 50, "stripes", 10.5, "#8a6708", "end") + t(ox + 142, oy + 50, "blue", 10.5, "#1c5fc0")
    return svg(520, 330, o)


def mic_pic():
    o = pi(290, 14, 3.5)
    mx, my, R = 124, 118, 92
    o += mic(mx, my, R)
    # bottom edge of the board: jack + right USB-C; the other USB-C on the small board
    o += r(mx - 52, my + 62, 26, 30, "#33383b", "#000", 1, 3) + c(mx - 39, my + 84, 6, "#0b0e10", "#8b8f93", 1.5)
    o += r(mx - 14, my + 72, 28, 18, "#c9ced1", "#5d6468", 1, 7)
    o += r(mx + 34, my + 14, 28, 40, "#2b3a6b", "#111", 1, 3) + r(mx + 38, my + 10, 20, 10, "#c9ced1", "#5d6468", 1, 4)
    o += t(mx + 48, my + 42, "XIAO", 8.5, "#fff", "middle", 700)
    # cable
    o += wire(f"M{mx} {my + 91} C{mx} 296 330 350 325 312", "#1c6fe0", 5)
    o += r(316, 286, 18, 26, "#1c6fe0", "#134a96", 1, 2)
    o += t(6, 298, "USB cable to any", 12.5, "#1c5fc0", "start", 700) + t(6, 314, "USB socket", 12.5, "#1c5fc0", "start", 700)
    # callouts
    o += f'<path d="M{mx + 14} {my + 86} L222 226" stroke="{INK}"/>' + t(226, 226, "Use THIS", 11.5, GREEN, "start", 700) + t(226, 240, "USB-C", 11.5, GREEN, "start", 700)
    o += t(62, 244, "3.5 mm jack", 11.5, INK, "middle", 700) + f'<path d="M72 232 L{mx - 42} {my + 93}" stroke="{INK}"/>'
    o += f'<path d="M{mx + 58} {my + 14} L222 76" stroke="#d92d20"/>' + t(224, 66, "NOT this", 11.5, "#d92d20", "start", 700) + t(224, 80, "one", 11.5, "#d92d20", "start", 700)
    return svg(520, 340, o)


def plug(x, y, kind, col, d=1):
    """Small wire plug. f = socket (covered), m = pin."""
    if kind == "f":
        return r(x - (0 if d > 0 else 24), y - 5, 24, 10, "#1a1d1f", col, 1.6, 2)
    tip = f'<path d="M{x + (24 if d > 0 else -24)} {y} h{8 * d}" stroke="#b5bbbe" stroke-width="3"/>'
    return r(x - (0 if d > 0 else 24), y - 5, 24, 10, "#1a1d1f", col, 1.6, 2) + tip


def amp_board(x, y):
    o = r(x, y, 132, 120, "#2457a6", "#163a70", 1.6, 6)
    o += r(x + 44, y + 8, 44, 36, "#c9ced1", "#5d6468", 1.2, 4) + c(x + 66, y + 26, 13, "#33383b", "#000", 1.2)
    o += f'<path d="M{x + 66} {y + 26} L{x + 74} {y + 17}" stroke="#fff" stroke-width="2"/>'
    o += r(x + 50, y + 62, 32, 24, "#14181a", "#000", 1, 2) + t(x + 66, y + 78, "PAM8406", 6.6, "#dfe5e1", "middle")
    return o


AMP_L = {"5V": 24, "GND ": 44, "L": 78, "G": 98}        # left edge pads (y inside the board)
AMP_R = {"L+": 34, "L−": 58}


def amp_pic():
    """Amp with short leads that end in plugs."""
    o, bx, by = "", 196, 62
    o += amp_board(bx, by)
    for name, yy, col in (("5V", 24, W["5V"]), ("GND", 44, W["GND"]), ("L", 78, W["AUD"]), ("G", 98, W["GND"])):
        o += wire(f"M{bx + 4} {by + yy} H132", col, 3.4) + plug(108, by + yy, "f", col)
        o += c(bx + 6, by + yy, 4, "#d9b84a", "#8a6708", 1) + t(bx + 14, by + yy + 4, name, 11, "#fff", "start", 700)
    o += t(100, by + 28, "to Pi pin 4", 12, W["5V"], "end", 700) + t(100, by + 48, "to Pi pin 9", 12, INK, "end", 700)
    o += t(100, by + 82, "sound, left", 12, W["AUD"], "end", 700) + t(100, by + 102, "sound, ground", 12, INK, "end", 700)
    for name, yy, col in (("L+", 34, W["SPK"]), ("L−", 58, "#444")):
        o += wire(f"M{bx + 128} {by + yy} H392", col, 3.4) + plug(392, by + yy, "f", col)
        o += c(bx + 126, by + yy, 4, "#d9b84a", "#8a6708", 1) + t(bx + 118, by + yy + 4, name, 11, "#fff", "end", 700)
    o += t(424, by + 38, "to speaker +", 12, W["SPK"], "start", 700) + t(424, by + 62, "to speaker −", 12, INK, "start", 700)
    for name, yy in (("R+", 82), ("R−", 102)):
        o += c(bx + 126, by + yy, 4, "#d9b84a", "#8a6708", 1) + t(bx + 118, by + yy + 4, name, 11, "#b9c9e4", "end", 700)
    o += t(bx + 142, by + 96, "leave R+ and R− empty", 11, MUTE)
    o += t(bx + 66, by - 12, "volume knob: start low", 11, MUTE, "middle")
    o += t(260, 206, "Solder 6 short wires to the board. Each one ends in a plug, so it can always come off.", 11.5, INK, "middle", 600)
    return svg(520, 214, o)


def sound_pic():
    """Complete sound path."""
    o = ""
    o += pi(318, 10, 2.9, {4: W["5V"], 9: "#fff"}.items())
    p4, p9 = pin_xy(318, 10, 2.9, 4), pin_xy(318, 10, 2.9, 9)
    # mic board
    o += mic(80, 78, 62) + r(40, 122, 22, 22, "#33383b", "#000", 1, 3) + c(51, 138, 5, "#0b0e10", "#8b8f93", 1.4)
    o += r(74, 126, 24, 14, "#c9ced1", "#5d6468", 1, 6)
    o += wire("M86 140 C86 186 300 130 296 226 C292 300 344 306 344 270", "#8aa4c8", 4) + r(336, 250, 16, 22, "#8aa4c8", "#4e6a92", 1, 2)
    o += t(186, 151, "USB cable (already in)", 10.5, "#4e6a92", "start", 600)
    # amp
    bx, by = 150, 318
    o += amp_board(bx, by)
    # audio cable
    o += r(43, 146, 16, 26, "#3a4347", "#000", 1, 3)
    o += wire("M51 172 V330", "#3a4347", 6) + t(62, 262, "audio cable", 11, INK, "start", 600) + t(62, 276, "(cut end here ↓)", 11, INK, "start", 600)
    for yy, col in ((78, W["AUD"]), (98, W["GND"])):
        o += wire(f"M51 330 C51 {by + yy} 60 {by + yy} 76 {by + yy}", col, 3)
        o += plug(72, by + yy, "m", col) + plug(102, by + yy, "f", col) + wire(f"M126 {by + yy} H{bx + 5}", col, 3)
    # power from the Pi: round the right side
    o += wire(f"M{p4[0]} {p4[1]} H500 V302 H136 V{by + 24} H{bx + 5}", W["5V"], 3.4)
    o += wire(f"M{p9[0] } {p9[1]} H488 V290 H124 V{by + 44} H{bx + 5}", W["GND"], 3.4)
    o += t(512, 70, "pin 4  →  5V", 11, W["5V"], "start", 700, 'transform="rotate(90 512 70)"')
    o += t(364, 283, "pin 9 → GND", 11, INK, "start", 700)
    for name, yy in (("5V", 24), ("GND", 44), ("L", 78), ("G", 98)):
        o += c(bx + 6, by + yy, 4, "#d9b84a", "#8a6708", 1) + t(bx + 14, by + yy + 4, name, 11, "#fff", "start", 700)
    # speaker
    o += speaker(440, 382, 48)
    for yy, col, name in ((34, W["SPK"], "L+"), (58, "#444", "L−")):
        o += wire(f"M{bx + 127} {by + yy} H304", col, 3.4) + plug(304, by + yy, "f", col)
        o += r(336, by + yy - 5, 24, 10, "#1a1d1f", col, 1.6, 2) + f'<path d="M328 {by + yy} h8" stroke="#b5bbbe" stroke-width="3"/>'
        o += wire(f"M360 {by + yy} H394", col, 3.4)
        o += c(bx + 126, by + yy, 4, "#d9b84a", "#8a6708", 1) + t(bx + 118, by + yy + 4, name, 11, "#fff", "end", 700)
    o += t(440, 446, "one speaker", 11.5, INK, "middle", 700)
    o += t(80, 12, "mic board", 11.5, INK, "middle", 700)
    return svg(520, 456, o)


SIG = [("VCC", "3V3", 17), ("GND", "GND", 20), ("SCL", "SCL", 23), ("SDA", "SDA", 19), ("DC", "DC", 22),
       ("RST", "RST", 13), ("BL", "BL", 15)]


def splitter_pic():
    """Mini breadboard in the head: one wire in, two wires out per signal."""
    o, bx, y0, dy = "", 168, 62, 40
    rows = {s[0]: y0 + i * dy for i, s in enumerate(SIG)}
    o += r(bx, y0 - 26, 112, dy * 6 + 52, "#fbfaf5", "#a8a594", 1.6, 7)
    o += t(bx + 56, y0 - 36, "Small breadboard", 12, INK, "middle", 700)
    for i in range(13):
        yy = y0 + i * dy / 2
        for j in range(5):
            o += r(bx + 18 + j * 19 - 3, yy - 3, 6, 6, "#4b4f52" if i % 2 == 0 else "#d5d3c7", "none", 0, 1)
    for name, key, pin in SIG:
        yy, col = rows[name], W[key]
        o += r(bx + 10, yy - 9, 92, 18, "none", col, 1.4, 5)
        o += wire(f"M98 {yy} H{bx + 18}", col, 3.4) + c(bx + 18, yy, 4.4, col, "#fff", 1)
        o += r(6, yy - 11, 92, 22, col, "none", 0, 5) + t(52, yy + 4, f"Pi pin {pin}", 12, "#fff", "middle", 700)
    # two eyes
    eyes = (("Left eye", 406, 92, "CSL", 24, 56), ("Right eye", 406, 268, "CSR", 26, 75))
    for title, ex, ey, cs, cpin, hx in eyes:
        o += c(ex + 52, ey, 54, "#1f2528", "#000", 1.6) + c(ex + 52, ey, 43, "#0b0e10", "#333", 1)
        o += c(ex + 52, ey, 24, "#4fa3ff" if cs == "CSL" else "#35c46a", "none", 0) + c(ex + 52, ey, 11, "#000", "none", 0)
        o += t(ex + 52, ey - 62, title, 12, INK, "middle", 700)
        names = [s[0] for s in SIG] + ["CS"]
        for k, n in enumerate(names):
            py = ey - 70 + k * 20
            key = dict((s[0], s[1]) for s in SIG).get(n, cs)
            o += r(ex - 30, py - 8.5, 36, 17, W[key], "#fff", 1, 3) + t(ex - 12, py + 3.8, n, 10, "#fff", "middle", 700)
            if n != "CS":
                o += curve(bx + hx, rows[n], ex - 31, py, W[key], 2.6, .55)
                o += c(bx + hx, rows[n], 4.6, W[key], "#fff", 1.2)
    for (title, ex, ey, cs, cpin, _), yy in zip(eyes, (346, 372)):
        py = ey + 70
        xv = 350 if cs == "CSL" else 362
        o += wire(f"M98 {yy} H{xv - 8} Q{xv} {yy} {xv} {yy - 8} V{py + 8} Q{xv} {py} {xv + 8} {py} H{ex - 31}", W[cs], 3)
        o += r(6, yy - 11, 92, 22, W[cs], "none", 0, 5) + t(52, yy + 4, f"Pi pin {cpin}", 12, "#fff", "middle", 700)
    o += t(186, 390, "CS wires go straight to their own eye", 10.5, MUTE)
    return svg(520, 396, o)


def eyes_pi_pic():
    """Where the nine eye plugs go on the Pi: a close-up of rows 1 to 14."""
    o, dy, xl, xr, y0 = "", 23, 250, 276, 18
    o += r(xl - 15, y0 - 14, 56, dy * 13 + 28, "#1a1d1f", "#000", 1, 5)
    eye = {p: (n, k) for n, k, p in SIG} | {24: ("CS left eye", "CSL"), 26: ("CS right eye", "CSR")}
    for n in range(1, 29):
        odd, x, y = n % 2, (xl if n % 2 else xr), y0 + dy * ((n - 1) // 2)
        on, amp = n in eye, n in (4, 9)
        o += c(x, y, 9, W[eye[n][1]] if on else "#3a4043", "#fff" if on else "#6b7378", 1.4)
        o += t(x, y + 3.5, n, 9.5, "#fff" if on else "#aab2ac", "middle", 700)
        s, an = (-1, "end") if odd else (1, "start")
        if on:
            o += wire(f"M{x + s * 9} {y} H{x + s * 40}", W[eye[n][1]], 3.4)
            o += r(x + s * 40 - (122 if odd else 0), y - 10, 122, 20, W[eye[n][1]], "none", 0, 4)
            o += t(x + s * 48, y + 4, eye[n][0], 12, "#fff", an, 700)
        elif amp:
            o += t(x + s * 22, y + 4, "amplifier (already in)", 10, MUTE, an)
    o += t(40, 16, "SD card end ↑", 10.5, MUTE) + t(40, y0 + dy * 13 + 8, "USB end ↓", 10.5, MUTE)
    return svg(520, 334, o)


def neck_pic():
    """The collar from above, to scale (from the CAD), with and without the servo."""
    o, s = "", 2.75

    def collar(cx, cy):
        q = c(cx, cy, 34 * s, "#2fb463", "#14713a", 1.4) + c(cx, cy, 26 * s, "#4ccb7e", "#14713a", 1)
        for a, b in ((17, 17), (17, -17), (-17, 17), (-17, -17)):
            q += c(cx + a * s, cy + b * s, 1.7 * s, "#fff", "#14713a", 1)
        q += f'<path d="M{cx - 15 * s} {cy - 3.5 * s} A{3.5 * s} {3.5 * s} 0 0 0 {cx - 15 * s} {cy + 3.5 * s} H{cx - 6.2 * s} V{cy + 6.4 * s} H{cx + 17.2 * s} V{cy - 6.4 * s} H{cx - 6.2 * s} V{cy - 3.5 * s} Z" fill="#17231c" stroke="#0b130e"/>'
        return q
    a, b, y = 118, 384, 122
    o += collar(a, y) + collar(b, y)
    # left: plug passes the big opening
    o += r(a + 1 * s, y - 3.4 * s, 12.5 * s, 6.8 * s, "#c9ced1", "#fff", 1.4, 6) + t(a + 7.2 * s, y + 3.6, "USB-C", 9, INK, "middle", 700)
    o += t(a, 16, "1. Servo OUT", 13.5, INK, "middle", 700) + t(a, 236, "The opening is 36 × 12.8 mm:", 11.5, INK, "middle") + t(a, 251, "plugs fit through", 11.5, INK, "middle")
    # right: servo in, cables in the slot
    o += r(b - 5.9 * s, y - 6.1 * s, 22.8 * s, 12.2 * s, "#31383c", "#000", 1.2, 2) + c(b, y, 5 * s, "#4a5358", "#000", 1) + c(b, y, 2 * s, "#e9eceb", "#000", 1)
    o += r(b - 10.6 * s, y - 2.6 * s, 4.7 * s, 5.2 * s, "#31383c", "#000", .8, 1)
    for dx, dyy, rad, col in ((-16.4, -1.2, 1.5, "#1c6fe0"), (-16, 1.9, 1.2, "#3a4347"), (-13.4, -2.2, .75, W["3V3"]), (-13.6, -.4, .75, W["SCL"]),
                              (-13.4, 1.3, .75, W["SDA"]), (-12, -1.2, .75, W["DC"]), (-12, .6, .75, W["BL"]), (-12, 2.4, .75, W["CSL"])):
        o += c(b + dx * s, y + dyy * s, rad * s, col, "#fff", .6)
    o += t(b, 16, "2. Servo IN", 13.5, INK, "middle", 700) + t(b, 236, "Cables slide into the small slot", 11.5, INK, "middle") + t(b, 251, "behind it (about 12 × 7 mm)", 11.5, INK, "middle")
    o += f'<path d="M{a + 104} {y} H{b - 104}" stroke="{INK}" stroke-width="2"/><path d="M{b - 104} {y} l-9 -5 v10 z" fill="{INK}"/>'
    o += t(b - 14 * s, y + 40, "cables", 10, "#fff", "middle", 700)
    return svg(520, 258, o)


def later_pic():
    """What plugs in where when the rest of the robot arrives."""
    px, py, sc = 14, 8, 3.0
    boxes = [("Battery power (last of all)", (2, 6), "#d92d20"), ("Neck servos and sensors", (1, 3, 5, 14), "#1c6fe0"),
             ("Headlights", (18, 25), "#b07a00"), ("Track driver", (29, 31, 32, 33, 34), "#16803f"),
             ("Antenna light", (16, 36, 37, 39), "#8e3cc9")]
    o, lines = pi(px, py, sc), ""
    for i, (name, pins, col) in enumerate(boxes):
        y = 8 + i * 52
        o += r(322, y, 192, 44, "#fff", col, 1.8, 7) + t(334, y + 19, name, 12, col, "start", 700)
        o += t(334, y + 35, "pins " + ", ".join(map(str, pins)), 11.5)
        for k, n in enumerate(pins):
            x1, y1 = pin_xy(px, py, sc, n)
            lines += curve(x1, y1, 321, y + 22 + (k - (len(pins) - 1) / 2) * 7, col, 1.9, .5) + c(x1, y1, 2.9, col, "#fff", .8)
    o += lines
    o += r(322, 276, 192, 44, "#fff", "#5b6a61", 1.8, 7) + t(334, 295, "Arm board", 12, INK, "start", 700) + t(334, 311, "any free USB socket", 11.5)
    o += wire("M95 268 V286 Q95 298 107 298 H321", "#5b6a61", 4) + r(87, 252, 16, 24, "#5b6a61", "#333", 1, 2)
    return svg(520, 326, o)


def power_pic():
    o = ""

    def panel(x, title, col, ok):
        q = r(x, 4, 250, 154, "#fff", col, 1.8, 9) + t(x + 14, 25, title, 12.5, col, "start", 700)
        return q
    o += panel(4, "NOW: on the table", GREEN, 1) + panel(266, "LATER: on the robot", "#d92d20", 1)
    for x in (4, 266):
        o += r(x + 160, 48, 66, 90, "#1f7a46", "#0f4b2a", 1.4, 4) + t(x + 193, 100, "Pi 4", 13, "#fff", "middle", 700)
    o += r(18, 62, 72, 34, "#eceeed", "#5d6468", 1.2, 5) + t(54, 83, "5 V 3 A plug", 10, INK, "middle", 600)
    o += wire("M90 79 H160", "#5d6468", 4) + t(125, 70, "USB-C", 10, INK, "middle", 600)
    o += t(18, 128, "pins 2 and 6 stay empty", 10.5, MUTE)
    o += r(280, 62, 72, 44, "#eceeed", "#5d6468", 1.2, 5) + t(316, 80, "battery +", 10, INK, "middle", 600) + t(316, 94, "converter", 10, INK, "middle", 600)
    o += wire("M352 76 H426", W["5V"], 3.4) + wire("M352 94 H426", W["GND"], 3.4) + t(389, 68, "pin 2: 5.2 V", 10, W["5V"], "middle", 600) + t(389, 110, "pin 6: GND", 10, INK, "middle", 600)
    o += t(280, 138, "USB-C stays empty", 10.5, MUTE)
    return svg(520, 162, o)


# ---------------------------------------------------------------- pages
def page(title, body, n, step=""):
    s = f'<div class="step">{step}</div>' if step else ""
    return f'<section>{s}<h1>{title}</h1>{body}<footer><span>Den Robot: connect the brain</span><span>{n}</span></footer></section>'


def build():
    P = []
    P.append(("Connect the brain once", f"""
<p class="lead">Wire the Raspberry Pi, camera, mic, speaker and eyes now. Add the tracks, neck and arm later by plugging them into pins that are still empty.</p>
{overview()}
<div class="cols3"><div><b>1. Final pins</b>Every wire goes to the pin it keeps on the finished robot.</div>
<div><b>2. Plugs, not glue</b>Every long cable ends in a plug, so nothing is ever cut again.</div>
<div><b>3. Full length now</b>Cables are long enough to go from the head, through the neck, to the Pi.</div></div>""", ""))

    P.append(("The pin map", f"""
<p>Coloured pins get a wire <b>now</b>. <span class="g">Green text</span> is reserved for <span class="g">later</span>: leave those pins empty.</p>
{header_map()}
<p class="small">To find pin 1: hold the Pi with the USB sockets at the bottom. Pin 1 is at the top, in the inner row. Pin 2 is next to it, at the edge of the board.</p>""", ""))

    P.append(("What you need", """
<p>The length matters. These reach from the head to the Pi and leave some slack so the head can turn.</p>
<table><tr><th>Cable</th><th>Length</th><th>How many</th><th>For</th></tr>
<tr><td>Jumper wire, socket to pin (F–M)</td><td>40 cm</td><td>7</td><td>Pi to the breadboard in the head</td></tr>
<tr><td>Jumper wire, socket to socket (F–F)</td><td>40 cm</td><td>2</td><td>CS wires, one per eye</td></tr>
<tr><td>Jumper wire, pin to socket (M–F)</td><td>10–20 cm</td><td>14</td><td>Breadboard to the eyes (7 each)</td></tr>
<tr><td>Small breadboard, 170 holes</td><td>–</td><td>1</td><td>Splits the eye wires in the head</td></tr>
<tr><td>USB-A to USB-C <b>data</b> cable, thin</td><td>50 cm–1 m</td><td>1</td><td>Mic board to the Pi</td></tr>
<tr><td>3.5 mm audio cable you can cut</td><td>50 cm or more</td><td>1</td><td>Mic board to the amplifier</td></tr>
<tr><td>Jumper wires to cut in half</td><td>30 cm</td><td>3 F–F, 2 M–M</td><td>Short plug leads for the amplifier and speaker</td></tr>
<tr><td>Pi 4 camera ribbon, 15-pin</td><td><b>50 cm</b></td><td>1</td><td>Camera to the Pi in the finished robot</td></tr>
<tr><td>Pi power supply, USB-C</td><td>–</td><td>1</td><td>5 V, 3 A</td></tr></table>
<div class="note"><b>The camera ribbon is the one to check.</b> Measure yours. The run from the camera to the Pi is about 32 cm with slack, and camera ribbons are often only 15 cm. A short one is fine for testing on the table. Change it for a 50 cm one before the head goes on.</div>
<p><b>Tools:</b> soldering iron and solder (for the amplifier), small scissors or a wire stripper, tape, and a pen for labels.</p>
<p><b>Label both ends of every wire</b> with the pin number, for example “23 SCL”. Use a bit of paper tape. Your wire colours can be different from the pictures; the labels are what count.</p>""", ""))

    P.append(("Get the Pi ready", """
<ol><li>Open a terminal on the Pi and run <code>sudo raspi-config</code>.</li>
<li>Under <b>Interface Options</b>, turn on <b>SSH</b>, <b>SPI</b> (eyes) and <b>I2C</b> (for later).</li>
<li>Under <b>System Options → Hostname</b>, type <code>robot</code>. Finish and let it restart.</li>
<li>Install what the tests need:</li></ol>
<pre>sudo apt update
sudo apt install -y python3-spidev python3-gpiozero \\
  python3-lgpio alsa-utils rpicam-apps</pre>
<ol start="5"><li>Copy the test program from your PC. In PowerShell on the PC, use your Pi's user name instead of <code>yourname</code>:</li></ol>
<pre>scp $HOME\\den-robot\\pi_body\\test_brain.py yourname@robot.local:</pre>
<div class="stop"><b>Before you touch any wire, every time</b><br>
1. Run <code>sudo shutdown now</code> on the Pi.<br>2. Wait until the green light stops blinking.<br>3. Pull out the USB-C power plug.<br>
<b>Then</b> connect one part, check it against the picture, plug the power back in and run its test.</div>
<p>Do the parts in this order: camera, mic, sound, eyes. If something fails, you know it's the part you just added.</p>""", "Step 1"))

    P.append(("Camera", f"""
{camera_pic()}
<ol><li>Find the long socket marked <b>CAMERA</b>, between the HDMI socket and the round audio jack. The other long socket, at the SD card end, is for a screen.</li>
<li>Lift the black clip gently with two fingernails. It stays on the board.</li>
<li>Push the ribbon straight down, metal stripes towards the HDMI sockets. Press the clip back down.</li>
<li>Check the other end in the same way at the camera board.</li></ol>
<p><b>Test:</b></p><pre>python3 test_brain.py camera</pre>
<p>It saves <code>camera_test.jpg</code>. Open it to see the picture.</p>""", "Step 2"))

    P.append(("Mic board", f"""
{mic_pic()}
<p>The drawing shows which socket to use. Parts on your board may sit in a different place.</p>
<ol><li>Find the <b>USB-C socket next to the 3.5 mm jack</b>. The small XIAO board, if yours has one, has its own USB-C socket. Don't use that one.</li>
<li>Connect it to any USB socket on the Pi. This one cable gives it power and carries the sound.</li></ol>
<p><b>Test:</b> the list should show a reSpeaker or XVF3800 card.</p><pre>arecord -l</pre>
<div class="note"><b>Not in the list?</b> Try another USB cable first, because some only charge. Boards sold <b>with</b> the XIAO board come with software that doesn't work over USB. They need the maker's USB firmware once. The steps are under “Update Firmware” at <code>wiki.seeedstudio.com/respeaker_xvf3800_introduction</code>.</div>""", "Step 3"))

    P.append(("Amplifier: add the plugs", f"""
{amp_pic()}
<p>Your board may have its pads in other places. <b>Follow the names printed on the board</b>, not the positions in this drawing.</p>
<ol><li>Cut three socket-to-socket jumper wires in half. That gives 6 short wires, each with a socket on one end.</li>
<li>Solder the bare ends to <b>5V, GND, L, G, L+</b> and <b>L−</b>.</li>
<li>Cut two pin-to-pin wires in half. That gives 4 short wires with a <b>pin</b> on one end. Solder two of them to the speaker's + and − tabs.</li>
<li>Cut the audio cable and strip the end. Inside are two coloured wires and a bare one. Join the <b>left</b> wire and the <b>bare</b> one to the other two. Cover the joints and the unused right wire with tape.</li></ol>
<div class="note"><b>Which audio wire is left?</b> It's often white or green, but not always. Check with a multimeter on the beep setting: left is the one that beeps with the <b>tip</b> of the plug, and ground beeps with the part nearest the cable.</div>
<p class="small">Wires inside audio cables are often coated with lacquer. If solder won't stick, scrape or sand the end until it shines.</p>""", "Step 4a"))

    P.append(("Amplifier: connect it", f"""
{sound_pic()}
<table class="tight"><tr><th>From</th><th>To</th></tr>
<tr><td>Amplifier 5V</td><td>Pi <b>pin 4</b></td></tr><tr><td>Amplifier GND</td><td>Pi <b>pin 9</b> (not 6: that one is for the battery later)</td></tr>
<tr><td>Amplifier L and G</td><td>Audio cable, left wire and bare wire</td></tr><tr><td>Amplifier L+ and L−</td><td>Speaker + and −</td></tr></table>
<div class="stop"><b>Never connect a speaker wire to GND.</b> Both speaker wires carry power, and it can destroy the amplifier. Use one speaker. The second is a spare.</div>
<p><b>Test:</b> volume low, then speak when it asks you. You should hear yourself.</p><pre>python3 test_brain.py sound</pre>""", "Step 4b"))

    P.append(("Eyes: the splitter in the head", f"""
<p>Both eyes use the same 7 signals. A small breadboard in the head splits them, so only <b>9 thin wires</b> go through the neck instead of 16.</p>
{splitter_pic()}
<ol><li>Put each signal in its <b>own row</b>. The 5 holes of one row are joined inside, so one wire comes in and two go out.</li>
<li>Connect <b>one eye first</b> and test it. Then add the second.</li>
<li>When both work, put a little hot glue over the plugs on the breadboard, so driving can't shake them out. It peels off again if you need to change something.</li></ol>
<p><b>Follow the names printed on your screens.</b> Their pins may be in a different order from the picture.</p>
<p class="small">“Left” means on your left when you look at the robot's face. Some screens say <b>SCK</b> for SCL, <b>DIN</b> or <b>MOSI</b> for SDA, and <b>BLK</b> for BL. If yours has no BL pin, leave that wire out.</p>""", "Step 5a"))

    P.append(("Eyes: the plugs on the Pi", f"""
{eyes_pi_pic()}
<table class="tight three"><tr><th>Eye pin</th><th>Pi pin</th><th>Eye pin</th><th>Pi pin</th><th>Eye pin</th><th>Pi pin</th></tr>
<tr><td>VCC</td><td><b>17</b></td><td>SDA</td><td><b>19</b></td><td>BL</td><td><b>15</b></td></tr>
<tr><td>GND</td><td><b>20</b></td><td>DC</td><td><b>22</b></td><td>CS left</td><td><b>24</b></td></tr>
<tr><td>SCL</td><td><b>23</b></td><td>RST</td><td><b>13</b></td><td>CS right</td><td><b>26</b></td></tr></table>
<div class="stop"><b>VCC goes to pin 17 (3.3 V), never to pin 2 or 4 (5 V).</b> Count the pins twice before you turn the power on.</div>
<p><b>Test:</b> both eyes turn red, green and blue. Then the left eye is blue and the right eye is green.</p>
<pre>python3 test_brain.py eyes</pre>
<p class="small">The eyes stay dark or grey until this program runs. That's normal.</p>""", "Step 5b"))

    P.append(("If something doesn't work", """
<p>Run everything together: <code>python3 test_brain.py</code></p>
<table><tr><th>What you see</th><th>What to check</th></tr>
<tr><td>The Pi doesn't start, or a lightning sign shows</td><td>Unplug the power at once. Take off the wires you added last. Use a 5 V 3 A supply.</td></tr>
<tr><td>Something gets hot or smells</td><td>Unplug the power at once. Look for 5 V and GND swapped, or two bare wires touching.</td></tr>
<tr><td>Camera: no camera found</td><td>The ribbon is loose or the wrong way round. Check both ends.</td></tr>
<tr><td>Mic isn't in the list</td><td>Wrong USB-C socket, a charge-only cable, or it needs the USB firmware.</td></tr>
<tr><td>No sound</td><td>Turn the knob up slowly. Check L and G, then L+ and L−.</td></tr>
<tr><td>Loud hum</td><td>The G wire of the audio cable is loose.</td></tr>
<tr><td>Both eyes dark</td><td>Is SPI on? Then check pins 17, 20 and 15.</td></tr>
<tr><td>Eyes lit but nothing drawn</td><td>Check SCL 23, SDA 19, DC 22 and RST 13.</td></tr>
<tr><td>Only one eye works</td><td>On the dark eye, check its CS wire first, then its other 7 plugs.</td></tr>
<tr><td>Left and right are swapped</td><td>Swap the plugs on pins 24 and 26.</td></tr>
<tr><td>Coloured dots or stripes on the eyes</td><td>A plug is loose, often SCL or GND.</td></tr></table>""", ""))

    P.append(("Moving it into the robot", f"""
<p>When everything works on the table, you unplug a few plugs, feed the cables through the neck and plug them back in. <b>Nothing is cut.</b></p>
{neck_pic()}
<ol><li><b>Unplug these:</b> the 9 eye plugs at the Pi, the camera ribbon at the Pi, the 2 audio plugs at the amplifier, and the USB cable at the mic board. The labels tell you where they go back.</li>
<li><b>Before the pan servo is fitted</b>, feed the eye wires, ribbon and audio cable <b>down</b>: through the hole under the head, then through the neck collar. Feed the USB cable <b>up</b> the same way, small USB-C end first. The big USB plug may not fit the 16 mm hole under the head.</li>
<li>Slide the cables into the small slot, then drop the servo in. Roll the camera ribbon loosely lengthwise. Don't fold it sharply.</li>
<li>Screw the Pi and amplifier onto the torso back, and plug everything back into the same pins.</li>
<li>Turn the head by hand, fully left, right, up and down. No cable may pull tight. Then tie the cables inside the torso, about 5 cm below the neck.</li></ol>
<div class="note"><b>Try the fit early.</b> The slot is tight for all the cables. Your printed neck collar can tell you today: push the ribbon, the USB cable, the audio cable and 9 wires through it. If they jam, the slot can be made bigger in <code>cad/den_parts.py</code>, and only that small part is printed again.</div>""", "Step 6"))

    P.append(("Adding the tracks, neck and arm later", f"""
{later_pic()}
<p>Everything you connected now stays where it is. Each new part has its own empty pins:</p>
<table class="tight"><tr><th>Part</th><th>Pi pins</th></tr>
<tr><td><b>Neck servo board and sensors</b></td><td>3.3 V <b>1</b>, SDA <b>3</b>, SCL <b>5</b>, GND <b>14</b>. One set of 4 wires goes down to the body box and splits there for the servo board, gyro and distance sensor.</td></tr>
<tr><td><b>Track driver</b></td><td>IN1 <b>32</b>, IN2 <b>33</b>, IN3 <b>29</b>, IN4 <b>31</b>, GND <b>34</b></td></tr>
<tr><td><b>Arm</b></td><td>No pins. Its board uses a USB socket and 12 V from the battery.</td></tr>
<tr><td><b>Antenna light</b></td><td>Red <b>36</b>, green <b>37</b>, blue <b>16</b>, each through 220 Ω. GND <b>39</b></td></tr>
<tr><td><b>Headlights</b></td><td><b>18</b>, one 330 Ω for each light. GND <b>25</b></td></tr></table>
<div class="note"><b>Tip:</b> the antenna light also sits on the head. If you have the light, pull its 4 wires through the neck together with the others, even if you connect them later.</div>""", "Later"))

    P.append(("Changing to battery power", f"""
{power_pic()}
<p>Do this last, when the battery and converters are in the body box.</p>
<ol><li>With <b>nothing connected to it</b>, set the first converter to <b>5.2 V</b> using a multimeter. The second one, for the neck servos, is 6.0 V. Label them, because 6 V can damage the Pi and the amplifier.</li>
<li>Connect 5.2 V to <b>pin 2</b> and GND to <b>pin 6</b>. Measure again before you plug them onto the Pi.</li>
<li>The amplifier stays on pins 4 and 9. Nothing else moves.</li></ol>
<div class="stop"><b>Never use both at the same time.</b> Unplug the USB-C power before you connect the battery, and the battery before you use USB-C.<br><br>
<b>Motors and arm never take power from the Pi.</b> Only their signal wires and GND go to the Pi. Their 12 V comes from the battery, through the emergency stop.</div>
<h2>Final check</h2>
<ul class="check"><li>Both ends of every wire have a label</li><li>Eyes VCC is on pin 17, not on 5 V</li><li>No speaker wire touches GND</li>
<li>The camera ribbon is 50 cm and not folded sharply</li><li>The head turns fully without pulling a cable</li><li>Pins 2 and 6 are empty until the battery goes in</li></ul>""", "Later"))

    body = "".join(page(a, b, i + 1, s) for i, (a, b, s) in enumerate(P))
    css = f"""
@page {{ size: 170mm 250mm; margin: 0 }}
* {{ box-sizing: border-box }}
body {{ margin:0; font-family:"Segoe UI",Arial,sans-serif; font-size:14.2px; line-height:1.42; color:{INK} }}
section {{ width:170mm; height:249.6mm; padding:11mm 12mm 15mm; position:relative; page-break-after:always; overflow:hidden }}
section:last-child {{ page-break-after:auto }}
h1 {{ font-size:27px; line-height:1.15; margin:0 0 9px; letter-spacing:-.3px }}
h2 {{ font-size:17px; margin:14px 0 4px }}
.step {{ color:{GREEN}; font-weight:700; font-size:15px; margin-bottom:1px }}
p {{ margin:7px 0 }} .lead {{ font-size:16.5px; margin-bottom:10px }} .small {{ font-size:12.8px; color:{MUTE} }} .g {{ color:{GREEN}; font-weight:700 }}
svg {{ width:100%; display:block; margin:4px auto 8px; font-family:"Segoe UI",Arial,sans-serif }}
ol,ul {{ margin:6px 0; padding-left:22px }} li {{ margin:4px 0 }}
code {{ font-family:Consolas,monospace; background:{PALE}; padding:1px 5px; border-radius:4px; font-size:.95em }}
pre {{ font-family:Consolas,monospace; background:#17231c; color:#e9f5ed; padding:9px 12px; border-radius:7px; font-size:13.5px; margin:6px 0; white-space:pre-wrap }}
table {{ width:100%; border-collapse:collapse; margin:8px 0; font-size:13.4px }} th {{ text-align:left; color:{MUTE}; font-weight:600; border-bottom:1.5px solid {INK}; padding:4px 8px 4px 0 }}
td {{ border-bottom:1px solid {LINE}; padding:5px 8px 5px 0; vertical-align:top }} .tight td {{ padding:3.5px 8px 3.5px 0 }}
.note,.stop {{ border-radius:8px; padding:9px 13px; margin:9px 0 }} .note {{ background:{PALE} }} .stop {{ background:#fdecea; color:#6d1712 }}
.cols3 {{ display:flex; gap:16px; margin-top:12px }} .cols3 div {{ flex:1 }} .cols3 b {{ display:block; color:{GREEN} }}
.check {{ list-style:none; padding:0 }} .check li:before {{ content:""; display:inline-block; width:13px; height:13px; border:1.6px solid {INK}; border-radius:3px; margin-right:9px; vertical-align:-2px }}
footer {{ position:absolute; left:12mm; right:12mm; bottom:6.5mm; display:flex; justify-content:space-between; font-size:11px; color:{MUTE} }}"""
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Den Robot: connect the brain</title><style>{css}</style><body>{body}</body></html>'


if __name__ == "__main__":
    tmp = Path(tempfile.mkdtemp())
    html = tmp / "guide.html"
    html.write_text(build(), encoding="utf8")
    out = DOCS / "BRAIN_WIRING_GUIDE.pdf"
    exe = next((p for p in CHROMES if Path(p).exists()), None) or sys.exit("Chrome or Edge is needed to make the PDF")
    subprocess.run([exe, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp / 'profile'}", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", html.as_uri()], check=True, capture_output=True)
    print(out, out.stat().st_size // 1024, "KB")
