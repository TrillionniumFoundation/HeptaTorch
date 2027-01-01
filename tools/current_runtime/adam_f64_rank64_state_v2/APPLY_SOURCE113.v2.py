#!/usr/bin/env python3
"""Restore the exact high-rank F64 HIA package from the fixed low-rank parent."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import resource
import signal
import stat
import time

PARENT = (123645, "67f382160f55fc94efeb8505be4cc3b669dbda825f5eb33af173fa813193caf6")
CANDIDATE = (129472, "6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b")
OLD_RUNTIME = (15868752, "fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac")
NEW_RUNTIME = (15869210, "8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd")
TARGETS = {
    "owned_rankn_adam_counts": "numeric_capacity_partition_r40_v1",
    "adam_public_state_command_r46_v1": "scan3920v1_26",
    "adam_public_state_bind_r46_v1": "scan3920v1_26",
    "adam_public_state_tensor_r46_v1": "scan3920v1_26",
}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_uid", "st_gid", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def rel(root, name):
    part = PurePosixPath(name)
    assert not part.is_absolute() and str(part) == name and ".." not in part.parts and "\\" not in name
    result = root
    for item in part.parts:
        result /= item
        assert not result.is_symlink()
    return result

def read(path, expected=None):
    a = path.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink()
    fields = tuple(getattr(a, key) for key in FIELDS)
    raw = path.read_bytes()
    assert fields == tuple(getattr(path.lstat(), key) for key in FIELDS) and len(raw) == a.st_size
    if expected is not None:
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == tuple(expected), str(path)
    return raw

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
    assert read(path) == raw

def roles(profile):
    result = dict(profile["files"])
    for key in ("builder", "stack_inspector"):
        value = profile[key]
        assert value["path"] not in result
        result[value["path"]] = value
    assert len(result) == 112
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("package", "frozen", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(15)
    os.nice(max(0, 19 - os.nice(0)))
    started, cpu = time.monotonic(), time.process_time()
    args.output.mkdir(parents=True, exist_ok=False)
    parent_raw = read(args.package / "PROFILE.json", PARENT)
    candidate_raw = read(args.frozen / "source-v1/package/PROFILE.json", CANDIDATE)
    parent, candidate = json.loads(parent_raw), json.loads(candidate_raw)
    assert parent["original14_limits"] == candidate["original14_limits"] and len(parent["original14_limits"]) == 14
    old_roles, new_roles = roles(parent), roles(candidate)
    assert old_roles.keys() == new_roles.keys()
    names = set(old_roles) | {"PROFILE.json"}
    assert {p.relative_to(args.package).as_posix() for p in args.package.rglob("*") if p.is_file()} == names
    original = {n: read(rel(args.package, n), (v["bytes"], v["sha256"])) for n, v in old_roles.items()}
    original["PROFILE.json"] = parent_raw
    updated = dict(original)
    manifest = parent["source_manifest"]
    assert manifest == candidate["source_manifest"]
    next_manifest = read(args.frozen / ("source-v1/package/" + manifest), (new_roles[manifest]["bytes"], new_roles[manifest]["sha256"]))
    m = json.loads(next_manifest)
    prefix = PurePosixPath(manifest).parent
    runtime = str(prefix / m["runtime"]["path"])
    assert (len(original[runtime]), pin(original[runtime])["sha256"]) == OLD_RUNTIME
    hunks = []
    for name, unit in TARGETS.items():
        before = read(args.frozen / ("source-v1/before/" + name + ".hepta"))
        after = read(args.frozen / ("source-v1/after/" + name + ".hepta"))
        assert before.split(b"\n", 1)[0] == after.split(b"\n", 1)[0]
        unit_path = str(prefix / "units" / (unit + ".hepta"))
        for member in (runtime, unit_path):
            assert updated[member].count(before) == 1
            updated[member] = updated[member].replace(before, after, 1)
        hunks.append((unit_path, before, after))
    assert (len(updated[runtime]), pin(updated[runtime])["sha256"]) == NEW_RUNTIME
    changed_units = {str(prefix / "units" / (unit + ".hepta")) for unit in TARGETS.values()}
    for member in changed_units:
        assert updated[member] == read(args.frozen / "source-v1/after" / PurePosixPath(member).name, (new_roles[member]["bytes"], new_roles[member]["sha256"]))
    restored = dict(updated)
    for unit, before, after in reversed(hunks):
        for member in (runtime, unit):
            assert restored[member].count(after) == 1
            restored[member] = restored[member].replace(after, before, 1)
    assert restored == original
    updated[manifest], updated["PROFILE.json"] = next_manifest, candidate_raw
    assert {n for n in names if original[n] != updated[n]} == changed_units | {runtime, manifest, "PROFILE.json"}
    rows = []
    for name, raw in sorted(updated.items()):
        if name != "PROFILE.json":
            assert pin(raw) == {k: new_roles[name][k] for k in ("bytes", "sha256")}
        put(rel(args.output / "package", name), raw)
        rows.append({"path": name, **pin(raw)})
    for name, raw in original.items():
        assert read(rel(args.package, name)) == raw
    assert {p.relative_to(args.output / "package").as_posix() for p in (args.output / "package").rglob("*") if p.is_file()} == names
    report = {"status": "PASS_PORTABLE_HIGH_RANK_F64_EXACT113_ONLY", "parent": pin(parent_raw), "candidate": pin(candidate_raw), "runtime": pin(updated[runtime]), "all113": rows, "changed_units": sorted(changed_units), "whole_forward_and_reverse": True, "original14_limits_unchanged": True, "CPU_seconds": time.process_time() - cpu, "wall_seconds": time.monotonic() - started, "limits": {"CPU_seconds": 10, "wall_seconds": 15, "AS_bytes": 268435456, "nice": 19}, "source_gate_reexecuted": False, "native_executed": False, "Torch_executed": False}
    assert report["CPU_seconds"] <= 10 and report["wall_seconds"] < 15
    put(args.output / "REPORT.json", (json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({k: report[k] for k in ("status", "runtime", "CPU_seconds", "wall_seconds")}), flush=True)

if __name__ == "__main__":
    main()
