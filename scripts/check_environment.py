"""Print basic environment checks without exposing secrets."""
import importlib.util
import platform
import sys

def main():
    print("NEXUS NODE environment check")
    print("Python:", sys.version.split()[0])
    print("Platform:", platform.platform())
    for package in ("numpy", "yaml", "requests", "sounddevice", "tflite_runtime"):
        print(f"{package}: {'available' if importlib.util.find_spec(package) else 'not installed'}")
    print("Note: microphone and model availability must be checked on the target device.")

if __name__ == "__main__":
    main()
