# Bundled model

`silero_vad.onnx` — Silero VAD (voice activity detection) model, MIT License, Copyright (c) 2020-present Silero Team.
Source: https://github.com/snakers4/silero-vad (also distributed through k2-fsa/sherpa-onnx releases).
Licence text: `silero_vad.LICENSE.txt` (copy of `LICENSES/MIT/Silero-VAD.txt`).

All other speech models used by Jarvis (ASR, wake word, TTS, speaker embedding) are **not** stored in this repository:
`app/install.py` downloads them from their original publishers into the user's local models folder. See `NOTICE.md`
for their sources and licence restrictions.
