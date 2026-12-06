# Sdcb.SimdPaddleOCR.Models.DevanagariV5

Model files for [Sdcb.SimdPaddleOCR](https://github.com/sdcb/SimdPaddleOCR) 3.0 and later; run it with `PaddleOcrRecognizer` (usage in the Sdcb.SimdPaddleOCR README).

Embedded **devanagari_PP-OCRv5_mobile_rec** (7.5 MB): PP-OCRv5 mobile text-line recognition (CTC) for Devanagari-script languages: Hindi, Marathi, Nepali, Sanskrit and more (+ English).
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `DevanagariV5Model.OpenRead()`: the ONNX model
- `DevanagariV5Model.OpenInferenceConfig()`: the official `inference.yml`
- `DevanagariV5Model.OpenDictionary()` / `ReadDictionary()`: CTC dictionary (568 entries)

Official ONNX from <https://huggingface.co/PaddlePaddle/devanagari_PP-OCRv5_mobile_rec_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
