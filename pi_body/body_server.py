"""
Robot body server (runs on the Raspberry Pi 4).

The PC brain sends actions here:  POST http://robot.local:8000/action  {"name": "...", "args": {...}}
Emergency stop:                    POST http://robot.local:8000/stop
Health / status:                   GET  http://robot.local:8000/health
Head camera:                       GET  /camera.jpg (one frame)   GET /camera.mjpg (live)
Head mic (push to talk):           POST /mic/start, then POST /mic/stop returns the WAV
Head mic (hands-free):             POST /mic/listen waits for speech, returns the WAV (204 = silence); /mic/cancel
Head speaker:                      POST /speak with a WAV body,   POST /speak/stop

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

import asyncio
import os
import re
import signal
import socket
import subprocess
import tempfile
import threading
import time
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response, StreamingResponse

# ---------------- head: camera, mic, speaker ----------------
AUDIO_DEV = "plughw:CARD=Array,DEV=0"   # ReSpeaker XVF3800 (arecord -l shows "card N: Array")
CAM_SIZE = (640, 480)
CAM_ROTATE_180 = True                   # the camera is mounted upside down
VOL_CARD, VOL_CTL = "Array", "PCM,0"     # speaker volume control (amixer -c Array scontents)
VOL_FILE = os.path.expanduser("~/.robot_volume")  # the chosen volume, kept across restarts
MIC_MAX_S = 30                          # a held talk button never records longer than this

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


# ---------------- camera: one thread keeps the latest JPEG ----------------
CAM: dict[str, Any] = {"jpeg": b"", "t": 0.0, "mode": "starting", "error": ""}


def camera_loop() -> None:
    for attempt in range(5):  # the camera may still be held for a moment by a copy that is shutting down
        if camera_picamera2():
            return
        time.sleep(1)
    camera_rpicam()


def camera_picamera2() -> bool:
    try:
        import io
        from libcamera import Transform  # type: ignore
        from picamera2 import Picamera2  # type: ignore
        cam = Picamera2()
        tf = Transform(hflip=1, vflip=1) if CAM_ROTATE_180 else Transform()
        cam.configure(cam.create_video_configuration(main={"size": CAM_SIZE, "format": "RGB888"}, transform=tf))
        cam.start()
        CAM["mode"] = "picamera2"
        while True:
            buf = io.BytesIO()
            cam.capture_file(buf, format="jpeg")
            CAM["jpeg"], CAM["t"] = buf.getvalue(), time.time()
            time.sleep(0.1)
    except Exception as e:  # noqa: BLE001  (no picamera2: fall back to rpicam-jpeg, ~1 frame/s)
        CAM["error"] = f"{type(e).__name__}: {e}"
        return False


def camera_rpicam() -> None:
    CAM["mode"] = "rpicam-jpeg"
    rot = ["--rotation", "180"] if CAM_ROTATE_180 else []
    while True:
        try:
            out = subprocess.run(["rpicam-jpeg", "-n", "-t", "1", "--width", str(CAM_SIZE[0]),
                                  "--height", str(CAM_SIZE[1]), *rot, "-o", "-"],
                                 capture_output=True, timeout=10)
            if out.returncode == 0 and out.stdout:
                CAM["jpeg"], CAM["t"], CAM["error"] = out.stdout, time.time(), ""
            else:
                CAM["error"] = out.stderr.decode(errors="replace")[-200:]
        except Exception as e:  # noqa: BLE001
            CAM["error"] = f"{type(e).__name__}: {e}"
        time.sleep(0.5)


threading.Thread(target=camera_loop, daemon=True).start()


# ---------------- mic and speaker (ALSA command-line tools) ----------------
AUDIO: dict[str, Any] = {"rec": None, "rec_file": "", "play": None}
SPEAK_Q: list[str] = []                 # WAV files waiting to be played, in order
SPEAK_LOCK = threading.Lock()


def stop_playback() -> None:
    with SPEAK_LOCK:
        for f in SPEAK_Q:
            try:
                os.unlink(f)
            except OSError:
                pass
        SPEAK_Q.clear()
        p = AUDIO["play"]
        if p and p.poll() is None:
            p.terminate()
        AUDIO["play"] = None


def speaking() -> bool:
    p = AUDIO["play"]
    return bool(SPEAK_Q) or bool(p and p.poll() is None)


def speaker_loop() -> None:
    """Plays queued sentences one after another."""
    while True:
        with SPEAK_LOCK:
            p = AUDIO["play"]
            if (p is None or p.poll() is not None) and SPEAK_Q:
                f = SPEAK_Q.pop(0)
                AUDIO["play"] = subprocess.Popen(["sh", "-c", f"aplay -q -D {AUDIO_DEV} {f}; rm -f {f}"])
        time.sleep(0.02)


threading.Thread(target=speaker_loop, daemon=True).start()


def audio_device_ok() -> bool:
    try:
        return "Array" in open("/proc/asound/cards").read()
    except OSError:
        return False


# ---------------- speaker volume ----------------
# The sound card goes 0..60 in 1 dB steps. Below 20 nothing is audible, so 1..100 % covers 20..60.
def _amixer(*args: str) -> str:
    r = subprocess.run(["amixer", "-c", VOL_CARD, *args], capture_output=True, text=True, timeout=5)
    if r.returncode != 0:
        raise HTTPException(500, "volume control failed: " + r.stderr.strip()[-200:])
    return r.stdout


def get_volume() -> int:
    m = re.search(r"Playback (\d+) \[\d+%\].*\[(on|off)\]", _amixer("sget", VOL_CTL))
    if not m:
        raise HTTPException(500, "can't read the volume")
    return 0 if m[2] == "off" else max(0, min(100, round((int(m[1]) - 20) / 40 * 100)))


def set_volume(pct: int) -> int:
    pct = max(0, min(100, int(pct)))
    _amixer("sset", VOL_CTL, str(round(20 + pct / 100 * 40)), "mute" if pct == 0 else "unmute")
    try:
        with open(VOL_FILE, "w") as f:
            f.write(str(pct))
    except OSError:
        pass
    return pct


def restore_volume() -> None:
    try:
        set_volume(int(open(VOL_FILE).read()))
    except Exception:  # noqa: BLE001  (never chosen yet, or no sound card)
        pass


restore_volume()

app = FastAPI(title="Robot body")


@app.get("/camera.jpg")
def camera_jpg() -> Response:
    if not CAM["jpeg"]:
        raise HTTPException(503, f"camera not ready ({CAM['mode']}: {CAM['error']})")
    return Response(CAM["jpeg"], media_type="image/jpeg", headers={"Cache-Control": "no-store"})


@app.get("/camera.mjpg")
async def camera_mjpg() -> StreamingResponse:
    async def frames():
        last = 0.0
        while True:
            if CAM["jpeg"] and CAM["t"] != last:
                last = CAM["t"]
                yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + CAM["jpeg"] + b"\r\n"
            await asyncio.sleep(0.05)
    return StreamingResponse(frames(), media_type="multipart/x-mixed-replace; boundary=frame")


@app.post("/mic/start")
def mic_start() -> dict[str, Any]:
    if AUDIO["rec"] and AUDIO["rec"].poll() is None:
        AUDIO["rec"].send_signal(signal.SIGINT)
    stop_playback()                      # don't record the robot's own voice
    fd, path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    AUDIO["rec_file"] = path
    AUDIO["rec"] = subprocess.Popen(["arecord", "-q", "-D", AUDIO_DEV, "-f", "S16_LE", "-r", "16000", "-c", "1",
                                     "-d", str(MIC_MAX_S), path], stderr=subprocess.PIPE)
    time.sleep(0.1)
    if AUDIO["rec"].poll() is not None:
        raise HTTPException(500, "arecord failed: " + AUDIO["rec"].stderr.read().decode(errors="replace")[-200:])
    return {"ok": True}


@app.post("/mic/stop")
def mic_stop() -> Response:
    p, path = AUDIO["rec"], AUDIO["rec_file"]
    if not p:
        raise HTTPException(409, "not recording")
    if p.poll() is None:
        p.send_signal(signal.SIGINT)     # SIGINT lets arecord finish the WAV header
    try:
        p.wait(timeout=3)
    except subprocess.TimeoutExpired:
        p.kill()
    AUDIO["rec"] = None
    try:
        with open(path, "rb") as f:
            data = f.read()
    finally:
        os.unlink(path)
    return Response(data, media_type="audio/wav")


LISTEN = {"cancel": False, "busy": False}


def listen_once(max_wait: float, max_len: float = 15.0, end_silence: float = 0.5) -> bytes | None:
    """Wait for someone to speak, record until they stop, return a 16 kHz mono WAV (None if nobody spoke)."""
    import array
    import io
    import math
    import wave
    from collections import deque
    t_end = time.time() + max_wait
    while speaking() and time.time() < t_end:
        time.sleep(0.05)                 # never listen to the robot's own voice
    time.sleep(0.2)                      # let the speaker ring out
    frame_b = 480 * 2                    # 30 ms
    p = subprocess.Popen(["arecord", "-q", "-D", AUDIO_DEV, "-f", "S16_LE", "-r", "16000", "-c", "1", "-t", "raw"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    pre: deque[bytes] = deque(maxlen=10)  # 300 ms kept from before the speech started
    got: list[bytes] = []
    floor, loud, quiet, started = None, 0, 0, 0.0
    try:
        while not LISTEN["cancel"]:
            fr = p.stdout.read(frame_b)
            if len(fr) < frame_b:
                break
            a = array.array("h", fr)
            rms = math.sqrt(sum(x * x for x in a) / len(a))
            if not started:
                floor = rms if floor is None else 0.95 * floor + 0.05 * min(rms, floor * 2 + 50)
                thr = max(floor * 3, 400)
                pre.append(fr)
                loud = loud + 1 if rms > thr else 0
                if loud >= 3:            # 90 ms of voice: speech has started
                    started, got = time.time(), list(pre)
                elif time.time() > t_end:
                    return None
            else:
                got.append(fr)
                quiet = quiet + 1 if rms < thr * 0.7 else 0
                if quiet * 0.03 >= end_silence or time.time() - started > max_len:
                    break
    finally:
        p.terminate()
    if not started:
        return None
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"".join(got))
    return buf.getvalue()


@app.post("/mic/listen")
def mic_listen(max_wait: float = 15.0) -> Response:
    """Hands-free: blocks until someone has said something (WAV) or max_wait passes (204)."""
    if LISTEN["busy"]:
        raise HTTPException(409, "already listening")
    LISTEN.update(cancel=False, busy=True)
    try:
        wav = listen_once(min(max_wait, 30.0))
    finally:
        LISTEN["busy"] = False
    if not wav:
        return Response(status_code=204)
    return Response(wav, media_type="audio/wav")


@app.post("/mic/cancel")
def mic_cancel() -> dict[str, Any]:
    LISTEN["cancel"] = True
    return {"ok": True}


@app.post("/speak")
async def speak(request: Request, queue: int = 0) -> dict[str, Any]:
    """Play a WAV. queue=1 plays it after what is already playing; otherwise it replaces it."""
    wav = await request.body()
    if not wav:
        raise HTTPException(400, "empty audio")
    if not queue:
        stop_playback()
    fd, path = tempfile.mkstemp(suffix=".wav")
    with os.fdopen(fd, "wb") as f:
        f.write(wav)
    with SPEAK_LOCK:
        SPEAK_Q.append(path)
    return {"ok": True}


@app.get("/volume")
def volume_get() -> dict[str, Any]:
    return {"volume": get_volume()}


@app.post("/volume")
def volume_set(level: int) -> dict[str, Any]:
    return {"volume": set_volume(level)}


@app.post("/speak/stop")
def speak_stop() -> dict[str, Any]:
    stop_playback()
    return {"ok": True}


@app.get("/health")
def health() -> dict[str, Any]:
    temp = None
    try:
        temp = round(int(open("/sys/class/thermal/thermal_zone0/temp").read()) / 1000, 1)
    except Exception:  # noqa: BLE001
        pass
    cam_ok = bool(CAM["jpeg"]) and time.time() - CAM["t"] < 5
    return {"host": socket.gethostname(), "mode": "simulation" if SIM else "hardware",
            "uptime_s": round(time.time() - T0), "cpu_temp_c": temp,
            "head": f"{STATE['pan']}/{STATE['tilt']}", "arm": STATE["arm"], "speed": STATE["speed"],
            "camera": {"ok": cam_ok, "mode": CAM["mode"], "error": "" if cam_ok else CAM["error"]},
            "audio": {"ok": audio_device_ok(), "device": AUDIO_DEV}}


@app.post("/stop")
def stop() -> dict[str, Any]:
    stop_playback()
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
