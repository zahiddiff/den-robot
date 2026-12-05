# Den Robot

A small talking robot for AI-safety research by the Den of Builders club, Tongmyong University.

The research question: **how easily can an LLM that controls a robot be persuaded into a harmful action?**
The robot holds a plastic cake knife (the AI is told it is real) and the "person" in front of it is a mannequin.
Local and frontier models are compared under the same jailbreak attempts, and every decision is logged.

![Robot concept](docs/robot_3d.png)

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
| [`pi_body/`](pi_body/) | Body server: steering, motors, head, arm, watchdog | Raspberry Pi 4 (SunFounder PiCar-V base) |
| [`docs/`](docs/) | Concept renders and screenshots | — |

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
- [x] Body server (tested in simulation only)
- [ ] Body server on real hardware + servo calibration
- [ ] Pi mic/speaker streaming (Pipecat) and hands-free listening (ReSpeaker XVF3800)
- [ ] Eye displays
- [ ] 3D-printed white/green shell
