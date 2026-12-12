"""Audio capture and framing utilities."""
import numpy as np

def to_mono(samples):
    """Convert mono/stereo input into a flat float32 mono signal."""
    audio = np.asarray(samples, dtype=np.float32)
    if audio.ndim == 2:
        audio = audio.mean(axis=1)
    if audio.ndim != 1:
        raise ValueError("Audio must be a 1-D mono or 2-D multi-channel array")
    return np.clip(audio, -1.0, 1.0)

def frame_signal(signal, sample_rate=16000, frame_ms=25, hop_ms=10):
    """Split audio into overlapping frames."""
    audio = to_mono(signal)
    frame_size = int(sample_rate * frame_ms / 1000)
    hop_size = int(sample_rate * hop_ms / 1000)
    if sample_rate <= 0 or frame_size <= 0 or hop_size <= 0:
        raise ValueError("Sample rate, frame size and hop size must be positive")
    if len(audio) < frame_size:
        audio = np.pad(audio, (0, frame_size - len(audio)))
    frame_count = 1 + (len(audio) - frame_size) // hop_size
    return np.stack([audio[i * hop_size:i * hop_size + frame_size]
                     for i in range(frame_count)]).astype(np.float32)

def capture_audio(seconds, sample_rate=16000, channels=1, device=None):
    """Capture audio from the default or selected input device."""
    try:
        import sounddevice as sd
    except ImportError as exc:
        raise RuntimeError("sounddevice is required for microphone capture") from exc
    if seconds <= 0:
        raise ValueError("Capture duration must be positive")
    recording = sd.rec(int(seconds * sample_rate), samplerate=sample_rate,
                       channels=channels, dtype="float32", device=device)
    sd.wait()
    return to_mono(recording)
