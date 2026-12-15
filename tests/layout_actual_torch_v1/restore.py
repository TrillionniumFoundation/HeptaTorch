#!/usr/bin/env python3
"""Reassemble and read every original member of the fixed actual6480 reference."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile

ARCHIVE_SHA = "0f4d617d1c2061f1240a2888b4ec91cb1f65f407354b79686a12f355f145ed41"
MANIFEST_SHA = "e19759a174b5c8750f5d4f2d445b7142df7c2323b22e0862a4e838309a2d85f8"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transfer", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    transfer, output = args.transfer.resolve(strict=True), args.output.absolute()
    need(not output.exists(), "new exclusive restoration directory")
    receipt = json.loads((transfer / "receipt.json").read_bytes())
    need(receipt["status"] == "PASS_COMPLETE_ACTUAL_REFERENCE_ARCHIVE", "completed original archive")
    manifest_raw = (transfer / "files.json").read_bytes()
    need(identity(manifest_raw) == receipt["manifest"] and identity(manifest_raw)["sha256"] == MANIFEST_SHA,
         "entire fixed sidecar manifest")
    archive_path = transfer / "complete.tar.gz"
    if not archive_path.exists():
        chunks = sorted((transfer / "chunks").glob("*.part"), key=lambda p: int(p.stem))
        offset = 0
        with archive_path.open("xb") as destination:
            for chunk in chunks:
                need(chunk.is_file() and not chunk.is_symlink() and int(chunk.stem) == offset,
                     "ordinary ordered contiguous transfer chunk")
                raw = chunk.read_bytes()
                need(0 < len(raw) <= 65536, "valid chunk length")
                destination.write(raw)
                offset += len(raw)
        need(offset == receipt["archive"]["bytes"], "complete transferred length")
    archive_raw = archive_path.read_bytes()
    need(identity(archive_raw) == {k: receipt["archive"][k] for k in ("bytes", "sha256")}
         and identity(archive_raw)["sha256"] == ARCHIVE_SHA, "entire fixed archive")
    manifest = json.loads(manifest_raw)
    rows = manifest["files"]
    need(len(rows) == manifest["total_files"] == receipt["original_files"] == 59
         and sum(row["bytes"] for row in rows.values()) == manifest["total_bytes"] == 32736676,
         "complete original population")
    output.mkdir(parents=True, exist_ok=False)
    seen = set()
    with tarfile.open(archive_path, "r:gz") as archive:
        for member in archive:
            name = member.name
            path = PurePosixPath(name)
            need(member.isfile() and not path.is_absolute() and path.as_posix() == name
                 and all(part not in ("", ".", "..") for part in path.parts) and name not in seen,
                 "unique normalized ordinary member")
            seen.add(name)
            raw = archive.extractfile(member).read()
            if name == "FILES.json":
                need(raw == manifest_raw and member.mode == 0o644, "exact embedded manifest")
            else:
                need(name in rows, "declared original member")
                row = rows[name]
                need(identity(raw) == {k: row[k] for k in ("bytes", "sha256")}
                     and member.mode == row["mode"] and member.size == row["bytes"],
                     "complete original member identity and mode")
            destination = output / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(raw)
            destination.chmod(member.mode)
            need(destination.read_bytes() == raw and stat.S_IMODE(destination.stat().st_mode) == member.mode,
                 "whole restored member read back")
    need(seen == set(rows) | {"FILES.json"}, "complete exact original archive census")
    report = json.loads((output / "run/report.json").read_bytes())
    authority = json.loads((output / "authority/actual-collection-authority.json").read_bytes())
    need(report["status"] == "PASS_ACTUAL_PRIVATE_TORCH_LAYOUT6480" and not report["failures"]
         and report["fresh_Torch_execution"] and not report["native_executed"], "actual reference-only run")
    need(authority["job_id"] == receipt["collection_job_id"] and authority["state"] == "succeeded"
         and authority["exit_code"] == 0 and authority["output_complete"] and authority["output_durable"]
         and authority["terminal_publication_confirmed"] and not authority["timed_out"],
         "external terminal execution authority")
    result = dict(schema="heptatorch.layout.actual-reference-restoration.v1",
        status="PASS_COMPLETE_ACTUAL6480_REFERENCE_RESTORED", archive=identity(archive_raw),
        manifest=identity(manifest_raw), original_files=59, original_bytes=32736676,
        tar_members=len(seen), collection_job_id=authority["job_id"], actual_Torch_cases=6480,
        native_executed=False, private_reference_binaries_transferred=False,
        full_pytorch_rewrite_complete=False)
    (transfer / "restoration.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
