#!/usr/bin/env python3
"""Preserve the whole current native tree in a separate versioned CI artifact.

This transports evidence; it executes no test and grants no admission. Partial
failures are preserved. Source, objects, images and raw streams stay in the
artifact, while stdout contains only bounded metadata.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import traceback
import types

# Independent transport bounds, with no change to any execution limit.
MAX_FILES = 100000
MAX_DIRECTORIES = 100000
MAX_FILE = 209715200
MAX_TOTAL = 1073741824
CHUNK = 1048576
NUMERICAL_LIMIT = 209715200
NUMERICAL_FILES = 50000
REPORT_LIMIT = 8388608
NUMERICAL_ROOT = "classification1799/actual-numerical"
REQUIRED_REPORTS = {
    "restored/SOURCE_TRANSPLANT_REPORT.json": "PASS_COMPLETE110_PRODUCTION_SOURCE_MATERIALIZED_ONLY",
    "source/REPORT.json": "PASS_COMPLETE110_SOURCE_ONLY",
    "toolchain/REPORT.json": "PASS_NEW_EXACT_TOOLCHAIN_BUILD",
    "native/REPORT.json": "PASS_INDEPENDENT_NATIVE_BUILD_ONLY",
    "native/result/REPORT.json": "PASS_CI_FRESH_ORIGINAL65_BUILD",
    "machine/REPORT.json": "PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY",
    "machine/result/REPORT.json": "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY",
    "classification1799-launch/REPORT.json": "PASS_COMPLETE1799_GENUINE_CI_NATIVE_TORCH_COMPARISON",
    "classification1799/REPORT.json": "PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON",
    "classification1799/actual-numerical/REPORT.json": "PASS_ORIGINAL731_AND_ADDITIONAL1068_NATIVE_ACTUAL_TORCH",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def clean(path):
    value = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (value, *value.parents)), "ordinary physical report path")
    return value


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "whole evidence copy readback")


def full_version(s):
    return list(version(s)) + [s.st_uid, s.st_gid]


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def parse(raw):
    def pairs(items):
        result = {}
        for name, value in items:
            need(name not in result, "no duplicate report key")
            result[name] = value
        return result
    def invalid(value):
        raise ValueError("non-finite report constant: " + value)
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs, parse_constant=invalid)


def relative_name(path, root):
    name = path.relative_to(root).as_posix()
    rel = PurePosixPath(name)
    need(str(rel) == name and not rel.is_absolute() and ".." not in rel.parts
         and name not in ("", "."), "canonical nonempty evidence member")
    return name


def inventory(root):
    root = clean(root)
    start = root.lstat()
    need(stat.S_ISDIR(start.st_mode), "ordinary complete native root")
    files, directories, pending = {}, {".": full_version(start)}, [root]
    total = 0
    while pending:
        directory = pending.pop()
        clean(directory)
        entries = []
        with os.scandir(directory) as scan:
            for entry in scan:
                entries.append(Path(entry.path))
                need(len(entries) + len(files) + len(directories) <= MAX_FILES + MAX_DIRECTORIES,
                     "bounded complete tree inventory")
        for path in sorted(entries):
            clean(path)
            name, s = relative_name(path, root), path.lstat()
            need(not stat.S_ISLNK(s.st_mode), "no symlink evidence member")
            if stat.S_ISDIR(s.st_mode):
                directories[name] = full_version(s)
                need(len(directories) <= MAX_DIRECTORIES, "bounded complete directory inventory")
                pending.append(path)
            else:
                need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1,
                     "ordinary uniquely linked complete evidence member")
                need(0 <= s.st_size <= MAX_FILE, "bounded complete evidence member size")
                files[name] = {"version": full_version(s), "bytes": s.st_size,
                               "allocated_bytes": s.st_blocks * 512}
                total += s.st_size
                need(len(files) <= MAX_FILES and total <= MAX_TOTAL,
                     "bounded complete native evidence inventory")
    return {"files": files, "directories": directories, "bytes": total}


def stream_hash(path, expected=None, destination=None):
    path = clean(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    with os.fdopen(fd, "rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= MAX_FILE, "bounded unique physical source file")
        if expected is not None:
            need(full_version(before) == expected["version"] and before.st_size == expected["bytes"]
                 and before.st_blocks * 512 == expected["allocated_bytes"],
                 "whole source matches initial physical inventory")
        target = None
        try:
            if destination is not None:
                destination.parent.mkdir(parents=True, exist_ok=True)
                clean(destination.parent)
                dfd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
                target = os.fdopen(dfd, "wb")
            digest, count = hashlib.sha256(), 0
            while True:
                raw = source.read(CHUNK)
                if not raw:
                    break
                count += len(raw)
                need(count <= before.st_size and count <= MAX_FILE, "no unbounded or growing source")
                digest.update(raw)
                if target is not None:
                    need(target.write(raw) == len(raw), "whole chunk written")
            after = os.fstat(source.fileno())
            need(full_version(before) == full_version(after) == full_version(path.lstat())
                 and before.st_blocks == after.st_blocks and count == before.st_size,
                 "complete bytes and nine physical fields stable during read")
            if target is not None:
                target.flush()
                os.fsync(target.fileno())
        finally:
            if target is not None:
                target.close()
    return {"bytes": count, "sha256": digest.hexdigest(), "version": full_version(after),
            "allocated_bytes": after.st_blocks * 512}


def numerical_inventory_check(snapshot):
    prefix = NUMERICAL_ROOT + "/"
    rows = {name: row for name, row in snapshot["files"].items() if name.startswith(prefix)}
    result = {"root": NUMERICAL_ROOT, "files": len(rows),
              "bytes": sum(row["bytes"] for row in rows.values()),
              "allocated_bytes": sum(row["allocated_bytes"] for row in rows.values()),
              "original_byte_limit": NUMERICAL_LIMIT, "original_file_limit": NUMERICAL_FILES,
              "exists": NUMERICAL_ROOT in snapshot["directories"]}
    need(result["files"] <= NUMERICAL_FILES and result["bytes"] <= NUMERICAL_LIMIT
         and result["allocated_bytes"] <= NUMERICAL_LIMIT,
         "original complete numerical output size, allocation and file bounds retained")
    return result


def required_reports(copied_root, copied, head, run_id, attempt):
    reports, missing, invalid = {}, [], []
    for name, expected in REQUIRED_REPORTS.items():
        if name not in copied:
            missing.append(name)
            continue
        row = copied[name]
        try:
            need(row["bytes"] <= REPORT_LIMIT, "bounded complete status report")
            path = clean(copied_root / name)
            raw = path.read_bytes()
            need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "status report equals preserved complete bytes")
            value = parse(raw)
            need(type(value) is dict, "complete status report object")
            reports[name] = {"file": {k: row[k] for k in ("bytes", "sha256")},
                             "schema": value.get("schema"), "status": value.get("status"),
                             "expected_status": expected}
            need(value.get("status") == expected, "explicit expected actual terminal status")
            if name in ("classification1799-launch/REPORT.json", "classification1799/REPORT.json"):
                need(value.get("head") == head and value.get("run_id") == run_id
                     and value.get("attempt") == attempt,
                     "same head and live-job identity in both classification1799 reports")
                need(value.get("cases") == 1799 and value.get("calls") == 5397 and value.get("error_calls") == 0,
                     "both classification1799 reports record all 1799 cases and 5397 calls")
        except Exception as exc:
            invalid.append({"name": name, "error_type": type(exc).__name__, "error": str(exc)})
    return reports, missing, invalid



INVENTORY_SOURCE_PIN = (13793, 'cc3ece535f95df61c245cc14f851ad0261681c322f7c9bd339b4224b5d1139da')


def complete_inventory_reports(copied_root, copied):
    source = clean(Path(__file__).parent / "BOUNDED_CLASSIFICATION_INVENTORIES.py")
    before = source.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and before.st_size == INVENTORY_SOURCE_PIN[0], "ordinary exact inventory reader source")
    source_raw = source.read_bytes()
    need(version(before) == version(source.lstat())
         and (len(source_raw), hashlib.sha256(source_raw).hexdigest()) == INVENTORY_SOURCE_PIN,
         "complete fixed inventory reader source")
    module = types.ModuleType("_classification1799_artifact_inventories")
    module.__file__ = str(source)
    exec(compile(source_raw, str(source), "exec", dont_inherit=True, optimize=0), module.__dict__)
    documents = {}
    for name in ("classification1799/REPORT.json", "classification1799/COMPLETE_NUMERICAL_OUTPUTS.json"):
        item = copied[name]
        need(item["bytes"] <= REPORT_LIMIT, "original8MiB status metadata bound retained")
        documents[name] = parse(module.read_file(clean(copied_root / name),
            (item["bytes"], item["sha256"])))
    worker = documents["classification1799/REPORT.json"]
    inventory = documents["classification1799/COMPLETE_NUMERICAL_OUTPUTS.json"]
    item = copied["classification1799/COMPLETE_NUMERICAL_OUTPUTS.json"]
    need({k: worker["complete_output_readback"][k] for k in ("bytes", "sha256")}
         == {k: item[k] for k in ("bytes", "sha256")}, "worker binds its complete preserved numerical index")
    return module.verify_stage(copied_root / "classification1799", worker, inventory, copied=copied)


def collect(root, evidence, head, run_id, attempt):
    root, evidence = clean(root), clean(evidence)
    need(re.fullmatch(r"[0-9a-f]{40}", head) and re.fullmatch(r"[1-9][0-9]*", run_id)
         and re.fullmatch(r"[1-9][0-9]*", attempt), "exact checkout and live-job identifiers")
    need(root.name == "heptatorch-current110-" + run_id + "-" + attempt,
         "current110 root belongs to this run and attempt")
    need(evidence.name == "heptatorch-classification1799-evidence-" + run_id + "-" + attempt
         and not evidence.exists() and evidence.parent.is_dir()
         and root != evidence and root not in evidence.parents and evidence not in root.parents,
         "fresh independent evidence root outside every source member")
    evidence.mkdir(mode=0o700)
    report = {"schema": "heptatorch.classification1799.ci-classification1799-complete-artifact.v1",
              "status": "INCOMPLETE_CAPTURE", "head": head, "run_id": run_id, "attempt": attempt,
              "source_root": str(root), "copied_root": str(evidence / "native-root"),
              "original_physical_fields": ["dev", "ino", "mode", "nlink", "size", "mtime_ns", "ctime_ns", "uid", "gid"],
              "complete_files": {}, "initial_directories": {}, "missing_reports": [], "invalid_reports": [],
              "source_final_readback_completed": False, "entire_inventory_unchanged": False,
              "native_bytes_emitted_in_stdout": False, "execution_performed": False,
              "missing_reports_are_not_passes": True, "native_qualification": None,
              "full_SOURCE_admission": None, "full_3043_qualification": None,
              "transport_limits": {"files": MAX_FILES, "directories": MAX_DIRECTORIES,
                                   "single_file_bytes": MAX_FILE, "total_bytes": MAX_TOTAL},
              "execution_limits_changed": False, "reference_artifact_byte_limit_changed": False}
    save(evidence / "START.json", enc(report))
    failed = False
    try:
        if not root.exists():
            report["missing_reports"] = list(REQUIRED_REPORTS)
            raise FileNotFoundError("current native root was not created")
        initial = inventory(root)
        report["initial_directories"] = initial["directories"]
        report["numerical_output"] = numerical_inventory_check(initial)
        copied_root = evidence / "native-root"
        copied_root.mkdir(mode=0o700)
        for name in sorted(initial["directories"]):
            if name != ".":
                (copied_root / name).mkdir(mode=0o700, parents=True, exist_ok=True)
        for name, original in sorted(initial["files"].items()):
            item = stream_hash(root / name, original, copied_root / name)
            copied = stream_hash(copied_root / name)
            need((copied["bytes"], copied["sha256"]) == (item["bytes"], item["sha256"]),
                 "complete artifact bytes read back exactly")
            report["complete_files"][name] = {
                "bytes": item["bytes"], "sha256": item["sha256"],
                "original_version": item["version"], "original_allocated_bytes": item["allocated_bytes"],
                "artifact_version": copied["version"], "artifact_allocated_bytes": copied["allocated_bytes"],
                "complete_copy_readback": True}
        need(inventory(root) == initial, "no added, removed or replaced input after full capture")
        for name, original in sorted(initial["files"].items()):
            observed = stream_hash(root / name, original)
            need((observed["bytes"], observed["sha256"]) ==
                 (report["complete_files"][name]["bytes"], report["complete_files"][name]["sha256"]),
                 "whole source final hash equals artifact bytes")
        need(inventory(root) == initial, "complete final inventory and all physical versions unchanged")
        report.update(source_final_readback_completed=True, entire_inventory_unchanged=True)
        statuses, missing, invalid = required_reports(copied_root, report["complete_files"], head, run_id, attempt)
        if not missing and not invalid:
            try:
                report["complete_inventory_readback"] = complete_inventory_reports(copied_root, report["complete_files"])
            except Exception as exc:
                invalid.append({"name": "classification1799/complete-inventory-shards",
                                "error_type": type(exc).__name__, "error": str(exc)})
        report.update(actual_report_observations=statuses, missing_reports=missing, invalid_reports=invalid,
                      complete_bytes=sum(row["bytes"] for row in report["complete_files"].values()),
                      complete_file_count=len(report["complete_files"]))
        if not missing and not invalid:
            report["status"] = "COMPLETE_CAPTURE"
    except Exception:
        failed = True
        report["error"] = traceback.format_exc()
        save(evidence / "FAILURE.txt", report["error"].encode("utf-8"))
    raw = enc(report)
    save(evidence / "READBACK.json", raw)
    print("CURRENT110_CLASSIFICATION1799_ARTIFACT " + json.dumps(
        {"status": report["status"], "report": {"path": str(evidence / "READBACK.json"), **pin(raw)},
         "files": len(report["complete_files"]), "bytes": sum(r["bytes"] for r in report["complete_files"].values()),
         "missing_reports": report["missing_reports"], "invalid_reports": report["invalid_reports"],
         "execution_performed": False, "native_qualification": None}, sort_keys=True, allow_nan=False), flush=True)
    return 2 if failed or report["status"] != "COMPLETE_CAPTURE" else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("root", "evidence"):
        parser.add_argument("--" + key, type=Path, required=True)
    for key in ("head", "run-id", "attempt"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args(argv)
    return collect(args.root, args.evidence, args.head, args.run_id, args.attempt)


if __name__ == "__main__":
    raise SystemExit(main())
