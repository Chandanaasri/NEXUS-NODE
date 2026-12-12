"""TensorFlow Lite wake-word model adapter.

The model file is intentionally not included: the presentation does not supply
trained weights or tensor metadata. Verify model input/output semantics before use.
"""
from pathlib import Path
import numpy as np

class WakeWordDetector:
    def __init__(self, model_path, threshold=0.70, demo_mode=True, output_index=0):
        self.model_path = Path(model_path)
        self.threshold = float(threshold)
        self.demo_mode = bool(demo_mode)
        self.output_index = int(output_index)
        self.interpreter = None
        if not 0.0 <= self.threshold <= 1.0:
            raise ValueError("threshold must be between 0 and 1")
        if not self.demo_mode:
            if not self.model_path.exists():
                raise FileNotFoundError(
                    f"Trained model not found at {self.model_path}. See models/README.md."
                )
            try:
                from tflite_runtime.interpreter import Interpreter
            except ImportError as exc:
                raise RuntimeError(
                    "Install a TFLite runtime compatible with your Python/Raspberry Pi build."
                ) from exc
            self.interpreter = Interpreter(model_path=str(self.model_path))
            self.interpreter.allocate_tensors()
            self.input_details = self.interpreter.get_input_details()
            self.output_details = self.interpreter.get_output_details()
            if len(self.input_details) != 1 or not self.output_details:
                raise RuntimeError("This adapter expects one input tensor and at least one output tensor.")

    def detect(self, features):
        if self.demo_mode:
            raise RuntimeError("Wake-word inference is disabled in demo mode.")
        detail = self.input_details[0]
        expected_shape = tuple(int(x) for x in detail["shape"])
        values = np.asarray(features, dtype=np.float32)
        if values.size != int(np.prod(expected_shape)):
            raise ValueError(
                f"Feature array has {values.size} values; model expects {expected_shape}. "
                "Adapt preprocessing to the trained model."
            )
        values = values.reshape(expected_shape)
        if detail["dtype"] == np.int8:
            scale, zero_point = detail.get("quantization", (0.0, 0))
            if scale == 0:
                raise RuntimeError("Model input has invalid INT8 quantization parameters.")
            values = np.clip(np.rint(values / scale + zero_point), -128, 127).astype(np.int8)
        else:
            values = values.astype(detail["dtype"])
        self.interpreter.set_tensor(detail["index"], values)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(
            self.output_details[0]["index"]
        ).astype(np.float32).reshape(-1)
        if self.output_index >= len(output):
            raise ValueError("Configured output_index is outside the model output.")
        score = float(output[self.output_index])
        return score >= self.threshold, score
