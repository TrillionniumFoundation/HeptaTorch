#!/usr/bin/env python3
"""Read and verify every archived original; optionally restore to a new directory."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile

HERE = Path(__file__).resolve().parent


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    manifest = json.loads((HERE / "archive-manifest.json").read_text())
    archive = HERE / manifest["archive"]
    need(archive.is_file() and not archive.is_symlink()
         and digest_file(archive) == manifest["archive_sha256"]
         and archive.stat().st_size == manifest["archive_bytes"], "exact complete archive")
    expected = manifest["files"]
    names = [r["path"] for r in expected]
    need(names == sorted(set(names)), "unique sorted original paths")
    for name in names:
        path = PurePosixPath(name)
        need(not path.is_absolute() and all(p not in ("", ".", "..") for p in path.parts)
             and str(path) == name, "safe canonical relative member")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
    count = total = 0
    with tarfile.open(archive, "r|xz") as bundle:
        for member in bundle:
            need(count < len(expected), "no additional archive members")
            record = expected[count]
            need(member.isfile() and member.name == record["path"] and member.size == record["bytes"]
                 and stat.S_IMODE(member.mode) == record["mode"], "exact regular member identity and mode")
            source = bundle.extractfile(member)
            need(source is not None, "regular archived stream")
            target = None
            if args.output:
                path = args.output / member.name
                path.parent.mkdir(parents=True, exist_ok=True)
                target = path.open("xb")
            digest = hashlib.sha256()
            length = 0
            try:
                for chunk in iter(lambda: source.read(1 << 20), b""):
                    digest.update(chunk)
                    length += len(chunk)
                    if target:
                        target.write(chunk)
            finally:
                source.close()
                if target:
                    target.close()
            need(length == record["bytes"] and digest.hexdigest() == record["sha256"], "complete original member bytes")
            if args.output:
                path.chmod(record["mode"])
                need(digest_file(path) == record["sha256"]
                     and stat.S_IMODE(path.stat().st_mode) == record["mode"], "complete restored file and mode")
            count += 1
            total += length
    need(count == len(expected) == manifest["file_count"] and total == manifest["original_bytes"], "all original files present")
    report = dict(status="PASS_COMPLETE_ORIGINAL_ARCHIVE_RESTORE" if args.output else "PASS_COMPLETE_ORIGINAL_ARCHIVE_READ",
                  files=count, original_bytes=total, archive_sha256=manifest["archive_sha256"],
                  archive_bytes=manifest["archive_bytes"], runtime_executed_here=False,
                  restored=args.output is not None, full_pytorch_rewrite_complete=False)
    if args.report:
        args.report.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    main()
