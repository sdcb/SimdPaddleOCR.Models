# Sdcb.SimdPaddleOCR.Models.TableStructure

> **Preview.** Packaged for Sdcb.SimdPaddleOCR 3.0 (sdcb/SimdPaddleOCR#46); the inference API in
> Sdcb.SimdPaddleOCR is not released yet.

Embedded **SLANet_plus** (7.4 MB): table structure recognition: HTML structure tokens and cell boxes for a cropped table image.
netstandard2.0, no dependencies; the package only exposes the model files as `Stream`s.

- `TableStructureModel.OpenRead()`: the ONNX model
- `TableStructureModel.OpenInferenceConfig()`: the official `inference.yml`
- `TableStructureModel.OpenDictionary()` / `ReadDictionary()`: structure token dictionary (48 entries)

Official ONNX from <https://huggingface.co/PaddlePaddle/SLANet_plus_onnx> (revision pinned in `manifest.json`), embedded byte for byte (Apache-2.0). See `manifest.json` in the package for hashes, the graph signature and the ONNX Runtime check.
