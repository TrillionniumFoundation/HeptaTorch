#!/usr/bin/env python3
"""Preserve completed native842 evidence byte for byte and reread every member."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def file_pin(path):
    h, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
            size += len(block)
    return {"bytes": size, "sha256": h.hexdigest()}


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def inventory(source):
    entries = sorted(source.rglob("*"))
    need(not any(p.is_symlink() for p in entries), "no symbolic archive inputs")
    files = {}
    for path in entries:
        if not path.is_file():
            continue
        name = path.relative_to(source).as_posix()
        relative = PurePosixPath(name)
        need(not relative.is_absolute() and ".." not in relative.parts and str(relative) == name,
             "canonical complete member path")
        files[name] = file_pin(path)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, output = args.input.resolve(strict=True), args.output.resolve()
    need(not output.exists() and not output.is_relative_to(source), "fresh separate archive output")
    report_raw = (source / "REPORT.json").read_bytes()
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.integrated-qualification.native842.r53.v2"
         and report["status"] in ("PASS", "FAIL") and "finished_ns" in report,
         "completed original842 outcome; never promote an unfinished record")
    expected = inventory(source)
    need(expected["REPORT.json"] == pin(report_raw), "complete stable original report")
    output.mkdir(parents=True, exist_ok=False)
    archive = output / "QUALIFICATION842_RECORDS.tar.xz"
    with tarfile.open(archive, "x:xz", format=tarfile.USTAR_FORMAT) as bundle:
        for name, identity in expected.items():
            raw = (source / name).read_bytes()
            need(pin(raw) == identity, "original changed during archive: " + name)
            member = tarfile.TarInfo(name)
            member.size, member.mode = len(raw), 0o644
            member.uid = member.gid = member.mtime = 0
            member.uname = member.gname = ""
            bundle.addfile(member, io.BytesIO(raw))
    decoded = {}
    with tarfile.open(archive, "r:xz") as bundle:
        for member in bundle:
            need(member.isfile() and member.name in expected and member.name not in decoded,
                 "unique original regular member")
            raw = bundle.extractfile(member).read()
            decoded[member.name] = pin(raw)
            need(decoded[member.name] == expected[member.name], "entire decoded member pin")
    need(decoded == expected and inventory(source) == expected, "complete membership and unchanged originals")
    (output / "REPORT.original.json").write_bytes(report_raw)
    receipt = {
        "schema": "heptatorch.integrated-qualification.archive842.r53.v1",
        "status": "PASS_COMPLETE_BYTE_PRESERVING_ARCHIVE",
        "original_qualification_status": report["status"],
        "original_report": pin(report_raw), "archive": file_pin(archive), "files": expected,
        "file_count": len(expected), "uncompressed_payload_bytes": sum(p["bytes"] for p in expected.values()),
        "every_decoded_payload_checked": True, "all_originals_rechecked_after_archive": True,
        "payload_bytes_changed": False, "historical_failures_reclassified": False,
        "tar_headers_normalized_only": True, "archiver": file_pin(Path(__file__)),
        "native_executed_by_archiver": False, "full_pytorch_rewrite_complete": False,
    }
    (output / "ARCHIVE_INDEX.json").write_bytes(json_bytes(receipt))
    print(json.dumps({key: receipt[key] for key in
        ("status", "original_qualification_status", "archive", "file_count", "uncompressed_payload_bytes")}, sort_keys=True))


if __name__ == "__main__":
    main()
