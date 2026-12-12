from pathlib import Path
import yaml

def load_config(path="config.yaml"):
    """Load YAML configuration and validate required top-level sections."""
    config_path = Path(path)
    if not config_path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    with config_path.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream) or {}
    for section in ("audio", "wake_word", "cache", "cloud", "logging"):
        if section not in config:
            raise ValueError(f"Missing required configuration section: {section}")
    if not 0.0 <= float(config["wake_word"]["threshold"]) <= 1.0:
        raise ValueError("wake_word.threshold must be between 0 and 1")
    return config
