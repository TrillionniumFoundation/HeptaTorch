#!/usr/bin/env python3
"""Fresh complete private custody around the unchanged seven reference populations."""
import argparse
import fcntl
import gzip
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extended_custody_support", HERE / "support.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)


def packed(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    data = gzip.compress(raw, mtime=0)
    path.open("xb").write(data)
    return dict(bytes=len(data), sha256=q.sha(data), raw_bytes=len(raw), raw_sha256=q.sha(raw))


def unpacked(path, expected):
    data = q.read(path, expected["sha256"])
    raw = gzip.decompress(data)
    q.need(len(data) == expected["bytes"] and len(raw) == expected["raw_bytes"]
           and q.sha(raw) == expected["raw_sha256"], "entire retained inventory document")
    return q.document(raw)


def observe_lock(lock, path, phase):
    opened, current = os.fstat(lock.fileno()), path.lstat()
    q.need((opened.st_dev, opened.st_ino) == (current.st_dev, current.st_ino), "same actual private lock inode")
    return dict(phase=phase, path=str(path), device=opened.st_dev, inode=opened.st_ino,
                flock="LOCK_EX|LOCK_NB", observed_ns=time.time_ns())


def original_files(family):
    names = ["report.json", "observations.jsonl.gz"]
    if family == "unary":
        names += ["process.json", "process.stdout", "process.stderr", "maps-before.txt", "maps-after.txt"]
    return tuple(sorted(names))


def original_reader(family, directory):
    fixed = q.frozen()
    relative = fixed["families"][family]["directory"]
    if family == "unary":
        return q.original(relative + "/read_reference.py", "unchanged_extended_unary_reference_reader").read(directory)
    q.need(family in fixed["first_phase_families"], "Half historical metadata requires its separately declared new custody reader")
    return q.original(relative + "/native.py", "unchanged_extended_reference_reader_" + family).reference_rows(directory)


def runtime_identity(record, family, prefix, child_pid, fixed):
    q.need(record["schema"] == "heptatorch.clone-float-extended.reference-entry.v1"
           and record["status"] == "PASS_ORIGINAL_REFERENCE_MAIN_PRIVATE_ENTRY"
           and record["family"] == family and record["pid"] == child_pid,
           "actual newly identified private child entry")
    q.need(record["executable"] == str(prefix / "bin/python3.12")
           and record["interpreter_prefix"] == str(prefix)
           and record["torch_package_path"] == str(prefix / "lib/python3.12/site-packages/torch/__init__.py"),
           "actual child interpreter, installation prefix and imported Torch path")
    path = fixed["families"][family]["directory"] + "/reference.py"
    q.need(record["original_reference"] == path
           and record["original_reference_sha256"] == fixed["original_sources"][path]["sha256"]
           and record["original_main_function_body_unchanged"] is True
           and record["original_collect_case_body_unchanged"] is True
           and record["original_numerical_layout_owner_predicates_unchanged"] is True
           and record["full_original_source_inverse"] is True,
           "complete original collector, population, numerical and ownership bodies")
    q.need(record["changed_original_functions"] == (["identity_module"] if family == "unary" else []),
           "only the explicitly identified historical lock dependency may be rebound")
    lock = record["original_lock_event"]
    q.need(lock["path"] == str(prefix / "strict-oracle.lock") and lock["flock"] == "LOCK_EX|LOCK_NB"
           and lock["held_before_torch_import"] is True, "actual original collector exclusive lock")
    return lock


def collect(args):
    fixed = q.frozen()
    family = fixed["families"][args.family]
    prefix = args.prefix.resolve(strict=True)
    python, wheel, lockpath = prefix / "bin/python3.12", prefix / "pytorch-reference-wheel.whl", prefix / "strict-oracle.lock"
    q.need(Path(sys.executable).resolve(strict=True) == python and Path(sys.prefix).resolve(strict=True) == prefix,
           "actual complete private parent interpreter")
    guard = q.original(q.ENV, "extended_complete_private_custodian")
    inventory = q.original(q.INV, "extended_complete_independent_inventory")
    supervisor = q.original(q.PROCESS, "extended_original_process_supervisor")
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    sources = q.retain(output, reference=True)
    copied = q.read(args.copied_manifest)
    (output / "copied-environment-manifest.json").open("xb").write(copied)
    original = output / "original-reference"
    runtime_path = output / "entry-runtime.json"
    command = [str(python), "-I", "-B", str(HERE / "worker.py"), "--family", args.family,
               "--prefix", str(prefix), "--copied-manifest", str(args.copied_manifest),
               "--output", str(original), "--runtime-record", str(runtime_path)]
    q.save(output / "inputs.json", dict(family=args.family, prefix=str(prefix), python=str(python), wheel=str(wheel),
        command=command, copied_manifest_sha256=q.sha(copied), sources=sources, producer_pid=os.getpid()))
    unary_pin = q.original(family["directory"] + "/reference_identity.py", "extended_original_unary_identity") if args.family == "unary" else None
    try:
        with lockpath.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            before_lock = observe_lock(lock, lockpath, "outer-before")
            print(json.dumps(dict(stage="complete-private-before", family=args.family)), flush=True)
            before = guard.verify(prefix, wheel, args.copied_manifest)
            before_files = inventory.capture(prefix, copied, before, q.ROOT)
            counts = inventory.validate(before_files, copied, before, q.ROOT)
            before_id = packed(output / "private-before.json.gz", before_files)
            unary_before = unary_pin.source_identities() if unary_pin else None
            fcntl.flock(lock, fcntl.LOCK_UN)
            started = time.time()
            process_dir = output / "collector-process"
            process_dir.mkdir()
            process = supervisor.execute(command, process_dir, 1800, cwd=q.ROOT)
            q.save(process_dir / "process.json", process)
            q.need(process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"]
                   and process["stderr_bytes"] == 0 and process["forced_cleanup"] is False,
                   "actual complete original collector process and both EOF without cleanup")
            child = q.document(q.read(original / "report.json"))
            runtime = q.document(q.read(runtime_path))
            inner_lock = runtime_identity(runtime, args.family, prefix, process["pid"], fixed)
            q.need((inner_lock["device"], inner_lock["inode"]) == (before_lock["device"], before_lock["inode"]),
                   "same actual lock across separate before/collector/after epochs")
            if unary_pin:
                unary_after = unary_pin.source_identities()
                stdout = q.read(process_dir / "runner.stdout")
                stderr = q.read(process_dir / "runner.stderr")
                (original / "process.stdout").open("xb").write(stdout)
                (original / "process.stderr").open("xb").write(stderr)
                old_process = dict(command=command, host=platform.node(), cwd=str(q.ROOT), started_epoch=started,
                    ended_epoch=time.time(), exit_code=process["exit_code"], wrapper_process_id=os.getpid(), child_process_id=process["pid"],
                    stdout_bytes=len(stdout), stderr_bytes=len(stderr), stdout_sha256=q.sha(stdout), stderr_sha256=q.sha(stderr),
                    stdout_EOF=process["stdout_EOF"], stderr_EOF=process["stderr_EOF"],
                    source_files_before=unary_before, source_files_after=unary_after,
                    explicit_new_entry="tests/rankn_clone_float_extended_v1/worker.py")
                q.need(unary_before == unary_after == child["source_files_before"] == child["source_files_after"],
                       "unchanged complete original unary producer identities")
                q.need(q.document(stdout.splitlines()[-1]) == child and child["process_id"] == process["pid"],
                       "exact original unary report and actual process")
                q.save(original / "process.json", old_process)
            q.need(set(p.name for p in original.iterdir()) == set(original_files(args.family)), "complete original reference artifact set")
            q.need(child["cases"] == family["reference_cases"] and child["calls"] == family["reference_calls"],
                   "entire frozen original reference population including original constructor cases")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            after_lock = observe_lock(lock, lockpath, "outer-after")
            print(json.dumps(dict(stage="complete-private-after", family=args.family)), flush=True)
            after = guard.verify(prefix, wheel, args.copied_manifest)
            after_files = inventory.capture(prefix, copied, after, q.ROOT)
            q.need(inventory.validate(after_files, copied, after, q.ROOT) == counts
                   and before == after and before_files == after_files, "all independent private files and metadata unchanged")
            q.need(q.read(args.copied_manifest) == copied, "complete copied manifest unchanged")
            after_id = packed(output / "private-after.json.gz", after_files)
            q.retain(output, reference=True, previous=sources)
            q.need(q.frozen() == fixed, "all original gates unchanged")
        if args.family in fixed["first_phase_families"]:
            original_reader(args.family, original)
        receipt = dict(schema="heptatorch.clone-float-extended.reference-custody.v1", status="PASS_COMPLETE_PRIVATE_EXTENDED_REFERENCE_CUSTODY",
            family=args.family, cases=child["cases"], calls=child["calls"], inputs_sha256=q.sha(q.read(output / "inputs.json")),
            original_reference_files={name:q.record(original / name) for name in original_files(args.family)},
            private_environment_before=before, private_environment_after=after,
            private_inventory_before=before_id, private_inventory_after=after_id, complete_inventory_counts=counts,
            complete_before_after_private_inventory_identical=True,
            process=q.record(process_dir / "process.json"), runtime=q.record(runtime_path),
            lock_epochs=[before_lock, inner_lock, after_lock], continuous_outer_exclusive_lock=False,
            original_collector_held_same_lock_during_torch=True, original_main_function_body_unchanged=True,
            original_numeric_layout_owner_predicates_unchanged=True, historical_metadata_fabricated=False,
            original_reader_already_executed=args.family in fixed["first_phase_families"],
            native_executed=False, torch_executed=True, runtime_qualified=False, full_pytorch_rewrite_complete=False)
        q.save(output / "report.json", receipt)
        return receipt
    except BaseException:
        q.save(output / "failure.json", dict(status="FAIL_EXTENDED_REFERENCE_CUSTODY", traceback=traceback.format_exc()))
        raise


def verify_retained(output, family):
    output = Path(output).resolve(strict=True)
    fixed = q.frozen()
    report = q.document(q.read(output / "report.json"))
    q.need(report["schema"] == "heptatorch.clone-float-extended.reference-custody.v1"
           and report["status"] == "PASS_COMPLETE_PRIVATE_EXTENDED_REFERENCE_CUSTODY"
           and report["family"] == family and report["historical_metadata_fabricated"] is False,
           "explicit complete fresh private reference version")
    inputs = q.document(q.read(output / "inputs.json", report["inputs_sha256"]))
    q.need(inputs["family"] == family, "same fixed family")
    q.retain(output, reference=True, previous=inputs["sources"])
    inventory = q.original(q.INV, "extended_retained_inventory")
    copied = q.read(output / "copied-environment-manifest.json", inputs["copied_manifest_sha256"])
    before = unpacked(output / "private-before.json.gz", report["private_inventory_before"])
    after = unpacked(output / "private-after.json.gz", report["private_inventory_after"])
    q.need(before == after and report["private_environment_before"] == report["private_environment_after"], "entire original private inventory equality")
    counts = inventory.validate(before, copied, report["private_environment_before"], q.ROOT)
    q.need(inventory.validate(after, copied, report["private_environment_after"], q.ROOT) == counts == report["complete_inventory_counts"],
           "independently derived complete support/immutable/total sets and counts")
    process_dir = output / "collector-process"
    process = q.document(q.read(process_dir / "process.json", report["process"]["sha256"]))
    q.need(process["argv"] == inputs["command"] and process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"]
           and process["stderr_bytes"] == 0 and process["forced_cleanup"] is False, "actual captured child without cleanup")
    for name in ("stdout", "stderr"):
        q.need(len(q.read(process_dir / ("runner." + name), process[name + "_sha256"])) == process[name + "_bytes"], "entire actual child stream")
    runtime = q.document(q.read(output / "entry-runtime.json", report["runtime"]["sha256"]))
    inner = runtime_identity(runtime, family, Path(inputs["prefix"]), process["pid"], fixed)
    q.need(inner == report["lock_epochs"][1] and all(x["path"] == inner["path"] and x["device"] == inner["device"]
           and x["inode"] == inner["inode"] for x in report["lock_epochs"]), "same original three lock epochs")
    original = output / "original-reference"
    q.need(set(p.name for p in original.iterdir()) == set(original_files(family)) == set(report["original_reference_files"]), "complete unchanged original reference set")
    for name, expected in report["original_reference_files"].items():
        q.need(q.record(original / name) == expected, "all complete actual reference bytes")
    q.need(report["cases"] == fixed["families"][family]["reference_cases"]
           and report["calls"] == fixed["families"][family]["reference_calls"], "entire fixed reference population")
    return report, original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=tuple(q.frozen()["families"]), required=True)
    for name in ("prefix", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated uncached private interpreter")
    args.output, args.copied_manifest = args.output.resolve(), args.copied_manifest.resolve(strict=True)
    result = collect(args)
    print(json.dumps({key:result[key] for key in ("status", "family", "cases", "calls", "complete_inventory_counts")}, sort_keys=True))


if __name__ == "__main__":
    main()
