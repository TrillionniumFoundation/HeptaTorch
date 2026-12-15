#!/usr/bin/env python3
"""Actual fixed CPU Torch triangular-index observations; no HIA execution."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPER = ROOT / "tests/rankn_expand_v1/reference.py"
HELPER_SHA = "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
SCHEMA = "heptatorch.triidx32.reference.v1"
SUCCESS = "PASS_ACTUAL_PINNED_TORCH_INT32_INDICES_REFERENCE"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

need(hashlib.sha256(HELPER.read_bytes()).hexdigest() == HELPER_SHA,
     "complete unchanged raw-storage and installed-member helper")
custody = load(HELPER, "triangle_independent_storage_custody")
fixtures = load(HERE / "cases.py", "triangle_independent_inputs")
canonical, identity = custody.canonical, custody.file_identity

def dump(path, value):
    with path.open("x") as stream:
        stream.write(canonical(value) + "\n")

def source_identities():
    names = ("tests/rankn_triidx32_v1/cases.py", "tests/rankn_triidx32_v1/reference.py",
             "tests/rankn_triidx32_v1/reference_rows.py", "tests/rankn_expand_v1/reference.py",
             "compatibility/pytorch-oracle-lock.json", "compatibility/pytorch-official-wheel-members.json",
             "tests/rankn_triangle_indices_v1/cases.py")
    return {name: identity(ROOT / name) for name in names}

def observe(torch, row):
    item = dict(id=row["id"], recipe=row, recipe_sha256=fixtures.digest(row),
                actual_torch_executed=True, native_executed=False)
    op = torch.tril_indices if row["action"] == 1 else torch.triu_indices
    try:
        result = op(row["rows"], row["columns"], offset=row["diagonal"],
                    dtype=torch.int32, device="cpu", layout=torch.strided)
    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as exc:
        item["outcome"] = dict(status="error", exception_type=type(exc).__name__,
                               exception_module=type(exc).__module__, message=str(exc))
        return item
    second = op(row["rows"], row["columns"], offset=row["diagonal"],
                dtype=torch.int32, device="cpu", layout=torch.strided)
    first_snapshot = custody.snapshot(result, 7, second)
    second_snapshot = custody.snapshot(second, 7, result)
    first_identity = custody.identity(result, None)
    second_identity = custody.identity(second, None)
    need(first_snapshot == second_snapshot and not first_snapshot["shares_storage"],
         "actual duplicate factory calls return equal independent output")
    need(first_identity["tensor_impl"] != second_identity["tensor_impl"]
         and first_identity["storage_impl"] != second_identity["storage_impl"],
         "actual fresh Tensor and Storage including empty outputs")
    need(not result.requires_grad and result.grad_fn is None and not result._is_view(),
         "actual factory result has no autograd/view state")
    result.fill_(9)
    need(custody.snapshot(second, 7, result) == second_snapshot,
         "actual duplicate output survives first-output mutation")
    item["outcome"] = dict(status="success", result=first_snapshot,
        identity=first_identity, duplicate_result=second_snapshot,
        duplicate_identity=second_identity, duplicate_survived_mutation=True)
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--emit-cases", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--lock", type=Path)
    args = parser.parse_args()
    rows = fixtures.cases()
    if args.emit_cases is not None:
        args.emit_cases.parent.mkdir(parents=True, exist_ok=True)
        dump(args.emit_cases, rows)
        print(canonical(dict(status="INPUT_RECIPES_ONLY", coverage=fixtures.coverage(rows),
            population_sha256=fixtures.digest(rows), artifact=identity(args.emit_cases), torch_executed=False)))
        return
    need(args.wheel is not None, "actual execution requires the complete original --wheel")
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "use Python -I -B without optimization")
    need(sys.version_info[:2] == (3,12) and platform.python_implementation() == "CPython"
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "fixed Linux x86-64 CPython3.12 reference profile")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical output path")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema=SCHEMA, status="RUNNING", actual_torch_executed=False,
        torch_executed=False, native_executed=False, planned_cases=len(rows), cases=0,
        population_sha256=fixtures.digest(rows), coverage=fixtures.coverage(rows),
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False,
        custody_scope="complete official wheel and all immutable installed members before/after; actual process maps",
        complete_python_support_custody="requires separate unchanged private-environment supervisor")
    lock, started = None, time.monotonic()
    try:
        if args.lock is not None:
            selected = args.lock.resolve(strict=True)
            lock = selected.open("rb")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            info = os.fstat(lock.fileno())
            report["lock"] = dict(path=str(selected), device=info.st_dev, inode=info.st_ino,
                operation="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        report["sources_before"] = source_identities()
        report["wheel_before"] = identity(args.wheel)
        need(report["wheel_before"] == custody.WHEEL, "entire original fixed official CPU wheel")
        anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
        need(identity(anchor_path)["sha256"] == custody.ANCHOR, "complete immutable member anchor")
        anchor = json.loads(anchor_path.read_bytes())
        need(anchor["wheel"]["sha256"] == custody.WHEEL["sha256"]
             and len(anchor["members"]) == 13337, "original complete member census")
        dump(output / "population.json", rows)
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        need("torch" not in sys.modules, "Torch import occurs after input admission")
        import torch
        need(str(torch.__version__) == custody.VERSION and torch.version.git_version == custody.GIT,
             "exact Torch version and source commit")
        need(all(getattr(torch.version,k,None) is None for k in ("cuda","hip","xpu")),
             "CPU-only reference")
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability() == "AVX2", "actual AVX2 dispatch")
        before = custody.installed_members(torch, anchor)
        dump(output / "installed-before.json", before)
        library = str(Path(before["root"]) / "torch/lib/libtorch_cpu.so")
        maps_before = Path("/proc/self/maps").read_text()
        need(library in maps_before, "verified libtorch_cpu actually mapped")
        (output / "maps-before.txt").write_text(maps_before)
        report["process"] = dict(pid=os.getpid(), executable=str(Path(sys.executable).resolve()),
            python=identity(sys.executable), python_version=sys.version, argv=sys.orig_argv,
            prefix=sys.prefix, base_prefix=sys.base_prefix, sys_path=list(sys.path),
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
            flags={k:getattr(sys.flags,k) for k in
                   ("isolated","ignore_environment","no_user_site","dont_write_bytecode","optimize")})
        counts = dict(success=0, error=0)
        with gzip.open(output / "cases.jsonl.gz", "wt", encoding="utf-8") as stream:
            with torch.no_grad():
                for row in rows:
                    report["current_case"] = row["id"]
                    report["actual_torch_executed"] = report["torch_executed"] = True
                    observed = observe(torch,row)
                    stream.write(canonical(observed) + "\n")
                    counts[observed["outcome"]["status"]] += 1
                    report["cases"] += 1
                    if report["cases"] % 256 == 0:
                        stream.flush()
                        print(canonical(dict(completed=report["cases"], planned=len(rows))), flush=True)
        after = custody.installed_members(torch,anchor)
        dump(output / "installed-after.json",after)
        need(before == after,"complete immutable installation unchanged")
        maps_after = Path("/proc/self/maps").read_text()
        need(library in maps_after,"same verified libtorch_cpu mapped after execution")
        (output / "maps-after.txt").write_text(maps_after)
        report["sources_after"],report["wheel_after"] = source_identities(),identity(args.wheel)
        need(report["sources_before"] == report["sources_after"]
             and report["wheel_before"] == report["wheel_after"],
             "full producer inputs and original wheel unchanged")
        need(report["cases"] == len(rows),"complete planned actual population")
        report.update(status=SUCCESS,counts=counts,immutable_installed_members=12567,
            observations=identity(output / "cases.jsonl.gz"),
            artifacts={name:identity(output / name) for name in
                       ("population.json","installed-before.json","installed-after.json",
                        "maps-before.txt","maps-after.txt")})
        report.pop("current_case",None)
    except BaseException as exc:
        report.update(status="FAIL_ACTUAL_PINNED_TORCH_TRIANGLE_INDICES_REFERENCE",
            exception_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic()-started
        dump(output / "report.json",report)
        if lock is not None:
            lock.close()
    print(canonical({k:report[k] for k in
        ("status","cases","counts","population_sha256","actual_torch_executed","native_executed")}))

if __name__ == "__main__":
    main()
