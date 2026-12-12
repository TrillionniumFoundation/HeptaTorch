#!/usr/bin/env python3
"""Produce actual PyTorch I64 reduction observations in an isolated process."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import struct
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
        raise RuntimeError("reference requires Python -I -B without -O")
    if sys.version_info[:2] != (3, 12) or platform.machine() != "x86_64" or sys.platform != "linux":
        raise RuntimeError("reference requires Linux x86-64 CPython 3.12")
    spec = importlib.util.spec_from_file_location("independent_reduce_inputs", Path(__file__).with_name("cases.py"))
    inputs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inputs)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise RuntimeError("not the fixed official Torch 2.15.0 CPU wheel")
    if any(getattr(torch.version, name, None) is not None for name in ("cuda", "hip", "xpu")):
        raise RuntimeError("the reference must use the fixed CPU backend")
    torch.set_num_threads(1)
    rows = inputs.cases()
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    successes = failures = 0

    def snapshot(x):
        logical = x.clone(memory_format=torch.contiguous_format)
        raw = bytes(logical.untyped_storage())
        assert len(raw) == x.numel() * 8 and logical.storage_offset() == 0
        return dict(shape=list(x.shape), strides=list(x.stride()), offset=x.storage_offset(),
                    numel=x.numel(), dtype=str(x.dtype), width=x.element_size(),
                    logical_hex=raw.hex(), storage_bytes=len(bytes(x.untyped_storage())),
                    requires_grad=x.requires_grad, is_view=bool(x._is_view()), version=x._version)

    with (args.output / "observations.jsonl").open("x") as stream:
        for index, row in enumerate(rows):
            original = bytes.fromhex(row["physical_hex"])
            backing = bytearray(original)
            root = torch.frombuffer(backing, dtype=torch.int64)
            x = torch.as_strided(root, row["shape"], row["strides"], row["offset"]).detach()
            alias_input = inputs.alias_recipe(row)
            alias = torch.as_strided(x, alias_input["shape"], alias_input["strides"], alias_input["offset"]).detach()
            source, alias_source = snapshot(x), snapshot(alias)
            reductions = []
            for action, name in inputs.ACTIONS.items():
                try:
                    value = getattr(torch, name)(x)
                    alias_value = getattr(torch, name)(alias)
                except (RuntimeError, IndexError) as exception:
                    assert x.numel() == 0 and action in (3, 4)
                    reductions.append(dict(action=action, name=name, status="error",
                                           exception_type=type(exception).__name__, message=str(exception)))
                    failures += 1
                    continue
                observed = snapshot(value)
                assert value.dtype == torch.int64 and list(value.shape) == [] and value.numel() == 1
                assert observed["logical_hex"] == snapshot(alias_value)["logical_hex"]
                assert value.untyped_storage()._cdata != x.untyped_storage()._cdata
                assert observed["logical_hex"] == struct.pack("<q", int(value.item())).hex()
                reductions.append(dict(action=action, name=name, status="success", result=observed,
                                       value=int(value.item()), alias_value=int(alias_value.item())))
                successes += 1
            assert snapshot(x) == source and snapshot(alias) == alias_source
            assert bytes(x.untyped_storage()) == bytes(alias.untyped_storage()) == original == bytes(backing)
            assert x.untyped_storage()._cdata == alias.untyped_storage()._cdata
            stream.write(json.dumps(dict(input=row, source=source, alias=alias_source,
                                         reductions=reductions, readonly_operands=True,
                                         shared_alias_storage=True), sort_keys=True)+"\n")
            if (index+1) % 100 == 0:
                stream.flush()
                print(json.dumps(dict(stage="torch-i64-reductions", completed=index+1, total=len(rows))), flush=True)
    raw = (args.output / "observations.jsonl").read_bytes()
    report = dict(status="PASS_RANKN_I64_REDUCE_PINNED_TORCH_REFERENCE", cases=len(rows),
                  reduction_calls=successes+failures, successes=successes, expected_empty_errors=failures,
                  cases_sha256=inputs.digest(rows), observations_sha256=hashlib.sha256(raw).hexdigest(),
                  sources={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in (Path(__file__), Path(__file__).with_name("cases.py"))},
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                  cpu_capability=torch.backends.cpu.get_cpu_capability(), native_executed=False,
                  elapsed_seconds=time.monotonic()-started)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
