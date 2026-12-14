#!/usr/bin/env python3
"""Explicit private-lock F64 entry; frozen original main/cases and reader semantics.

Only the reference identity module's shared-lock path is rebound. New child
command and adapter source are retained. The historical sources remain intact.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUITE_SHA = "2d8af23c61e22d206ad29bead60fd7c2a317c958045130d2ec53319e9ec9b57a"
REFERENCE_SHA = "8d4fa3881e3605f34f48551d5ce67ed8bbcad9ca191fae00731c2d6f370dbfd1"
READER_SHA = "95891d0feded4a3c0c0e2ca97d3afee32424a0af152d2dbd85d5a6d6ebf58330"
OLD = ROOT / "tests/rankn_f64_binary_v1"
raw = (HERE / "suite.py").read_bytes()
if hashlib.sha256(raw).hexdigest() != SUITE_SHA:
    raise AssertionError("complete frozen combined float adapter")
s = types.ModuleType("portable_f64_frozen_support")
s.__file__ = str(HERE / "suite.py")
exec(compile(raw, s.__file__, "exec"), s.__dict__)


def identities(pin):
    return dict(original=pin.source_identities(), adapter=pin.file_identity(__file__))


def private_paths(python, wheel, lock):
    python, wheel, lock = python.absolute(), wheel.absolute(), lock.absolute()
    prefix = python.parent.parent
    s.need(python == prefix / "bin/python3.12" and wheel == prefix / "pytorch-reference-wheel.whl"
           and lock == prefix / "strict-oracle.lock", "one explicit private interpreter/wheel/lock")
    for path in (python, wheel, lock):
        s.need(path.resolve(strict=True) == path and stat.S_ISREG(path.lstat().st_mode),
               "existing canonical private file")
    return python, wheel, lock


def override_record(lock):
    return dict(module="tests/rankn_f64_binary_v1/reference_identity.py",
                field="LOCK_PATH", historical_value=str(ROOT / "build/strict-oracle.lock"),
                actual_value=str(lock), original_main_source_sha256=REFERENCE_SHA,
                function_bodies_changed=False, historical_entry_resumed=False)


def child(args, producer):
    python, wheel, lock = private_paths(Path(sys.executable), args.wheel, args.lock)
    s.need(Path(sys.prefix) == python.parent.parent, "actual private child interpreter")
    pin = producer.identity_module()
    s.need(pin.LOCK_PATH == str(ROOT / "build/strict-oracle.lock"), "frozen historical path dependency")
    pin.LOCK_PATH = str(lock)
    producer.identity_module = lambda: pin
    sys.argv = [str(HERE / "f64_portable.py"), "--output", str(args.output),
                "--wheel", str(wheel), "--lock", str(lock)]
    producer.main()


def collect(args, producer):
    s.need(args.python is not None and not args.output.exists(), "fresh actual child output")
    python, wheel, lock = private_paths(args.python, args.wheel, args.lock)
    pin = producer.identity_module()
    before = identities(pin)
    pin.load_cases()
    command = [str(python), "-I", "-B", str(HERE / "f64_portable.py"), "--child",
               "--output", str(args.output), "--wheel", str(wheel), "--lock", str(lock)]
    started = time.time()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    after = identities(pin)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "process.stdout").open("xb").write(stdout)
    (args.output / "process.stderr").open("xb").write(stderr)
    record = dict(command=command, host=platform.node(), cwd=str(Path.cwd()),
        started_epoch=started, ended_epoch=time.time(), exit_code=process.returncode,
        wrapper_process_id=os.getpid(), child_process_id=process.pid,
        stdout_bytes=len(stdout), stderr_bytes=len(stderr), stdout_sha256=s.sha(stdout),
        stderr_sha256=s.sha(stderr), stdout_EOF=True, stderr_EOF=True,
        source_files_before=before["original"], source_files_after=after["original"],
        adapter_source_before=before["adapter"], adapter_source_after=after["adapter"],
        adapter_schema="heptatorch.rankn-combined-float.f64-private-entry.v1",
        reference_identity_override=override_record(lock))
    s.save(args.output / "process.json", record)
    s.need(before == after, "entire original and portable producer sources unchanged")
    if process.returncode or stderr:
        sys.stdout.buffer.write(stdout)
        sys.stderr.buffer.write(stderr)
        raise RuntimeError("actual portable F64 child failed; original streams retained")
    report = s.document(s.read(args.output / "report.json"))
    s.need(report["status"] == "PASS_DIRECT_RANKN_F64_BINARY_PINNED_TORCH_REFERENCE"
           and report["cases"] == report["lifetime_cases"] == 512 and report["calls"] == 1536
           and report["cases_sha256"] == pin.POPULATION_SHA, "entire frozen original F64 population")
    s.need(report["process_id"] == process.pid and report["source_files_before"] == before["original"]
           and report["source_files_after"] == after["original"]
           and s.document(stdout.splitlines()[-1]) == report, "actual original main/child report and exact streams")
    s.need(pin.file_identity(args.output / "observations.jsonl.gz")["sha256"] == report["observations_sha256"],
           "complete actual observation archive")
    print(json.dumps(dict(status="PASS_EXPLICIT_PRIVATE_F64_REFERENCE_CAPTURE",
                          reference=report, process=record), sort_keys=True))


OLD_METADATA = """    local = False
    q.need("schema" not in report, "fixed F64 reference producer schema")
    script = sources["rankn_f64_binary_v1/reference.py"]["path"]
    lock = report["lock"]
    q.need(set(lock) == {"path", "device", "inode", "flock", "held_before_torch_import"}
           and lock["flock"] == "LOCK_EX|LOCK_NB" and lock["held_before_torch_import"] is True,
           "original exclusive shared oracle lock observation")
    q.natural(lock["device"], "lock device")
    q.natural(lock["inode"], "lock inode", positive=True)
    q.need(Path(lock["path"]).is_absolute(), "absolute actual oracle lock")
    if not local:
        q.need(Path(lock["path"]) == Path(script).parents[2] / "build/strict-oracle.lock",
               "recorded fixed collector workspace lock identity")
    command = [report["executable"], "-I", "-B", script] + (["--child"] if local else [])
    command += ["--output", str(Path(report["observations"]["path"]).parent),
                "--wheel", report["wheel_before"]["wheel"]["path"], "--lock", lock["path"]]
    q.need(process["command"] == command, "exact original isolated child command")
"""
NEW_METADATA = """    local = False
    _private_entry_metadata(report, process)
"""


def entry_metadata(reader, report, process):
    q = reader.q
    q.need("schema" not in report, "fixed original F64 main report schema")
    lock = report["lock"]
    q.need(set(lock) == {"path", "device", "inode", "flock", "held_before_torch_import"}
           and lock["flock"] == "LOCK_EX|LOCK_NB" and lock["held_before_torch_import"] is True,
           "same original exclusive lock predicate")
    q.natural(lock["device"], "lock device")
    q.natural(lock["inode"], "lock inode", positive=True)
    python = Path(report["executable"])
    prefix = python.parent.parent
    q.need(python.is_absolute() and python == prefix / "bin/python3.12"
           and Path(lock["path"]) == prefix / "strict-oracle.lock"
           and Path(report["wheel_before"]["wheel"]["path"]) == prefix / "pytorch-reference-wheel.whl",
           "explicit actual private interpreter/wheel/lock identity")
    script = str(HERE / "f64_portable.py")
    command = [str(python), "-I", "-B", script, "--child", "--output",
               str(Path(report["observations"]["path"]).parent), "--wheel",
               report["wheel_before"]["wheel"]["path"], "--lock", lock["path"]]
    q.need(process["command"] == command
           and process["adapter_schema"] == "heptatorch.rankn-combined-float.f64-private-entry.v1"
           and process["reference_identity_override"] == override_record(Path(lock["path"])),
           "exact independently identified new child command and one dependency override")
    source = process["adapter_source_before"]
    q.need(source == process["adapter_source_after"] and source["path"] == script,
           "whole actual adapter source unchanged")
    reader.file_metadata(source, length=len(s.read(HERE / "f64_portable.py")),
                         digest=s.sha(s.read(HERE / "f64_portable.py")),
                         suffix="/rankn_combined_float_v1/f64_portable.py")


def reader():
    s.frozen()
    path = OLD / "read_reference.py"
    original = s.read(path, READER_SHA).decode()
    s.need(original.count(OLD_METADATA) == 1 and NEW_METADATA not in original,
           "one exact closed historical entry metadata span")
    changed = original.replace(OLD_METADATA, NEW_METADATA)
    s.need(changed.count(NEW_METADATA) == 1
           and changed.replace(NEW_METADATA, OLD_METADATA) == original,
           "complete original reader bytes reverse exactly after one metadata adaptation")
    value = types.ModuleType("portable_f64_original_reader")
    value.__file__ = str(path)
    value.__dict__["_private_entry_metadata"] = lambda report, process: entry_metadata(value, report, process)
    exec(compile(changed, str(path), "exec"), value.__dict__)
    original_verify = value.verify
    def verify(reference, wheel):
        result, rows = original_verify(reference, wheel)
        result = dict(result)
        result["reference_origin"] = "fresh explicit private-lock F64 adapter process"
        result["historical_workspace_metadata_predicate_replaced"] = True
        result["all_original_numeric_layout_ownership_and_lifetime_predicates_preserved"] = True
        result["reader_original_sha256"] = READER_SHA
        result["reader_metadata_inverse_complete"] = True
        result["reader_adapted_sha256"] = s.sha(changed.encode())
        result["portable_entry_sha256"] = s.sha(s.read(HERE / "f64_portable.py"))
        return result, rows
    value.verify = verify
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--python", type=Path)
    for name in ("output", "wheel", "lock"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--child", action="store_true")
    args = p.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
           "isolated source-only assertions")
    args.output, args.wheel, args.lock = args.output.absolute(), args.wheel.absolute(), args.lock.absolute()
    s.frozen()
    producer = s.load(OLD / "reference.py", "portable_f64_unchanged_actual_main", REFERENCE_SHA)
    if args.child:
        child(args, producer)
    else:
        collect(args, producer)


if __name__ == "__main__":
    main()

