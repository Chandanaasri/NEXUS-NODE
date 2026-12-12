"""Speech command transcription integration points."""
import io
import wave
import numpy as np

def encode_wav(audio, sample_rate=16000):
    """Encode float mono audio as 16-bit PCM WAV bytes."""
    samples = np.asarray(audio, dtype=np.float32).reshape(-1)
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm.tobytes())
    return buffer.getvalue()

class OfflineCommandASR:
    """Placeholder interface for a team-selected offline ASR engine.

    Implement transcribe(audio, sample_rate) using the offline engine selected
    for the Raspberry Pi deployment. No engine/model was specified in the PPT.
    """
    def transcribe(self, audio, sample_rate=16000):
        raise NotImplementedError(
            "Choose and integrate an offline ASR engine for command transcription."
        )
