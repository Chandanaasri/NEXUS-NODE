"""Application logging configuration."""
import logging
from pathlib import Path

def configure_logging(level="INFO", log_file="data/nexus_node.log"):
    path = Path(log_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    numeric_level = getattr(logging, str(level).upper(), logging.INFO)
    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(),
                  logging.FileHandler(path, encoding="utf-8")],
        force=True
    )
    return logging.getLogger("nexus")
