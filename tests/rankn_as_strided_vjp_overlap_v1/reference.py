#!/usr/bin/env python3
"""Collect actual Torch as_strided VJPs and explicit materialized gradient results."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("vjp208_input_recipes", HERE / "cases.py")
cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cases)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def physical(tensor):
    return bytes(tensor.untyped_storage())


def metadata(tensor, logical_hex=None):
    result = dict(
        dtype=str(tensor.dtype), rank=tensor.ndim, shape=list(tensor.shape),
        strides=list(tensor.stride()), numel=tensor.numel(),
        offset=tensor.storage_offset(), storage_bytes=tensor.untyped_storage().nbytes(),
        physical_hex=physical(tensor).hex(), version=tensor._version,
        is_view=tensor._is_view(), base_is_none=tensor._base is None,
        requires_grad=tensor.requires_grad, is_leaf=tensor.is_leaf,
        grad_fn=None if tensor.grad_fn is None else type(tensor.grad_fn).__name__,
    )
    if logical_hex is not None:
        result["logical_hex"] = logical_hex
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-version", default="2.15.0+cpu")
    args = parser.parse_args()
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if torch.__version__ != args.expected_version or torch.version.cuda is not None:
        raise RuntimeError(("fixed official CPU Torch required", torch.__version__, torch.version.cuda))
    torch.set_num_threads(1)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    dtypes = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}
    inventories = {name: sha((HERE / name).read_bytes()) for name in ("base_cases.py", "cases.py", "reference.py")}
    counts = dict(cases=0, native_supported=0, declared_deferred=0,
                  original_rank5_geometry=0, exhaustive_uint16_cases=0,
                  exhaustive_uint16_incoming_words=0, actual_successes=0,
                  positive_stride_overlap=0, conservative_hole=0, copy_branch=0,
                  original207_successor=0)
    with (output / "observations.jsonl").open("x") as stream:
        for index, recipe in enumerate(cases.records()):
            selected = dtypes[recipe["dtype"]]

            def tensor_input(specification):
                raw = bytearray.fromhex(specification["physical_hex"])
                owner = torch.frombuffer(raw, dtype=selected) if raw else torch.empty(0, dtype=selected)
                tensor = owner.as_strided(specification["shape"], specification["strides"],
                                          specification["offset"])
                return owner, tensor

            base_owner, base = tensor_input(recipe["base"])
            base = base.detach().requires_grad_(True)
            grad_owner, grad = tensor_input(recipe["grad"])
            view_spec = recipe["view"]
            # The derivative being collected is always actual AsStridedBackward,
            # including geometries which the native noAD runtime creates by permute.
            view = base.as_strided(view_spec["shape"], view_spec["strides"], view_spec["offset"])
            before = (physical(base_owner), base._version, view._version,
                      physical(grad_owner), grad._version)
            leaf_info, view_info, grad_info = metadata(base), metadata(view), metadata(grad)
            raw_gradient, = torch.autograd.grad(view, base, grad_outputs=grad)
            materialized = raw_gradient.contiguous().clone(memory_format=torch.contiguous_format)
            logical_hex = physical(materialized).hex()
            raw_info = metadata(raw_gradient, logical_hex)
            materialized_info = metadata(materialized, logical_hex)
            after = (physical(base_owner), base._version, view._version,
                     physical(grad_owner), grad._version)
            if before != after:
                raise AssertionError(("actual backward mutated a primal or incoming gradient", index))
            if not base.requires_grad or not base.is_leaf or base._is_view() or base._base is not None:
                raise AssertionError(("explicit independent leaf input", index))
            if not view.requires_grad or not view._is_view() or view.grad_fn is None:
                raise AssertionError(("actual differentiable as_strided view", index))
            if type(view.grad_fn).__name__ != "AsStridedBackward0":
                raise AssertionError(("fixed upstream view history", index, type(view.grad_fn).__name__))
            if (materialized._version != 0 or materialized._is_view() or
                    materialized._base is not None or materialized.requires_grad or
                    materialized.grad_fn is not None or not materialized.is_leaf or
                    materialized.storage_offset() != 0 or not materialized.is_contiguous() or
                    materialized.untyped_storage().nbytes() != base.numel() * base.element_size()):
                raise AssertionError(("materialized ordinary gradient contract", index))
            if list(materialized.shape) != recipe["base"]["shape"]:
                raise AssertionError(("actual input-shaped VJP", index))
            row = dict(index=index, input=recipe, status="success", base=leaf_info,
                       view=view_info, incoming_gradient=grad_info, raw_gradient=raw_info,
                       materialized_gradient=materialized_info,
                       input_storage_and_versions_unchanged=True)
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
            counts["cases"] += 1
            counts["actual_successes"] += 1
            if recipe["category"] in counts and recipe["category"] != "declared_deferred":
                counts[recipe["category"]] += 1
            counts["native_supported" if recipe["native_supported"] else "declared_deferred"] += 1
            counts["original_rank5_geometry"] += recipe["label"] == "original-hold-rank5-geometry"
            if recipe["pattern"] == "all16":
                counts["exhaustive_uint16_cases"] += 1
                counts["exhaustive_uint16_incoming_words"] += 65536
    if inventories != {name: sha((HERE / name).read_bytes()) for name in inventories}:
        raise AssertionError("oracle producers changed during collection")
    report = {
        "schema": "heptatorch.rankn-as-strided-vjp-overlap.reference.v1",
        "status": "PASS_ACTUAL_TORCH_COLLECTION", "torch_version": torch.__version__,
        "torch_file": torch.__file__, "torch_c_extension_sha256": sha(Path(torch._C.__file__).read_bytes()),
        "cpu_capability": torch.backends.cpu.get_cpu_capability(), "threads": torch.get_num_threads(),
        "python": sys.version, "python_executable": sys.executable, "argv": sys.argv,
        "source_files": inventories, "counts": counts,
        "observations_sha256": sha((output / "observations.jsonl").read_bytes()),
        "native_executed": False, "complete_official_installation_custody_claimed": False,
        "automatic_autograd_graph_implemented": False, "original_ad_fill_cases_36_39_closed": False,
        "full_pytorch_rewrite_complete": False,
    }
    (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()

