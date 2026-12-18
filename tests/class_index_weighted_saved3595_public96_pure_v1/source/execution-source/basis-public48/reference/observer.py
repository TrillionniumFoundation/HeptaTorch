#!/usr/bin/env python3
"""Observe the fixed PyTorch unary-input matmul contract and its original provenance."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def observe(t):
    return dict(dtype={"torch.float32": 0, "torch.float64": 4, "torch.int64": 2}[str(t.dtype)], element_size=t.element_size(), shape=list(t.shape), strides=list(t.stride()),
                numel=t.numel(), storage_bytes=t.untyped_storage().nbytes(), storage_offset=t.storage_offset(),
                version=t._version, requires_grad=t.requires_grad, is_leaf=t.is_leaf, is_view=t._is_view(),
                retains_grad=t.retains_grad, logical_hex=t.detach().contiguous().numpy().tobytes().hex(),
                storage_hex=bytes(t.untyped_storage()).hex())


def execute(torch, spec):
    tensors, snapshots = {}, {}
    row = dict(name=spec["name"], forward={}, cycles=[], held=[], error=None)
    previous, held = {}, []
    for source in spec["inputs"]:
        t = torch.tensor(source["values"], dtype=torch.float64).reshape(source["shape"]).clone()
        t.requires_grad_(source["requires"]); tensors[source["id"]] = t
    for node in spec["nodes"]:
        parent = tensors[node["input"]]; op = node["operation"]
        t = parent.clone() if op == 17 else {12: torch.exp, 13: torch.log, 14: torch.sigmoid, 15: torch.tanh}[op](parent)
        if t.requires_grad:
            t.retain_grad()
        tensors[node["id"]] = t
    guard = spec["guard"]
    if guard and guard["kind"] == "freed":
        t = tensors[guard["target"]]; t.backward(torch.ones_like(t), retain_graph=False)
    y = torch.matmul(tensors[spec["left"]], tensors[spec["right"]]); y.retain_grad(); tensors["y"] = y
    if guard and guard["kind"] in ("saved", "unsaved"):
        tensors[guard["target"]].detach().fill_(guard["value"])
    row["forward"] = {name: observe(t) for name, t in tensors.items()}
    row["gradients_before_backward"] = {name: None if t.grad is None else observe(t.grad)
                                        for name, t in tensors.items()}
    seed = torch.ones_like(y)
    for cycle in range(1 if guard and guard["status"] else 3):
        error = None
        try:
            y.backward(seed, retain_graph=cycle < 2)
        except RuntimeError as exc:
            error = dict(type=type(exc).__name__, message=str(exc))
        group = dict(exception=error, gradients={})
        for name, t in tensors.items():
            gradient = t.grad
            if gradient is None:
                group["gradients"][name] = None
                continue
            same = None if name not in previous else previous[name] is gradient
            group["gradients"][name] = dict(snapshot=observe(gradient), same_as_previous=same)
            previous[name] = gradient
        row["cycles"].append(group)
        if error:
            break
        if cycle == 0:
            for name in spec["clear"]:
                if name in tensors and tensors[name].grad is not None:
                    held.append((name, tensors[name].grad)); tensors[name].grad = None
    row["held"] = [dict(name=name, snapshot=observe(t)) for name, t in held]
    if not (guard and guard["status"]):
        try:
            y.backward(seed)
            row["after_free_exception"] = None
        except RuntimeError as exc:
            row["after_free_exception"] = dict(type=type(exc).__name__, message=str(exc))
    return row


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--oracle-repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    need("torch" not in sys.modules and __debug__, "original provenance precedes Torch import")
    options.output.mkdir(parents=True, exist_ok=False)
    entry_argv, entry_orig_argv = list(sys.argv), list(sys.orig_argv)
    old_cwd = Path.cwd(); source = options.oracle_repo.resolve() / "tests/pytorch_oracle.py"
    oracle_args = [str(source), str(options.output.resolve() / "unused-native"),
                   str(options.output.resolve() / "provenance-failure.json"),
                   str(options.oracle_repo.resolve() / "compatibility/pytorch-oracle-lock.json")]
    try:
        os.chdir(options.oracle_repo); sys.argv = oracle_args
        module_spec = importlib.util.spec_from_file_location("f64_unary_matmul_original_oracle", source)
        oracle = importlib.util.module_from_spec(module_spec); module_spec.loader.exec_module(oracle)
    finally:
        os.chdir(old_cwd); sys.argv = entry_argv
    need(oracle.PROVENANCE["status"] == "PASS" and len(oracle.CHECKS) == 11
         and all(oracle.CHECKS.values()) and oracle.ROWS == [], "all eleven unchanged provenance expressions")
    torch = oracle.torch
    need(torch.backends.cpu.get_cpu_capability() == "AVX2" and torch.get_num_threads() == 1,
         "fixed CPU capability and single thread")
    cases_raw = (HERE / "cases.json").read_bytes(); cases = json.loads(cases_raw)["cases"]
    rng = torch.get_rng_state().clone(); rows = []
    for spec in cases:
        row = execute(torch, spec); rows.append(row)
    need(torch.equal(rng, torch.get_rng_state()), "no CPU RNG changes")
    failures = []
    for spec, row in zip(cases, rows):
        refused = bool(spec["guard"] and spec["guard"]["status"])
        if bool(row["cycles"][0]["exception"]) != refused:
            failures.append(row["name"])
        if not refused and (len(row["cycles"]) != 3 or any(c["exception"] for c in row["cycles"])
                            or row["after_free_exception"] is None):
            failures.append(row["name"])
    result = dict(schema="heptatorch.f64-unary-input-matmul.reference.v1", status="PASS" if not failures else "FAIL",
                  cases=len(rows), failed=failures, rows=rows, case_source=pin(cases_raw),
                  oracle_provenance=oracle.PROVENANCE, original_oracle_source=pin(source.read_bytes()),
                  original_oracle_import_argv=oracle_args, actual_argv=entry_orig_argv,
                  actual_entry_argv=entry_argv, cpu_capability="AVX2", threads=1,
                  native_executed=False, actual_PyTorch_reference_executed=True,
                  full_pytorch_rewrite_complete=False)
    (options.output / "reference.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "failed")}), flush=True)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
