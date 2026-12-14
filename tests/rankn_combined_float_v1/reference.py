#!/usr/bin/env python3
"""Full private before/after custody around each unchanged original float collector.

The original collector keeps its seven-file receipt and acquires the shared
lock itself. Separate outer lock epochs are explicit, not a continuous-lock claim.
"""
import argparse
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUITE_SHA = "2d8af23c61e22d206ad29bead60fd7c2a317c958045130d2ec53319e9ec9b57a"
ENV = "tests/rankn_float_copysign_v1/reference_environment.py"
ENV_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
INV = "tests/rankn_half_arithmetic_v1/private_inventory.py"
INV_SHA = "290d06277f4139a8da883596a1627ea4cc652517f3aba6978aa9dec431da0772"
COLLECTORS = {
    "f32_binary": "tests/rankn_f32_binary/collect_reference_local.py",
    "f64_binary": "tests/rankn_f64_binary_v1/collect_reference.py",
    "f32_div": "tests/rankn_f32_division_v1/collect_reference.py",
    "f64_div": "tests/rankn_f64_division_v1/collect_reference.py",
}
FILES = ("report.json", "process.json", "process.stdout", "process.stderr",
         "maps-before.txt", "maps-after.txt", "observations.jsonl.gz")
raw = (HERE / "suite.py").read_bytes()
if hashlib.sha256(raw).hexdigest() != SUITE_SHA:
    raise AssertionError("complete fixed combined float adapter")
q = types.ModuleType("float_custody_support")
q.__file__ = str(HERE / "suite.py")
exec(compile(raw, q.__file__, "exec"), q.__dict__)


def paths(fixed):
    return sorted({HERE / "reference.py", HERE / "suite.py", HERE / "frozen.json", ROOT / ENV, ROOT / INV,
        ROOT / "tests/pinned_reference_custody.py", ROOT / "compatibility/pytorch-official-wheel-members.json",
        *(ROOT / name for name in fixed["complete_source_inventory"])})


def sources(output, fixed, records=None):
    if records is not None:
        q.need(set(records) == {str(p.relative_to(ROOT)) for p in paths(fixed)}, "complete source inventory")
    result = {}
    for path in paths(fixed):
        raw = q.read(path)
        name = str(path.relative_to(ROOT))
        identity = dict(bytes=len(raw), sha256=q.sha(raw))
        target = output / "producer" / name
        if records is None:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.open("xb").write(raw)
        else:
            q.need(records[name] == identity and q.read(target) == raw, "entire original custody source unchanged")
        result[name] = identity
    return result


def packed(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    data = gzip.compress(raw, mtime=0)
    path.open("xb").write(data)
    return dict(bytes=len(data), sha256=q.sha(data), raw_bytes=len(raw), raw_sha256=q.sha(raw))


def unpacked(path, identity):
    data = q.read(path, identity["sha256"])
    raw = gzip.decompress(data)
    q.need(len(data) == identity["bytes"] and len(raw) == identity["raw_bytes"]
           and q.sha(raw) == identity["raw_sha256"], "complete retained physical inventory")
    return q.document(raw)


def observe_lock(lock, path, phase):
    held, current = os.fstat(lock.fileno()), path.lstat()
    q.need((held.st_dev, held.st_ino) == (current.st_dev, current.st_ino), "same original lock inode")
    return dict(phase=phase, path=str(path), device=held.st_dev, inode=held.st_ino,
                flock="LOCK_EX|LOCK_NB", observed_ns=time.time_ns())


def collect(args):
    fixed = q.frozen()
    prefix = args.prefix.resolve(strict=True)
    python, wheel, lockpath = prefix / "bin/python3.12", prefix / "pytorch-reference-wheel.whl", prefix / "strict-oracle.lock"
    q.need(Path(sys.executable) == python and Path(sys.prefix) == prefix and sys.version_info[:2] == (3, 12),
           "actual complete private Python interpreter")
    guard = q.load(ROOT / ENV, "float_full_custodian", ENV_SHA)
    physical = q.load(ROOT / INV, "float_full_independent_inventory", INV_SHA)
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    originals = sources(output, fixed)
    copied = q.read(args.copied_manifest)
    (output / "copied-environment-manifest.json").open("xb").write(copied)
    collector = ROOT / COLLECTORS[args.family]
    original = output / "original-reference"
    command = [str(python), "-I", "-B", str(collector), "--python", str(python),
               "--output", str(original), "--wheel", str(wheel), "--lock", str(lockpath)]
    q.save(output / "inputs.json", dict(family=args.family, prefix=str(prefix), python=str(python), wheel=str(wheel),
        copied_manifest_sha256=q.sha(copied), sources=originals, collector_command=command, producer_pid=os.getpid()))
    try:
        with lockpath.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            before_lock = observe_lock(lock, lockpath, "outer-before")
            print(json.dumps(dict(stage="full-private-before", family=args.family)), flush=True)
            before = guard.verify(prefix, wheel, args.copied_manifest)
            before_files = physical.capture(prefix, copied, before, ROOT)
            counts = physical.validate(before_files, copied, before, ROOT)
            before_id = packed(output / "private-before.json.gz", before_files)
            fcntl.flock(lock, fcntl.LOCK_UN)
            released_ns, started = time.time_ns(), time.monotonic()
            print(json.dumps(dict(stage="unchanged-original-collector", family=args.family)), flush=True)
            with (output / "collector.stdout").open("xb") as out, (output / "collector.stderr").open("xb") as err:
                process = subprocess.Popen(command, stdout=out, stderr=err, cwd=ROOT, start_new_session=True)
                try:
                    exit_code = process.wait(timeout=1800)
                except BaseException:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                    raise
            stdout, stderr = q.read(output / "collector.stdout"), q.read(output / "collector.stderr")
            process_record = dict(command=command, pid=process.pid, parent_pid=os.getpid(), exit_code=exit_code,
                elapsed_seconds=time.monotonic() - started, stdout_bytes=len(stdout), stdout_sha256=q.sha(stdout),
                stderr_bytes=len(stderr), stderr_sha256=q.sha(stderr), process_wait_completed=True,
                original_collector_started_after_outer_unlock_ns=released_ns)
            q.save(output / "collector-process.json", process_record)
            q.need(exit_code == 0 and not stderr, "actual unchanged collector completed successfully")
            q.need({p.name for p in original.iterdir()} == set(FILES), "complete unchanged seven-file reference")
            child = q.document(q.read(original / "report.json"))
            child_process = q.document(q.read(original / "process.json"))
            q.need(child["executable"] == str(python) and child["process_id"] == child_process["child_process_id"]
                   and child_process["exit_code"] == 0 and child_process["stdout_EOF"] is True
                   and child_process["stderr_EOF"] is True, "actual private Torch child and complete streams")
            inner_lock = child["lock"]
            q.need(inner_lock["path"] == str(lockpath) and inner_lock["device"] == before_lock["device"]
                   and inner_lock["inode"] == before_lock["inode"] and inner_lock["held_before_torch_import"] is True
                   and inner_lock["flock"] == "LOCK_EX|LOCK_NB", "same original exclusive private collector lock")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            after_lock = observe_lock(lock, lockpath, "outer-after")
            print(json.dumps(dict(stage="full-private-after", family=args.family)), flush=True)
            after = guard.verify(prefix, wheel, args.copied_manifest)
            after_files = physical.capture(prefix, copied, after, ROOT)
            q.need(physical.validate(after_files, copied, after, ROOT) == counts, "complete derived installed set")
            q.need(before == after and before_files == after_files,
                   "all complete private bytes, modes, inodes, links and timestamps unchanged")
            q.need(q.read(args.copied_manifest) == copied, "independent copied inventory unchanged")
            after_id = packed(output / "private-after.json.gz", after_files)
            sources(output, fixed, originals)
            q.need(q.frozen() == fixed, "complete original reference sources unchanged")
        family = fixed["families"][args.family]
        q.need(child["cases"] == family["cases"] and child["calls"] == family["cases"] * family["operations"],
               "entire original reference population")
        receipt = dict(schema="heptatorch.rankn-combined-float.reference-custody.v1",
            status="PASS_COMPLETE_PRIVATE_FLOAT_REFERENCE_CUSTODY", family=args.family,
            cases=child["cases"], calls=child["calls"], inputs_sha256=q.sha(q.read(output / "inputs.json")),
            private_environment_before=before, private_environment_after=after,
            private_inventory_before=before_id, private_inventory_after=after_id, complete_inventory_counts=counts,
            complete_before_after_private_inventory_identical=True,
            original_reference_files={name:dict(bytes=len(q.read(original/name)),sha256=q.sha(q.read(original/name))) for name in FILES},
            collector_process=process_record, collector_process_sha256=q.sha(q.read(output / "collector-process.json")),
            lock_epochs=[before_lock,inner_lock,after_lock], continuous_outer_exclusive_lock=False,
            original_collector_held_same_lock_during_torch=True, original_reference_receipts_unchanged=True,
            original_three_member_check_not_used_as_complete_custody=True, private_interpreter_verified=True,
            native_executed=False, torch_executed=True, runtime_qualified=False, full_pytorch_rewrite_complete=False)
        q.save(output / "report.json", receipt)
        return receipt
    except BaseException:
        q.save(output / "failure.json", dict(status="FAIL_COMPLETE_PRIVATE_FLOAT_REFERENCE_CUSTODY", traceback=traceback.format_exc()))
        raise


def verify_retained(output, wheel):
    output, wheel = Path(output).resolve(strict=True), Path(wheel).resolve(strict=True)
    fixed = q.frozen()
    report = q.document(q.read(output / "report.json"))
    q.need(report["schema"] == "heptatorch.rankn-combined-float.reference-custody.v1"
           and report["status"] == "PASS_COMPLETE_PRIVATE_FLOAT_REFERENCE_CUSTODY"
           and report["original_reference_receipts_unchanged"] is True and report["private_interpreter_verified"] is True
           and report["original_three_member_check_not_used_as_complete_custody"] is True,
           "actual complete private-prefix reference custody")
    inputs = q.document(q.read(output / "inputs.json", report["inputs_sha256"]))
    q.need(inputs["family"] == report["family"], "same original family")
    sources(output, fixed, inputs["sources"])
    physical = q.load(ROOT / INV, "retained_float_complete_inventory", INV_SHA)
    copied = q.read(output / "copied-environment-manifest.json", inputs["copied_manifest_sha256"])
    before = unpacked(output / "private-before.json.gz", report["private_inventory_before"])
    after = unpacked(output / "private-after.json.gz", report["private_inventory_after"])
    q.need(before == after and report["private_environment_before"] == report["private_environment_after"],
           "entire original independent physical inventories equal")
    counts = physical.validate(before, copied, report["private_environment_before"], ROOT)
    q.need(physical.validate(after, copied, report["private_environment_after"], ROOT) == counts
           == report["complete_inventory_counts"], "entire installed populations independently re-derived")
    process = q.document(q.read(output / "collector-process.json", report["collector_process_sha256"]))
    q.need(process == report["collector_process"] and process["exit_code"] == 0 and process["process_wait_completed"] is True,
           "actual complete original collector process")
    for stream in ("stdout","stderr"):
        q.need(len(q.read(output / ("collector."+stream), process[stream+"_sha256"])) == process[stream+"_bytes"],
               "entire original collector stream")
    q.need(process["stderr_bytes"] == 0, "complete original stderr empty")
    original = output / "original-reference"
    q.need({p.name for p in original.iterdir()} == set(FILES), "all seven original reference files")
    for name, identity in report["original_reference_files"].items():
        q.need(len(q.read(original/name, identity["sha256"])) == identity["bytes"], "entire original reference bytes")
    q.need(str(wheel) == inputs["wheel"] and str(wheel.parent) == inputs["prefix"], "actual original private wheel")
    return report, original


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family", choices=tuple(COLLECTORS), required=True)
    for name in ("prefix","copied-manifest","output"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated private Python with assertions")
    a.copied_manifest, a.output = a.copied_manifest.resolve(strict=True), a.output.resolve()
    r = collect(a)
    print(json.dumps({k:r[k] for k in ("status","family","cases","calls","complete_inventory_counts",
        "continuous_outer_exclusive_lock","native_executed","torch_executed")},sort_keys=True))


if __name__ == "__main__":
    main()

