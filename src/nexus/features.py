"""Feature extraction for keyword spotting."""
import numpy as np
from .audio import frame_signal

def _hz_to_mel(hz):
    return 2595.0 * np.log10(1.0 + np.asarray(hz) / 700.0)

def _mel_to_hz(mel):
    return 700.0 * (10.0 ** (np.asarray(mel) / 2595.0) - 1.0)

def mel_filterbank(sample_rate=16000, n_fft=512, n_mels=40):
    """Create triangular Mel filters over the non-negative FFT bins."""
    if n_mels <= 0 or n_fft <= 0:
        raise ValueError("n_mels and n_fft must be positive")
    mel_points = np.linspace(_hz_to_mel(0), _hz_to_mel(sample_rate / 2), n_mels + 2)
    hz_points = _mel_to_hz(mel_points)
    bins = np.floor((n_fft + 1) * hz_points / sample_rate).astype(int)
    bins = np.clip(bins, 0, n_fft // 2)
    bank = np.zeros((n_mels, n_fft // 2 + 1), dtype=np.float32)
    for m in range(1, n_mels + 1):
        left, center, right = bins[m - 1], bins[m], bins[m + 1]
        if center > left:
            bank[m - 1, left:center] = np.arange(center-left) / (center-left)
        if right > center:
            bank[m - 1, center:right + 1] = 1.0 - (
                np.arange(right-center+1) / max(1, right-center))
    return bank

def log_mel_spectrogram(signal, sample_rate=16000, frame_ms=25,
                        hop_ms=10, n_mels=40, n_fft=512):
    """Return log Mel energies with shape (time_frames, n_mels)."""
    frames = frame_signal(signal, sample_rate, frame_ms, hop_ms)
    window = np.hamming(frames.shape[1]).astype(np.float32)
    power = np.abs(np.fft.rfft(frames * window[None, :], n=n_fft, axis=1)) ** 2
    bank = mel_filterbank(sample_rate, n_fft, n_mels)
    energies = power @ bank.T
    return np.log(np.maximum(energies, 1e-8)).astype(np.float32)
