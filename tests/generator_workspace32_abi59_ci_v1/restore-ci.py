#!/usr/bin/env python3
"""Restore all complete archived CI files and original modes without native execution."""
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


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    import sys
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "real assertion-enabled isolated restoration")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(not output.exists() and output.resolve() == output, "fresh canonical restore directory")
    manifest_raw = (HERE / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.workspace32.original59.complete-CI-physical.v1"
         and manifest["file_count"] == len(manifest["files"])
         and manifest["payload_bytes"] == sum(r["bytes"] for r in manifest["files"].values()),
         "complete declared original file census")
    path = HERE / manifest["archive"]["path"]
    need(path.parent == HERE and pin(path.read_bytes()) ==
         {k: manifest["archive"][k] for k in ("bytes", "sha256")}, "entire fixed archive identity")
    files = manifest["files"]
    output.mkdir(parents=True)
    seen = set()
    with tarfile.open(path, "r:xz") as archive:
        for member in archive:
            relative = PurePosixPath(member.name)
            need(relative.parts and not relative.is_absolute() and ".." not in relative.parts
                 and str(relative) == member.name and "\\" not in member.name,
                 "safe original relative member")
            need(member.isfile() and not member.issym() and not member.islnk()
                 and member.name in files and member.name not in seen,
                 "unique declared complete regular file")
            wanted = files[member.name]
            need(member.size == wanted["bytes"] and member.mode == wanted["mode"]
                 and member.uid == member.gid == member.mtime == 0,
                 "complete original mode and canonical tar metadata")
            raw = archive.extractfile(member).read()
            need(pin(raw) == {k: wanted[k] for k in ("bytes", "sha256")}, "whole original member")
            target = output.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            target.chmod(wanted["mode"])
            seen.add(member.name)
    need(seen == set(files), "all original files restored exactly once")
    for name, wanted in files.items():
        path = output / name
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
             stat.S_IMODE(before.st_mode) == wanted["mode"], "restored regular file and original mode")
        need(pin(path.read_bytes()) == {k: wanted[k] for k in ("bytes", "sha256")},
             "independent full byte read of every restored file")
    need((HERE / "manifest.json").read_bytes() == manifest_raw, "original manifest unchanged")
    result = dict(schema="heptatorch.workspace32.original59.complete-CI-restore-result.v1",
        status="PASS_ALL_ORIGINAL_FILES_AND_MODES_RESTORED", files=len(files),
        payload_bytes=manifest["payload_bytes"], manifest=pin(manifest_raw),
        native_executed=False, Torch_executed=False, source_outcomes_reclassified=False)
    destination = output.with_name(output.name + "-restore-report.json")
    with destination.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
