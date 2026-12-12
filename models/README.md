# Trained wake-word model

The project presentation specifies a custom `Hey Nexus` wake-word detector using
an INT8 DS-CNN. The presentation does not include the trained model file or
training dataset, so they cannot be packaged here.

When available:
1. Export the trained model to TensorFlow Lite with INT8 quantization.
2. Copy it to `models/hey_nexus_int8.tflite`.
3. Inspect its input tensor shape, dtype, scale and zero point.
4. Confirm output tensor semantics and the index representing the positive class.
5. Match the feature normalization and input layout used during training.
6. Update `config.yaml` and `src/nexus/wake_word.py` as necessary.
7. Validate accuracy and false-accept/false-reject rates on target hardware.

The `.gitignore` excludes `.tflite` files by default. If the team has permission
to publish the model, remove that ignore entry before committing the model.
