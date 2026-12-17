#!/usr/bin/env python3
"""Actual pinned Torch CPU calls for all Int32 reduction requests and output dtypes."""
import argparse
import fcntl
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import platform
import sys
import time

HERE = Path(__file__).resolve().parent
SOURCE_NAMES = ("base_cases.py", "dim_cases.py", "multi_cases.py", "cases.py", "reference.py")


def fact(path):
    path = Path(path)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return dict(bytes=path.stat().st_size, sha256=digest.hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    if (not sys.flags.isolated or not sys.flags.dont_write_bytecode or sys.flags.optimize
            or sys.version_info[:2] != (3, 12) or platform.machine() != "x86_64"
            or sys.platform != "linux"):
        raise RuntimeError("Linux x86-64 CPython3.12 -I -B with assertions required")
    lock = args.lock.resolve().open("a")
    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    spec = importlib.util.spec_from_file_location("actual_int32_reduction_inputs", HERE / "cases.py")
    inputs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inputs)
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[name] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    assert str(torch.__version__) == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    assert all(getattr(torch.version, key, None) is None for key in ("cuda", "hip", "xpu"))
    torch.set_num_threads(1)
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    root = Path(torch.__file__).resolve().parent
    package_paths = (Path(torch.__file__).resolve(), Path(torch._C.__file__).resolve(), root / "lib/libtorch_cpu.so")
    before = {str(path): fact(path) for path in package_paths}
    source_before = {name: fact(HERE / name) for name in SOURCE_NAMES}
    executable = Path(sys.executable).resolve(strict=True)
    executable_before = fact(executable)
    maps_before = Path("/proc/self/maps").read_bytes()
    started = time.monotonic()
    rows = inputs.cases()
    successes = errors = invalid_errors = 0

    def snapshot(value):
        physical = bytes(value.untyped_storage())
        width = value.element_size()
        raw = bytearray()
        if value.numel():
            for coordinate in itertools.product(*(range(n) for n in value.shape)):
                offset = width * (value.storage_offset() + sum(i * s for i, s in zip(coordinate, value.stride())))
                assert 0 <= offset <= len(physical) - width
                raw.extend(physical[offset:offset + width])
        assert len(raw) == value.numel() * width
        return dict(shape=list(value.shape), strides=list(value.stride()), offset=value.storage_offset(),
                    numel=value.numel(), dtype=str(value.dtype), width=width,
                    logical_hex=raw.hex(), physical_hex=physical.hex(), storage_bytes=len(physical),
                    requires_grad=value.requires_grad, is_view=bool(value._is_view()), version=value._version)

    def invoke(value, request):
        kwargs = {}
        if request["dtype"]:
            kwargs["dtype"] = {2: torch.int64, 7: torch.int32}[request["dtype"]]
        dims = request["dims"]
        if dims is not None or request["keepdim"]:
            # torch.prod has a single-axis overload. A tuple is passed only to
            # the deliberately unsupported overload observations below.
            kwargs["dim"] = dims[0] if request["action"] == 2 and dims is not None and len(dims) == 1 else (
                None if dims is None else tuple(dims))
            kwargs["keepdim"] = request["keepdim"]
        return getattr(torch, request["name"])(value, **kwargs)

    with (args.output / "observations.jsonl").open("x") as stream:
        for index, row in enumerate(rows):
            original = bytes.fromhex(row["physical_hex"])
            backing = bytearray(original)
            base = torch.frombuffer(backing, dtype=torch.int32)
            value = torch.as_strided(base, row["shape"], row["strides"], row["offset"]).detach()
            source = snapshot(value)
            assert source["physical_hex"] == row["physical_hex"]
            observations, invalid = [], []
            for is_invalid, requests in ((False, inputs.requests(row)), (True, inputs.invalid_requests(row))):
                for request in requests:
                    observed = dict(request)
                    try:
                        result = invoke(value, request)
                    except (RuntimeError, IndexError) as error:
                        observed.update(status="error", exception_type=type(error).__name__, message=str(error))
                        if is_invalid:
                            invalid_errors += 1
                        else:
                            assert request["action"] in (3, 4) and value.numel() == 0
                            errors += 1
                    else:
                        assert not is_invalid
                        expected_dtype = (torch.int32 if request["action"] in (3, 4) else torch.int64) if request["dtype"] == 0 else {
                            2: torch.int64, 7: torch.int32}[request["dtype"]]
                        assert result.dtype == expected_dtype and not result.requires_grad
                        assert result.untyped_storage()._cdata != value.untyped_storage()._cdata
                        actual = snapshot(result)
                        assert actual["offset"] == 0 and not actual["is_view"] and actual["version"] == 0
                        observed.update(status="success", result=actual)
                        successes += 1
                    (invalid if is_invalid else observations).append(observed)
            assert snapshot(value) == source and bytes(value.untyped_storage()) == original == bytes(backing)
            stream.write(json.dumps(dict(input=row, source=source, reductions=observations,
                                         invalid_axes=invalid, readonly_operand=True), sort_keys=True) + "\n")
            if (index + 1) % 100 == 0:
                stream.flush()
                print(json.dumps(dict(stage="actual-torch-int32-reduction", completed=index + 1, total=len(rows))), flush=True)
    selected = {row["id"]: row for row in rows}
    overloads = []
    for item in inputs.unsupported_requests():
        row = selected[item["input_id"]]
        backing = bytearray.fromhex(row["physical_hex"])
        value = torch.as_strided(torch.frombuffer(backing, dtype=torch.int32),
                                 row["shape"], row["strides"], row["offset"]).detach()
        source = snapshot(value)
        try:
            invoke(value, item["request"])
        except TypeError as error:
            overloads.append(dict(item, status="error", exception_type="TypeError", message=str(error)))
        else:
            raise AssertionError(("unsupported overload accepted by pinned Torch", item))
        assert snapshot(value) == source and bytes(backing).hex() == row["physical_hex"]
    (args.output / "unsupported.json").write_text(json.dumps(overloads, indent=2, sort_keys=True) + "\n")
    assert (len(rows), successes, errors, invalid_errors, len(overloads)) == (3086, 321811, 3464, 2060, 39)
    after = {str(path): fact(path) for path in package_paths}
    assert before == after and source_before == {name: fact(HERE / name) for name in SOURCE_NAMES}
    assert executable_before == fact(executable)
    (args.output / "maps-before.txt").write_bytes(maps_before)
    (args.output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
    report = dict(status="PASS_RANKN_INT32_REDUCTION_ACTUAL_TORCH_REFERENCE",
        cases=len(rows), reduction_calls=successes + errors, successes=successes, empty_axis_errors=errors,
        invalid_axis_errors=invalid_errors, unsupported_overloads=len(overloads),
        cases_sha256=inputs.digest(rows), observations=fact(args.output / "observations.jsonl"),
        unsupported=fact(args.output / "unsupported.json"), sources=source_before,
        torch_version=str(torch.__version__), torch_git=torch.version.git_version,
        python_version=sys.version, executable=str(executable), executable_identity=executable_before,
        process_id=os.getpid(), argv=sys.argv, cpu_capability=torch.backends.cpu.get_cpu_capability(),
        lock=str(args.lock.resolve()), lock_held=True, package_files_before=before, package_files_after=after,
        native_executed=False, model_execution_used=False, elapsed_seconds=time.monotonic() - started)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
