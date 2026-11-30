"""Export PP-OCRv4_mobile_seal_det to ONNX the same way PaddlePaddle exports its official *_onnx models.

PaddlePaddle publishes no PP-OCRv4_mobile_seal_det_onnx (Hugging Face) and no
PP-OCRv4_mobile_seal_det_onnx_infer.tar (PaddleX), so this is the one model the repository converts
itself. Nothing is simplified (sdcb/SimdPaddleOCR#51): paddle2onnx runs with its default opset (7,
auto-upgraded when an operator needs it) and optimize_tool=None, no onnxsim, no fixed input shape.

Calibration first: the same settings applied to PP-LCNet_x1_0_doc_ori must reproduce the official
PaddlePaddle/PP-LCNet_x1_0_doc_ori_onnx graph byte for byte, otherwise the script stops. Then the
seal detector is exported and compared against Paddle Inference on seeded random inputs at several
input sizes (the graph keeps dynamic H/W) and on the official PaddleX seal demo image.

Run from the repository root in an isolated Python 3.12 environment:
  pip install paddlepaddle==3.1.1 paddle2onnx==2.1.0 onnx==1.17.0 onnxruntime==1.21.0 \
      "numpy<2.3" pyyaml requests opencv-python-headless setuptools
  python tools/convert-seal-det.py [--endpoint https://hf-mirror.com]
"""
import argparse
from collections import Counter
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

import cv2
import numpy as np
import onnx
import onnxruntime as ort
import requests

ROOT = Path(__file__).resolve().parent.parent
ORG = "PaddlePaddle"
NAME = "PP-OCRv4_mobile_seal_det"
REVISION = "22ecaa81550a4c159bf3779293aa15d4b4797346"
CALIBRATION = ("PP-LCNet_x1_0_doc_ori", "d3b95a6dff5fe8a94f2748e12b61cb26818a0df8")
DEMO_IMAGE = "https://paddle-model-ecology.bj.bcebos.com/paddlex/imgs/demo_image/seal_text_det.png"
SOURCE_FILES = ["inference.json", "inference.pdiparams", "inference.yml", "config.json", "README.md"]

ort.set_default_logger_severity(3)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fetch(url, path):
    """Download url to path once; later runs reuse the file (its hash is recorded either way)."""
    path = Path(path)
    if not path.exists():
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(r.content)
    return path


def export(paddle2onnx, source, output):
    """paddle2onnx with the settings that reproduce PaddlePaddle's official exports."""
    paddle2onnx.export(str(source / "inference.json"), str(source / "inference.pdiparams"),
                       save_file=str(output), optimize_tool=None)
    return onnx.load(str(output))


def session(path):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 4
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    return ort.InferenceSession(str(path), opts, providers=["CPUExecutionProvider"])


def preprocess(bgr, resize_long=736):
    """DetResizeForTest(resize_long) + NormalizeImage(ImageNet mean/std, BGR order kept as decoded)
    + ToCHW, as in inference.yml. Both sides are rounded to multiples of 32."""
    h, w = bgr.shape[:2]
    ratio = resize_long / max(h, w)
    rh, rw = max(int(round(h * ratio / 32) * 32), 32), max(int(round(w * ratio / 32) * 32), 32)
    img = cv2.resize(bgr, (rw, rh)).astype(np.float32) / 255.0
    img = (img - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    return np.ascontiguousarray(img.transpose(2, 0, 1)[None])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--endpoint", default="https://huggingface.co")
    parser.add_argument("--revision", default=None, help="Pin a different Hugging Face revision")
    args = parser.parse_args()
    endpoint = args.endpoint.rstrip("/")
    scratch = ROOT / ".tmp-artifacts" / "seal-det"
    scratch.mkdir(parents=True, exist_ok=True)

    # Paddle tries to write under the user profile on import; send it to the scratch folder instead.
    tempfile.tempdir = str(scratch)
    original_access = os.access
    profile = os.path.expanduser("~")
    with patch("os.access", lambda p, m: False if str(p) == profile else original_access(p, m)):
        import paddle
        import paddle2onnx

    # 1. Calibration: our settings must reproduce an official export exactly.
    cal_name, cal_rev = CALIBRATION
    cal_src = scratch / cal_name
    for f in ["inference.json", "inference.pdiparams"]:
        fetch(f"{endpoint}/{ORG}/{cal_name}/resolve/{cal_rev}/{f}", cal_src / f)
    official = fetch(f"{endpoint}/{ORG}/{cal_name}_onnx/resolve/main/inference.onnx", scratch / f"{cal_name}_official.onnx")
    mine = export(paddle2onnx, cal_src, scratch / f"{cal_name}_mine.onnx")
    if mine.graph.SerializeToString() != onnx.load(str(official)).graph.SerializeToString():
        raise AssertionError(f"Calibration failed: our export of {cal_name} differs from {ORG}/{cal_name}_onnx")
    print(f"calibration: {cal_name} export is byte-identical to the official ONNX graph", flush=True)

    # 2. Export the seal detector at a pinned revision.
    revision = args.revision or (REVISION if REVISION != "PINNED_BY_FIRST_RUN" else
        requests.get(f"{endpoint}/api/models/{ORG}/{NAME}/revision/main", timeout=60).json()["sha"])
    source = scratch / NAME / revision
    source_info = {}
    for f in SOURCE_FILES:
        p = fetch(f"{endpoint}/{ORG}/{NAME}/resolve/{revision}/{f}", source / f)
        source_info[f] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    raw = scratch / f"{NAME}.onnx"
    model = export(paddle2onnx, source, raw)
    onnx.checker.check_model(model, full_check=True)
    input_name = model.graph.input[0].name

    # 3. Paddle Inference vs ONNX Runtime: dynamic sizes and the official demo image.
    config = paddle.inference.Config(str(source / "inference.json"), str(source / "inference.pdiparams"))
    config.disable_gpu()
    config.disable_mkldnn()
    config.set_cpu_math_library_num_threads(4)
    predictor = paddle.inference.create_predictor(config)
    sess = session(raw)
    rng = np.random.default_rng(137)
    cases = [(f"random-{h}x{w}", rng.uniform(-2.1, 2.6, (1, 3, h, w)).astype(np.float32))
             for h, w in [(640, 640), (736, 512), (320, 960), (160, 160)]]
    demo = fetch(DEMO_IMAGE, scratch / "seal_text_det.png")
    bgr = cv2.imread(str(demo))
    if bgr is None:
        raise ValueError(f"Cannot read {demo}")
    cases.append(("demo-seal_text_det.png", preprocess(bgr)))
    comparisons = []
    for case, data in cases:
        handle = predictor.get_input_handle(predictor.get_input_names()[0])
        handle.reshape(data.shape)
        handle.copy_from_cpu(data)
        predictor.run()
        expected = predictor.get_output_handle(predictor.get_output_names()[0]).copy_to_cpu()
        actual = sess.run(None, {input_name: data})[0]
        np.testing.assert_allclose(actual, expected, rtol=1e-4, atol=2e-5)
        # DB probability map: the binarised text mask (thresh 0.2 in inference.yml) must agree too.
        mask_mismatch = int(np.count_nonzero((actual > 0.2) != (expected > 0.2)))
        comparisons.append({"case": case, "input": list(data.shape), "output": list(actual.shape),
                            "max_abs": float(np.max(np.abs(actual - expected))),
                            "mask_pixels": int(np.count_nonzero(expected > 0.2)), "mask_mismatch": mask_mismatch})
        print(f"  {case}: max_abs {comparisons[-1]['max_abs']:.3g}, mask mismatch {mask_mismatch}", flush=True)

    folder = ROOT / "models" / NAME
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / "inference.onnx"
    output.write_bytes(raw.read_bytes())
    (folder / "inference.yml").write_bytes((source / "inference.yml").read_bytes())
    initializers = {i.name for i in model.graph.initializer}
    shape = lambda v: [d.dim_param or d.dim_value for d in v.type.tensor_type.shape.dim]
    manifest = {
        "tools": {p: importlib.metadata.version(p) for p in
                  ["paddlepaddle", "paddle2onnx", "onnx", "onnxruntime", "numpy", "opencv-python-headless"]},
        "source": {
            "repository": f"https://huggingface.co/{ORG}/{NAME}",
            "revision": revision,
            "files": source_info,
            "processing": "paddle2onnx.export(default opset, optimize_tool=None); no onnxsim, no fixed input shape",
            "calibration": f"same settings reproduce {ORG}/{cal_name}_onnx byte for byte (graph)",
        },
        "output": {"file": "inference.onnx", "sha256": sha256(output), "bytes": output.stat().st_size},
        "model": {
            "name": NAME, "kind": "det", "ir_version": model.ir_version,
            "opset": {(o.domain or "ai.onnx"): o.version for o in model.opset_import},
            "nodes": len(model.graph.node),
            "inputs": [{"name": i.name, "shape": shape(i)} for i in model.graph.input if i.name not in initializers],
            "outputs": [{"name": o.name, "shape": shape(o)} for o in model.graph.output],
            "operators": dict(Counter(n.op_type for n in model.graph.node).most_common()),
        },
        "demo_image": {"url": DEMO_IMAGE, "sha256": sha256(demo)},
        "comparisons": comparisons,
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (folder / "model.props").write_text(f"""<Project>
  <!-- Generated by tools/convert-seal-det.py; do not edit by hand. Converted locally and committed:
       PaddlePaddle publishes no official ONNX for this model, so there is nothing to download. -->
  <PropertyGroup>
    <PaddleModelName>{NAME}</PaddleModelName>
    <PaddleModelHfRepo></PaddleModelHfRepo>
    <PaddleModelHfRevision>{revision}</PaddleModelHfRevision>
    <PaddleModelSha256>{manifest['output']['sha256']}</PaddleModelSha256>
  </PropertyGroup>
</Project>
""", encoding="utf-8")
    print(f"{NAME}: rev {revision[:10]}, opset {manifest['model']['opset']}, {len(model.graph.node)} nodes -> {output}", flush=True)


if __name__ == "__main__":
    main()
