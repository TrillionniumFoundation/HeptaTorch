#!/usr/bin/env python3
"""Run real pinned PyTorch independently of the native implementation."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--case-limit", type=int)
    args = ap.parse_args()
    if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
        raise RuntimeError("run reference with Python -I -B, without -O")
    if sys.version_info[:2] != (3, 12) or platform.machine() != "x86_64" or sys.platform != "linux":
        raise RuntimeError("reference requires Linux x86-64 CPython 3.12")
    spec = importlib.util.spec_from_file_location("rankn_independent_inputs", Path(__file__).with_name("cases.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise RuntimeError("reference does not match the fixed official 2.15.0 CPU build")
    if any(getattr(torch.version, k, None) is not None for k in ("cuda", "hip", "xpu")):
        raise RuntimeError("reference must use the fixed CPU backend")
    torch.set_num_threads(1)
    rows = module.cases()
    if args.case_limit is not None:
        rows = rows[:args.case_limit]
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()

    def snapshot(x):
        logical = x.clone(memory_format=torch.contiguous_format)
        assert logical.storage_offset() == 0
        raw = bytes(logical.untyped_storage())
        assert len(raw) == x.numel() * x.element_size()
        return dict(shape=list(x.shape), strides=list(x.stride()), offset=x.storage_offset(),
                    numel=x.numel(), dtype=str(x.dtype), width=x.element_size(),
                    logical_hex=raw.hex(), contiguous_strides=list(logical.stride()),
                    storage_bytes=len(bytes(x.untyped_storage())), requires_grad=x.requires_grad,
                    is_view=bool(x._is_view()), version=x._version)

    with (args.output / "observations.jsonl").open("x") as out:
        for index, row in enumerate(rows):
            raw = bytearray.fromhex(row["physical_hex"])
            root = torch.frombuffer(raw, dtype=getattr(torch, row["dtype_name"]))
            x = torch.as_strided(root, row["shape"], row["strides"], row["offset"]).detach()
            alias_row = module.alias_recipe(row)
            alias = torch.as_strided(x, alias_row["shape"], alias_row["strides"], alias_row["offset"]).detach()
            copy = x.clone(memory_format=torch.contiguous_format)
            source_before = bytes(x.untyped_storage())
            observed = snapshot(x)
            alias_observed = snapshot(alias)
            copy_observed = snapshot(copy)
            assert bytes(x.untyped_storage()) == source_before == bytes.fromhex(row["physical_hex"])
            assert alias.untyped_storage()._cdata == x.untyped_storage()._cdata
            assert copy.untyped_storage()._cdata != x.untyped_storage()._cdata
            out.write(json.dumps(dict(input=row, source=observed, alias=alias_observed, copy=copy_observed,
                                      shared_alias_storage=True, independent_copy_storage=True), sort_keys=True)+"\n")
            if (index + 1) % 100 == 0:
                out.flush()
                print(json.dumps(dict(stage="torch-reference", completed=index+1, total=len(rows))), flush=True)
    original = (args.output / "observations.jsonl").read_bytes()
    sources = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__), Path(__file__).with_name("cases.py"))}
    report = dict(status="PASS_RANKN_PINNED_TORCH_REFERENCE", cases=len(rows),
                  full_matrix=len(rows) == 1656, cases_sha256=module.digest(rows),
                  observations_sha256=hashlib.sha256(original).hexdigest(), sources=sources,
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                  cpu_capability=torch.backends.cpu.get_cpu_capability(), native_executed=False,
                  elapsed_seconds=time.monotonic()-started)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
