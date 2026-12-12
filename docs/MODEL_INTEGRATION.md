# Wake-word model integration

## Required model
The presentation describes a custom `Hey Nexus` keyword model based on an
INT8-optimized DS-CNN. Model weights and training data are not included.

## Integration requirements
Obtain the team's trained model and document:
- TensorFlow Lite model version and input tensor name.
- Input tensor shape and layout (for example, batch/time/frequency/channel).
- Input dtype and INT8 quantization scale/zero point.
- Exact audio sample rate and preprocessing used during training.
- Feature dimensions, normalization and padding/truncation behavior.
- Output tensor meaning, class order and positive-class index.

## Configure
Place the model at `models/hey_nexus_int8.tflite`. Set:
```yaml
wake_word:
  model_path: models/hey_nexus_int8.tflite
  threshold: 0.70
  demo_mode: false
  output_index: 0
```

The generic adapter validates the total input element count and applies input
quantization when the model input dtype is INT8. This is not a substitute for
matching the exact training-time preprocessing. Modify the adapter if the model
expects a different layout or normalization.

## Validation
Test positive wake-word samples and negative/background samples from multiple
speakers and environments. Report false accept rate, false reject rate,
precision/recall, inference latency, CPU/RAM use and power consumption.
