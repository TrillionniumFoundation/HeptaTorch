#!/usr/bin/env python3
"""Collect actual pinned Torch roll; never import the analytic model or native implementation."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import sys
import time
import traceback
import weakref

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER = ROOT / "tests/rankn_expand_v1/reference.py"
HELPER_SHA = "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
UPSTREAM = ROOT / "tools/current_runtime/rankn_roll_v1/upstream"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if hashlib.sha256(HELPER.read_bytes()).hexdigest() != HELPER_SHA:
    raise ValueError("complete fixed raw-storage and wheel-custody helper changed")
custody = load(HELPER, "roll_pinned_Torch_custody")
cases = load(HERE / "cases.py", "roll_reference_inputs")
need, canonical, identity = custody.need, custody.canonical, custody.file_identity


def profile(row, metadata=None):
    """Domain classification only; this does not predict a Torch result or error."""
    shape, shifts, dims = row["input"]["shape"], row["shifts"], row["dims"]
    count, maximum = math.prod(shape), (1 << 63) - 1
    reasons = []
    if len(shifts) > 64 or len(dims) > 64:
        reasons.append("argument-count")
    if shifts and count > 16777216 // len(shifts):
        reasons.append("aggregate-copy-work")
    selected = []
    if not dims and len(shifts) == 1:
        if count > 262144:
            reasons.append("flatten-root-dimension")
        step = 1
        if count or len(shape) != 1:
            for extent in reversed(shape):
                if step > maximum:
                    reasons.append("signed-output-stride")
                    break
                step *= max(extent, 1)
        selected = [(count, shifts[0])]
    elif len(shifts) == len(dims) and shape:
        selected = [(shape[axis % len(shape)], shift) for axis, shift in zip(dims, shifts)
                    if -len(shape) <= axis < len(shape)]
    if count and any(shift < 0 and extent - shift > maximum for extent, shift in selected):
        reasons.append("upstream-signed-subtraction-overflow")
    if metadata is not None:
        if len(metadata["shape"]) > 64:
            reasons.append("output-rank")
        if any(n < 0 or n > 262144 for n in metadata["shape"]):
            reasons.append("output-dimension")
        if any(stride < 0 or stride > maximum for stride in metadata["strides"]):
            reasons.append("observed-output-stride")
        if metadata["numel"] > 16777216:
            reasons.append("observed-output-work")
    return dict(supported=not reasons, reasons=reasons,
                basis="original inputs and actual output metadata; native profile independent of Torch outcome")


def metadata(value, dtype):
    raw = bytes(value.untyped_storage())
    return dict(dtype=dtype, torch_dtype=str(value.dtype), shape=list(value.shape),
        strides=list(value.stride()), offset=value.storage_offset(), numel=value.numel(),
        width=value.element_size(), storage_bytes=len(raw), physical_hex=raw.hex(), version=value._version)


def source_identities():
    paths = [Path(__file__).resolve(), HERE / "cases.py", HELPER,
             *sorted(UPSTREAM.glob("*")),
             ROOT / "tools/current_runtime/rankn_unfold_v1/upstream/TensorShape.cpp",
             ROOT / "compatibility/pytorch-oracle-lock.json",
             ROOT / "compatibility/pytorch-official-wheel-members.json"]
    pins = json.loads((UPSTREAM / "sources.json").read_text())
    need(pins["commit"] == custody.GIT and pins["repository"] == "pytorch/pytorch", "fixed official source commit")
    for name, record in pins["files"].items():
        raw = (UPSTREAM / name).read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        need(blob == record["blob"] and identity(UPSTREAM / name) ==
             {key: record[key] for key in ("bytes", "sha256")}, "whole original official Git blob")
    return {str(path.relative_to(ROOT)): identity(path) for path in paths}


def observe(torch, row):
    root, external = custody.make_tensor(torch, row["input"])
    dtype = row["input"]["dtype"]
    root_impl, root_weak = int(root._cdata), weakref.ref(root)
    source = root.expand(tuple([-1] * len(row["input"]["shape"]))) if row["retained_view"] else root
    del root
    source_weak = weakref.ref(source)
    before = custody.snapshot(source, dtype)
    item = dict(row, input_before=before, input_identity=custody.identity(source, source))
    need(not source.requires_grad and source.grad_fn is None, "actual no-AD reference input")
    try:
        result = source.roll(tuple(row["shifts"]), tuple(row["dims"]))
    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as exc:
        after = custody.snapshot(source, dtype)
        need(after == before, "failed actual roll changed source")
        item.update(outcome=dict(status="error", exception_type=type(exc).__name__,
                                 exception_module=type(exc).__module__, message=str(exc)),
                    input_after=after, native_profile=profile(row))
        return item
    after = custody.snapshot(source, dtype)
    need(after == before, "actual roll changed source")
    observed = metadata(result, dtype)
    supported = profile(row, observed)
    need(result.untyped_storage()._cdata != source.untyped_storage()._cdata
         and not result.requires_grad and result.grad_fn is None, "actual independent no-AD copy")
    observed = custody.snapshot(result, dtype) if supported["supported"] else dict(observed, logical_hex=None)
    base = result._base
    observed.update(is_view=result._is_view(), storage_independent=True,
                    version_independent=None, base_shape=None if base is None else list(base.shape),
                    base_strides=None if base is None else list(base.stride()))
    if base is not None:
        need(int(base._cdata) != root_impl and base.untyped_storage()._cdata == result.untyped_storage()._cdata,
             "actual flatten base is independent of the original source")
    del base
    item.update(outcome=dict(status="success", result=observed, identity=custody.identity(result, source)),
                input_after=after, native_profile=supported)
    if not supported["supported"]:
        # Actual success remains success even when this native profile refuses it.
        item.update(input_mutation=None, output_mutation=None,
                    lifetime=dict(executed=False, reason="outside native profile"))
        return item
    source.fill_(9)
    changed_input = custody.snapshot(source, dtype)
    unchanged_output = custody.snapshot(result, dtype)
    need(changed_input["version"] == before["version"] + 1
         and all(unchanged_output[key] == observed[key] for key in unchanged_output),
         "actual copy is independent of input data and Version mutation")
    observed["version_independent"] = True
    external_after_input = bytes(external)
    item["input_mutation"] = dict(value=9, input=changed_input, result=unchanged_output,
                                  external_input_hex=external_after_input.hex())
    del source
    survived = custody.snapshot(result, dtype)
    need(survived == unchanged_output, "copy survives complete Python input release")
    item["lifetime"] = dict(executed=True, result_after_input_release=survived,
        root_python_wrapper_retained=root_weak() is not None,
        source_python_wrapper_retained=source_weak() is not None)
    result.fill_(9)
    changed = custody.snapshot(result, dtype)
    need(changed["version"] == observed["version"] + 1 and bytes(external) == external_after_input,
         "actual output mutation does not change original input Storage")
    base_after = None if result._base is None else custody.snapshot(result._base, dtype)
    if base_after is not None:
        need(base_after["version"] == changed["version"] and base_after["physical_hex"] == changed["physical_hex"],
             "internal flatten root shares only its own output mutation")
    item["output_mutation"] = dict(value=9, result=changed, base=base_after,
                                   external_input_hex=bytes(external).hex())
    del result
    return item


UPSTREAM_SHA = "bac2290f470a3a7f1bc33e48e7eef75d67f334869e361f0e35e0cf595cd13269"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--emit-cases", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--lock", type=Path)
    args = parser.parse_args()
    rows = cases.cases()
    if args.emit_cases:
        args.emit_cases.parent.mkdir(parents=True, exist_ok=True)
        with args.emit_cases.open("x") as stream:
            for row in rows:
                stream.write(canonical(row) + "\n")
        print(canonical(dict(status="INPUT_RECIPES_ONLY", cases=len(rows),
                             population_sha256=cases.digest(rows), torch_executed=False,
                             file=identity(args.emit_cases))))
        return
    need(args.wheel is not None, "actual reference requires its exact --wheel")
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "use Python -I -B without -O")
    need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
         and platform.machine() == "x86_64" and sys.platform == "linux", "Linux x86-64 CPython3.12")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.rankn-roll.reference.v1", status="RUNNING",
                  cases=0, planned_cases=len(rows), population_sha256=cases.digest(rows),
                  native_executed=False, torch_executed=False,
                  whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False,
                  custody_scope="exact wheel plus all immutable installed members before and after actual execution")
    lock, started = None, time.monotonic()
    try:
        if args.lock is not None:
            lock = args.lock.resolve(strict=True).open("rb")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            info = os.fstat(lock.fileno())
            report["lock"] = dict(path=str(args.lock.resolve()), device=info.st_dev, inode=info.st_ino,
                                  held_before_torch_import=True, operation="LOCK_EX|LOCK_NB")
        report["sources_before"] = source_identities()
        need(report["sources_before"]["tools/current_runtime/rankn_roll_v1/upstream/TensorTransformations.cpp"]["sha256"]
             == UPSTREAM_SHA, "complete fixed official roll source")
        report["wheel_before"] = identity(args.wheel)
        need(report["wheel_before"] == custody.WHEEL, "original exact official CPU wheel")
        anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
        need(identity(anchor_path)["sha256"] == custody.ANCHOR, "complete immutable member anchor")
        anchor = json.loads(anchor_path.read_bytes())
        need(anchor["wheel"]["sha256"] == custody.WHEEL["sha256"] and len(anchor["members"]) == 13337,
             "original complete official member census")
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        need("torch" not in sys.modules, "Torch imported before admission")
        import torch
        need(str(torch.__version__) == custody.VERSION and torch.version.git_version == custody.GIT,
             "exact Torch package version and source commit")
        need(all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")),
             "CPU-only reference")
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability() == "AVX2", "AVX2 execution profile")
        installed_before = custody.installed_members(torch, anchor)
        custody.dump(output / "installed-before.json", installed_before)
        library = str(Path(installed_before["root"]) / "torch/lib/libtorch_cpu.so")
        maps_before = Path("/proc/self/maps").read_text()
        need(library in maps_before, "actual pinned libtorch_cpu mapping")
        (output / "maps-before.txt").write_text(maps_before)
        report["process"] = dict(pid=os.getpid(), executable=str(Path(sys.executable).resolve()),
                                 python=identity(sys.executable), python_version=sys.version, argv=sys.orig_argv,
                                 torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                                 flags={name: getattr(sys.flags, name) for name in (
                                     "isolated", "ignore_environment", "no_user_site", "dont_write_bytecode", "optimize")})
        counts = dict(torch_successes=0, torch_errors=0, supported_successes=0, unrepresentable_successes=0,
                      supported_errors=0, unrepresentable_errors=0)
        with (output / "cases.jsonl").open("x") as stream:
            for row in rows:
                report["torch_executed"] = True
                actual = observe(torch, row)
                stream.write(canonical(actual) + "\n")
                stream.flush()
                if actual["outcome"]["status"] == "success":
                    counts["torch_successes"] += 1
                    key = "supported_successes" if actual["native_profile"]["supported"] else "unrepresentable_successes"
                    counts[key] += 1
                else:
                    counts["torch_errors"] += 1
                    key = "supported_errors" if actual["native_profile"]["supported"] else "unrepresentable_errors"
                    counts[key] += 1
                report["cases"] += 1
        installed_after = custody.installed_members(torch, anchor)
        custody.dump(output / "installed-after.json", installed_after)
        need(installed_before == installed_after, "complete immutable installation unchanged")
        maps_after = Path("/proc/self/maps").read_text()
        need(library in maps_after, "actual pinned mapping after execution")
        (output / "maps-after.txt").write_text(maps_after)
        report["sources_after"], report["wheel_after"] = source_identities(), identity(args.wheel)
        need(report["sources_before"] == report["sources_after"] and report["wheel_before"] == report["wheel_after"],
             "whole producer sources and original wheel unchanged")
        observation = identity(output / "cases.jsonl")
        report.update(status="PASS_ACTUAL_TORCH_ROLL_REFERENCE", counts=counts,
                      cases_sha256=observation["sha256"], observations=observation,
                      immutable_installed_members=12567,
                      artifacts={name: identity(output / name) for name in (
                          "installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")})
    except BaseException as exc:
        report.update(status="FAIL_ACTUAL_TORCH_ROLL_REFERENCE", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        custody.dump(output / "report.json", report)
        if lock is not None:
            lock.close()
    print(canonical({name: report[name] for name in (
        "status", "cases", "counts", "population_sha256", "native_executed", "torch_executed")}))


if __name__ == "__main__":
    main()
