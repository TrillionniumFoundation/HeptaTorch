#!/usr/bin/env python3
"""Collect fresh official CPU Torch scalar-fill results; no native image is imported."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("scalar_fill_input_cases", HERE / "cases.py")
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_value(scalar):
    word = int(scalar["word_hex"], 16)
    kind = scalar["kind"]
    if kind == 1:
        if word not in (0, 1):
            raise ValueError("canonical Bool source")
        return bool(word)
    if kind == 2:
        return struct.unpack("<q", word.to_bytes(8, "little"))[0]
    if kind == 4:
        return struct.unpack("<d", word.to_bytes(8, "little"))[0]
    raise ValueError("declared scalar kind")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-version", default="2.15.0+cpu")
    args = parser.parse_args()
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if torch.__version__ != args.expected_version:
        raise RuntimeError(("actual Torch version mismatch", torch.__version__, args.expected_version))
    if torch.version.cuda is not None:
        raise RuntimeError("official CPU reference build required")
    torch.set_num_threads(1)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    dtype = {0: torch.float32, 1: torch.bool, 2: torch.int64,
             4: torch.float64, 5: torch.float16, 6: torch.bfloat16}
    inventories = {name: sha((HERE / name).read_bytes()) for name in ("cases.py", "reference.py")}
    counts = {"standard": 0, "layout": 0, "success": 0, "refusal": 0}
    with (output / "observations.jsonl").open("x") as stream:
        for group, recipes in (("standard", cases.standard_cases()), ("layout", cases.layout_cases())):
            for index, recipe in enumerate(recipes):
                selected = dtype[recipe["dtype"]]
                if group == "standard":
                    root = torch.zeros(recipe["numel"], dtype=selected)
                    tensor = root
                else:
                    raw = bytearray.fromhex(recipe["physical_hex"])
                    root = torch.frombuffer(raw, dtype=selected) if raw else torch.empty(0, dtype=selected)
                    tensor = root.as_strided(recipe["shape"], recipe["strides"], recipe["offset"])
                before = bytes(root.untyped_storage())
                before_version = tensor._version
                row = {"group": group, "index": index, "input": recipe}
                try:
                    result = tensor.fill_(source_value(recipe["scalar"]))
                    row.update(status="success", return_is_input=result is tensor,
                               logical_hex=bytes(tensor.contiguous().clone().untyped_storage()).hex(),
                               physical_hex=bytes(root.untyped_storage()).hex(),
                               version_delta=tensor._version - before_version)
                    if row["version_delta"] != 1 or not row["return_is_input"]:
                        raise AssertionError("in-place fill and exact successful Version increment")
                    counts["success"] += 1
                except (RuntimeError, OverflowError) as error:
                    row.update(status="refused", exception_type=type(error).__name__, message=str(error),
                               physical_hex=bytes(root.untyped_storage()).hex(),
                               version_delta=tensor._version - before_version)
                    if row["physical_hex"] != before.hex() or row["version_delta"] != 0:
                        raise AssertionError("reference conversion refusal must preserve Storage and Version")
                    counts["refusal"] += 1
                counts[group] += 1
                stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    if inventories != {name: sha((HERE / name).read_bytes()) for name in inventories}:
        raise AssertionError("oracle input producers changed during collection")
    report = {
        "schema": "heptatorch.scalar-float-fill.reference.v1", "status": "PASS_ACTUAL_TORCH_COLLECTION",
        "torch_version": torch.__version__, "torch_file": torch.__file__,
        "torch_c_extension_sha256": sha(Path(torch._C.__file__).read_bytes()),
        "cpu_capability": torch.backends.cpu.get_cpu_capability(),
        "threads": torch.get_num_threads(), "python": sys.version, "python_executable": sys.executable,
        "argv": sys.argv, "source_files": inventories, "counts": counts,
        "observations_sha256": sha((output / "observations.jsonl").read_bytes()),
        "native_executed": False, "complete_official_installation_custody_claimed": False,
        "full_pytorch_rewrite_complete": False,
    }
    (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
