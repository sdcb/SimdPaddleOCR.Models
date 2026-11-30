# Sdcb.SimdPaddleOCR.Models.CyrillicV5

> **Preview.** Packaged for Sdcb.SimdPaddleOCR 3.0 (sdcb/SimdPaddleOCR#44); the inference API in
> Sdcb.SimdPaddleOCR is not released yet.

Embedded **cyrillic_PP-OCRv5_mobile_rec** (7.7 MB): PP-OCRv5 mobile text-line recognition (CTC) for Cyrillic-script languages: Russian, Ukrainian, Belarusian, Serbian, Bulgarian, Mongolian, Kazakh, Kyrgyz, Tajik, Macedonian, Tatar and more (+ English).
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `CyrillicV5Model.OpenRead()`: the ONNX model
- `CyrillicV5Model.OpenInferenceConfig()`: the official `inference.yml`
- `CyrillicV5Model.OpenDictionary()` / `ReadDictionary()`: CTC dictionary (850 entries)

Official ONNX from <https://huggingface.co/PaddlePaddle/cyrillic_PP-OCRv5_mobile_rec_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
