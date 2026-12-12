# NEXUS NODE — Architecture

## Component responsibilities

| Component | Responsibility |
|---|---|
| ReSpeaker / microphone | Captures the user's voice |
| Raspberry Pi / edge device | Runs preprocessing, inference, cache and local control |
| Audio preprocessing | Mono conversion, 25 ms framing, 10 ms hop, Hamming window |
| Feature extraction | Generates 40-bin log-Mel features |
| INT8 DS-CNN | Detects the custom `Hey Nexus` wake word |
| Wake decision | Compares confidence with the configured 0.70 threshold |
| Command ASR | Converts post-wake speech to text |
| SQLite cache | Looks up known normalized commands and records HIT/MISS |
| Local action handler | Maps known text commands to local device actions |
| Cloud ASR | Optional fallback for unknown/complex commands |
| Logger | Stores timestamp, command source, cache result and outcome |

## Data flow

```text
Microphone
   |
   v
Audio capture -> Preprocessing -> Log-Mel features
                                      |
                                      v
                               INT8 DS-CNN model
                                      |
                              confidence >= 0.70?
                               /             \
                             No               Yes
                             |                 |
                       Keep listening    Capture command
                                               |
                                        Speech-to-text
                                               |
                                         Normalize text
                                               |
                                          SQLite lookup
                                          /          \
                                        HIT          MISS
                                         |             |
                                    Local action   Cloud fallback
                                         \             /
                                          Confirmation
                                               |
                                         Interaction log
```

## Design principles
- Edge-first execution for frequent commands.
- Cloud processing is optional and intended for misses/complex queries.
- SQLite provides a lightweight local command store.
- Quantized model inference is intended to reduce compute and memory needs.
- Model, ASR provider and hardware drivers are replaceable adapters.
