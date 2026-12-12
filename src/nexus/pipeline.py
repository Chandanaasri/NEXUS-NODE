"""Application orchestration for demo and live edge operation."""
import logging
from .audio import capture_audio
from .features import log_mel_spectrogram
from .wake_word import WakeWordDetector
from .cache import CommandCache
from .commands import LocalCommandHandler
from .cloud_asr import CloudASR
from .speech import encode_wav

class NexusPipeline:
    def __init__(self, config):
        self.config = config
        audio = config["audio"]
        wake = config["wake_word"]
        cloud = config["cloud"]
        self.sample_rate = int(audio["sample_rate"])
        self.detector = WakeWordDetector(
            wake["model_path"], wake["threshold"],
            wake["demo_mode"], wake.get("output_index", 0)
        )
        self.cache = CommandCache(config["cache"]["database"])
        self.commands = LocalCommandHandler()
        self.cloud = CloudASR(
            cloud["endpoint_env"], cloud["token_env"],
            cloud.get("timeout_seconds", 30)
        )
        self.logger = logging.getLogger("nexus.pipeline")

    def process_text_command(self, command):
        """Process already-transcribed text; returns a response string or None."""
        command = command.strip()
        if not command:
            return None
        cached = self.cache.get(command)
        if cached:
            _, response = cached
            self.cache.log(command, "sqlite-cache", "HIT", "success")
            self.logger.info("Cache HIT for command: %s", command)
            print(response)
            return response

        self.logger.info("Cache MISS for command: %s", command)
        local_result = self.commands.execute(command)
        if local_result:
            action_name, response = local_result
            self.cache.put(command, action_name, response)
            self.cache.log(command, "local-edge", "MISS", "success")
            print(response)
            return response

        self.cache.log(command, "cloud-fallback", "MISS", "not_configured")
        if self.config["cloud"].get("enabled") and self.cloud.configured:
            self.logger.warning(
                "Cloud fallback needs captured WAV audio. Text-only demo cannot submit audio."
            )
            print("Cloud fallback is configured, but this demo has no audio recording to send.")
        else:
            print("Command is not available locally. Cloud fallback is disabled or not configured.")
        return None

    def run_demo(self):
        print("=" * 58)
        print(" NEXUS NODE | INTERACTIVE DEMO")
        print(" Demo mode uses typed text and simulated device actions.")
        print("=" * 58)
        print("Commands: turn on light | turn off light | turn on fan | turn off fan")
        print("Type 'commands' to list cached commands, 'exit' to quit.")
        while True:
            try:
                text = input("\nNEXUS > ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting NEXUS NODE.")
                break
            if text.lower() in {"exit", "quit"}:
                print("Exiting NEXUS NODE.")
                break
            if text.lower() == "commands":
                for item in self.cache.list_commands():
                    print(f"- {item['normalized_command']} -> {item['action_name']}")
                continue
            if text.lower() == "status":
                print(f"Wake-word model demo mode: {self.detector.demo_mode}")
                print(f"Cloud fallback enabled: {self.config['cloud'].get('enabled', False)}")
                print(f"Cached commands: {len(self.cache.list_commands())}")
                continue
            self.process_text_command(text)

    def run_live(self):
        if self.detector.demo_mode:
            raise RuntimeError(
                "Live mode is blocked while wake_word.demo_mode is true. "
                "Add and validate the trained model, then set it to false."
            )
        audio_cfg = self.config["audio"]
        print("NEXUS NODE live wake-word listener started. Press Ctrl+C to stop.")
        while True:
            audio = capture_audio(
                audio_cfg.get("capture_seconds", 1.0),
                self.sample_rate,
                audio_cfg.get("channels", 1)
            )
            features = log_mel_spectrogram(
                audio, self.sample_rate,
                audio_cfg.get("frame_ms", 25), audio_cfg.get("hop_ms", 10),
                audio_cfg.get("n_mels", 40), audio_cfg.get("n_fft", 512)
            )
            detected, confidence = self.detector.detect(features)
            if detected:
                print(f"Wake word '{self.config['wake_word']['phrase']}' detected: {confidence:.3f}")
                print("Next step: integrate the chosen offline/cloud command ASR engine.")
            else:
                self.logger.debug("Wake word not detected (confidence %.3f)", confidence)
