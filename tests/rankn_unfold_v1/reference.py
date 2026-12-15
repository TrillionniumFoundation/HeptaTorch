#!/usr/bin/env python3
"""Observe actual pinned Torch unfold; never use the analytic model as an oracle."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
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
UPSTREAM_SHA = "ea89ebf0352140a392c29db196c010e8c715b9f98f774b47e8a25e0ca8d542ba"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


if hashlib.sha256(HELPER.read_bytes()).hexdigest() != HELPER_SHA:
    raise ValueError("complete independent raw-storage/custody helper changed")
custody = load(HELPER, "unfold_fixed_torch_custody")
cases = load(HERE / "cases.py", "unfold_reference_inputs")
need, canonical, identity = custody.need, custody.canonical, custody.file_identity


def profile(metadata):
    """Native representability, computed only from actual observed output metadata."""
    reasons = []
    if not 1 <= len(metadata["shape"]) <= 64:
        reasons.append("output-rank")
    if any(n < 0 or n > 262144 for n in metadata["shape"]):
        reasons.append("dimension")
    if any(stride < 0 or stride > (1 << 63) - 1 for stride in metadata["strides"]):
        reasons.append("signed-stride")
    if metadata["numel"] > 16777216:
        reasons.append("logical-work-limit")
    prefix = 1
    for extent in metadata["shape"]:
        prefix *= extent
        if prefix > (1 << 64) - 1:
            reasons.append("unsigned-prefix-product")
            break
    return dict(supported=not reasons, reasons=reasons, basis="actual-Torch-output-metadata")


def metadata(value, dtype):
    raw = bytes(value.untyped_storage())
    return dict(dtype=dtype, torch_dtype=str(value.dtype), shape=list(value.shape),
                strides=list(value.stride()), offset=value.storage_offset(), numel=value.numel(),
                width=value.element_size(), storage_bytes=len(raw), physical_hex=raw.hex(),
                version=value._version)


def observe(torch, row):
    root, external = custody.make_tensor(torch, row["input"])
    dtype = row["input"]["dtype"]
    root_impl, root_weak = int(root._cdata), weakref.ref(root)
    source = root.expand(tuple([-1] * len(row["input"]["shape"]))) if row["retained_view"] else root
    del root
    source_weak = weakref.ref(source)
    before = custody.snapshot(source, dtype)
    item = dict(row, input_before=before, input_identity=custody.identity(source, source))
    need(not source.requires_grad and source.grad_fn is None, "reference inputs are no-AD")
    try:
        result = source.unfold(row["dimension"], row["size"], row["step"])
    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as exc:
        after = custody.snapshot(source, dtype)
        need(after == before, "failed actual unfold changed its input")
        item.update(outcome=dict(status="error", exception_type=type(exc).__name__,
                                 exception_module=type(exc).__module__, message=str(exc)),
                    input_after=after,
                    native_profile=dict(supported=None, reasons=[], basis="actual-upstream-error"))
        return item
    after = custody.snapshot(source, dtype)
    need(after == before, "actual unfold changed its input")
    observed = metadata(result, dtype)
    supported = profile(observed)
    same_storage = result.untyped_storage()._cdata == source.untyped_storage()._cdata
    need(same_storage and result._is_view() and not result.requires_grad and result.grad_fn is None,
         "actual unfold is a no-AD alias")
    need(result._base is not None and int(result._base._cdata) == root_impl,
         "actual view retains the original root TensorImpl")
    observed = custody.snapshot(result, dtype, source) if supported["supported"] else dict(
        observed, logical_hex=None, shares_storage=True, logical_bytes_observed=False)
    item.update(outcome=dict(status="success", result=observed, identity=custody.identity(result, source)),
                input_after=after, native_profile=supported)
    del source
    retained_impl = None if result._base is None else int(result._base._cdata)
    need(retained_impl == root_impl, "original root TensorImpl survives input release")
    item["lifetime"] = dict(root_tensor_impl=root_impl, base_after_input_release=retained_impl,
                            root_python_wrapper_retained=root_weak() is not None,
                            source_python_wrapper_retained=source_weak() is not None)
    if supported["supported"]:
        survived = custody.snapshot(result, dtype)
        need(all(survived[key] == observed[key] for key in survived), "view unchanged after input release")
        result.fill_(9)
        changed = custody.snapshot(result, dtype)
        base_after = custody.snapshot(result._base, dtype)
        need(changed["version"] == base_after["version"] == before["version"] + 1,
             "alias mutation increments the shared Version once")
        need(changed["physical_hex"] == base_after["physical_hex"], "root shares changed storage")
        item["mutation"] = dict(value=9, result=changed, root=base_after, external_input_hex=bytes(external).hex())
        item["lifetime"]["result_after_input_release"] = survived
    else:
        # A native representation refusal is distinct from a Torch error.
        # Do not walk or fill a successful view outside the bounded native profile.
        item["mutation"] = None
    del result
    item["lifetime"]["root_python_wrapper_released_after_view_release"] = root_weak() is None
    item["lifetime"]["source_python_wrapper_released_after_view_release"] = source_weak() is None
    return item


def source_identities():
    paths = (Path(__file__).resolve(), HERE / "cases.py", HELPER,
             ROOT / "tools/current_runtime/rankn_unfold_v1/upstream/TensorShape.cpp",
             ROOT / "tools/current_runtime/rankn_unfold_v1/upstream/LICENSE",
             ROOT / "compatibility/pytorch-oracle-lock.json",
             ROOT / "compatibility/pytorch-official-wheel-members.json")
    return {str(path.relative_to(ROOT)): identity(path) for path in paths}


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
    report = dict(schema="heptatorch.rankn-unfold.reference.v1", status="RUNNING",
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
        need(report["sources_before"]["tools/current_runtime/rankn_unfold_v1/upstream/TensorShape.cpp"]["sha256"]
             == UPSTREAM_SHA, "complete fixed official unfold source")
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
        counts = dict(torch_successes=0, torch_errors=0, supported_successes=0, unrepresentable_successes=0)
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
        report.update(status="PASS_ACTUAL_TORCH_UNFOLD_REFERENCE", counts=counts,
                      cases_sha256=observation["sha256"], observations=observation,
                      immutable_installed_members=12567,
                      artifacts={name: identity(output / name) for name in (
                          "installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")})
    except BaseException as exc:
        report.update(status="FAIL_ACTUAL_TORCH_UNFOLD_REFERENCE", exception_type=type(exc).__name__,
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
