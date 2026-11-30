# Sdcb.SimdPaddleOCR.Models.TableClassification

> **Preview.** Packaged for Sdcb.SimdPaddleOCR 3.0 (sdcb/SimdPaddleOCR#45); the inference API in
> Sdcb.SimdPaddleOCR is not released yet.

Embedded **PP-LCNet_x1_0_table_cls** (6.5 MB): table classification: wired (ruled) vs wireless (unruled) tables.
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `TableClassificationModel.OpenRead()`: the ONNX model
- `TableClassificationModel.OpenInferenceConfig()`: the official `inference.yml`
- `TableClassificationModel.Labels`: 2 class labels

Official ONNX from <https://huggingface.co/PaddlePaddle/PP-LCNet_x1_0_table_cls_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
