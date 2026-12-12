from nexus.pipeline import NexusPipeline

def test_demo_pipeline_caches_known_command(tmp_path):
    config = {
        "audio": {"sample_rate": 16000, "frame_ms": 25, "hop_ms": 10,
                  "n_mels": 40, "n_fft": 512, "capture_seconds": 1.0, "channels": 1},
        "wake_word": {"model_path": str(tmp_path / "missing.tflite"),
                      "threshold": 0.70, "demo_mode": True, "output_index": 0,
                      "phrase": "hey nexus"},
        "cache": {"database": str(tmp_path / "cache.sqlite3")},
        "cloud": {"enabled": False, "endpoint_env": "NEXUS_ASR_ENDPOINT",
                  "token_env": "NEXUS_ASR_TOKEN", "timeout_seconds": 2},
    }
    app = NexusPipeline(config)
    assert app.process_text_command("turn on light") == "The light is ON. (Simulated local action)"
    assert app.cache.get("turn on light")[0] == "light_on"
