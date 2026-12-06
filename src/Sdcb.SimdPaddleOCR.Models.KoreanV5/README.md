# Sdcb.SimdPaddleOCR.Models.KoreanV5

Model files for [Sdcb.SimdPaddleOCR](https://github.com/sdcb/SimdPaddleOCR) 3.0 and later; run it with `PaddleOcrRecognizer` (usage in the Sdcb.SimdPaddleOCR README).

Embedded **korean_PP-OCRv5_mobile_rec** (12.8 MB): PP-OCRv5 mobile text-line recognition (CTC) for Korean (+ English).
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `KoreanV5Model.OpenRead()`: the ONNX model
- `KoreanV5Model.OpenInferenceConfig()`: the official `inference.yml`
- `KoreanV5Model.OpenDictionary()` / `ReadDictionary()`: CTC dictionary (11945 entries)

Official ONNX from <https://huggingface.co/PaddlePaddle/korean_PP-OCRv5_mobile_rec_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
