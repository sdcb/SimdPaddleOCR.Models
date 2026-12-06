# Sdcb.SimdPaddleOCR.Models.SealDetection

Model files for [Sdcb.SimdPaddleOCR](https://github.com/sdcb/SimdPaddleOCR) 3.0 and later; run it with `PaddleOcrSealDetector` and `PaddleOcrSealRecognizer` (usage in the Sdcb.SimdPaddleOCR README).

Embedded **PP-OCRv4_mobile_seal_det** (4.5 MB): seal (stamp) text detection: DB probability map for curved text on round / oval seals, decoded as polygons.
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `SealDetectionModel.OpenRead()`: the ONNX model
- `SealDetectionModel.OpenInferenceConfig()`: the official `inference.yml`

Exported from <https://huggingface.co/PaddlePaddle/PP-OCRv4_mobile_seal_det> (revision pinned in `manifest.json`) with paddle2onnx, no simplification (Apache-2.0); PaddlePaddle publishes no ONNX for this model. See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
