"""Generic HTTP cloud ASR adapter; adapt payload for the selected provider."""
import base64
import os
import requests

class CloudASR:
    def __init__(self, endpoint_env="NEXUS_ASR_ENDPOINT",
                 token_env="NEXUS_ASR_TOKEN", timeout=30):
        self.endpoint = os.getenv(endpoint_env)
        self.token = os.getenv(token_env)
        self.timeout = int(timeout)

    @property
    def configured(self):
        return bool(self.endpoint)

    def transcribe(self, wav_bytes, sample_rate=16000):
        if not self.endpoint:
            raise RuntimeError("Cloud ASR is not configured: endpoint environment variable is empty.")
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        payload = {
            "audio_wav_base64": base64.b64encode(wav_bytes).decode("ascii"),
            "sample_rate": int(sample_rate)
        }
        response = requests.post(self.endpoint, json=payload,
                                 headers=headers, timeout=self.timeout)
        response.raise_for_status()
        result = response.json()
        recognized = result.get("text")
        if not isinstance(recognized, str) or not recognized.strip():
            raise ValueError("Cloud ASR response must contain a non-empty string field named 'text'.")
        return recognized.strip()
