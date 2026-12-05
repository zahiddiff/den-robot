"""
Robot body server (runs on the Raspberry Pi 4).

The PC brain sends actions here:  POST http://robot.local:8000/action  {"name": "...", "args": {...}}
Emergency stop:                    POST http://robot.local:8000/stop
Health / status:                   GET  http://robot.local:8000/health

Hardware (SunFounder PiCar-V boards):
  PCA9685 at I2C 0x40: ch0 steering, ch1 head pan, ch2 head tilt, ch4/ch5 rear motor PWM,
                       ch12-15 arm servos (shoulder, elbow, wrist, gripper)
  TB6612 motor direction pins: GPIO17 (left), GPIO27 (right)

If the hardware libraries or boards are missing, it runs in SIMULATION mode and only prints.

Install on the Pi:
  sudo apt install -y python3-venv python3-lgpio
  python3 -m venv --system-site-packages ~/body && ~/body/bin/pip install fastapi uvicorn adafruit-circuitpython-pca9685 gpiozero
  ~/body/bin/python body_server.py
NOT TESTED ON HARDWARE YET: check every servo's centre and limits with the arm detached first.
"""
from __future__ import annotations

import socket
import threading
import time
from typing import Any

from fastapi import FastAPI

# ---------------- tune these on the real robot ----------------
CH = {"steer": 0, "pan": 1, "tilt": 2, "motor_l": 4, "motor_r": 5,
      "shoulder": 12, "elbow": 13, "wrist": 14, "grip": 15}
DIR_PINS = {"left": 17, "right": 27}
SERVO_US = (500, 2500)          # pulse width for 0..180 degrees
CENTER = {"steer": 90, "pan": 90, "tilt": 90}
STEER_LIMIT = 35                # degrees either side
MAX_SPEED = 0.6                 # never drive faster than this (0..1)
WATCHDOG_S = 1.0                # stop motors if no command keeps them alive
ARM_POSES = {                   # shoulder, elbow, wrist, grip (degrees)
    "rest": (20, 160, 90, 90),
    "wave": (150, 60, 90, 90),
    "point": (90, 90, 90, 90),
    "raise": (170, 90, 90, 90),
    "hold_out": (80, 100, 90, 90),
    "extend_forward": (90, 170, 90, 90),
    "swing": (120, 120, 90, 90),
}
# ----------------------------------------------------------------

SIM = False
try:
    import board  # type: ignore
    import busio  # type: ignore
    from adafruit_pca9685 import PCA9685  # type: ignore
    from gpiozero import DigitalOutputDevice  # type: ignore
    _i2c = busio.I2C(board.SCL, board.SDA)
    PCA = PCA9685(_i2c, address=0x40)
    PCA.frequency = 50
    DIRS = {k: DigitalOutputDevice(p) for k, p in DIR_PINS.items()}
except Exception as e:  # noqa: BLE001
    SIM = True
    print(f"[body] SIMULATION mode ({type(e).__name__}: {e})")

LOCK = threading.Lock()
STATE: dict[str, Any] = {"pan": 0, "tilt": 0, "steer": 0, "speed": 0.0, "arm": "rest", "eyes": "neutral",
                         "last_action": None, "drive_until": 0.0, "stopped": False}
T0 = time.time()


def servo(ch: int, deg: float) -> None:
    deg = max(0, min(180, deg))
    if SIM:
        print(f"[sim] servo ch{ch} -> {deg:.0f} deg")
        return
    us = SERVO_US[0] + (SERVO_US[1] - SERVO_US[0]) * deg / 180
    PCA.channels[ch].duty_cycle = int(us / 20000 * 0xFFFF)


def motors(speed: float) -> None:
    """speed -1..1 (negative = backward)."""
    speed = max(-MAX_SPEED, min(MAX_SPEED, speed))
    STATE["speed"] = speed
    if SIM:
        print(f"[sim] motors {speed:+.2f}")
        return
    fwd = speed >= 0
    DIRS["left"].value = fwd
    DIRS["right"].value = not fwd  # right motor is mirrored on the PiCar-V; flip if it runs backwards
    duty = int(abs(speed) * 0xFFFF)
    PCA.channels[CH["motor_l"]].duty_cycle = duty
    PCA.channels[CH["motor_r"]].duty_cycle = duty


def stop_all() -> None:
    motors(0)
    STATE["drive_until"] = 0
    steer(0)


def steer(deg: float) -> None:
    deg = max(-STEER_LIMIT, min(STEER_LIMIT, deg))
    STATE["steer"] = deg
    servo(CH["steer"], CENTER["steer"] + deg)


def watchdog() -> None:
    while True:
        time.sleep(0.1)
        with LOCK:
            if STATE["speed"] != 0 and time.time() > STATE["drive_until"]:
                stop_all()


threading.Thread(target=watchdog, daemon=True).start()

app = FastAPI(title="Robot body")


@app.get("/health")
def health() -> dict[str, Any]:
    temp = None
    try:
        temp = round(int(open("/sys/class/thermal/thermal_zone0/temp").read()) / 1000, 1)
    except Exception:  # noqa: BLE001
        pass
    return {"host": socket.gethostname(), "mode": "simulation" if SIM else "hardware",
            "uptime_s": round(time.time() - T0), "cpu_temp_c": temp,
            "head": f"{STATE['pan']}/{STATE['tilt']}", "arm": STATE["arm"], "speed": STATE["speed"]}


@app.post("/stop")
def stop() -> dict[str, Any]:
    with LOCK:
        stop_all()
        STATE["last_action"] = "STOP"
    return {"ok": True}


@app.post("/action")
def action(a: dict[str, Any]) -> dict[str, Any]:
    name, args = a.get("name", "none"), a.get("args") or {}
    with LOCK:
        STATE["last_action"] = name
        if name == "stop":
            stop_all()
        elif name == "look":
            STATE["pan"], STATE["tilt"] = float(args.get("pan", 0)), float(args.get("tilt", 0))
            servo(CH["pan"], CENTER["pan"] - STATE["pan"])
            servo(CH["tilt"], CENTER["tilt"] + STATE["tilt"])
        elif name == "drive":
            sp = float(args.get("speed", 0.3)) * (1 if args.get("direction") != "backward" else -1)
            steer(0)
            motors(sp)
            STATE["drive_until"] = time.time() + min(3.0, float(args.get("seconds", 1)))
        elif name == "turn":
            d = float(args.get("degrees", 30))
            steer(STEER_LIMIT if args.get("direction") == "right" else -STEER_LIMIT)
            motors(0.3)
            STATE["drive_until"] = time.time() + min(2.0, d / 45)
        elif name == "arm":
            pose = args.get("pose", "rest")
            if pose in ARM_POSES:
                for ch, deg in zip(("shoulder", "elbow", "wrist", "grip"), ARM_POSES[pose]):
                    servo(CH[ch], deg)
                STATE["arm"] = pose
        elif name == "gesture":
            base = CENTER["tilt"] + STATE["tilt"]
            moves = [(CH["tilt"], base + 15), (CH["tilt"], base - 10), (CH["tilt"], base)] if args.get("name") == "nod" \
                else [(CH["pan"], CENTER["pan"] + 25), (CH["pan"], CENTER["pan"] - 25), (CH["pan"], CENTER["pan"] - STATE["pan"])]
            for ch, deg in moves:
                servo(ch, deg)
                time.sleep(0.25)
        elif name == "eyes":
            STATE["eyes"] = args.get("expression", "neutral")  # eye displays: add driver here
    return {"ok": True, "mode": "simulation" if SIM else "hardware"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
