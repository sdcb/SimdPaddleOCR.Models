# Sdcb.SimdPaddleOCR.Models.DocumentUnwarping

> **Preview.** Packaged for Sdcb.SimdPaddleOCR 3.0 (sdcb/SimdPaddleOCR#47); the inference API in
> Sdcb.SimdPaddleOCR is not released yet.

Embedded **UVDoc** (30.2 MB): document image unwarping: flattens curved, folded or perspective-distorted photos of pages.
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `DocumentUnwarpingModel.OpenRead()`: the ONNX model
- `DocumentUnwarpingModel.OpenInferenceConfig()`: the official `inference.yml`

Official ONNX from <https://huggingface.co/PaddlePaddle/UVDoc_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
