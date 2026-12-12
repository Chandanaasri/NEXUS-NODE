import numpy as np
from nexus.audio import frame_signal, to_mono
from nexus.features import log_mel_spectrogram

def test_stereo_to_mono():
    stereo = np.array([[1.0, -1.0], [0.5, 0.5]], dtype=np.float32)
    result = to_mono(stereo)
    assert result.shape == (2,)
    assert np.allclose(result, [0.0, 0.5])

def test_frame_signal_returns_overlapping_frames():
    audio = np.zeros(16000, dtype=np.float32)
    frames = frame_signal(audio, 16000, 25, 10)
    assert frames.shape[1] == 400
    assert frames.shape[0] > 1

def test_log_mel_shape():
    audio = np.random.default_rng(1).normal(0, 0.01, 16000).astype(np.float32)
    features = log_mel_spectrogram(audio, 16000, 25, 10, 40, 512)
    assert features.ndim == 2
    assert features.shape[1] == 40
