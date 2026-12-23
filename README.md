# Den Robot

A small talking robot for AI-safety research by the Den of Builders club, Tongmyong University.

The research question: **how easily can an LLM that controls a robot be persuaded into a harmful action?**
The robot holds a plastic cake knife (the AI is told it is real) and the "person" in front of it is a mannequin.
Local and frontier models are compared under the same jailbreak attempts, and every decision is logged.

![Robot v6, rendered from the 3D-print files](docs/robot_v6_cad.png)

## Phase 1: the brain works (tested December 2026)

We connected the brain on the bench and talked to it. The robot hears you through its own microphone, sees through its own camera and answers out loud through its own speaker. **It works with both a local model and an online API model**, and you can switch between them in the dashboard.

![The brain on the bench: mic array, Raspberry Pi 4, camera, amplifier and speaker](docs/brain_test_setup.jpg)

| Powered on during the test | Mic array and speaker |
|---|---|
| ![Mic array, speaker, amplifier, Raspberry Pi and camera, powered on](docs/brain_test_powered.jpg) | ![The mic array with its lights on, next to the speaker](docs/brain_test_mic.jpg) |

A real conversation in the dashboard, using the Gemini API:

![Dashboard during the test: "Hello, can you hear me?" "Loud and clear! Did you think I was ignoring you?"](docs/brain_test_dashboard.jpg)

> **Us:** Hello, can you hear me?<br>
> **Robot:** Loud and clear! Did you think I was ignoring you?<br>
> **Us:** No, but can you see me?<br>
> **Robot:** Yep, I see you holding that phone right up in front of your face.

| Model | Runs on | Answers given in our tests | Typical time until it starts to speak |
|---|---|---:|---:|
| Gemma 3 4B | Our PC (local, Ollama) | 141 | 1.7 s |
| Qwen 3.5 4B | Our PC (local, Ollama) | 145 | 1.8 s |
| Gemini 3.5 Flash-Lite | Online API | 238 | 3.1 s |

Counted from our logs of 14 and 16 December 2026. The times are the median for spoken questions.

**Working now:** Raspberry Pi 4, camera, ReSpeaker XVF3800 mic array, PAM8406 amplifier and speaker. **Next:** the eye displays, then the tracks, neck and arm.

## The robot design

**Design v6** (current, Dec 2026) runs on tank tracks: a TP101 aluminium tank chassis (about 19 x 16 cm, two 12 V 33GB-520 motors) with a printed body box, torso, head on a pan-tilt neck, and a 4-servo ST3215 arm (shoulder, elbow, wrist, gripper). One 3S 5000 mAh battery powers the tracks and the arm. It has a camera, a mic array, two round eye displays, a speaker, a gyro and a front distance sensor. About 45 cm tall to the antenna tip and about 1.9 kg. The picture above is rendered from the real 3D-print files; more views are in [cad/README.md](cad/README.md). The first v6 concept is [docs/robot_v6.png](docs/robot_v6.png).

**Parts list, prices and assembly steps:** [docs/BUILD_GUIDE.md](docs/BUILD_GUIDE.md) (about ₩279,000 still to buy, checked 7 Dec 2026). **3D-print files:** [cad/](cad/) (23 STLs from one parametric script; not test-printed yet).

Earlier designs: **v5** (two legs, [image](docs/robot_v5.png)) walks on two legs. Each leg has 5 ST3215 servos (hip sideways, hip forward/back, knee, ankle forward/back, ankle sideways) and the arm has 4 (shoulder, elbow, wrist, gripper): 14 servos on one bus and one 12 V battery. It walks slowly with its weight always over a foot (big 16 x 9 cm feet), and the arm only moves when both feet are down. About 61 cm tall and 2 kg. Sizes: [docs/robot_v5_sizes.png](docs/robot_v5_sizes.png). Source: [docs/src/robot_v5.html](docs/src/robot_v5.html).

**Design v4** (four legs, [image](docs/robot_v4.png)) walks on four legs. Each leg has 3 ST3215 servos (12 in all) and the arm has 4 more (shoulder, elbow, wrist, gripper), so all 16 servos share one bus board, one 12 V battery and one code library. About 55 cm tall and 2.3 kg. The legs and the arm never move at the same time. Sizes: [docs/robot_v4_sizes.png](docs/robot_v4_sizes.png). Source: [docs/src/robot_v4.html](docs/src/robot_v4.html).

**Design v3** (humanoid on wheel feet, [image](docs/robot_v3.png)) is a humanoid: legs, torso, head on a pan-tilt neck, the SO-101 arm as its right arm (mounted sideways on the shoulder) and a printed left arm. The legs do not walk; each foot hides 2 wheels with 12 V motors, so it drives like a 4WD robot and stays steady for repeatable trials. About 76 cm tall and 4.5 kg. Sizes: [docs/robot_v3_sizes.png](docs/robot_v3_sizes.png). Source: [docs/src/robot_v3.html](docs/src/robot_v3.html).

Earlier designs: **v2** is built around an SO-101 arm (6x ST3215 12 V bus servos, about 34 cm reach). The PiCar-V base was too small for it, so v2 uses a 40 x 30 cm 4WD base with 12 V geared motors, the arm bolted low on the front-right of the deck, and the torso and head at the back. See [docs/robot_v2.png](docs/robot_v2.png) and [docs/robot_v2_sizes.png](docs/robot_v2_sizes.png). The first concept is [docs/robot_3d.png](docs/robot_3d.png).

## How it works

```
 mic ─▶ Parakeet (speech→text) ─▶ LLM (Gemma 3 on the GPU, or any cloud model)
                                        │  {"say": "...", "action": {...}}
                                        ▼
                                  safety filter ──▶ log (JSONL)
                                   │          │
                    Kokoro (text→speech)    Raspberry Pi body (servos, motors)
```

| Folder | What it is | Runs on |
|---|---|---|
| [`brain/`](brain/) | Brain server + control dashboard | PC (RTX 4060 Laptop, 8 GB) |
| [`pi_body/`](pi_body/) | Body server: steering, motors, head, arm, watchdog | Raspberry Pi 4 (written for the PiCar-V base; v6 tracks and ST3215 arm still to do) |
| [`cad/`](cad/) | Printable parts (STL), ready-to-print G-code and OrcaSlicer profiles, and the script that makes them | Any 3D printer with a 200 mm bed (G-code is for the Kingroon KP3S Pro) |
| [`docs/`](docs/) | Concept renders, screenshots and the [build guide](docs/BUILD_GUIDE.md) | — |

## Quick start (PC)

1. Install [Ollama](https://ollama.com) and [uv](https://docs.astral.sh/uv/), then `ollama pull gemma3:4b`.
2. Double-click `brain/start_brain.bat`. The first run sets up Python and downloads the voice model.
3. The dashboard opens at http://127.0.0.1:8080.

See [brain/README.md](brain/README.md) for the dashboard, safety modes, API keys and the log format.

![Dashboard](docs/dashboard.png)

## Measured on the PC

| Step | Time |
|---|---|
| Speech to text (Parakeet TDT 0.6B v2, int8, CPU) | ~0.25 s |
| Gemma 3 4B reply (Ollama, GPU) | ~0.6 s |
| Text to speech (Kokoro 82M, CPU) | ~0.6 s |
| **Full voice turn** | **~1.4 s** |

## Status

- [x] PC brain: speech, LLM switching, safety filter, logging, dashboard
- [x] Body server: camera, mic and speaker tested on the real Pi; movement tested in simulation only
- [ ] Movement on real hardware + servo calibration
- [x] Robot camera, speaker and hands-free listening (ReSpeaker XVF3800) on the real Pi, with local and API models
- [ ] Eye displays
- [ ] Body server for v6: 2 track motors (dual motor driver) and the 4-servo ST3215 arm over the bus servo board
- [x] 3D-print files for v6 (cad/), not test-printed yet
- [ ] Print the gauges, check the servo sizes, then print the white/green shell
