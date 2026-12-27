#!/usr/bin/env python3
"""Verify and restore exact selected records from CI13 run 52149617460."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import zlib

IDENTITY = {
    "commit": "ed4125b2677d09a9e72c2241541413bda8aaca8f",
    "repository": "TrillionniumFoundation/HeptaTorch",
    "run_attempt": "1",
    "run_id": "52149617460",
    "workflow": "Combined cast and half source integration",
}
SELECTED = {
    "ARTIFACT_INDEX.json": "CI_ARTIFACT_INDEX.json",
    "FINAL_REPORT.json": "CI_FINAL_REPORT.json",
    "INPUTS.json": "CI_INPUTS.json",
    "generic-fill/REPORT.json": "CI_GENERIC_REPORT.json",
    "generic-fill/STATIC_SOURCE_INDEX.json": "CI_GENERIC_SOURCE_INDEX.json",
}
FINAL_STATUS = "PASS_NEW_CI_COMBINED_SOURCE_CLIENTS_FORMAT_COMPLEX_AND_GENERIC_FILL"

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def pairs(rows):
    result = {}
    for key, value in rows:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)

def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")

def relative(name):
    need(type(name) is str and name and "\\" not in name, "relative path type")
    p = PurePosixPath(name)
    need(not p.is_absolute() and ".." not in p.parts and p.as_posix() == name,
         "normalized relative path: " + name)
    return name

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link input")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        with os.fdopen(fd, "rb") as stream:
            opened = os.fstat(stream.fileno())
            need((opened.st_dev, opened.st_ino) == (before.st_dev, before.st_ino),
                 "opened input identity")
            raw = stream.read()
            after = os.fstat(stream.fileno())
        keys = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        need(all(getattr(before, k) == getattr(after, k) for k in keys)
             and len(raw) == before.st_size, "stable complete input")
    except BaseException:
        raise
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "complete input bytes/SHA")
    return raw

def body_pin(record):
    return {k: record[k] for k in ("bytes", "sha256")}

def verify_records(raw_records, contract):
    need(len(raw_records) == 7 and set(raw_records) ==
         set(SELECTED.values()) | {"CI_ARCHIVE_AUDIT_REPORT.json", "ACTUAL_RECEIPTS.json"},
         "exact seven original files")
    original_pins = {SELECTED[n]: row["file"] for n, row in contract["selected"].items()}
    original_pins["CI_ARCHIVE_AUDIT_REPORT.json"] = contract["audit"]
    original_pins["ACTUAL_RECEIPTS.json"] = contract["receipts"]
    for name, raw in raw_records.items():
        need(pin(raw) == body_pin(original_pins[name]), "original record identity: " + name)
    audit = parse(raw_records["CI_ARCHIVE_AUDIT_REPORT.json"])
    index = parse(raw_records["CI_ARTIFACT_INDEX.json"])
    final = parse(raw_records["CI_FINAL_REPORT.json"])
    inputs = parse(raw_records["CI_INPUTS.json"])
    receipts = parse(raw_records["ACTUAL_RECEIPTS.json"])
    need(audit["schema"] == "r47.root-ci13-complete-zip-audit.v1"
         and audit["status"] == "PASS_COMPLETE_ZIP_READ"
         and audit["archive"] == contract["zip"], "original complete ZIP audit")
    members = {}
    for row in audit["members"]:
        name = relative(row["member"])
        need(name not in members and type(row["bytes"]) is int and row["bytes"] >= 0
             and type(row["sha256"]) is str and len(row["sha256"]) == 64,
             "complete unique audited ZIP members")
        members[name] = body_pin(row)
    need(len(members) == audit["member_count"] == 2600
         and sum(v["bytes"] for v in members.values()) == audit["logical_bytes"] == 816804108,
         "original audited population and logical bytes")
    artifact_rows = {}
    for row in index["files"]:
        name = relative(row["relative_path"])
        need(name not in artifact_rows and name in members
             and members[name] == body_pin(row), "artifact row/audit agreement")
        artifact_rows[name] = row
    need(len(artifact_rows) == index["file_count"] == 2598
         and set(members) - set(artifact_rows) == {"ARTIFACT_INDEX.json", "FINAL_REPORT.json"}
         and sum(row["bytes"] for row in artifact_rows.values()) == index["total_bytes"],
         "complete original artifact index")
    for name, record_name in SELECTED.items():
        need(members[name] == pin(raw_records[record_name])
             and audit["selected"][name]["file"] == contract["selected"][name]["file"],
             "selected record is exact original ZIP member")
    need(final["identity"] == IDENTITY and final["status"] == FINAL_STATUS,
         "original successful CI identity")
    for key in ("Torch_executed", "compiler_executed", "linker_executed",
                "native_executed", "historical_qualification_transferred",
                "original_ai395_readback", "original_jobs_restarted"):
        need(final[key] is False, "original source-only scope: " + key)
    need(final["new_CI_execution"] is True, "actual original CI execution")
    declarations = inputs["stages"]
    stages = final["stages"]
    names = [row["name"] for row in declarations]
    need(len(names) == len(set(names)) == len(stages) == inputs["stage_count"] == 13
         and [row["name"] for row in stages] == names
         and all(row["status"] == "PASS" for row in stages)
         and sum(row["timeout_seconds"] for row in declarations) == 2640,
         "all thirteen declared source stages")
    need(receipts["schema"] == "r47.ci13.complete-actual-receipts.v1"
         and receipts["archive"] == contract["zip"]
         and receipts["original_run"] == 52149617460 and receipts["attempt"] == 1
         and receipts["head"] == IDENTITY["commit"]
         and receipts["old_CI_rerun"] is False
         and receipts["compiler_executed"] is False
         and receipts["native_executed"] is False, "original receipt collection identity")
    expected_records = {"controls/" + name + ".json" for name in names}
    expected_records |= {"receipts/" + name + "/" + leaf for name in names
                         for leaf in ("LAUNCH.json", "OBSERVED_CGROUP.json", "RECEIPT.json",
                                      "REQUEST.json", "stdout.log", "stderr.log")}
    need(set(receipts["records"]) == expected_records and len(expected_records) == 91,
         "complete ninety-one actual records")
    actual_records = {}
    for name, row in receipts["records"].items():
        raw = row["whole_utf8"].encode("utf-8")
        need(pin(raw) == body_pin(row) == members[name]
             and row["original_path"] == artifact_rows[name]["path"],
             "complete original nested record: " + name)
        actual_records[name] = raw
    original_output = Path(artifact_rows["INPUTS.json"]["path"]).parent
    def local(reference):
        name = Path(reference["path"]).relative_to(original_output).as_posix()
        relative(name)
        need(name in actual_records and pin(actual_records[name]) == body_pin(reference),
             "actual nested pin: " + name)
        return actual_records[name]
    stage_facts = []
    for declaration, stage in zip(declarations, stages):
        name = declaration["name"]
        plan = parse(actual_records["controls/" + name + ".json"])
        need(local(stage["control"]) == actual_records["controls/" + name + ".json"],
             "final report exact control pin")
        repo = Path(plan["cwd"])
        command = ["/usr/bin/python3", "-I", "-S", "-B",
                   str(repo / relative(declaration["script"]))]
        for argument in declaration["arguments"]:
            if type(argument) is str:
                need(argument.startswith("--"), "literal declared option")
                command.append(argument)
            elif set(argument) == {"sha256_of_output"}:
                command.append(members[relative(argument["sha256_of_output"])]["sha256"])
            else:
                need(set(argument) == {"root", "path"}
                     and argument["root"] in ("repository", "output"), "declared argument")
                base = repo if argument["root"] == "repository" else original_output
                command.append(str(base / relative(argument["path"])))
        seconds, memory = declaration["timeout_seconds"], declaration["memory_max_bytes"]
        need(plan["argv"] == command and plan["name"] == name
             and plan["timeout_seconds"] == seconds and plan["memory_max_bytes"] == memory
             and plan["dependencies"] == declaration["dependencies"]
             and plan["new_CI_execution"] is True and plan["original_job_restarted"] is False,
             "original command/resources: " + name)
        actual = parse(local(stage["receipt"]))
        need(actual["schema"] == "github-actions.actual-bounded-stage.r47.v1"
             and actual["command"] == command and actual["cwd"] == str(repo)
             and actual["identity"] == IDENTITY
             and actual["timeout_seconds"] == seconds and actual["memory_max_bytes"] == memory
             and actual["stdin"] is None and actual["exit_code"] == 0
             and actual["output_complete"] is True and actual["supervisor_timeout"] is False
             and actual["error"] is None and actual["new_CI_execution"] is True
             and actual["original_ai395_readback"] is False, "actual original stage success")
        observed = parse(local(actual["observed_cgroup"]))
        request_name = "receipts/" + name + "/REQUEST.json"
        need(pin(actual_records[request_name]) == body_pin(observed["request"]),
             "actual request original pin")
        request = parse(actual_records[request_name])
        need(request["command"] == command and request["cwd"] == str(repo)
             and request["timeout_seconds"] == seconds and request["memory_max_bytes"] == memory
             and request["env"] == {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8",
                                    "PYTHONHASHSEED": "0"}
             and observed["unit"] == request["unit"] == actual["unit"]
             and observed["actual_command"] == command
             and observed["memory_max"] == str(memory)
             and observed["runtime_max_seconds"] == seconds
             and observed["cwd"] == str(repo)
             and observed["uid"] == request["uid"] and observed["gid"] == request["gid"],
             "original observed request/cgroup")
        props = observed["systemd_properties"]
        need(props["MemoryMax"] == str(memory)
             and props["ControlGroup"] == observed["cgroup_path"]
             and props["Nice"] == "0" and props["CPUQuotaPerSecUSec"] == "infinity",
             "original effective memory and scheduling")
        launch = parse(local(actual["launch"]))
        need(launch["stdin"] is None and launch["cwd"] == str(repo)
             and launch["identity"] == IDENTITY
             and launch["environment"] == {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8"},
             "original complete launcher record")
        local(actual["stdout"])
        local(actual["stderr"])
        stage_facts.append({"name": name, "exit_code": 0, "timeout_seconds": seconds,
                            "memory_max_bytes": memory, "receipt": stage["receipt"]})
    return {
        "schema": "r47.ci13.permanent-records-verification.v1",
        "status": "PASS_EXACT_CI13_RECORD_ARCHIVE_ONLY",
        "original_identity": IDENTITY,
        "complete_original_record_files": 7,
        "original_record_bytes": sum(len(raw) for raw in raw_records.values()),
        "complete_nested_actual_records": len(actual_records),
        "audited_ZIP_members": len(members),
        "audited_ZIP_logical_bytes": audit["logical_bytes"],
        "original_artifact_index_rows": len(artifact_rows),
        "original_stages": stage_facts,
        "original_generic_source_index": pin(raw_records["CI_GENERIC_SOURCE_INDEX.json"]),
        "original_ZIP": contract["zip"],
        "original_ZIP_body_included": False,
        "all_2600_member_bodies_included": False,
        "new_CI_execution": False,
        "source_gate_executed": False,
        "compiler_executed": False,
        "linker_executed": False,
        "native_executed": False,
        "Torch_executed": False,
        "old_CI_rerun": False,
    }, actual_records

def verify(root):
    root = Path(root).absolute()
    lock = parse(read(root / "LOCK.json"))
    manifest_raw = read(root / "PACKAGE_MANIFEST.json", lock["manifest"])
    manifest = parse(manifest_raw)
    actual_names = set()
    for directory, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            need(not (Path(directory) / name).is_symlink(), "no package directory symlinks")
        for name in files:
            actual_names.add((Path(directory) / name).relative_to(root).as_posix())
    need(actual_names == set(manifest["files"]) | {"PACKAGE_MANIFEST.json", "LOCK.json"},
         "exact package membership")
    for name, expected in manifest["files"].items():
        read(root / relative(name), expected)
    contract = parse(read(root / "SOURCE_PINS.json"))
    index = parse(read(root / "INDEX.json"))
    need(index["schema"] == "r47.ci13.selected-records-zlib-index.v1"
         and index["original_identity"] == IDENTITY
         and index["record_count"] == 7 and index["original_archive"] == contract["zip"],
         "archive index identity")
    encoded_parts = []
    for number, row in enumerate(index["parts"]):
        name = "records/part_%04d.b64" % number
        need(row["path"] == name, "ordered archive parts")
        raw = read(root / name, row)
        need(raw.endswith(b"\n") and raw.count(b"\n") == 1
             and 0 < len(raw) - 1 <= 49152, "bounded strict base64 part")
        encoded_parts.append(raw[:-1])
    encoded = b"".join(encoded_parts)
    packed = base64.b64decode(encoded, validate=True)
    need(base64.b64encode(packed) == encoded and pin(packed) == index["compressed"],
         "complete compressed identity")
    need(index["decoded"]["bytes"] <= 8388608, "bounded archive decode")
    decoder = zlib.decompressobj()
    decoded = decoder.decompress(packed, index["decoded"]["bytes"] + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and pin(decoded) == index["decoded"], "one complete exact zlib stream")
    bundle = parse(decoded)
    need(bundle["schema"] == "r47.ci13.complete-selected-raw-text-records.v1"
         and bundle["original_identity"] == IDENTITY, "decoded archive identity")
    records = {}
    for row in bundle["records"]:
        name = relative(row["logical_path"])
        need(name not in records and row["original"] == index["records"][name],
             "unique original record binding")
        raw = row["whole_utf8"].encode("utf-8")
        need(pin(raw) == body_pin(row["original"]), "decoded complete original record")
        records[name] = raw
    need(set(records) == set(index["records"]), "decoded record population")
    report, nested = verify_records(records, contract)
    report["package_index"] = pin(read(root / "INDEX.json"))
    report["compressed"] = index["compressed"]
    report["decoded"] = index["decoded"]
    report["package_members"] = len(actual_names)
    return report, records, nested

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "invoke Python with -I -S -B without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", help="Fresh directory for byte-exact restored records")
    args = parser.parse_args()
    report, records, nested = verify(Path(__file__).resolve().parent)
    if args.output:
        output = Path(args.output).absolute()
        output.mkdir(parents=False, exist_ok=False)
        for name, raw in records.items():
            target = output / "records" / relative(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            need(read(target) == raw, "restored original record bytes")
        for name, raw in nested.items():
            target = output / "actual" / relative(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            need(read(target) == raw, "restored original nested bytes")
        (output / "REPORT.json").write_bytes(encode(report))
    print(json.dumps(report, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
