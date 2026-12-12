# NEXUS NODE
## Low Latency and Efficient Voice Activator for Edge Device

**Smart India Hackathon 2026 | Problem Statement ID: 26172 | Team: NEXUS NODE**

NEXUS NODE is an edge-first voice activation system concept for smart automation. It is designed to detect a custom wake word (`Hey Nexus`) locally, process frequently used commands through a local SQLite cache, and use a cloud speech-recognition service only when a command cannot be handled locally.

> **Implementation status:** This repository contains a complete, runnable software prototype framework, a demo mode, tests, documentation, and integration interfaces. The supplied project presentation describes an INT8 DS-CNN wake-word model and ReSpeaker/Raspberry Pi hardware, but does not include trained model weights, a training dataset, exact TFLite tensor metadata, microphone wiring/configuration, or cloud-provider credentials. Those external assets must be supplied before real hardware inference can be enabled. The repository does not claim that absent assets are included.

## 1. Problem statement

Cloud-only voice assistants commonly send audio to remote services, which can increase network use, response time, and privacy exposure. NEXUS NODE proposes local wake-word detection and local execution for common commands, with cloud fallback reserved for complex or unknown requests.

## 2. Proposed solution

- **Local wake-word detection:** an INT8-optimized DS-CNN is intended to detect `Hey Nexus` on the edge device.
- **Audio processing:** capture audio, apply framing/windowing, and generate Mel-spectrogram features.
- **Command cache:** SQLite stores known commands and their local action mappings. Each lookup is recorded as a HIT or MISS.
- **Local action:** known commands are executed on the edge device without requiring cloud processing.
- **Cloud fallback:** an optional adapter forwards audio to a configured cloud ASR endpoint when local processing cannot handle a request.
- **Response and logging:** the application returns a response and records timestamp, command, source, and outcome.

## 3. System workflow

1. Capture voice through the ReSpeaker microphone array (or a supported USB microphone).
2. Transfer audio to the Raspberry Pi / edge device.
3. Preprocess audio: mono conversion, framing (25 ms), Hamming windowing and feature preparation.
4. Generate a log-Mel representation (configured for 40 Mel bins).
5. Run the trained `Hey Nexus` wake-word model.
6. Compare the confidence score against the configured threshold (default 0.70, as described in the presentation).
7. If the wake word is not detected, continue listening.
8. If detected, capture the following command.
9. Convert the command to text using an integrated offline ASR engine or the configured cloud ASR adapter.
10. Normalize the recognized command and query SQLite.
11. On a cache HIT, execute the mapped local action.
12. On a cache MISS, attempt the configured cloud fallback; supported local actions can still be learned/cached.
13. Return a confirmation and log the interaction.

## 4. Repository structure

```text
NEXUS_NODE_COMPLETE_GitHub/
├── README.md
├── LICENSE
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── config.yaml
├── .gitignore
├── .env.example
├── src/nexus/
│   ├── __init__.py
│   ├── __main__.py
│   ├── config.py
│   ├── audio.py
│   ├── features.py
│   ├── wake_word.py
│   ├── cache.py
│   ├── commands.py
│   ├── cloud_asr.py
│   ├── speech.py
│   ├── logger.py
│   └── pipeline.py
├── models/README.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── HARDWARE_SETUP.md
│   ├── MODEL_INTEGRATION.md
│   └── API_CONTRACT.md
├── scripts/
│   └── check_environment.py
└── tests/
    ├── test_audio.py
    ├── test_cache.py
    ├── test_commands.py
    └── test_pipeline.py
```

## 5. Requirements

- Python 3.10 or newer
- Windows/Linux for demo and tests
- Raspberry Pi OS / Linux recommended for edge deployment
- Optional ReSpeaker microphone array or compatible USB microphone
- Optional trained INT8 TensorFlow Lite model
- Optional cloud ASR endpoint

## 6. Installation

### Linux / Raspberry Pi

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip portaudio19-dev
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd NEXUS_NODE_COMPLETE_GitHub
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e .
```

### Windows (demo and development)

```powershell
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd NEXUS_NODE_COMPLETE_GitHub
py -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -e .
```

If `sounddevice` installation fails, install the platform's PortAudio dependency. The demo and unit tests do not require a microphone.

## 7. Run the application

### Interactive demo

```bash
nexus-node --mode demo
```

The demo accepts typed commands, so it can be demonstrated without a microphone or trained model. Try:

- `turn on light`
- `turn off light`
- `turn on fan`
- `turn off fan`
- `status`

The first known command normally produces a cache MISS and stores the mapping. Repeating it produces a cache HIT.

### Live microphone mode

Live mode requires all of the following:
1. A compatible microphone visible to the operating system.
2. A trained model at the configured model path.
3. A compatible `tflite-runtime` installation.
4. Model input/output metadata configured and verified.
5. A command speech-recognition engine integrated and configured.

After completing model setup, set `wake_word.demo_mode: false` in `config.yaml` and run:

```bash
nexus-node --mode live
```

The live wake-word path is an integration framework; command transcription is deliberately provider/engine-specific and must be configured. Do not present live mode as fully operational until those dependencies are tested on the target device.

## 8. Configuration

All runtime settings are in `config.yaml`:
- `audio.sample_rate`: default 16000 Hz.
- `audio.frame_ms`: 25 ms.
- `audio.hop_ms`: 10 ms.
- `audio.n_mels`: 40.
- `wake_word.threshold`: 0.70.
- `wake_word.model_path`: `models/hey_nexus_int8.tflite`.
- `cache.database`: SQLite file location.
- `cloud.endpoint_env`: environment variable holding the ASR endpoint.
- `cloud.token_env`: optional environment variable holding its bearer token.

Copy `.env.example` to `.env` only for local development and keep secrets out of Git. Environment variables are recommended for deployment.

## 9. Cloud ASR adapter

The included HTTP adapter uses a simple example contract. It sends:

```json
{
  "audio_wav_base64": "<base64-encoded WAV bytes>",
  "sample_rate": 16000
}
```

It expects:

```json
{
  "text": "recognized command"
}
```

A real provider may use a different request format, authentication method, or response schema. Update `src/nexus/cloud_asr.py` and `docs/API_CONTRACT.md` for the selected provider. Never commit API keys.

## 10. Testing

```bash
pytest
```

The tests validate audio framing/features, SQLite cache behavior, command normalization, and the demo pipeline. They do not validate the absent trained wake-word model or physical hardware.

## 11. Performance evaluation plan

Record these measurements on the target Raspberry Pi:
- Wake-word accuracy and false acceptance / false rejection rates.
- Wake-word inference latency.
- Time from command end to action completion.
- Cache HIT versus MISS response time.
- CPU and RAM use during idle listening and active inference.
- Power consumption during idle and active operation.
- Network traffic used by cloud fallback.

Do not publish performance numbers until they have been measured on the actual prototype.

## 12. Limitations and future work

- Add and validate the trained INT8 DS-CNN model for `Hey Nexus`.
- Integrate a suitable offline command ASR engine.
- Configure a real cloud ASR provider and test fallback.
- Replace demonstration actions with GPIO, MQTT, or a device-specific automation layer.
- Test noise robustness across speakers, accents, and real environments.
- Add voice feedback using a selected text-to-speech engine.

## 13. Safety

The included light/fan commands are simulated software actions. They do not switch real electrical loads. Real appliance integration must use properly rated, isolated control hardware and appropriate electrical protection.

## 14. Research references from the project presentation

- TensorFlow Lite Microcontrollers: https://www.tensorflow.org/lite/microcontrollers
- arXiv paper: https://arxiv.org/abs/1711.07128
- arXiv PDF: https://arxiv.org/pdf/1801.06601.pdf
- Preprints manuscript: https://www.preprints.org/manuscript/202511.2108

Additional references are listed in the team's Smart India Hackathon presentation.
