"""
Wiring test for the robot's brain parts (runs on the Raspberry Pi 4).

  python3 test_brain.py eyes      both round displays: red, green, blue, then an eye on each
  python3 test_brain.py sound     record 4 seconds from the mic, then play it on the speaker
  python3 test_brain.py camera    take one picture (camera_test.jpg)
  python3 test_brain.py           all three

Needs: sudo apt install -y python3-spidev python3-gpiozero python3-lgpio alsa-utils rpicam-apps
Turn on SPI first (sudo raspi-config). Pins match docs/BUILD_GUIDE.md and docs/BRAIN_WIRING_GUIDE.pdf.

GC9A01 start-up codes: adafruit_gc9a01a (MIT, Tyler Crumpton / Tim C for Adafruit Industries).
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import time

# Pin numbers are BCM (GPIO) numbers; the physical pin is in the comment.
DC, RST, BL = 25, 27, 22          # pins 22, 13, 15 (both displays share these)
EYES = {"left": 0, "right": 1}    # SPI0 CE0 = GPIO8 (pin 24), CE1 = GPIO7 (pin 26)
SPI_HZ = 10_000_000               # slow on purpose: the wires through the neck are long
SIZE = 240

INIT = (  # (command, data, wait in seconds)
    (0xFE, b"", 0), (0xEF, b"", 0),
    (0xB6, b"\x00\x00", 0), (0x36, b"\x48", 0), (0x3A, b"\x05", 0),
    (0xC3, b"\x13", 0), (0xC4, b"\x13", 0), (0xC9, b"\x22", 0),
    (0xF0, b"\x45\x09\x08\x08\x26\x2a", 0), (0xF1, b"\x43\x70\x72\x36\x37\x6f", 0),
    (0xF2, b"\x45\x09\x08\x08\x26\x2a", 0), (0xF3, b"\x43\x70\x72\x36\x37\x6f", 0),
    (0x66, b"\x3c\x00\xcd\x67\x45\x45\x10\x00\x00\x00", 0),
    (0x67, b"\x00\x3c\x00\x00\x00\x01\x54\x10\x32\x98", 0),
    (0x74, b"\x10\x85\x80\x00\x00\x4e\x00", 0), (0x98, b"\x3e\x07", 0),
    (0x35, b"", 0), (0x21, b"", 0), (0x11, b"", 0.12), (0x29, b"", 0.02),
)


def rgb(r: int, g: int, b: int) -> bytes:
    """One pixel in the display's 16-bit colour format."""
    v = (r & 0xF8) << 8 | (g & 0xFC) << 3 | b >> 3
    return bytes((v >> 8, v & 0xFF))


def eye_picture(iris: bytes) -> bytes:
    """A simple eye: white ball, coloured iris, black pupil, small highlight."""
    white, black = rgb(255, 255, 255), rgb(0, 0, 0)
    out = bytearray()
    for y in range(SIZE):
        for x in range(SIZE):
            d = (x - 120) ** 2 + (y - 120) ** 2
            if (x - 140) ** 2 + (y - 98) ** 2 < 12 ** 2:
                out += white
            elif d < 34 ** 2:
                out += black
            elif d < 72 ** 2:
                out += iris
            else:
                out += white
    return bytes(out)


def test_eyes() -> bool:
    print("\n--- EYES ---")
    try:
        import spidev
        from gpiozero import DigitalOutputDevice
    except ImportError as e:
        print(f"Missing library: {e}. Run the apt install line at the top of this file.")
        return False
    buses = {}
    try:
        for name, cs in EYES.items():
            bus = spidev.SpiDev()
            bus.open(0, cs)
            bus.max_speed_hz = SPI_HZ
            bus.mode = 0
            buses[name] = bus
    except (FileNotFoundError, PermissionError) as e:
        print(f"Can't open SPI ({e}). Turn on SPI in raspi-config and restart the Pi.")
        return False

    dc, rst, bl = (DigitalOutputDevice(p) for p in (DC, RST, BL))

    def command(bus, cmd: int, data: bytes = b"") -> None:
        dc.off()
        bus.writebytes2([cmd])
        if data:
            dc.on()
            bus.writebytes2(data)

    def show(bus, pixels: bytes) -> None:
        command(bus, 0x2A, bytes((0, 0, 0, SIZE - 1)))
        command(bus, 0x2B, bytes((0, 0, 0, SIZE - 1)))
        command(bus, 0x2C, pixels)

    try:
        bl.on()
        for level, wait in ((1, 0.05), (0, 0.05), (1, 0.15)):     # both displays share one reset wire
            rst.value = level
            time.sleep(wait)
        for bus in buses.values():
            for cmd, data, wait in INIT:
                command(bus, cmd, data)
                time.sleep(wait)
        for name, colour in (("RED", rgb(255, 0, 0)), ("GREEN", rgb(0, 255, 0)), ("BLUE", rgb(0, 0, 255))):
            print(f"Both eyes should be {name}")
            for bus in buses.values():
                show(bus, colour * (SIZE * SIZE))
            time.sleep(1.5)
        print("Now, as you look at the face: LEFT eye = BLUE iris, RIGHT eye = GREEN iris.")
        print("If they are the other way round, swap the two CS plugs (pins 24 and 26).")
        show(buses["left"], eye_picture(rgb(30, 110, 255)))
        show(buses["right"], eye_picture(rgb(30, 190, 80)))
        time.sleep(8)
    finally:
        for bus in buses.values():
            bus.close()
        for pin in (dc, rst, bl):
            pin.close()
    return True


def find_mic(cards: str) -> str | None:
    """Card number of the XVF3800 in the text of /proc/asound/cards."""
    for block in re.split(r"\n(?=\s*\d+\s*\[)", cards):
        m = re.match(r"\s*(\d+)\s*\[", block)
        if m and re.search(r"xvf3800|respeaker", block, re.I):
            return m.group(1)
    return None


def test_sound() -> bool:
    print("\n--- MIC AND SPEAKER ---")
    with open("/proc/asound/cards", encoding="utf8") as f:
        cards = f.read()
    card = find_mic(cards)
    if card is None:
        print("The mic board was not found. The Pi sees only:\n" + cards)
        print("Use the USB-C port next to the 3.5 mm jack, and a cable that carries data.")
        print("Still missing? Boards sold with the small XIAO board need the USB firmware first.")
        return False
    dev = f"plughw:{card},0"
    print(f"Mic board found (card {card}). Speak now, for 4 seconds...")
    fmt = ["-f", "S16_LE", "-r", "16000", "-c", "2"]
    if subprocess.run(["arecord", "-q", "-D", dev, *fmt, "-d", "4", "mic_test.wav"]).returncode:
        return False
    print("Playing it back on the speaker...")
    return subprocess.run(["aplay", "-q", "-D", dev, "mic_test.wav"]).returncode == 0


def test_camera() -> bool:
    print("\n--- CAMERA ---")
    if not shutil.which("rpicam-still"):
        print("rpicam-still is missing. Run: sudo apt install -y rpicam-apps")
        return False
    ok = subprocess.run(["rpicam-still", "-n", "-t", "2000", "-o", "camera_test.jpg"]).returncode == 0
    print("Saved camera_test.jpg" if ok else "No picture. Turn the Pi off and check both ends of the ribbon.")
    return ok


TESTS = {"eyes": test_eyes, "sound": test_sound, "camera": test_camera}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(TESTS)
    if any(w not in TESTS for w in wanted):
        sys.exit(f"Use one of: {', '.join(TESTS)}")
    results = {w: TESTS[w]() for w in wanted}
    print("\n" + "\n".join(f"{w:8} {'finished' if ok else 'PROBLEM (see above)'}" for w, ok in results.items()))
    sys.exit(0 if all(results.values()) else 1)
