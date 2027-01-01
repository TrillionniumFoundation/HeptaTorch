#!/usr/bin/env python3
"""Preserve complete source, control and machine evidence without rerunning executables."""
from pathlib import Path
import base64
import hashlib
import json
import os
import resource
import signal
import stat
import time
import zlib

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent
OUT = ROOT / "core-delivery-v1"
PREFIX = "tools/current_runtime/adam_f64_rank64_state_v2/"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_uid", "st_gid", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path):
    first = path.lstat()
    assert stat.S_ISREG(first.st_mode) and first.st_nlink == 1 and not path.is_symlink()
    fields = tuple(getattr(first, key) for key in FIELDS)
    raw = path.read_bytes()
    assert fields == tuple(getattr(path.lstat(), key) for key in FIELDS) and len(raw) == first.st_size
    return raw, fields

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    os.nice(max(0, 19 - os.nice(0)))
    signal.alarm(60)
    started, cpu = time.monotonic(), time.process_time()
    OUT.mkdir(exist_ok=False)
    selected = {}

    def add(path, target):
        assert target not in selected and ".." not in Path(target).parts
        raw, fields = read(path)
        raw.decode("utf-8")
        selected[target] = {"path": PREFIX + target, "local_path": str(path), **pin(raw), "physical_fields": fields}

    def directory(path, target):
        for entry in sorted(path.rglob("*")):
            if entry.is_file():
                add(entry, target + "/" + entry.relative_to(path).as_posix())

    def source(root, target):
        for name in ("REPORT.json", "COMPLETE_PROFILE_INVERSE.json"):
            add(root / "source-v1" / name, target + "/source-v1/" + name)
        for which in ("before", "after"):
            directory(root / "source-v1" / which, target + "/source-v1/" + which)
        for name in ("PROFILE.json", "source82/tools/current_runtime/source/manifest.json"):
            add(root / "source-v1/package" / name, target + "/source-v1/package/" + name)
        directory(root / "source-process-v1", target + "/source-process-v1")

    # Current executable source/control bodies and every original local preparation inverse.
    for path in sorted(ROOT.iterdir()):
        if path.is_file() and path.suffix in (".py", ".json"):
            add(path, path.name)
    source(ROOT, ".")
    # Normalize the current prefix without changing payload bytes.
    selected = {name.removeprefix("./"): {**row, "path": row["path"].replace(PREFIX + "./", PREFIX)} for name, row in selected.items()}
    add(ROOT / "portable-reconstruction-v1/REPORT.json", "portable-reconstruction-v1/REPORT.json")
    native = ROOT / "native-8b83e0a1-v2"
    for name in ("PRE_BUILD_INPUT_BINDING.json", "REPORT.json", "builder.stdout", "builder.stderr", "cold/build.json"):
        add(native / name, "native-8b83e0a1-v2/" + name)
    machine = ROOT / "machine64-v1"
    for path in sorted(machine.rglob("*")):
        if path.is_file() and path.suffix != ".zlib":
            add(path, "machine64-v1/" + path.relative_to(machine).as_posix())

    # Preserve the first candidate as an intermediate source/build, without application qualification.
    for name in ("ADAM_F64_RANK64_PATCH.v1.py", "PREPARE_SOURCE_CONTROLS.v1.py", "BUILD_COMPLETE_ADAM_F64_RANK64_113.v1.py", "RUN_SOURCE_COMPONENT_ONCE.v1.py", "COMPLETE_SOURCE_CONTROL_RELATION.json", "PREPARE_NATIVE65.v1.py", "RUN_NATIVE65_ONCE.v1.py", "COMPLETE_NATIVE65_CONTROL_RELATION.json", "CHECK_TYPED_SOURCE_ROUTES.v1.py", "TYPED_SOURCE_ROUTE_REVIEW.json", "PREPARE_RANK64_V2.v1.py"):
        add(PREVIOUS / name, "intermediate-cdc93a60/" + name)
    source(PREVIOUS, "intermediate-cdc93a60")
    for name in ("PRE_BUILD_INPUT_BINDING.json", "REPORT.json", "builder.stdout", "builder.stderr", "cold/build.json"):
        add(PREVIOUS / "native-cdc93a60-v1" / name, "intermediate-cdc93a60/native-cdc93a60-v1/" + name)

    # The reference is the original unique20/180 run, including all complete per-case observations.
    for name in ("PREPARE_REFERENCE20.v1.py", "PREDECLARED_F64_RANK64_20.json", "ORIGINAL_F32_ADAM28_PLAN.json", "REFERENCE_F64_RANK64_20.v1.py", "RUN_REFERENCE20_ONCE.v1.py", "PROC_EXIT_PIPE_SUPERVISOR.v2.py", "REFERENCE20_REQUEST.v1.json", "COMPLETE_REFERENCE_CONTROL_RELATIONS.json"):
        add(PREVIOUS / name, "fixed-reference20/" + name)
    directory(PREVIOUS / "actual-reference20-v1", "fixed-reference20/actual-reference20-v1")

    proofs = []
    for path, name in [
        (ROOT / "source-v1/COMPLETE_SOURCE_RELATION.json.zlib", "source-v2"),
        (PREVIOUS / "source-v1/COMPLETE_SOURCE_RELATION.json.zlib", "source-intermediate-v1"),
        (machine / "controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib", "machine64-v2"),
    ]:
        raw, fields = read(path)
        decoder = zlib.decompressobj()
        decoded = decoder.decompress(raw) + decoder.flush()
        assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
        json.loads(decoded)
        carrier = {"schema": "heptatorch.complete-zlib-original-carrier.v1", "original": pin(raw), "decoded": pin(decoded), "encoding": "base64", "data": base64.b64encode(raw).decode(), "whole_original_EOF": True, "native_or_models_reexecuted": False}
        restored = base64.b64decode(carrier["data"], validate=True)
        assert restored == raw and zlib.decompress(restored) == decoded
        target = "complete-proof/" + name + ".json"
        put(OUT / target, enc(carrier))
        add(OUT / target, target)
        proofs.append({"name": name, "original": pin(raw), "decoded": pin(decoded), "target": PREFIX + target})

    src = json.loads(read(ROOT / "source-v1/REPORT.json")[0])
    nr = json.loads(read(native / "REPORT.json")[0])
    mr = json.loads(read(machine / "controls/result/REPORT.json")[0])
    mt = json.loads(read(machine / "machine-process-v1/TERMINAL.json")[0])
    assert src["status"] == "PASS_ADAM_F64_RANK64_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY"
    assert nr["status"] == "PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"
    assert mr["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" and mt["status"] == "PASS"
    assert mr["imported_call_occurrences"] == 26770 and mr["stack"]["required_stack_bytes"] == 470272
    for row in selected.values():
        raw, fields = read(Path(row["local_path"]))
        assert pin(raw) == {key: row[key] for key in ("bytes", "sha256", "sha")} and fields == row["physical_fields"]
    report = {"schema": "heptatorch.adam-f64-rank64-v2.complete-source-machine-core.v1", "status": "PASS_CORE_CAPTURE_ONLY", "files": list(selected.values()), "file_count": len(selected), "bytes": sum(row["bytes"] for row in selected.values()), "source": {"bytes": 15869210, "sha256": "8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"}, "profile": {"bytes": 129472, "sha256": "6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b"}, "counts": {"functions": 4540, "blocks": 44506, "instructions": 210363, "units": 64}, "changed_functions_from_fce3": 4, "changed_units_from_fce3": 2, "extra_operations_from_fce3": 9, "native65_session": 84558, "native65_wall_seconds": nr["elapsed_seconds"], "machine64_session": 87664, "machine64_terminal": mt, "machine_stack": mr["stack"], "image": {"bytes": 16445440, "sha256": "663807752024027e9f3cb9f08348e58b8fc5d70fdc2117415324e06ffb5b5057"}, "complete_proofs": proofs, "fixed_reference20_session": 88788, "candidate_application_in_separate_ledger": True, "intermediate_cdc93_application_executed": False, "native65_binary_archive_pending": True, "aggregate_cgroup_qualification": False, "full_PyTorch": False, "original_SOURCE_session11116": "UNKNOWN", "capture_CPU_seconds": time.process_time() - cpu, "capture_wall_seconds": time.monotonic() - started, "capture_limits": {"CPU_seconds": 30, "wall_seconds": 60, "AS_bytes": 536870912, "nice": 19}}
    put(OUT / "CORE_INDEX.json", enc(report))
    print(json.dumps({key: report[key] for key in ("status", "file_count", "bytes", "capture_CPU_seconds", "capture_wall_seconds")}), flush=True)

if __name__ == "__main__":
    main()
