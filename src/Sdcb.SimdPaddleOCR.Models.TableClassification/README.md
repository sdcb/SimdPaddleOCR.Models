# Sdcb.SimdPaddleOCR.Models.TableClassification

Model files for [Sdcb.SimdPaddleOCR](https://github.com/sdcb/SimdPaddleOCR) 3.0 and later; run it with `PaddleOcrTableClassifier` (usage in the Sdcb.SimdPaddleOCR README).

Embedded **PP-LCNet_x1_0_table_cls** (6.5 MB): table classification: wired (ruled) vs wireless (unruled) tables.
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `TableClassificationModel.OpenRead()`: the ONNX model
- `TableClassificationModel.OpenInferenceConfig()`: the official `inference.yml`
- `TableClassificationModel.Labels`: 2 class labels

Official ONNX from <https://huggingface.co/PaddlePaddle/PP-LCNet_x1_0_table_cls_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
