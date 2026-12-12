"""Command-line entry point."""
import argparse
from .config import load_config
from .logger import configure_logging
from .pipeline import NexusPipeline

def main():
    parser = argparse.ArgumentParser(
        prog="nexus-node",
        description="NEXUS NODE: low-latency edge voice activator prototype"
    )
    parser.add_argument("--mode", choices=("demo", "live"), default="demo",
                        help="demo uses typed commands; live requires trained model and microphone")
    parser.add_argument("--config", default="config.yaml",
                        help="path to YAML configuration (default: config.yaml)")
    args = parser.parse_args()
    config = load_config(args.config)
    configure_logging(config["logging"]["level"], config["logging"]["file"])
    app = NexusPipeline(config)
    if args.mode == "demo":
        app.run_demo()
    else:
        app.run_live()

if __name__ == "__main__":
    main()
