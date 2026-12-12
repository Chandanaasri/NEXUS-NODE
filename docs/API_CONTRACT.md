# Cloud ASR adapter contract

The included adapter is provider-neutral and uses an illustrative HTTP JSON
contract. It is not tied to a specific vendor.

## Request
`POST $NEXUS_ASR_ENDPOINT`

Headers:
- `Content-Type: application/json`
- `Authorization: Bearer $NEXUS_ASR_TOKEN` (only when token is set)

JSON body:
```json
{
  "audio_wav_base64": "<base64 WAV data>",
  "sample_rate": 16000
}
```

## Response
```json
{
  "text": "turn on the living room light"
}
```

The provider may require a different body, multipart upload, headers or response
parsing. Adapt `src/nexus/cloud_asr.py` to the selected provider's official API.
Do not put credentials in source code or commit `.env`.
