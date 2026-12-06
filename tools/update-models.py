"""Pin, fetch and describe the official PaddlePaddle ONNX models packaged as-is.

PaddlePaddle publishes raw exporter output as https://huggingface.co/PaddlePaddle/<model>_onnx
(inference.onnx + inference.yml). This script does not convert or simplify anything: the
engine (SimdOnnx) owns graph simplification, see sdcb/SimdPaddleOCR#51 and sdcb/SimdOnnx#10.

For every model in MODELS it:
  1. resolves the Hugging Face revision (the current commit of main, or the one pinned in the
     existing manifest unless --refresh is given) and the LFS sha256 of inference.onnx;
  2. downloads inference.yml (committed) and inference.onnx (git-ignored; the build downloads
     it again from the same pinned revision and verifies the same sha256);
  3. extracts the CTC / structure dictionary from inference.yml when the model has one;
  4. records opset, node count, input/output signatures and the operator histogram, and runs
     the graph once in ONNX Runtime (graph optimisations off) on a seeded input;
  5. writes models/<name>/manifest.json and models/<name>/model.props.

Usage (repository root, Python 3.10+):
  pip install onnx onnxruntime numpy pyyaml requests
  python tools/update-models.py [--endpoint https://hf-mirror.com] [--refresh] [names...]
"""
import argparse
from collections import Counter
import hashlib
import importlib.metadata
import json
from pathlib import Path
import sys

import numpy as np
import onnx
import onnxruntime as ort
import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
# Official exports carry unused initializers; ONNX Runtime warns about each one. Errors only.
ort.set_default_logger_severity(3)
ORG = "PaddlePaddle"

# name -> (kind, seeded ONNX Runtime smoke input shapes). Kinds: layout, cls, table, uvdoc, rec.
MODELS = {
    "PP-DocLayoutV3": ("layout", {"image": [1, 3, 800, 800]}),
    "PP-DocLayoutV4": ("layout", {"image": [1, 3, 800, 800]}),
    "PP-LCNet_x1_0_table_cls": ("cls", {"x": [1, 3, 224, 224]}),
    "SLANet_plus": ("table", {"x": [1, 3, 488, 488]}),
    "UVDoc": ("uvdoc", {"image": [1, 3, 256, 192]}),
    **{f"{lang}_PP-OCRv5_mobile_rec": ("rec", {"x": [1, 3, 48, 320]}) for lang in
       ["korean", "eslav", "cyrillic", "arabic", "th", "el", "devanagari", "ta", "te", "latin", "en"]},
}


def sha256(path):
    """Lowercase hex SHA-256 of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_json(url):
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    return r.json()


def download(url, path):
    """Stream url to path through a temporary file, so a failed download leaves nothing behind."""
    tmp = path.with_suffix(path.suffix + ".part")
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    tmp.replace(path)


def shape_of(value_info):
    return [d.dim_param or d.dim_value for d in value_info.type.tensor_type.shape.dim]


def extract_dictionary(config):
    """CTC / table-structure labels from PostProcess.character_dict, as strings exactly as written.

    BaseLoader keeps every scalar a string, so entries such as 0, yes, null or 1.0 are not turned
    into ints, booleans, None or floats.
    """
    labels = (config.get("PostProcess") or {}).get("character_dict")
    return [str(x) for x in labels] if labels else None


def smoke_inputs(model, kind, shapes, rng):
    """Seeded inputs for one ONNX Runtime run: images in [0, 1) or normalised range, plus the
    auxiliary im_shape / scale_factor tensors the DETR layout graph expects."""
    feeds = {}
    for i in model.graph.input:
        if i.name in shapes:
            feeds[i.name] = rng.uniform(-2.0, 2.0, shapes[i.name]).astype(np.float32)
    if kind == "layout":
        feeds["image"] = rng.uniform(0.0, 1.0, shapes["image"]).astype(np.float32)
        feeds["im_shape"] = np.array([[800.0, 800.0]], np.float32)
        feeds["scale_factor"] = np.array([[1.0, 1.0]], np.float32)
    if kind == "uvdoc":
        feeds["image"] = rng.uniform(0.0, 1.0, shapes["image"]).astype(np.float32)
    missing = [i.name for i in model.graph.input if i.name not in feeds]
    if missing:
        raise ValueError(f"No smoke input for {missing}")
    return feeds


def describe_output(name, value):
    stats = {"name": name, "shape": list(value.shape), "dtype": str(value.dtype)}
    if value.size and np.issubdtype(value.dtype, np.floating):
        stats.update(min=float(value.min()), max=float(value.max()), mean=float(value.mean()))
    return stats


def process(name, args, rng):
    kind, shapes = MODELS[name]
    repo = f"{name}_onnx"
    folder = ROOT / "models" / name
    folder.mkdir(parents=True, exist_ok=True)
    manifest_path = folder / "manifest.json"
    endpoint = args.endpoint.rstrip("/")

    revision = None
    if manifest_path.exists() and not args.refresh:
        revision = json.loads(manifest_path.read_text(encoding="utf-8"))["source"]["revision"]
    if revision is None:
        revision = get_json(f"{endpoint}/api/models/{ORG}/{repo}/revision/main")["sha"]

    tree = {f["path"]: f for f in get_json(f"{endpoint}/api/models/{ORG}/{repo}/tree/{revision}")}
    onnx_entry, yml_entry = tree["inference.onnx"], tree["inference.yml"]
    expected = onnx_entry["lfs"]["oid"]

    onnx_path, yml_path = folder / "inference.onnx", folder / "inference.yml"
    base = f"{endpoint}/{ORG}/{repo}/resolve/{revision}"
    if not onnx_path.exists() or sha256(onnx_path) != expected:
        print(f"  downloading {repo}/inference.onnx ({onnx_entry['size'] / 1048576:.1f} MB)", flush=True)
        download(f"{base}/inference.onnx", onnx_path)
    actual = sha256(onnx_path)
    if actual != expected:
        raise AssertionError(f"{name}: inference.onnx sha256 {actual} != Hugging Face LFS oid {expected}")
    download(f"{base}/inference.yml", yml_path)

    config = yaml.load(yml_path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    dictionary = extract_dictionary(config)
    dict_path = folder / "dict.txt"
    if kind in ("rec", "table"):
        if not dictionary:
            raise AssertionError(f"{name}: inference.yml has no PostProcess.character_dict")
        if any("\n" in x or "\r" in x for x in dictionary):
            raise AssertionError(f"{name}: a dictionary entry contains a line break")
        # One label per line, UTF-8 without BOM, LF, trailing newline: the same layout as the
        # rec_keys.txt files Sdcb.SimdPaddleOCR already reads.
        dict_path.write_bytes(("\n".join(dictionary) + "\n").encode("utf-8"))

    model = onnx.load(str(onnx_path))
    onnx.checker.check_model(model)
    initializers = {i.name for i in model.graph.initializer}
    inputs = [{"name": i.name, "shape": shape_of(i)} for i in model.graph.input if i.name not in initializers]
    outputs = [{"name": o.name, "shape": shape_of(o)} for o in model.graph.output]

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 4
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    session = ort.InferenceSession(str(onnx_path), opts, providers=["CPUExecutionProvider"])
    feeds = smoke_inputs(model, kind, shapes, rng)
    results = session.run(None, feeds)
    if kind == "rec":
        classes = results[0].shape[-1]
        # CTC: index 0 is blank, then the dictionary, then the appended space class.
        if classes != len(dictionary) + 2:
            raise AssertionError(f"{name}: {classes} output classes != {len(dictionary)} labels + blank + space")
    if kind == "table" and results[1].shape[-1] != len(dictionary) + 2:
        # SLANet: dictionary plus the sos / eos tokens TableLabelDecode adds.
        raise AssertionError(f"{name}: {results[1].shape[-1]} structure classes != {len(dictionary)} labels + sos + eos")

    labels = config.get("label_list") or ((config.get("PostProcess") or {}).get("Topk") or {}).get("label_list")
    manifest = {
        "tools": {p: importlib.metadata.version(p) for p in ["onnx", "onnxruntime", "numpy", "pyyaml"]},
        "source": {
            "repository": f"https://huggingface.co/{ORG}/{repo}",
            "revision": revision,
            "files": {
                "inference.onnx": {"sha256": expected, "bytes": onnx_entry["size"]},
                "inference.yml": {"sha256": sha256(yml_path), "bytes": yml_path.stat().st_size},
            },
            "processing": "none: inference.onnx is the official export, byte for byte",
        },
        "model": {
            "name": name,
            "kind": kind,
            "ir_version": model.ir_version,
            "opset": {(o.domain or "ai.onnx"): o.version for o in model.opset_import},
            "nodes": len(model.graph.node),
            "inputs": inputs,
            "outputs": outputs,
            "operators": dict(Counter(n.op_type for n in model.graph.node).most_common()),
        },
        "labels": [str(x) for x in labels] if labels else None,
        "dictionary": None if not dict_path.exists() else
            {"file": "dict.txt", "entries": len(dictionary), "sha256": sha256(dict_path)},
        "onnxruntime_smoke": {
            "graph_optimization": "disabled",
            "seed": args.seed,
            "inputs": {k: list(v.shape) for k, v in feeds.items()},
            "outputs": [describe_output(o.name, r) for o, r in zip(session.get_outputs(), results)],
        },
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Pinned download coordinates for the build (Directory.Build.targets), one file per model.
    (folder / "model.props").write_text(f"""<Project>
  <!-- Generated by tools/update-models.py; do not edit by hand. -->
  <PropertyGroup>
    <PaddleModelName>{name}</PaddleModelName>
    <PaddleModelHfRepo>{ORG}/{repo}</PaddleModelHfRepo>
    <PaddleModelHfRevision>{revision}</PaddleModelHfRevision>
    <PaddleModelSha256>{expected}</PaddleModelSha256>
  </PropertyGroup>
</Project>
""", encoding="utf-8")
    print(f"  {name}: rev {revision[:10]}, opset {manifest['model']['opset']}, {len(model.graph.node)} nodes, "
          f"dict {manifest['dictionary'] and manifest['dictionary']['entries']}, labels {len(labels) if labels else None}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*", help="Subset of models (default: all)")
    parser.add_argument("--endpoint", default="https://huggingface.co")
    parser.add_argument("--refresh", action="store_true", help="Re-pin to the current main revision")
    parser.add_argument("--seed", type=int, default=137)
    args = parser.parse_args()
    unknown = [n for n in args.names if n not in MODELS]
    if unknown:
        sys.exit(f"Unknown model(s): {unknown}. Known: {list(MODELS)}")
    for name in args.names or MODELS:
        print(name, flush=True)
        process(name, args, np.random.default_rng(args.seed))


if __name__ == "__main__":
    main()
