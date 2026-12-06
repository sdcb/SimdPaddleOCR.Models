# Sdcb.SimdPaddleOCR.Models.DocLayoutV4

Model files for [Sdcb.SimdPaddleOCR](https://github.com/sdcb/SimdPaddleOCR) 3.0 and later; run it with `PaddleOcrLayoutDetector` (usage in the Sdcb.SimdPaddleOCR README).

Embedded **PP-DocLayoutV4** (130.5 MB): document layout analysis: the same 25 region classes as PP-DocLayoutV3, one quadrilateral per region, reading order, and page deformation (roll, shear, perspective).
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `DocLayoutV4Model.OpenRead()`: the ONNX model
- `DocLayoutV4Model.OpenInferenceConfig()`: the official `inference.yml`
- `DocLayoutV4Model.Labels`: 25 class labels

Official ONNX from <https://huggingface.co/PaddlePaddle/PP-DocLayoutV4_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
