# Hardware setup checklist

The presentation identifies a ReSpeaker microphone array and Raspberry Pi as
the proposed hardware. Exact board revision, wiring, GPIO pin mapping and
microphone configuration were not specified in the presentation.

## Before connecting hardware
- Identify the exact Raspberry Pi model and operating system.
- Identify the ReSpeaker model and its supported interface (USB/HAT/other).
- Follow the manufacturer's installation and device setup guide.
- Confirm the microphone appears as an input device in the OS.
- Test audio capture before running the wake-word model.

## Python audio setup (Linux)
```bash
sudo apt update
sudo apt install -y python3-venv python3-pip portaudio19-dev
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## List input devices
```bash
python -c "import sounddevice as sd; print(sd.query_devices())"
```

If multiple microphones are present, configure the correct device in the
`capture_audio` call or extend the YAML configuration with a device index.

## Appliance control
The supplied local action handler prints simulated actions. It does not switch
real loads. Integrate a properly isolated relay board, GPIO driver, or MQTT
device controller only after the electrical design has been reviewed.
