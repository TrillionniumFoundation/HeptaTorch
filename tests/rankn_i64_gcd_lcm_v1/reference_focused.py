#!/usr/bin/env python3
"""Actual fixed Torch binary operations, preserving default output strides."""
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


def file_sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lock", type=Path)
    args = parser.parse_args()
    if not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize:
        raise RuntimeError("reference requires Python -I -B without -O")
    if sys.version_info[:2] != (3, 12) or platform.machine() != "x86_64" or sys.platform != "linux":
        raise RuntimeError("reference requires Linux x86-64 CPython 3.12")
    lock = None
    if args.lock:
        lock = args.lock.open("a")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    spec = importlib.util.spec_from_file_location("binary_independent_recipes", Path(__file__).with_name("focused_cases.py"))
    inputs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inputs)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise RuntimeError("not the fixed official CPU Torch build")
    if any(getattr(torch.version, name, None) is not None for name in ("cuda", "hip", "xpu")):
        raise RuntimeError("reference requires the CPU backend")
    torch.set_num_threads(1)
    rows = inputs.cases()
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    package_root = Path(torch.__file__).resolve().parent
    identity_paths = [Path(torch.__file__).resolve(), Path(torch._C.__file__).resolve(),
                      package_root / "lib/libtorch_cpu.so"]
    identities_before = {str(path): dict(sha256=file_sha(path), bytes=path.stat().st_size)
                         for path in identity_paths}
    (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
    successes = failures = differing_strides = 0

    def snapshot(x):
        canonical = x.clone(memory_format=torch.contiguous_format)
        raw = bytes(canonical.untyped_storage())
        assert len(raw) == x.numel()*8 and canonical.storage_offset() == 0
        return dict(shape=list(x.shape), strides=list(x.stride()), offset=x.storage_offset(),
                    numel=x.numel(), dtype=str(x.dtype), width=x.element_size(),
                    logical_hex=raw.hex(), storage_bytes=len(bytes(x.untyped_storage())),
                    physical_hex=bytes(x.untyped_storage()).hex(),
                    requires_grad=x.requires_grad, is_view=bool(x._is_view()), version=x._version,
                    is_contiguous=x.is_contiguous())

    def create(row):
        backing = bytearray.fromhex(row["physical_hex"])
        root = torch.frombuffer(backing, dtype=torch.int64)
        return torch.as_strided(root, row["shape"], row["strides"], row["offset"]).detach()

    with (args.output / "observations.jsonl").open("x") as stream:
        for index, row in enumerate(rows):
            left = create(row["left"])
            if row["relation"] == "same-handle":
                right = left
            elif row["relation"] == "shared-storage":
                recipe = row["right"]
                right = torch.as_strided(left, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
            else:
                right = create(row["right"])
            before_left, before_right = snapshot(left), snapshot(right)
            results = []
            for action, name in inputs.ACTIONS.items():
                try:
                    value = getattr(torch, name)(left, right)
                except RuntimeError as exception:
                    assert row["mode"] == "incompatible"
                    results.append(dict(action=action, name=name, status="error",
                                        exception_type=type(exception).__name__, message=str(exception)))
                    failures += 1
                    continue
                default = snapshot(value)
                contiguous_value = value.clone(memory_format=torch.contiguous_format)
                contiguous = snapshot(contiguous_value)
                assert value.dtype == contiguous_value.dtype == torch.int64
                assert contiguous["strides"] == inputs.c_strides(contiguous["shape"])
                assert default["logical_hex"] == contiguous["logical_hex"]
                assert contiguous["physical_hex"] == contiguous["logical_hex"] and contiguous["offset"] == 0
                assert value.untyped_storage()._cdata not in (left.untyped_storage()._cdata, right.untyped_storage()._cdata)
                differs = default["strides"] != contiguous["strides"]
                differing_strides += int(differs)
                results.append(dict(action=action, name=name, status="success",
                                    default=default, explicit_contiguous=contiguous,
                                    default_strides_differ_from_contract=differs))
                successes += 1
            assert snapshot(left) == before_left and snapshot(right) == before_right
            assert bytes(left.untyped_storage()).hex() == row["left"]["physical_hex"]
            assert bytes(right.untyped_storage()).hex() == row["right"]["physical_hex"]
            same_storage = left.untyped_storage()._cdata == right.untyped_storage()._cdata
            assert same_storage == (row["relation"] != "independent")
            stream.write(json.dumps(dict(input=row, left=before_left, right=before_right,
                                         results=results, shared_storage=same_storage,
                                         same_tensor=left is right, readonly_operands=True), sort_keys=True)+"\n")
            if (index+1) % 200 == 0:
                stream.flush()
                print(json.dumps(dict(stage="torch-i64-binary", completed=index+1, total=len(rows))), flush=True)
    identities_after = {str(path): dict(sha256=file_sha(path), bytes=path.stat().st_size)
                        for path in identity_paths}
    assert identities_before == identities_after
    (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
    raw = (args.output / "observations.jsonl").read_bytes()
    report = dict(status="PASS_FOCUSED_I64_GCD_LCM_ACTUAL_TORCH", cases=len(rows),
                  calls=successes+failures, successes=successes, expected_broadcast_errors=failures,
                  default_stride_differences=differing_strides,
                  native_output_contract="default Torch output strides and physical bytes; C clone retained separately",
                  cases_sha256=inputs.digest(rows), observations_sha256=hashlib.sha256(raw).hexdigest(),
                  sources={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in (Path(__file__), Path(__file__).with_name("focused_cases.py"), Path(__file__).with_name("cases.py"), Path(__file__).with_name("base_cases.py"))},
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                  cpu_capability=torch.backends.cpu.get_cpu_capability(), native_executed=False,
                  package_files_before=identities_before, package_files_after=identities_after,
                  source_package_authentication="three loaded package members; not full installation custody",
                  elapsed_seconds=time.monotonic()-started)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
