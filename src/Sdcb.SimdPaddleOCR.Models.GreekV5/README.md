# Sdcb.SimdPaddleOCR.Models.GreekV5

> **Preview.** Packaged for Sdcb.SimdPaddleOCR 3.0 (sdcb/SimdPaddleOCR#44); the inference API in
> Sdcb.SimdPaddleOCR is not released yet.

Embedded **el_PP-OCRv5_mobile_rec** (7.4 MB): PP-OCRv5 mobile text-line recognition (CTC) for Greek (+ English).
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `GreekV5Model.OpenRead()`: the ONNX model
- `GreekV5Model.OpenInferenceConfig()`: the official `inference.yml`
- `GreekV5Model.OpenDictionary()` / `ReadDictionary()`: CTC dictionary (354 entries)

Official ONNX from <https://huggingface.co/PaddlePaddle/el_PP-OCRv5_mobile_rec_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
