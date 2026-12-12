#!/usr/bin/env python3
"""Capture fixed real PyTorch single-dimension I64 reductions, without a model."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if (not sys.flags.isolated or not sys.flags.dont_write_bytecode
            or sys.flags.optimize or sys.version_info[:2] != (3, 12)
            or platform.machine() != "x86_64" or sys.platform != "linux"):
        raise RuntimeError("requires Linux x86-64 CPython3.12 -I -B, assertions enabled")
    spec = importlib.util.spec_from_file_location("dimension_reduce_physical_inputs", HERE / "cases.py")
    inputs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inputs)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if (torch.__version__ != "2.15.0+cpu"
            or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
            or any(getattr(torch.version, k, None) is not None for k in ("cuda", "hip", "xpu"))):
        raise RuntimeError("fixed official PyTorch2.15.0 CPU wheel required")
    torch.set_num_threads(1)
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    rows = inputs.cases()
    successes = empty_errors = invalid_errors = 0
    layout_differences = 0

    def snapshot(value):
        logical = value.clone(memory_format=torch.contiguous_format)
        raw = bytes(logical.untyped_storage())
        assert len(raw) == value.numel() * 8 and logical.storage_offset() == 0
        return dict(shape=list(value.shape), strides=list(value.stride()),
                    offset=value.storage_offset(), numel=value.numel(),
                    dtype=str(value.dtype), width=value.element_size(),
                    logical_hex=raw.hex(), physical_hex=bytes(value.untyped_storage()).hex(),
                    storage_bytes=len(bytes(value.untyped_storage())),
                    requires_grad=value.requires_grad, is_view=bool(value._is_view()),
                    version=value._version)

    with (args.output / "observations.jsonl").open("x") as stream:
        for index, row in enumerate(rows):
            original = bytes.fromhex(row["physical_hex"])
            backing = bytearray(original)
            root = torch.frombuffer(backing, dtype=torch.int64)
            value = torch.as_strided(root, row["shape"], row["strides"], row["offset"]).detach()
            source = snapshot(value)
            reductions = []
            rank = len(row["shape"])
            for request in inputs.requests(row):
                observation = dict(request)
                try:
                    result = getattr(torch, request["name"])(value, dim=request["dim"],
                                                             keepdim=request["keepdim"])
                except (RuntimeError, IndexError) as error:
                    axis = request["dim"] % max(rank, 1)
                    assert rank > 0 and row["shape"][axis] == 0 and request["action"] in (3, 4)
                    observation.update(status="error", error_class="empty-reduced-axis",
                                       exception_type=type(error).__name__, message=str(error))
                    empty_errors += 1
                else:
                    observed = snapshot(result)
                    assert result.dtype == torch.int64 and not result.requires_grad
                    assert result.untyped_storage()._cdata != value.untyped_storage()._cdata
                    assert observed["offset"] == 0 and not observed["is_view"]
                    # Preserve original metadata even if it contradicts C layout.
                    canonical = inputs.base.c_strides(observed["shape"])
                    different = observed["strides"] != canonical
                    layout_differences += int(different)
                    observation.update(status="success", result=observed,
                                       canonical_c_strides=canonical, differs_from_c=different)
                    successes += 1
                reductions.append(observation)
            invalid = []
            if rank in (0, 1, 5, 64) and row["layout"] in ("dense", "multiple-empty"):
                for dim in inputs.invalid_axes(rank):
                    for action, name in inputs.ACTIONS.items():
                        for keepdim in (False, True):
                            try:
                                getattr(torch, name)(value, dim=dim, keepdim=keepdim)
                            except (RuntimeError, IndexError) as error:
                                invalid.append(dict(action=action, name=name, dim=dim,
                                                    dim_bits=dim & inputs.MASK, keepdim=keepdim,
                                                    status="error", error_class="invalid-axis",
                                                    exception_type=type(error).__name__, message=str(error)))
                                invalid_errors += 1
                            else:
                                raise AssertionError((row["id"], dim, "invalid axis unexpectedly accepted"))
            assert snapshot(value) == source and bytes(value.untyped_storage()) == original == bytes(backing)
            stream.write(json.dumps(dict(input=row, source=source, reductions=reductions,
                                         invalid_axes=invalid, readonly_operand=True), sort_keys=True)+"\n")
            if (index + 1) % 50 == 0:
                stream.flush()
                print(json.dumps(dict(stage="torch-i64-single-dimension", completed=index+1,
                                      total=len(rows))), flush=True)
    raw = (args.output / "observations.jsonl").read_bytes()
    report = dict(status="PASS_RANKN_I64_DIM_REDUCE_PINNED_TORCH_REFERENCE", cases=len(rows),
                  reduction_calls=successes+empty_errors, successes=successes,
                  empty_axis_errors=empty_errors, invalid_axis_errors=invalid_errors,
                  default_stride_differences=layout_differences,
                  cases_sha256=inputs.digest(rows), observations_sha256=hashlib.sha256(raw).hexdigest(),
                  sources={name: sha(HERE / name) for name in ("base_cases.py", "cases.py", "reference.py")},
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                  cpu_capability=torch.backends.cpu.get_cpu_capability(), native_executed=False,
                  model_execution_used=False, elapsed_seconds=time.monotonic()-started)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
