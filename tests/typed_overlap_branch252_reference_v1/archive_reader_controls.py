#!/usr/bin/env python3
"""Small real-file archive controls. No original252 report, Torch, HIA or application execution."""
import argparse
import copy
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tarfile
import time
import warnings
import zipfile

BASE = "HeptaTorch_Branch252_FixedTorch_CompleteOriginals_v1.tar.gz"
COMMIT = "38964dd5b1c2bb69e2bb860b7fa15644c9799719"
WORKFLOW_SHA = "d81aecb766a02eb75346364b9345eab8b9a9f5b5925741f2a9357ee626a00b19"
PACKAGE_SHA = "38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"
BLOCK = 1 << 20

def need(value, message):
    if not value:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(path):
    before = path.lstat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable real-file control input")
    return {"bytes": before.st_size, "sha256": digest,
            "physical": {key: getattr(before, key) for key in fields}}

def save(path, obj):
    data = (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(data)
    need(path.read_bytes() == data, "whole control evidence")

def invoke(argv, directory, seconds=30):
    directory.mkdir()
    start = time.monotonic()
    process = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, timeout=seconds, check=False)
    (directory / "stdout").write_bytes(process.stdout)
    (directory / "stderr").write_bytes(process.stderr)
    result = {"argv": argv, "timeout_seconds": seconds, "exit_code": process.returncode,
              "stdout_EOF": True, "stderr_EOF": True, "elapsed_seconds": time.monotonic()-start,
              "stdout": identity(directory/"stdout"), "stderr": identity(directory/"stderr")}
    save(directory/"terminal.json", result)
    return result

def json_data(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode()

def zip_data(members, order=None, duplicate=None):
    sink = io.BytesIO()
    with zipfile.ZipFile(sink, "w", compression=zipfile.ZIP_STORED) as archive:
        for name in (order if order is not None else members):
            info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = (0o100640 << 16)
            archive.writestr(info, members[name])
        if duplicate is not None:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                archive.writestr(duplicate, members[duplicate])
    return sink.getvalue()

def mutate_tar(raw_gzip, kind):
    raw = gzip.decompress(raw_gzip)
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        originals = [(copy.copy(member), archive.extractfile(member).read() if member.isfile() else None)
                     for member in archive]
    if kind == "truncated_payload":
        member = next(member for member, _ in originals if member.name == "evidence/value.bin")
        return gzip.compress(raw[:member.offset_data + member.size - 1], mtime=0)
    if kind == "trailing_nonzero":
        return gzip.compress(raw + b"UNMANIFESTED_TAR_TRAILER", mtime=0)
    sink = io.BytesIO()
    with tarfile.open(fileobj=sink, mode="w", format=tarfile.PAX_FORMAT) as output:
        for member, data in originals:
            if kind == "missing_file" and member.name == "evidence/value.bin":
                continue
            if member.name == "evidence/value.bin":
                if kind == "file_bytes":
                    data = bytes([data[0] ^ 0x80]) + data[1:]
                elif kind == "file_mode":
                    member.mode ^= 0o004
                elif kind == "unsafe_name":
                    member.name = "../escape.bin"
            if member.name == "evidence/alias":
                if kind == "link_target":
                    member.linkname = "../ci-bootstrap/workflow.yml"
                elif kind == "link_mode":
                    member.mode = 0o755
                elif kind == "hardlink_type":
                    member.type = tarfile.LNKTYPE
            output.addfile(member, io.BytesIO(data) if data is not None else None)
            if kind == "duplicate_file" and member.name == "evidence/value.bin":
                output.addfile(copy.copy(member), io.BytesIO(data))
    return gzip.compress(sink.getvalue(), mtime=0)

def replace_member(members, name, data):
    changed = dict(members)
    changed[name] = data
    report = json.loads(changed[BASE + ".verification.json"])
    if name == BASE:
        report["archive"].update(bytes=len(data), sha256=sha(data))
    elif name == BASE + ".manifest.jsonl.gz":
        report["manifest"].update(bytes=len(data), sha256=sha(data))
    changed[BASE + ".verification.json"] = json_data(report)
    return changed

def cases(members):
    yield "valid_complete_small_archive", zip_data(members), True, None, None
    yield "valid_outer_member_reordering", zip_data(members, list(reversed(members))), True, None, None
    yield "wrong_external_SHA", zip_data(members), False, "whole official artifact identity", "0"*64
    missing = dict(members)
    del missing[BASE + ".manifest.jsonl.gz"]
    yield "missing_manifest", zip_data(missing), False, "exact complete packaging artifact members", None
    yield "duplicate_outer_member", zip_data(members, duplicate=BASE), False, "exact complete packaging artifact members", None
    outer = bytearray(zip_data(members))
    with zipfile.ZipFile(io.BytesIO(outer)) as archive:
        info = archive.getinfo(BASE + ".verification.json")
        start = info.header_offset
        filename_size, extra_size = struct.unpack_from("<HH", outer, start + 26)
        data_offset = start + 30 + filename_size + extra_size
    outer[data_offset] ^= 0x01
    yield "outer_ZIP_CRC", bytes(outer), False, "Bad CRC-32", None
    yield "outer_ZIP_truncated_EOF", zip_data(members)[:-10], False, "File is not a zip file", None
    yield "outer_ZIP_trailing_nonzero", zip_data(members) + b"UNACCOUNTED_AFTER_EOCD", False, "ZIP end record reaches physical EOF", None
    for member_name, label in ((BASE, "inner_gzip"), (BASE+".manifest.jsonl.gz", "manifest_gzip")):
        data = bytearray(members[member_name])
        data[-8] ^= 0x01
        changed = replace_member(members, member_name, bytes(data))
        yield label+"_CRC", zip_data(changed), False, "CRC check failed", None
        changed = replace_member(members, member_name, members[member_name][:-8])
        yield label+"_truncated_EOF", zip_data(changed), False, "end-of-stream marker", None
    for kind, marker in [
        ("file_bytes", "whole original bytes/mode/link evidence/value.bin"),
        ("file_mode", "whole original bytes/mode/link evidence/value.bin"),
        ("link_target", "whole original bytes/mode/link evidence/alias"),
        ("link_mode", "whole original bytes/mode/link evidence/alias"),
        ("hardlink_type", "unrecognized original tar member type evidence/alias"),
        ("missing_file", "complete original archive population"),
        ("duplicate_file", "one original tar member"),
        ("unsafe_name", "exact canonical relative archived name"),
        ("truncated_payload", "unexpected end of data"),
        ("trailing_nonzero", "only standard zero tar padding follows the last member"),
    ]:
        changed = replace_member(members, BASE, mutate_tar(members[BASE], kind))
        yield "tar_"+kind, zip_data(changed), False, marker, None
    manifest = [json.loads(line) for line in gzip.decompress(members[BASE+".manifest.jsonl.gz"]).splitlines()]
    changed_rows = [row for row in manifest if row["path"] != "evidence/value.bin"]
    changed = replace_member(members, BASE+".manifest.jsonl.gz",
                             gzip.compress(b"".join(json_data(row) for row in changed_rows), mtime=0))
    # A manifest consists of JSON lines, not pretty multi-line objects.
    changed = replace_member(members, BASE+".manifest.jsonl.gz",
                             gzip.compress(b"".join((json.dumps(row, sort_keys=True)+"\n").encode()
                                                    for row in changed_rows), mtime=0))
    yield "manifest_missing_member", zip_data(changed), False, "one original tar member", None

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--reader", required=True, type=Path)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--workflow", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(not args.output.exists(), "new independent source-control directory")
    args.output.mkdir()
    pins = {str(path): identity(path) for path in (args.reader, args.package, args.workflow)}
    need(pins[str(args.package)]["sha256"] == PACKAGE_SHA, "fixed original complete packager")
    need(pins[str(args.workflow)]["sha256"] == WORKFLOW_SHA, "fixed workflow bytes")
    fixture = args.output/"synthetic-source"
    (fixture/"ci-bootstrap").mkdir(parents=True)
    (fixture/"execution").mkdir()
    (fixture/"evidence").mkdir(mode=0o751)
    shutil.copyfile(args.workflow, fixture/"ci-bootstrap/workflow.yml")
    (fixture/"ci-bootstrap/checkout-sha.txt").write_text(COMMIT+"\n")
    (fixture/"execution/qualification.json").write_bytes(json_data({
        "status": "SYNTHETIC_CONTROL_NO_REFERENCE",
        "github_run_id": "0", "github_run_attempt": "1",
        "candidate2962_qualified": False, "HIA_executed": False, "native_executed": False,
        "full_private17467_environment_qualified": False,
        "synthetic_control": True, "real252_report_included": False}))
    (fixture/"evidence/value.bin").write_bytes(bytes(range(256))*4+b"\x00END\n")
    (fixture/"evidence/value.bin").chmod(0o640)
    (fixture/"evidence/empty.bin").write_bytes(b"")
    (fixture/"evidence"/("long-name-"+"x"*160+".txt")).write_text("PAX name and exact UTF-8: \u03bb\n")
    os.symlink("value.bin", fixture/"evidence/alias")
    archive_path = args.output/BASE
    package_terminal = invoke([sys.executable, "-I", "-S", "-B", str(args.package),
                               "--root", str(fixture), "--output", str(archive_path)],
                              args.output/"package-process")
    need(package_terminal["exit_code"] == 0 and package_terminal["stderr"]["bytes"] == 0,
         "real original packager clean terminal")
    members = {name: (args.output/name).read_bytes() for name in
               (BASE, BASE+".manifest.jsonl.gz", BASE+".verification.json")}
    controls = []
    for name, data, wanted, marker, wrong_sha in cases(members):
        directory = args.output/name
        directory.mkdir()
        artifact = directory/"artifact.zip"
        artifact.write_bytes(data)
        before = identity(artifact)
        terminal = invoke([sys.executable, "-I", "-S", "-B", str(args.reader),
                           "--artifact", str(artifact), "--expected-bytes", str(len(data)),
                           "--expected-sha256", wrong_sha or sha(data), "--run-id", "0",
                           "--output", str(directory/"readback")], directory/"reader-process")
        observed = json.loads((directory/"readback/report.json").read_bytes())
        accepted = observed["status"] == "PASS_COMPLETE_HOSTED252_ARCHIVE_READBACK" and terminal["exit_code"] == 0
        expected_error_seen = wanted or marker in observed.get("error", "")
        need(identity(artifact) == before, "control artifact unchanged after full reader")
        controls.append({
            "id": name, "expect_accept": wanted, "actual_accept": accepted,
            "expected_error_marker": marker, "expected_error_seen": expected_error_seen,
            "matched": accepted is wanted and expected_error_seen,
            "artifact": before, "terminal": terminal,
            "report": identity(directory/"readback/report.json"),
            "reference_status": observed.get("reference", {}).get("producer_status"),
            "reference_qualified": observed.get("reference", {}).get("reference_full_reader_passed"),
            "captured_error": observed.get("error"),
        })
    need({str(path): identity(path) for path in (args.reader,args.package,args.workflow)} == pins,
         "all complete real source files physically unchanged")
    failures = [row["id"] for row in controls if not row["matched"]]
    result = {"schema": "heptatorch.branch252.archive-reader-real-file-controls.v1",
              "status": "PASS_REAL_FILE_ARCHIVE_CONTROLS_ONLY" if not failures else "FAIL_REAL_FILE_ARCHIVE_CONTROLS",
              "scope": "Small deterministic physical files, source parser and archival error controls only.",
              "synthetic_control": True, "real252_report_consumed": False,
              "Torch_executed": False, "HIA_native_executed": False,
              "sources": pins, "package_terminal": package_terminal, "controls": controls,
              "positive_controls": sum(row["expect_accept"] for row in controls),
              "rejection_controls": sum(not row["expect_accept"] for row in controls),
              "failed_controls": failures}
    save(args.output/"report.json", result)
    print(json.dumps({key:result[key] for key in
                      ("status","positive_controls","rejection_controls","failed_controls","synthetic_control")},
                     sort_keys=True), flush=True)
    return 0 if not failures else 1

if __name__ == "__main__":
    raise SystemExit(main())
