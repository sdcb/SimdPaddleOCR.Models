# SimdPaddleOCR.Models

Extension models for [Sdcb.SimdPaddleOCR](https://github.com/sdcb/SimdPaddleOCR), kept out of the
main repository so its history stays small. Each package targets netstandard2.0, has no
dependencies, and only exposes its model as a forward-read `Stream`; the inference entry points
live in Sdcb.SimdPaddleOCR.

| Package | Model | Use with |
| --- | --- | --- |
| `Sdcb.SimdPaddleOCR.Models.DocumentOrientation` | PP-LCNet_x1_0_doc_ori, four-way page orientation (0/90/180/270) | `PaddleOcrDocumentOrientationClassifier` |

```csharp
using Sdcb.SimdPaddleOCR;
using Sdcb.SimdPaddleOCR.Models.DocumentOrientation;

using var orientation = new PaddleOcrDocumentOrientationClassifier(DocumentOrientationModel.OpenRead());
PaddleOcrDocumentOrientationResult o = orientation.Classify(bgr, width, height);
```

### 3.0 models

Packaged for Sdcb.SimdPaddleOCR 3.0 (the inference entry points ship in Sdcb.SimdPaddleOCR 3.0). Each exposes `OpenRead()` (ONNX) and
`OpenInferenceConfig()` (`inference.yml`), plus `OpenDictionary()` / `ReadDictionary()` or `Labels`
where the model has them.

| Package | Model | ONNX | Source | Issue |
| --- | --- | ---: | --- | --- |
| `Sdcb.SimdPaddleOCR.Models.DocLayoutV3` | `PP-DocLayoutV3`, layout analysis, 25 region classes + reading order | 124.5 MB | official ONNX | [#43](https://github.com/sdcb/SimdPaddleOCR/issues/43) |
| `Sdcb.SimdPaddleOCR.Models.DocLayoutV4` | `PP-DocLayoutV4`, layout analysis, 25 region classes as quadrilaterals + reading order + page deformation | 130.5 MB | official ONNX | |
| `Sdcb.SimdPaddleOCR.Models.TableClassification` | `PP-LCNet_x1_0_table_cls`, wired / wireless table classification | 6.5 MB | official ONNX | [#45](https://github.com/sdcb/SimdPaddleOCR/issues/45) |
| `Sdcb.SimdPaddleOCR.Models.TableStructure` | `SLANet_plus`, table structure (HTML tokens + cell boxes) | 7.4 MB | official ONNX | [#46](https://github.com/sdcb/SimdPaddleOCR/issues/46) |
| `Sdcb.SimdPaddleOCR.Models.DocumentUnwarping` | `UVDoc`, document unwarping | 30.2 MB | official ONNX | [#47](https://github.com/sdcb/SimdPaddleOCR/issues/47) |
| `Sdcb.SimdPaddleOCR.Models.SealDetection` | `PP-OCRv4_mobile_seal_det`, seal (stamp) text detection | 4.5 MB | paddle2onnx (no official ONNX) | [#48](https://github.com/sdcb/SimdPaddleOCR/issues/48) |
| `Sdcb.SimdPaddleOCR.Models.ArabicV5` | `arabic_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.6 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.CyrillicV5` | `cyrillic_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.7 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.DevanagariV5` | `devanagari_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.5 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.EastSlavicV5` | `eslav_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.5 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.EnglishV5` | `en_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.5 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.GreekV5` | `el_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.4 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.KoreanV5` | `korean_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 12.8 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.LatinV5` | `latin_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.7 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.TamilV5` | `ta_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.5 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.TeluguV5` | `te_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.5 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |
| `Sdcb.SimdPaddleOCR.Models.ThaiV5` | `th_PP-OCRv5_mobile_rec`, PP-OCRv5 text-line recognition (CTC), recognition only | 7.5 MB | official ONNX | [#44](https://github.com/sdcb/SimdPaddleOCR/issues/44) |

## Layout

- `models/<name>/`: one folder per model. `manifest.json` records the source (Hugging Face repository,
  pinned revision, sha256), the graph signature (opset, inputs, outputs, operator histogram) and the
  checks that were run; `inference.yml` is the official config, verbatim; `dict.txt` is the CTC /
  structure dictionary extracted verbatim from it; `model.props` pins the download for the build.
- **Models are shipped as-is** (sdcb/SimdPaddleOCR#51): official PaddlePaddle ONNX exports
  (`https://huggingface.co/PaddlePaddle/<model>_onnx`) byte for byte, no onnxsim, no fixed input
  shapes. Graph simplification is the engine's job (sdcb/SimdOnnx#10).
- Official `inference.onnx` files are **not committed**: the build downloads them from Hugging Face at
  the pinned revision and verifies the sha256 (`Directory.Build.targets`). Use a mirror with
  `dotnet build -p:PaddleHfEndpoint=https://hf-mirror.com`. Models without an official ONNX
  (PP-OCRv4_mobile_seal_det) are converted locally and committed.
- `tools/update-models.py`: pins / refreshes the official models, extracts dictionaries, writes the
  manifests and runs each graph once in ONNX Runtime. `tools/convert-seal-det.py`: exports
  PP-OCRv4_mobile_seal_det with paddle2onnx using the settings that reproduce PaddlePaddle's official
  exports byte for byte (checked on PP-LCNet_x1_0_doc_ori every run), then compares it with Paddle
  Inference. `tools/convert-orientation.py`: the original doc_ori conversion (onnxsim; to be replaced
  by the official ONNX).
- `src/`: one packaging project per model; the ONNX, `inference.yml` and dictionary are embedded
  resources. `test/`: checks that every package embeds exactly the pinned files.
- `.github/workflows/`: `ci.yml` builds, tests and packs on PRs; `publish-nuget.yml` is a manual
  `workflow_dispatch` workflow using NuGet Trusted Publishing (`packages=all` or a specific package
  name, optional `version` override, `dry_run` supported).
- `build/`: LINQPad scripts to pack (`01-build-packages.linq`) and publish
  (`02-publish-proget-nuget.linq`) locally if needed. Versions live in `Directory.Build.props`
  and `build/00-common.linq`.

## Credits

The document orientation model conversion, preprocessing and validation come from
[sdcb/SimdPaddleOCR#32](https://github.com/sdcb/SimdPaddleOCR/pull/32) by
[@hnlyf168](https://github.com/hnlyf168).

## License

Code and documents: [Apache-2.0](LICENSE). Models keep their upstream licenses; see
[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).