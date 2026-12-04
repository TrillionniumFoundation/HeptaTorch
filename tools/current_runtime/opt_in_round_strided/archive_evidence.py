#!/usr/bin/env python3
"""Retain the complete two-build strided-round execution and original failures."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    work = args.work.resolve(strict=True)
    archive = args.archive.absolute()
    if archive.exists() or args.manifest.exists() or work in archive.parents:
        raise ValueError("archive and manifest must be fresh paths outside the work directory")
    a = json.loads((work / "build-v1/native/build.json").read_text())
    b = json.loads((work / "build-v2/native/build.json").read_text())
    report = json.loads((work / "qualification-v3/qualification.json").read_text())
    assert a["status"] == b["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert a["source_sha256"] == b["source_sha256"] == report["source"]["source_sha256"]
    assert a["native_sha256"] == b["native_sha256"] == report["native_sha256"]
    assert [row["object_sha256"] for row in a["units"]] == [row["object_sha256"] for row in b["units"]]
    assert report["status"] == "SCOPED_PASS" and all(report["oracle_checks"].values())
    for name in ("qualification-v1", "qualification-v2"):
        assert json.loads((work / name / "failure.json").read_text())["status"] == "FAIL"
    members = []
    with tarfile.open(archive, "w:xz", preset=6) as target:
        for path in sorted(work.rglob("*")):
            if path.is_symlink():
                raise ValueError("evidence must contain no symlinks: " + str(path))
            if not path.is_file():
                continue
            name = path.relative_to(work).as_posix()
            info = target.gettarinfo(str(path), name)
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with path.open("rb") as stream:
                target.addfile(info, stream)
            members.append({"path": name, "bytes": path.stat().st_size, "sha256": digest(path)})
    receipt = {"schema": "heptatorch.round-strided-archive.v1", "status": "RETAINED_ACTUAL_EXECUTION",
               "archive_sha256": digest(archive), "archive_bytes": archive.stat().st_size,
               "members": members, "member_count": len(members),
               "source_sha256": report["source"]["source_sha256"], "native_sha256": report["native_sha256"],
               "two_cold_build_objects_match": True, "native_units": len(a["units"]),
               "qualification_sha256": digest(work / "qualification-v3/qualification.json"),
               "original_failures_retained": ["qualification-v1", "qualification-v2"],
               "canonical_credit": False}
    args.manifest.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: receipt[key] for key in ("status", "archive_sha256", "archive_bytes", "member_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
