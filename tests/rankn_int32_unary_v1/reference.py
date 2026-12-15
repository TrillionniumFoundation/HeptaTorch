#!/usr/bin/env python3
"""Collect actual pinned Torch CPU Int32 unary outputs and complete physical layout."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import platform
import sys
import time


def sha(path):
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
    spec = importlib.util.spec_from_file_location("unary_independent_inputs", Path(__file__).with_name("cases.py"))
    inputs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inputs)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    if str(torch.__version__) != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise RuntimeError("not the pinned CPU Torch build")
    if any(getattr(torch.version, name, None) is not None for name in ("cuda", "hip", "xpu")):
        raise RuntimeError("reference requires the CPU backend")
    torch.set_num_threads(1)
    rows = inputs.cases()
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    root = Path(torch.__file__).resolve().parent
    paths = [Path(torch.__file__).resolve(), Path(torch._C.__file__).resolve(), root / "lib/libtorch_cpu.so"]
    before = {str(p): dict(sha256=sha(p), bytes=p.stat().st_size) for p in paths}
    maps_before = Path("/proc/self/maps").read_text()

    def snapshot(value):
        physical = bytes(value.untyped_storage())
        raw = bytearray()
        # Empty huge shapes must not materialize ranges for unused dimensions.
        if value.numel():
            for coordinates in itertools.product(*(range(size) for size in value.shape)):
                offset = 4 * (value.storage_offset() + sum(i * s for i, s in zip(coordinates, value.stride())))
                raw.extend(physical[offset:offset + 4])
        assert len(raw) == value.numel() * 4
        return dict(shape=list(value.shape), strides=list(value.stride()), offset=value.storage_offset(),
                    numel=value.numel(), dtype=str(value.dtype), width=value.element_size(),
                    logical_hex=raw.hex(), storage_bytes=len(physical), physical_hex=physical.hex())

    successes = errors = layout_checks = 0
    output = args.output / "observations.jsonl.gz"
    with output.open("xb") as raw_stream, gzip.GzipFile(fileobj=raw_stream, mode="wb", mtime=0) as stream:
        for number, row in enumerate(rows):
            backing = bytearray.fromhex(row["physical_hex"])
            base = torch.frombuffer(backing, dtype=torch.int32) if backing else torch.empty(0, dtype=torch.int32)
            source = torch.as_strided(base, row["shape"], row["strides"], row["offset"]).detach()
            source_before = snapshot(source)
            results = []
            for action, name in inputs.ACTIONS.items():
                try:
                    result = getattr(torch, name)(source)
                except (RuntimeError, IndexError, ValueError) as exc:
                    results.append(dict(action=action, name=name, status="error", exception_type=type(exc).__name__, message=str(exc)))
                    errors += 1
                else:
                    observed = snapshot(result)
                    assert result.dtype == torch.int32 and not result.requires_grad
                    assert result.untyped_storage()._cdata != source.untyped_storage()._cdata
                    results.append(dict(action=action, name=name, status="success", result=observed))
                    successes += 1
            # Directly measure the layout reuse premise separately from unary values.
            try:
                repeated = torch.add(source, source)
            except RuntimeError as exc:
                binary_layout = dict(status="error", exception_type=type(exc).__name__, message=str(exc))
            else:
                binary_layout = dict(status="success", shape=list(repeated.shape), strides=list(repeated.stride()))
            for result in results:
                if result["status"] == binary_layout["status"] == "success":
                    assert result["result"]["shape"] == binary_layout["shape"]
                    assert result["result"]["strides"] == binary_layout["strides"]
                    layout_checks += 1
            assert snapshot(source) == source_before and source_before["physical_hex"] == row["physical_hex"]
            item = dict(input=row, source=source_before, results=results, repeated_operand_layout=binary_layout)
            stream.write((json.dumps(item, sort_keys=True) + "\n").encode())
            if (number + 1) % 200 == 0:
                print(json.dumps(dict(stage="torch-int32-unary", completed=number + 1, total=len(rows))), flush=True)
    after = {str(p): dict(sha256=sha(p), bytes=p.stat().st_size) for p in paths}
    assert before == after
    (args.output / "maps-before.txt").write_text(maps_before)
    (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
    report = dict(status="PASS_RANKN_INT32_UNARY_PINNED_TORCH_REFERENCE", cases=len(rows), calls=successes+errors,
                  successes=successes, errors=errors, repeated_operand_layout_checks=layout_checks,
                  cases_sha256=inputs.digest(rows), observations_sha256=sha(output), observation_format="gzip-jsonl",
                  sources={p.name: sha(p) for p in (Path(__file__), Path(__file__).with_name("cases.py"), Path(__file__).with_name("base_cases.py"))},
                  torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                  python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                  cpu_capability=torch.backends.cpu.get_cpu_capability(), native_executed=False,
                  package_files_before=before, package_files_after=after,
                  source_package_authentication="version/git plus retained before/after identities of three loaded package files",
                  elapsed_seconds=time.monotonic() - started)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
