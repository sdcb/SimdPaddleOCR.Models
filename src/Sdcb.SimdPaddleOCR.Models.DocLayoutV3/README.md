# Sdcb.SimdPaddleOCR.Models.DocLayoutV3

Model files for [Sdcb.SimdPaddleOCR](https://github.com/sdcb/SimdPaddleOCR) 3.0 and later; run it with `PaddleOcrLayoutDetector` (usage in the Sdcb.SimdPaddleOCR README).

Embedded **PP-DocLayoutV3** (124.5 MB): document layout analysis: 25 region classes (text, title, table, image, formula, seal, ...), boxes with per-region masks, and reading order.
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `DocLayoutV3Model.OpenRead()`: the ONNX model
- `DocLayoutV3Model.OpenInferenceConfig()`: the official `inference.yml`
- `DocLayoutV3Model.Labels`: 25 class labels

Official ONNX from <https://huggingface.co/PaddlePaddle/PP-DocLayoutV3_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
