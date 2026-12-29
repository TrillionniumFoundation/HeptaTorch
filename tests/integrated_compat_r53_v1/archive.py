#!/usr/bin/env python3
"""Archive completed qualification bytes without reclassifying historical outcomes."""
import argparse
import io
import json
from pathlib import Path
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    source, output = args.input.resolve(strict=True), args.output.resolve()
    C.need(not output.exists() and not output.is_relative_to(source), "fresh separate archive output")
    report_raw = (source / "REPORT.json").read_bytes()
    report = json.loads(report_raw)
    C.need(report["schema"] == "heptatorch.integrated-compat.qualification.r53.v1"
           and report["status"] in ("FAIL", "PASS_PREFLIGHT_ONLY", "PASS_FINITE_INTEGRATED_QUALIFICATION"),
           "completed aggregate required; never promote a running record")
    entries = sorted(source.rglob("*"))
    C.need(not any(p.is_symlink() for p in entries), "no symbolic evidence members")
    expected = {p.relative_to(source).as_posix(): C.file_pin(p) for p in entries if p.is_file()}
    for name in expected:
        C.safe_relative(name)
    C.need(expected["REPORT.json"] == C.pin(report_raw), "stable original aggregate")
    output.mkdir(parents=True, exist_ok=False)
    archive_path = output / "QUALIFICATION_RECORDS.tar.xz"
    with tarfile.open(archive_path, "x:xz", format=tarfile.USTAR_FORMAT) as bundle:
        for name, identity in expected.items():
            raw = (source / name).read_bytes()
            C.need(C.pin(raw) == identity, "original changed during archive: " + name)
            member = tarfile.TarInfo(name)
            member.size = len(raw)
            member.mode, member.uid, member.gid, member.mtime = 0o644, 0, 0, 0
            member.uname = member.gname = ""
            bundle.addfile(member, io.BytesIO(raw))
    decoded = {}
    with tarfile.open(archive_path, "r:xz") as bundle:
        for member in bundle:
            C.need(member.isfile() and member.name not in decoded and member.name in expected,
                   "unique original regular member")
            decoded[member.name] = C.pin(bundle.extractfile(member).read())
            C.need(decoded[member.name] == expected[member.name], "complete decoded payload pin")
    C.need(decoded == expected, "complete archive membership")
    after = {p.relative_to(source).as_posix(): C.file_pin(p)
             for p in sorted(source.rglob("*")) if p.is_file()}
    C.need(after == expected, "all original evidence unchanged after archive")
    (output / "REPORT.original.json").write_bytes(report_raw)
    C.write(output / "ARCHIVE_INDEX.json", {
        "schema": "heptatorch.integrated-compat.archive.r53.v1",
        "status": "PASS_COMPLETE_BYTE_PRESERVING_ARCHIVE",
        "original_qualification_status": report["status"], "original_report": C.pin(report_raw),
        "archive": C.file_pin(archive_path), "files": expected,
        "file_count": len(expected), "uncompressed_payload_bytes": sum(v["bytes"] for v in expected.values()),
        "all_originals_rechecked_after_archive": True, "every_decoded_payload_checked": True,
        "payload_bytes_changed": False, "normalized_tar_headers_only": True,
        "historical_failures_reclassified": False, "scope": dict(C.SCOPE),
        "archiver": C.file_pin(__file__), "helpers": C.file_pin(C.HERE / "common.py"),
    })
    print(json.dumps({"status": "PASS_COMPLETE_BYTE_PRESERVING_ARCHIVE",
                      "original_qualification_status": report["status"], "file_count": len(expected),
                      "archive": C.file_pin(archive_path), "output": str(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
