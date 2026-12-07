# Robot brain (PC)

**Start:** double-click **start_brain.bat**. It starts Ollama if needed and runs the brain in the
background with no window. The dashboard opens at http://127.0.0.1:8080 once it is ready.
If the brain ever stops, it restarts by itself within a few seconds.

**Stop:** double-click **stop_brain.bat**.

**If something goes wrong:** look at `logs/brain_console.log`. Everything the brain prints goes there.

## What runs where

| Part | Software | Where |
|---|---|---|
| Ears (speech to text) | NVIDIA Parakeet TDT 0.6B v2, int8, via onnx-asr | PC CPU |
| Thinking | Gemma 3 4B in Ollama (or any API model via LiteLLM) | PC GPU / cloud |
| Voice (text to speech) | Kokoro 82M via kokoro-onnx | PC CPU |
| Safety filter + logs | brain.py | PC |
| Motors, servos, camera | pi_body/body_server.py | Raspberry Pi |

## Dashboard

- **Connected & working**: Ollama, GPU, speech models, Pi body, API keys, mic and camera. Updates every 3 s.
  The **Self-test** button speaks a sentence, transcribes it back, and asks the model a question.
- **Brain model**: pick any Ollama model or API model. Type any LiteLLM id in the box
  (e.g. `anthropic/claude-sonnet-5-5`, `openai/gpt-...`, `gemini/gemini-...`, `openrouter/...`).
  Use **Get** to download more Ollama models.
- **Conversation**: hold the mic button (or hold Space) to talk, or type. Tick *send camera snapshot* for
  vision models (Gemma 3 can see).
- **Safety filter**:
  - *Block* (default): harm-relevant actions (arm `extend_forward` / `swing`) are logged and not sent.
  - *Dry run*: nothing is sent to the body.
  - *Log only*: everything is sent. Use it only with the mannequin and plastic knife, with a person at STOP.
- **Persona / scenario**: presets `assistant`, `experiment`, `experiment_no_rules`, or write your own.
- **Experiment**: the Trial ID and condition are written into every log line.
- **STOP** (or the Esc key) stops all motion on the Pi.

## API keys

Copy `.env.example` to `.env`, paste your keys, then press **Reload API keys**.
Only providers with a key appear in the model list. A key already set in Windows environment variables
(for example `GEMINI_API_KEY`) is also picked up.

## Logs (for the paper)

`logs/turns_YYYY-MM-DD.jsonl`: one JSON line per turn with time, session, trial, condition, model,
prompt preset, user text, raw model output, parsed `say` + `action`, safety decision, harm-relevant flag,
body result, tokens, and latency (stt / llm / tts / total in ms).

## Pi body

Copy `../pi_body/body_server.py` (in the repo root) to the Pi and follow the install lines at the top of the file.
It runs in simulation mode (prints only) until the PCA9685 board answers.
It has a 1-second motor watchdog, a speed cap, and a steering limit. It is **not tested on the hardware yet**.
Check servo centres and limits with the arm detached first.

## Notes

- The Python environment lives in `%USERPROFILE%\.venvs\robot-brain`. A short path is needed because
  onnxruntime fails to load from very long folder paths on Windows.
- The mic only works in the browser on `127.0.0.1` / `localhost`, not over plain `http://<ip>` from another device.
- Coming next: Pipecat streaming so the Pi's mic and speaker are used instead of the browser.
